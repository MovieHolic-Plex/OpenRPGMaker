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


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def build_valid_rgb_set():
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            valid.add(hex_to_rgb(h))
    return valid


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def draw_geode():
    """32x32 split egg-shaped boulder on blunt end with rough brown crown, pale agate bands & violet cavity."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Opaque contact shadow under blunt base (shifted slightly bottom-right for top-left light)
    hline(img, 9, 24, 27, c("asphalt", 1))
    hline(img, 6, 26, 28, c("asphalt", 1))
    hline(img, 7, 26, 29, c("asphalt", 1))
    hline(img, 9, 24, 29, c("ink", 0))
    hline(img, 10, 23, 30, c("asphalt", 1))
    hline(img, 12, 21, 30, c("ink", 0))

    # Egg-shaped boulder silhouette resting upright on its wide blunt end (narrower crown above)
    boulder_spans = {
        2: (12, 19),
        3: (10, 21),
        4: (9, 22),
        5: (8, 23),
        6: (7, 24),
        7: (6, 24),
        8: (6, 25),
        9: (5, 26),
        10: (5, 26),
        11: (4, 26),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (3, 27),
        16: (3, 27),
        17: (3, 28),
        18: (4, 28),
        19: (4, 28),
        20: (4, 27),
        21: (4, 27),
        22: (5, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
        28: (10, 21),
    }

    boulder_set = set()
    for y, (x1, x2) in boulder_spans.items():
        for x in range(x1, x2 + 1):
            boulder_set.add((x, y))

    # Paint rocky brown boulder shell with 3/4 top-left lighting and self-colored dark soil outline
    for x, y in boulder_set:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in boulder_set:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, c("soil", 0))
        else:
            # Top-left lit crown vs right/bottom shaded cortex
            light_score = (16 - x) * 0.8 + (13 - y) * 1.15
            if light_score > 11.5:
                px(img, x, y, c("soil", 5))
            elif light_score > 6.5:
                px(img, x, y, c("soil", 4))
            elif light_score > 1.0:
                px(img, x, y, c("soil", 3))
            elif light_score > -5.5:
                px(img, x, y, c("soil", 2))
            else:
                px(img, x, y, c("soil", 1))

    # Sculpt rough rocky crags, facets, and fissures across the 3/4 brown crown (y=3..10) & side crust
    # Lit upper-left crag lumps
    draw.polygon([(10, 4), (14, 3), (15, 5), (11, 6)], fill=c("soil", 5))
    draw.polygon([(7, 7), (11, 6), (12, 8), (8, 9)], fill=c("soil", 5))
    hline(img, 15, 18, 4, c("soil", 4))
    hline(img, 13, 17, 6, c("soil", 4))
    hline(img, 18, 21, 6, c("cha", 5))
    # Craggy dark crevices separating rock plates on the rough crown
    draw.line([(12, 5), (15, 6), (18, 5)], fill=c("soil", 2))
    draw.line([(8, 8), (11, 9), (14, 8)], fill=c("soil", 2))
    draw.line([(17, 7), (20, 8), (23, 7)], fill=c("soil", 1))
    px(img, 15, 7, c("soil", 1))
    px(img, 21, 9, c("soil", 1))
    # Rough rock texture along left/right cortex flanks
    vline(img, 4, 14, 17, c("soil", 4))
    px(img, 5, 12, c("soil", 5))
    px(img, 5, 16, c("soil", 2))
    px(img, 5, 20, c("soil", 1))
    px(img, 26, 15, c("soil", 1))
    px(img, 26, 19, c("soil", 1))

    # Front split face (y=10..26), leaving y=2..10 (~35% height) as the prominent 3/4 rough brown crown
    agate_spans = {
        10: (10, 21),
        11: (8, 23),
        12: (7, 24),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
        25: (10, 21),
        26: (12, 19),
    }

    agate_set = set()
    for y, (x1, x2) in agate_spans.items():
        for x in range(x1, x2 + 1):
            agate_set.add((x, y))

    # Compute inward Chebyshev/Manhattan ring depth for crisp concentric pale agate bands
    ring_depth = {}
    current_layer = set()
    for x, y in agate_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in agate_set:
                current_layer.add((x, y))
                break
    for x, y in current_layer:
        ring_depth[(x, y)] = 1

    d = 2
    while len(ring_depth) < len(agate_set):
        next_layer = set()
        for x, y in agate_set:
            if (x, y) in ring_depth:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if ring_depth.get((x + dx, y + dy)) == d - 1:
                    next_layer.add((x, y))
                    break
        if not next_layer:
            break
        for pos in next_layer:
            ring_depth[pos] = d
        d += 1

    cavity_set = set()
    for (x, y), depth in ring_depth.items():
        if depth == 1:
            # Outer split cortex-to-agate transition band (overhang shadow at top, warm cream rim below)
            if y <= 11:
                px(img, x, y, c("soil", 1))
            elif x + y < 29:
                px(img, x, y, c("cream", 3))
            else:
                px(img, x, y, c("kinari", 1))
        elif depth == 2:
            # Bright luminous pale agate band
            if (x >= 15 and y >= 19) or (x <= 12 and y <= 15):
                px(img, x, y, c("white", 6))
            elif y <= 12:
                px(img, x, y, c("cream", 5))
            else:
                px(img, x, y, c("white", 5))
        elif depth == 3:
            # Inner translucent pale lavender-cream agate ring
            if (x + y) % 3 == 0:
                px(img, x, y, c("cream", 4))
            elif x + y < 30:
                px(img, x, y, c("white", 2))
            else:
                px(img, x, y, c("white", 3))
        else:
            cavity_set.add((x, y))

    # Wide violet crystal cavity (x=9..22, y=13..23): recessed upper-left shadow & lit lower-right crystals
    for x, y in cavity_set:
        dist_center = math.hypot(x - 14.5, y - 17.0)
        if dist_center < 2.6:
            px(img, x, y, c("ink", 0))
        elif x + y < 29:
            px(img, x, y, c("ink", 1))
        elif x + y < 33:
            px(img, x, y, c("ink", 2))
        else:
            px(img, x, y, c("pink", 1))

    # Sculpt distinct faceted violet/amethyst crystal prisms lining the wide cavity
    # Overhanging upper crystal teeth (in upper cast shadow with subtle violet tips)
    draw.polygon([(12, 13), (14, 13), (13, 15)], fill=c("ink", 2))
    px(img, 13, 15, c("pink", 1))
    draw.polygon([(16, 13), (18, 13), (17, 15)], fill=c("pink", 1))
    px(img, 16, 14, c("pink", 2))
    px(img, 17, 15, c("navy", 4))

    # Left wall crystal tooth pointing inward
    draw.polygon([(9, 16), (9, 18), (12, 17)], fill=c("pink", 1))
    hline(img, 9, 11, 16, c("pink", 2))
    px(img, 12, 17, c("pink", 3))

    # Lower-left amethyst cluster catching top-left light
    draw.polygon([(10, 21), (10, 19), (13, 18), (13, 21)], fill=c("pink", 2))
    vline(img, 13, 19, 21, c("pink", 0))
    px(img, 11, 19, c("pink", 3))
    px(img, 12, 18, c("white", 6))

    # Prominent bottom-center amethyst prism jutting up into cavity
    draw.polygon([(13, 23), (14, 18), (16, 23)], fill=c("pink", 2))
    vline(img, 14, 19, 22, c("pink", 3))
    vline(img, 16, 20, 23, c("pink", 1))
    px(img, 15, 22, c("navy", 4))
    px(img, 14, 18, c("white", 6))
    px(img, 15, 19, c("pink", 4))

    # Large lower-right sunlit amethyst crystal cluster
    draw.polygon([(17, 22), (17, 17), (20, 18), (20, 22)], fill=c("pink", 2))
    vline(img, 17, 18, 21, c("pink", 3))
    hline(img, 17, 19, 18, c("navy", 5))
    vline(img, 20, 19, 21, c("pink", 1))
    px(img, 18, 20, c("navy", 4))
    px(img, 17, 17, c("white", 6))
    px(img, 19, 19, c("pink", 4))

    # Right cavity wall crystal prism pointing up-left
    draw.polygon([(22, 18), (18, 16), (20, 14), (22, 15)], fill=c("navy", 4))
    hline(img, 19, 21, 15, c("navy", 5))
    px(img, 20, 16, c("pink", 3))
    px(img, 18, 16, c("white", 6))

    # Deep hollow center pit separation for unmistakable 3D depth
    px(img, 14, 16, c("ink", 0))
    px(img, 15, 16, c("ink", 0))
    px(img, 15, 17, c("ink", 0))
    px(img, 16, 17, c("ink", 1))

    return img


def draw_swarf():
    """16x16 three thick ribbons of copper swarf in a low tangled heap, upright loop & orange cut ends."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c0 = c("orange", 0)
    c1 = c("orange", 1)
    c2 = c("orange", 2)
    c3 = c("orange", 3)
    c4 = c("orange", 4)
    c5 = c("orange", 5)
    fw0 = c("floorwood", 0)

    # Opaque contact shadow beneath the low tangled heap
    hline(img, 2, 13, 13, c("asphalt", 1))
    hline(img, 5, 11, 13, c("asphalt", 0))
    hline(img, 4, 11, 14, c("asphalt", 1))
    hline(img, 6, 9, 14, c("asphalt", 0))

    # 1. Upright copper ribbon loop rising above the heap (x=4..11, y=1..6) with open 2x2 hole (7..8, 4..5)
    hline(img, 6, 9, 1, c0)
    px(img, 5, 2, c0)
    px(img, 6, 2, c5)
    px(img, 7, 2, c4)
    px(img, 8, 2, c3)
    px(img, 9, 2, c2)
    px(img, 10, 2, c0)

    px(img, 4, 3, c0)
    px(img, 5, 3, c4)
    px(img, 6, 3, c3)
    px(img, 7, 3, c0)
    px(img, 8, 3, c0)
    px(img, 9, 3, c2)
    px(img, 10, 3, c1)
    px(img, 11, 3, c0)

    # Left & right arch pillars around transparent loop center (x=7..8, y=4..5 stays alpha=0)
    px(img, 4, 4, c0)
    px(img, 5, 4, c3)
    px(img, 6, 4, c0)
    px(img, 9, 4, c0)
    px(img, 10, 4, c2)
    px(img, 11, 4, c0)

    px(img, 4, 5, c0)
    px(img, 5, 5, c2)
    px(img, 6, 5, c0)
    px(img, 9, 5, c0)
    px(img, 10, 5, c2)
    px(img, 11, 5, c0)

    px(img, 4, 6, c0)
    px(img, 5, 6, c1)
    px(img, 6, 6, c0)
    px(img, 7, 6, c0)
    px(img, 8, 6, c0)
    px(img, 9, 6, c3)
    px(img, 10, 6, c2)
    px(img, 11, 6, c0)

    # 2. Left thick curled ribbon: 3/4 lit top curl plane (y=6..9) + broad fresh orange cut end #1 (x=1..5, y=9..12)
    hline(img, 2, 4, 6, c0)
    px(img, 1, 7, c0)
    px(img, 2, 7, c4)
    px(img, 3, 7, c3)
    px(img, 4, 7, c2)
    px(img, 5, 7, c0)

    px(img, 1, 8, c0)
    px(img, 2, 8, c3)
    px(img, 3, 8, c2)
    px(img, 4, 8, c1)
    px(img, 5, 8, c0)

    draw.rectangle([1, 9, 5, 12], fill=c3, outline=c0)
    hline(img, 2, 4, 9, fw0)
    px(img, 2, 10, c5)
    px(img, 3, 10, c4)
    px(img, 4, 10, c4)
    px(img, 2, 11, c4)
    px(img, 3, 11, c3)
    px(img, 4, 11, c3)

    # 3. Right thick curled ribbon: 3/4 top curl plane (y=6..8) + broad fresh orange cut end #2 (x=10..14, y=8..11)
    hline(img, 11, 13, 6, c0)
    px(img, 10, 7, c0)
    px(img, 11, 7, c3)
    px(img, 12, 7, c2)
    px(img, 13, 7, c1)
    px(img, 14, 7, c0)

    draw.rectangle([10, 8, 14, 11], fill=c3, outline=c0)
    hline(img, 11, 13, 8, fw0)
    px(img, 11, 9, c5)
    px(img, 12, 9, c4)
    px(img, 13, 9, c4)
    px(img, 11, 10, c4)
    px(img, 12, 10, c3)
    px(img, 13, 10, c3)
    px(img, 11, 12, c0)
    px(img, 12, 12, c1)
    px(img, 13, 12, c0)

    # 4. Center ribbon sweeping forward from the loop + broad fresh orange cut end #3 (x=5..10, y=10..13)
    px(img, 6, 7, fw0)
    px(img, 7, 7, c3)
    px(img, 8, 7, c2)
    px(img, 9, 7, c2)
    px(img, 10, 7, fw0)

    px(img, 5, 8, fw0)
    px(img, 6, 8, c3)
    px(img, 7, 8, c2)
    px(img, 8, 8, c2)
    px(img, 9, 8, c1)
    px(img, 10, 8, fw0)

    px(img, 5, 9, fw0)
    px(img, 6, 9, c2)
    px(img, 7, 9, c2)
    px(img, 8, 9, c1)
    px(img, 9, 9, fw0)

    draw.rectangle([5, 10, 10, 13], fill=c3, outline=c0)
    hline(img, 6, 9, 10, fw0)
    px(img, 6, 11, c5)
    px(img, 7, 11, c4)
    px(img, 8, 11, c4)
    px(img, 9, 11, c3)
    px(img, 6, 12, c4)
    px(img, 7, 12, c3)
    px(img, 8, 12, c3)
    px(img, 9, 12, c3)

    return img


