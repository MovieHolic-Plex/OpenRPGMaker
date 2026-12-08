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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, rgba)


def rect_fill(img, x0, y0, x1, y1, rgba):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def draw_salt_pan():
    """fa-harbor-salt-pan: 48x32 px.
    Shallow square timber pan holding turquoise brine on the left and a wedge
    of coarse white salt on the right, with salt crust spilling over the low front lip.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Soft opaque contact shadow beneath skids & pan
    hline(img, 4, 46, 28, col("pavement", 0))
    hline(img, 5, 45, 29, col("pavement", 0))
    hline(img, 5, 13, 28, col("asphalt", 0))
    hline(img, 36, 45, 28, col("asphalt", 0))
    rect_fill(img, 12, 26, 35, 27, col("asphalt", 0))
    vline(img, 46, 19, 28, col("pavement", 0))

    # 2. Low timber deck skids under left & right ends
    for sx0, sx1 in ((4, 11), (36, 43)):
        rect_fill(img, sx0, 26, sx1, 27, col("wood", 2))
        vline(img, sx0, 26, 27, col("darkwood", 0))
        vline(img, sx1, 26, 27, col("darkwood", 0))
        hline(img, sx0, sx1, 27, col("darkwood", 0))
        put(img, sx0 + 1, 26, col("wood", 3))
        put(img, sx0 + 2, 26, col("wood", 3))

    # 3. Main timber pan box (x=2..45, y=5..25)
    # Back rim top face (y=5..7)
    hline(img, 3, 44, 5, col("wood", 0))
    for x in range(3, 45):
        shade = 5 if x < 20 else (4 if x < 34 else 3)
        put(img, x, 6, col("wood", shade))
        if x % 7 == 0 and x < 32:
            put(img, x, 6, col("cedar", 4))
    hline(img, 6, 41, 7, col("wood", 2))

    # Inner back timber wall above brine (y=8..9)
    hline(img, 6, 41, 8, col("wood", 1))
    hline(img, 6, 41, 9, col("darkwood", 1))

    # Left rim top face (x=2..5, y=6..18)
    vline(img, 2, 6, 18, col("wood", 0))
    for y in range(6, 18):
        put(img, 3, y, col("wood", 6 if y < 13 else 5))
        put(img, 4, y, col("wood", 5 if y < 14 else 4))
        put(img, 5, y, col("wood", 2))
    # Planks/corner post joint lines on left rim
    hline(img, 3, 5, 8, col("wood", 2))
    hline(img, 3, 5, 16, col("wood", 2))
    # 1px inner left wall drop shadow
    vline(img, 6, 9, 16, col("teal", 0))

    # Right rim top face (x=42..45, y=6..18)
    vline(img, 45, 6, 18, col("darkwood", 0))
    for y in range(6, 18):
        put(img, 42, y, col("wood", 2))
        put(img, 43, y, col("wood", 4 if y < 12 else 3))
        put(img, 44, y, col("wood", 3 if y < 13 else 2))
    hline(img, 42, 44, 8, col("wood", 1))
    hline(img, 42, 44, 16, col("wood", 1))

    # 4. Turquoise brine pool (left half of interior basin, y=10..16)
    shoreline = {
        10: 25,
        11: 24,
        12: 23,
        13: 22,
        14: 22,
        15: 21,
        16: 20,
    }
    for y in range(10, 17):
        xs = shoreline[y]
        for x in range(6, xs):
            dist_to_shore = xs - x
            if x == 6 or y == 10:
                c = col("teal", 1) if dist_to_shore > 4 else col("teal", 2)
                if x == 6 and y == 10:
                    c = col("teal", 0)
            elif dist_to_shore <= 2:
                c = col("teal", 5) if (x + y) % 2 == 0 else col("glass", 6)
            elif dist_to_shore <= 5:
                c = col("teal", 4)
            elif dist_to_shore <= 9:
                c = col("teal", 3)
            else:
                c = col("teal", 2)
            put(img, x, y, c)

    # Water ripples & specular glints on turquoise brine
    hline(img, 8, 11, 12, col("teal", 4))
    put(img, 9, 12, col("white", 6))
    put(img, 10, 12, col("teal", 5))
    hline(img, 12, 15, 14, col("teal", 4))
    put(img, 13, 14, col("teal", 5))
    hline(img, 8, 10, 15, col("teal", 3))
    put(img, 16, 11, col("teal", 5))

    # 5. Low front timber lip (y=17..18) & front timber wall (y=19..25)
    hline(img, 6, 41, 17, col("wood", 3))
    for x in range(3, 45):
        put(img, x, 18, col("cedar", 4) if x < 24 else col("wood", 4))
    put(img, 2, 17, col("wood", 0))
    put(img, 2, 18, col("wood", 0))
    put(img, 45, 17, col("darkwood", 0))
    put(img, 45, 18, col("darkwood", 0))

    # Front timber face planks (y=19..25)
    for y in range(19, 25):
        for x in range(3, 45):
            if y == 19:
                c = col("wood", 4) if x < 28 else col("wood", 3)
            elif y in (20, 21):
                c = col("wood", 3) if x < 30 else col("wood", 2)
            elif y == 22:
                # Horizontal plank seam
                c = col("wood", 1)
            elif y == 23:
                c = col("wood", 2) if x < 26 else col("wood", 1)
            else:
                c = col("wood", 1) if x < 22 else col("darkwood", 1)
            put(img, x, y, c)

    # Wood grain & damp harbor stain details on front plank
    hline(img, 8, 13, 19, col("wood", 5))
    hline(img, 16, 20, 20, col("wood", 4))
    hline(img, 9, 15, 23, col("wood", 3))
    # Damp brine darkening under left-middle plank
    hline(img, 12, 19, 21, col("wood", 2))
    hline(img, 11, 18, 24, col("darkwood", 1))

    # Corner posts & iron harbor brackets on front left (x=2..5) & right (x=42..45)
    vline(img, 2, 19, 25, col("wood", 0))
    vline(img, 5, 19, 24, col("wood", 1))
    vline(img, 42, 19, 24, col("wood", 1))
    vline(img, 45, 19, 25, col("darkwood", 0))
    hline(img, 2, 45, 25, col("darkwood", 0))

    # Iron corner straps & rivets
    for bx0, bx1, is_left in ((3, 4, True), (43, 44, False)):
        rect_fill(img, bx0, 19, bx1, 24, col("steel", 2 if is_left else 1))
        put(img, bx0, 20, col("steel", 4 if is_left else 3))
        put(img, bx0, 23, col("steel", 4 if is_left else 3))
        put(img, bx1, 21, col("steel", 1 if is_left else 0))
        put(img, bx1, 24, col("steel", 1 if is_left else 0))

    # 6. Wedge of coarse white salt on the right side (ramping up from shoreline to right ridge)
    def wedge_top_y(x):
        if x <= 23:
            return 10
        if x <= 25:
            return 9
        if x <= 27:
            return 8
        if x <= 29:
            return 7
        if x <= 31:
            return 6
        if x <= 33:
            return 5
        if x <= 39:
            return 4
        if x <= 41:
            return 5
        return 7

    for x in range(19, 43):
        yt = wedge_top_y(x)
        yb = 17
        for y in range(yt, yb + 1):
            xs = shoreline.get(y, 24)
            if x < xs - 1:
                continue
            # Top silhouette edge where wedge rises above the pan's back rim (y <= 5)
            if y == yt and y <= 5:
                if y == 4 or x in (32, 33, 40, 41):
                    put(img, x, y, col("coolwhite", 0))
                    continue
            # Wet brine-soaked slushy shoreline transition
            if x <= xs:
                c = col("glass", 6) if (x + y) % 2 == 0 else col("coolwhite", 4)
                put(img, x, y, c)
                continue

            # Coarse crystalline salt shading (top-left lit wedge, shaded right flank)
            if x >= 40:
                c = col("coolwhite", 1) if x == 42 else col("coolwhite", 2)
            elif x >= 37 and y >= yt + 3:
                c = col("coolwhite", 3) if (x + y) % 3 != 0 else col("coolwhite", 2)
            elif x <= 36 and y <= yt + 3:
                c = col("white", 6)
            else:
                r = rng.randint(0, 6)
                if r in (0, 1):
                    c = col("white", 6)
                elif r in (2, 3):
                    c = col("white", 5)
                elif r == 4:
                    c = col("white", 4)
                elif r == 5:
                    c = col("coolwhite", 3)
                else:
                    c = col("coolwhite", 4)
            put(img, x, y, c)

    # Explicit coarse crystal clump highlights & shadow facets on the salt wedge
    crystal_facets = [
        (26, 12), (28, 10), (30, 9), (31, 13), (33, 7),
        (34, 11), (35, 6), (36, 9), (36, 14), (38, 7), (28, 15),
    ]
    for fx, fy in crystal_facets:
        put(img, fx, fy, col("white", 6))
        put(img, fx + 1, fy, col("white", 5))
        put(img, fx + 1, fy + 1, col("coolwhite", 2))

    # Ensure clean material outline on right slope where salt meets right rim above y=6
    put(img, 42, 6, col("coolwhite", 0))

    # 7. Coarse salt crust spilling over the low front lip (y=17..24)
    spill_reach = {
        15: 19, 16: 20, 17: 19,
        20: 19, 21: 20, 22: 21, 23: 22, 24: 21, 25: 20,
        26: 21, 27: 22, 28: 23, 29: 24, 30: 24, 31: 23, 32: 23, 33: 21, 34: 20,
        35: 21, 36: 22, 37: 23, 38: 22, 39: 21, 40: 20, 41: 19,
    }
    for x, y_end in spill_reach.items():
        # Cast shadow on front timber wall directly beneath the crust overhang
        if y_end + 1 <= 24:
            put(img, x, y_end + 1, col("darkwood", 0) if y_end >= 22 else col("wood", 0))

        for y in range(17, y_end + 1):
            is_right_edge = (x + 1 not in spill_reach) or (spill_reach.get(x + 1, 0) < y)
            if y == 17:
                c = col("white", 6) if x < 37 else col("white", 5)
            elif y == 18:
                c = col("white", 6) if (x % 3 != 0 and x < 36) else col("white", 5)
            elif y == y_end:
                c = col("coolwhite", 1) if is_right_edge else col("coolwhite", 2)
            elif is_right_edge:
                c = col("coolwhite", 2)
            else:
                c = col("white", 5) if (x + y) % 2 == 0 else col("coolwhite", 4)
            put(img, x, y, c)

    # Extra bright crystalline sparkles on the lip crest
    for sx in (16, 22, 27, 29, 30, 36):
        put(img, sx, 18, col("white", 6))
        put(img, sx, 19, col("white", 6))

    return img


def draw_empty_cable_reel():
    """fa-harbor-empty-cable-reel: 32x32 px.
    Empty oak cable reel resting on the rims of its two wide flanges, exposing
    a narrow waist above and a square black axle hole in the front disc.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 18-row clean pixel disc half-widths (width 24: x = 16 - hw .. 15 + hw)
    disc_hw = [4, 6, 8, 9, 10, 11, 11, 12, 12, 12, 12, 11, 11, 10, 9, 8, 6, 4]

    def disc_span(row_idx):
        hw = disc_hw[row_idx]
        return (16 - hw, 15 + hw)

    # 1. Ground contact shadows under front & rear flange rims
    hline(img, 8, 24, 29, col("pavement", 0))
    hline(img, 10, 23, 30, col("pavement", 0))
    hline(img, 11, 21, 29, col("asphalt", 0))
    # Rear flange ground contact shadow peeking at far left/right base
    hline(img, 5, 7, 20, col("pavement", 0))
    hline(img, 24, 27, 20, col("pavement", 0))
    hline(img, 25, 28, 21, col("pavement", 0))

    # 2. Back oak flange (3px thick slice extruded from y_top=1 to y_top=3, covering y=1..20)
    back_spans = {}
    for y in range(1, 21):
        xs_list = []
        for y0 in (1, 2, 3):
            idx = y - y0
            if 0 <= idx < 18:
                xs_list.append(disc_span(idx))
        x0 = min(s[0] for s in xs_list)
        x1 = max(s[1] for s in xs_list)
        back_spans[y] = (x0, x1)

    for y, (x0, x1) in back_spans.items():
        inner_idx = y - 3
        has_inner = 0 <= inner_idx < 18
        ix0, ix1 = disc_span(inner_idx) if has_inner else (99, -99)

        for x in range(x0, x1 + 1):
            # Check if pixel is on outer boundary of back flange
            up_span = back_spans.get(y - 1)
            dn_span = back_spans.get(y + 1)
            is_outer = (
                x == x0
                or x == x1
                or up_span is None
                or x < up_span[0]
                or x > up_span[1]
                or dn_span is None
                or x < dn_span[0]
                or x > dn_span[1]
            )
            if is_outer:
                put(img, x, y, col("wood", 0) if x < 21 else col("darkwood", 0))
                continue

            in_inner_face = has_inner and (ix0 < x < ix1) and (y > 3)
            if not in_inner_face:
                # Top/side rim thickness of the back flange (lit from top-left)
                if x < 13:
                    c = col("cedar", 5) if y <= 4 else col("cedar", 4)
                elif x < 19:
                    c = col("cedar", 4)
                elif x < 23:
                    c = col("cedar", 3)
                else:
                    c = col("wood", 3) if y < 10 else col("wood", 2)
                if x in (9, 14, 19, 23) and y <= 5:
                    c = col("wood", 2)
                put(img, x, y, c)
            else:
                # Recessed inner face of back flange facing into the spool cavity
                if y <= 5:
                    c = col("wood", 3) if x < 15 else col("wood", 2)
                elif y <= 7:
                    c = col("wood", 2) if x < 15 else col("wood", 1)
                else:
                    c = col("wood", 1) if x < 12 else col("darkwood", 1)
                # Vertical plank seams on inner face of back flange
                if x in (8, 12, 19, 23):
                    c = col("darkwood", 0) if y > 7 else col("wood", 1)
                put(img, x, y, c)

    # Subtle bevel line along the front inner rim of the back flange
    for idx in range(0, 8):
        y = 3 + idx
        ix0, ix1 = disc_span(idx)
        for x in range(ix0 + 1, ix1):
            if idx == 0 or x in (ix0 + 1, ix1 - 1):
                put(img, x, y, col("wood", 2))

    # 3. Narrow waist (cylindrical slatted wooden core drum, x=10..21, y=6..14)
    # Connects back flange inner face up at y=6 down behind front flange at y=14
    waist_spans = {
        6: (13, 18),
        7: (11, 20),
        8: (10, 21),
        9: (10, 21),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (10, 21),
        14: (10, 21),
    }
    for y, (wx0, wx1) in waist_spans.items():
        for x in range(wx0, wx1 + 1):
            prev_s = waist_spans.get(y - 1)
            is_top_arc = prev_s is None or x < prev_s[0] or x > prev_s[1]
            if is_top_arc or x == wx0:
                put(img, x, y, col("wood", 0))
            elif x == wx1:
                put(img, x, y, col("darkwood", 0))
            else:
                # Cylindrical top-left shading across the narrow wooden drum staves
                if x in (13, 16, 19):
                    # Stave seams running front-to-back along axle
                    c = col("wood", 2) if x < 18 else col("wood", 1)
                elif x <= 12:
                    c = col("cedar", 4)
                elif x <= 15:
                    c = col("cedar", 5) if y <= 9 else col("cedar", 4)
                elif x <= 18:
                    c = col("cedar", 3)
                else:
                    c = col("wood", 3)
                put(img, x, y, c)

    # 4. Front oak flange (3px thick slice extruded from y_top=10 to y_top=12, covering y=10..29)
    front_spans = {}
    for y in range(10, 30):
        xs_list = []
        for y0 in (10, 11, 12):
            idx = y - y0
            if 0 <= idx < 18:
                xs_list.append(disc_span(idx))
        x0 = min(s[0] for s in xs_list)
        x1 = max(s[1] for s in xs_list)
        front_spans[y] = (x0, x1)

    for y, (x0, x1) in front_spans.items():
        face_idx = y - 12
        has_face = 0 <= face_idx < 18
        fx0, fx1 = disc_span(face_idx) if has_face else (99, -99)

        for x in range(x0, x1 + 1):
            up_span = front_spans.get(y - 1)
            dn_span = front_spans.get(y + 1)
            is_outer = (
                x == x0
                or x == x1
                or up_span is None
                or x < up_span[0]
                or x > up_span[1]
                or dn_span is None
                or x < dn_span[0]
                or x > dn_span[1]
            )
            if is_outer:
                c = col("wood", 0) if (x + y < 38) else col("darkwood", 0)
                put(img, x, y, c)
                continue

            on_front_face = has_face and (fx0 < x < fx1) and (y > 12)
            if not on_front_face:
                # Exposed 2px curved wooden rim of the front flange
                if x < 14:
                    c = col("cedar", 6) if y <= 15 else col("cedar", 5)
                elif x < 19:
                    c = col("cedar", 5)
                elif x < 23:
                    c = col("cedar", 4)
                else:
                    c = col("cedar", 3) if y < 18 else col("wood", 3)
                if x in (9, 14, 19, 23) and y <= 14:
                    c = col("wood", 3)
                put(img, x, y, c)
            else:
                # Front vertical oak plank disc (y=13..28)
                dist_sq = ((x - 15.5) / 10.5) ** 2 + ((y - 20.5) / 7.5) ** 2
                # Directional top-left lighting across oak face
                bias = (x - 15.5) * 0.55 + (y - 20.5) * 0.75
                if bias < -3.5:
                    c = col("cedar", 4)
                elif bias < 2.2:
                    c = col("cedar", 3)
                elif bias < 6.5:
                    c = col("wood", 4)
                else:
                    c = col("wood", 3)

                # Laminated outer wooden rim groove
                if 0.68 <= dist_sq <= 0.80:
                    c = col("wood", 2) if bias >= 0 else col("wood", 3)

                # Vertical oak plank seams & subtle highlight edges
                if x in (8, 12, 19, 23):
                    c = col("wood", 2) if bias < 4 else col("wood", 1)
                elif x in (9, 13, 20) and bias < 2.5 and dist_sq < 0.68:
                    c = col("cedar", 5) if bias < -1.5 else col("cedar", 4)

                put(img, x, y, c)

    # Crisp bevel crease separating front flange's bright top rim from front disc face
    for idx in range(0, 6):
        y = 12 + idx
        fx0, fx1 = disc_span(idx)
        for x in range(fx0 + 1, fx1):
            prev_fx0, prev_fx1 = disc_span(idx - 1) if idx > 0 else (99, -99)
            if idx == 0 or x <= prev_fx0 or x >= prev_fx1:
                put(img, x, y, col("wood", 3) if x < 20 else col("wood", 2))

    # Iron tie-rod bolts around the front flange rim
    bolts = [(9, 16), (22, 16), (7, 21), (24, 21), (10, 26), (21, 26)]
    for bx, by in bolts:
        put(img, bx, by, col("steel", 4))
        put(img, bx + 1, by, col("steel", 1))

    # 5. Reinforced center iron hub plate (x=12..19, y=17..24) with clipped corners
    for y in range(17, 25):
        for x in range(12, 20):
            if (x in (12, 19)) and (y in (17, 24)):
                continue
            if y == 17 or x == 12:
                c = col("steel", 3)
            elif y == 24 or x == 19:
                c = col("steel", 0)
            else:
                c = col("steel", 2) if (x + y < 37) else col("steel", 1)
            put(img, x, y, c)
    put(img, 13, 17, col("steel", 4))
    put(img, 12, 18, col("steel", 4))

    # 6. Square black axle hole (exact 4x4 square at x=14..17, y=19..22)
    # Uses darkest palette ink/kuro shade (never #000000) + inner bottom/right bevel catchlight
    rect_fill(img, 14, 19, 17, 22, col("kuro", 0))
    hline(img, 14, 17, 18, col("steel", 1))
    vline(img, 13, 19, 22, col("steel", 1))
    hline(img, 14, 17, 23, col("steel", 4))
    vline(img, 18, 19, 22, col("steel", 3))
    put(img, 18, 23, col("steel", 2))

    return img


