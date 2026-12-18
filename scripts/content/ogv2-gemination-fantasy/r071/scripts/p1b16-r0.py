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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(c) for c in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for shades in C.values()
    for rgba in shades
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def plot(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


def hline(draw, x0, x1, y, color):
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw, x, y0, y1, color):
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_birch_bark_trough():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow beneath fallen bark trough
    hline(draw, 4, 27, 15, C["ink"][0])
    hline(draw, 3, 28, 14, C["ink"][1])
    plot(img, [(2, 13), (29, 13)], C["ink"][1])

    # Main birch bark trough silhouette outlined in white[0]
    draw.polygon(
        [(4, 2), (6, 1), (25, 1), (27, 2), (29, 4), (30, 6), (30, 9), (28, 12), (26, 14), (5, 14), (3, 12), (1, 9), (1, 6), (2, 4)],
        fill=C["white"][0],
    )

    # Back top rim of white birch bark (3/4 top plane)
    hline(draw, 6, 18, 2, C["white"][6])
    hline(draw, 19, 25, 2, C["white"][5])
    hline(draw, 5, 15, 3, C["white"][5])
    hline(draw, 16, 26, 3, C["white"][4])
    plot(img, [(10, 2), (11, 2), (21, 3), (22, 3)], C["white"][1])

    # Inner back wall showing russet inner bark dipping down to water
    hline(draw, 6, 25, 4, C["brick"][2])
    hline(draw, 11, 21, 4, C["brick"][3])
    hline(draw, 6, 8, 4, C["brick"][1])

    # Narrow blue pool held inside the curled sheet (y=5..8)
    rect(draw, 6, 5, 25, 8, C["blue"][2])
    hline(draw, 6, 25, 5, C["blue"][1])
    hline(draw, 8, 23, 6, C["blue"][3])
    hline(draw, 9, 22, 7, C["blue"][4])
    hline(draw, 10, 21, 8, C["blue"][3])
    plot(img, [(6, 5), (7, 5), (6, 6), (6, 7), (7, 8)], C["blue"][0])
    plot(img, [(24, 5), (25, 5), (25, 6), (25, 7), (24, 8)], C["blue"][1])

    # Water ripples & top-left specular glints
    hline(draw, 10, 14, 6, C["blue"][5])
    plot(img, [(11, 6), (12, 6)], C["glass"][6])
    hline(draw, 17, 20, 7, C["blue"][5])
    px(img, 18, 7, C["glass"][6])

    # Left inward-curled end (scroll profile in 3/4 view)
    plot(
        img,
        [(4, 2), (3, 3), (2, 4), (1, 5), (1, 6), (1, 7), (1, 8), (1, 9), (2, 10), (2, 11), (3, 12), (4, 13)],
        C["white"][0],
    )
    vline(draw, 2, 5, 7, C["white"][6])
    vline(draw, 2, 8, 9, C["white"][4])
    vline(draw, 3, 4, 8, C["white"][5])
    vline(draw, 3, 9, 11, C["white"][3])
    hline(draw, 4, 6, 3, C["white"][6])
    vline(draw, 4, 4, 9, C["white"][5])
    vline(draw, 4, 10, 12, C["white"][3])
    # Russet inner spiral of left curl wrapping around left end of pool
    plot(img, [(5, 4), (6, 4), (7, 4)], C["brick"][4])
    plot(img, [(8, 5), (8, 6)], C["brick"][0])
    plot(img, [(7, 5), (7, 6)], C["brick"][5])
    plot(img, [(5, 5), (6, 5), (6, 6)], C["brick"][0])
    px(img, 5, 6, C["brick"][2])
    plot(img, [(5, 7), (6, 7), (5, 8), (6, 8)], C["brick"][4])
    plot(img, [(2, 7), (3, 7)], C["wood"][1])
    px(img, 3, 10, C["white"][0])

    # Right inward-curled end (shaded right side)
    plot(
        img,
        [(27, 2), (28, 3), (29, 4), (30, 5), (30, 6), (30, 7), (30, 8), (30, 9), (29, 10), (29, 11), (28, 12), (27, 13)],
        C["white"][0],
    )
    vline(draw, 29, 5, 7, C["white"][3])
    vline(draw, 29, 8, 9, C["white"][1])
    vline(draw, 28, 4, 7, C["white"][4])
    vline(draw, 28, 8, 11, C["white"][2])
    hline(draw, 25, 27, 3, C["white"][4])
    vline(draw, 27, 4, 9, C["white"][3])
    vline(draw, 27, 10, 12, C["white"][2])
    # Russet inner spiral of right curl wrapping around right end of pool
    plot(img, [(24, 4), (25, 4), (26, 4)], C["brick"][3])
    plot(img, [(23, 5), (23, 6)], C["brick"][0])
    plot(img, [(24, 5), (24, 6)], C["brick"][4])
    plot(img, [(25, 5), (26, 5), (25, 6)], C["brick"][0])
    px(img, 26, 6, C["brick"][2])
    plot(img, [(25, 7), (26, 7), (25, 8), (26, 8)], C["brick"][3])
    plot(img, [(28, 6), (29, 6)], C["white"][0])
    px(img, 28, 10, C["wood"][1])

    # Exposed russet inner surface along the curled front lip (y=9..10)
    plot(img, [(7, 8), (8, 8), (23, 8), (24, 8)], C["brick"][1])
    hline(draw, 6, 25, 9, C["brick"][4])
    hline(draw, 8, 17, 9, C["brick"][5])
    hline(draw, 10, 14, 9, C["brick"][6])
    px(img, 25, 9, C["brick"][2])

    hline(draw, 5, 26, 10, C["brick"][3])
    hline(draw, 7, 16, 10, C["brick"][4])
    hline(draw, 21, 26, 10, C["brick"][2])

    # Front exterior belly of white birch bark below the peeled russet lip (y=11..14)
    hline(draw, 4, 15, 11, C["white"][5])
    hline(draw, 16, 23, 11, C["white"][4])
    hline(draw, 24, 27, 11, C["white"][3])
    # Ragged bark peel transition & small curled wisps
    plot(img, [(8, 11), (15, 11), (22, 11)], C["brick"][1])
    px(img, 11, 10, C["white"][5])
    px(img, 19, 10, C["white"][4])

    hline(draw, 4, 14, 12, C["white"][4])
    hline(draw, 15, 22, 12, C["white"][3])
    hline(draw, 23, 27, 12, C["white"][2])

    hline(draw, 5, 14, 13, C["white"][3])
    hline(draw, 15, 21, 13, C["white"][2])
    hline(draw, 22, 26, 13, C["white"][1])

    # Horizontal dark lenticel markings characteristic of white birch bark
    hline(draw, 6, 8, 12, C["wood"][1])
    px(img, 9, 12, C["white"][1])
    hline(draw, 13, 14, 13, C["white"][0])
    hline(draw, 17, 19, 12, C["wood"][1])
    hline(draw, 23, 25, 12, C["white"][0])

    # Crisp bottom outline of white bark
    hline(draw, 5, 26, 14, C["white"][0])
    plot(img, [(4, 13), (27, 13)], C["white"][0])

    return img