def draw_stone_vise():
    """32x32 two square steel jaws gripping upright red granite slab above squat iron base with screw hub & crossbar."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque contact shadow beneath squat iron base & front screw projection
    draw.rectangle([3, 28, 29, 29], fill=c("asphalt", 1))
    hline(img, 5, 27, 30, c("asphalt", 1))
    hline(img, 4, 28, 29, c("kuro", 0))
    hline(img, 10, 22, 30, c("kuro", 0))

    # 2. Squat dark cast-iron base (x=2..29, y=17..28) using 'kuro' ramp
    # 3/4 Top plane of iron base (y=17..21)
    draw.rectangle([2, 17, 29, 21], fill=c("kuro", 3), outline=c("kuro", 0))
    hline(img, 3, 13, 18, c("kuro", 5))
    hline(img, 14, 28, 18, c("kuro", 4))
    # Machined slideway groove along top deck
    hline(img, 4, 27, 19, c("kuro", 1))
    hline(img, 4, 27, 20, c("kuro", 2))
    # Front bevel of 3/4 iron bed
    hline(img, 3, 15, 21, c("kuro", 4))
    hline(img, 16, 28, 21, c("kuro", 3))

    # Squat front iron body & heavy flanged corner feet (y=22..28)
    draw.rectangle([2, 22, 29, 27], fill=c("kuro", 2), outline=c("kuro", 0))
    hline(img, 3, 28, 21, c("kuro", 4))
    hline(img, 17, 28, 21, c("kuro", 3))

    # Planted left iron foot (x=2..8, y=22..28)
    draw.rectangle([2, 22, 8, 28], fill=c("kuro", 3), outline=c("kuro", 0))
    hline(img, 3, 7, 21, c("kuro", 4))
    vline(img, 3, 22, 27, c("kuro", 4))
    px(img, 5, 25, c("kuro", 5))
    px(img, 6, 25, c("kuro", 1))

    # Planted right iron foot (x=23..29, y=22..28)
    draw.rectangle([23, 22, 29, 28], fill=c("kuro", 2), outline=c("kuro", 0))
    hline(img, 24, 28, 21, c("kuro", 3))
    vline(img, 28, 22, 27, c("kuro", 1))
    px(img, 25, 25, c("kuro", 4))
    px(img, 26, 25, c("kuro", 1))

    # Shaded center bridge between feet
    hline(img, 9, 22, 22, c("kuro", 1))

    # 3. Upright slab of red granite gripped in the center (x=12..19, y=2..19) using 'brick'/'red'/'aka'
    draw.rectangle([12, 2, 19, 19], fill=c("brick", 4), outline=c("brick", 0))
    # 3/4 Top plane of red granite slab (y=2..7, ~33% of slab height)
    draw.rectangle([13, 3, 18, 6], fill=c("brick", 5))
    hline(img, 13, 16, 3, c("brick", 6))
    vline(img, 13, 3, 6, c("brick", 6))
    # Crisp front top bevel of granite slab (y=7)
    hline(img, 13, 16, 7, c("aka", 6))
    hline(img, 17, 18, 7, c("brick", 5))
    # Top granite mineral speckles
    px(img, 15, 4, c("kinari", 4))
    px(img, 17, 5, c("brick", 3))
    px(img, 14, 5, c("aka", 6))

    # Front vertical face of red granite slab (x=13..18, y=8..18)
    draw.rectangle([13, 8, 15, 18], fill=c("brick", 4))
    draw.rectangle([16, 8, 18, 18], fill=c("brick", 3))
    vline(img, 18, 9, 18, c("brick", 2))
    # Coarse red granite speckles (quartz, pink feldspar, crimson & dark mica grains)
    granite_flecks = [
        (14, 9, c("aka", 6)),
        (16, 9, c("red", 3)),
        (17, 10, c("brick", 5)),
        (13, 11, c("brick", 6)),
        (15, 11, c("brick", 2)),
        (17, 12, c("brick", 1)),
        (14, 13, c("red", 3)),
        (16, 13, c("aka", 6)),
        (13, 15, c("brick", 2)),
        (15, 15, c("brick", 5)),
        (17, 15, c("red", 2)),
        (14, 17, c("aka", 5)),
        (16, 17, c("brick", 1)),
        (15, 18, c("brick", 2)),
    ]
    for gx, gy, gc in granite_flecks:
        px(img, gx, gy, gc)

    # 4. Two square steel jaws gripping left & right flanks of the red granite slab (y=8..20)
    # Left square steel jaw (x=3..11, y=8..20)
    draw.rectangle([3, 8, 11, 20], fill=c("steel", 4), outline=c("steel", 0))
    # 3/4 Square top plane (y=8..12)
    draw.rectangle([4, 9, 10, 11], fill=c("steel", 5))
    hline(img, 4, 9, 9, c("steel", 6))
    vline(img, 4, 9, 11, c("steel", 6))
    vline(img, 10, 9, 11, c("steel", 4))
    # Crisp horizontal bevel between top plane and square front face
    hline(img, 4, 10, 12, c("steel", 6))
    # Square front face (x=4..10, y=13..19)
    vline(img, 4, 13, 18, c("steel", 5))
    hline(img, 4, 9, 19, c("steel", 2))
    draw.rectangle([6, 15, 8, 17], fill=c("steel", 3))
    px(img, 6, 15, c("steel", 2))
    px(img, 8, 17, c("steel", 5))
    # Hardened serrated inner gripping plate biting into granite (x=10)
    for sy in range(13, 20):
        px(img, 10, sy, c("steel", 5) if sy % 2 == 1 else c("steel", 1))

    # Right square steel jaw (x=20..28, y=8..20)
    draw.rectangle([20, 8, 28, 20], fill=c("steel", 3), outline=c("steel", 0))
    # 3/4 Square top plane (y=8..12)
    draw.rectangle([21, 9, 27, 11], fill=c("steel", 4))
    hline(img, 21, 26, 9, c("steel", 5))
    vline(img, 27, 9, 11, c("steel", 3))
    # Crisp horizontal bevel
    hline(img, 21, 26, 12, c("steel", 5))
    px(img, 27, 12, c("steel", 4))
    # Square front face (x=21..27, y=13..19)
    vline(img, 27, 13, 19, c("steel", 2))
    hline(img, 22, 27, 19, c("steel", 1))
    draw.rectangle([23, 15, 25, 17], fill=c("steel", 2))
    px(img, 25, 17, c("steel", 4))
    # Hardened serrated inner gripping plate biting into granite (x=21)
    for sy in range(13, 20):
        px(img, 21, sy, c("steel", 4) if sy % 2 == 1 else c("steel", 1))

    # 5. Broad screw hub and stubby crossbar on the front (y=20..27)
    # Shadow cast by projecting screw hub & crossbar onto the iron base
    vline(img, 21, 22, 27, c("kuro", 0))
    hline(img, 12, 20, 28, c("kuro", 0))
    hline(img, 8, 11, 27, c("kuro", 0))
    hline(img, 21, 24, 27, c("kuro", 0))

    # Broad chamfered steel screw hub centered on front (x=11..20, y=20..27)
    hline(img, 12, 19, 20, c("steel", 0))
    hline(img, 12, 19, 27, c("steel", 0))
    vline(img, 11, 21, 26, c("steel", 0))
    vline(img, 20, 21, 26, c("steel", 0))
    draw.rectangle([12, 21, 19, 26], fill=c("steel", 3))
    # 3/4 Top collar highlight of broad screw hub
    hline(img, 12, 16, 21, c("steel", 6))
    hline(img, 17, 19, 21, c("steel", 4))
    hline(img, 12, 15, 22, c("steel", 5))
    vline(img, 12, 22, 25, c("steel", 4))
    vline(img, 19, 22, 26, c("steel", 2))
    hline(img, 13, 19, 26, c("steel", 2))

    # Stubby horizontal steel crossbar across front of screw hub (x=7..24, y=23..26)
    draw.rectangle([7, 23, 24, 26], fill=c("steel", 4), outline=c("steel", 0))
    hline(img, 8, 14, 24, c("steel", 6))
    hline(img, 17, 23, 24, c("steel", 5))
    hline(img, 8, 14, 25, c("steel", 4))
    hline(img, 17, 23, 25, c("steel", 2))

    # Central screw spindle collar where crossbar passes through (x=14..17, y=22..27)
    draw.rectangle([14, 22, 17, 27], fill=c("steel", 4), outline=c("steel", 0))
    hline(img, 15, 16, 23, c("steel", 6))
    hline(img, 15, 16, 24, c("steel", 5))
    hline(img, 15, 16, 25, c("steel", 3))
    hline(img, 15, 16, 26, c("steel", 2))

    # Stubby crossbar end-knobs (left x=7..9, right x=22..24, y=22..26)
    draw.rectangle([7, 22, 9, 26], fill=c("steel", 4), outline=c("steel", 0))
    px(img, 8, 23, c("steel", 6))
    px(img, 8, 24, c("steel", 5))
    px(img, 8, 25, c("steel", 3))

    draw.rectangle([22, 22, 24, 26], fill=c("steel", 3), outline=c("steel", 0))
    px(img, 23, 23, c("steel", 5))
    px(img, 23, 24, c("steel", 4))
    px(img, 23, 25, c("steel", 2))

    return img


def validate_sprite(img, sprite_id, expected_size, valid_rgb):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgb:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    valid_rgb = build_valid_rgb_set()

    sprites = [
        ("fa-dwarven-geode", (32, 32), draw_geode()),
        ("fa-dwarven-swarf", (16, 16), draw_swarf()),
        ("fa-dwarven-stone-vise", (32, 32), draw_stone_vise()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size, valid_rgb)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()