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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(draw, x1, y1, x2, y2, color):
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_hinged_atlas():
    """
    fa-library-hinged-atlas: 32x16 px.
    A floor atlas opens into two round indigo pages joined by a short brass hinge,
    with cream page blocks and a single gold crescent on one page.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    navy = PAL["navy"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # Column vertical bounds (y_top, y_bot) for a 14x9 3/4-perspective round page lobe
    # Local dx in 0..13
    col_bounds = {
        0: (4, 6),
        1: (3, 7),
        2: (2, 8),
        3: (2, 8),
        4: (1, 9),
        5: (1, 9),
        6: (1, 9),
        7: (1, 9),
        8: (1, 9),
        9: (1, 9),
        10: (2, 8),
        11: (2, 8),
        12: (3, 7),
        13: (4, 6),
    }

    # 1. Soft opaque contact shadow beneath both round lobes & center hinge
    for lobe_x0 in (1, 17):
        for dx, (_, yb) in col_bounds.items():
            x = lobe_x0 + dx
            if 2 <= dx <= 11:
                sy = yb + 5
                if sy <= 14:
                    col = asphalt[0] if 4 <= dx <= 9 else asphalt[1]
                    put(img, x, sy, col)
            elif dx in (1, 12):
                put(img, x, yb + 4, asphalt[1])
    hline(img, 13, 18, 12, asphalt[1])
    hline(img, 14, 17, 11, ink[0])
    hline(img, 15, 16, 10, ink[0])

    # 2. Draw front thickness (cream page blocks + lower indigo board) and top indigo pages
    for lobe_idx, lobe_x0 in enumerate((1, 17)):
        for dx in range(14):
            x = lobe_x0 + dx
            yt, yb = col_bounds[dx]

            # Front 3/4 thickness below top plane
            if dx in (0, 13):
                # Outer cover board rim wrapping down
                put(img, x, yb + 1, navy[0])
                put(img, x, yb + 2, navy[0])
                put(img, x, yb + 3, navy[0])
            else:
                # 3px thick cream page block + 1px bottom indigo cover board
                if dx == 1:
                    c1, c2, c3 = cream[4], cream[2], cream[3]
                elif dx <= 5:
                    c1, c2, c3 = cream[6], cream[4], cream[5]
                elif dx <= 8:
                    c1, c2, c3 = cream[5], cream[3], cream[4]
                elif dx <= 10:
                    c1, c2, c3 = cream[4], cream[2], cream[3]
                else:
                    c1, c2, c3 = cream[2], cream[1], cream[1]

                put(img, x, yb + 1, c1)
                put(img, x, yb + 2, c2)
                put(img, x, yb + 3, c3)

                # Crisp dark cream outline on outer stepped corners of page block
                if dx == 1:
                    put(img, x, yb + 3, cream[0])
                if dx == 12:
                    put(img, x, yb + 2, cream[0])
                    put(img, x, yb + 3, cream[0])

                # Bottom heavy indigo cover board beneath page block
                b_col = navy[1] if (3 <= dx <= 7 and lobe_idx == 0) or (3 <= dx <= 6 and lobe_idx == 1) else navy[0]
                put(img, x, yb + 4, b_col)

            # Top plane of the round indigo page
            for y in range(yt, yb + 1):
                is_top_edge = (y == yt)
                is_bot_edge = (y == yb)
                is_outer_x = (dx == 0 or dx == 13)
                # Also check neighbor columns to form a continuous 1px outline around the oval
                left_yt, left_yb = col_bounds.get(dx - 1, (99, -1))
                right_yt, right_yb = col_bounds.get(dx + 1, (99, -1))
                is_outline = (
                    is_top_edge
                    or is_bot_edge
                    or is_outer_x
                    or y < left_yt
                    or y > left_yb
                    or y < right_yt
                    or y > right_yb
                )

                if is_outline:
                    # Darkest indigo outline; slightly softer navy[1] on upper-left inner rim transitions
                    if is_bot_edge and 3 <= dx <= 10:
                        put(img, x, y, navy[0])
                    else:
                        put(img, x, y, navy[0])
                else:
                    # Smooth top-left to bottom-right indigo lighting across the round page
                    dist_tl = (dx - 3.5) * 0.65 + (y - 3.0) * 1.0
                    if dist_tl < 1.8:
                        put(img, x, y, navy[4])
                    elif dist_tl < 4.8:
                        put(img, x, y, navy[3])
                    elif dist_tl < 7.2:
                        put(img, x, y, navy[2])
                    else:
                        put(img, x, y, navy[1])

    # Subtle top-left specular arc inside both indigo pages
    for lx in (1, 17):
        put(img, lx + 4, 2, navy[5])
        put(img, lx + 5, 2, navy[5])
        put(img, lx + 3, 3, navy[4])
        put(img, lx + 2, 4, navy[4])

    # Right indigo page only: subtle indigo-only atlas graticule/chart arcs (no gold)
    for rx, ry, col in [
        (21, 3, navy[4]), (22, 3, navy[4]), (23, 4, navy[4]), (24, 4, navy[3]),
        (25, 5, navy[3]), (26, 5, navy[3]), (22, 5, navy[4]), (23, 5, navy[4]),
        (24, 6, navy[3]), (21, 6, navy[2]), (25, 3, navy[2]), (27, 6, navy[2]),
        (23, 7, navy[2]), (24, 7, navy[1]),
    ]:
        put(img, rx, ry, col)

    # Left indigo page: a single crisp gold crescent moon
    crescent_pixels = [
        (7, 3, yellow[4]), (8, 3, yellow[3]), (9, 3, yellow[2]),
        (6, 4, yellow[5]), (7, 4, yellow[3]),
        (5, 5, yellow[5]), (6, 5, yellow[4]),
        (6, 6, yellow[4]), (7, 6, yellow[3]),
        (7, 7, yellow[3]), (8, 7, yellow[4]), (9, 7, yellow[2]),
    ]
    # Deep indigo pocket inside crescent for crisp contrast
    for ix, iy in [(8, 4), (7, 5), (8, 5), (8, 6)]:
        put(img, ix, iy, navy[1])
    for cx, cy, col in crescent_pixels:
        put(img, cx, cy, col)

    # 3. Short brass hinge joining the two round indigo pages across x=12..19, y=3..8
    # Dark cleft directly under hinge
    vline(img, 15, 8, 9, ink[0])
    vline(img, 16, 8, 9, ink[0])

    # Hinge outline (brass ramp darkest: yellow[0])
    hline(img, 15, 16, 3, yellow[0])
    hline(img, 13, 18, 4, yellow[0])
    hline(img, 12, 19, 5, yellow[0])
    hline(img, 13, 18, 6, yellow[0])
    hline(img, 14, 17, 7, yellow[0])
    hline(img, 15, 16, 8, yellow[0])

    # Left brass strap & rivet
    put(img, 14, 4, yellow[4])
    put(img, 13, 5, yellow[5])  # lit rivet
    put(img, 14, 5, yellow[3])
    put(img, 14, 6, yellow[2])

    # Right brass strap & rivet
    put(img, 17, 4, yellow[3])
    put(img, 17, 5, yellow[3])
    put(img, 18, 5, yellow[4])  # rivet
    put(img, 17, 6, yellow[1])

    # Central short brass hinge barrel (2 knuckles)
    put(img, 15, 4, yellow[5])
    put(img, 16, 4, yellow[3])
    put(img, 15, 5, yellow[2])
    put(img, 16, 5, yellow[1])
    put(img, 15, 6, yellow[4])
    put(img, 16, 6, yellow[2])
    put(img, 15, 7, yellow[2])
    put(img, 16, 7, yellow[1])

    return img


def draw_stair_spines():
    """
    fa-library-stair-spines: 32x32 px.
    Three upright encyclopedias decrease sharply in height across a low oak rack,
    with rounded red spines and bright page tops.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under the low oak rack
    hline(img, 3, 29, 30, asphalt[1])
    hline(img, 4, 8, 30, asphalt[0])
    hline(img, 24, 28, 30, asphalt[0])
    hline(img, 7, 25, 29, asphalt[0])

    # 2. Low oak rack background/base structure (x=2..30, y=17..29)
    # Left upright oak post (x=2..4, y=17..29)
    rect(draw, 2, 17, 4, 29, wood[0])
    # Top plane of left post (y=18..19)
    put(img, 3, 18, cedar[5])
    put(img, 3, 19, cedar[4])
    put(img, 3, 20, cedar[2])
    # Front face of left post (y=21..28)
    vline(img, 3, 21, 25, cedar[4])
    put(img, 3, 21, cedar[5])

    # Right upright oak post (x=28..30, y=17..29)
    rect(draw, 28, 17, 30, 29, wood[0])
    # Top plane of right post (y=18..19)
    put(img, 29, 18, cedar[4])
    put(img, 29, 19, cedar[3])
    put(img, 29, 20, cedar[1])
    # Front face of right post (y=21..28)
    vline(img, 29, 21, 25, cedar[2])
    put(img, 29, 21, cedar[3])

    # Shelf deck & front oak retaining rail (x=2..30, y=24..28)
    rect(draw, 2, 24, 30, 28, wood[0])
    hline(img, 3, 29, 25, cedar[4])  # shelf deck / upper lip bevel
    hline(img, 3, 29, 26, cedar[5])  # bright top edge of front oak rail
    hline(img, 18, 29, 26, cedar[4])  # right side slightly darker
    hline(img, 3, 29, 27, cedar[3])  # oak rail front grain
    # Subtle oak woodgrain streaks & joinery pegs
    for gx, col in [(6, cedar[4]), (7, cedar[4]), (13, cedar[2]), (14, cedar[2]), (21, cedar[2]), (25, cedar[1])]:
        put(img, gx, 27, col)
    put(img, 3, 27, yellow[3])   # brass corner pin left
    put(img, 29, 27, yellow[2])  # brass corner pin right

    # Low oak corner bracket feet (x=2..6 and x=26..30, y=28..29)
    rect(draw, 2, 28, 6, 29, wood[0])
    hline(img, 3, 5, 28, cedar[2])
    rect(draw, 26, 28, 30, 29, wood[0])
    hline(img, 27, 29, 28, wood[3])

    # 3. Three upright encyclopedias decreasing sharply in height (stair-stepped by 5px each)
    # Each book spans 9px (x0..x0+8), sharing 1px dark red[0] crease at x=12 and x=20
    books = [
        {"x0": 4, "y_top": 2, "bands": [12, 20], "cast_shadow": False},
        {"x0": 12, "y_top": 7, "bands": [16, 21], "cast_shadow": True},
        {"x0": 20, "y_top": 12, "bands": [21], "cast_shadow": True},
    ]

    for b in books:
        x0 = b["x0"]
        yt = b["y_top"]
        # Top plane depth = 6px (yt .. yt+6), rounded spine curves forward +1px in center columns
        y_sp_side = yt + 6
        y_bot_side = 24

        # Vertical outer borders / seams of the book
        vline(img, x0, yt, y_bot_side, red[0])
        vline(img, x0 + 8, yt, y_bot_side, red[0])

        # Back edge outline at yt: red board corners + dark cream page-block back edge
        put(img, x0 + 1, yt, red[0])
        hline(img, x0 + 2, x0 + 6, yt, cream[0])
        put(img, x0 + 7, yt, red[0])

        # Left and right red hardcover board rims along the top plane (yt+1 .. yt+5)
        for y in range(yt + 1, yt + 6):
            put(img, x0 + 1, y, red[3] if y < yt + 4 else red[4])
            put(img, x0 + 7, y, red[2] if y < yt + 4 else red[1])

        # Bright page top interior (x0+2 .. x0+6, yt+1 .. yt+6)
        for dx in range(2, 7):
            x = x0 + dx
            # Center columns (dx=3,4,5) extend 1px further forward into the curved spine pocket
            y_page_end = yt + 6 if 3 <= dx <= 5 else yt + 5
            for y in range(yt + 1, y_page_end + 1):
                if b["cast_shadow"] and dx == 2:
                    # Cast shadow from taller left neighbor book
                    col = cream[3] if y <= yt + 3 else cream[4]
                elif y == y_page_end:
                    # Slight crease highlight/shadow right behind spine headcap
                    col = cream[4] if dx >= 5 else cream[5]
                else:
                    # Crisp bright cream & white page leaf striations
                    if dx in (2, 3) and y <= yt + 3:
                        col = white[6]
                    elif dx == 4:
                        col = cream[6] if (y - yt) % 2 == 1 else white[6]
                    elif dx == 5:
                        col = cream[5] if (y - yt) % 2 == 1 else cream[6]
                    else:
                        col = cream[4] if y >= yt + 3 else cream[5]
                put(img, x, y, col)

        # Rounded red spine front face + curved top headcap & curved bottom edge
        # Cylindrical shading profile across dx = 1..7
        spine_shades = {
            1: red[2],
            2: red[4],
            3: red[4],
            4: red[3],
            5: red[2],
            6: red[1],
            7: maple[1],
        }
        headcap_shades = {
            1: red[3],
            2: red[5],
            3: red[5],
            4: red[4],
            5: red[3],
            6: red[2],
            7: red[1],
        }

        for dx in range(1, 8):
            x = x0 + dx
            # Rounded forward bulge: +1px lower in center columns dx=2..6 (and strongest in 3..5)
            curve = 1 if 3 <= dx <= 5 else 0
            ys_top = y_sp_side + curve
            ys_bot = y_bot_side + curve

            # Top rim of the rounded red spine (headcap)
            put(img, x, ys_top, headcap_shades[dx])

            # Main vertical cylindrical body of the spine
            for y in range(ys_top + 1, ys_bot):
                base_c = spine_shades[dx]
                # Upper-left specular gleam on rounded spine
                if dx == 2 and ys_top + 1 <= y <= ys_top + 3:
                    base_c = red[5]
                put(img, x, y, base_c)

            # Rounded bottom outline resting in the oak rack cradle
            put(img, x, ys_bot, red[0])

        # Curved gold encyclopedia spine bands following the +1px cylinder curve
        gold_profile = {
            1: yellow[2],
            2: yellow[4],
            3: yellow[5],
            4: yellow[4],
            5: yellow[3],
            6: yellow[2],
            7: yellow[1],
        }
        for by in b["bands"]:
            for dx in range(1, 8):
                x = x0 + dx
                curve = 1 if 3 <= dx <= 5 else 0
                gy = by + curve
                put(img, x, gy, gold_profile[dx])
                # 1px dark crimson rib shadow under each raised gold band
                if gy + 1 < y_bot_side + curve:
                    shadow_c = red[2] if dx in (2, 3) else (red[1] if dx in (1, 4, 5) else red[0])
                    put(img, x, gy + 1, shadow_c)

    # Subtle raised crimson rib in the middle of tallest book (Book 1)
    for dx in range(1, 8):
        curve = 1 if 3 <= dx <= 5 else 0
        ry = 16 + curve
        rib_c = red[5] if dx in (2, 3) else (red[4] if dx == 4 else (red[3] if dx in (1, 5) else red[1]))
        put(img, 4 + dx, ry, rib_c)

    return img


