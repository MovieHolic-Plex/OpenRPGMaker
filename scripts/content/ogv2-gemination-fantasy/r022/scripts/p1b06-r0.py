import sys
import os
import math
import random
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    rect(img, x0, y, x1, y, color)


def vline(img, x, y0, y1, color):
    rect(img, x, y0, x, y1, color)


def validate_sprite(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode is {img.mode}, expected RGBA")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_map_drawers():
    # 48x32 px: wide low cabinet with bare slate top above three shallow oak drawers,
    # middle drawer extended forward to expose a broad map of blue islands.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    slate = P["kawara"]
    oak = P["cedar"]
    wood = P["wood"]
    brass = P["yellow"]
    cream = P["cream"]
    blue = P["blue"]
    teal = P["teal"]
    ink = P["ink"]

    # Contact shadow under cabinet and extended drawer
    hline(img, 3, 44, 28, ink[1])
    hline(img, 2, 45, 27, ink[0])
    rect(img, 6, 29, 41, 30, ink[1])
    hline(img, 7, 40, 31, ink[1])

    # Bare slate top plane (y=2..11, x=2..45) - ~34% height, 3/4 view
    rect(img, 3, 2, 44, 11, slate[3])
    # Top plane lighting: top-left brighter, bottom-right slightly darker
    rect(img, 3, 3, 43, 9, slate[4])
    rect(img, 4, 3, 28, 6, slate[5])
    # Subtle natural slate surface texture (cleft grain, still bare)
    for sx, sy, sc in [
        (8, 5, slate[4]), (9, 5, slate[4]), (10, 5, slate[4]),
        (14, 4, slate[6]), (15, 4, slate[6]),
        (22, 7, slate[3]), (23, 7, slate[3]), (24, 7, slate[3]),
        (32, 5, slate[4]), (33, 5, slate[4]),
        (37, 8, slate[2]), (38, 8, slate[2]),
        (18, 8, slate[3]), (19, 8, slate[3]),
    ]:
        put(img, sx, sy, sc)

    # Slate top outline & front lip (y=10..11)
    hline(img, 3, 44, 2, slate[0])
    put(img, 2, 3, slate[0])
    put(img, 45, 3, slate[0])
    vline(img, 2, 3, 11, slate[0])
    vline(img, 45, 3, 11, slate[0])
    # Bevel highlight along top-left edge
    hline(img, 3, 40, 3, slate[6])
    vline(img, 3, 3, 9, slate[5])
    # Slate front thickness / overhang lip (y=10..11)
    hline(img, 3, 44, 10, slate[2])
    hline(img, 3, 18, 10, slate[3])
    hline(img, 3, 44, 11, slate[0])

    # Oak cabinet body (x=3..44, y=12..27)
    rect(img, 3, 12, 44, 26, oak[3])
    # Shadow just under slate overhang
    hline(img, 4, 43, 12, wood[1])
    # Outer oak frame outline
    vline(img, 3, 12, 26, wood[0])
    vline(img, 44, 12, 26, wood[0])
    hline(img, 4, 43, 26, wood[0])

    # Left & right vertical stiles of cabinet
    vline(img, 4, 13, 25, oak[4])
    vline(img, 5, 13, 25, oak[3])
    vline(img, 42, 13, 25, oak[2])
    vline(img, 43, 13, 25, wood[2])

    # Cabinet short block feet
    rect(img, 4, 26, 8, 28, wood[2])
    vline(img, 4, 26, 28, wood[0])
    vline(img, 8, 26, 28, wood[0])
    hline(img, 4, 8, 28, wood[0])
    put(img, 5, 27, oak[3])

    rect(img, 39, 26, 43, 28, wood[1])
    vline(img, 39, 26, 28, wood[0])
    vline(img, 43, 26, 28, wood[0])
    hline(img, 39, 43, 28, wood[0])
    put(img, 40, 27, wood[3])

    # Drawer 1 (Top shallow closed oak drawer: x=6..41, y=13..16)
    rect(img, 6, 13, 41, 16, oak[4])
    hline(img, 6, 41, 13, oak[5])
    hline(img, 6, 41, 15, oak[3])
    hline(img, 6, 41, 16, wood[1])  # seam below top drawer
    vline(img, 6, 13, 15, wood[1])
    vline(img, 41, 13, 15, wood[1])
    # Wood grain on top drawer
    hline(img, 10, 15, 14, oak[3])
    hline(img, 29, 35, 14, oak[3])
    # Two flat brass map-drawer pulls + center label frame
    rect(img, 12, 14, 15, 15, brass[3])
    put(img, 12, 14, brass[5])
    put(img, 15, 15, brass[1])
    rect(img, 32, 14, 35, 15, brass[3])
    put(img, 32, 14, brass[5])
    put(img, 35, 15, brass[1])
    rect(img, 22, 14, 25, 15, brass[2])
    hline(img, 23, 24, 14, cream[5])

    # Drawer 3 (Bottom shallow closed oak drawer: x=6..41, y=22..25, partially behind extended drawer)
    rect(img, 6, 22, 41, 25, oak[2])
    hline(img, 6, 41, 25, wood[0])

    # Drawer 2 (Middle drawer EXTENDED forward! Slides out from y=17 down to y=29)
    # Dark recess cavity at cabinet face where drawer slid out
    hline(img, 6, 41, 17, wood[0])

    # Extended drawer side rails (x=6..7 on left, x=40..41 on right, y=17..26)
    # Left oak side wall
    vline(img, 5, 18, 28, wood[0])
    vline(img, 6, 17, 26, oak[5])
    vline(img, 7, 17, 26, wood[2])
    # Right oak side wall
    vline(img, 40, 17, 26, wood[2])
    vline(img, 41, 17, 26, oak[3])
    vline(img, 42, 18, 28, wood[0])

    # Broad map sheet inside the extended middle drawer (x=8..39, y=18..25)
    rect(img, 8, 18, 39, 25, cream[5])
    # Top shadow cast by upper cabinet rail onto back of map
    hline(img, 8, 39, 18, cream[2])
    hline(img, 8, 39, 19, cream[4])
    # Bright lit parchment center & subtle border grid lines
    rect(img, 9, 20, 38, 24, cream[6])
    vline(img, 8, 19, 25, cream[3])
    vline(img, 39, 19, 25, cream[3])
    hline(img, 8, 39, 25, cream[4])

    # Faint nautical compass / rhumb tick lines on parchment
    put(img, 10, 24, cream[3])
    put(img, 10, 23, cream[2])
    put(img, 11, 24, cream[3])
    for gx in (18, 27, 35):
        put(img, gx, 19, cream[3])
        put(img, gx, 25, cream[3])

    # Blue islands mapped across the broad parchment!
    # Large western archipelago island (x=12..19, y=20..24)
    island1 = [
        (13, 20), (14, 20), (15, 20),
        (12, 21), (13, 21), (14, 21), (15, 21), (16, 21), (17, 21),
        (12, 22), (13, 22), (14, 22), (15, 22), (16, 22), (18, 22),
        (14, 23), (15, 23), (16, 23), (17, 23),
        (15, 24), (16, 24),
    ]
    # Central crescent island chain (x=21..27, y=19..24)
    island2 = [
        (23, 19), (24, 19),
        (22, 20), (23, 20), (24, 20), (25, 20),
        (21, 21), (22, 21), (23, 21),
        (22, 22), (23, 22), (24, 22), (26, 22),
        (24, 23), (25, 23), (26, 23),
        (25, 24),
    ]
    # Eastern broad island + islets (x=30..37, y=20..24)
    island3 = [
        (31, 20), (32, 20), (33, 20), (36, 20),
        (30, 21), (31, 21), (32, 21), (33, 21), (34, 21), (36, 21), (37, 21),
        (31, 22), (32, 22), (33, 22), (34, 22), (35, 22),
        (32, 23), (33, 23), (34, 23), (37, 23),
        (33, 24), (34, 24),
    ]

    all_islands = set(island1 + island2 + island3)
    # Pale coastal water ring around islands
    for ix, iy in list(all_islands):
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = ix + dx, iy + dy
            if 9 <= nx <= 38 and 19 <= ny <= 25 and (nx, ny) not in all_islands:
                put(img, nx, ny, blue[5])

    # Paint blue islands with rich multi-shade blue cartography
    for ix, iy in all_islands:
        # Coastline darker blue, interior lighter vibrant blue
        neighbors = sum(1 for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)] if (ix + dx, iy + dy) in all_islands)
        if neighbors == 4:
            put(img, ix, iy, blue[4])
        elif iy <= 20:
            put(img, ix, iy, blue[2])
        else:
            put(img, ix, iy, blue[3])
    # Accent deep blue coastline dots for crisp 1x readability
    for ix, iy in [(12, 22), (16, 24), (21, 21), (26, 23), (30, 21), (34, 24), (37, 21)]:
        put(img, ix, iy, blue[1])

    # Front face of the extended middle oak drawer (x=6..41, y=26..29)
    hline(img, 6, 41, 26, oak[5])  # top thickness lip of drawer front
    rect(img, 6, 27, 41, 28, oak[4])
    hline(img, 26, 41, 28, oak[3])  # right side slightly shaded
    hline(img, 6, 41, 29, wood[0])  # bottom outline of extended drawer
    vline(img, 5, 26, 29, wood[0])
    vline(img, 42, 26, 29, wood[0])

    # Brass pulls & central card holder on extended middle drawer front
    rect(img, 12, 27, 15, 28, brass[3])
    put(img, 12, 27, brass[5])
    put(img, 15, 28, brass[1])

    rect(img, 32, 27, 35, 28, brass[3])
    put(img, 32, 27, brass[5])
    put(img, 35, 28, brass[1])

    rect(img, 22, 27, 25, 28, brass[2])
    hline(img, 23, 24, 27, cream[6])

    return img


