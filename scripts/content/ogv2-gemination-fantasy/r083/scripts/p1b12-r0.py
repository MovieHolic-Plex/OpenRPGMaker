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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, color)


def apply_layer_with_outline(img, interior_map, outline_color):
    for (x, y) in interior_map:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in interior_map:
                put_px(img, nx, ny, outline_color)
    for (x, y), col in interior_map.items():
        put_px(img, x, y, col)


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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_crossed_keel_fins():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = PAL["steel"]
    so = PAL["soil"]
    sw = PAL["straw"]

    # Warm sand-grounded contact shadows beneath resting iron edges
    for x in range(3, 12):
        put_px(img, x, 14 if x in (3, 11) else 15, so[0])
    for x in range(5, 10):
        put_px(img, x, 15, sw[0])
    for x in range(20, 29):
        put_px(img, x, 14 if x in (20, 28) else 15, so[0])
    for x in range(22, 27):
        put_px(img, x, 15, sw[0])
    hline(img, 5, 10, 7, so[0])
    hline(img, 21, 26, 7, so[0])
    hline(img, 12, 19, 12, so[0])

    # --- Fin A (Lower fin: Top-Right square mounting flange -> Bottom-Left rounded triangular tip) ---
    # Columns: x -> (top_y0, top_y1, front_y0, front_y1)
    fin_a_cols = {
        2: (11, 11, 12, 12),
        3: (10, 11, 12, 13),
        4: (10, 12, 13, 13),
        5: (9, 12, 13, 14),
        6: (9, 12, 13, 14),
        7: (8, 11, 12, 13),
        8: (8, 11, 12, 13),
        9: (7, 10, 11, 12),
        10: (7, 10, 11, 12),
        11: (6, 9, 10, 11),
        12: (6, 9, 10, 11),
        13: (6, 9, 10, 11),
        14: (5, 8, 9, 10),
        15: (5, 8, 9, 10),
        16: (5, 8, 9, 10),
        17: (4, 7, 8, 9),
        18: (4, 6, 7, 8),
        19: (4, 5, 6, 7),  # narrow blade neck before flange
        20: (4, 5, 6, 7),
        21: (2, 5, 6, 6),  # wide flat mounting flange flares out at square end
        22: (2, 5, 6, 6),
        23: (2, 5, 6, 6),
        24: (2, 4, 5, 6),
        25: (2, 4, 5, 6),
        26: (3, 4, 5, 5),
    }

    fin_a = {}
    for x, (ty0, ty1, fy0, fy1) in fin_a_cols.items():
        for y in range(ty0, ty1 + 1):
            if x >= 21:
                # Flat mounting flange top plane
                if x == 21:
                    col = st[5]  # flange step highlight lip
                elif y == ty0:
                    col = st[5] if x <= 23 else st[4]
                else:
                    col = st[4] if (x + y) % 4 != 0 else st[3]
            else:
                # Broad fin blade tapering to rounded triangular tip
                if y == ty0:
                    col = st[5] if x <= 11 else st[4]
                elif y == ty0 + 1:
                    col = st[4]
                else:
                    col = st[3]
            fin_a[(x, y)] = col
        for y in range(fy0, fy1 + 1):
            if y == fy0 and fy1 > fy0:
                fin_a[(x, y)] = st[2]
            else:
                fin_a[(x, y)] = st[1]

    # Collar step groove at x=20 & two mounting bolt holes on Flange A
    for y in range(4, 7):
        fin_a[(20, y)] = st[2] if y <= 5 else st[1]
    fin_a[(22, 3)] = st[0]
    fin_a[(23, 3)] = st[5]
    fin_a[(24, 4)] = st[0]
    fin_a[(25, 4)] = st[5]
    # Subtle weathered sand/iron pit details on lower fin
    fin_a[(7, 10)] = st[2]
    fin_a[(5, 11)] = st[4]

    # Cast shadow on Fin A where Fin B crosses over it (x=10..21)
    for (x, y), col in list(fin_a.items()):
        if 10 <= x <= 21:
            idx = st.index(col)
            fin_a[(x, y)] = st[max(1, idx - 2)] if 12 <= x <= 19 else st[max(1, idx - 1)]

    apply_layer_with_outline(img, fin_a, st[0])

    # --- Fin B (Upper fin: Top-Left square mounting flange -> Bottom-Right rounded triangular tip) ---
    fin_b_cols = {
        5: (3, 4, 5, 5),   # square end of flat mounting flange
        6: (2, 4, 5, 6),
        7: (2, 4, 5, 6),
        8: (2, 5, 6, 6),
        9: (2, 5, 6, 6),
        10: (2, 5, 6, 6),
        11: (4, 5, 6, 7),  # blade neck stepping down from flange
        12: (4, 5, 6, 7),
        13: (4, 6, 7, 8),
        14: (4, 7, 8, 9),
        15: (5, 8, 9, 10),
        16: (5, 8, 9, 10),
        17: (5, 8, 9, 10),
        18: (6, 9, 10, 11),
        19: (6, 9, 10, 11),
        20: (6, 9, 10, 11),
        21: (7, 10, 11, 12),
        22: (7, 10, 11, 12),
        23: (8, 11, 12, 13),
        24: (8, 11, 12, 13),
        25: (9, 12, 13, 14),
        26: (9, 12, 13, 14),
        27: (10, 12, 13, 13),
        28: (10, 11, 12, 13),
        29: (11, 11, 12, 12),
    }

    fin_b = {}
    for x, (ty0, ty1, fy0, fy1) in fin_b_cols.items():
        for y in range(ty0, ty1 + 1):
            if x <= 10:
                # Top-left lit flat mounting flange
                if y == ty0 and x <= 9:
                    col = st[6] if x <= 7 else st[5]
                elif x == 10:
                    col = st[6] if y <= 3 else st[5]  # raised flange lip
                else:
                    col = st[5] if y <= 3 else st[4]
            else:
                # Broad iron fin blade crossing over Fin A to rounded triangular tip
                if y == ty0:
                    col = st[6] if 13 <= x <= 18 else (st[5] if x <= 24 else st[4])
                elif y == ty0 + 1:
                    col = st[5] if x <= 21 else st[4]
                elif y == ty1:
                    col = st[3]
                else:
                    col = st[4]
            fin_b[(x, y)] = col
        for y in range(fy0, fy1 + 1):
            if y == fy0 and fy1 > fy0:
                fin_b[(x, y)] = st[3] if x <= 14 else st[2]
            else:
                fin_b[(x, y)] = st[2] if x <= 11 else st[1]

    # Collar step groove at x=11 & two mounting bolt holes on Flange B
    fin_b[(11, 4)] = st[3]
    fin_b[(11, 5)] = st[2]
    fin_b[(7, 3)] = st[0]
    fin_b[(8, 3)] = st[6]
    fin_b[(8, 4)] = st[5]
    fin_b[(6, 4)] = st[0]
    fin_b[(7, 4)] = st[6]
    # Iron surface texture accents
    fin_b[(19, 8)] = st[3]
    fin_b[(24, 10)] = st[3]
    fin_b[(26, 10)] = st[4]

    apply_layer_with_outline(img, fin_b, st[0])
    return img


