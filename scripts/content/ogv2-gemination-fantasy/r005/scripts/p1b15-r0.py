import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = set()
for ramp in P.values():
    for c in ramp:
        ALLOWED_RGB.add(c[:3])

def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} not in palette at ({x},{y})")

def put_row(px, y, x0, colors):
    for i, c in enumerate(colors):
        if c is not None:
            px[x0 + i, y] = c

def fill_rect(px, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = c

def draw_pretzel(px, cx, cy):
    """
    Draws an oversized 13x10 baked brown pretzel with two open top loops,
    twisted center knot, rich glossy floorwood/cha crust, and coarse salt specks.
    Center reference (cx, cy) is top-left of the 13x10 bounding box.
    """
    o = P["wood"][0]       # Darkest crust outline
    d = P["floorwood"][1]  # Deep shadow baked brown
    m = P["floorwood"][2]  # Mid rich pretzel brown
    b = P["floorwood"][3]  # Bright warm brown
    h = P["floorwood"][4]  # Glossy top highlight
    s = P["cream"][6]      # Coarse salt crystal
    k = P["cream"][4]      # Warm dough knot pale accent

    pattern = [
        # y=0: top arches of the two loops
        [None, o, o, o, o, None, None, None, o, o, o, o, None],
        # y=1: upper dough rings with top-left light
        [o, h, h, b, m, o, None, o, h, b, b, m, o],
        # y=2: open loop holes (None inside)
        [o, h, o, None, None, o, o, o, None, None, o, m, o],
        # y=3: open loop holes (2x2 each) + center twist start
        [o, b, o, None, None, o, b, o, None, None, o, d, o],
        # y=4: lower loop walls converging into knot
        [o, m, b, o, o, h, s, b, o, o, m, d, o],
        # y=5: braided center knot + outer arms crossing
        [None, o, m, b, h, b, k, m, b, m, d, o, None],
        # y=6: bottom hole under twist + lower belly curve
        [None, o, b, m, o, d, o, d, o, m, d, o, None],
        # y=7: lower loop arch with bottom hole
        [None, None, o, b, h, o, None, o, b, d, o, None, None],
        # y=8: bottom thicker dough base + protruding tail ends
        [None, o, m, o, b, m, b, m, d, o, d, o, None],
        # y=9: bottom outline & little twisted dough nubs
        [None, o, o, None, o, o, o, o, o, None, o, o, None],
    ]

    for dy, row in enumerate(pattern):
        for dx, col in enumerate(row):
            if col is not None:
                px[cx + dx, cy + dy] = col

    # Add coarse salt crystals at well-placed highlight/mid points
    px[cx + 1, cy + 2] = s
    px[cx + 11, cy + 2] = s
    px[cx + 3, cy + 5] = s
    px[cx + 9, cy + 5] = s
    px[cx + 5, cy + 8] = s


def make_pretzel_tree():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    w = P["wood"]
    c = P["cedar"]
    cr = P["cream"]
    ink = P["ink"]

    # 1. Soft opaque contact shadow under the square oak base (y=26..30, x=6..26)
    for y in range(26, 31):
        for x in range(6, 27):
            if (x == 6 or x == 26) and (y == 26 or y == 30):
                continue
            px[x, y] = ink[0] if y < 30 else ink[1]

    # 2. Square oak foot in 3/4 top-down view
    # Top plane of square foot: y=22..26, x=7..24 (5px tall top face)
    fill_rect(px, 7, 22, 24, 29, w[0])  # Outer dark wood outline
    # Top surface interior (y=23..26, x=8..23)
    for y in range(23, 27):
        for x in range(8, 24):
            # Subtle wood grain & top-left illumination
            if y == 23:
                px[x, y] = c[5] if x < 18 else c[4]
            elif y == 24:
                px[x, y] = c[4] if (x + y) % 3 != 0 else c[3]
            elif y == 25:
                px[x, y] = c[4] if x < 14 else c[3]
            else:
                px[x, y] = c[3]

    # Edge highlight between top plane and front thickness
    for x in range(8, 24):
        px[x, 26] = c[5] if x < 16 else c[4]

    # Front vertical face of the square oak foot (y=27..28, x=8..23)
    for x in range(8, 24):
        px[x, 27] = w[4] if x < 14 else (w[3] if x < 20 else w[2])
        px[x, 28] = w[3] if x < 12 else (w[2] if x < 19 else w[1])

    # Small beveled collar where central post meets square foot (x=13..18, y=21..24)
    fill_rect(px, 13, 21, 18, 24, w[0])
    put_row(px, 21, 13, [None, w[0], w[0], w[0], w[0], None])
    put_row(px, 22, 13, [w[0], c[5], c[4], w[4], w[3], w[0]])
    put_row(px, 23, 13, [w[0], w[4], w[3], w[2], w[1], w[0]])
    put_row(px, 24, 13, [None, w[0], w[0], w[0], w[0], None])

    # Crystalline salt & golden pretzel crumbs scattered across the square foot top plane
    crumbs = [
        (9, 24, cr[6]), (10, 25, P["floorwood"][4]), (11, 23, cr[5]),
        (12, 25, cr[6]), (15, 25, P["floorwood"][3]), (19, 24, cr[6]),
        (20, 25, P["floorwood"][4]), (21, 23, cr[5]), (22, 25, cr[6]),
        (8, 25, P["floorwood"][3]), (17, 25, cr[6])
    ]
    for cx, cy, col in crumbs:
        px[cx, cy] = col

    # 3. Central turned oak post (x=14..17, y=3..21)
    for y in range(4, 22):
        px[14, y] = w[0]
        px[15, y] = c[4] if y % 4 != 0 else c[5]  # Left lit highlight
        px[16, y] = w[4] if y < 14 else w[3]      # Core oak tone
        px[17, y] = w[0]
        # Shadow cast under arm joints onto post
        if y in (7, 11, 16):
            px[15, y] = w[2]
            px[16, y] = w[1]

    # Turned oak finial knob at the very top of the post (y=1..4, x=13..18)
    put_row(px, 1, 14, [w[0], w[0], w[0], w[0]])
    put_row(px, 2, 13, [w[0], c[5], c[5], c[4], w[3], w[0]])
    put_row(px, 3, 13, [w[0], c[4], w[4], w[3], w[1], w[0]])
    put_row(px, 4, 14, [w[0], w[2], w[1], w[0]])

    # 4. Three staggered oak dowel arms jutting out from the post
    # Upper-left arm (y=5..7, x=5..14)
    for x in range(6, 15):
        px[x, 5] = w[0]
        px[x, 6] = c[5] if x < 11 else c[4]
        px[x, 7] = w[0]
    # End peg cap at x=5..6
    px[5, 4] = w[0]; px[6, 4] = w[0]
    px[5, 5] = w[0]; px[6, 5] = c[5]
    px[5, 6] = w[0]; px[6, 6] = w[3]
    px[5, 7] = w[0]

    # Middle-right arm (y=9..11, x=17..26)
    for x in range(17, 26):
        px[x, 9] = w[0]
        px[x, 10] = c[4] if x < 22 else w[4]
        px[x, 11] = w[0]
    # End peg cap at x=25..26
    px[25, 8] = w[0]; px[26, 8] = w[0]
    px[25, 9] = c[5]; px[26, 9] = w[0]
    px[25, 10] = w[3]; px[26, 10] = w[0]
    px[26, 11] = w[0]

    # Lower-left arm (y=14..16, x=6..14)
    for x in range(7, 15):
        px[x, 14] = w[0]
        px[x, 15] = c[5] if x < 11 else c[4]
        px[x, 16] = w[0]

    # 5. Three oversized brown pretzels resting on the staggered arms
    # Pretzel 1: hanging from upper-left arm (top-left at x=1, y=3 -> spans x=1..13, y=3..12)
    draw_pretzel(px, 1, 3)
    # Show the wooden peg tip poking through the top-right loop of Pretzel 1 (x=9..10, y=5..6)
    px[9, 5] = c[5]; px[10, 5] = c[4]
    px[9, 6] = w[3]; px[10, 6] = w[2]

    # Pretzel 2: hanging from middle-right arm (top-left at x=18, y=7 -> spans x=18..30, y=7..16)
    draw_pretzel(px, 18, 7)
    # Show the wooden peg poking through the top-left loop of Pretzel 2 (x=21..22, y=9..10)
    px[21, 9] = c[5]; px[22, 9] = c[4]
    px[21, 10] = w[3]; px[22, 10] = w[2]

    # Pretzel 3: hanging from lower-left/front arm (top-left at x=4, y=13 -> spans x=4..16, y=13..22)
    draw_pretzel(px, 4, 13)
    # Show the wooden peg poking through the top-right loop of Pretzel 3 (x=12..13, y=15..16)
    px[12, 15] = c[5]; px[13, 15] = c[4]
    px[12, 16] = w[3]; px[13, 16] = w[2]

    return img


def make_boot_drip_tray():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    k = P["kuro"]
    ink = P["ink"]
    w = P["wood"]
    c = P["cedar"]
    s = P["soil"]
    st = P["steel"]

    # 1. Contact shadow beneath the 32x16 shallow drip tray (x=1..30, y=14..15)
    for x in range(2, 30):
        px[x, 15] = ink[0]
    px[1, 14] = ink[0]
    px[30, 14] = ink[0]

    # 2. Shallow black drip tray in 3/4 top-down view (x=1..30, y=6..14)
    # Outer dark outline
    fill_rect(px, 1, 6, 30, 14, k[0])
    # Slightly rounded top corners
    px[1, 6] = (0, 0, 0, 0)
    px[30, 6] = (0, 0, 0, 0)
    px[2, 6] = k[0]
    px[29, 6] = k[0]

    # Back raised rim highlight (y=6, x=3..28)
    for x in range(3, 29):
        px[x, 6] = k[3] if x < 20 else k[2]

    # Left & right side rims in 3/4 perspective
    for y in range(7, 13):
        px[1, y] = k[0]
        px[2, y] = k[4] if y < 10 else k[3]  # Lit left lip
        px[29, y] = k[2]                      # Shaded right lip
        px[30, y] = k[0]

    # Tray interior floor (x=3..28, y=7..11) with ribbed drainage channels & muddy puddles
    for y in range(7, 12):
        for x in range(3, 29):
            if y == 7:
                px[x, y] = k[1]  # Inner shadow below back rim
            elif y % 2 == 1:
                px[x, y] = k[2]  # Raised tray ribs
            else:
                px[x, y] = k[1]  # Recessed tray channels

    # Front lip top edge highlight (y=12, x=2..29)
    for x in range(2, 30):
        px[x, 12] = k[4] if x < 18 else k[3]

    # Front vertical face of shallow black tray (y=13, x=2..29)
    for x in range(2, 30):
        px[x, 13] = k[2] if x < 16 else k[1]

    # Muddy water puddles and wet soil flecks inside the tray
    mud_puddle_1 = [(4, 9), (5, 9), (5, 10), (6, 10), (12, 10), (13, 10), (13, 11), (14, 11)]
    mud_puddle_2 = [(16, 10), (17, 10), (17, 11), (18, 11), (25, 10), (26, 10), (27, 11)]
    for mx, my in mud_puddle_1:
        px[mx, my] = s[1]
    for mx, my in mud_puddle_2:
        px[mx, my] = s[2]
    # Wet specular glints on the muddy water
    px[5, 9] = k[5]
    px[14, 10] = k[5]
    px[26, 11] = s[3]

    # 3. Boot 1 (Left): Upright muddy brown leather boot with open cuff visible from 3/4 top-down
    # Spans x=4..14, y=1..12
    # Open oval cuff at top (y=1..4, x=5..11)
    put_row(px, 1, 6, [w[0], w[0], w[0], w[0], w[0]])
    put_row(px, 2, 5, [w[0], c[4], w[1], w[0], w[1], c[3], w[0]])  # Dark hollow interior inside cuff
    put_row(px, 3, 5, [w[0], c[5], c[4], c[4], c[3], w[4], w[0]])  # Front rim of open cuff catching top-left light

    # Boot shaft (y=4..7, x=5..11)
    put_row(px, 4, 5, [w[0], c[4], w[5], w[4], w[3], w[2], w[0]])
    put_row(px, 5, 5, [w[0], c[4], w[5], w[4], w[3], w[2], w[0]])
    put_row(px, 6, 5, [w[0], w[4], w[4], w[3], s[3], w[2], w[0]])  # Ankle crease + dried mud speck
    put_row(px, 7, 5, [w[0], w[3], w[4], w[4], w[3], w[2], w[0], w[0]])

    # Boot vamp & rounded toe box jutting to the right-front (y=8..10, x=4..14)
    put_row(px, 8, 4, [w[0], w[3], w[4], w[5], c[4], c[4], w[4], w[3], w[0], w[0]])
    put_row(px, 9, 4, [w[0], s[2], w[3], w[4], c[4], w[4], s[3], s[2], w[2], w[0]])
    put_row(px, 10, 4, [w[0], s[1], s[2], s[2], w[2], s[3], s[2], s[1], s[1], w[0]])  # Mud-caked lower rim

    # Heavy lugged heel & sole resting in tray (y=11, x=4..14)
    put_row(px, 11, 4, [w[0], w[0], w[1], w[0], k[1], w[0], s[1], w[1], w[0], w[0]])

    # 4. Boot 2 (Right): Laying on its side, shaft extending left-back (x=15..22),
    # and its broad nailed sole facing forward/right (x=22..28, y=4..12)
    # Boot shaft lying horizontally (x=15..22, y=4..10)
    put_row(px, 4, 16, [w[0], w[0], w[0], w[0], w[0], w[0]])
    put_row(px, 5, 15, [w[0], c[4], c[4], w[5], w[4], w[4], w[3], w[0]])
    put_row(px, 6, 15, [w[0], c[3], w[4], w[4], s[3], w[3], w[2], w[0]])
    put_row(px, 7, 15, [w[0], w[3], w[3], s[2], s[3], w[3], w[2], w[0]])
    put_row(px, 8, 15, [w[0], w[2], s[2], s[1], w[2], w[2], w[1], w[0]])
    put_row(px, 9, 16, [w[0], s[1], w[1], w[1], s[1], w[1], w[0]])
    put_row(px, 10, 17, [w[0], w[0], w[0], w[0], w[0]])

    # Upper toe leather visible behind/above the sole (x=22..26, y=3..5)
    put_row(px, 3, 22, [w[0], w[0], w[0], w[0]])
    put_row(px, 4, 21, [w[0], c[4], w[4], w[3], w[0]])

    # Broad nailed sole facing forward in 3/4 view (x=22..28, y=4..12)
    # Dark leather sole plate with distinct heel block (bottom) and forefoot sole (top)
    put_row(px, 4, 23, [w[0], w[0], w[0], w[0]])
    put_row(px, 5, 22, [w[0], st[5], w[2], w[2], st[4], w[0]])       # Top edge of sole with hobnails
    put_row(px, 6, 22, [w[0], w[2], s[2], s[3], w[2], w[1], w[0]])    # Clump of mud stuck in sole tread
    put_row(px, 7, 22, [w[0], st[5], w[2], w[1], w[2], st[4], w[0]])  # Mid sole with steel nails
    put_row(px, 8, 22, [w[0], w[1], w[0], w[0], w[1], w[1], w[0]])    # Instep arch gap
    put_row(px, 9, 22, [w[0], st[5], w[2], w[2], st[4], w[1], w[0]])  # Heel plate top nails
    put_row(px, 10, 22, [w[0], w[2], s[2], w[1], w[2], w[1], w[0]])   # Heel center with mud
    put_row(px, 11, 22, [w[0], st[4], w[1], w[1], st[3], w[0]])       # Heel bottom nails
    put_row(px, 12, 23, [w[0], w[0], w[0], w[0]])

    return img


def make_porter_hand_truck():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = img.load()

    w = P["wood"]
    c = P["cedar"]
    st = P["steel"]
    ink = P["ink"]

    # 1. Soft opaque contact shadow at base under wheels and iron toe (y=26..30, x=1..14)
    for y in range(26, 31):
        for x in range(1, 15):
            if (x == 1 or x == 14) and (y == 26 or y == 30):
                continue
            px[x, y] = ink[0] if y < 30 else ink[1]

    # 2. Twin oak handles at top, angled back in 3/4 view (y=1..6)
    # Left handle (x=2..5, y=1..6) & Right handle (x=10..13, y=1..6)
    # Grip tops (y=1..3)
    put_row(px, 1, 2, [w[0], w[0], None, None, None, None, None, None, w[0], w[0]])
    put_row(px, 2, 1, [w[0], c[5], c[4], w[0], None, None, None, None, w[0], c[5], c[4], w[0]])
    put_row(px, 3, 1, [w[0], c[4], w[4], w[0], None, None, None, None, w[0], c[4], w[3], w[0]])
    # Angled transition into side rails (y=4..5)
    put_row(px, 4, 2, [w[0], c[5], w[4], w[0], None, None, None, None, w[0], c[4], w[3], w[0]])
    put_row(px, 5, 2, [None, w[0], c[4], w[3], w[0], None, None, w[0], c[4], w[3], w[0], None])

    # 3. Two solid heavy iron/darkwood wheels flanking the lower frame (y=18..25)
    # Left wheel (x=1..3, y=18..25)
    for y in range(18, 26):
        if y in (18, 25):
            px[1, y] = st[0]; px[2, y] = st[0]; px[3, y] = st[0]
        else:
            px[1, y] = st[0]
            px[2, y] = st[4] if y < 21 else (st[3] if y < 23 else st[2])  # Lit top rim of wheel
            px[3, y] = st[1]
    # Wheel axle hub bolt on left wheel
    px[1, 21] = st[0]; px[2, 21] = st[5]

    # Right wheel (x=12..14, y=18..25)
    for y in range(18, 26):
        if y in (18, 25):
            px[12, y] = st[0]; px[13, y] = st[0]; px[14, y] = st[0]
        else:
            px[12, y] = st[1]
            px[13, y] = st[3] if y < 21 else (st[2] if y < 23 else st[1])
            px[14, y] = st[0]
    # Wheel axle hub bolt on right wheel
    px[13, 21] = st[4]; px[14, 21] = st[0]

    # Iron axle rod connecting the wheels behind the frame (y=21, x=4..11)
    for x in range(4, 12):
        px[x, 21] = st[1]
        px[x, 22] = st[0]

    # 4. Stout oak side rails running down from handles to the iron toe (y=6..23)
    # Left rail: x=3..5, Right rail: x=10..12
    for y in range(6, 24):
        # Left oak rail (3px wide: outline, lit top-front face, shaded inner side)
        px[3, y] = w[0]
        px[4, y] = c[5] if y < 12 else (c[4] if y < 18 else w[4])
        px[5, y] = w[3] if y < 15 else w[2]

        # Right oak rail (3px wide: inner outline, lit top-front face, outer outline)
        px[10, y] = w[0]
        px[11, y] = c[4] if y < 12 else (w[4] if y < 18 else w[3])
        px[12, y] = w[0]

    # Central vertical oak spine slat for extra sack support (x=7..8, y=7..22)
    for y in range(7, 23):
        px[7, y] = w[4] if y < 15 else w[3]
        px[8, y] = w[2]

    # 5. Bowed barrel braces (curved crossbars that dip down in the center for 3/4 barrel cradling)
    # Three bowed braces at y=7..9, y=12..14, y=17..19
    for base_y in (7, 12, 17):
        # Outer joints bolted to rails (x=4..5 and x=10..11 at base_y)
        px[4, base_y] = st[4]  # Iron rivet on left rail
        px[11, base_y] = st[3] # Iron rivet on right rail

        # Curved bow dipping 1px lower in the center (x=5..10)
        # Top outline of bowed brace
        px[5, base_y] = w[0]; px[10, base_y] = w[0]
        px[6, base_y] = w[0]; px[7, base_y] = w[0]; px[8, base_y] = w[0]; px[9, base_y] = w[0]

        # Lit top-facing curved surface of the barrel brace
        px[5, base_y + 1] = c[4]
        px[6, base_y + 1] = c[5]
        px[7, base_y + 1] = c[5]
        px[8, base_y + 1] = c[4]
        px[9, base_y + 1] = w[4]
        px[10, base_y + 1] = w[3]

        # Shaded front/underside edge of the bowed brace
        px[5, base_y + 2] = w[0]
        px[6, base_y + 2] = w[3]
        px[7, base_y + 2] = w[2]
        px[8, base_y + 2] = w[2]
        px[9, base_y + 2] = w[1]
        px[10, base_y + 2] = w[0]

        # Bottom outline of the center dip
        px[6, base_y + 3] = w[0]
        px[7, base_y + 3] = w[0]
        px[8, base_y + 3] = w[0]
        px[9, base_y + 3] = w[0]

    # 6. Broad iron loading toe jutting forward at the bottom in 3/4 top-down view (y=22..29, x=2..13)
    # Back vertical iron brackets bolted to bottom of oak rails (y=22..23)
    put_row(px, 22, 3, [st[0], st[4], st[3], st[0], st[2], st[1], st[0], st[3], st[2], st[0]])
    put_row(px, 23, 2, [st[0], st[4], st[3], st[2], st[2], st[2], st[1], st[1], st[2], st[2], st[1], st[0]])

    # Broad horizontal top plane of the iron loading plate (y=24..27, x=2..13)
    # Shows clear 3/4 top surface with top-left specular sheen, rivets, and scraped metal texture
    put_row(px, 24, 2, [st[0], st[5], st[4], st[4], st[3], st[3], st[3], st[2], st[2], st[2], st[1], st[0]])
    put_row(px, 25, 2, [st[0], st[5], st[5], st[4], st[4], st[3], st[3], st[3], st[2], st[2], st[1], st[0]])
    put_row(px, 26, 2, [st[0], st[4], st[5], st[4], st[3], st[3], st[2], st[2], st[2], st[1], st[1], st[0]])

    # Beveled front lip of the loading toe catching bright top light (y=27, x=2..13)
    put_row(px, 27, 2, [st[0], st[6], st[6], st[5], st[5], st[5], st[4], st[4], st[3], st[3], st[2], st[0]])

    # Front thickness of the heavy iron toe plate (y=28, x=2..13) and bottom outline (y=29)
    put_row(px, 28, 2, [st[0], st[2], st[2], st[2], st[1], st[1], st[1], st[1], st[1], st[0], st[0], st[0]])
    put_row(px, 29, 3, [st[0], st[0], st[0], st[0], st[0], st[0], st[0], st[0], st[0], st[0]])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-pretzel-tree": (make_pretzel_tree(), (32, 32)),
        "fa-boot-drip-tray": (make_boot_drip_tray(), (32, 16)),
        "fa-porter-hand-truck": (make_porter_hand_truck(), (16, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")

if __name__ == "__main__":
    main()