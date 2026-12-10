import sys
import os
import math
import random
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {(r, g, b) for ramp in P.values() for (r, g, b, _) in ramp}


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img, x1, x2, y, c):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, c)


def vline(img, x, y1, y2, c):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, c)


def rect(img, x1, y1, x2, y2, c):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, c)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid color {(r, g, b)} at ({x}, {y})")


def draw_drum_map_table():
    """fa-library-drum-map-table: 48x32 px octagonal map table with painted river & front cubby."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    W = P["wood"]
    DW = P["darkwood"]
    CD = P["cedar"]
    CR = P["cream"]
    BL = P["blue"]
    GL = P["glass"]
    MS = P["moss"]
    YL = P["yellow"]
    RD = P["red"]
    INK = P["ink"]

    # 1. Soft opaque contact shadow under the drum base
    shadow_spans = [
        (25, 11, 36, INK[1]),
        (26, 9, 38, INK[1]),
        (27, 8, 39, INK[0]),
        (28, 9, 38, INK[0]),
        (29, 11, 36, INK[0]),
        (30, 14, 33, INK[1]),
    ]
    for y, x1, x2, col in shadow_spans:
        hline(img, x1, x2, y, col)

    # 2. Broad drum-shaped base (x=10..37, y=15..28)
    for y in range(15, 29):
        if y == 26:
            x1, x2 = 11, 36
        elif y == 27:
            x1, x2 = 13, 34
        elif y == 28:
            x1, x2 = 16, 31
        else:
            x1, x2 = 10, 37

        for x in range(x1, x2 + 1):
            # Outline
            if x == x1 or x == x2 or y == 28 or (y == 27 and (x <= 15 or x >= 32)) or (y == 26 and (x <= 12 or x >= 35)):
                put(img, x, y, W[0])
                continue

            # Cylindrical shading from top-left light
            if x <= 12:
                col = W[4]
            elif x <= 16:
                col = W[5]
            elif x <= 23:
                col = W[4]
            elif x <= 29:
                col = W[3]
            elif x <= 34:
                col = W[2]
            else:
                col = W[1]

            # Under-overhang cast shadow right beneath tabletop
            if y in (16, 17):
                col = W[1] if x > 26 else W[2]
            # Base plinth molding trim near bottom
            elif y == 25:
                col = W[5] if x < 22 else (W[4] if x < 31 else W[2])
            elif y == 26:
                col = W[3] if x < 24 else W[1]

            # Vertical wood stave panel seams on the drum
            if x in (14, 33) and 18 <= y <= 24:
                col = W[1]
            # Brass decorative studs on left/right panels
            if (x, y) in ((12, 20), (12, 23), (35, 20), (35, 23)):
                col = YL[3] if x < 24 else YL[2]

            put(img, x, y, col)

    # 3. Open front cubby in drum base (x=17..30, y=18..25)
    # Recessed wooden frame around cubby
    rect(img, 17, 18, 30, 25, DW[0])
    # Left inner wall (catches ambient bounce/thickness)
    vline(img, 18, 19, 24, W[2])
    vline(img, 19, 19, 23, DW[2])
    # Top inner lintel shadow
    hline(img, 18, 29, 19, DW[0])
    # Dark interior recess
    rect(img, 20, 20, 29, 23, DW[1])
    hline(img, 20, 29, 20, DW[0])
    vline(img, 29, 19, 24, DW[0])
    # Bottom cubby shelf catching light
    hline(img, 18, 29, 24, W[4])
    hline(img, 25, 29, 24, W[3])
    hline(img, 17, 30, 25, W[1])

    # Rolled chart inside the cubby (cylinder projecting slightly forward/left)
    # Main scroll body (x=19..28, y=21..23)
    hline(img, 20, 27, 21, CR[5])
    hline(img, 20, 27, 22, CR[4])
    hline(img, 20, 27, 23, CR[2])
    # Spiral end cap facing viewer-left at x=19..20
    put(img, 19, 21, CR[4])
    put(img, 19, 22, CR[6])
    put(img, 20, 22, CR[1])  # inner spiral dark center
    put(img, 19, 23, CR[3])
    # Right end of scroll tucked into shadow
    put(img, 28, 21, CR[3])
    put(img, 28, 22, CR[2])
    put(img, 28, 23, CR[1])
    # Red ribbon & wax seal tied around center of rolled chart
    vline(img, 24, 21, 23, RD[3])
    put(img, 24, 21, RD[4])
    put(img, 24, 23, RD[1])
    put(img, 25, 23, RD[2])

    # 4. Octagonal Tabletop (top plane y=2..14, front thickness rim y=15..17)
    # Octagon span definition for top surface: 13px tall (approx 43% of 28px object height)
    top_spans = {
        2: (15, 32),
        3: (13, 34),
        4: (11, 36),
        5: (9, 38),
        6: (7, 40),
        7: (5, 42),
        8: (5, 42),
        9: (5, 42),
        10: (5, 42),
        11: (7, 40),
        12: (9, 38),
        13: (11, 36),
        14: (15, 32),
    }

    # Draw front bezel / thickness of octagonal tabletop first (3px thick edge below front facets)
    for y, (x1, x2) in top_spans.items():
        if y >= 8:
            for dy in (1, 2, 3):
                by = y + dy
                for x in range(x1, x2 + 1):
                    if dy == 3 or x == x1 or x == x2:
                        col = W[0]
                    else:
                        # Left bevel facet (x < 15), center front facet (15..32), right bevel facet (x > 32)
                        if x < 15:
                            col = W[5] if dy == 1 else W[4]
                        elif x <= 32:
                            col = W[4] if dy == 1 else W[3]
                        else:
                            col = W[2] if dy == 1 else W[1]
                    put(img, x, by, col)

    # Draw top wooden frame of the octagon
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            is_outer = (
                y == 2
                or y == 14
                or x == x1
                or x == x2
                or (y - 1 in top_spans and (x < top_spans[y - 1][0] or x > top_spans[y - 1][1]))
                or (y + 1 in top_spans and (x < top_spans[y + 1][0] or x > top_spans[y + 1][1]))
            )
            if is_outer:
                # Darkest wood outline on top/right, slightly lighter dark outline or W[0] everywhere per rule 2
                put(img, x, y, W[0])
            else:
                # Wooden frame rim highlight (top-left brighter, bottom-right warm mid)
                if y <= 4 or x <= x1 + 2:
                    put(img, x, y, CD[5])
                elif y >= 13 or x >= x2 - 2:
                    put(img, x, y, CD[3])
                else:
                    put(img, x, y, CD[4])

    # Brass corner inlays on the 8 vertices of the wooden rim
    corners = [(15, 3), (32, 3), (6, 7), (41, 7), (6, 10), (41, 10), (15, 13), (32, 13)]
    for cx, cy in corners:
        put(img, cx, cy, YL[4] if cx < 24 else YL[3])

    # 5. Recessed Pale Map Surface inside octagonal frame
    map_spans = {
        4: (16, 31),
        5: (13, 34),
        6: (11, 36),
        7: (9, 38),
        8: (8, 39),
        9: (8, 39),
        10: (9, 38),
        11: (11, 36),
        12: (14, 33),
    }
    for y, (x1, x2) in map_spans.items():
        for x in range(x1, x2 + 1):
            # Subtle inner bezel shadow on top/left edge of recessed map
            if y == 4 or x == x1:
                col = CR[3]
            elif (x + y) % 7 == 0:
                col = CR[4]
            elif x < 26 and y < 10:
                col = CR[6]
            else:
                col = CR[5]
            put(img, x, y, col)

    # Subtle painted terrain details on pale map (forest patches, hills, compass/town dots)
    terrain_moss = [
        (13, 8), (14, 8), (14, 9), (15, 9),
        (31, 5), (32, 5), (33, 6), (32, 6),
        (20, 11), (21, 11),
    ]
    for tx, ty in terrain_moss:
        put(img, tx, ty, MS[4])
    put(img, 13, 9, MS[3])
    put(img, 33, 5, MS[5])

    # Contour / coast / grid marks & red town markers
    for gx, gy in [(17, 5), (18, 5), (34, 8), (35, 8), (27, 11), (28, 11)]:
        put(img, gx, gy, CR[2])
    put(img, 19, 9, RD[3])   # west bridge town marker
    put(img, 30, 7, RD[3])   # east citadel marker
    put(img, 35, 10, YL[3])  # compass rose gold glint

    # 6. Blue River painted prominently across the pale map top (winding West-Northwest to East-Southeast)
    # Main meandering river channel (2-3px wide with shallow banks & bright water highlights)
    river_shallow = [
        (11, 6), (12, 5), (13, 7), (14, 6), (15, 8), (16, 6), (17, 8),
        (18, 7), (19, 9), (20, 7), (21, 9), (22, 7), (23, 9), (24, 6),
        (25, 8), (26, 6), (27, 8), (28, 7), (29, 9), (30, 8), (31, 10),
        (32, 8), (33, 10), (34, 9), (35, 11), (36, 9),
        # small northern tributary fork
        (24, 5), (25, 4), (26, 5),
    ]
    for rx, ry in river_shallow:
        if ry in map_spans and map_spans[ry][0] <= rx <= map_spans[ry][1]:
            put(img, rx, ry, GL[5])

    river_core = [
        (10, 6), (11, 6), (12, 6), (13, 6), (14, 7), (15, 7), (16, 7),
        (17, 7), (18, 8), (19, 8), (20, 8), (21, 8), (22, 8), (23, 7),
        (24, 7), (25, 7), (26, 7), (27, 7), (28, 8), (29, 8), (30, 9),
        (31, 9), (32, 9), (33, 9), (34, 10), (35, 10), (36, 10), (37, 10),
        # tributary core
        (25, 5), (25, 6),
    ]
    for idx, (rx, ry) in enumerate(river_core):
        if ry in map_spans and map_spans[ry][0] <= rx <= map_spans[ry][1]:
            put(img, rx, ry, BL[3] if idx % 3 != 0 else BL[2])

    # Crisp water current highlights & darker southern bank depth
    river_highlights = [(12, 6), (16, 7), (20, 8), (25, 7), (29, 8), (33, 9)]
    for rx, ry in river_highlights:
        put(img, rx, ry, BL[5])

    river_deep = [(15, 7), (19, 8), (22, 8), (27, 7), (31, 9), (35, 10)]
    for rx, ry in river_deep:
        put(img, rx, ry, BL[1])

    return img


def draw_leaf_tab(img, cx, cy, orient, ramp):
    """Draw a broad leaf-shaped tab with dark outline, midrib, and volume shading."""
    # orient: 'R1' (upper right), 'R2' (mid right), 'R3' (lower right), 'B1' (bottom right), 'B2' (bottom center-left)
    if orient in ("R1", "R2"):
        # Horizontal broad leaf pointing right (6px wide, 5px tall)
        pts_out = [
            (cx, cy - 1), (cx + 1, cy - 2), (cx + 2, cy - 2), (cx + 3, cy - 2), (cx + 4, cy - 1), (cx + 5, cy),
            (cx + 4, cy + 1), (cx + 3, cy + 2), (cx + 2, cy + 2), (cx + 1, cy + 2), (cx, cy + 1),
        ]
        pts_top = [(cx + 1, cy - 1), (cx + 2, cy - 1), (cx + 3, cy - 1)]
        pts_vein = [(cx, cy), (cx + 1, cy), (cx + 2, cy), (cx + 3, cy), (cx + 4, cy)]
        pts_bot = [(cx + 1, cy + 1), (cx + 2, cy + 1), (cx + 3, cy + 1)]
        for x, y in pts_out:
            put(img, x, y, ramp[0])
        for x, y in pts_top:
            put(img, x, y, ramp[4])
        for x, y in pts_vein:
            put(img, x, y, ramp[5])
        put(img, cx + 4, cy, ramp[4])
        for x, y in pts_bot:
            put(img, x, y, ramp[2])
    elif orient == "R3":
        # Diagonal broad leaf pointing bottom-right
        pts_out = [
            (cx, cy - 1), (cx + 1, cy - 2), (cx + 2, cy - 2), (cx + 3, cy - 1), (cx + 4, cy),
            (cx + 4, cy + 1), (cx + 5, cy + 2), (cx + 3, cy + 2), (cx + 2, cy + 2), (cx + 1, cy + 2), (cx, cy + 1),
        ]
        for x, y in pts_out:
            put(img, x, y, ramp[0])
        for x, y in [(cx + 1, cy - 1), (cx + 2, cy - 1), (cx + 3, cy)]:
            put(img, x, y, ramp[4])
        for x, y in [(cx, cy), (cx + 1, cy), (cx + 2, cy + 1), (cx + 3, cy + 1)]:
            put(img, x, y, ramp[5])
        put(img, cx + 1, cy + 1, ramp[2])
    elif orient in ("B1", "B2"):
        # Downward/front fanning broad leaf (5px wide, 5px tall)
        pts_out = [
            (cx - 1, cy), (cx - 2, cy + 1), (cx - 2, cy + 2), (cx - 1, cy + 3), (cx, cy + 4),
            (cx + 1, cy + 3), (cx + 2, cy + 2), (cx + 2, cy + 1), (cx + 1, cy),
        ]
        for x, y in pts_out:
            put(img, x, y, ramp[0])
        for x, y in [(cx - 1, cy + 1), (cx - 1, cy + 2)]:
            put(img, x, y, ramp[4])
        for x, y in [(cx, cy), (cx, cy + 1), (cx, cy + 2), (cx, cy + 3)]:
            put(img, x, y, ramp[5])
        for x, y in [(cx + 1, cy + 1), (cx + 1, cy + 2)]:
            put(img, x, y, ramp[2])


def draw_fan_tab_folio():
    """fa-library-fan-tab-folio: 32x32 px thick green herbarium with 5 fanning leaf tabs & embossed leaf."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    GR = P["green"]
    FL = P["foliage"]
    MS = P["moss"]
    MD = P["midori"]
    CR = P["cream"]
    YL = P["yellow"]
    INK = P["ink"]

    # Slight 3/4 angled thick folio resting on floor:
    # Spine runs along the left/back-left, cream fore-edge & bottom page block face front & right.
    # Top cover: y=3..17 (15px tall), front & right page thickness: y=18..25 (8px thick), bottom board & tabs extend to y=29, x=30.

    # 1. Contact shadow beneath folio and overhanging leaf tabs
    for y in range(23, 28):
        hline(img, 3, 25, y, INK[1])
    rect(img, 4, 25, 24, 27, INK[0])
    hline(img, 6, 22, 28, INK[1])
    # Extra shadow drops under right/bottom fanning tabs
    for sx, sy in [
        (25, 12), (26, 12), (27, 12),
        (26, 17), (27, 17), (28, 17),
        (25, 22), (26, 22), (27, 22),
        (19, 29), (20, 29), (21, 29),
        (11, 29), (12, 29), (13, 29),
    ]:
        put(img, sx, sy, INK[1])

    # 2. Bottom green leather cover board visible under the cream page block
    # Front bottom lip (x=3..22, y=24..26) + right side lower board edge (x=22..25, y=14..25)
    rect(img, 3, 24, 22, 26, GR[0])
    hline(img, 4, 21, 25, GR[2])
    hline(img, 4, 10, 25, GR[3])
    # Right lower board slant going back-up from (22, 25) to (25, 14)
    for step in range(4):
        bx = 22 + step
        by_bot = 25 - step * 3
        vline(img, bx, by_bot - 3, by_bot, GR[0])
        vline(img, bx, by_bot - 3, by_bot - 1, GR[1])

    # 3. Thick Cream Page Block (front face x=4..21, y=17..24; right face slanting x=22..24)
    # Front page block
    for y in range(17, 25):
        for x in range(4, 22):
            if y == 24:
                col = CR[0]
            elif y == 17:
                col = CR[2]  # cast shadow directly under top cover overhang
            elif y % 2 == 0:
                col = CR[5] if x < 16 else CR[4]
            else:
                col = CR[3] if x < 16 else CR[2]
            put(img, x, y, col)

    # Right fore-edge page block (3D perspective side from x=21..24 ascending toward back-right corner)
    # At x=21: y=16..24; x=22: y=13..22; x=23: y=10..19; x=24: y=7..16
    for dx in range(4):
        px = 21 + dx
        y_top = 16 - dx * 3
        y_bot = 24 - dx * 2
        for y in range(y_top, y_bot + 1):
            if dx == 3 or y == y_bot:
                col = CR[0]
            elif y == y_top:
                col = CR[1]
            elif (y + dx) % 2 == 0:
                col = CR[4] if dx < 2 else CR[3]
            else:
                col = CR[2] if dx < 2 else CR[1]
            put(img, px, y, col)

    # 4. Five Broad Leaf-Shaped Tabs fanning beyond the cream page edges!
    # Tab 1 (upper-right fore-edge, emerging from page layer around x=24, y=10)
    draw_leaf_tab(img, 24, 9, "R1", FL)
    # Tab 2 (mid-right fore-edge, emerging around x=23, y=14)
    draw_leaf_tab(img, 24, 14, "R2", MS)
    # Tab 3 (lower-right corner fore-edge, fanning diagonally out at x=22, y=19)
    draw_leaf_tab(img, 23, 19, "R3", GR)
    # Tab 4 (front-right bottom page block, emerging at x=18, y=23)
    draw_leaf_tab(img, 19, 24, "B1", MS)
    # Tab 5 (front-left/center bottom page block, emerging at x=12, y=23)
    draw_leaf_tab(img, 12, 24, "B2", FL)

    # Root shadows where each tab tucks between cream pages
    for rx, ry in [(23, 9), (23, 14), (22, 19), (19, 23), (12, 23)]:
        put(img, rx, ry, CR[1])

    # 5. Thick Curved Spine on the left side (x=2..5, y=4..25)
    # Spine curves down from top cover (y=4..17) across full book thickness (y=17..25)
    for y in range(5, 25):
        put(img, 2, y, GR[0])
        if y < 9:
            put(img, 3, y, GR[4])
            put(img, 4, y, GR[3])
        elif y < 18:
            put(img, 3, y, GR[3])
            put(img, 4, y, GR[2])
        else:
            # Rounded front-facing spine bulge across book thickness
            put(img, 3, y, GR[3] if y % 3 != 0 else GR[4])
            put(img, 4, y, GR[2] if y % 3 != 0 else GR[3])
            put(img, 5, y, GR[0])  # seam between spine leather and cream pages
    # Raised spine hubs (horizontal ribbed bindings)
    for hy in (8, 13, 18, 22):
        put(img, 3, hy, GR[5])
        put(img, 4, hy, GR[4])
        put(img, 3, hy + 1, GR[1])

    # 6. Top Cover Plane in 3/4 perspective (tilted slightly for dynamic readability)
    # Top edge: x=5..24 at y=3..5; Bottom-front edge: x=3..21 at y=16..17
    for y in range(3, 18):
        # Perspective slant: top shifts right by ~3px compared to front edge
        shift = (17 - y) // 4
        x1 = 3 + shift
        x2 = 21 + shift
        for x in range(x1, x2 + 1):
            is_top = (y == 3) or (y > 3 and x > (21 + (17 - (y - 1)) // 4))
            is_bot = (y == 17)
            is_left = (x == x1)
            is_right = (x == x2)

            if is_top or is_right:
                put(img, x, y, GR[0])
            elif is_bot:
                # Front thickness lip of top cover board
                put(img, x, y, GR[0])
            elif is_left:
                put(img, x, y, GR[0] if y == 3 else GR[4])
            else:
                # Front board lip highlight on y=16
                if y == 16:
                    col = GR[4] if x < 14 else GR[3]
                # Top-left lit green leather surface
                elif x + y < 18:
                    col = GR[3]
                elif x + y > 31:
                    col = GR[1]
                else:
                    col = GR[2]
                put(img, x, y, col)

    # Decorative recessed border & brass corner clasps on top cover
    # Top border line y=5 (x=8..22), bottom border line y=14 (x=6..19)
    hline(img, 8, 22, 5, GR[1])
    hline(img, 6, 19, 14, GR[1])
    # Brass corner protectors on fore-edge corners of top cover
    for bx, by in [(22, 4), (23, 4), (23, 5), (19, 15), (20, 15), (20, 16), (19, 16)]:
        put(img, bx, by, YL[4] if by < 10 else YL[3])
    put(img, 23, 4, YL[5])
    put(img, 20, 15, YL[5])

    # 7. Large Embossed Leaf on Top Cover (centered around x=14, y=10)
    # Raised relief effect: dark shadow below/right (GR[0]/GR[1]), bright green/foliage highlight top/left (GR[4], GR[5], MD[6])
    leaf_shadow = [
        (11, 13), (12, 13), (13, 13), (14, 13), (15, 12), (16, 12), (17, 11), (18, 10), (18, 9),
    ]
    for lx, ly in leaf_shadow:
        put(img, lx, ly, GR[0])

    leaf_body = [
        (12, 8), (13, 7), (14, 7), (15, 7), (16, 7), (17, 7),
        (11, 9), (12, 9), (13, 8), (14, 8), (15, 8), (16, 8), (17, 8), (18, 8),
        (11, 10), (12, 10), (13, 9), (14, 9), (15, 9), (16, 9), (17, 9),
        (11, 11), (12, 11), (13, 11), (14, 11), (15, 11), (16, 10), (17, 10),
        (12, 12), (13, 12), (14, 12), (15, 12),
    ]
    for lx, ly in leaf_body:
        if ly <= 8 or lx <= 12:
            put(img, lx, ly, GR[4])
        else:
            put(img, lx, ly, GR[3])

    # Bright embossed top-left rim & central diagonal midrib + lateral veins
    emboss_hi = [
        # Stem & central midrib running from bottom-left (9,12) to tip (18,7)
        (9, 12), (10, 11), (11, 11), (12, 10), (13, 10), (14, 9), (15, 9), (16, 8), (17, 8), (18, 7),
        # Upper edge relief catch-light
        (13, 7), (14, 7), (15, 7),
        # Lateral leaf veins branching off midrib
        (12, 8), (14, 7), (15, 11), (13, 12),
    ]
    for lx, ly in emboss_hi:
        put(img, lx, ly, GR[5])
    # Peak specular glint on embossed leaf crest
    put(img, 13, 9, MD[6])
    put(img, 14, 8, MD[6])
    put(img, 15, 8, GR[5])

    return img


def draw_book_hod():
    """fa-library-book-hod: 32x32 px portable oak book carrier on two flat skids with high cutout handle & spine rail."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = P["wood"]
    CD = P["cedar"]
    FLW = P["floorwood"]
    RD = P["red"]
    BL = P["blue"]
    NV = P["navy"]
    GR = P["green"]
    YL = P["yellow"]
    PP = P["rooftile"]
    CR = P["cream"]
    INK = P["ink"]

    # 1. Soft opaque contact shadow under the two flat skids and carrier body
    rect(img, 4, 26, 28, 28, INK[1])
    # Darker shadow directly beneath the left and right skids
    rect(img, 5, 27, 10, 29, INK[0])
    rect(img, 22, 27, 27, 29, INK[0])
    hline(img, 10, 22, 27, INK[1])

    # 2. Two Flat Oak Skids resting on the floor (left skid x=4..9, right skid x=22..27, y=24..28)
    # Each skid extends slightly forward at the front (y=28) with a beveled toe and runs back in 3/4 view
    for sx1, sx2, is_left in [(4, 9, True), (22, 27, False)]:
        # Top visible front toe of flat skid (y=25..26) + front thickness face (y=27..28)
        rect(img, sx1, 24, sx2, 28, W[0])
        # Top plane of projecting skid toe
        hline(img, sx1 + 1, sx2 - 1, 25, CD[5] if is_left else CD[4])
        hline(img, sx1 + 1, sx2 - 1, 26, CD[4] if is_left else CD[3])
        # Front vertical thickness of flat skid
        hline(img, sx1 + 1, sx2 - 1, 27, W[4] if is_left else W[3])
        # Outer side edge glimpse on right side for depth
        put(img, sx2 - 1, 27, W[2])

    # 3. Oak Carrier Trough Base Shelf (x=4..27, y=21..25) sitting atop the two skids
    rect(img, 4, 21, 27, 25, W[0])
    # Top lip of base plank
    hline(img, 5, 26, 22, CD[4])
    hline(img, 5, 16, 22, CD[5])
    # Front face of base plank
    hline(img, 5, 26, 23, W[4])
    hline(img, 18, 26, 23, W[3])
    hline(img, 5, 26, 24, W[2])

    # 4. Back Oak Board & High Cutout Handle (y=3..14, x=5..26)
    # In 3/4 top-down view, the tall central/back carrying board rises above the row of books
    # Top plane thickness of handle bar (y=3..5) + front face (y=6..14) with a wide rectangular hand-grip cutout!
    # Tapered shoulders on left (x=5..8) and right (x=23..26) rising up to handle top (x=8..23 at y=3)
    handle_spans = {
        3: (9, 22),
        4: (8, 23),
        5: (7, 24),
        6: (6, 25),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
    }
    for y, (x1, x2) in handle_spans.items():
        for x in range(x1, x2 + 1):
            if y == 3 or x == x1 or x == x2:
                put(img, x, y, W[0])
            elif y == 4:
                # Top horizontal bevel plane of the oak handle bar (3/4 top view thickness!)
                put(img, x, y, CD[6] if x < 18 else CD[5])
            elif y == 5:
                put(img, x, y, CD[4] if x < 18 else CD[3])
            else:
                # Front face of the oak handle board
                if x < 12:
                    col = CD[4]
                elif x < 20:
                    col = CD[3]
                else:
                    col = W[4]
                put(img, x, y, col)

    # Carve out the High Cutout Handle hole (x=11..20, y=6..8) so background alpha=0 shows right through!
    for y in range(6, 9):
        for x in range(11, 21):
            if y == 6 or x == 11 or x == 20:
                put(img, x, y, W[0])  # inner cutout outline
            else:
                img.putpixel((x, y), (0, 0, 0, 0))  # transparent grip opening
    # Bottom inner rim of cutout catches top-left light (3/4 perspective thickness inside handle hole!)
    hline(img, 12, 19, 8, CD[5])
    hline(img, 17, 19, 8, CD[4])
    hline(img, 11, 20, 9, W[0])
    # Inner right wall thickness of cutout hole
    vline(img, 19, 7, 8, W[3])

    # 5. Left & Right Gable End Side Panels of the Book Hod (3/4 top-down thickness)
    # Left end panel: top slanted edge + front thickness column at x=4..7, y=9..22
    for y in range(9, 23):
        x_in = 7
        for x in range(4, x_in + 1):
            if x == 4 or x == x_in or y == 9:
                put(img, x, y, W[0])
            elif y in (10, 11):
                put(img, x, y, CD[6])  # top bevel of side wall
            else:
                put(img, x, y, CD[4] if x == 5 else CD[3])

    # Right end panel: x=24..27, y=9..22 (darker right side shading)
    for y in range(9, 23):
        for x in range(24, 28):
            if x == 24 or x == 27 or y == 9:
                put(img, x, y, W[0])
            elif y in (10, 11):
                put(img, x, y, CD[4])  # top bevel of right side wall
            else:
                put(img, x, y, W[4] if x == 25 else W[2])

    # 6. Single Row of Volumes (Books) nestled inside the hod (x=7..24, y=9..22)
    # Each book shows BOTH its top plane (cream pages wrapped in colored cover edges, y=9..13 -> ~36% of book height)
    # AND its vertical front spine (y=14..22) with gold bands/labels!
    books = [
        # (x1, x2, top_y, ramp, band_color)
        (7, 9, 10, RD, YL[4]),     # Book 1: Crimson tome (3px wide)
        (10, 12, 9, BL, YL[4]),    # Book 2: Tall Cobalt atlas (3px wide)
        (13, 14, 11, GR, CR[5]),   # Book 3: Slim Emerald herbal (2px wide)
        (15, 17, 10, PP, YL[4]),   # Book 4: Russet/Burgundy chronicle (3px wide)
        (18, 20, 9, NV, CR[5]),    # Book 5: Tall Navy lexicon (3px wide)
        (21, 24, 10, FLW, YL[4]),  # Book 6: Thick Tan/Brown leather volume leaning slightly at end (4px wide)
    ]

    for bx1, bx2, ty, bramp, band_col in books:
        spine_y = ty + 4  # 4px deep top plane visible in 3/4 view!
        # Draw top plane of book (ty .. spine_y - 1)
        for y in range(ty, spine_y):
            for x in range(bx1, bx2 + 1):
                if y == ty:
                    # Back edge against carrier board
                    put(img, x, y, bramp[0])
                elif x == bx1:
                    # Left cover board top edge
                    put(img, x, y, bramp[4])
                elif x == bx2:
                    # Right cover board top edge / seam shadow
                    put(img, x, y, bramp[0])
                else:
                    # Cream page block top edges visible between book boards!
                    put(img, x, y, CR[5] if y == ty + 1 else CR[4])

        # Draw front spine of book (spine_y .. 21)
        for y in range(spine_y, 22):
            for x in range(bx1, bx2 + 1):
                if y == spine_y:
                    # Crown of spine catching top light
                    col = bramp[4] if x < bx2 else bramp[1]
                elif x == bx2:
                    # Dark vertical seam separating adjacent volumes
                    col = bramp[0]
                elif x == bx1:
                    # Lit left curve of rounded book spine
                    col = bramp[4] if y < 19 else bramp[3]
                else:
                    # Mid/shaded right half of rounded spine
                    col = bramp[3] if y < 19 else bramp[2]
                put(img, x, y, col)

        # Decorative spine bands / title labels above and below the front rail
        band_y1 = spine_y + 1
        for x in range(bx1, bx2):
            put(img, x, band_y1, band_col)
        if bx2 - bx1 >= 2:
            put(img, bx1 + 1, band_y1 + 2, CR[5])

    # 7. Low Oak Rail across their spines (y=18..20, spanning x=5..26 between left and right side panels)
    # Shows 1px top bevel plane (y=18), 1px lit front bar face (y=19), 1px bottom outline (y=20)
    # Plus subtle cast shadow on the book spines directly beneath the rail at y=21!
    for x in range(7, 24):
        # Darken book spines slightly at y=21 right under the rail
        r, g, b, _ = img.getpixel((x, 21))
        put(img, x, 21, W[0] if (r, g, b) == VALID_RGB else img.getpixel((x, 21)))
    for bx1, bx2, ty, bramp, _ in books:
        for x in range(bx1, bx2 + 1):
            put(img, x, 21, bramp[0] if x == bx2 else bramp[1])

    # Draw the low rail itself across the front
    hline(img, 6, 25, 17, W[0])  # crisp top outline separating rail from colorful spines
    for x in range(6, 26):
        # Top edge of the low rail (3/4 view top surface)
        put(img, x, 18, CD[6] if x < 16 else (CD[5] if x < 22 else CD[4]))
        # Front face of the low rail
        put(img, x, 19, CD[4] if x < 16 else (CD[3] if x < 22 else W[3]))
        # Bottom outline of the low rail
        put(img, x, 20, W[0])

    # Brass joinery pins where the low rail mortises into the left and right side panels
    put(img, 6, 19, YL[4])
    put(img, 25, 19, YL[3])
    # Upper brass pins on side panels
    put(img, 6, 12, YL[4])
    put(img, 25, 12, YL[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-library-drum-map-table": (draw_drum_map_table(), (48, 32)),
        "fa-library-fan-tab-folio": (draw_fan_tab_folio(), (32, 32)),
        "fa-library-book-hod": (draw_book_hod(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()