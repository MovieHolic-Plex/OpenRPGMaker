import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

RAW_PALETTE = {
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


P = {name: [hex_to_rgb(c) for c in shades] for name, shades in RAW_PALETTE.items()}
VALID_RGB = {rgb for shades in P.values() for rgb in shades}


def px(img, x, y, rgb):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img, x0, x1, y, rgb):
    for x in range(x0, x1 + 1):
        px(img, x, y, rgb)


def vline(img, x, y0, y1, rgb):
    for y in range(y0, y1 + 1):
        px(img, x, y, rgb)


def rect(img, x0, y0, x1, y1, rgb):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=(rgb[0], rgb[1], rgb[2], 255))


def draw_open_foreedge_atlas():
    """32x16: Thick green atlas partly fanned open on the floor, exposing broad blue river
    and ochre hill bands painted across its sloping page edges."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    gr = P["green"]
    cr = P["cream"]
    bl = P["blue"]
    yl = P["yellow"]
    og = P["orange"]
    sh = P["asphalt"]

    # 1. Soft opaque contact shadow under book
    hline(img, 5, 29, 15, sh[1])
    hline(img, 7, 28, 15, sh[0])
    hline(img, 3, 4, 14, sh[1])
    px(img, 30, 14, sh[1])
    px(img, 30, 13, sh[1])

    # 2. Lower green hard cover board resting on floor, protruding under fanned pages
    hline(img, 4, 29, 14, gr[0])
    hline(img, 3, 29, 13, gr[2])
    hline(img, 4, 14, 13, gr[3])
    px(img, 3, 13, gr[0])
    # Right corner of lower board peeking past sloping fore-edge
    px(img, 29, 11, gr[0])
    px(img, 29, 12, gr[0])
    px(img, 29, 13, gr[0])
    px(img, 28, 11, gr[2])
    px(img, 28, 12, gr[2])
    # Brass corner protectors on lower cover
    px(img, 4, 13, yl[3])
    px(img, 5, 13, yl[2])
    px(img, 4, 14, yl[0])
    px(img, 27, 13, yl[3])
    px(img, 28, 13, yl[4])
    px(img, 28, 12, yl[3])
    px(img, 27, 14, yl[0])
    px(img, 28, 14, yl[0])

    # 3. Left rounded green spine and open fanned cream page wedge
    px(img, 2, 2, gr[0])
    vline(img, 1, 3, 7, gr[0])
    vline(img, 2, 8, 12, gr[0])
    px(img, 3, 12, gr[0])
    vline(img, 2, 3, 7, gr[2])
    vline(img, 3, 2, 6, gr[3])
    vline(img, 2, 9, 11, gr[1])
    # Gold spine ribs
    px(img, 2, 4, yl[3])
    px(img, 3, 4, yl[4])
    px(img, 2, 6, yl[2])
    px(img, 3, 6, yl[3])

    # Fanned paper cross-section on left end between upper and lower covers
    left_fan = {
        6: [(4, cr[0]), (5, cr[5]), (6, cr[4])],
        7: [(3, cr[1]), (4, cr[5]), (5, cr[3]), (6, cr[5])],
        8: [(3, cr[2]), (4, cr[3]), (5, cr[5]), (6, cr[4])],
        9: [(3, gr[2]), (4, cr[4]), (5, cr[2]), (6, cr[5])],
        10: [(3, gr[1]), (4, cr[2]), (5, cr[5]), (6, cr[3])],
        11: [(3, gr[1]), (4, cr[3]), (5, cr[4]), (6, cr[5])],
        12: [(4, gr[2]), (5, cr[2]), (6, cr[4])],
    }
    for y, row_pts in left_fan.items():
        for x, col in row_pts:
            px(img, x, y, col)

    # 4. Sloping fanned page block base & right stepped paper margin
    right_steps = {5: 26, 6: 27, 7: 27, 8: 28, 9: 28, 10: 28, 11: 28, 12: 28}
    for y, xr in right_steps.items():
        for x in range(7, xr):
            px(img, x, y, cr[5] if (y % 2 == 1) else cr[4])
        px(img, xr, y, cr[0])
        px(img, xr - 1, y, cr[5] if (y % 2 == 0) else cr[3])
        if xr - 2 >= 26:
            px(img, xr - 2, y, cr[4] if (y % 2 == 0) else cr[2])

    # Top inner page plane exposed under lifted right half of upper cover
    hline(img, 16, 25, 5, cr[6])
    px(img, 16, 5, cr[1])
    px(img, 25, 5, cr[4])

    # 5. Fore-edge painting across sloping fanned page edges (x=7..26, y=6..12)
    # Broad blue river (3px tall band winding across ochre hill bands)
    for x in range(7, 27):
        if x <= 10:
            r_top = 8
        elif x <= 14:
            r_top = 7
        elif x <= 19:
            r_top = 8
        else:
            r_top = 9

        # Upper ochre hill band above river
        for y in range(6, r_top):
            if y == 6 and (8 <= x <= 10 or 18 <= x <= 23):
                col = yl[4]
            elif y == 6:
                col = yl[3] if (x % 2 == 0) else og[4]
            elif y == 7:
                col = og[4] if (18 <= x <= 22) else (yl[2] if x % 2 == 0 else og[3])
            else:
                col = og[3] if (x % 2 == 1) else yl[1]
            px(img, x, y, col)

        # Broad 3px blue river band
        px(img, x, r_top, bl[3] if (12 <= x <= 15 or 21 <= x <= 23) else bl[2])
        mid_river = bl[5] if (8 <= x <= 10 or 13 <= x <= 16 or 21 <= x <= 24) else bl[4]
        px(img, x, r_top + 1, mid_river)
        px(img, x, r_top + 2, bl[4] if (x % 3 != 0) else bl[3])

        # Lower foreground ochre hill band below river
        b_start = r_top + 3
        for y in range(b_start, 13):
            if y == b_start:
                col = yl[4] if (11 <= x <= 13) else (yl[3] if x % 2 == 0 else og[4])
            elif y == b_start + 1 and y < 12:
                col = og[3] if (x % 2 == 0) else yl[2]
            else:
                col = og[2] if (x % 2 == 0) else yl[1]
            px(img, x, y, col)

    # Extra foreground ochre hill crest rising slightly on right bank
    px(img, 25, 11, yl[3])
    px(img, 26, 11, og[3])
    # Subtle cover overhang shadow at top of left fore-edge
    hline(img, 7, 15, 6, yl[1])
    px(img, 8, 6, yl[2])
    px(img, 9, 6, yl[2])

    # 6. Upper green hard cover (3/4 top plane, lifted 1px higher on right half)
    hline(img, 4, 25, 1, gr[0])
    vline(img, 26, 2, 4, gr[0])
    hline(img, 4, 15, 5, gr[0])
    hline(img, 16, 25, 4, gr[0])

    # Lit green leather top plane
    hline(img, 4, 12, 2, gr[4])
    hline(img, 13, 22, 2, gr[3])
    hline(img, 23, 25, 2, gr[2])
    hline(img, 4, 18, 3, gr[3])
    hline(img, 19, 25, 3, gr[2])
    hline(img, 4, 9, 4, gr[3])
    hline(img, 10, 15, 4, gr[2])

    # Gold atlas corner tooling and embossed globe/compass motif
    px(img, 5, 2, yl[4])
    px(img, 24, 2, yl[3])
    px(img, 5, 4, yl[3])

    px(img, 12, 2, yl[4])
    px(img, 13, 2, yl[3])
    px(img, 14, 2, yl[4])
    px(img, 11, 3, yl[3])
    px(img, 12, 3, gr[1])
    px(img, 13, 3, yl[4])
    px(img, 14, 3, gr[1])
    px(img, 15, 3, yl[2])
    px(img, 12, 4, yl[2])
    px(img, 13, 4, yl[3])
    px(img, 14, 4, yl[2])

    return img


def draw_sawtooth_folio_rack():
    """32x32: Three broad red portfolios stand in an oak rack with sawtooth sideboards,
    their covers stepping downward toward the open front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ok = P["cha"]
    rd = P["red"]
    cr = P["cream"]
    yl = P["yellow"]
    ik = P["ink"]
    sh = P["asphalt"]

    # 1. Floor contact shadow
    hline(img, 3, 7, 30, sh[0])
    px(img, 2, 30, sh[1])
    hline(img, 4, 6, 31, sh[1])

    hline(img, 24, 28, 30, sh[0])
    px(img, 29, 30, sh[1])
    hline(img, 25, 27, 31, sh[1])

    hline(img, 7, 24, 30, sh[0])
    hline(img, 9, 22, 31, sh[1])

    # 2. Rear oak crest rail behind tallest portfolio
    hline(img, 6, 25, 1, ok[0])
    hline(img, 6, 16, 2, ok[6])
    hline(img, 17, 25, 2, ok[5])
    px(img, 5, 2, ok[0])
    px(img, 26, 2, ok[0])
    px(img, 5, 3, ok[0])
    px(img, 6, 3, ok[5])
    px(img, 25, 3, ok[4])
    px(img, 26, 3, ok[0])

    # Helper for upper stepped portfolios (Tier 1 & Tier 2)
    def draw_tier_folio(y_top):
        hline(img, 7, 24, y_top, rd[0])
        vline(img, 7, y_top, y_top + 5, rd[0])
        vline(img, 24, y_top, y_top + 5, rd[0])
        # Thick red top fold + cream paper sheets inside
        hline(img, 8, 16, y_top + 1, rd[5])
        hline(img, 17, 23, y_top + 1, rd[4])
        hline(img, 9, 16, y_top + 2, cr[6])
        hline(img, 17, 22, y_top + 2, cr[4])
        px(img, 8, y_top + 2, rd[4])
        px(img, 23, y_top + 2, rd[3])
        # Visible upper cover strip
        hline(img, 8, 15, y_top + 3, rd[3])
        hline(img, 16, 23, y_top + 3, rd[2])
        hline(img, 8, 13, y_top + 4, rd[3])
        hline(img, 14, 23, y_top + 4, rd[2])
        hline(img, 8, 23, y_top + 5, rd[1])
        # Center ribbon tie peek
        px(img, 15, y_top + 3, ik[1])
        px(img, 16, y_top + 4, ik[1])

    # 3. Portfolio 1 (back, highest: y=3..8) & Portfolio 2 (middle: y=9..14)
    draw_tier_folio(3)
    draw_tier_folio(9)

    # 4. Portfolio 3 (front, lowest: y=15..26, fully exposed to open front)
    hline(img, 7, 24, 15, rd[0])
    vline(img, 7, 15, 26, rd[0])
    vline(img, 24, 15, 26, rd[0])
    hline(img, 7, 24, 26, rd[0])

    # Top plane of Portfolio 3
    hline(img, 8, 16, 16, rd[5])
    hline(img, 17, 23, 16, rd[4])
    hline(img, 9, 16, 17, cr[6])
    hline(img, 17, 22, 17, cr[4])
    px(img, 8, 17, rd[4])
    px(img, 23, 17, rd[3])

    # Broad front red cover (y=18..25, x=8..23)
    for y in range(18, 26):
        for x in range(8, 24):
            if y == 18:
                col = rd[4] if x <= 14 else (rd[3] if x <= 21 else rd[2])
            elif y <= 21:
                col = rd[4] if x <= 10 else (rd[3] if x <= 18 else rd[2])
            elif y <= 24:
                col = rd[3] if x <= 14 else (rd[2] if x <= 21 else rd[1])
            else:
                col = rd[2] if x <= 12 else rd[1]
            px(img, x, y, col)

    # Portfolio top closing flap seam & black ribbon bow clasp
    px(img, 9, 19, rd[1])
    px(img, 10, 19, rd[1])
    px(img, 21, 19, rd[1])
    px(img, 22, 19, rd[1])
    hline(img, 11, 17, 19, rd[4])
    hline(img, 11, 20, 20, rd[1])

    px(img, 15, 20, ik[1])
    px(img, 16, 20, ik[1])
    px(img, 14, 21, ik[1])
    px(img, 17, 21, ik[1])
    px(img, 15, 21, ik[0])
    px(img, 16, 22, ik[1])

    # Cream index label on front red cover
    hline(img, 13, 18, 23, cr[5])
    px(img, 14, 23, cr[1])
    px(img, 16, 23, cr[1])
    px(img, 17, 23, cr[1])
    hline(img, 13, 18, 24, cr[3])

    # Brass/ochre protective portfolio corners
    px(img, 8, 24, yl[3])
    px(img, 8, 25, yl[2])
    px(img, 9, 25, yl[3])
    px(img, 23, 24, yl[2])
    px(img, 23, 25, yl[1])
    px(img, 22, 25, yl[2])

    # 5. Oak Sawtooth Sideboards (3 prominent stepped sawtooth teeth on left and right)
    vline(img, 6, 3, 29, ok[0])
    vline(img, 25, 3, 29, ok[0])

    # Left sideboard Tooth 1 (y=3..8)
    px(img, 5, 3, ok[0])
    px(img, 4, 4, ok[0])
    px(img, 5, 4, ok[7])
    px(img, 3, 5, ok[0])
    px(img, 4, 5, ok[7])
    px(img, 5, 5, ok[5])
    for y in (6, 7):
        px(img, 2, y, ok[0])
        px(img, 3, y, ok[6] if y == 6 else ok[5])
        px(img, 4, y, ok[5] if y == 6 else ok[4])
        px(img, 5, y, ok[5] if y == 6 else ok[4])
    hline(img, 2, 4, 8, ok[0])
    px(img, 5, 8, ok[2])

    # Left sideboard Tooth 2 (y=9..14) & Tooth 3 (y=15..20)
    for y0 in (9, 15):
        px(img, 4, y0, ok[0])
        px(img, 5, y0, ok[6])
        px(img, 3, y0 + 1, ok[0])
        px(img, 4, y0 + 1, ok[7])
        px(img, 5, y0 + 1, ok[5])
        for dy in (2, 3, 4):
            y = y0 + dy
            px(img, 2, y, ok[0])
            px(img, 3, y, ok[7] if dy == 2 else (ok[6] if dy == 3 else ok[5]))
            px(img, 4, y, ok[5] if dy < 4 else ok[4])
            px(img, 5, y, ok[5] if dy < 4 else ok[4])
        if y0 == 9:
            hline(img, 2, 4, y0 + 5, ok[0])
            px(img, 5, y0 + 5, ok[2])
        else:
            px(img, 2, y0 + 5, ok[0])
            px(img, 3, y0 + 5, ok[0])
            px(img, 4, y0 + 5, ok[3])
            px(img, 5, y0 + 5, ok[4])

    # Left front oak leg/pillar (y=21..29)
    vline(img, 3, 21, 29, ok[0])
    hline(img, 3, 6, 29, ok[0])
    vline(img, 4, 21, 25, ok[6])
    vline(img, 4, 26, 28, ok[5])
    vline(img, 5, 21, 28, ok[4])
    px(img, 5, 23, ok[3])
    px(img, 5, 27, ok[3])

    # Right sideboard Tooth 1 (y=3..8)
    px(img, 26, 3, ok[0])
    px(img, 27, 4, ok[0])
    px(img, 26, 4, ok[6])
    px(img, 28, 5, ok[0])
    px(img, 27, 5, ok[6])
    px(img, 26, 5, ok[4])
    for y in (6, 7):
        px(img, 29, y, ok[0])
        px(img, 28, y, ok[5] if y == 6 else ok[3])
        px(img, 27, y, ok[4] if y == 6 else ok[3])
        px(img, 26, y, ok[4] if y == 6 else ok[3])
    hline(img, 27, 29, 8, ok[0])
    px(img, 26, 8, ok[2])

    # Right sideboard Tooth 2 (y=9..14) & Tooth 3 (y=15..20)
    for y0 in (9, 15):
        px(img, 27, y0, ok[0])
        px(img, 26, y0, ok[5])
        px(img, 28, y0 + 1, ok[0])
        px(img, 27, y0 + 1, ok[6])
        px(img, 26, y0 + 1, ok[4])
        for dy in (2, 3, 4):
            y = y0 + dy
            px(img, 29, y, ok[0])
            px(img, 28, y, ok[5] if dy == 2 else (ok[4] if dy == 3 else ok[3]))
            px(img, 27, y, ok[4] if dy < 4 else ok[3])
            px(img, 26, y, ok[4] if dy < 4 else ok[3])
        if y0 == 9:
            hline(img, 27, 29, y0 + 5, ok[0])
            px(img, 26, y0 + 5, ok[2])
        else:
            px(img, 28, y0 + 5, ok[0])
            px(img, 29, y0 + 5, ok[0])
            px(img, 27, y0 + 5, ok[2])
            px(img, 26, y0 + 5, ok[3])

    # Right front oak leg/pillar (y=21..29)
    vline(img, 28, 21, 29, ok[0])
    hline(img, 25, 28, 29, ok[0])
    vline(img, 26, 21, 28, ok[4])
    vline(img, 27, 21, 28, ok[2])
    px(img, 26, 24, ok[3])
    px(img, 26, 27, ok[3])

    # 6. Open front low oak bottom cradle rail & retaining lip pegs
    hline(img, 7, 16, 27, ok[6])
    hline(img, 17, 24, 27, ok[5])
    hline(img, 7, 15, 28, ok[4])
    hline(img, 16, 24, 28, ok[3])
    hline(img, 7, 24, 29, ok[0])

    # Left & right small oak retaining pegs holding Front Portfolio
    px(img, 10, 25, ok[0])
    px(img, 11, 25, ok[0])
    px(img, 10, 26, ok[7])
    px(img, 11, 26, ok[5])
    px(img, 12, 26, ok[0])

    px(img, 20, 25, ok[0])
    px(img, 21, 25, ok[0])
    px(img, 20, 26, ok[6])
    px(img, 21, 26, ok[4])
    px(img, 22, 26, ok[0])

    return img