def draw_binding_sewing_frame():
    # 32x32 px: Bookbinding sewing frame in 3/4 top-down view.
    # Baseboard platform with two vertical threaded oak posts supporting a raised oak crossbar;
    # three wide linen tapes descend from the crossbar down over the ridged folded spine
    # of a thick cream page block facing forward on the baseboard.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    oak = P["cedar"]
    wood = P["wood"]
    cream = P["cream"]
    linen = P["kinari"]
    white = P["white"]
    brass = P["yellow"]
    ink = P["ink"]

    # Soft contact shadow beneath baseboard
    hline(img, 3, 28, 30, ink[1])
    hline(img, 2, 29, 29, ink[0])

    # Baseboard top plane (3/4 perspective: x=2..29, y=15..25)
    rect(img, 3, 15, 28, 25, oak[3])
    rect(img, 3, 16, 27, 23, oak[4])
    hline(img, 3, 24, 16, oak[5])  # top-left highlight
    # Wood plank grain on baseboard top
    hline(img, 4, 9, 19, oak[3])
    hline(img, 24, 28, 21, oak[2])
    # Slot channel along front of baseboard where linen tapes anchor (x=7..24, y=24)
    hline(img, 7, 24, 24, wood[0])

    # Baseboard outline & front thickness face (y=26..28)
    hline(img, 3, 28, 15, wood[0])
    vline(img, 2, 16, 28, wood[0])
    vline(img, 29, 16, 28, wood[0])
    hline(img, 3, 28, 25, oak[5])  # front top bevel
    rect(img, 3, 26, 28, 27, oak[3])
    rect(img, 18, 26, 28, 27, oak[2])  # right side shade
    hline(img, 3, 28, 28, wood[0])

    # Tucked tape wedges visible in front slot beneath baseboard lip
    for tx in (9, 15, 21):
        rect(img, tx, 26, tx + 2, 27, linen[2])
        hline(img, tx, tx + 2, 26, linen[3])

    # Thick cream page block resting on baseboard (x=7..24)
    # Top plane of page block (y=13..18): creamy flat paper surface
    rect(img, 8, 13, 23, 18, cream[5])
    rect(img, 8, 13, 21, 16, cream[6])  # bright top-left light on paper top
    hline(img, 8, 23, 12, cream[1])     # back edge outline of page block
    vline(img, 7, 13, 23, cream[0])     # left outline of page block
    vline(img, 24, 13, 23, cream[0])    # right outline of page block
    # Subtle page sheet lines on right/back edge
    vline(img, 23, 14, 18, cream[4])

    # Cast shadow of page block onto baseboard right side
    vline(img, 25, 17, 24, wood[2])

    # Ridged folded spine of the thick cream page block facing forward (x=8..23, y=18..23)
    # 4 stacked folded signatures creating unmistakable horizontal ridges!
    hline(img, 8, 23, 18, cream[6])  # top fold crest highlight
    hline(img, 8, 23, 19, cream[3])  # signature groove 1
    hline(img, 8, 23, 20, cream[5])  # signature ridge 2
    hline(img, 8, 23, 21, cream[2])  # signature groove 2
    hline(img, 8, 23, 22, cream[5])  # signature ridge 3
    hline(img, 8, 23, 23, cream[1])  # bottom shadow resting on baseboard
    # Slight right-side shading on page block spine for 3D volume
    for sy in (18, 20, 22):
        hline(img, 20, 23, sy, cream[4])
    for sy in (19, 21):
        hline(img, 20, 23, sy, cream[1])

    # Two vertical threaded wooden screw posts rising from baseboard (x=4..6 and x=25..27)
    for px, shade_bias in [(4, 0), (25, -1)]:
        # Post base nut on baseboard (y=16..18)
        rect(img, px - 1, 16, px + 3, 18, wood[2])
        hline(img, px, px + 2, 16, oak[4])
        # Threaded screw shaft (y=2..16)
        vline(img, px, 2, 16, wood[0])
        vline(img, px + 2, 2, 16, wood[0])
        for py in range(2, 16):
            if py % 2 == 0:
                put(img, px + 1, py, oak[5 + shade_bias])
                put(img, px, py, wood[2])
            else:
                put(img, px + 1, py, oak[3 + shade_bias])
                put(img, px + 2, py, wood[0])
        # Top rounded finial of post
        hline(img, px, px + 2, 1, wood[0])
        put(img, px + 1, 2, oak[5])

        # Brass/oak wing-nut collar right under the crossbar (y=8..9)
        hline(img, px - 1, px + 3, 8, brass[4])
        hline(img, px - 1, px + 3, 9, brass[2])
        put(img, px - 1, 8, brass[1])
        put(img, px + 3, 9, brass[0])

    # Raised oak crossbar (y=4..7, spanning x=2..29 across both posts)
    # Top plane of crossbar (y=4..5)
    hline(img, 2, 29, 3, wood[0])
    hline(img, 3, 28, 4, oak[5])
    hline(img, 3, 20, 4, oak[6])  # top-left bright highlight
    # Front face of crossbar (y=5..6)
    hline(img, 3, 28, 5, oak[4])
    hline(img, 3, 28, 6, oak[3])
    hline(img, 20, 28, 6, oak[2])
    hline(img, 2, 29, 7, wood[0])
    vline(img, 2, 4, 6, wood[0])
    vline(img, 29, 4, 6, wood[0])

    # Three wide linen tapes (3 px wide each, at x=9..11, 15..17, 21..23)
    # Wrapping over the raised oak crossbar, descending tautly to the page block,
    # and running straight down across the ridged folded spine into the baseboard slot!
    tape_xs = [9, 15, 21]
    for tx in tape_xs:
        # Loop wrapped over the top & front of the oak crossbar (y=4..7)
        hline(img, tx, tx + 2, 4, linen[5])
        hline(img, tx, tx + 2, 5, linen[4])
        hline(img, tx, tx + 2, 6, linen[3])
        hline(img, tx, tx + 2, 7, linen[1])  # under-bar shadow
        # Brass tack / tension pin on crossbar loop
        put(img, tx + 1, 5, brass[4])

        # Free vertical descent from crossbar to top of page block spine (y=8..17)
        for ty in range(8, 18):
            put(img, tx, ty, linen[4])      # lit left edge of tape
            put(img, tx + 1, ty, linen[5])  # bright woven center
            put(img, tx + 2, ty, linen[2])  # shaded right edge of tape
            # Subtle woven linen cross-thread texture
            if ty % 2 == 1:
                put(img, tx + 1, ty, linen[4])
        # Tape side outlines where descending through air (y=8..12)
        vline(img, tx - 1, 8, 12, linen[0])
        vline(img, tx + 3, 8, 12, linen[0])

        # Tape descending tightly down across the ridged folded spine (y=18..24)
        for ty in range(18, 25):
            put(img, tx, ty, linen[4])
            put(img, tx + 1, ty, linen[5])
            put(img, tx + 2, ty, linen[3])
            # Kettle/sewing thread stitches crossing horizontally over the tape at signature ridges!
            if ty in (19, 21, 23):
                hline(img, tx, tx + 2, ty, white[6])
                put(img, tx - 1, ty, cream[1])
                put(img, tx + 3, ty, cream[1])

    return img


