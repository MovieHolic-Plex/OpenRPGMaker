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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_boot(px, w, h, ox, oy):
    """Draw one 3/4 top-down tall brown leather boot caked in grey mud up to the ankle."""
    cha = PAL["cha"]
    dw = PAL["darkwood"]
    ibu = PAL["ibushi"]

    # Open top cuff (3/4 ellipse showing top rim and dark boot interior)
    # y = oy (back rim)
    put(px, w, h, ox + 6, oy, cha[0])
    put(px, w, h, ox + 7, oy, cha[4])
    put(px, w, h, ox + 8, oy, cha[4])
    put(px, w, h, ox + 9, oy, cha[3])
    put(px, w, h, ox + 10, oy, cha[0])

    # y = oy + 1 (interior opening)
    put(px, w, h, ox + 5, oy + 1, cha[0])
    put(px, w, h, ox + 6, oy + 1, cha[1])
    put(px, w, h, ox + 7, oy + 1, dw[0])
    put(px, w, h, ox + 8, oy + 1, dw[0])
    put(px, w, h, ox + 9, oy + 1, cha[1])
    put(px, w, h, ox + 10, oy + 1, cha[3])
    put(px, w, h, ox + 11, oy + 1, cha[0])

    # y = oy + 2 (front cuff lip catching top-left light)
    put(px, w, h, ox + 5, oy + 2, cha[0])
    put(px, w, h, ox + 6, oy + 2, cha[6])
    put(px, w, h, ox + 7, oy + 2, cha[6])
    put(px, w, h, ox + 8, oy + 2, cha[5])
    put(px, w, h, ox + 9, oy + 2, cha[4])
    put(px, w, h, ox + 10, oy + 2, cha[2])
    put(px, w, h, ox + 11, oy + 2, cha[0])

    # Tall brown leather shaft (y = oy + 3 .. oy + 6)
    for dy in range(3, 7):
        y = oy + dy
        put(px, w, h, ox + 5, y, cha[0])
        put(px, w, h, ox + 6, y, cha[5] if dy < 6 else cha[4])
        put(px, w, h, ox + 7, y, cha[4] if dy != 5 else cha[3])  # subtle ankle crease
        put(px, w, h, ox + 8, y, cha[3])
        put(px, w, h, ox + 9, y, cha[2])
        put(px, w, h, ox + 10, y, cha[1])
        put(px, w, h, ox + 11, y, cha[0])

    # Ankle transition where grey mud cakes over brown leather (y = oy + 7)
    y7 = oy + 7
    put(px, w, h, ox + 4, y7, cha[0])
    put(px, w, h, ox + 5, y7, ibu[4])
    put(px, w, h, ox + 6, y7, cha[4])
    put(px, w, h, ox + 7, y7, ibu[3])
    put(px, w, h, ox + 8, y7, cha[2])
    put(px, w, h, ox + 9, y7, ibu[2])
    put(px, w, h, ox + 10, y7, ibu[1])
    put(px, w, h, ox + 11, y7, ibu[0])

    # Instep sloping forward-left toward toe box (y = oy + 8)
    y8 = oy + 8
    put(px, w, h, ox + 2, y8, ibu[0])
    put(px, w, h, ox + 3, y8, cha[5])
    put(px, w, h, ox + 4, y8, cha[4])
    put(px, w, h, ox + 5, y8, ibu[4])
    put(px, w, h, ox + 6, y8, ibu[3])
    put(px, w, h, ox + 7, y8, ibu[3])
    put(px, w, h, ox + 8, y8, ibu[2])
    put(px, w, h, ox + 9, y8, ibu[2])
    put(px, w, h, ox + 10, y8, ibu[1])
    put(px, w, h, ox + 11, y8, ibu[0])

    # Upper toe cap & mud-caked foot (y = oy + 9)
    y9 = oy + 9
    put(px, w, h, ox + 0, y9, ibu[0])
    put(px, w, h, ox + 1, y9, ibu[5])  # top-left highlight on grey mud toe cap
    put(px, w, h, ox + 2, y9, ibu[4])
    put(px, w, h, ox + 3, y9, cha[3])  # brown leather hint peeking through mud
    put(px, w, h, ox + 4, y9, ibu[4])
    put(px, w, h, ox + 5, y9, ibu[3])
    put(px, w, h, ox + 6, y9, ibu[3])
    put(px, w, h, ox + 7, y9, ibu[2])
    put(px, w, h, ox + 8, y9, ibu[2])
    put(px, w, h, ox + 9, y9, ibu[1])
    put(px, w, h, ox + 10, y9, ibu[1])
    put(px, w, h, ox + 11, y9, ibu[0])

    # Lower mud-caked toe & heel (y = oy + 10)
    y10 = oy + 10
    put(px, w, h, ox + 0, y10, ibu[0])
    put(px, w, h, ox + 1, y10, ibu[4])
    put(px, w, h, ox + 2, y10, ibu[3])
    put(px, w, h, ox + 3, y10, ibu[3])
    put(px, w, h, ox + 4, y10, ibu[2])
    put(px, w, h, ox + 5, y10, ibu[2])
    put(px, w, h, ox + 6, y10, ibu[1])
    put(px, w, h, ox + 7, y10, ibu[1])
    put(px, w, h, ox + 8, y10, ibu[2])
    put(px, w, h, ox + 9, y10, ibu[1])
    put(px, w, h, ox + 10, y10, ibu[1])
    put(px, w, h, ox + 11, y10, ibu[0])

    # Submerged sole & heel block in grey mud (y = oy + 11)
    y11 = oy + 11
    put(px, w, h, ox + 0, y11, ibu[0])
    for dx in range(1, 5):
        put(px, w, h, ox + dx, y11, ibu[1])
    put(px, w, h, ox + 5, y11, ibu[0])
    put(px, w, h, ox + 6, y11, ibu[0])
    for dx in range(7, 11):
        put(px, w, h, ox + dx, y11, ibu[1])
    put(px, w, h, ox + 11, y11, ibu[0])


