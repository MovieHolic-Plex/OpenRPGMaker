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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str):
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def c_rgba(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx])


def hspan(draw, x0, x1, y, rgba):
    if x0 <= x1:
        draw.rectangle([x0, y, x1, y], fill=rgba)


def set_px(draw, x, y, rgba):
    draw.point((x, y), fill=rgba)


def layer_span(layer, y, x0, x1, rgba):
    for x in range(x0, x1 + 1):
        layer[(x, y)] = rgba


def commit_layer(draw, size, layer, outline_rgba, skip_dirs=None):
    w, h = size
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if skip_dirs:
        dirs = [d for d in dirs if d not in skip_dirs]
    for (x, y) in list(layer.keys()):
        for dx, dy in dirs:
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in layer:
                draw.point((nx, ny), fill=outline_rgba)
    for (x, y), rgba in layer.items():
        if 0 <= x < w and 0 <= y < h:
            draw.point((x, y), fill=rgba)


def draw_oyster_mushroom_fan():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft ground contact shadow & buried soil bed
    hspan(draw, 3, 28, 13, c_rgba("soil", 0))
    hspan(draw, 4, 27, 14, c_rgba("soil", 0))
    hspan(draw, 9, 23, 14, c_rgba("ink", 0))
    hspan(draw, 11, 21, 15, c_rgba("soil", 0))

    # Buried wood emerging from soil (back-left chunk and peeking back-right bark)
    wood_layer = {}
    wood_spans = [
        (2, 5, 15),
        (3, 4, 16),
        (4, 3, 16),
        (5, 2, 14),
        (6, 2, 9),
        (7, 2, 7),
        (8, 2, 6),
        (9, 2, 5),
        (10, 3, 5),
        (3, 24, 27),
        (4, 23, 28),
    ]
    for y, x0, x1 in wood_spans:
        for x in range(x0, x1 + 1):
            if y <= 4 and x < 18:
                shade = 5 if x <= 9 else 4
            elif y <= 4:
                shade = 4 if x <= 25 else 3
            elif y <= 7:
                shade = 4 if x <= 4 else (3 if x <= 9 else 2)
            else:
                shade = 2 if x <= 3 else 1
            wood_layer[(x, y)] = c_rgba("wood", shade)

    # Wood top-left highlights & bark grain fissures
    for x in range(6, 11):
        wood_layer[(x, 2)] = c_rgba("wood", 6)
    wood_layer[(4, 3)] = c_rgba("wood", 6)
    wood_layer[(5, 3)] = c_rgba("wood", 6)
    for gx, gy in [(9, 3), (10, 3), (11, 3), (7, 4), (8, 4), (5, 6), (6, 6), (4, 8)]:
        wood_layer[(gx, gy)] = c_rgba("wood", 2)
    commit_layer(draw, (w, h), wood_layer, c_rgba("wood", 0))

    # Soil crumbs overlapping buried wood base
    hspan(draw, 2, 6, 11, c_rgba("soil", 0))
    set_px(draw, 3, 11, c_rgba("soil", 2))
    set_px(draw, 4, 11, c_rgba("soil", 1))
    set_px(draw, 5, 11, c_rgba("soil", 2))
    hspan(draw, 2, 6, 12, c_rgba("soil", 0))
    set_px(draw, 3, 12, c_rgba("soil", 1))

    # Back-center broad slate-blue oyster cap
    cap1 = {}
    for y, x0, x1 in [(2, 9, 19), (3, 8, 20), (4, 8, 20), (5, 8, 20), (6, 9, 19)]:
        for x in range(x0, x1 + 1):
            if y == 2:
                s = 6 if x <= 14 else 5
            elif y <= 4:
                s = 5 if x <= 12 else (4 if x <= 17 else 3)
            elif y == 5:
                s = 4 if x <= 11 else (3 if x <= 16 else 2)
            else:
                s = 2 if x <= 14 else 1
            cap1[(x, y)] = c_rgba("tile", s)
    cap1[(13, 3)] = c_rgba("tile", 5)
    cap1[(15, 4)] = c_rgba("tile", 3)
    commit_layer(draw, (w, h), cap1, c_rgba("tile", 0))

    # Right broad slate-blue fan cap
    cap2 = {}
    for y, x0, x1 in [
        (4, 20, 28),
        (5, 19, 29),
        (6, 19, 29),
        (7, 20, 29),
        (8, 21, 29),
        (9, 22, 28),
    ]:
        for x in range(x0, x1 + 1):
            if y == 4:
                s = 5 if x <= 24 else 4
            elif y <= 6:
                s = 5 if x <= 22 else (4 if x <= 26 else 3)
            elif y == 7:
                s = 4 if x <= 24 else (3 if x <= 27 else 2)
            elif y == 8:
                s = 3 if x <= 25 else 2
            else:
                s = 2 if x <= 25 else 1
            cap2[(x, y)] = c_rgba("tile", s)
    cap2[(20, 5)] = c_rgba("tile", 6)
    cap2[(21, 5)] = c_rgba("tile", 6)
    commit_layer(draw, (w, h), cap2, c_rgba("tile", 0))
    # Subtle ivory gill peek under right cap
    hspan(draw, 24, 26, 10, c_rgba("cream", 2))
    hspan(draw, 24, 26, 11, c_rgba("cream", 0))

    # Mid-left overlapping slate-blue oyster cap
    cap3 = {}
    for y, x0, x1 in [(6, 5, 12), (7, 4, 13), (8, 4, 13), (9, 4, 12), (10, 5, 11)]:
        for x in range(x0, x1 + 1):
            if y == 6:
                s = 6 if x <= 9 else 5
            elif y <= 8:
                s = 5 if x <= 7 else (4 if x <= 10 else 3)
            elif y == 9:
                s = 4 if x <= 7 else (3 if x <= 10 else 2)
            else:
                s = 2 if x <= 8 else 1
            cap3[(x, y)] = c_rgba("tile", s)
    commit_layer(draw, (w, h), cap3, c_rgba("tile", 0))
    hspan(draw, 6, 9, 11, c_rgba("cream", 3))
    set_px(draw, 8, 11, c_rgba("cream", 1))
    hspan(draw, 6, 9, 12, c_rgba("cream", 0))

    # Front upturned oyster cap: concave slate-blue bowl + thick radiating ivory gills
    bowl = {}
    for x in range(12, 23):
        bowl[(x, 6)] = c_rgba("tile", 4 if x <= 15 else (3 if x <= 19 else 2))
    for x in range(13, 23):
        bowl[(x, 7)] = c_rgba("tile", 3 if x <= 15 else (2 if x <= 20 else 3))
    commit_layer(draw, (w, h), bowl, c_rgba("tile", 0))

    gills = {}
    # Upturned rim wings at y=7 and full wavy upturned margin at y=8
    gills[(11, 7)] = c_rgba("cream", 6)
    gills[(12, 7)] = c_rgba("cream", 6)
    gills[(23, 7)] = c_rgba("cream", 5)
    gills[(24, 7)] = c_rgba("cream", 4)
    for x in range(11, 25):
        gills[(x, 8)] = c_rgba("cream", 6 if x <= 19 else (5 if x <= 22 else 4))
    gills[(16, 8)] = c_rgba("cream", 5)
    gills[(20, 8)] = c_rgba("cream", 6)

    # Thick ivory gill lamellae converging toward short eccentric base (y=9..13)
    row_specs = [
        (9, 11, 24, {13: 2, 16: 1, 19: 1, 22: 1}),
        (10, 11, 23, {13: 1, 16: 1, 19: 1, 22: 1}),
        (11, 12, 22, {14: 2, 16: 1, 19: 1, 21: 2}),
        (12, 13, 21, {15: 2, 18: 2, 20: 2}),
    ]
    for y, x0, x1, grooves in row_specs:
        for x in range(x0, x1 + 1):
            if x in grooves:
                gills[(x, y)] = c_rgba("cream", grooves[x])
            else:
                if x <= 15:
                    s = 6 if (x + y) % 2 == 0 else 5
                elif x <= 19:
                    s = 5 if (x + y) % 2 == 0 else 4
                else:
                    s = 4 if y <= 10 else 3
                gills[(x, y)] = c_rgba("cream", s)

    # Short fleshy decurrent stem base at y=13
    for x, s in [(15, 4), (16, 4), (17, 3), (18, 3), (19, 2)]:
        gills[(x, 13)] = c_rgba("cream", s)

    commit_layer(draw, (w, h), gills, c_rgba("cream", 0), skip_dirs={(0, -1)})
    # Wrap outer upper wing corners in cap skin dark shade
    set_px(draw, 10, 7, c_rgba("tile", 0))
    set_px(draw, 25, 7, c_rgba("tile", 0))

    return img


