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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in palette"
                )


def draw_alchemist_slate_bath():
    """32x32 flat grey slate cooling trough of blue water with glass vials and green herb bundles."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sl = PAL["ibushi"]
    wa = PAL["glass"]
    te = PAL["teal"]
    bl = PAL["blue"]
    cw = PAL["coolwhite"]
    ce = PAL["cedar"]
    fo = PAL["foliage"]
    gr = PAL["green"]
    st = PAL["straw"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the slate trough
    hspan(img, 4, 28, 27, sh[0])
    hspan(img, 4, 28, 28, sh[0])
    hspan(img, 7, 26, 29, sh[0])
    for y in range(18, 27):
        put(img, 30, y, sh[0])
    put(img, 29, 26, sh[0])
    put(img, 29, 27, sh[0])

    # 2. Top plane horizontal span of the carved oblong slate trough (y = 8..19)
    top_spans = {
        8: (6, 25),
        9: (4, 27),
        10: (3, 28),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (3, 28),
        17: (4, 27),
        18: (5, 26),
        19: (7, 24),
    }

    # Front vertical slate face drop per column x
    col_front = {}
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            col_front[x] = max(col_front.get(x, y), y)

    for x, y_rim in col_front.items():
        if x in (2, 29):
            drop = 6
        elif x in (3, 28):
            drop = 7
        else:
            drop = 8
        y_bot = y_rim + drop

        for y in range(y_rim + 1, y_bot + 1):
            if y == y_bot or x in (2, 29):
                put(img, x, y, sl[0])
            else:
                dy = y - y_rim
                if x <= 8:
                    c = sl[5] if dy == 1 else (sl[4] if dy <= 4 else sl[3])
                elif x <= 17:
                    c = sl[4] if dy == 1 else (sl[3] if dy <= 5 else sl[2])
                elif x <= 24:
                    c = sl[3] if dy == 1 else (sl[2] if dy <= 5 else sl[1])
                else:
                    c = sl[2] if dy <= 2 else sl[1]
                put(img, x, y, c)

    # Sedimentary slate cleavage strata & chiseled stone detail on front wall
    hspan(img, 6, 12, 23, sl[2])
    hspan(img, 7, 11, 24, sl[4])
    hspan(img, 14, 18, 25, sl[1])
    hspan(img, 15, 17, 26, sl[3])
    hspan(img, 23, 27, 22, sl[1])
    put(img, 4, 21, sl[4])
    put(img, 5, 21, sl[5])
    put(img, 28, 23, sl[0])

    # 3. Top flat slate rim surface
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            if y == 8 or x == xl or x == xr:
                put(img, x, y, sl[0])
            elif y == col_front[x]:
                # Front chiseled bevel catchlight
                if x <= 13:
                    put(img, x, y, sl[6])
                elif x <= 21:
                    put(img, x, y, sl[5])
                else:
                    put(img, x, y, sl[4])
            else:
                if x + y < 23:
                    put(img, x, y, sl[6])
                elif x < 20:
                    put(img, x, y, sl[5])
                else:
                    put(img, x, y, sl[4])

    # Specular slate chips on top-left rim
    put(img, 6, 9, sl[7])
    put(img, 5, 10, sl[7])
    put(img, 4, 12, sl[6])
    put(img, 25, 9, sl[3])
    put(img, 27, 12, sl[3])

    # 4. Recessed inner slate wall & cooling blue water basin
    basin_spans = {
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (6, 25),
        17: (8, 23),
    }

    # Back inner slate wall (y = 10) facing away from top-left light -> shaded
    for x in range(6, 26):
        put(img, x, 10, sl[1] if x < 17 else sl[2])
    # Left inner wall shadow & right inner wall lit edge
    for y in range(11, 16):
        put(img, 5, y, sl[1])
        put(img, 26, y, sl[4])
    put(img, 6, 16, sl[2])
    put(img, 25, 16, sl[4])

    # Fill cool alchemical water surface
    water_spans = {
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (7, 24),
        17: (8, 23),
    }
    for y, (xl, xr) in water_spans.items():
        for x in range(xl, xr + 1):
            if y == 11:
                c = wa[1] if x < 13 else wa[2]
            elif x <= 7 and y <= 13:
                c = wa[2]
            elif y <= 13:
                c = wa[3]
            elif y <= 15:
                c = wa[4] if (x + y) % 5 != 0 else te[3]
            else:
                c = wa[4] if x < 19 else wa[3]
            put(img, x, y, c)

    # Subtle water surface shimmer
    hspan(img, 11, 14, 12, wa[4])
    hspan(img, 16, 19, 16, wa[5])
    put(img, 22, 14, wa[5])

    # 5. Carved pouring notch / channel in the near slate rim (x = 19..22)
    # Channel walls cut down through the front rim
    for y in (18, 19, 20):
        put(img, 19, y, sl[2])  # left wall of notch faces right (shaded)
        put(img, 22, y, sl[5])  # right wall of notch faces left (lit)
    # Water reaching into the pouring notch
    put(img, 20, 18, wa[4])
    put(img, 21, 18, wa[3])
    put(img, 20, 19, wa[5])
    put(img, 21, 19, wa[4])
    put(img, 20, 20, wa[6])  # bright meniscus glint at spout lip
    put(img, 21, 20, sl[4])
    # Protruding carved stone lip & damp dark trickle beneath notch
    put(img, 19, 21, sl[3])
    put(img, 20, 21, sl[5])
    put(img, 21, 21, sl[4])
    put(img, 22, 21, sl[2])
    put(img, 20, 22, wa[1])
    put(img, 21, 22, sl[0])
    put(img, 20, 23, sl[1])

    # 6. Green Herb Bundle 1 (right side of bath, tied bouquet cooling in water)
    # Submerged stems in water (x = 17..20, y = 12..15)
    put(img, 18, 13, fo[2])
    put(img, 19, 13, gr[2])
    put(img, 17, 14, te[2])
    put(img, 18, 14, gr[2])
    put(img, 19, 14, fo[1])
    put(img, 17, 15, te[2])
    # Water ripple hugging submerged herb stems
    put(img, 16, 14, wa[5])
    put(img, 16, 15, wa[6])
    put(img, 18, 15, wa[5])
    put(img, 20, 14, wa[5])

    # Leafy green herb bouquet fanning out over right rim (x = 19..27, y = 5..12)
    herb1_pixels = [
        # Outlines (foliage[0])
        (21, 5, fo[0]), (22, 5, fo[0]),
        (20, 6, fo[0]), (23, 6, fo[0]), (25, 6, fo[0]), (26, 6, fo[0]),
        (19, 7, fo[0]), (24, 7, fo[0]), (27, 7, fo[0]),
        (19, 8, fo[0]), (27, 8, fo[0]),
        (19, 9, fo[0]), (26, 9, fo[0]), (27, 9, fo[0]),
        (18, 10, fo[0]), (27, 10, fo[0]),
        (18, 11, fo[0]), (26, 11, fo[0]),
        (22, 12, fo[0]), (23, 12, fo[0]), (24, 12, fo[0]), (25, 12, fo[0]),
        # Leaf 1 (upper-left bright leaf)
        (21, 6, fo[6]), (22, 6, fo[5]),
        (20, 7, fo[6]), (21, 7, fo[5]), (22, 7, fo[4]), (23, 7, fo[2]),
        (20, 8, fo[5]), (21, 8, fo[4]), (22, 8, fo[3]),
        # Leaf 2 (upper-right pointed leaf)
        (25, 7, fo[6]), (26, 7, fo[4]),
        (23, 8, fo[5]), (24, 8, fo[5]), (25, 8, fo[4]), (26, 8, fo[2]),
        (22, 9, fo[4]), (23, 9, fo[3]), (24, 9, fo[3]), (25, 9, fo[1]),
        # Leaf 3 (lower-right fanned leaf)
        (20, 9, fo[5]), (21, 9, fo[3]),
        (19, 10, fo[4]), (20, 10, fo[3]), (21, 10, fo[2]),
        (22, 10, fo[5]), (23, 10, fo[5]), (24, 10, fo[4]), (25, 10, fo[3]), (26, 10, fo[2]),
        (22, 11, fo[3]), (23, 11, fo[4]), (24, 11, fo[3]), (25, 11, fo[2]),
    ]
    for x, y, c in herb1_pixels:
        put(img, x, y, c)

    # Twine wrap tying Herb Bundle 1 at waist
    put(img, 19, 11, st[5])
    put(img, 20, 11, st[4])
    put(img, 21, 11, st[2])
    put(img, 19, 12, st[0])
    put(img, 20, 12, st[4])
    put(img, 21, 12, st[0])

    # 7. Glass Vial 1 (left round-bottom stoppered potion vial cooling upright in bath)
    # Submerged lower glass base & bright water meniscus ring (y = 12..14)
    put(img, 7, 13, wa[1])
    put(img, 8, 13, bl[2])
    put(img, 9, 13, bl[1])
    put(img, 10, 13, wa[1])
    put(img, 6, 13, wa[6])
    put(img, 7, 14, wa[6])
    put(img, 8, 14, wa[5])
    put(img, 9, 14, wa[5])
    put(img, 10, 14, wa[6])
    put(img, 11, 13, wa[5])

    # Round glass bulb above waterline (x = 6..11, y = 7..12)
    for y in range(8, 13):
        put(img, 6, y, wa[0])
        put(img, 11, y, wa[0])
    put(img, 7, 7, wa[0])
    put(img, 10, 7, wa[0])

    # Clear upper glass shoulder & bright cobalt distillate inside bulb
    put(img, 8, 7, cw[5])
    put(img, 9, 7, wa[4])
    put(img, 7, 8, cw[5])
    put(img, 8, 8, wa[5])
    put(img, 9, 8, wa[4])
    put(img, 10, 8, wa[2])
    # Cobalt potion meniscus & body inside glass
    put(img, 7, 9, cw[5])
    put(img, 8, 9, bl[5])
    put(img, 9, 9, bl[4])
    put(img, 10, 9, bl[2])
    put(img, 7, 10, cw[4])
    put(img, 8, 10, bl[4])
    put(img, 9, 10, bl[3])
    put(img, 10, 10, bl[1])
    put(img, 7, 11, bl[4])
    put(img, 8, 11, cw[5])
    put(img, 9, 11, bl[2])
    put(img, 10, 11, bl[1])
    put(img, 7, 12, wa[0])
    put(img, 8, 12, bl[3])
    put(img, 9, 12, bl[2])
    put(img, 10, 12, wa[0])

    # Narrow glass neck (y = 5..6), flared glass lip (y = 4), and cork stopper (y = 2..3)
    for y in (5, 6):
        put(img, 7, y, wa[0])
        put(img, 8, y, cw[5])
        put(img, 9, y, wa[3])
        put(img, 10, y, wa[0])
    # Flared glass mouth
    put(img, 6, 4, wa[0])
    put(img, 7, 4, cw[5])
    put(img, 8, 4, cw[4])
    put(img, 9, 4, wa[5])
    put(img, 10, 4, wa[2])
    put(img, 11, 4, wa[0])
    # Cork stopper
    put(img, 7, 2, ce[0])
    put(img, 8, 2, ce[0])
    put(img, 9, 2, ce[0])
    put(img, 10, 2, ce[0])
    put(img, 7, 3, ce[0])
    put(img, 8, 3, ce[6])
    put(img, 9, 3, ce[4])
    put(img, 10, 3, ce[0])

    # 8. Glass Vial 2 (slender tilted phial in center of trough, x = 13..17, y = 5..13)
    # Cork stopper
    put(img, 14, 5, ce[0])
    put(img, 15, 5, ce[0])
    put(img, 16, 5, ce[0])
    put(img, 14, 6, ce[0])
    put(img, 15, 6, ce[6])
    put(img, 16, 6, ce[3])
    put(img, 17, 6, ce[0])
    # Flared lip
    put(img, 13, 7, wa[0])
    put(img, 14, 7, cw[5])
    put(img, 15, 7, wa[5])
    put(img, 16, 7, wa[3])
    put(img, 17, 7, wa[0])
    # Slender tilted crystal tube containing pale turquoise distillate
    for y, xl in ((8, 14), (9, 13), (10, 13), (11, 13), (12, 12)):
        put(img, xl, y, wa[0])
        put(img, xl + 1, y, cw[5] if y <= 10 else te[5])
        put(img, xl + 2, y, wa[4] if y == 8 else te[3])
        put(img, xl + 3, y, wa[0])
    # Submerged base & water ripple
    put(img, 12, 13, wa[6])
    put(img, 13, 13, te[2])
    put(img, 14, 13, wa[2])
    put(img, 15, 13, wa[5])

    # 9. Green Herb Bundle 2 (smaller tied fresh sprig floating in front-left water)
    herb2 = [
        (10, 14, gr[0]), (11, 14, gr[5]), (12, 14, gr[4]),
        (9, 15, gr[0]), (10, 15, gr[5]), (11, 15, gr[3]), (12, 15, gr[2]),
        (13, 15, st[5]), (14, 15, gr[3]), (15, 15, gr[0]),
        (10, 16, gr[0]), (11, 16, gr[4]), (12, 16, gr[2]),
        (13, 16, st[2]), (14, 16, gr[2]), (15, 16, wa[6]),
        (11, 17, wa[6]), (12, 17, gr[0]),
    ]
    for x, y, c in herb2:
        put(img, x, y, c)

    return img


def draw_knotted_linen_dye_bundle():
    """32x16 lumpy cloth bundle tied tightly with string in several places, blue & white tie-dye, loose string ends."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    bl = PAL["blue"]
    nv = PAL["navy"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    st = PAL["straw"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath the lumpy lobes
    hspan(img, 4, 27, 13, sh[0])
    hspan(img, 5, 26, 14, sh[0])
    hspan(img, 11, 17, 15, sh[0])

    # 2. Asymmetric lumpy multi-pouch cloth silhouette: column -> (y_top, y_bot)
    # Irregular gathered lobes with deep string-pinch valleys at x=10, x=18, x=23
    # and a low tucked fabric ruffle at x=24..27 (no tapered fish nose or forked tail)
    col_spans = {
        3: (6, 11),
        4: (4, 12),
        5: (3, 13),
        6: (3, 13),
        7: (2, 13),
        8: (3, 13),
        9: (4, 12),
        10: (5, 11),   # tight string pinch 1
        11: (3, 13),
        12: (2, 14),
        13: (1, 14),   # tall lumpy central cloth crest
        14: (1, 14),
        15: (2, 14),
        16: (2, 13),
        17: (3, 13),
        18: (4, 11),   # tight string pinch 2
        19: (2, 13),
        20: (2, 13),
        21: (2, 13),
        22: (3, 12),
        23: (5, 11),   # tight string pinch 3
        24: (4, 12),
        25: (3, 12),
        26: (5, 12),
        27: (8, 12),   # flat heavy folded corner resting on ground
    }

    cloth_mask = set()
    for x, (yt, yb) in col_spans.items():
        for y in range(yt, yb + 1):
            cloth_mask.add((x, y))
    # Carve a small crease notch in the right bunched ruffle so it reads as two folded cloth flaps
    cloth_mask.discard((26, 5))

    # Shibori tie-dye ring centers (concentric mottled rings around tied gathers, not stripes)
    tie_centers = [(10.0, 6.0), (14.5, 4.0), (18.0, 7.0), (6.0, 8.5), (21.5, 5.5)]

    def is_white_dye(x, y):
        d_min = min(math.hypot((x - cx) * 0.95, (y - cy) * 1.15) for cx, cy in tie_centers)
        crinkle = ((x * 7 + y * 13) % 5) * 0.22
        val = d_min + crinkle
        # Concentric white resist bullseyes & marbled tie-dye rings
        if val < 1.85:
            return True
        if 3.05 <= val <= 4.15:
            return True
        return False

    # 3. Fill cloth interior with 3/4 top-down lighting (top plane y=1..7, front face y=8..14)
    for (x, y) in cloth_mask:
        yt, yb = col_spans[x]
        is_edge = (
            (x - 1, y) not in cloth_mask
            or (x + 1, y) not in cloth_mask
            or (x, y - 1) not in cloth_mask
            or (x, y + 1) not in cloth_mask
        )
        white_zone = is_white_dye(x, y)

        if is_edge:
            # Material-matched darkest ramp outline
            if y == yb or x >= 26:
                c = nv[0] if not white_zone else cw[0]
            elif white_zone:
                c = cw[0]
            else:
                c = bl[0]
            put(img, x, y, c)
            continue

        # 3/4 lighting level: 4 = bright top-left highlight .. 0 = deep bottom-right shadow
        top_plane = y <= yt + max(2, (yb - yt) * 2 // 5)
        if top_plane and x <= 20:
            light = 4 if (x <= 15 and y <= yt + 2) else 3
        elif y >= yb - 1 or x >= 25:
            light = 0
        elif y >= yb - 3 or x >= 22:
            light = 1
        else:
            light = 2

        # Pinch-fold shading next to tight string cinches
        if x in (9, 11, 17, 19, 22, 24):
            light = max(0, light - 1)

        if white_zone:
            w_ramp = [cw[1], cw[2], cw[3], cw[5], wh[6]]
            put(img, x, y, w_ramp[light])
        else:
            # Soft sky-blue dye bleed on border next to white resist
            near_white = any(
                is_white_dye(x + dx, y + dy)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if near_white and light >= 2:
                b_ramp = [bl[1], bl[2], bl[4], bl[5], bl[5]]
            else:
                b_ramp = [bl[1], bl[2], bl[3], bl[4], bl[5]]
            put(img, x, y, b_ramp[light])

    # Crisp crinkled fabric pleat lines radiating from the tight gathers
    put(img, 7, 5, wh[6])
    put(img, 8, 6, cw[2])
    put(img, 13, 3, wh[6])
    put(img, 14, 3, wh[6])
    put(img, 13, 9, bl[2])
    put(img, 14, 10, bl[1])
    put(img, 20, 4, wh[6])
    put(img, 25, 7, bl[1])
    put(img, 26, 8, nv[0])

    # 4. Tight string bindings wrapping the bundle in several places
    # Transverse Cinch 1 (curves along 3D front contour around x = 10..11)
    for y in range(5, 12):
        sx = 11 if 7 <= y <= 9 else 10
        c = st[5] if y <= 6 else (st[4] if y <= 8 else (st[2] if y <= 10 else st[0]))
        put(img, sx, y, c)
        # Deep cloth pinch shadow beside string
        if y <= 10:
            put(img, sx - 1, y, bl[0] if not is_white_dye(sx - 1, y) else cw[0])

    # Transverse Cinch 2 (around x = 18..19)
    for y in range(4, 12):
        sx = 19 if 7 <= y <= 9 else 18
        c = st[5] if y <= 5 else (st[4] if y <= 8 else (st[2] if y <= 10 else st[0]))
        put(img, sx, y, c)
        if 5 <= y <= 10:
            put(img, sx - 1, y, bl[0] if not is_white_dye(sx - 1, y) else cw[0])

    # Transverse Cinch 3 (right neck around x = 23..24)
    for y in range(5, 12):
        sx = 24 if 7 <= y <= 9 else 23
        c = st[4] if y <= 6 else (st[3] if y <= 9 else st[0])
        put(img, sx, y, c)

    # Crosswise longitudinal & diagonal parcel cords across the top plane
    cross_cord = [
        (4, 6, st[3]), (5, 6, st[4]), (6, 6, st[5]), (7, 6, st[4]),
        (8, 6, st[4]), (9, 6, st[3]),
        (11, 6, st[4]), (12, 7, st[4]), (13, 7, st[5]), (14, 7, st[4]),
        (15, 7, st[4]), (16, 7, st[3]), (17, 7, st[3]),
        (19, 6, st[4]), (20, 6, st[4]), (21, 6, st[3]), (22, 6, st[3]),
        (24, 6, st[3]), (25, 6, st[2]),
        # Diagonal secondary tie wrapping over top-center bulge
        (11, 5, st[4]), (12, 4, st[5]), (13, 4, st[5]), (14, 4, st[4]),
        (15, 4, st[4]), (16, 5, st[3]), (17, 5, st[2]),
    ]
    for x, y, c in cross_cord:
        put(img, x, y, c)

    # Raised twine knots at cord intersections
    knots = [
        # Knot 1 (left-center)
        (10, 5, st[5]), (11, 5, st[4]), (10, 6, st[5]), (11, 6, st[1]),
        # Knot 2 (right-center)
        (18, 6, st[5]), (19, 6, st[4]), (18, 7, st[4]), (19, 7, st[0]),
        # Knot 3 (right gather)
        (23, 5, st[4]), (23, 6, st[5]), (24, 6, st[1]),
    ]
    for x, y, c in knots:
        put(img, x, y, c)

    # 5. Loose string ends dangling over front & trailing onto ground
    loose_ends = [
        # Far-left loose twine end trailing onto floor
        (3, 7, st[3]), (2, 8, st[4]), (2, 9, st[3]), (1, 10, st[2]), (1, 11, st[0]),
        (3, 12, st[3]), (2, 13, st[4]), (1, 13, st[2]), (1, 14, st[0]), (2, 14, sh[0]),
        # Loose tail hanging from Knot 1 down front belly
        (9, 7, st[5]), (9, 8, st[4]), (8, 9, st[3]), (8, 10, st[1]),
        # Two loose string ends hanging from Knot 2
        (17, 8, st[5]), (16, 9, st[4]), (16, 10, st[3]), (15, 11, st[1]),
        (20, 8, st[4]), (20, 9, st[3]), (21, 10, st[1]),
        # Far-right loose string ends trailing onto floor
        (27, 11, st[3]), (28, 12, st[4]), (29, 13, st[3]), (30, 13, st[2]),
        (28, 13, sh[0]), (29, 14, sh[0]), (30, 14, st[0]),
        (26, 7, st[3]), (27, 7, st[4]), (28, 8, st[2]), (29, 8, st[0]),
    ]
    for x, y, c in loose_ends:
        put(img, x, y, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-alchemist-slate-bath", (32, 32), draw_alchemist_slate_bath()),
        ("fa-knotted-linen-dye-bundle", (32, 16), draw_knotted_linen_dye_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()