def make_cave_mud_boot_pair():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    til = PAL["tile"]
    ibu = PAL["ibushi"]

    # Soft opaque contact shadow under puddle & boots
    hline(px, w, h, 5, 26, 15, asp[0])
    put(px, w, h, 5, 15, pav[0])
    put(px, w, h, 26, 15, pav[0])
    hline(px, w, h, 3, 28, 14, pav[0])

    # Small cave puddle around the boots (3/4 top-down flat oval)
    puddle_rows = [
        (9, 6, 25),
        (10, 3, 28),
        (11, 2, 29),
        (12, 1, 30),
        (13, 2, 29),
        (14, 4, 27),
    ]
    for y, x0, x1 in puddle_rows:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 9:
                col = til[0] if y >= 12 else pav[1]
            elif y == 14:
                col = til[0]
            elif x < 10 and y <= 12:
                col = til[2]
            elif x > 24 and y <= 12:
                col = til[2]
            else:
                col = til[1]
            put(px, w, h, x, y, col)

    # Wet puddle surface reflections
    put(px, w, h, 3, 11, til[4])
    put(px, w, h, 4, 11, til[5])
    put(px, w, h, 2, 12, til[3])
    put(px, w, h, 27, 11, til[4])
    put(px, w, h, 28, 12, til[5])
    put(px, w, h, 27, 12, til[3])
    put(px, w, h, 11, 14, til[3])
    put(px, w, h, 12, 14, til[4])

    # Grey mud bed around boot bases inside the puddle
    hline(px, w, h, 3, 15, 12, ibu[1])
    hline(px, w, h, 4, 14, 13, ibu[0])
    hline(px, w, h, 14, 27, 13, ibu[1])
    hline(px, w, h, 15, 26, 14, ibu[0])
    put(px, w, h, 13, 12, ibu[2])
    put(px, w, h, 14, 12, ibu[3])

    # Two tall brown leather boots standing side by side, caked in grey mud
    draw_boot(px, w, h, ox=3, oy=1)
    draw_boot(px, w, h, ox=15, oy=2)

    # Mud clumps & wet rim lapping onto boot bases
    put(px, w, h, 2, 12, ibu[2])
    put(px, w, h, 8, 13, ibu[2])
    put(px, w, h, 9, 13, ibu[1])
    put(px, w, h, 14, 13, ibu[2])
    put(px, w, h, 20, 14, ibu[1])
    put(px, w, h, 27, 13, ibu[2])

    return img