def draw_wild_split_cantaloupe():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow under melon and trailing vine
    hline(draw, 10, 27, 15, C["soil"][0])
    hline(draw, 8, 28, 14, C["soil"][0])
    plot(img, [(2, 12), (4, 14), (5, 13)], C["soil"][0])

    # Trailing green vine & curling tendril on the left
    plot(
        img,
        [(1, 9), (2, 8), (3, 7), (4, 7), (5, 6), (6, 6), (1, 11), (2, 10), (3, 9), (4, 9), (5, 8), (6, 8), (7, 8)],
        C["foliage"][0],
    )
    px(img, 1, 10, C["foliage"][3])
    plot(img, [(2, 9), (3, 8), (4, 8)], C["foliage"][4])
    plot(img, [(5, 7), (6, 7), (7, 7)], C["foliage"][5])
    # Curled tendril branching off vine
    px(img, 3, 11, C["foliage"][0])
    plot(img, [(4, 10), (3, 12)], C["foliage"][3])
    px(img, 5, 11, C["foliage"][4])
    plot(img, [(5, 12), (4, 13)], C["foliage"][2])

    # Upper / back lobe of split ocher melon (outlined in yellow[0])
    draw.polygon(
        [(12, 1), (25, 1), (27, 2), (29, 4), (29, 5), (28, 6), (27, 7), (10, 7), (8, 5), (9, 3)],
        fill=C["yellow"][0],
    )
    # Upper lobe ocher netted rind (top-back plane)
    hline(draw, 12, 24, 2, C["yellow"][3])
    hline(draw, 13, 19, 2, C["yellow"][4])
    plot(img, [(25, 2), (26, 2)], C["yellow"][2])
    hline(draw, 10, 26, 3, C["yellow"][2])
    hline(draw, 12, 20, 3, C["yellow"][3])
    px(img, 27, 3, C["straw"][2])
    hline(draw, 10, 27, 4, C["straw"][2])
    px(img, 28, 4, C["yellow"][1])
    # Rind netting on upper lobe
    plot(img, [(13, 2), (15, 3), (17, 2), (19, 3), (21, 2), (23, 3), (25, 3), (26, 4)], C["cream"][4])
    plot(img, [(12, 4), (16, 4), (20, 4), (24, 4)], C["straw"][5])

    # Thick orange flesh wall of upper lobe
    hline(draw, 11, 27, 5, C["orange"][4])
    hline(draw, 13, 21, 5, C["orange"][5])
    px(img, 28, 5, C["orange"][3])
    hline(draw, 11, 26, 6, C["orange"][3])
    hline(draw, 14, 21, 6, C["orange"][4])
    px(img, 27, 6, C["orange"][2])
    px(img, 28, 6, C["orange"][0])

    # Lower / front lobe of split ocher melon (leaving open V-cleft at right x=28..30, y=6..9)
    draw.polygon(
        [(8, 8), (11, 8), (27, 8), (28, 9), (29, 10), (29, 12), (27, 14), (10, 14), (8, 12)],
        fill=C["yellow"][0],
    )

    # Central lengthwise split crevice & seed cavity (y=7..8)
    hline(draw, 11, 26, 7, C["orange"][1])
    px(img, 27, 7, C["orange"][0])
    hline(draw, 11, 26, 8, C["orange"][0])
    px(img, 27, 8, C["orange"][0])
    plot(img, [(14, 8), (17, 7), (20, 8), (23, 7), (25, 8)], C["red"][1])
    # Seeds nestled along split trough
    plot(img, [(13, 7), (15, 8), (17, 8), (19, 7), (21, 8), (23, 8), (25, 7)], C["cream"][5])
    plot(img, [(15, 8), (19, 7), (23, 8)], C["cream"][6])

    # Thick orange flesh top plane of front splayed lobe (y=9..10)
    hline(draw, 10, 27, 9, C["orange"][4])
    hline(draw, 12, 21, 9, C["orange"][5])
    px(img, 27, 9, C["orange"][3])
    px(img, 28, 9, C["orange"][0])
    hline(draw, 10, 27, 10, C["orange"][3])
    hline(draw, 12, 22, 10, C["orange"][4])
    px(img, 28, 10, C["orange"][2])

    # Pale inner rind margin along front cut lip (y=11)
    hline(draw, 10, 28, 11, C["straw"][4])
    plot(img, [(13, 11), (16, 11), (19, 11), (22, 11), (25, 11)], C["orange"][3])
    plot(img, [(12, 11), (18, 11), (24, 11)], C["cream"][4])

    # Rounded ocher rind front face with pale netting (y=12..14)
    hline(draw, 9, 28, 12, C["yellow"][2])
    hline(draw, 10, 17, 12, C["yellow"][3])
    hline(draw, 23, 28, 12, C["yellow"][1])
    hline(draw, 10, 27, 13, C["yellow"][1])
    hline(draw, 19, 27, 13, C["straw"][1])
    plot(img, [(11, 12), (14, 12), (17, 12), (20, 12), (23, 12), (26, 12)], C["cream"][3])
    plot(img, [(12, 13), (15, 13), (18, 13), (21, 13), (24, 13)], C["straw"][3])
    plot(img, [(16, 12), (19, 12)], C["straw"][4])

    # Joined stem end uniting both lobes on the left (x=8..10, y=6..11)
    rect(draw, 8, 6, 10, 10, C["yellow"][2])
    plot(img, [(9, 7), (9, 8), (10, 7)], C["yellow"][3])
    plot(img, [(9, 9), (9, 10)], C["straw"][2])
    px(img, 10, 9, C["cream"][3])
    plot(img, [(8, 6), (8, 10), (8, 11), (9, 13)], C["yellow"][0])
    hline(draw, 10, 27, 14, C["yellow"][0])
    plot(img, [(28, 13), (29, 12), (29, 11), (29, 10)], C["yellow"][0])
    # Stem pedicel button
    plot(img, [(8, 7), (8, 8)], C["foliage"][2])
    px(img, 7, 7, C["foliage"][4])
    px(img, 8, 9, C["foliage"][0])

    # Small cast shadow under curled leaf onto stem junction
    plot(img, [(9, 6), (10, 6), (11, 6), (12, 6)], C["straw"][0])

    # One curled green leaf crowning the joined stem end (x=4..13, y=1..6)
    draw.polygon(
        [(5, 5), (4, 4), (5, 2), (7, 1), (10, 1), (12, 2), (13, 3), (13, 4), (11, 5), (8, 6)],
        fill=C["foliage"][0],
    )
    hline(draw, 7, 10, 2, C["foliage"][5])
    px(img, 6, 2, C["foliage"][4])
    px(img, 8, 2, C["foliage"][6])
    hline(draw, 5, 10, 3, C["foliage"][4])
    plot(img, [(6, 3), (7, 3)], C["foliage"][5])
    hline(draw, 5, 9, 4, C["foliage"][3])
    px(img, 6, 4, C["foliage"][4])
    # Leaf midrib vein
    px(img, 6, 5, C["foliage"][3])
    plot(img, [(7, 4), (8, 3), (9, 3)], C["foliage"][2])
    # Curled-up leaf tip showing lighter underside
    plot(img, [(11, 2), (11, 3), (12, 3)], C["moss"][5])
    plot(img, [(11, 4), (12, 4)], C["moss"][4])
    plot(img, [(10, 4), (10, 5)], C["foliage"][1])

    return img


