import math
import os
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def vline(px, w, h, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, color)


def rect_fill(px, w, h, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(px, w, h, x0, x1, y, color)


def draw_folded_peak(px, w, h, apex_x, apex_y, left_x, left_y, ridge_y, right_x, right_y, teal, shade_bias=0):
    """Draw a 3D folded paper mountain rising from a central vertical ridge with crisp teal[0] outline."""
    # Fill left sunlit facet (x from left_x..apex_x)
    for x in range(left_x, apex_x + 1):
        t = 0.0 if apex_x == left_x else (apex_x - x) / float(apex_x - left_x)
        y_top = int(round(apex_y + t * (left_y - apex_y)))
        y_bot = int(round(ridge_y + t * (left_y - ridge_y)))
        for y in range(y_top, y_bot + 1):
            if x == left_x or y == y_top or y == y_bot:
                put(px, w, h, x, y, teal[0])
            elif x == apex_x:
                put(px, w, h, x, y, teal[5] if y < ridge_y - 2 else teal[4])
            else:
                # Top-left paper light + subtle diagonal paper fold facet
                rel_y = (y - y_top) / max(1.0, float(y_bot - y_top))
                if y == y_top + 1 and shade_bias == 0:
                    col = teal[5]
                elif rel_y < 0.42 and shade_bias == 0:
                    col = teal[4]
                elif rel_y < 0.78:
                    col = teal[4 if shade_bias == 0 else 3]
                else:
                    col = teal[3]
                # Secondary crease line on larger facet
                if (apex_x - left_x) >= 6 and (x - left_x) + (y - left_y) == 3:
                    col = teal[5 if shade_bias == 0 else 4]
                put(px, w, h, x, y, col)

    # Fill right shaded facet (x from apex_x + 1..right_x)
    rx0 = apex_x + 1
    for x in range(rx0, right_x + 1):
        t = 0.0 if right_x == rx0 else (x - rx0) / float(right_x - rx0)
        y_top = int(round(apex_y + t * (right_y - apex_y)))
        y_bot = int(round(ridge_y + t * (right_y - ridge_y)))
        for y in range(y_top, y_bot + 1):
            if x == right_x or y == y_top or y == y_bot:
                put(px, w, h, x, y, teal[0])
            elif x == rx0:
                put(px, w, h, x, y, teal[1] if y > apex_y + 2 else teal[2])
            else:
                rel_y = (y - y_top) / max(1.0, float(y_bot - y_top))
                if rel_y < 0.45:
                    col = teal[2]
                else:
                    col = teal[1]
                if (right_x - rx0) >= 5 and (x - rx0) == (y - apex_y) // 2:
                    col = teal[3] if rel_y < 0.5 else teal[2]
                put(px, w, h, x, y, col)

    # Crisp apex cap
    put(px, w, h, apex_x, apex_y, teal[0])
    if rx0 <= right_x:
        put(px, w, h, rx0, apex_y, teal[0])


def make_popup_atlas():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ochre = PAL["yellow"]
    cream = PAL["cream"]
    teal = PAL["teal"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the open floor atlas
    hline(px, w, h, 2, 13, 28, asphalt[0])
    hline(px, w, h, 3, 12, 29, asphalt[1])
    hline(px, w, h, 18, 30, 28, asphalt[0])
    hline(px, w, h, 19, 29, 29, asphalt[1])
    hline(px, w, h, 13, 18, 29, ink[0])
    hline(px, w, h, 14, 17, 30, asphalt[0])
    vline(px, w, h, 30, 19, 28, asphalt[0])

    # 2. Ochre atlas covers spread flat beneath the pages (slight 3/4 perspective widening)
    for y in range(11, 28):
        inset = 3 if y < 15 else (2 if y < 20 else 1)
        xl, xr = inset, 31 - inset
        for x in range(xl, xr + 1):
            if y == 11 or y == 27 or x == xl or x == xr:
                put(px, w, h, x, y, ochre[0])
            elif x <= xl + 2:
                put(px, w, h, x, y, ochre[4] if x == xl + 1 and y < 24 else ochre[3])
            elif x >= xr - 2:
                put(px, w, h, x, y, ochre[1] if x == xr - 1 else ochre[2])
            elif y == 26:
                put(px, w, h, x, y, ochre[3] if x < 15 else ochre[2])
            else:
                put(px, w, h, x, y, ochre[2])

    # Spine hub dip at center front (x=14..17, y=27..28)
    hline(px, w, h, 13, 18, 28, ochre[0])
    put(px, w, h, 14, 27, ochre[3])
    put(px, w, h, 15, 27, ochre[4])
    put(px, w, h, 16, 27, ochre[2])
    put(px, w, h, 17, 27, ochre[1])

    # Golden-ochre corner clasps on front corners of cover
    put(px, w, h, 2, 26, ochre[5])
    put(px, w, h, 3, 26, ochre[4])
    put(px, w, h, 2, 25, ochre[4])
    put(px, w, h, 28, 26, ochre[3])
    put(px, w, h, 29, 26, ochre[4])
    put(px, w, h, 29, 25, ochre[3])

    # 3. Open cream pages & thick front/side cream page blocks
    def page_arch(x):
        if 7 <= x <= 11:
            return -1
        if 20 <= x <= 24:
            return -1
        if x in (15, 16):
            return 1
        return 0

    for x in range(3, 29):
        arch = page_arch(x)
        y_back = 11 + max(0, arch)
        if arch == -1:
            y_back = 10
        y_front_top = 21 + arch
        y_page_bot = 25 + (1 if 14 <= x <= 17 else 0)

        # Side bounds of page block
        if x == 3 or x == 28:
            # Outer side fanned page edge (visible on lower half)
            for y in range(14, y_page_bot + 1):
                if y == 14 or y == y_page_bot or x == 3 or x == 28:
                    put(px, w, h, x, y, cream[0])
            if x == 3:
                vline(px, w, h, 3, 15, y_page_bot - 1, cream[0])
            else:
                vline(px, w, h, 28, 15, y_page_bot - 1, cream[0])
            continue

        # Back edge outline of open pages
        put(px, w, h, x, y_back, cream[0])

        # Open top page surface
        for y in range(y_back + 1, y_front_top + 1):
            if x == 4:
                col = cream[4] if (y % 2 == 0) else cream[3]
            elif x == 27:
                col = cream[2] if (y % 2 == 0) else cream[1]
            elif x == 15:
                col = cream[2]
            elif x == 16:
                col = cream[1]
            elif x < 15:
                if 6 <= x <= 11 and y <= 15:
                    col = cream[6]
                elif x == 14:
                    col = cream[4] if y < 18 else cream[3]
                else:
                    col = cream[5]
            else:
                if x == 17:
                    col = cream[3]
                elif 20 <= x <= 24 and y <= 15:
                    col = cream[5]
                elif x >= 25:
                    col = cream[4]
                else:
                    col = cream[5] if y < 19 else cream[4]
            put(px, w, h, x, y, col)

        # Front lip of top sheet
        if x in (15, 16):
            lip = cream[2] if x == 15 else cream[1]
        elif 6 <= x <= 12:
            lip = cream[6]
        elif x < 15:
            lip = cream[5]
        elif 19 <= x <= 24:
            lip = cream[5]
        else:
            lip = cream[4]
        put(px, w, h, x, y_front_top, lip)

        # Thick layered cream page edges along front face (4-5 px deep)
        for y in range(y_front_top + 1, y_page_bot):
            dy = y - y_front_top
            if x == 15:
                col = cream[1]
            elif x == 16:
                col = cream[0] if dy >= 2 else cream[1]
            elif x < 15:
                if dy % 2 == 1:
                    col = cream[4] if x < 13 else cream[3]
                else:
                    col = cream[3] if (x + dy) % 3 != 0 else cream[5]
            else:
                if dy % 2 == 1:
                    col = cream[3] if x < 24 else cream[2]
                else:
                    col = cream[2] if x < 25 else cream[1]
            put(px, w, h, x, y, col)

        # Bottom outline of cream page block resting on ochre cover
        put(px, w, h, x, y_page_bot, cream[0])

    # Printed map details & cast shadow from mountains on right page
    for x, y in [(6, 17), (7, 18), (6, 19), (8, 19), (5, 15), (6, 14)]:
        put(px, w, h, x, y, cream[3])
    put(px, w, h, 7, 19, teal[3])
    put(px, w, h, 8, 20, teal[4])
    # Mountain cast shadow to the right on the open right page
    for y in range(15, 20):
        for x in range(22, 27):
            if (x - 21) + (y - 15) <= 6:
                put(px, w, h, x, y, cream[2] if x <= 24 else cream[3])

    # 4. Three folded teal paper mountains rising from the central crease (x=15..16)
    # Peak 1 (tallest central-back mountain centered directly over spine crease x=15..16)
    draw_folded_peak(
        px, w, h,
        apex_x=15, apex_y=2,
        left_x=8, left_y=15,
        ridge_y=16,
        right_x=23, right_y=15,
        teal=teal, shade_bias=0
    )

    # Peak 2 (medium left-front folded mountain anchored into central crease at x=15)
    draw_folded_peak(
        px, w, h,
        apex_x=10, apex_y=6,
        left_x=5, left_y=17,
        ridge_y=19,
        right_x=15, right_y=18,
        teal=teal, shade_bias=0
    )

    # Peak 3 (medium-small right-front folded mountain anchored from central crease at x=16)
    draw_folded_peak(
        px, w, h,
        apex_x=21, apex_y=7,
        left_x=16, left_y=18,
        ridge_y=20,
        right_x=26, right_y=18,
        teal=teal, shade_bias=1
    )

    # Crisp central crease junction & flat pop-up mounting tabs on the pages
    put(px, w, h, 15, 18, teal[0])
    put(px, w, h, 16, 18, teal[0])
    put(px, w, h, 15, 19, cream[2])
    put(px, w, h, 16, 19, cream[1])
    # Small horizontal paper fold tabs anchoring peaks to page surface
    put(px, w, h, 7, 18, teal[3])
    put(px, w, h, 8, 19, teal[4])
    put(px, w, h, 23, 19, teal[2])
    put(px, w, h, 24, 19, teal[1])

    return img


def draw_gold_mouth(px, w, h, x0, y0, x1, y1, gold, full_bottom=False, corner_span=3):
    """Draw a 2px-thick beveled gold slipcase mouth rim inside outer blue walls."""
    # Top 2px gold bar
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(1.0, float(x1 - x0))
        c_top = gold[5] if t < 0.22 else (gold[4] if t < 0.72 else gold[3])
        c_bot = gold[4] if t < 0.25 else (gold[3] if t < 0.75 else gold[2])
        put(px, w, h, x, y0, c_top)
        put(px, w, h, x, y0 + 1, c_bot)

    # Left 2px gold pillar
    for y in range(y0 + 2, y1 + 1):
        put(px, w, h, x0, y, gold[4] if y < (y0 + y1) // 2 else gold[3])
        put(px, w, h, x0 + 1, y, gold[3] if y < (y0 + y1) // 2 else gold[2])

    # Right 2px gold pillar
    for y in range(y0 + 2, y1 + 1):
        put(px, w, h, x1 - 1, y, gold[3] if y < y0 + 4 else gold[2])
        put(px, w, h, x1, y, gold[2] if y < (y0 + y1) // 2 else gold[1])

    # Bottom 2px gold sill (either full span for innermost box, or visible side corners for outer boxes)
    if full_bottom:
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1.0, float(x1 - x0))
            put(px, w, h, x, y1 - 1, gold[4] if t < 0.35 else (gold[3] if t < 0.75 else gold[2]))
            put(px, w, h, x, y1, gold[2] if t < 0.5 else gold[1])
    else:
        for dx in range(corner_span):
            put(px, w, h, x0 + dx, y1 - 1, gold[3])
            put(px, w, h, x0 + dx, y1, gold[2])
            put(px, w, h, x1 - dx, y1 - 1, gold[2])
            put(px, w, h, x1 - dx, y1, gold[1])

    # Dark gold corner accents for crisp pixel definition
    put(px, w, h, x0, y0, gold[5])
    put(px, w, h, x1, y1, gold[0])


def make_nesting_bookboxes():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    blue = PAL["blue"]
    navy = PAL["navy"]
    gold = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Stepped floor contact shadows under the three descending tiers
    hline(px, w, h, 3, 6, 23, asphalt[0])
    hline(px, w, h, 26, 29, 23, asphalt[0])
    hline(px, w, h, 7, 10, 27, asphalt[0])
    hline(px, w, h, 22, 25, 27, asphalt[0])
    hline(px, w, h, 10, 22, 30, asphalt[0])
    put(px, w, h, 9, 30, asphalt[1])
    put(px, w, h, 22, 29, asphalt[1])

    # --- TIER 1: Largest outer blue slipcase (x=2..29, top y=2..7, mouth y=8..22) ---
    # Top plane (y=2..7)
    hline(px, w, h, 3, 28, 2, blue[0])
    for y in range(3, 8):
        put(px, w, h, 2, y, blue[0])
        put(px, w, h, 29, y, blue[0])
        for x in range(3, 29):
            t = (x - 3) / 25.0
            if y == 3:
                col = blue[5] if t < 0.35 else (blue[4] if t < 0.78 else blue[3])
            else:
                col = blue[4] if t < 0.45 else (blue[3] if t < 0.8 else blue[2])
            put(px, w, h, x, y, col)

    # Embossed bookbinding panel & gold corner accents on outer slipcase cover
    hline(px, w, h, 6, 25, 4, blue[2])
    hline(px, w, h, 6, 25, 6, blue[5])
    put(px, w, h, 6, 5, blue[2])
    put(px, w, h, 25, 5, blue[4])
    put(px, w, h, 3, 3, gold[4])
    put(px, w, h, 4, 3, gold[3])
    put(px, w, h, 27, 3, gold[3])
    put(px, w, h, 28, 3, gold[2])

    # Outer blue walls & bottom corners of Tier 1
    vline(px, w, h, 2, 8, 21, blue[0])
    vline(px, w, h, 29, 8, 21, blue[0])
    hline(px, w, h, 3, 5, 22, blue[0])
    hline(px, w, h, 26, 28, 22, blue[0])

    # Thick gold-edged mouth of Tier 1 (x=3..28, y=8..21)
    draw_gold_mouth(px, w, h, 3, 8, 28, 21, gold, full_bottom=False, corner_span=3)

    # Deep interior cavity gap inside Tier 1 framing Tier 2
    hline(px, w, h, 5, 26, 10, navy[0])
    vline(px, w, h, 5, 10, 19, navy[0])
    vline(px, w, h, 26, 10, 19, navy[0])

    # --- TIER 2: Medium blue slipcase nested halfway inside Tier 1 (x=6..25, top y=11..14, mouth y=15..26) ---
    for y in range(11, 15):
        put(px, w, h, 6, y, blue[0])
        put(px, w, h, 25, y, blue[0])
        for x in range(7, 25):
            t = (x - 7) / 17.0
            if y == 11:
                # Emerging shadow from inside Tier 1's overhang
                col = blue[2] if t < 0.5 else blue[1]
            elif y == 12:
                col = blue[5] if t < 0.28 else (blue[4] if t < 0.72 else blue[3])
            else:
                col = blue[4] if t < 0.48 else (blue[3] if t < 0.8 else blue[2])
            put(px, w, h, x, y, col)

    # Subtle embossed book ridge on Tier 2 top plane
    hline(px, w, h, 9, 22, 13, blue[2])
    hline(px, w, h, 9, 18, 14, blue[4])

    vline(px, w, h, 6, 15, 25, blue[0])
    vline(px, w, h, 25, 15, 25, blue[0])
    hline(px, w, h, 7, 9, 26, blue[0])
    hline(px, w, h, 22, 24, 26, blue[0])

    # Thick gold-edged mouth of Tier 2 (x=7..24, y=15..25)
    draw_gold_mouth(px, w, h, 7, 15, 24, 25, gold, full_bottom=False, corner_span=3)

    # Deep interior cavity gap inside Tier 2 framing Tier 3
    hline(px, w, h, 9, 22, 17, navy[0])
    vline(px, w, h, 9, 17, 23, navy[0])
    vline(px, w, h, 22, 17, 23, navy[0])

    # --- TIER 3: Smallest blue slipcase nested halfway inside Tier 2 (x=10..21, top y=18..20, mouth y=21..29) ---
    for y in range(18, 21):
        put(px, w, h, 10, y, blue[0])
        put(px, w, h, 21, y, blue[0])
        for x in range(11, 21):
            t = (x - 11) / 9.0
            if y == 18:
                col = blue[2] if t < 0.5 else blue[1]
            elif y == 19:
                col = blue[5] if t < 0.3 else (blue[4] if t < 0.75 else blue[3])
            else:
                col = blue[4] if t < 0.5 else (blue[3] if t < 0.8 else blue[2])
            put(px, w, h, x, y, col)

    vline(px, w, h, 10, 21, 28, blue[0])
    vline(px, w, h, 21, 21, 28, blue[0])
    hline(px, w, h, 11, 20, 29, blue[0])

    # Thick gold-edged mouth of Tier 3 (complete frame x=11..20, y=21..28)
    draw_gold_mouth(px, w, h, 11, 21, 20, 28, gold, full_bottom=True)

    # Hollow interior pocket inside smallest slipcase mouth (x=13..18, y=23..26)
    rect_fill(px, w, h, 13, 23, 18, 24, navy[0])
    put(px, w, h, 13, 25, navy[0])
    hline(px, w, h, 14, 18, 25, navy[1])
    put(px, w, h, 13, 26, navy[1])
    hline(px, w, h, 14, 17, 26, blue[1])
    put(px, w, h, 18, 26, navy[1])

    return img


def make_scroll_bench():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cream = PAL["cream"]
    walnut = PAL["darkwood"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on library floor
    hline(px, w, h, 4, 43, 29, asphalt[0])
    hline(px, w, h, 3, 10, 30, asphalt[0])
    hline(px, w, h, 37, 44, 30, asphalt[0])
    hline(px, w, h, 11, 36, 28, asphalt[1])
    hline(px, w, h, 21, 26, 29, asphalt[0])
    hline(px, w, h, 5, 8, 29, ink[0])
    hline(px, w, h, 39, 42, 29, ink[0])

    # 2. Dark walnut base (apron rail + sculpted bun legs)
    # Recessed back legs peek
    rect_fill(px, w, h, 10, 26, 12, 27, walnut[1])
    hline(px, w, h, 10, 12, 28, walnut[0])
    rect_fill(px, w, h, 35, 26, 37, 27, walnut[1])
    hline(px, w, h, 35, 37, 28, walnut[0])

    # Continuous horizontal walnut apron frame (x=4..43, y=23..26)
    hline(px, w, h, 4, 43, 23, walnut[0])
    for x in range(4, 44):
        if x in (4, 43):
            put(px, w, h, x, 24, walnut[0])
            put(px, w, h, x, 25, walnut[0])
            put(px, w, h, x, 26, walnut[0])
        else:
            # Shadow directly beneath parchment overhang
            put(px, w, h, x, 24, walnut[1] if x < 34 else walnut[0])
            # Molded walnut highlight catching top-left light with subtle wood grain
            if x < 16:
                c25 = walnut[5] if (x % 4 != 0) else walnut[4]
            elif x < 32:
                c25 = walnut[4] if (x % 5 != 0) else walnut[5]
            else:
                c25 = walnut[3] if x < 39 else walnut[2]
            put(px, w, h, x, 25, c25)
            # Scalloped bottom outline of apron between legs
            if (13 <= x <= 20) or (27 <= x <= 34):
                put(px, w, h, x, 26, walnut[0])
            else:
                put(px, w, h, x, 26, walnut[2] if x < 28 else walnut[1])
                put(px, w, h, x, 27, walnut[0])

    # Front-left turned walnut bun foot (x=4..9, y=26..29)
    for y, cols in [
        (26, [0, 5, 4, 4, 2, 0]),
        (27, [0, 5, 4, 3, 1, 0]),
        (28, [0, 4, 3, 2, 1, 0]),
    ]:
        for dx, ci in enumerate(cols):
            put(px, w, h, 4 + dx, y, walnut[ci])
    hline(px, w, h, 5, 8, 29, walnut[0])

    # Center walnut support bracket (x=22..25, y=26..28)
    for dx, ci in enumerate([0, 4, 2, 0]):
        put(px, w, h, 22 + dx, 26, walnut[ci])
    for dx, ci in enumerate([0, 3, 1, 0]):
        put(px, w, h, 22 + dx, 27, walnut[ci])
    hline(px, w, h, 22, 25, 28, walnut[0])

    # Front-right turned walnut bun foot (x=38..43, y=26..29)
    for y, cols in [
        (26, [0, 4, 3, 3, 1, 0]),
        (27, [0, 4, 3, 2, 1, 0]),
        (28, [0, 3, 2, 2, 1, 0]),
    ]:
        for dx, ci in enumerate(cols):
            put(px, w, h, 38 + dx, y, walnut[ci])
    hline(px, w, h, 39, 42, 29, walnut[0])

    # 3. Cream two-seat settee backrest & two-seat deck (x=11..36)
    def back_arch_y(x):
        if 15 <= x <= 20 or 27 <= x <= 32:
            return 2
        if 13 <= x <= 22 or 25 <= x <= 34:
            return 3
        return 4

    for x in range(11, 37):
        yt = back_arch_y(x)
        put(px, w, h, x, yt, cream[0])
        # Rolled top parchment crest of backrest (3px top plane)
        is_seam = x in (23, 24)
        put(px, w, h, x, yt + 1, cream[4] if is_seam else (cream[6] if x < 31 else cream[5]))
        put(px, w, h, x, yt + 2, cream[3] if is_seam else (cream[5] if x < 33 else cream[4]))
        put(px, w, h, x, yt + 3, cream[2] if is_seam else cream[3])

        # Upright backrest cushion front face down to y=12
        for y in range(yt + 4, 13):
            if x == 23:
                col = cream[2]
            elif x == 24:
                col = cream[4] if y < 11 else cream[3]
            elif x <= 12:
                col = cream[3]
            elif x >= 35:
                col = cream[2]
            elif x < 23:
                col = cream[5] if (y <= 9 and x <= 20) else (cream[3] if y == 12 else cream[4])
            else:
                col = cream[5] if (y <= 9 and x <= 30) else (cream[3] if (y == 12 or x >= 33) else cream[4])
            put(px, w, h, x, y, col)

    # Subtle cushion button/fold dimples on left and right seat backs
    put(px, w, h, 17, 9, cream[2])
    put(px, w, h, 17, 10, cream[6])
    put(px, w, h, 30, 9, cream[2])
    put(px, w, h, 30, 10, cream[5])

    # Two-seat top plane (y=13..18, x=12..35)
    for y in range(13, 19):
        for x in range(12, 36):
            if y == 13:
                col = cream[2] if x in (12, 23, 35) else cream[3]
            elif x == 23:
                col = cream[3] if y < 18 else cream[2]
            elif x == 24:
                col = cream[5]
            elif x <= 13:
                col = cream[2] if x == 12 else cream[3]
            elif x >= 34:
                col = cream[2] if x == 35 else cream[3]
            elif x < 23:
                if 15 <= x <= 20 and 15 <= y <= 17:
                    col = cream[6]
                else:
                    col = cream[5]
            else:
                if 25 <= x <= 29 and 15 <= y <= 16:
                    col = cream[6]
                elif x <= 31:
                    col = cream[5]
                else:
                    col = cream[4]
            put(px, w, h, x, y, col)

    # Seat front thickness sweeping tangentially into both spiral rolls (y=19..23, x=11..36)
    for x in range(11, 37):
        c19 = cream[3] if x == 23 else (cream[6] if x < 31 else cream[5])
        c20 = cream[2] if x == 23 else (cream[5] if x < 23 else cream[4])
        c21 = cream[2] if x == 23 else (cream[4] if x < 23 else cream[3])
        c22 = cream[1] if x == 23 else (cream[3] if x < 23 else cream[2])
        put(px, w, h, x, 19, c19)
        put(px, w, h, x, 20, c20)
        put(px, w, h, x, 21, c21)
        put(px, w, h, x, 22, c22)
        put(px, w, h, x, 23, cream[0])

    # 4. Fat parchment roll arms (receding 3/4 cylindrical barrels + forward-facing spiral ends)
    # Left roll receding barrel (x=2..12, y=5..16)
    hline(px, w, h, 4, 10, 5, cream[0])
    for dx, ci in enumerate([0, 6, 6, 5, 5, 4, 3, 2, 0]):
        put(px, w, h, 3 + dx, 6, cream[ci])
    for y in range(7, 17):
        barrel_cols = [0, 5, 6, 6, 5, 5, 4, 4, 2, 2, 1 if y >= 9 else 0]
        for dx, ci in enumerate(barrel_cols):
            put(px, w, h, 2 + dx, y, cream[ci])

    # Right roll receding barrel (x=35..45, y=5..16)
    hline(px, w, h, 37, 43, 5, cream[0])
    for dx, ci in enumerate([0, 6, 6, 5, 4, 3, 2, 1, 0]):
        put(px, w, h, 36 + dx, 6, cream[ci])
    for y in range(7, 17):
        barrel_cols = [1 if y >= 9 else 0, 4, 6, 6, 5, 5, 4, 3, 2, 1, 0]
        for dx, ci in enumerate(barrel_cols):
            put(px, w, h, 35 + dx, y, cream[ci])

    # 11x11 spiral pattern facing forward (left arm x=2..12, y=13..23; right arm mirrored x=35..45, y=13..23)
    left_spiral = [
        "...TTTTT...",
        ".TTLLLLLTT.",
        ".TLLDDDLLT.",
        "OLLDLLLDLLO",
        "OLDLLLLLDLO",
        "OLDLDDLLDLO",
        "OLDLDDLLDLO",
        ".OLDLLDLLTS",
        ".OLLDDLLLSS",
        "..OLLLLLLLS",
        "...OOOOOOOO",
    ]

    # Stamp left spiral (x0 = 2, y0 = 13)
    for r, row in enumerate(left_spiral):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            x, y = 2 + c, 13 + r
            if ch == "O":
                col = cream[0]
            elif ch == "T":
                col = cream[1]
            elif ch == "D":
                col = cream[0] if (r in (5, 6) and c in (4, 5)) or r <= 5 else cream[1]
            elif ch == "S":
                col = cream[5] if r == 7 else (cream[4] if r == 8 else cream[3])
            else:  # 'L' parchment spiral coil shaded from top-left
                if r <= 2 or (c <= 3 and r <= 5):
                    col = cream[6] if (r == 1 and c <= 6) else cream[5]
                elif r <= 6 and c <= 6:
                    col = cream[5]
                elif r >= 8 and c >= 6:
                    col = cream[3]
                else:
                    col = cream[4]
            put(px, w, h, x, y, col)

    # Stamp right spiral (mirror c -> 10 - c at x0 = 35, y0 = 13, shaded from top-left)
    for r, row in enumerate(left_spiral):
        for c_left, ch in enumerate(row):
            if ch == ".":
                continue
            c = 10 - c_left
            x, y = 35 + c, 13 + r
            if ch == "O":
                col = cream[0]
            elif ch == "T":
                col = cream[1]
            elif ch == "D":
                col = cream[0] if (r in (5, 6) and c in (5, 6)) or r <= 5 else cream[1]
            elif ch == "S":
                col = cream[4] if r == 7 else (cream[3] if r == 8 else cream[2])
            else:  # 'L' parchment spiral coil with top-left light (right outer edge shaded darker)
                if r == 1 and c <= 5:
                    col = cream[6]
                elif r <= 3 and c <= 6:
                    col = cream[5]
                elif c >= 8 or r >= 9:
                    col = cream[2] if (c == 9 and r >= 6) else cream[3]
                elif r <= 6 and c <= 6:
                    col = cream[4]
                else:
                    col = cream[3]
            put(px, w, h, x, y, col)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Ensure math/ImageDraw imports are exercised cleanly
    _ = (math.pi, ImageDraw)

    sprites = [
        ("fa-library-popup-atlas", (32, 32), make_popup_atlas()),
        ("fa-library-nesting-bookboxes", (32, 32), make_nesting_bookboxes()),
        ("fa-library-scroll-bench", (48, 32), make_scroll_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()