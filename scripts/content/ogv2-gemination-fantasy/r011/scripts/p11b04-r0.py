import os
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img, y, x1, x2, rgba):
    for x in range(x1, x2 + 1):
        pset(img, x, y, rgba)


def mask_from_scanlines(scanlines):
    pts = set()
    for y, spans in scanlines.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                pts.add((x, y))
    return pts


def draw_leaf_from_mask(img, mask, shade_fn, cast_shadow=True):
    fol = PAL["foliage"]
    fol_set = set(fol)

    if cast_shadow:
        for (x, y) in mask:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (1, 1)):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in mask and 0 <= nx < img.width and 0 <= ny < img.height:
                    cur = img.getpixel((nx, ny))
                    if cur in fol_set and cur != fol[0]:
                        img.putpixel((nx, ny), fol[1])

    boundary = set()
    for (x, y) in mask:
        if any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            boundary.add((x, y))

    for (x, y) in mask:
        if (x, y) in boundary:
            pset(img, x, y, fol[0])
        else:
            pset(img, x, y, shade_fn(x, y))


def draw_rhubarb_crown():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    red = PAL["red"]
    maple = PAL["maple"]
    pink = PAL["pink"]

    # 1. Ground contact shadow under low drooping side leaves and central soil crown
    # Left drooping leaf shadow
    hspan(img, 27, 2, 8, soil[0])
    hspan(img, 27, 3, 7, ink[0])
    hspan(img, 28, 3, 8, soil[0])
    # Right drooping leaf shadow (slightly wider/stronger for top-left lighting)
    hspan(img, 27, 23, 29, soil[0])
    hspan(img, 27, 24, 28, ink[0])
    hspan(img, 28, 23, 29, soil[0])
    hspan(img, 28, 25, 28, ink[0])
    # Central crown contact shadow
    hspan(img, 28, 8, 23, soil[0])
    hspan(img, 28, 10, 22, ink[0])
    hspan(img, 29, 8, 23, soil[0])
    hspan(img, 29, 10, 21, ink[0])
    hspan(img, 30, 11, 21, soil[0])

    # 2. Back-upper-right peeking crinkled leaf (Leaf B0 - fed by Stalk 6)
    leaf_b0_mask = mask_from_scanlines({
        2: [(18, 21)],
        3: [(16, 23)],
        4: [(15, 24)],
        5: [(15, 24)],
        6: [(16, 23)],
        7: [(16, 23)],
        8: [(16, 22)],
        9: [(17, 21)],
        10: [(17, 21)],
        11: [(18, 20)],
    })

    def shade_b0(x, y):
        if y <= 4 and x <= 20:
            return fol[4]
        if x >= 22 or y >= 8:
            return fol[2]
        return fol[3]

    draw_leaf_from_mask(img, leaf_b0_mask, shade_b0, cast_shadow=False)
    # Leaf B0 veins & crinkles
    for px, py, c in [
        (18, 4, fol[5]), (19, 3, fol[5]), (21, 4, fol[4]),
        (20, 5, fol[5]), (22, 5, fol[4]),
        (19, 9, red[2]), (19, 8, red[3]), (20, 7, red[3]), (20, 6, fol[5]),
    ]:
        pset(img, px, py, c)

    # 3. Upper-Left broad wavy paddle leaf (Leaf 2 - fed by 45-deg Stalk 2)
    leaf_2_mask = mask_from_scanlines({
        4: [(4, 7)],
        5: [(2, 9)],
        6: [(2, 10)],
        7: [(1, 10)],
        8: [(1, 10)],
        9: [(2, 10)],
        10: [(1, 10)],
        11: [(2, 10)],
        12: [(2, 10)],
        13: [(3, 9)],
        14: [(4, 8)],
    })

    def shade_leaf2(x, y):
        if y >= 13 and x <= 5:
            return fol[1]
        if x + y <= 11:
            return fol[5]
        if x + y <= 15:
            return fol[4]
        if x >= 8 or y >= 12:
            return fol[2]
        return fol[3]

    draw_leaf_from_mask(img, leaf_2_mask, shade_leaf2)
    # Leaf 2 crinkle highlights, creases & lateral veins
    for px, py, c in [
        (4, 5, fol[6]), (5, 5, fol[5]), (3, 6, fol[6]),
        (2, 7, fol[5]), (6, 6, fol[5]), (7, 6, fol[6]),
        (8, 7, fol[4]), (3, 10, fol[5]), (2, 10, fol[5]),
        (4, 11, fol[4]), (6, 8, fol[3]), (7, 9, fol[2]),
        (4, 12, fol[2]), (5, 13, fol[1]),
        # Lateral veins off midrib
        (6, 7, fol[5]), (7, 8, fol[5]), (4, 10, fol[5]), (3, 11, fol[4]),
        # Scarlet midrib tapering up-left across flat blade
        (6, 13, red[4]), (7, 13, red[3]),
        (6, 12, red[4]), (5, 11, red[4]), (6, 11, red[3]),
        (5, 10, red[4]), (4, 9, red[3]), (4, 8, red[4]), (3, 7, fol[5]),
    ]:
        pset(img, px, py, c)

    # 4. Upper-Right broad wavy paddle leaf (Leaf 4 - fed by 45-deg Stalk 4)
    leaf_4_mask = mask_from_scanlines({
        4: [(24, 27)],
        5: [(22, 29)],
        6: [(21, 29)],
        7: [(21, 30)],
        8: [(21, 30)],
        9: [(21, 29)],
        10: [(21, 30)],
        11: [(21, 29)],
        12: [(21, 29)],
        13: [(22, 28)],
        14: [(23, 27)],
    })

    def shade_leaf4(x, y):
        if y >= 13 and x >= 26:
            return fol[1]
        if y <= 7 and x <= 25:
            return fol[4]
        if x >= 28 or y >= 12:
            return fol[2]
        if y <= 9 and x <= 27:
            return fol[4]
        return fol[3]

    draw_leaf_from_mask(img, leaf_4_mask, shade_leaf4)
    for px, py, c in [
        (24, 5, fol[5]), (25, 5, fol[6]), (23, 6, fol[5]),
        (22, 7, fol[5]), (26, 6, fol[4]), (28, 7, fol[3]),
        (29, 8, fol[2]), (28, 10, fol[4]), (29, 10, fol[2]),
        (27, 12, fol[2]), (26, 13, fol[1]), (24, 8, fol[2]),
        # Lateral veins
        (24, 7, fol[5]), (25, 7, fol[5]), (27, 10, fol[5]), (28, 11, fol[4]),
        # Scarlet midrib tapering up-right across blade
        (24, 13, red[4]), (25, 13, red[2]),
        (25, 12, red[3]), (26, 11, red[3]), (25, 11, red[4]),
        (26, 10, red[3]), (27, 9, red[3]), (27, 8, red[2]), (28, 7, fol[5]),
    ]:
        pset(img, px, py, c)

    # 5. Low-Left ground-hugging wavy paddle leaf (Leaf 1 - fed by Stalk 1)
    leaf_1_mask = mask_from_scanlines({
        16: [(4, 6)],
        17: [(3, 8)],
        18: [(2, 9)],
        19: [(1, 9)],
        20: [(1, 9)],
        21: [(2, 9)],
        22: [(1, 9)],
        23: [(1, 8)],
        24: [(2, 8)],
        25: [(2, 7)],
        26: [(3, 6)],
    })

    def shade_leaf1(x, y):
        if y >= 25 or (y == 24 and x >= 5):
            return fol[1]
        if y <= 19 and x <= 6:
            return fol[5]
        if y <= 21 and x <= 7:
            return fol[4]
        if y >= 23:
            return fol[2]
        return fol[3]

    draw_leaf_from_mask(img, leaf_1_mask, shade_leaf1)
    for px, py, c in [
        (4, 17, fol[6]), (5, 18, fol[6]), (3, 18, fol[5]),
        (2, 19, fol[6]), (2, 20, fol[5]), (6, 18, fol[4]),
        (7, 19, fol[4]), (2, 22, fol[4]), (2, 23, fol[3]),
        (3, 24, fol[2]), (4, 25, fol[1]), (5, 25, fol[1]),
        (4, 19, fol[3]), (5, 20, fol[2]),
        # Lateral veins
        (5, 19, fol[5]), (4, 18, fol[5]), (3, 23, fol[4]), (4, 23, fol[4]),
    ]:
        pset(img, px, py, c)

    # 6. Low-Right ground-hugging wavy paddle leaf (Leaf 5 - fed by Stalk 5)
    leaf_5_mask = mask_from_scanlines({
        16: [(25, 27)],
        17: [(23, 28)],
        18: [(22, 29)],
        19: [(22, 30)],
        20: [(22, 30)],
        21: [(22, 29)],
        22: [(22, 30)],
        23: [(23, 30)],
        24: [(23, 29)],
        25: [(24, 29)],
        26: [(25, 28)],
    })

    def shade_leaf5(x, y):
        if y >= 25 or (y == 24 and x >= 26) or x == 29:
            return fol[1]
        if y <= 19 and x <= 26:
            return fol[4]
        if y <= 20 and x <= 27:
            return fol[3]
        return fol[2]

    draw_leaf_from_mask(img, leaf_5_mask, shade_leaf5)
    for px, py, c in [
        (25, 17, fol[5]), (26, 18, fol[5]), (24, 18, fol[5]),
        (24, 19, fol[4]), (27, 18, fol[4]), (28, 19, fol[3]),
        (28, 20, fol[3]), (28, 22, fol[3]), (27, 24, fol[2]),
        (26, 25, fol[1]), (27, 25, fol[1]),
        # Lateral veins
        (26, 19, fol[5]), (27, 19, fol[4]), (27, 23, fol[4]), (26, 23, fol[3]),
    ]:
        pset(img, px, py, c)

    # 7. Deep crown base shadow between stalks right above ground (y=23..26 only, keeping upper V-fan open!)
    for y, x1, x2 in [(24, 11, 20), (25, 10, 21), (26, 10, 21)]:
        hspan(img, y, x1, x2, maple[0])

    # 8. Six thick scarlet rhubarb stalks fanning radially out from the ground crown (NO central trunk!)

    # Stalk 6: Center-Right stalk fanning up-right into Leaf B0 ((16,26) -> (19,11))
    stalk6_rows = [
        (11, 18, [red[3], red[2]], None, maple[0]),
        (12, 18, [red[3], red[2]], maple[0], maple[0]),
        (13, 18, [red[3], red[2]], maple[0], maple[0]),
        (14, 18, [red[3], red[2]], maple[0], maple[0]),
        (15, 17, [red[3], red[2], red[1]], maple[0], maple[0]),
        (16, 17, [red[4], red[3], red[1]], maple[0], maple[0]),
        (17, 17, [red[4], red[3], red[1]], maple[0], maple[0]),
        (18, 17, [red[3], red[2]], maple[0], maple[0]),
        (19, 17, [red[4], red[2]], maple[0], maple[0]),
        (20, 17, [red[3], red[2]], maple[0], maple[0]),
        (21, 16, [red[3], red[2], red[1]], None, maple[0]),
        (22, 16, [red[3], red[2]], None, maple[0]),
        (23, 16, [red[3], red[2]], None, maple[0]),
        (24, 16, [red[3], red[2]], None, maple[0]),
        (25, 16, [red[3], red[1]], None, maple[0]),
        (26, 16, [red[4], red[2]], None, None),
    ]
    for y, xs, cols, l_out, r_out in stalk6_rows:
        if l_out is not None:
            pset(img, xs - 1, y, l_out)
        for i, c in enumerate(cols):
            pset(img, xs + i, y, c)
        if r_out is not None:
            pset(img, xs + len(cols), y, r_out)

    # Stalk 2: Upper-Left 45-degree stalk fanning from (12,26) out to Leaf 2 at (6,13)
    stalk2_rows = [
        (14, 6, [red[5], red[3]], None, red[0]),
        (15, 7, [red[5], red[3]], red[0], red[0]),
        (16, 7, [red[4], red[3]], red[0], red[0]),
        (17, 8, [red[5], red[3]], red[0], red[0]),
        (18, 8, [red[4], red[3]], red[0], red[0]),
        (19, 9, [red[5], red[3]], red[0], red[0]),
        (20, 9, [red[4], red[3]], red[0], red[0]),
        (21, 10, [red[5], red[3]], red[0], red[0]),
        (22, 10, [red[4], red[3]], red[0], red[0]),
        (23, 11, [red[4], red[3]], red[0], red[0]),
        (24, 11, [red[4], red[3]], red[0], maple[0]),
        (25, 11, [red[5], red[3]], red[0], maple[0]),
        (26, 11, [pink[4], red[3]], red[0], None),
    ]
    for y, xs, cols, l_out, r_out in stalk2_rows:
        if l_out is not None:
            pset(img, xs - 1, y, l_out)
        for i, c in enumerate(cols):
            pset(img, xs + i, y, c)
        if r_out is not None:
            pset(img, xs + len(cols), y, r_out)

    # Stalk 4: Upper-Right 45-degree stalk fanning from (19,26) out to Leaf 4 at (25,13)
    stalk4_rows = [
        (14, 24, [red[4], red[2]], red[0], None),
        (15, 23, [red[4], red[2]], red[0], red[0]),
        (16, 23, [red[4], red[2]], red[0], red[0]),
        (17, 22, [red[4], red[2]], red[0], red[0]),
        (18, 22, [red[3], red[2]], red[0], red[0]),
        (19, 21, [red[4], red[2]], red[0], red[0]),
        (20, 21, [red[3], red[2]], red[0], red[0]),
        (21, 20, [red[4], red[2]], red[0], red[0]),
        (22, 20, [red[3], red[2]], red[0], red[0]),
        (23, 19, [red[3], red[2]], red[0], red[0]),
        (24, 19, [red[3], red[1]], maple[0], red[0]),
        (25, 19, [red[4], red[2]], maple[0], red[0]),
        (26, 19, [red[4], red[2]], None, red[0]),
    ]
    for y, xs, cols, l_out, r_out in stalk4_rows:
        if l_out is not None:
            pset(img, xs - 1, y, l_out)
        for i, c in enumerate(cols):
            pset(img, xs + i, y, c)
        if r_out is not None:
            pset(img, xs + len(cols), y, r_out)

    # Stalk 1: Low-Left wide-fanning stalk from (10,26) out onto Leaf 1 blade ((3,21))
    stalk1_rows = [
        (26, 9, [pink[4], red[3]], red[0], maple[0]),
        (25, 8, [red[5], red[3], red[2]], red[0], maple[0]),
        (24, 7, [red[5], red[3], red[2]], red[0], red[0]),
        (23, 6, [red[5], red[4], red[2]], None, red[0]),
        (22, 5, [red[4], red[4], red[3]], None, None),
        (21, 3, [red[3], red[4], red[3]], None, None),
    ]
    for y, xs, cols, l_out, r_out in stalk1_rows:
        if l_out is not None:
            pset(img, xs - 1, y, l_out)
        for i, c in enumerate(cols):
            pset(img, xs + i, y, c)
        if r_out is not None:
            pset(img, xs + len(cols), y, r_out)
    # Underside & upper transition outline on Stalk 1
    pset(img, 6, 24, red[0])
    pset(img, 7, 25, red[0])
    pset(img, 8, 22, red[0])

    # Stalk 5: Low-Right wide-fanning stalk from (21,26) out onto Leaf 5 blade ((28,21))
    stalk5_rows = [
        (26, 21, [red[4], red[2]], maple[0], red[0]),
        (25, 21, [red[4], red[3], red[1]], maple[0], red[0]),
        (24, 22, [red[4], red[3], red[1]], red[0], red[0]),
        (23, 23, [red[3], red[4], red[2]], red[0], None),
        (22, 24, [red[3], red[4], red[2]], None, None),
        (21, 26, [red[3], red[3], red[2]], None, None),
    ]
    for y, xs, cols, l_out, r_out in stalk5_rows:
        if l_out is not None:
            pset(img, xs - 1, y, l_out)
        for i, c in enumerate(cols):
            pset(img, xs + i, y, c)
        if r_out is not None:
            pset(img, xs + len(cols), y, r_out)
    pset(img, 25, 24, red[0])
    pset(img, 24, 25, red[0])
    pset(img, 23, 22, red[0])

    # 9. Raised Center-Front Broad Crinkled Paddle Leaf (Leaf 3 - cordate notch at x=13..14, y=14)
    leaf_3_mask = mask_from_scanlines({
        4: [(12, 15)],
        5: [(10, 17)],
        6: [(9, 18)],
        7: [(8, 19)],
        8: [(8, 19)],
        9: [(9, 18)],
        10: [(8, 20)],
        11: [(8, 20)],
        12: [(8, 19)],
        13: [(9, 19)],
        14: [(9, 12), (15, 19)],
        15: [(10, 11), (16, 18)],
    })

    def shade_leaf3(x, y):
        if y >= 14:
            return fol[1]
        if y == 13 and (x <= 11 or x >= 17):
            return fol[2]
        if x <= 13 and y <= 9:
            return fol[5]
        if x <= 15 and y <= 11:
            return fol[4]
        if x >= 18:
            return fol[2]
        return fol[3]

    draw_leaf_from_mask(img, leaf_3_mask, shade_leaf3, cast_shadow=True)

    # Stalk 3: Hero foreground scarlet stalk curving up-left from crown (15,27) right into Leaf 3's cordate notch!
    stalk3_rows = [
        (14, 13, [red[5], red[3]], fol[0], fol[0]),
        (15, 13, [red[5], red[4], red[2]], red[0], fol[0]),
        (16, 13, [red[5], red[3], red[2]], red[0], maple[0]),
        (17, 13, [red[5], red[3], red[2]], red[0], maple[0]),
        (18, 13, [red[4], red[3], red[2]], red[0], maple[0]),
        (19, 13, [red[5], red[4], red[2]], red[0], maple[0]),
        (20, 13, [red[4], red[3], red[2]], red[0], maple[0]),
        (21, 14, [red[5], red[3], red[2]], red[0], maple[0]),
        (22, 14, [red[4], red[3], red[2]], red[0], maple[0]),
        (23, 14, [red[5], red[3], red[2]], red[0], maple[0]),
        (24, 14, [red[4], red[3], red[2]], red[0], maple[0]),
        (25, 14, [red[5], red[4], red[2]], red[0], maple[0]),
        (26, 14, [pink[4], red[4], red[3]], maple[0], maple[0]),
    ]
    for y, xs, cols, l_out, r_out in stalk3_rows:
        if l_out is not None:
            pset(img, xs - 1, y, l_out)
        for i, c in enumerate(cols):
            pset(img, xs + i, y, c)
        if r_out is not None:
            pset(img, xs + len(cols), y, r_out)

    # Leaf 3 top-plane scarlet midrib, lateral herringbone veins, and crinkled bullate puffs
    for px, py, c in [
        # Scarlet midrib continuing seamlessly from Stalk 3 across raised top plane
        (13, 13, red[4]), (14, 13, red[3]),
        (14, 12, red[4]), (14, 11, red[4]), (14, 10, red[3]),
        (14, 9, red[4]), (14, 8, fol[5]), (13, 7, fol[5]),
        # Sunlit crinkles & lateral veins on left half
        (12, 5, fol[6]), (13, 5, fol[5]), (11, 6, fol[6]),
        (10, 7, fol[6]), (11, 7, fol[5]), (12, 8, fol[4]),
        (10, 8, fol[4]), (11, 9, fol[3]),
        (9, 10, fol[5]), (10, 10, fol[6]), (11, 10, fol[5]), (12, 11, fol[5]),
        (10, 11, fol[4]), (11, 12, fol[3]), (10, 13, fol[2]),
        # Crinkles & lateral veins on right half
        (15, 6, fol[4]), (16, 6, fol[5]), (17, 7, fol[4]),
        (15, 8, fol[4]), (16, 8, fol[5]), (17, 8, fol[3]),
        (15, 10, fol[4]), (16, 10, fol[5]), (17, 9, fol[5]), (18, 10, fol[4]),
        (16, 11, fol[3]), (17, 11, fol[2]), (18, 11, fol[3]),
        (16, 12, fol[3]), (17, 12, fol[4]), (18, 12, fol[2]),
        (17, 13, fol[2]), (16, 14, fol[1]), (17, 14, fol[1]),
    ]:
        pset(img, px, py, c)

    # 10. Tight low rhubarb crown sheaths & earthy garden soil mound at ground level (y=26..29, x=8..23)
    # Pale pinkish-crimson crown bud clasps around the emerging stalk bases
    for px, py, c in [
        (10, 26, pink[4]), (11, 26, pink[5]), (11, 27, pink[3]),
        (13, 26, pink[3]), (14, 27, pink[5]), (15, 27, pink[4]),
        (17, 26, pink[3]), (18, 27, pink[3]),
        (20, 26, pink[3]), (20, 27, pink[2]),
    ]:
        pset(img, px, py, c)

    # Low irregular soil clods hugging the crown base (only 2-3px high so stalks clearly emerge from ground)
    soil_pixels = [
        # Top-left lit soil clods
        (9, 27, soil[0]), (10, 27, soil[3]), (11, 27, soil[4]), (12, 27, soil[3]),
        (13, 27, soil[2]), (16, 27, soil[3]), (17, 27, soil[2]),
        (19, 27, soil[2]), (21, 27, soil[1]), (22, 27, soil[0]),
        # Main low soil row y=28
        (8, 28, soil[0]), (9, 28, soil[2]), (10, 28, soil[3]), (11, 28, soil[3]),
        (12, 28, soil[2]), (13, 28, soil[3]), (14, 28, soil[4]), (15, 28, soil[3]),
        (16, 28, soil[2]), (17, 28, soil[2]), (18, 28, soil[1]), (19, 28, soil[2]),
        (20, 28, soil[1]), (21, 28, soil[1]), (22, 28, soil[0]),
        # Shaded bottom edge of soil mound y=29
        (9, 29, soil[0]), (10, 29, soil[1]), (11, 29, soil[1]), (12, 29, soil[0]),
        (13, 29, soil[1]), (14, 29, soil[2]), (15, 29, soil[1]), (16, 29, soil[1]),
        (17, 29, soil[0]), (18, 29, soil[1]), (19, 29, soil[0]), (20, 29, soil[0]),
    ]
    for px, py, c in soil_pixels:
        pset(img, px, py, c)

    return img


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-rhubarb-crown": (draw_rhubarb_crown(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        verify_sprite(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()