def draw_flower_head(img, draw, x0, y0, variant):
    # 6x5 round pink sea-thrift flower head outlined in pink[0]
    hline(draw, x0 + 1, x0 + 4, y0, C["pink"][0])
    hline(draw, x0 + 1, x0 + 4, y0 + 4, C["pink"][0])
    vline(draw, x0, y0 + 1, y0 + 3, C["pink"][0])
    vline(draw, x0 + 5, y0 + 1, y0 + 3, C["pink"][0])

    # Clustered tiny floret bumps lit from top-left
    rows = [
        [C["pink"][5], C["pink"][5], C["pink"][4], C["pink"][3]],
        [C["pink"][5], C["pink"][3], C["pink"][4], C["pink"][2]],
        [C["pink"][4], C["pink"][3], C["pink"][2], C["pink"][1]],
    ]
    for dy in range(3):
        for dx in range(4):
            px(img, x0 + 1 + dx, y0 + 1 + dy, rows[dy][dx])

    if variant == 1:
        px(img, x0 + 3, y0 + 1, C["pink"][5])
        px(img, x0 + 1, y0 + 2, C["pink"][4])
    elif variant == 2:
        px(img, x0 + 2, y0 + 2, C["pink"][5])
        px(img, x0 + 3, y0 + 2, C["pink"][3])