def make_rusty_lift_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asp = PAL["asphalt"]
    stl = PAL["steel"]
    ibu = PAL["ibushi"]
    cha = PAL["cha"]
    rft = PAL["rooftile"]
    brk = PAL["brick"]
    wod = PAL["wood"]
    ced = PAL["cedar"]

    # 1. Soft opaque drop/contact shadow on floor below the hanging bucket (y = 29..31)
    hline(px, w, h, 10, 21, 29, asp[1])
    hline(px, w, h, 12, 19, 29, asp[0])
    hline(px, w, h, 8, 23, 30, asp[2])
    hline(px, w, h, 9, 22, 30, asp[1])
    hline(px, w, h, 11, 20, 30, asp[0])
    hline(px, w, h, 11, 20, 31, asp[1])

    # 2. Smooth curved rusty interior back wall of bucket (no windows, no panels)
    for y in range(12, 17):
        for x in range(8, 24):
            if x <= 10:
                col = cha[0]
            elif x <= 13:
                col = wod[1]
            elif x <= 16:
                col = ibu[1]
            elif x <= 19:
                col = cha[2] if (x + y) % 3 != 0 else rft[2]
            else:
                col = ibu[2] if y < 15 else cha[1]
            put(px, w, h, x, y, col)

    # 3. 3/4 Top-down rolled upper rim of bucket (y = 10..15)
    hline(px, w, h, 9, 22, 10, cha[0])
    put(px, w, h, 7, 11, cha[0])
    put(px, w, h, 8, 11, cha[0])
    for x in range(9, 23):
        if x < 14:
            col = cha[5] if x % 2 == 0 else rft[4]
        elif x < 19:
            col = stl[4] if x == 15 else cha[4]
        else:
            col = ibu[3]
        put(px, w, h, x, 11, col)
    put(px, w, h, 23, 11, cha[0])
    put(px, w, h, 24, 11, cha[0])

    # Inner back rim lip separating rolled rim from interior wall
    hline(px, w, h, 9, 22, 12, cha[0])

    # Left and right curved top rim edges (y = 12..15)
    for y in range(12, 16):
        # Left top rim
        put(px, w, h, 5, y, stl[0])
        put(px, w, h, 6, y, stl[5] if y < 14 else cha[5])
        put(px, w, h, 7, y, rft[4] if y == 13 else cha[4])
        put(px, w, h, 8, y, cha[0])
        # Right top rim
        put(px, w, h, 23, y, cha[0])
        put(px, w, h, 24, y, cha[4] if y < 14 else ibu[3])
        put(px, w, h, 25, y, ibu[2])
        put(px, w, h, 26, y, stl[0])

    # 4. Wooden plank bench seat set across the open front (y = 16..21)
    hline(px, w, h, 8, 23, 16, wod[0])  # back seat outline
    # Plank top plane (3 rows deep for clear 3/4 perspective)
    for x in range(8, 24):
        if x < 13:
            c17, c19 = ced[5], ced[6]
        elif x < 19:
            c17, c19 = ced[4], ced[5]
        else:
            c17, c19 = ced[3], ced[4]
        put(px, w, h, x, 17, c17)
        # Subtle plank seam and wood grain along y = 18
        c18 = wod[3] if x in (11, 12, 13, 18, 19) else ced[3]
        put(px, w, h, x, 18, c18)
        put(px, w, h, x, 19, c19)
    # Plank front thickness face (y = 20) and bottom outline (y = 21)
    for x in range(8, 24):
        if x < 13:
            cf = ced[3]
        elif x < 19:
            cf = ced[2]
        else:
            cf = wod[3]
        put(px, w, h, x, 20, cf)
        put(px, w, h, x, 21, wod[0])

    # 5. Exterior side walls wrapping around the open U-cutout front (y = 16..22)
    for y in range(16, 23):
        # Left bucket cheek
        put(px, w, h, 5, y, cha[0])
        put(px, w, h, 6, y, rft[4] if y % 3 == 0 else ibu[4])
        put(px, w, h, 7, y, cha[4] if y % 2 == 0 else rft[3])
        put(px, w, h, 8, y, cha[5] if y < 21 else cha[0])
        if y < 21:
            put(px, w, h, 9, y, wod[0])  # clean shadow where plank meets side wall

        # Right bucket cheek
        if y < 21:
            put(px, w, h, 22, y, wod[0])
        put(px, w, h, 23, y, cha[2] if y < 21 else cha[0])
        put(px, w, h, 24, y, ibu[2] if y % 2 == 0 else brk[2])
        put(px, w, h, 25, y, cha[1] if y % 3 == 0 else stl[1])
        put(px, w, h, 26, y, stl[0])

    # 6. Lower rusty iron bucket tub below the open front cut-out (y = 22..27)
    lower_bounds = {
        22: (5, 26),
        23: (5, 26),
        24: (6, 25),
        25: (7, 24),
        26: (9, 22),
        27: (11, 20),
    }
    for y, (x0, x1) in lower_bounds.items():
        for x in range(x0, x1 + 1):
            if y == 27 or x == x0 or x == x1:
                col = stl[0] if x > 18 else cha[0]
            elif y == 26 and (x <= x0 + 1 or x >= x1 - 1):
                col = stl[0] if x > 18 else cha[0]
            else:
                # Cylindrical top-left lighting mixed with weathered rust patches
                rust = ((x * 5 + y * 3) % 4) != 0
                if x < 11:
                    col = rft[4] if (rust and y < 25) else (cha[4] if rust else ibu[4])
                elif x < 16:
                    col = cha[3] if rust else ibu[3]
                elif x < 21:
                    col = brk[2] if rust else ibu[2]
                else:
                    col = cha[1] if rust else stl[1]
            put(px, w, h, x, y, col)

    # Rolled metal lip along the low front cut-out right below the plank seat
    for x in range(9, 23):
        if x in (9, 10, 21, 22):
            put(px, w, h, x, 21, cha[0])
            put(px, w, h, x, 22, cha[5] if x < 15 else cha[3])
        else:
            put(px, w, h, x, 22, cha[0])  # recessed dark shadow under plank seat
            put(px, w, h, x, 23, rft[4] if x < 15 else (ibu[4] if x < 18 else cha[3]))

    # Small 1px structural rivets along outer side seams and bottom band (no eye pairs)
    for ry in (14, 18, 22):
        put(px, w, h, 7, ry, stl[5])
        put(px, w, h, 24, ry, ibu[3])
    for rx, ry, rc in [
        (8, 24, stl[5]),
        (11, 25, cha[5]),
        (15, 25, ibu[4]),
        (19, 25, ibu[3]),
        (22, 24, stl[2]),
    ]:
        put(px, w, h, rx, ry, rc)

    # 7. Heavy iron lifting bow (bail) arching from side trunnions to top hook
    # Side trunnion brackets bolted to left (x=3..5) and right (x=26..28) walls
    for y in range(14, 18):
        put(px, w, h, 3, y, stl[0])
        put(px, w, h, 28, y, stl[0])
    put(px, w, h, 4, 14, stl[0])
    put(px, w, h, 4, 15, stl[5])
    put(px, w, h, 4, 16, cha[3])
    put(px, w, h, 4, 17, stl[0])
    put(px, w, h, 27, 14, stl[0])
    put(px, w, h, 27, 15, stl[3])
    put(px, w, h, 27, 16, stl[1])
    put(px, w, h, 27, 17, stl[0])

    bow_cols = {
        4: (12, 13),
        5: (10, 12),
        6: (9, 10),
        7: (8, 9),
        8: (7, 8),
        9: (7, 8),
        10: (6, 7),
        11: (6, 7),
        12: (6, 7),
        13: (6, 6),
        14: (6, 6),
        15: (6, 6),
        16: (6, 6),
        17: (6, 6),
        18: (6, 6),
        19: (6, 7),
        20: (6, 7),
        21: (6, 7),
        22: (7, 8),
        23: (7, 8),
        24: (8, 9),
        25: (9, 10),
        26: (10, 12),
        27: (12, 13),
    }
    for x, (yt, yb) in bow_cols.items():
        put(px, w, h, x, yt - 1, stl[0])
        put(px, w, h, x, yb + 1, stl[0])
        for y in range(yt, yb + 1):
            if x < 12:
                col = stl[5] if y == yt else cha[4]
            elif x < 20:
                col = stl[4] if x % 2 == 0 else cha[4]
            else:
                col = stl[3] if y == yt else cha[2]
            put(px, w, h, x, y, col)
    put(px, w, h, 3, 12, stl[0])
    put(px, w, h, 3, 13, stl[0])
    put(px, w, h, 28, 12, stl[0])
    put(px, w, h, 28, 13, stl[0])

    # 8. Hanging chain & forged iron hook at top center (y = 0..8, x = 13..18)
    # Chain links (y = 0..2)
    for y in range(0, 3):
        put(px, w, h, 14, y, stl[0])
        put(px, w, h, 17, y, stl[0])
    put(px, w, h, 15, 0, stl[5])
    put(px, w, h, 16, 0, stl[3])
    put(px, w, h, 15, 1, stl[4])
    put(px, w, h, 16, 1, stl[0])
    put(px, w, h, 15, 2, stl[5])
    put(px, w, h, 16, 2, stl[3])

    # Swivel ring (y = 3)
    put(px, w, h, 13, 3, stl[0])
    put(px, w, h, 14, 3, stl[5])
    put(px, w, h, 15, 3, stl[4])
    put(px, w, h, 16, 3, cha[3])
    put(px, w, h, 17, 3, stl[2])
    put(px, w, h, 18, 3, stl[0])

    # Forged J-hook cradling the lifting bow at y = 6
    put(px, w, h, 13, 4, stl[0])
    put(px, w, h, 14, 4, stl[5])
    put(px, w, h, 15, 4, stl[3])
    put(px, w, h, 16, 4, stl[0])

    put(px, w, h, 13, 5, stl[0])
    put(px, w, h, 14, 5, stl[5])
    put(px, w, h, 15, 5, stl[2])

    put(px, w, h, 13, 6, stl[0])
    put(px, w, h, 14, 6, stl[4])
    # Bow passes through (15..16, 6); hook tip curls up on right at (17, 6)
    put(px, w, h, 17, 6, stl[4])
    put(px, w, h, 18, 6, stl[0])

    put(px, w, h, 13, 7, stl[0])
    put(px, w, h, 14, 7, stl[3])
    put(px, w, h, 15, 7, stl[4])
    put(px, w, h, 16, 7, cha[3])
    put(px, w, h, 17, 7, stl[2])
    put(px, w, h, 18, 7, stl[0])

    hline(px, w, h, 14, 17, 8, stl[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-mud-boot-pair", (32, 16), make_cave_mud_boot_pair()),
        ("fa-rusty-lift-seat", (32, 32), make_rusty_lift_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()