def draw_sailcloth_bucket_nest():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cr = PAL["cream"]
    nv = PAL["navy"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    ik = PAL["ink"]

    # Soft contact shadow beneath bucket base & flopped rope
    hline(img, 5, 26, 14, ik[0])
    hline(img, 6, 27, 15, ik[0])
    put_px(img, 3, 13, ik[0])
    put_px(img, 28, 13, ik[0])

    # --- Outer Cream Sailcloth Bucket (slumped wide with folded sides + outer oval mouth) ---
    cream_body = {}
    # Row widths for slumped accordion-folded canvas sides (y=8..13)
    side_spans = {
        8: (5, 24),
        9: (4, 25),   # upper canvas fold bulge
        10: (5, 24),  # pinched horizontal slump crease
        11: (4, 25),  # lower canvas fold bulge
        12: (5, 24),
        13: (6, 23),
    }
    for y, (x0, x1) in side_spans.items():
        for x in range(x0, x1 + 1):
            # Cylindrical left-to-right shading (top-left light)
            if x <= 7:
                base_idx = 5
            elif x <= 12:
                base_idx = 5 if y in (9, 11) else 4
            elif x <= 17:
                base_idx = 4
            elif x <= 21:
                base_idx = 3
            else:
                base_idx = 2 if x <= 23 else 1

            # Slump fold creases across the front
            crease_y = 10 if (x <= 9 or x >= 20) else 11
            if y == crease_y:
                col = cr[max(1, base_idx - 2)]
            elif y == crease_y - 1 and 10 <= x <= 19:
                col = cr[max(2, base_idx - 1)]
            elif y == 9 and 7 <= x <= 11:
                col = cr[6]  # bright top-left canvas puff
            else:
                col = cr[base_idx]
            cream_body[(x, y)] = col

    # Diagonal slump wrinkle & stitched seam on cream canvas
    cream_body[(8, 9)] = cr[3]
    cream_body[(9, 10)] = cr[2]
    cream_body[(20, 9)] = cr[2]
    cream_body[(21, 11)] = cr[1]

    # Outer cream oval mouth (x=5..24, y=3..8)
    # Left & right visible inner crescents of the cream bucket around the slumped navy bucket
    oval_spans = {
        4: (7, 22),
        5: (5, 24),
        6: (5, 24),
        7: (5, 24),
    }
    for y, (x0, x1) in oval_spans.items():
        for x in range(x0, x1 + 1):
            if y == 4 and (x <= 9 or x >= 21):
                cream_body[(x, y)] = cr[5] if x <= 9 else cr[3]  # back cream rim lip
            elif x == x0:
                cream_body[(x, y)] = cr[6] if y <= 6 else cr[5]  # left rolled rim
            elif x == x1:
                cream_body[(x, y)] = cr[3] if y <= 6 else cr[2]  # right rolled rim
            else:
                # Shaded inner cream canvas hollow visible around the navy bucket
                cream_body[(x, y)] = cr[1] if (y <= 5 and x <= 9) else cr[2]

    apply_layer_with_outline(img, cream_body, cr[0])

    # --- Inner Navy Canvas Bucket (slumped & tilted inside the cream bucket, y=1..7) ---
    navy_bucket = {}
    navy_spans = {
        2: (11, 20),
        3: (10, 21),
        4: (10, 22),
        5: (10, 22),
        6: (10, 22),
        7: (11, 21),
    }
    for y, (x0, x1) in navy_spans.items():
        for x in range(x0, x1 + 1):
            # Navy oval mouth (y=2..5): rolled navy rim + dark hollow interior
            if y == 2:
                navy_bucket[(x, y)] = nv[5] if x <= 15 else nv[4]  # top-back navy rim
            elif y in (3, 4) and x0 + 1 <= x <= x1 - 1:
                # Deep interior hollow of the navy oval mouth
                if y == 3 and x <= 17:
                    navy_bucket[(x, y)] = nv[0]
                elif x <= 14:
                    navy_bucket[(x, y)] = nv[0]
                elif x <= 18:
                    navy_bucket[(x, y)] = nv[1]
                else:
                    navy_bucket[(x, y)] = nv[2]  # inner right wall catching top-left light
            elif y in (3, 4):
                # Left & right curve of navy oval rim
                navy_bucket[(x, y)] = nv[5] if x == x0 else nv[3]
            elif y == 5:
                # Front lip of navy oval mouth
                if x <= 16:
                    navy_bucket[(x, y)] = nv[5]
                elif x <= 20:
                    navy_bucket[(x, y)] = nv[4]
                else:
                    navy_bucket[(x, y)] = nv[3]
            else:
                # Folded navy canvas sides (y=6..7) slumping down into the cream mouth
                if x <= 14:
                    navy_bucket[(x, y)] = nv[3] if y == 6 else nv[4]
                elif x in (15, 16):
                    navy_bucket[(x, y)] = nv[1]  # navy slump fold crease
                elif x <= 19:
                    navy_bucket[(x, y)] = nv[2]
                else:
                    navy_bucket[(x, y)] = nv[1]

    apply_layer_with_outline(img, navy_bucket, nv[0])

    # --- Redraw Outer Cream Bucket's Front Oval Rim wrapping OVER the tucked-in navy side ---
    for x in range(6, 24):
        rim_y = 7 if (x <= 8 or x >= 21) else 8
        # Dark separation crease right above front cream lip
        if 9 <= x <= 20:
            put_px(img, x, 7, nv[0])
        # Rolled stitched front cream rim
        if x <= 13:
            rim_col = cr[6]
        elif x <= 18:
            rim_col = cr[5]
        elif x <= 21:
            rim_col = cr[4]
        else:
            rim_col = cr[3]
        put_px(img, x, rim_y, rim_col)
        # Soft under-rim shadow on cream front face
        if 8 <= x <= 21:
            put_px(img, x, rim_y + 1, cr[3] if x <= 15 else cr[2])

    # Metal rope grommets on left & right of cream bucket
    put_px(img, 6, 8, st[4])
    put_px(img, 6, 9, st[1])
    put_px(img, 23, 8, st[3])
    put_px(img, 23, 9, st[1])

    # --- One Thick Braided Rope Handle Flopped Forward (x=2..29, y=8..15) ---
    rope_pts = [
        # Left grommet knot & outward forward bow
        (5, 8), (4, 9), (5, 9),
        (3, 10), (4, 10),
        (3, 11), (4, 11),
        (4, 12), (5, 12),
        # Thick 2px braided sweep flopped across the front ground
        (6, 12), (6, 13), (7, 12), (7, 13), (8, 12), (8, 13), (9, 12), (9, 13),
        (10, 13), (10, 14), (11, 13), (11, 14), (12, 13), (12, 14),
        (13, 13), (13, 14), (14, 13), (14, 14), (15, 13), (15, 14),
        (16, 13), (16, 14), (17, 13), (17, 14), (18, 13), (18, 14),
        (19, 13), (19, 14), (20, 13), (20, 14),
        (21, 12), (21, 13), (22, 12), (22, 13), (23, 12), (23, 13), (24, 12), (24, 13),
        # Right flopped slack loop curving back into right grommet
        (25, 12), (26, 12), (26, 11), (27, 11), (28, 11),
        (27, 10), (28, 10),
        (25, 9), (26, 9), (27, 9),
        (24, 8), (25, 8),
    ]

    rope_set = set(rope_pts)
    rope_map = {}
    for (x, y) in rope_pts:
        is_top_row = (x, y - 1) not in rope_set
        twist = (x + y) % 3
        if is_top_row:
            if twist == 0:
                col = cd[6] if x <= 19 else cd[5]  # bright braided strand crest
            elif twist == 1:
                col = cd[5] if x <= 21 else cd[4]
            else:
                col = cd[3]  # diagonal rope twist groove
        else:
            if twist == 0:
                col = cd[4] if x <= 20 else cd[3]
            elif twist == 1:
                col = cd[3]
            else:
                col = cd[2]
        rope_map[(x, y)] = col

    apply_layer_with_outline(img, rope_map, cd[0])
    return img


def draw_ship_biscuit_slab_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    bl = PAL["blue"]
    wd = PAL["wood"]
    ik = PAL["ink"]

    # Ground contact shadow under bottom slab
    hline(img, 5, 26, 15, ik[0])
    put_px(img, 4, 14, wd[0])
    put_px(img, 27, 14, wd[0])
    put_px(img, 28, 14, ik[0])

    # --- Slab 3 (Bottom square slab: x=4..27, y=11..14) ---
    hline(img, 4, 27, 14, fw[0])
    vline(img, 4, 11, 14, fw[0])
    vline(img, 27, 11, 14, fw[0])
    for x in range(5, 27):
        # Upper row of bottom slab front face (y=12)
        if x <= 11:
            c_top = og[3] if x % 3 != 0 else fw[4]
        elif x <= 20:
            c_top = fw[4] if x % 2 == 0 else fw[3]
        else:
            c_top = fw[3] if x <= 24 else fw[2]
        # Lower row of bottom slab front face (y=13)
        if x <= 12:
            c_bot = fw[3] if x % 4 != 0 else fw[2]
        elif x <= 21:
            c_bot = fw[2]
        else:
            c_bot = fw[1]
        put_px(img, x, 12, c_top)
        put_px(img, x, 13, c_bot)

    # Seam between Slab 2 and Slab 3 (y=11)
    hline(img, 3, 28, 11, fw[0])
    for x in (6, 9, 20, 23):
        put_px(img, x, 11, fw[1])

    # --- Slab 2 (Middle square slab, offset 1px wider: x=3..28, y=8..11) ---
    vline(img, 3, 8, 11, fw[0])
    vline(img, 28, 8, 11, fw[0])
    # Tiny exposed 1px golden ledges on left & right of middle slab
    put_px(img, 3, 8, fw[0])
    put_px(img, 4, 8, yl[4])
    put_px(img, 27, 8, og[4])
    put_px(img, 28, 8, fw[0])
    for x in range(4, 28):
        if x <= 12:
            c9 = og[4] if x % 3 != 1 else og[3]
            c10 = fw[4] if x % 2 == 0 else fw[3]
        elif x <= 21:
            c9 = og[3]
            c10 = fw[3] if x % 3 != 0 else fw[2]
        else:
            c9 = fw[4] if x <= 24 else fw[3]
            c10 = fw[2] if x <= 25 else fw[1]
        put_px(img, x, 9, c9)
        put_px(img, x, 10, c10)

    # Seam between Slab 1 and Slab 2 (y=8)
    hline(img, 4, 26, 8, fw[0])
    for x in (7, 11, 19):
        put_px(img, x, 8, fw[1])
    # Under the chipped right corner (x=26..27), Slab 2's top surface peeks out!
    put_px(img, 26, 8, og[3])
    put_px(img, 27, 8, og[4])

    # --- Slab 1 (Top broad square slab: x=4..27, y=1..7) ---
    hline(img, 5, 26, 1, fw[0])
    put_px(img, 4, 2, fw[0])
    put_px(img, 27, 2, fw[0])
    vline(img, 4, 2, 7, fw[0])
    vline(img, 27, 2, 4, fw[0])  # right outline stops at y=4 because front-right corner is chipped!

    # Top plane of golden ship biscuit (y=2..5, x=5..26)
    for y in range(2, 6):
        for x in range(5, 27):
            # Perimeter toasted golden-brown crust rim, warm golden-yellow center
            if y == 2 and x <= 12:
                col = yl[5] if x <= 9 else yl[4]
            elif x == 5:
                col = yl[5] if y <= 4 else og[5]
            elif x == 26 or (y == 2 and x >= 22):
                col = og[3]
            elif x + y <= 13:
                col = yl[4] if (x + y) % 3 != 0 else og[5]
            elif x <= 21:
                col = og[4] if (x * 3 + y) % 4 != 0 else yl[4]
            else:
                col = og[4] if y <= 3 else og[3]
            put_px(img, x, y, col)

    # Front lip (y=6) & front face (y=7) of intact golden left/middle portion (x=5..20)
    for x in range(5, 21):
        if x <= 11:
            put_px(img, x, 6, yl[5] if x <= 8 else og[5])
            put_px(img, x, 7, og[3] if x % 2 == 0 else fw[4])
        else:
            put_px(img, x, 6, og[4])
            put_px(img, x, 7, fw[3])

    # --- Four Deep Dimples on Top (2 left of strap, 2 right of strap) ---
    dimples = [(6, 3), (10, 3), (19, 3), (23, 3)]
    for dx, dy in dimples:
        put_px(img, dx, dy, fw[0])          # deepest top-left pit shadow
        put_px(img, dx + 1, dy, fw[1])      # dark upper-right inner wall
        put_px(img, dx, dy + 1, fw[2])      # shaded lower-left pit
        put_px(img, dx + 1, dy + 1, og[3])  # lit lower-right inner wall
        # Catchlight on bottom-right rim of dimple
        if dy + 2 <= 5 and dx + 1 <= 20:
            put_px(img, dx + 1, dy + 2, yl[5])

    # --- Chipped Front-Right Corner Exposing the Pale Front Edge (x=20..26, y=4..7) ---
    # Jagged toasted-crust fracture line where golden exterior snapped off
    put_px(img, 25, 4, fw[2])
    put_px(img, 26, 4, cr[0])  # stepped-in outline notch at chipped corner
    put_px(img, 22, 5, fw[2])
    put_px(img, 21, 5, fw[3])
    put_px(img, 20, 6, fw[2])
    put_px(img, 20, 7, fw[1])

    # Stepped-in right outline of the chipped pale edge (x=26 instead of x=27!)
    put_px(img, 26, 5, cr[0])
    put_px(img, 26, 6, cr[0])
    put_px(img, 26, 7, cr[0])
    hline(img, 21, 25, 8, cr[0])  # crisp dark base outline under pale edge

    # Exposed dry pale biscuit interior shelf (y=5) & pale front edge (y=6..7)
    put_px(img, 23, 5, cr[6])
    put_px(img, 24, 5, cr[6])
    put_px(img, 25, 5, cr[5])

    pale_front = {
        (21, 6): cr[6], (22, 6): cr[6], (23, 6): cr[5], (24, 6): cr[5], (25, 6): cr[4],
        (21, 7): cr[5], (22, 7): cr[4], (23, 7): cr[5], (24, 7): cr[4], (25, 7): cr[3],
    }
    for (px_x, px_y), col in pale_front.items():
        put_px(img, px_x, px_y, col)

    # --- One Blue Strap Cinched Over All Three Slabs (x=13..17, y=1..14) ---
    # Subtle cast shadow immediately to the right of the strap (x=18)
    for y in range(2, 6):
        put_px(img, 18, y, og[3] if y <= 4 else og[2])
    for y in (7, 9, 10, 12, 13):
        put_px(img, 18, y, fw[2] if y < 12 else fw[1])

    # Blue strap outlines
    hline(img, 13, 17, 1, bl[0])
    hline(img, 13, 17, 14, bl[0])
    vline(img, 13, 1, 14, bl[0])
    vline(img, 17, 1, 14, bl[0])

    # Top plane of blue strap (y=2..5)
    for y in range(2, 6):
        put_px(img, 14, y, bl[5] if y <= 3 else bl[4])
        put_px(img, 15, y, bl[4])
        put_px(img, 16, y, bl[3])

    # Front-top bend highlight over top slab lip (y=6)
    put_px(img, 14, 6, bl[5])
    put_px(img, 15, 6, bl[5])
    put_px(img, 16, 6, bl[4])

    # Vertical front face of blue strap (y=7..13) with tension creases & keeper loop
    for y in range(7, 14):
        if y in (8, 11):
            # Tension pinch at slab seams
            put_px(img, 14, y, bl[2])
            put_px(img, 15, y, bl[1])
            put_px(img, 16, y, bl[1])
        elif y == 9:
            # Raised horizontal strap keeper loop
            put_px(img, 14, y, bl[5])
            put_px(img, 15, y, bl[4])
            put_px(img, 16, y, bl[3])
        else:
            put_px(img, 14, y, bl[3])
            put_px(img, 15, y, bl[2])
            put_px(img, 16, y, bl[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-crossed-keel-fins": (draw_crossed_keel_fins(), (32, 16)),
        "fa-sailcloth-bucket-nest": (draw_sailcloth_bucket_nest(), (32, 16)),
        "fa-ship-biscuit-slab-stack": (draw_ship_biscuit_slab_stack(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()