def draw_cushion_of_sea_thrift():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque ground contact shadow across stones and cushion
    hline(draw, 2, 29, 15, C["stone"][0])
    hline(draw, 1, 30, 14, C["stone"][0])

    # Left pale shore stone (3/4 top-down coastal cobble)
    draw.polygon(
        [(3, 8), (6, 8), (8, 9), (8, 13), (7, 14), (2, 14), (1, 13), (1, 10), (2, 9)],
        fill=C["stone"][0],
    )
    hline(draw, 3, 6, 9, C["stone"][6])
    plot(img, [(3, 9), (4, 9)], C["concrete"][6])
    hline(draw, 2, 6, 10, C["stone"][5])
    px(img, 2, 10, C["stone"][6])
    hline(draw, 2, 6, 11, C["stone"][4])
    px(img, 2, 11, C["stone"][5])
    hline(draw, 2, 6, 12, C["stone"][3])
    px(img, 5, 12, C["stone"][2])
    hline(draw, 2, 6, 13, C["stone"][2])
    px(img, 6, 13, C["stone"][1])

    # Right pale shore stone
    draw.polygon(
        [(25, 8), (28, 8), (29, 9), (30, 10), (30, 13), (29, 14), (24, 14), (23, 13), (23, 10)],
        fill=C["stone"][0],
    )
    hline(draw, 25, 28, 9, C["stone"][6])
    px(img, 25, 9, C["concrete"][6])
    hline(draw, 24, 29, 10, C["stone"][5])
    px(img, 29, 10, C["stone"][4])
    hline(draw, 24, 29, 11, C["stone"][4])
    px(img, 28, 11, C["stone"][3])
    px(img, 29, 11, C["stone"][2])
    hline(draw, 24, 29, 12, C["stone"][3])
    px(img, 28, 12, C["stone"][2])
    px(img, 29, 12, C["stone"][1])
    hline(draw, 24, 29, 13, C["stone"][2])
    hline(draw, 27, 29, 13, C["stone"][1])

    # Compact dark-green cushion wedged snugly between the two pale shore stones
    draw.polygon(
        [(7, 10), (8, 8), (11, 7), (14, 6), (17, 6), (20, 7), (23, 8), (24, 10), (24, 13), (22, 14), (9, 14), (7, 13)],
        fill=C["foliage"][0],
    )
    plot(img, [(6, 11), (25, 11)], C["foliage"][0])
    plot(img, [(7, 11), (24, 11)], C["foliage"][1])

    # Cushion top dome with tufted dark-green grass-like needles
    hline(draw, 13, 18, 7, C["green"][2])
    px(img, 14, 7, C["green"][3])
    hline(draw, 9, 21, 8, C["green"][2])
    hline(draw, 11, 17, 8, C["green"][3])
    plot(img, [(12, 8), (15, 8)], C["foliage"][4])
    hline(draw, 8, 22, 9, C["green"][1])
    hline(draw, 9, 18, 9, C["green"][2])
    plot(img, [(10, 9), (14, 9), (17, 9)], C["green"][3])
    px(img, 20, 9, C["foliage"][3])
    hline(draw, 8, 23, 10, C["foliage"][2])
    hline(draw, 10, 19, 10, C["green"][2])
    plot(img, [(11, 9), (13, 8), (16, 9), (19, 8), (21, 10)], C["foliage"][1])

    # Cushion front face showing dense rounded depth
    hline(draw, 8, 23, 11, C["green"][1])
    hline(draw, 8, 23, 12, C["foliage"][1])
    hline(draw, 9, 22, 13, C["green"][0])
    plot(img, [(9, 11), (12, 11), (15, 11), (18, 11), (21, 11)], C["green"][2])
    plot(img, [(11, 12), (14, 12), (17, 12), (20, 12)], C["green"][1])
    plot(img, [(10, 11), (13, 12), (16, 12), (19, 12), (22, 12), (12, 13), (15, 13), (18, 13)], C["foliage"][0])

    # Slender upright stems & papery sheaths rising to uneven heights
    # Stem 1 (left, medium height)
    px(img, 8, 8, C["foliage"][3])
    plot(img, [(9, 7), (9, 8)], C["foliage"][1])
    px(img, 8, 7, C["straw"][3])

    # Stem 2 (center, tallest)
    plot(img, [(15, 6), (15, 7)], C["foliage"][4])
    plot(img, [(16, 5), (16, 6), (16, 7)], C["foliage"][1])
    px(img, 15, 5, C["straw"][3])

    # Stem 3 (right, lowest height)
    px(img, 22, 9, C["straw"][2])
    px(img, 22, 10, C["foliage"][3])
    px(img, 23, 9, C["foliage"][0])

    # Three round pink flower heads at uneven heights (tops at y=2, y=0, y=4)
    draw_flower_head(img, draw, 6, 2, variant=0)
    draw_flower_head(img, draw, 13, 0, variant=1)
    draw_flower_head(img, draw, 20, 4, variant=2)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-birch-bark-trough": draw_birch_bark_trough(),
        "fa-wild-split-cantaloupe": draw_wild_split_cantaloupe(),
        "fa-cushion-of-sea-thrift": draw_cushion_of_sea_thrift(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 16))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()