def draw_reading_saddle():
    """
    fa-library-reading-saddle: 32x32 px.
    A broad russet saddle rests on a low four-footed stool,
    with an open picture book propped against its raised front horn.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    aka = PAL["aka"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    green = PAL["green"]
    blue = PAL["blue"]
    red = PAL["red"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under all four stool feet & low stool span
    # Back-left foot shadow pad
    hline(img, 3, 5, 27, asphalt[0])
    put(img, 2, 26, asphalt[1])
    # Back-right foot shadow pad
    hline(img, 26, 28, 27, asphalt[0])
    put(img, 29, 26, asphalt[1])
    # Center under-stool ambient shadow
    hline(img, 6, 25, 28, asphalt[1])
    hline(img, 8, 23, 29, asphalt[1])
    # Front-left & front-right foot contact shadows
    hline(img, 7, 10, 30, asphalt[0])
    put(img, 6, 30, asphalt[1])
    put(img, 11, 30, asphalt[1])
    hline(img, 21, 24, 30, asphalt[0])
    put(img, 20, 30, asphalt[1])
    put(img, 25, 30, asphalt[1])

    # 2. Low four-footed wooden stool (y=19..29)
    # Back-left foot (x=3..5, y=20..26) - stepped higher for 3/4 depth
    rect(draw, 3, 20, 5, 26, wood[0])
    vline(img, 4, 21, 25, wood[4])
    put(img, 4, 21, wood[5])
    # Keep x=6 open below y=23 so back-left and front-left feet separate cleanly

    # Back-right foot (x=26..28, y=20..26) - stepped higher for 3/4 depth
    rect(draw, 26, 20, 28, 26, wood[0])
    vline(img, 27, 21, 25, wood[3])
    put(img, 27, 21, wood[4])

    # Stool upper frame/plank ends peeking beneath saddle wings & front crossbar stretcher
    rect(draw, 4, 20, 10, 23, wood[0])
    hline(img, 5, 9, 21, wood[5])
    hline(img, 5, 9, 22, wood[3])

    rect(draw, 21, 20, 27, 23, wood[0])
    hline(img, 22, 26, 21, wood[4])
    hline(img, 22, 26, 22, wood[2])

    # Sturdy low horizontal stretcher rail joining front legs (x=10..21, y=24..25)
    rect(draw, 10, 23, 21, 25, wood[0])
    hline(img, 11, 20, 24, wood[3])
    hline(img, 11, 15, 24, wood[4])

    # Front-left foot (x=7..10, y=21..29)
    rect(draw, 7, 21, 10, 29, wood[0])
    vline(img, 8, 22, 28, wood[5])
    vline(img, 9, 22, 28, wood[3])
    put(img, 8, 22, wood[6])
    put(img, 8, 23, wood[6])

    # Front-right foot (x=21..24, y=21..29)
    rect(draw, 21, 21, 24, 29, wood[0])
    vline(img, 22, 22, 28, wood[4])
    vline(img, 23, 22, 28, wood[2])
    put(img, 22, 22, wood[5])

    # 3. Broad russet saddle (aka ramp: x=2..29, y=2..23)
    # Per-column vertical span (y_top, y_skirt_bot) for the broad saddle body (excluding horn & book)
    # Left = pommel arch (x=2..10), middle = broad dipped seat (x=11..23), right = curved cantle (x=24..29)
    saddle_cols = {
        2: (11, 18),
        3: (9, 19),
        4: (8, 19),
        5: (7, 20),
        6: (7, 20),
        7: (7, 20),
        8: (8, 20),
        9: (8, 21),
        10: (9, 21),
        11: (9, 22),
        12: (9, 22),
        13: (9, 23),
        14: (10, 23),
        15: (10, 23),
        16: (10, 23),
        17: (10, 23),
        18: (10, 23),
        19: (9, 22),
        20: (9, 22),
        21: (9, 21),
        22: (9, 21),
        23: (8, 20),
        24: (7, 20),
        25: (6, 20),
        26: (6, 20),
        27: (6, 19),
        28: (7, 19),
        29: (9, 17),
    }

    # Boundary y between the 3/4 top seat plane and the hanging front leather skirt/flap
    seat_roll_y = {
        2: 14, 3: 14, 4: 14, 5: 14, 6: 14, 7: 15, 8: 15, 9: 15, 10: 15,
        11: 16, 12: 16, 13: 16, 14: 16, 15: 16, 16: 16, 17: 16, 18: 16,
        19: 16, 20: 16, 21: 15, 22: 15, 23: 15, 24: 15, 25: 14, 26: 14,
        27: 14, 28: 14, 29: 13,
    }

    for x, (yt, yb) in saddle_cols.items():
        lyt, lyb = saddle_cols.get(x - 1, (99, -1))
        ryt, ryb = saddle_cols.get(x + 1, (99, -1))
        sry = seat_roll_y[x]

        for y in range(yt, yb + 1):
            is_outline = (
                y == yt
                or y == yb
                or x in (2, 29)
                or y < lyt
                or y > lyb
                or y < ryt
                or y > ryb
            )
            if is_outline:
                put(img, x, y, aka[0])
                continue

            if y < sry:
                # 3/4 Top plane: pommel swell (left), broad dished seat (center), rolled cantle (right)
                if x <= 9:
                    # Pommel swell lit from top-left
                    col = aka[6] if (y <= yt + 2 and x <= 7) else (aka[5] if y <= yt + 3 else aka[4])
                elif x >= 24:
                    # Raised curved cantle rim on right
                    if x in (25, 26) and y <= yt + 2:
                        col = aka[6]
                    elif x <= 27 and y <= yt + 3:
                        col = aka[5]
                    elif x == 28:
                        col = aka[2]
                    else:
                        col = aka[4]
                else:
                    # Broad concave russet seat top plane (y = yt+1 .. sry-1)
                    if y == yt + 1:
                        col = aka[5]  # rear rolled rim of seat
                    elif y in (sry - 1,):
                        col = aka[5]  # front rolled thigh bolster of seat
                    else:
                        # Dished concave leather seat center
                        col = aka[3] if (x + y) % 4 == 0 else aka[4]
                put(img, x, y, col)

            elif y == sry:
                # Crisp dark crease under the rolled seat rim separating top plane from front skirt
                col = aka[1] if x >= 20 else aka[2]
                put(img, x, y, col)

            else:
                # Front face: broad scalloped russet leather skirt & fender
                if y == yb - 1:
                    # Stitched lower border trim
                    col = aka[2] if x <= 18 else aka[1]
                elif x <= 10:
                    col = aka[5] if y == sry + 1 else aka[4]
                elif x <= 20:
                    col = aka[4] if (y <= sry + 2 and x <= 16) else aka[3]
                else:
                    col = aka[3] if y == sry + 1 else aka[2]
                put(img, x, y, col)

    # Extra rolled cantle inner shadow crease at x=24, y=9..13 to accentuate curved rear lip
    for cy in range(9, 14):
        put(img, 24, cy, aka[2] if cy >= 11 else aka[3])
        put(img, 25, cy, aka[5] if cy <= 10 else aka[4])

    # Brass concho rivets & central stirrup-strap buckle on front saddle skirt
    put(img, 5, 17, yellow[4])
    put(img, 6, 17, yellow[2])
    put(img, 25, 17, yellow[3])
    put(img, 26, 17, yellow[1])

    # Neat leather billet & brass buckle on central fender (x=14..16, y=18..21)
    vline(img, 15, 17, 21, aka[1])
    rect(draw, 14, 19, 16, 21, yellow[1])
    put(img, 14, 19, yellow[4])
    put(img, 15, 19, yellow[3])
    put(img, 14, 20, yellow[3])
    put(img, 15, 20, aka[2])  # tongue inside buckle

    # 4. Raised front horn rising prominently from left pommel (x=4..8, y=2..8)
    # Horn neck (x=5..8, y=5..8)
    for hy in range(5, 8):
        put(img, 4, hy, aka[0])
        put(img, 5, hy, aka[5])
        put(img, 6, hy, aka[4])
        put(img, 7, hy, aka[3])
        put(img, 8, hy, aka[0])
    put(img, 5, 8, aka[5])
    put(img, 6, 8, aka[4])
    put(img, 7, 8, aka[3])

    # Horn top cap (tilted 3/4 oval knob at x=3..8, y=2..4)
    hline(img, 4, 7, 2, aka[0])
    put(img, 3, 3, aka[0])
    put(img, 4, 3, aka[6])
    put(img, 5, 3, aka[6])
    put(img, 6, 3, yellow[4])  # small brass horn cap finial
    put(img, 7, 3, aka[5])
    put(img, 8, 3, aka[0])
    put(img, 3, 4, aka[0])
    put(img, 4, 4, aka[5])
    put(img, 5, 4, aka[5])
    put(img, 6, 4, aka[4])
    put(img, 7, 4, aka[3])
    put(img, 8, 4, aka[0])

    # 5. Open picture book propped against the raised front horn (x=8..19, y=5..14)
    # Cast shadow of the propped book onto the russet saddle seat
    hline(img, 9, 19, 15, aka[1])
    put(img, 20, 14, aka[1])

    # Forest-green hardcover outer rim & bottom board
    vline(img, 8, 6, 13, green[0])
    put(img, 8, 7, green[2])
    put(img, 8, 8, green[2])
    vline(img, 19, 6, 13, green[0])
    hline(img, 9, 13, 14, green[0])
    hline(img, 15, 18, 14, green[0])
    put(img, 14, 14, green[1])

    # Top open-book contour with center V-gutter dip at x=14
    hline(img, 9, 13, 5, cream[0])
    put(img, 14, 6, cream[0])
    hline(img, 15, 18, 5, cream[0])

    # Fill left open page (x=9..13, y=6..12) and right open page (x=15..18, y=6..12)
    for px in range(9, 14):
        for py in range(6, 13):
            put(img, px, py, white[6] if px <= 11 and py <= 9 else cream[6])
        put(img, px, 13, cream[3])  # bottom page-block thickness

    # Center gutter crease (x=14, y=7..13)
    for py in range(7, 13):
        put(img, 14, py, cream[2] if py % 2 == 0 else cream[3])
    put(img, 14, 13, cream[1])

    for px in range(15, 19):
        for py in range(6, 13):
            put(img, px, py, cream[6] if py <= 8 else cream[5])
        put(img, px, 13, cream[2])  # bottom page-block thickness

    # Left page colorful picture: sky, golden sun, and rolling green hill (x=10..12, y=7..10)
    put(img, 10, 7, blue[4])
    put(img, 11, 7, blue[5])
    put(img, 12, 7, yellow[4])  # sun
    put(img, 10, 8, blue[5])
    put(img, 11, 8, green[3])
    put(img, 12, 8, blue[5])
    put(img, 10, 9, green[4])
    put(img, 11, 9, green[3])
    put(img, 12, 9, green[2])
    put(img, 10, 10, green[3])
    put(img, 11, 10, green[2])
    put(img, 12, 10, green[2])
    # Caption line below left picture
    hline(img, 10, 12, 11, cream[1])

    # Right page colorful picture: bright storybook motif + text lines (x=15..17, y=7..11)
    put(img, 16, 7, red[4])
    put(img, 15, 8, red[4])
    put(img, 16, 8, red[3])
    put(img, 17, 8, red[2])
    put(img, 15, 9, yellow[4])
    put(img, 16, 9, yellow[3])
    put(img, 17, 9, cedar[3])
    # Tiny text lines below right picture
    hline(img, 15, 17, 11, cream[1])

    return img


def main():
    random.seed(0)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-hinged-atlas", (32, 16), draw_hinged_atlas),
        ("fa-library-stair-spines", (32, 32), draw_stair_spines),
        ("fa-library-reading-saddle", (32, 32), draw_reading_saddle),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()