def draw_twisted_juniper_sapling():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow under root flare and low sideways trunk bend
    hspan(draw, 6, 25, 28, c_rgba("soil", 0))
    hspan(draw, 5, 24, 29, c_rgba("soil", 0))
    hspan(draw, 7, 13, 29, c_rgba("ink", 0))
    hspan(draw, 18, 22, 29, c_rgba("ink", 0))
    hspan(draw, 7, 13, 30, c_rgba("soil", 0))

    # Rusty trunk bending sideways near the ground and turning upward
    trunk = {}
    trunk_spans = [
        (28, 6, 8),
        (28, 9, 11),
        (28, 12, 13),
        (27, 7, 12),
        (26, 8, 20),
        (25, 8, 22),
        (24, 9, 23),
        (23, 10, 14),
        (23, 19, 24),
        (22, 20, 24),
        (21, 20, 23),
        (20, 20, 23),
        (19, 19, 22),
        (18, 19, 22),
        (17, 18, 21),
        (16, 17, 20),
        (15, 15, 21),
        (14, 14, 17),
        (14, 19, 22),
    ]
    for y, x0, x1 in trunk_spans:
        layer_span(trunk, y, x0, x1, c_rgba("aka", 3))

    # Shade trunk volume (top-left light) & diagonal twisted bark fibers
    for (x, y) in list(trunk.keys()):
        top_open = (x, y - 1) not in trunk
        left_open = (x - 1, y) not in trunk
        bot_open = (x, y + 1) not in trunk
        right_open = (x + 1, y) not in trunk

        if y <= 16:
            # Under-canopy overhang shadow
            shade = 2 if left_open else 1
        elif bot_open or right_open:
            shade = 1 if (bot_open and right_open) else 2
        elif top_open or left_open:
            shade = 6 if (top_open and x <= 14) else 5
        else:
            shade = 4

        # Spiral bark grain grooves along bend and upright turn
        if y >= 17 and (x + y) % 4 == 0 and shade >= 3:
            shade -= 1
        elif y >= 18 and (x + y) % 4 == 2 and top_open and shade < 6:
            shade += 1

        trunk[(x, y)] = c_rgba("aka", shade)

    commit_layer(draw, (w, h), trunk, c_rgba("aka", 0))

    # Single flattened mass of spiky blue-green foliage (3/4 top plane + spiky front mass)
    foliage = {}
    foliage_spans = [
        (4, 9, 12),
        (4, 14, 18),
        (4, 20, 22),
        (5, 7, 24),
        (6, 5, 26),
        (7, 4, 27),
        (8, 3, 28),
        (9, 4, 27),
        (10, 3, 28),
        (11, 4, 27),
        (12, 3, 27),
        (13, 5, 26),
        (14, 6, 9),
        (14, 11, 15),
        (14, 17, 21),
        (14, 23, 25),
        (15, 8, 8),
        (15, 13, 14),
        (15, 19, 19),
    ]
    for y, x0, x1 in foliage_spans:
        for x in range(x0, x1 + 1):
            # Top plane (y=4..9, ~43% of canopy height) vs front spiky skirt (y=10..15)
            if y <= 9:
                if x <= 18:
                    s = 4
                elif x <= 24:
                    s = 3
                else:
                    s = 2
            elif y <= 11:
                s = 3 if x <= 14 else 2
            elif y <= 13:
                s = 2 if x <= 12 else 1
            else:
                s = 1
            foliage[(x, y)] = c_rgba("teal", s)

    # Spiky top-left needle highlight clusters (teal[5] & teal[4])
    bright_spikes = [
        (9, 4), (10, 4), (11, 5),
        (14, 4), (15, 4), (15, 5), (16, 5),
        (6, 6), (7, 6), (8, 6), (7, 5),
        (4, 7), (5, 7), (3, 8), (4, 8),
        (11, 6), (12, 6), (17, 6), (18, 6),
        (9, 8), (10, 8), (14, 7), (15, 7),
        (3, 10), (4, 10), (7, 9), (8, 9),
    ]
    for sx, sy in bright_spikes:
        if (sx, sy) in foliage:
            foliage[(sx, sy)] = c_rgba("teal", 5)

    mid_spikes = [
        (20, 4), (21, 5), (22, 6), (24, 6), (19, 8), (20, 8),
        (12, 10), (13, 10), (17, 9), (18, 10), (22, 9), (23, 10),
        (5, 12), (6, 12), (10, 12), (15, 12),
    ]
    for sx, sy in mid_spikes:
        if (sx, sy) in foliage:
            foliage[(sx, sy)] = c_rgba("teal", 4 if sx <= 18 else 3)

    # Internal spiky dark clefts between overlapping needle tufts
    clefts_top = [(13, 5), (13, 6), (19, 5), (19, 6), (10, 7), (16, 8), (22, 8)]
    for cx, cy in clefts_top:
        if (cx, cy) in foliage:
            foliage[(cx, cy)] = c_rgba("teal", 2)

    clefts_front = [
        (6, 11), (7, 11), (10, 11), (11, 12),
        (15, 11), (16, 12), (20, 11), (21, 12),
        (24, 11), (25, 12), (9, 13), (16, 13), (22, 13),
    ]
    for cx, cy in clefts_front:
        if (cx, cy) in foliage:
            foliage[(cx, cy)] = c_rgba("teal", 1)

    commit_layer(draw, (w, h), foliage, c_rgba("teal", 0))

    return img