def draw_ballast_pig():
    """fa-harbor-ballast-pig: 32x16 px.
    Single cast-iron ballast weight lying flat like a broad dark loaf, with a
    deep lifting slot through the top and a rusty bevel across its front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow (shifted +1px right for top-left lighting)
    hline(img, 4, 29, 14, col("pavement", 0))
    hline(img, 6, 27, 14, col("asphalt", 0))
    put(img, 30, 12, col("pavement", 0))
    put(img, 30, 13, col("pavement", 0))

    # 2. Top plane of cast-iron loaf (y=2..6, flaring gently outward like a cast ingot)
    # Row y=2: back outline
    hline(img, 5, 26, 2, col("kuro", 0))
    hline(img, 6, 10, 2, col("steel", 0))

    # Row y=3..6: top deck surface
    top_row_spans = {
        3: (4, 27),
        4: (3, 28),
        5: (3, 28),
        6: (3, 28),
    }
    for y, (x0, x1) in top_row_spans.items():
        put(img, x0, y, col("steel", 0))
        put(img, x1, y, col("kuro", 0))
        for x in range(x0 + 1, x1):
            if x < 10:
                c = col("steel", 3) if (y == 3 and x < 8) else col("ibushi", 3)
            elif x < 22:
                c = col("ibushi", 3) if x < 16 else col("steel", 2)
            else:
                c = col("steel", 2) if y <= 4 else col("kuro", 3)
            put(img, x, y, c)

    # Top-left highlight & foundry sand-cast texture on top deck
    hline(img, 5, 8, 3, col("steel", 4))
    put(img, 4, 4, col("steel", 4))
    put(img, 6, 5, col("steel", 2))
    put(img, 25, 4, col("brick", 2))
    put(img, 26, 5, col("kuro", 2))

    # 3. Deep lifting slot through the top (x=9..22, y=3..5, with bright front rim at y=6)
    # Shaded inner back wall of slot (y=3)
    put(img, 9, 3, col("kuro", 0))
    hline(img, 10, 20, 3, col("kuro", 1))
    put(img, 13, 3, col("brick", 1))
    put(img, 18, 3, col("steel", 1))
    put(img, 21, 3, col("kuro", 2))
    put(img, 22, 3, col("steel", 2))

    # Deep dark through-void (y=4..5) + sunlit inner-right slot wall (x=21..22)
    for y in (4, 5):
        put(img, 9, y, col("kuro", 0))
        hline(img, 10, 20, y, col("kuro", 0))
        put(img, 21, y, col("kuro", 2))
        put(img, 22, y, col("steel", 3) if y == 4 else col("brick", 3))
    # Subtle inner depth variation in slot void
    hline(img, 15, 19, 4, col("ink", 0))

    # Lit front rim of the deep lifting slot (y=6, x=9..22)
    hline(img, 9, 16, 6, col("steel", 4))
    hline(img, 17, 21, 6, col("ibushi", 4))
    put(img, 22, 6, col("steel", 3))
    # Rust encroachment onto front deck corners
    put(img, 7, 6, col("brick", 3))
    put(img, 19, 6, col("rooftile", 3))
    put(img, 24, 6, col("brick", 2))

    # 4. Rusty bevel across the front (y=7..8)
    # Row y=7 (upper bevel catching top-left light)
    put(img, 3, 7, col("steel", 0))
    put(img, 4, 7, col("steel", 3))
    rust_row7 = [
        ("rooftile", 4), ("orange", 3), ("orange", 3), ("rooftile", 4),
        ("brick", 4), ("orange", 2), ("steel", 3), ("ibushi", 3),
        ("rooftile", 4), ("orange", 3), ("orange", 2), ("brick", 4),
        ("rooftile", 3), ("orange", 2), ("brick", 3), ("rooftile", 3),
        ("brick", 3), ("kuro", 3), ("brick", 3), ("brick", 2),
        ("brick", 2), ("brick", 1),
    ]
    for idx, (r_name, r_i) in enumerate(rust_row7):
        put(img, 5 + idx, 7, col(r_name, r_i))
    put(img, 27, 7, col("kuro", 2))
    put(img, 28, 7, col("kuro", 0))

    # Row y=8 (lower bevel edge transitioning into dark loaf front)
    put(img, 2, 8, col("steel", 0))
    put(img, 3, 8, col("kuro", 3))
    put(img, 4, 8, col("brick", 2))
    rust_row8 = [
        ("orange", 2), ("brick", 3), ("rooftile", 4), ("orange", 1),
        ("brick", 2), ("brick", 3), ("kuro", 2), ("brick", 2),
        ("orange", 2), ("rooftile", 3), ("orange", 1), ("brick", 2),
        ("brick", 3), ("orange", 1), ("brick", 2), ("brick", 1),
        ("brick", 2), ("kuro", 2), ("brick", 1), ("orange", 1),
        ("brick", 1), ("kuro", 1),
    ]
    for idx, (r_name, r_i) in enumerate(rust_row8):
        put(img, 5 + idx, 8, col(r_name, r_i))
    put(img, 27, 8, col("kuro", 1))
    put(img, 28, 8, col("kuro", 1))
    put(img, 29, 8, col("kuro", 0))

    # 5. Broad dark cast-iron loaf front face (y=9..12, x=2..29) & base (y=13)
    for y in range(9, 13):
        put(img, 2, y, col("steel", 0) if y <= 10 else col("kuro", 0))
        put(img, 29, y, col("kuro", 0))

        # Left flared loaf end facet (top-left lit)
        put(img, 3, y, col("kuro", 3) if y <= 11 else col("kuro", 2))
        put(img, 4, y, col("kuro", 3) if y <= 10 else col("kuro", 2))

        # Main broad dark front wall
        for x in range(5, 27):
            if y == 9:
                c = col("kuro", 2) if x < 20 else col("kuro", 1)
            elif y == 10:
                c = col("kuro", 2) if x < 15 else col("kuro", 1)
            elif y == 11:
                c = col("kuro", 1) if x < 23 else col("ibushi", 0)
            else:
                c = col("kuro", 1) if x < 14 else col("ibushi", 0)
            put(img, x, y, c)

        # Shaded right loaf end facet
        put(img, 27, y, col("kuro", 1) if y == 9 else col("ibushi", 0))
        put(img, 28, y, col("ibushi", 0) if y <= 10 else col("kuro", 0))

    # Rust streaks bleeding 1-2px down from the rusty bevel + cast-iron pitting
    put(img, 7, 9, col("orange", 1))
    put(img, 8, 9, col("brick", 2))
    put(img, 14, 9, col("brick", 2))
    put(img, 15, 9, col("orange", 1))
    put(img, 15, 10, col("brick", 1))
    put(img, 20, 9, col("brick", 1))

    # Subtle foundry sand-cast pits / stamp marks on the broad dark front face
    put(img, 10, 10, col("kuro", 0))
    put(img, 10, 11, col("kuro", 2))
    put(img, 18, 10, col("kuro", 0))
    put(img, 18, 11, col("kuro", 2))
    put(img, 23, 10, col("kuro", 0))

    # Bottom outline of ballast loaf
    hline(img, 3, 28, 13, col("kuro", 0))

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-salt-pan", (48, 32), draw_salt_pan()),
        ("fa-harbor-empty-cable-reel", (32, 32), draw_empty_cable_reel()),
        ("fa-harbor-ballast-pig", (32, 16), draw_ballast_pig()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()