def draw_scroll_end_reading_seat():
    """32x32: Cream upholstered chair curls forward at the top like a broad paper roll,
    with the spiral visible on one side above a dark walnut seat."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cr = P["cream"]
    dw = P["darkwood"]
    wd = P["wood"]
    sh = P["asphalt"]

    # 1. Floor contact shadow
    hline(img, 8, 11, 28, sh[1])
    px(img, 9, 28, sh[0])
    hline(img, 24, 28, 28, sh[1])
    hline(img, 25, 27, 28, sh[0])

    hline(img, 5, 22, 30, sh[1])
    hline(img, 3, 7, 30, sh[0])
    hline(img, 4, 6, 31, sh[1])
    hline(img, 19, 23, 30, sh[0])
    hline(img, 20, 22, 31, sh[1])

    # 2. Rear dark walnut legs & stretchers
    vline(img, 8, 25, 27, dw[0])
    vline(img, 10, 25, 27, dw[0])
    px(img, 9, 27, dw[0])
    px(img, 9, 25, dw[1])
    px(img, 9, 26, dw[2])

    vline(img, 25, 21, 27, dw[0])
    vline(img, 27, 20, 27, dw[0])
    px(img, 26, 27, dw[0])
    vline(img, 26, 20, 26, dw[2])
    px(img, 26, 21, dw[1])

    # Side stretcher joining front-right leg to rear-right leg
    px(img, 23, 27, dw[0])
    px(img, 24, 26, dw[0])
    px(img, 25, 26, dw[0])
    px(img, 23, 26, dw[2])
    px(img, 24, 25, dw[2])
    px(img, 23, 25, dw[0])
    px(img, 24, 24, dw[0])

    # Front horizontal walnut stretcher rail
    hline(img, 7, 19, 26, dw[0])
    hline(img, 7, 13, 27, dw[3])
    hline(img, 14, 19, 27, dw[2])
    hline(img, 7, 19, 28, dw[0])

    # 3. Dark walnut seat platform (broad 3/4 top plane + moulded front & receding right rail)
    px(img, 5, 18, dw[0])
    px(img, 4, 19, dw[0])
    vline(img, 3, 20, 24, dw[0])

    # Receding right walnut seat edge
    vline(img, 27, 17, 20, dw[0])
    px(img, 26, 21, dw[0])
    px(img, 25, 22, dw[0])
    px(img, 24, 23, dw[0])
    px(img, 23, 24, dw[0])

    vline(img, 26, 17, 19, dw[2])
    px(img, 26, 20, dw[1])
    px(img, 25, 19, dw[2])
    px(img, 25, 20, dw[2])
    px(img, 25, 21, dw[1])
    px(img, 24, 21, dw[2])
    px(img, 24, 22, dw[1])
    px(img, 23, 23, dw[2])

    # Broad sculpted dark walnut seat top plane (y=18..22)
    hline(img, 6, 25, 18, dw[2])
    hline(img, 5, 15, 19, dw[4])
    hline(img, 16, 24, 19, dw[3])
    hline(img, 11, 13, 19, dw[2])

    hline(img, 4, 11, 20, dw[5])
    hline(img, 12, 19, 20, dw[4])
    hline(img, 20, 24, 20, dw[3])

    hline(img, 4, 14, 21, dw[5])
    hline(img, 15, 20, 21, dw[4])
    hline(img, 21, 23, 21, dw[3])
    # Subtle carved saddle-seat contours
    hline(img, 8, 10, 21, dw[4])
    hline(img, 15, 17, 21, dw[3])

    # Front bullnose highlight of dark walnut seat
    px(img, 4, 22, dw[5])
    hline(img, 5, 11, 22, wd[4])
    hline(img, 12, 17, 22, dw[5])
    hline(img, 18, 22, 22, dw[4])
    px(img, 23, 22, dw[3])

    # Front dark walnut seat apron (y=23..25)
    hline(img, 4, 13, 23, dw[3])
    hline(img, 14, 22, 23, dw[2])
    hline(img, 4, 11, 24, dw[2])
    hline(img, 12, 22, 24, dw[1])
    hline(img, 4, 22, 25, dw[0])

    # Front-left and front-right dark walnut legs (y=25..30)
    vline(img, 4, 25, 30, dw[0])
    vline(img, 6, 25, 30, dw[0])
    px(img, 5, 30, dw[0])
    vline(img, 5, 25, 28, dw[4])
    px(img, 5, 29, dw[3])

    vline(img, 20, 25, 30, dw[0])
    vline(img, 22, 25, 30, dw[0])
    px(img, 21, 30, dw[0])
    vline(img, 21, 25, 28, dw[3])
    px(img, 21, 29, dw[2])

    # 4. Cream upholstered lower backrest (y=11..18)
    vline(img, 6, 11, 17, cr[0])
    hline(img, 7, 22, 18, cr[0])

    # Cast shadow under forward-curling scroll overhang
    hline(img, 7, 21, 11, cr[1])
    hline(img, 7, 15, 12, cr[3])
    hline(img, 16, 21, 12, cr[2])

    # Padded cream backrest front plane
    for y in range(13, 18):
        for x in range(7, 22):
            if y <= 15:
                col = cr[4] if x <= 15 else cr[3]
            else:
                col = cr[4] if x <= 13 else (cr[3] if x <= 19 else cr[2])
            px(img, x, y, col)

    # Two subtle button-tuft upholstery dimples
    px(img, 11, 14, cr[1])
    px(img, 11, 15, cr[5])
    px(img, 17, 14, cr[1])
    px(img, 17, 15, cr[4])

    # Receding right thickness of cream backrest below spiral roll
    px(img, 22, 11, cr[1])
    px(img, 22, 12, cr[1])
    vline(img, 22, 13, 17, cr[2])

    vline(img, 23, 11, 16, cr[2])
    px(img, 23, 17, cr[0])

    vline(img, 24, 11, 14, cr[2])
    vline(img, 24, 15, 16, cr[1])
    px(img, 24, 17, cr[0])

    vline(img, 25, 11, 15, cr[1])
    px(img, 25, 16, cr[0])
    vline(img, 26, 11, 15, cr[0])

    # 5. Broad forward-curling cream paper-roll crest (y=2..10, x=4..21)
    hline(img, 6, 21, 2, cr[0])
    px(img, 5, 3, cr[0])
    vline(img, 4, 4, 9, cr[0])
    px(img, 5, 10, cr[0])

    # Plump curved left roll edge
    px(img, 5, 4, cr[6])
    px(img, 5, 5, cr[6])
    px(img, 5, 6, cr[5])
    px(img, 5, 7, cr[4])
    px(img, 5, 8, cr[3])
    px(img, 5, 9, cr[2])

    # Broad horizontal roll top plane & forward-curling front lip
    hline(img, 6, 18, 3, cr[6])
    hline(img, 19, 20, 3, cr[5])

    hline(img, 6, 16, 4, cr[6])
    hline(img, 17, 20, 4, cr[5])

    hline(img, 6, 17, 5, cr[5])
    hline(img, 18, 20, 5, cr[4])

    hline(img, 6, 15, 6, cr[5])
    hline(img, 16, 20, 6, cr[4])

    hline(img, 6, 16, 7, cr[4])
    hline(img, 17, 20, 7, cr[3])

    hline(img, 6, 14, 8, cr[3])
    hline(img, 15, 20, 8, cr[2])

    hline(img, 6, 20, 9, cr[2])
    hline(img, 5, 21, 10, cr[0])

    # 6. Visible spiral end-cap on the right side of the broad roll (x=21..28, y=2..10)
    spiral_grid = [
        [0, 0, 0, 0, 0, 0, None, None],  # y=2
        [5, 5, 4, 4, 3, 2, 0, None],     # y=3
        [4, 3, 0, 0, 0, 3, 2, 0],        # y=4
        [4, 2, 0, 4, 3, 0, 2, 0],        # y=5
        [3, 2, 0, 4, 1, 0, 2, 0],        # y=6
        [3, 2, 0, 1, 3, 0, 2, 0],        # y=7
        [2, 2, 3, 3, 2, 0, 1, 0],        # y=8
        [2, 0, 0, 0, 0, 2, 0, None],     # y=9
        [0, 0, 1, 2, 2, 0, None, None],  # y=10
    ]
    for dy, row in enumerate(spiral_grid):
        y = 2 + dy
        for dx, idx in enumerate(row):
            if idx is not None:
                px(img, 21 + dx, y, cr[idx])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-open-foreedge-atlas", (32, 16), draw_open_foreedge_atlas()),
        ("fa-sawtooth-folio-rack", (32, 32), draw_sawtooth_folio_rack()),
        ("fa-scroll-end-reading-seat", (32, 32), draw_scroll_end_reading_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()