def draw_brookside_ramps():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft contact shadow beneath plant base and hanging folded front leaf
    hspan(draw, 9, 22, 27, c_rgba("soil", 0))
    hspan(draw, 8, 23, 28, c_rgba("soil", 0))
    hspan(draw, 11, 20, 28, c_rgba("ink", 0))
    hspan(draw, 9, 22, 29, c_rgba("soil", 0))
    hspan(draw, 13, 19, 29, c_rgba("ink", 0))
    hspan(draw, 12, 19, 30, c_rgba("soil", 0))

    # Basal sheath where leaves & short stalk emerge
    base = {}
    for y in range(22, 28):
        for x in range(13, 19):
            s = 3 if x <= 14 else (2 if x <= 16 else 1)
            base[(x, y)] = c_rgba("foliage", s)
    commit_layer(draw, (w, h), base, c_rgba("foliage", 0))

    # Leaf 1: Broad back-left green leaf cupping inward
    leaf_l = {}
    leaf_l_spans = [
        (4, 5, 6),
        (5, 4, 8),
        (6, 3, 9),
        (7, 3, 10),
        (8, 3, 11),
        (9, 3, 12),
        (10, 3, 12),
        (11, 3, 12),
        (12, 3, 12),
        (13, 3, 12),
        (14, 4, 13),
        (15, 4, 13),
        (16, 4, 13),
        (17, 5, 13),
        (18, 5, 13),
        (19, 7, 14),
        (20, 7, 14),
        (21, 9, 14),
        (22, 10, 14),
        (23, 11, 14),
    ]
    for y, x0, x1 in leaf_l_spans:
        for x in range(x0, x1 + 1):
            rel = x - x0
            if y <= 7:
                s = 6 if rel <= 1 else (5 if rel <= 4 else 4)
            elif y <= 15:
                s = 5 if rel <= 2 else (4 if rel <= 5 else (3 if rel <= 7 else 2))
            else:
                s = 4 if rel <= 1 else (3 if rel <= 3 else (2 if rel <= 5 else 1))
            leaf_l[(x, y)] = c_rgba("foliage", s)

    # Top-left blade edge highlight and curved longitudinal leaf vein
    for hx, hy in [(5, 4), (4, 5), (4, 6), (3, 7), (3, 8), (3, 9), (3, 10)]:
        leaf_l[(hx, hy)] = c_rgba("foliage", 6)
    for vx, vy in [(6, 6), (6, 7), (7, 8), (7, 9), (7, 10), (8, 11), (8, 12), (8, 13), (9, 14), (9, 15), (10, 16), (10, 17)]:
        if (vx, vy) in leaf_l:
            leaf_l[(vx, vy)] = c_rgba("foliage", 5)
    commit_layer(draw, (w, h), leaf_l, c_rgba("foliage", 0))

    # Leaf 2: Broad back-right green leaf cupping inward
    leaf_r = {}
    leaf_r_spans = [
        (5, 25, 26),
        (6, 23, 27),
        (7, 21, 28),
        (8, 20, 28),
        (9, 19, 28),
        (10, 19, 28),
        (11, 19, 28),
        (12, 19, 28),
        (13, 19, 28),
        (14, 19, 28),
        (15, 18, 27),
        (16, 18, 27),
        (17, 18, 26),
        (18, 18, 26),
        (19, 17, 24),
        (20, 17, 24),
        (21, 17, 22),
        (22, 17, 21),
        (23, 17, 20),
    ]
    for y, x0, x1 in leaf_r_spans:
        for x in range(x0, x1 + 1):
            rel_r = x1 - x
            if y <= 8:
                s = 5 if rel_r >= 3 else (4 if rel_r >= 1 else 3)
            elif y <= 15:
                if x <= 21:
                    s = 4
                elif x <= 24:
                    s = 4 if y <= 11 else 3
                elif x <= 26:
                    s = 3 if y <= 11 else 2
                else:
                    s = 2 if y <= 11 else 1
            else:
                s = 3 if x <= 19 else (2 if x <= 22 else 1)
            leaf_r[(x, y)] = c_rgba("foliage", s)

    for hx, hy in [(25, 5), (24, 6), (23, 6), (22, 7), (21, 8), (20, 9), (20, 10)]:
        if (hx, hy) in leaf_r:
            leaf_r[(hx, hy)] = c_rgba("foliage", 5)
    for vx, vy in [(25, 7), (24, 8), (24, 9), (24, 10), (23, 11), (23, 12), (23, 13), (22, 14), (22, 15), (21, 16), (20, 17)]:
        if (vx, vy) in leaf_r:
            leaf_r[(vx, vy)] = c_rgba("foliage", 2)
    commit_layer(draw, (w, h), leaf_r, c_rgba("foliage", 0))

    # Short central flower stalk
    stalk = {}
    for y in range(13, 20):
        stalk[(15, y)] = c_rgba("foliage", 5 if y >= 15 else 3)
        stalk[(16, y)] = c_rgba("foliage", 3 if y >= 15 else 2)
    commit_layer(draw, (w, h), stalk, c_rgba("foliage", 0))

    # Rounded white flower head (umbel of tiny star florets cupped by the leaves)
    flower = {}
    flower_spans = [
        (5, 13, 14),
        (5, 16, 18),
        (6, 12, 19),
        (7, 11, 20),
        (8, 10, 21),
        (9, 10, 21),
        (10, 11, 21),
        (11, 10, 20),
        (12, 11, 20),
        (13, 12, 19),
        (14, 14, 17),
    ]
    for y, x0, x1 in flower_spans:
        for x in range(x0, x1 + 1):
            dist_tl = (x - 12.5) * 0.8 + (y - 6.5) * 1.0
            if dist_tl < 2.2:
                s = 5
            elif dist_tl < 4.5:
                s = 4
            elif dist_tl < 6.8:
                s = 3
            elif dist_tl < 8.8:
                s = 2
            else:
                s = 1
            flower[(x, y)] = c_rgba("white", s)

    # Crisp star-like floret clusters & floret separation dimples
    floret_highlights = [
        (13, 5), (13, 6), (12, 6), (14, 6), (13, 7),
        (16, 5), (17, 5), (17, 6),
        (11, 8), (11, 9), (12, 8),
        (15, 7), (15, 8), (14, 8), (16, 8), (15, 9),
        (18, 7), (19, 7), (18, 8),
        (13, 10), (12, 11),
    ]
    for fx, fy in floret_highlights:
        if (fx, fy) in flower:
            flower[(fx, fy)] = c_rgba("white", 6)

    floret_dimples = [
        ((15, 6), 3), ((14, 7), 4), ((17, 7), 3),
        ((13, 9), 3), ((17, 9), 2), ((19, 9), 2),
        ((14, 11), 2), ((16, 11), 2), ((18, 11), 1),
        ((15, 13), 1), ((17, 12), 1),
    ]
    for (dx, dy), s in floret_dimples:
        if (dx, dy) in flower:
            flower[(dx, dy)] = c_rgba("white", s)

    # Subtle inner pedicel specks near lower center of umbel
    flower[(15, 12)] = c_rgba("straw", 4)
    flower[(16, 12)] = c_rgba("moss", 4)
    commit_layer(draw, (w, h), flower, c_rgba("white", 0))

    # Leaf 3: Front broad leaf folded forward to expose its pale underside
    # Part A: Upper arched green fold crest where the blade rolls toward the viewer
    fold_crest = {}
    for x in range(12, 20):
        fold_crest[(x, 18)] = c_rgba("foliage", 6 if x <= 16 else 5)
    for x in range(10, 22):
        s = 5 if x <= 11 else (6 if x <= 15 else (5 if x <= 18 else (4 if x <= 20 else 3)))
        fold_crest[(x, 19)] = c_rgba("foliage", s)
    for x in [9, 10]:
        fold_crest[(x, 20)] = c_rgba("foliage", 4)
    for x in [21, 22]:
        fold_crest[(x, 20)] = c_rgba("foliage", 3)
    commit_layer(draw, (w, h), fold_crest, c_rgba("foliage", 0))

    # Part B: Hanging folded blade face showing its pale glaucous underside (midori ramp)
    underside = {}
    under_spans = [
        (20, 11, 20),
        (21, 9, 22),
        (22, 9, 22),
        (23, 10, 22),
        (24, 10, 21),
        (25, 11, 21),
        (26, 12, 20),
        (27, 13, 19),
        (28, 15, 18),
        (29, 16, 17),
    ]
    for y, x0, x1 in under_spans:
        for x in range(x0, x1 + 1):
            if y == 20:
                # Subtle roll crease directly beneath the arched fold
                s = 5 if x <= 16 else 4
            else:
                if x <= 14:
                    s = 7 if (21 <= y <= 23 and x >= 11) else 6
                elif x <= 17:
                    s = 6 if y <= 25 else 5
                elif x <= 19:
                    s = 5 if y <= 24 else 4
                else:
                    s = 4 if y <= 23 else 3
            underside[(x, y)] = c_rgba("midori", s)

    # Pale raised underside midrib running down to the folded tip
    for mx, my in [(15, 20), (15, 21), (15, 22), (16, 23), (16, 24), (16, 25), (16, 26), (16, 27), (16, 28)]:
        if (mx, my) in underside:
            underside[(mx, my)] = c_rgba("midori", 7)
        if (mx + 1, my) in underside and my >= 21:
            underside[(mx + 1, my)] = c_rgba("midori", 5 if my <= 25 else 4)

    commit_layer(draw, (w, h), underside, c_rgba("midori", 0), skip_dirs={(0, -1)})
    # Ensure left and right outer shoulder pixels are cleanly sealed
    set_px(draw, 8, 21, c_rgba("midori", 0))
    set_px(draw, 23, 21, c_rgba("midori", 0))

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oyster-mushroom-fan", (32, 16), draw_oyster_mushroom_fan()),
        ("fa-twisted-juniper-sapling", (32, 32), draw_twisted_juniper_sapling()),
        ("fa-brookside-ramps", (32, 32), draw_brookside_ramps()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()