def draw_map_tube_quiver():
    # 32x48 px: A deep square wicker hamper holds three broad leather map tubes
    # at different angles, with flat copper end caps rising above its braided front rim.
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    wicker = P["straw"]
    oak = P["cedar"]
    wood = P["wood"]
    leather1 = P["cha"]       # rich chestnut leather
    leather2 = P["floorwood"] # warm saddle tan leather
    leather3 = P["wood"]      # deep oxblood/mahogany leather
    copper = P["aka"]         # burnished pinkish-orange copper
    copper_hi = P["orange"]
    ink = P["ink"]

    # Soft contact shadow under square wicker hamper
    rect(img, 5, 44, 27, 45, ink[1])
    hline(img, 4, 27, 43, ink[0])
    hline(img, 6, 25, 46, ink[1])

    # Back rim & dark interior opening of the square wicker hamper (3/4 top plane: x=4..27, y=15..23)
    # Outer back braided rim (y=15..17)
    hline(img, 5, 26, 15, wicker[0])
    hline(img, 5, 26, 16, wicker[4])
    hline(img, 5, 26, 17, wicker[2])
    # Left & right side rims converging forward (y=16..22)
    vline(img, 4, 16, 22, wicker[0])
    vline(img, 5, 16, 22, wicker[4])
    vline(img, 6, 17, 22, wicker[2])

    vline(img, 27, 16, 22, wicker[0])
    vline(img, 26, 16, 22, wicker[3])
    vline(img, 25, 17, 22, wicker[1])

    # Deep dark hamper interior cavity (x=7..24, y=17..22)
    rect(img, 7, 17, 24, 22, wood[0])
    hline(img, 7, 24, 18, wood[1])

    # Helper to draw an angled broad cylindrical leather map tube with a flat circular/elliptical copper end cap
    def draw_tube(cx_top, cy_top, dx_per_y, y_end, radius, l_ramp, cap_tilt):
        # Draw leather cylinder body from cy_top+2 down to y_end
        for y in range(cy_top + 1, y_end + 1):
            dy = y - cy_top
            cx = cx_top + dx_per_y * dy
            x0 = int(round(cx - radius))
            x1 = int(round(cx + radius))
            w = max(1, x1 - x0)
            for x in range(x0, x1 + 1):
                rel = (x - x0) / float(w)
                if x == x0 or x == x1:
                    col = l_ramp[0]  # material dark outline
                elif rel < 0.28:
                    col = l_ramp[4]
                elif rel < 0.52:
                    col = l_ramp[5]  # cylindrical specular highlight toward top-left
                elif rel < 0.78:
                    col = l_ramp[3]
                else:
                    col = l_ramp[1]  # right side core shadow
                put(img, x, y, col)

            # Stitched leather seam / strap ring partway down tube
            if dy in (7, 12):
                for x in range(x0 + 1, x1):
                    put(img, x, y, l_ramp[2])
                if x0 + 2 < x1:
                    put(img, x0 + 2, y, l_ramp[6] if len(l_ramp) > 6 else l_ramp[5])

        # Draw flat copper end cap at top of tube (3/4 top-down flat disc + short copper collar)
        cx_i = int(round(cx_top))
        rx = radius
        # Copper collar band around top of tube (cy_top+1 .. cy_top+3)
        for cy in range(cy_top + 1, cy_top + 4):
            x0 = cx_i - rx
            x1 = cx_i + rx
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    put(img, x, cy, copper[0])
                elif x == x0 + 1:
                    put(img, x, cy, copper[5])
                elif x <= cx_i:
                    put(img, x, cy, copper[6])
                elif x < x1 - 1:
                    put(img, x, cy, copper[4])
                else:
                    put(img, x, cy, copper[2])
            # Bottom lip outline of copper collar
            if cy == cy_top + 3:
                for x in range(x0 + 1, x1):
                    put(img, x, cy, copper[1])

        # Flat circular copper end-cap top plane (3/4 foreshortened ellipse, 4px tall: cy_top-2 .. cy_top+1)
        for ey in range(-2, 2):
            py = cy_top + ey
            # Narrower at top/bottom of ellipse
            trim = 1 if ey in (-2, 1) else 0
            x0 = cx_i - rx + trim
            x1 = cx_i + rx - trim
            for x in range(x0, x1 + 1):
                if ey == -2 or x == x0 or x == x1:
                    put(img, x, py, copper[0])
                elif ey == 1:
                    # Front edge bevel of flat copper cap
                    put(img, x, py, copper[6] if x <= cx_i else copper[4])
                else:
                    # Flat top metallic sheen (top-left bright, bottom-right warm copper)
                    if x < cx_i and ey == -1:
                        put(img, x, py, copper[7])
                    elif x <= cx_i + 1:
                        put(img, x, py, copper[6])
                    else:
                        put(img, x, py, copper[5])
        # Center brass/copper rivet button on flat cap
        put(img, cx_i + cap_tilt, cy_top - 1, copper_hi[5])
        put(img, cx_i + cap_tilt + 1, cy_top, copper[3])

    # Draw the THREE broad leather map tubes at clearly distinct angles!
    # Tube 1 (Back-center-right, tallest, leaning slightly right/back): rises up to y=4
    draw_tube(cx_top=17.5, cy_top=5, dx_per_y=-0.12, y_end=22, radius=3, l_ramp=leather3, cap_tilt=0)

    # Tube 2 (Left broad tube, tilted distinctly leftward out over left side): rises to y=8
    draw_tube(cx_top=9.0, cy_top=9, dx_per_y=0.28, y_end=23, radius=3, l_ramp=leather1, cap_tilt=-1)

    # Tube 3 (Front-right broad tube, tilted distinctly rightward): rises to y=10
    draw_tube(cx_top=23.0, cy_top=10, dx_per_y=-0.25, y_end=23, radius=3, l_ramp=leather2, cap_tilt=0)

    # Now draw the FRONT of the deep square wicker hamper overlapping the lower tubes!
    # Braided front rim (x=4..27, y=21..24)
    hline(img, 5, 26, 21, wicker[0])  # inner back outline of front rim
    for x in range(4, 28):
        if x in (4, 27):
            put(img, x, 22, wicker[0])
            put(img, x, 23, wicker[0])
            put(img, x, 24, wicker[0])
        else:
            # Diagonal twisted rope braid pattern along front rim
            phase = (x % 3)
            if phase == 0:
                put(img, x, 22, wicker[5])
                put(img, x, 23, wicker[4])
            elif phase == 1:
                put(img, x, 22, wicker[4])
                put(img, x, 23, wicker[3])
            else:
                put(img, x, 22, wicker[2])
                put(img, x, 23, wicker[1])
            # Right side rim slightly darker
            if x >= 21 and phase != 2:
                put(img, x, 23, wicker[2])
            put(img, x, 24, wicker[0])  # shadow groove under braided rim

    # Deep square wicker hamper front body (x=5..26, y=25..43)
    # Left & right thick corner reed posts for square structure
    for y in range(25, 43):
        put(img, 5, y, wicker[0])
        put(img, 6, y, wicker[4] if y % 2 == 0 else wicker[5])
        put(img, 7, y, wicker[3])

        put(img, 24, y, wicker[1])
        put(img, 25, y, wicker[2] if y % 2 == 0 else wicker[1])
        put(img, 26, y, wicker[0])

    # Woven basketwork front face (x=8..23, y=25..41)
    # Basketweave checkerboard of horizontal & vertical reed bundles, lit from top-left
    for y in range(25, 42):
        wy = (y - 25) // 2
        row_top = ((y - 25) % 2 == 0)
        for x in range(8, 24):
            wx = (x - 8) // 2
            col_left = ((x - 8) % 2 == 0)
            # Determine lighting zone across square front face (left/center bright, right shaded)
            if x < 14:
                base = 4
            elif x < 20:
                base = 3
            else:
                base = 2

            if (wx + wy) % 2 == 0:
                # Horizontal over-reed
                shade = base + (1 if row_top else -1)
            else:
                # Vertical under-reed
                shade = base + (0 if col_left else -1)

            # Cast shadow right below the braided front rim
            if y == 25:
                shade = min(shade, 1)
            shade = max(1, min(5, shade))
            put(img, x, y, wicker[shade])

    # Mid-body reinforcing woven band across hamper (y=33..34) for extra craftsmanship detail
    for x in range(6, 26):
        sh = 4 if x < 18 else 3
        put(img, x, 33, wicker[sh + 1 if (x % 2 == 0) else sh])
        put(img, x, 34, wicker[1 if x >= 18 else 2])

    # Braided bottom base rim of wicker hamper (x=5..26, y=42..43)
    for x in range(6, 26):
        put(img, x, 42, wicker[4 if (x < 17 and x % 2 == 0) else (3 if x < 20 else 2)])
        put(img, x, 43, wicker[0])
    put(img, 5, 42, wicker[0])
    put(img, 26, 42, wicker[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-map-drawers": (draw_map_drawers(), (48, 32)),
        "fa-binding-sewing-frame": (draw_binding_sewing_frame(), (32, 32)),
        "fa-map-tube-quiver": (draw_map_tube_quiver(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size {img.size} != expected {expected_size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()