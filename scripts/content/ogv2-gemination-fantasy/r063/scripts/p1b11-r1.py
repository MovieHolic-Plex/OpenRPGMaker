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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def fill_organic_leaf(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
    outline: tuple[int, int, int, int],
    shades: list[tuple[int, int, int, int]],
    vein_color: tuple[int, int, int, int],
) -> None:
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    w, h = img.size
    inside = set()
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            # Slight wavy cabbage-leaf ruffle along perimeter
            ruffle = 0.08 * math.sin(math.atan2(uy, ux) * 5.0)
            if ux * ux + uy * uy <= (1.0 + ruffle) ** 2:
                inside.add((x, y))

    for (x, y) in inside:
        is_border = any((x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            pset(img, x, y, outline)
        else:
            dx = x - cx
            dy = y - cy
            ux = (dx * ca + dy * sa) / rx
            uy = (-dx * sa + dy * ca) / ry
            # Top-left lighting + slight concave leaf cup
            light = -0.55 * ((x - cx) / rx) - 0.65 * ((y - cy) / ry)
            if abs(uy) < 0.22 and ux > -0.65 and ux < 0.55:
                pset(img, x, y, vein_color)
            elif light > 0.28:
                pset(img, x, y, shades[3])
            elif light > -0.05:
                pset(img, x, y, shades[2])
            elif light > -0.38:
                pset(img, x, y, shades[1])
            else:
                pset(img, x, y, shades[0])


def draw_red_cabbage_split_head() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    pink = PAL["pink"]
    roof = PAL["rooftile"]
    conc = PAL["concrete"]
    kinari = PAL["kinari"]
    cream = PAL["cream"]
    white = PAL["white"]
    soil = PAL["soil"]

    # 1. Ground contact shadow and rooted soil patch beneath flattened leaves
    hline(img, 4, 27, 14, ink[0])
    hline(img, 7, 24, 15, ink[0])
    hline(img, 6, 25, 13, soil[0])
    hline(img, 8, 23, 14, soil[1])
    hline(img, 10, 21, 15, soil[0])
    for sx, sy, sc in [
        (5, 13, soil[1]), (7, 13, soil[2]), (8, 14, soil[2]), (10, 14, soil[3]),
        (12, 14, soil[2]), (13, 15, soil[1]), (18, 15, soil[1]), (19, 14, soil[2]),
        (21, 14, soil[1]), (24, 13, soil[1]), (26, 13, soil[0]),
    ]:
        pset(img, sx, sy, sc)

    # 2. Broad outer wrapper leaves flattened against the soil (back, sides, front)
    leaf_shades_left = [roof[0], roof[1], conc[2], pink[2]]
    leaf_shades_right = [ink[0], roof[0], roof[1], conc[1]]

    # Back-left and back-right flattened leaves
    fill_organic_leaf(img, 7.0, 5.8, 5.2, 2.8, -12, ink[0], leaf_shades_left, pink[2])
    fill_organic_leaf(img, 24.2, 5.8, 5.2, 2.8, 12, ink[0], leaf_shades_right, pink[1])

    # Broad horizontal left and right leaves pressed flat over soil
    fill_organic_leaf(img, 5.5, 9.6, 5.0, 3.1, 8, ink[0], leaf_shades_left, pink[3])
    fill_organic_leaf(img, 25.8, 9.6, 5.0, 3.1, -8, ink[0], leaf_shades_right, pink[2])

    # Front-left and front-right broad wrapper leaves flanking the rooted base
    fill_organic_leaf(img, 9.2, 11.8, 5.2, 2.6, 14, ink[0], [roof[0], roof[1], pink[1], pink[2]], pink[3])
    fill_organic_leaf(img, 22.0, 11.8, 5.2, 2.6, -14, ink[0], [ink[0], roof[0], roof[1], pink[1]], pink[2])

    # Extra crisp outer leaf vein ticks and curled margins
    for vx, vy, vc in [
        (3, 9, pink[2]), (4, 9, pink[3]), (5, 10, pink[3]), (2, 10, pink[1]),
        (26, 9, pink[2]), (27, 9, conc[2]), (28, 10, roof[1]),
        (7, 12, pink[2]), (8, 12, pink[3]), (23, 12, pink[1]), (24, 12, conc[1]),
    ]:
        pset(img, vx, vy, vc)

    # 3. Rooted stalk and taproot stub anchored into the soil under the split
    hline(img, 13, 18, 13, soil[0])
    hline(img, 14, 17, 12, kinari[1])
    pset(img, 15, 12, kinari[3])
    pset(img, 16, 12, cream[4])
    pset(img, 14, 13, soil[2])
    pset(img, 15, 13, kinari[2])
    pset(img, 16, 13, cream[3])
    pset(img, 17, 13, soil[1])
    pset(img, 14, 14, cream[1])
    pset(img, 15, 14, soil[3])
    pset(img, 16, 14, kinari[1])
    pset(img, 17, 14, soil[2])

    # 4. Two rounded purple cabbage head lobes (split apart from center)
    lobe_pixels = set()
    # Left lobe centered around (10.9, 6.5), right lobe around (20.1, 6.5)
    for y in range(1, 13):
        for x in range(6, 26):
            dl = ((x - 10.9) / 4.8) ** 2 + ((y - 6.5) / 5.5) ** 2
            dr = ((x - 20.1) / 4.8) ** 2 + ((y - 6.5) / 5.5) ** 2
            if dl <= 1.0 or dr <= 1.0:
                # Top notch between the two split domes at y=1
                if y == 1 and 13 <= x <= 17:
                    continue
                lobe_pixels_side = "L" if x <= 15 else "R"
                lobe_pixels.add((x, y, lobe_pixels_side))

    lobe_coords = {(x, y) for (x, y, _) in lobe_pixels}
    for (x, y, side) in lobe_pixels:
        is_edge = any((x + ox, y + oy) not in lobe_coords for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            if y <= 4 and x <= 12:
                pset(img, x, y, pink[0])
            else:
                pset(img, x, y, ink[0])
            continue

        if side == "L":
            nx = (x - 10.9) / 4.5
            ny = (y - 6.5) / 5.2
        else:
            nx = (x - 20.1) / 4.5
            ny = (y - 6.5) / 5.2

        # Top-left directional light across each rounded lobe + global left-to-right falloff
        global_bias = 0.14 if side == "L" else -0.14
        illum = -0.52 * nx - 0.68 * ny + global_bias

        if illum > 0.56:
            col = pink[4]
        elif illum > 0.30:
            col = pink[3]
        elif illum > 0.02:
            col = pink[2]
        elif illum > -0.26:
            col = pink[1]
        elif illum > -0.52:
            col = roof[1]
        else:
            col = pink[0]
        pset(img, x, y, col)

    # Curved wrapped-leaf folds and pale purple veins on both rounded lobes
    lobe_details = [
        # Left lobe crown highlight & wrapped leaf seams
        (9, 2, pink[4]), (10, 2, pink[4]), (11, 3, pink[4]), (8, 4, pink[4]),
        (9, 5, pink[3]), (10, 5, pink[1]), (11, 6, pink[1]), (12, 7, roof[1]),
        (8, 7, pink[2]), (9, 8, pink[2]), (10, 9, roof[1]), (11, 9, pink[1]),
        (7, 6, conc[2]), (8, 6, pink[2]),
        # Right lobe top-left crown highlight & wrapped leaf seams
        (19, 2, pink[3]), (20, 2, pink[3]), (18, 3, pink[3]), (19, 4, pink[2]),
        (21, 5, roof[1]), (22, 6, roof[1]), (20, 7, pink[1]), (21, 8, roof[1]),
        (23, 6, conc[1]), (23, 8, pink[0]), (22, 10, roof[0]),
    ]
    for dx, dy, dc in lobe_details:
        pset(img, dx, dy, dc)

    # 5. Pale V-shaped core exposed between the two split rounded lobes
    # Back split rim at y=2 bridging behind the V-fissure
    pset(img, 12, 2, pink[0])
    pset(img, 13, 2, roof[1])
    pset(img, 14, 2, ink[0])
    pset(img, 17, 2, ink[0])
    pset(img, 18, 2, roof[1])
    pset(img, 19, 2, pink[0])

    # Row-by-row sculpted V-core widening upward (y=3..11)
    # y=3 (6 px wide core + torn inner magenta leaf rims)
    pset(img, 12, 3, pink[3])
    pset(img, 13, 3, kinari[3])
    pset(img, 14, 3, cream[5])
    pset(img, 15, 3, kinari[1])
    pset(img, 16, 3, kinari[2])
    pset(img, 17, 3, white[6])
    pset(img, 18, 3, cream[5])
    pset(img, 19, 3, pink[2])

    # y=4 (6 px wide V-arms with deep central split line)
    pset(img, 12, 4, pink[3])
    pset(img, 13, 4, pink[4])
    pset(img, 14, 4, cream[5])
    pset(img, 15, 4, kinari[2])
    pset(img, 16, 4, cream[5])
    pset(img, 17, 4, white[6])
    pset(img, 18, 4, cream[4])
    pset(img, 19, 4, pink[2])

    # y=5 (4 px pale core)
    pset(img, 13, 5, pink[3])
    pset(img, 14, 5, kinari[3])
    pset(img, 15, 5, cream[5])
    pset(img, 16, 5, white[6])
    pset(img, 17, 5, cream[5])
    pset(img, 18, 5, pink[2])

    # y=6 (4 px pale core)
    pset(img, 13, 6, pink[2])
    pset(img, 14, 6, kinari[3])
    pset(img, 15, 6, kinari[4])
    pset(img, 16, 6, white[6])
    pset(img, 17, 6, cream[4])
    pset(img, 18, 6, pink[1])

    # y=7 (3-4 px tapering core)
    pset(img, 13, 7, pink[1])
    pset(img, 14, 7, pink[4])
    pset(img, 15, 7, cream[5])
    pset(img, 16, 7, white[6])
    pset(img, 17, 7, kinari[3])
    pset(img, 18, 7, roof[1])

    # y=8 (2 px bright V-heart)
    pset(img, 14, 8, pink[3])
    pset(img, 15, 8, cream[5])
    pset(img, 16, 8, white[5])
    pset(img, 17, 8, pink[2])

    # y=9 (2 px tapering V)
    pset(img, 14, 9, pink[1])
    pset(img, 15, 9, kinari[3])
    pset(img, 16, 9, cream[5])
    pset(img, 17, 9, roof[1])

    # y=10 (V-tip vertex)
    pset(img, 14, 10, roof[1])
    pset(img, 15, 10, kinari[2])
    pset(img, 16, 10, cream[4])
    pset(img, 17, 10, pink[0])

    # y=11 (root-crown transition into rooted stalk)
    pset(img, 14, 11, ink[0])
    pset(img, 15, 11, kinari[2])
    pset(img, 16, 11, kinari[3])
    pset(img, 17, 11, ink[0])

    return img


def draw_garden_gazing_ball() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    aka = PAL["aka"]
    blue = PAL["blue"]
    white = PAL["white"]
    cool = PAL["coolwhite"]

    # 1. Soft opaque contact shadow under the square foot (shifted slightly bottom-right)
    hline(img, 8, 24, 30, ink[0])
    pset(img, 7, 29, aka[0])
    pset(img, 24, 29, ink[0])
    pset(img, 25, 29, ink[0])
    pset(img, 24, 28, ink[0])

    # 2. Square terracotta foot in 3/4 top-down view (flat square top plane + front vertical slab)
    # Back edge at y=23, top plane y=24..26, sharp front bevel y=27, front face y=28, base edge y=29
    hline(img, 9, 22, 23, aka[0])

    # Top plane of square plinth (y=24..26)
    for y in (24, 25, 26):
        pset(img, 8, y, aka[0])
        pset(img, 23, y, aka[0])
        for x in range(9, 23):
            if x <= 13:
                col = aka[6] if y >= 25 else aka[5]
            elif x <= 18:
                col = aka[5]
            else:
                col = aka[4] if y == 26 else aka[3]
            pset(img, x, y, col)

    # Cast shadow from the stem toward back-right across the square foot's top plane
    for sx, sy, sc in [
        (19, 24, aka[2]), (20, 24, aka[2]), (21, 24, aka[3]),
        (19, 25, aka[2]), (20, 25, aka[2]), (21, 25, aka[3]),
        (18, 26, aka[3]), (19, 26, aka[3]),
    ]:
        pset(img, sx, sy, sc)

    # Sharp horizontal front bevel edge of square foot (y=27)
    pset(img, 8, 27, aka[0])
    hline(img, 9, 14, 27, aka[7])
    hline(img, 15, 19, 27, aka[6])
    hline(img, 20, 22, 27, aka[4])
    pset(img, 23, 27, aka[0])

    # Front vertical slab face of square foot (y=28)
    pset(img, 8, 28, aka[0])
    hline(img, 9, 13, 28, aka[4])
    hline(img, 14, 18, 28, aka[3])
    hline(img, 19, 22, 28, aka[2])
    pset(img, 23, 28, aka[0])

    # Straight bottom outline of square foot (y=29)
    hline(img, 8, 23, 29, aka[0])

    # 3. Moulded stem foot collar seated in the center of the square foot's top plane (y=24..25)
    collar_24 = [aka[0], aka[5], aka[6], aka[5], aka[4], aka[3], aka[2], aka[0]]
    for i, c in enumerate(collar_24):
        pset(img, 12 + i, 24, c)
    collar_25 = [aka[1], aka[4], aka[5], aka[4], aka[3], aka[1]]
    for i, c in enumerate(collar_25):
        pset(img, 13 + i, 25, c)

    # 4. Narrow cylindrical terracotta stem (x=13..18, y=19..23)
    for y in range(19, 24):
        if y == 19:
            # Cast shadow directly under the bowl neck
            row_cols = [aka[0], aka[2], aka[3], aka[2], aka[1], aka[0]]
        elif y == 20:
            row_cols = [aka[0], aka[4], aka[5], aka[3], aka[1], aka[0]]
        else:
            row_cols = [aka[0], aka[5], aka[6], aka[4], aka[2], aka[0]]
        for i, c in enumerate(row_cols):
            pset(img, 13 + i, y, c)

    # 5. Flared terracotta pedestal bowl underside & neck (y=16..18)
    # y=18: neck torus (x=11..20)
    neck_18 = [aka[0], aka[3], aka[5], aka[5], aka[4], aka[3], aka[2], aka[2], aka[1], aka[0]]
    for i, c in enumerate(neck_18):
        pset(img, 11 + i, 18, c)

    # y=17: flaring lower cup (x=9..22)
    flare_17 = [
        aka[0], aka[3], aka[5], aka[6], aka[5], aka[5], aka[4],
        aka[4], aka[3], aka[3], aka[2], aka[2], aka[1], aka[0],
    ]
    for i, c in enumerate(flare_17):
        pset(img, 9 + i, 17, c)

    # 6. Cobalt glass garden ball (16x16 textbook pixel sphere, x=8..23, y=1..16)
    circle_half_widths = [3, 5, 6, 7, 7, 8, 8, 8, 8, 8, 8, 7, 7, 6, 5, 3]
    ball_pixels = set()
    for dy, hw in enumerate(circle_half_widths):
        y = 1 + dy
        for x in range(16 - hw, 16 + hw):
            ball_pixels.add((x, y))

    for (x, y) in ball_pixels:
        is_border = any((x + ox, y + oy) not in ball_pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            pset(img, x, y, blue[0])
            continue

        nx = (x - 15.5) / 7.5
        ny = (y - 8.5) / 7.5
        # Distance from upper-left crown light focus
        d_hl = math.hypot((x - 13.0) / 3.4, (y - 4.0) / 2.3)
        # Distance from lower-right deep cobalt core shadow crescent
        d_core = math.hypot((x - 17.8) / 4.2, (y - 10.2) / 3.6)

        if d_hl < 0.72:
            col = white[6]
        elif d_hl < 1.05:
            col = white[5]
        elif d_hl < 1.32:
            col = cool[4]
        elif d_hl < 1.68:
            col = blue[5]
        elif d_hl < 2.15:
            col = blue[4]
        elif y >= 13 and 11 <= x <= 20 and ny > 0.52:
            # Glossy glass bounce reflection just above the terracotta socket
            col = blue[4] if x <= 15 else blue[3]
        elif d_core < 0.88:
            col = blue[1]
        elif nx * 0.55 + ny * 0.65 < 0.12:
            col = blue[3]
        elif nx * 0.55 + ny * 0.65 < 0.48:
            col = blue[2]
        else:
            col = blue[1]
        pset(img, x, y, col)

    # Sculpted broad white crown highlight & crisp secondary glass glint
    for hx, hy, hc in [
        (12, 3, white[6]), (13, 3, white[6]), (14, 3, white[6]), (15, 3, white[6]), (16, 3, white[5]),
        (11, 4, white[6]), (12, 4, white[6]), (13, 4, white[6]), (14, 4, white[6]), (15, 4, white[6]),
        (11, 5, white[6]), (12, 5, white[6]), (13, 5, white[5]), (10, 5, cool[5]),
        (16, 6, cool[5]), (17, 6, blue[5]),
        (18, 11, blue[0]), (19, 11, blue[0]), (20, 10, blue[0]),
    ]:
        pset(img, hx, hy, hc)

    # 7. Flared terracotta cup rim wrapping snugly around the base of the cobalt sphere (y=12..16)
    # Left and right flared rim ears extending past the sphere at x=6..8 and x=23..25
    for rx, ry, rc in [
        # Left flared ear
        (7, 12, aka[0]), (8, 12, aka[0]),
        (6, 13, aka[0]), (7, 13, aka[6]), (8, 13, aka[5]),
        (6, 14, aka[0]), (7, 14, aka[7]), (8, 14, aka[6]), (9, 14, aka[0]),
        # Right flared ear
        (23, 12, aka[0]), (24, 12, aka[0]),
        (23, 13, aka[3]), (24, 13, aka[4]), (25, 13, aka[0]),
        (22, 14, aka[0]), (23, 14, aka[4]), (24, 14, aka[3]), (25, 14, aka[0]),
    ]:
        pset(img, rx, ry, rc)

    # Front rolled terracotta lip curving across y=15..16, cradling the seated ball snugly
    # Snug contact seam at y=14..15
    hline(img, 11, 20, 15, aka[0])
    pset(img, 9, 14, aka[0])
    pset(img, 10, 14, blue[0])
    pset(img, 21, 14, blue[0])
    pset(img, 22, 14, aka[0])

    # Rolled rim upper highlight arc (y=15 at wings, y=16 across center)
    rim_15_left = [(7, aka[0]), (8, aka[6]), (9, aka[7]), (10, aka[6])]
    rim_15_right = [(21, aka[4]), (22, aka[4]), (23, aka[3]), (24, aka[0])]
    for rx, rc in rim_15_left + rim_15_right:
        pset(img, rx, 15, rc)

    rim_16 = [
        aka[0], aka[4], aka[6], aka[7], aka[7], aka[7], aka[6], aka[6],
        aka[5], aka[5], aka[5], aka[4], aka[4], aka[3], aka[2], aka[0],
    ]
    for i, c in enumerate(rim_16):
        pset(img, 8 + i, 16, c)

    return img


def draw_wattle_tier(
    img: Image.Image,
    cx: float,
    y_rim: float,
    rx_top: float,
    ry_top: float,
    y_base: float,
    rx_bot: float,
    ry_bot: float,
) -> None:
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]
    w, h = img.size

    # 1. Open basket interior: back rim & dark potting soil bed inside top ellipse
    rx_rim_out = rx_top + 1.0
    ry_rim_out = ry_top + 0.7
    for y in range(max(0, int(y_rim - ry_rim_out - 2)), min(h, int(y_rim + ry_rim_out + 2))):
        for x in range(max(0, int(cx - rx_rim_out - 2)), min(w, int(cx + rx_rim_out + 2))):
            nx_o = (x - cx) / rx_rim_out
            ny_o = (y - y_rim) / ry_rim_out
            d_out = nx_o * nx_o + ny_o * ny_o
            nx_i = (x - cx) / (rx_top - 1.1)
            ny_i = (y - (y_rim + 0.3)) / (ry_top - 0.7)
            d_in = nx_i * nx_i + ny_i * ny_i

            if d_in <= 1.0:
                # Rich dark textured soil plane inside the open basket
                if ny_i < -0.25:
                    sc = soil[0]
                elif (x * 3 + y * 5) % 7 == 0 and nx_i < 0.35:
                    sc = soil[3]
                elif (x + y) % 2 == 0:
                    sc = soil[2] if nx_i < 0.2 else soil[1]
                else:
                    sc = soil[1]
                pset(img, x, y, sc)
            elif d_out <= 1.0 and y <= y_rim + 0.5:
                # Back half of braided wicker rim
                if d_out > 0.74:
                    pset(img, x, y, wood[0])
                else:
                    braid = (x + y) % 3
                    if nx_o < -0.15:
                        pset(img, x, y, cedar[4] if braid else cedar[2])
                    else:
                        pset(img, x, y, cedar[3] if braid else cedar[1])

    # 2. Tapering woven wattle front basket wall
    wall_pixels = set()
    for y in range(int(y_rim), min(h, int(y_base + ry_bot + 2))):
        t = max(0.0, min(1.0, (y - y_rim) / max(1.0, (y_base - y_rim))))
        rx_cur = rx_top + (rx_bot - rx_top) * t
        for x in range(w):
            dx = x - cx
            if abs(dx) > rx_cur:
                continue
            nx_top = dx / rx_top
            y_front_rim = y_rim + ry_top * math.sqrt(max(0.0, 1.0 - min(1.0, nx_top * nx_top)))
            nx_bot = dx / rx_bot
            if abs(nx_bot) <= 1.0:
                y_front_bot = y_base + ry_bot * math.sqrt(max(0.0, 1.0 - nx_bot * nx_bot))
            else:
                y_front_bot = y_base
            if y >= y_front_rim - 0.4 and y <= y_front_bot:
                wall_pixels.add((x, y))

    for (x, y) in wall_pixels:
        t = max(0.0, min(1.0, (y - y_rim) / max(1.0, (y_base - y_rim))))
        rx_cur = rx_top + (rx_bot - rx_top) * t
        nx = (x - cx) / max(1.0, rx_cur)

        # Left, right, and bottom material outline in wood[0]
        if (x - 1, y) not in wall_pixels or (x + 1, y) not in wall_pixels or (x, y + 1) not in wall_pixels:
            pset(img, x, y, wood[0])
            continue

        # Curved vertical coordinate parallel to the elliptical rim for authentic 3D cylinder weave
        nx_top = max(-1.0, min(1.0, (x - cx) / rx_top))
        y_front_rim = y_rim + ry_top * math.sqrt(max(0.0, 1.0 - nx_top * nx_top))
        rel_y = y - y_front_rim

        # Cast shadow directly underneath the projecting rim
        if rel_y < 1.25:
            pset(img, x, y, cedar[0] if nx < -0.15 else wood[0])
            continue

        # Base cylinder shade index (light from top-left, peak around nx = -0.45)
        if nx < -0.72:
            base_idx = 3
        elif nx < -0.15:
            base_idx = 4
        elif nx < 0.28:
            base_idx = 3
        elif nx < 0.62:
            base_idx = 2
        else:
            base_idx = 1

        # Wattle weave: radial vertical stakes + alternating over/under horizontal willow rods
        stake_pos = (nx + 1.0) * (rx_top * 0.55)
        stake_idx = int(math.floor(stake_pos))
        stake_frac = stake_pos - stake_idx
        course_idx = int(math.floor(rel_y / 1.85))
        course_seam = (rel_y % 1.85) > 1.32

        over = (stake_idx + course_idx) % 2 == 0
        if course_seam:
            idx = max(0, base_idx - 2)
        elif 0.15 <= stake_frac <= 0.48:
            # Vertical stake rib
            idx = min(6, base_idx + 1) if over else max(0, base_idx - 1)
        else:
            idx = min(5, base_idx + (1 if over and nx < 0.2 else 0))

        pset(img, x, y, cedar[idx])


def draw_front_braided_rim(
    img: Image.Image,
    cx: float,
    y_rim: float,
    rx_top: float,
    ry_top: float,
) -> None:
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    w, _ = img.size
    rx_out = rx_top + 1.0
    ry_out = ry_top + 0.7

    # Draw thick 2px braided projecting front rim arc
    rim_front = set()
    for x in range(max(0, int(cx - rx_out - 1)), min(w, int(cx + rx_out + 2))):
        nx = (x - cx) / rx_out
        if abs(nx) <= 1.0:
            yf = y_rim + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
            y0 = int(round(yf)) - 1
            y1 = int(round(yf))
            rim_front.add((x, y0, 0, nx))
            rim_front.add((x, y1, 1, nx))

    rim_coords = {(x, y) for (x, y, _, _) in rim_front}
    for (x, y, band, nx) in rim_front:
        if abs(nx) > 0.91 or ((x - 1, y) not in rim_coords and nx < -0.8) or ((x + 1, y) not in rim_coords and nx > 0.8):
            pset(img, x, y, wood[0])
            continue
        twist = (x + band) % 3 == 0
        if band == 0:
            # Upper sunlit edge of projecting braided rim
            if nx < -0.05:
                col = cedar[6] if not twist else cedar[4]
            elif nx < 0.45:
                col = cedar[5] if not twist else cedar[3]
            else:
                col = cedar[3] if not twist else cedar[1]
        else:
            # Lower turned edge of braided rim
            if nx < -0.1:
                col = cedar[4] if not twist else cedar[2]
            elif nx < 0.45:
                col = cedar[3] if not twist else cedar[1]
            else:
                col = cedar[1] if not twist else wood[0]
        pset(img, x, y, col)


def draw_foliage_cluster(img: Image.Image, cx: int, cy: int, radius: int, tall: bool = False) -> None:
    fol = PAL["foliage"]
    # Leaf rosette radiating leaflets with dark crevices and top-left sunlit blades
    offsets = [
        (-3, 0, 2), (3, 0, 1), (-2, -1, 4), (2, -1, 2), (0, 0, 1),
        (-1, -1, 5), (1, -1, 3), (-2, 1, 3), (2, 1, 1), (0, 1, 2),
    ]
    if tall:
        offsets += [
            (-4, 0, 3), (4, 0, 1), (-3, -2, 5), (0, -2, 5), (2, -2, 3),
            (-1, -3, 6), (0, -3, 5), (1, -3, 3), (-2, -1, 6), (3, -1, 2),
            (-3, 1, 3), (3, 1, 1), (-1, 1, 4), (1, 1, 2),
        ]

    placed = set()
    for ox, oy, s_idx in offsets:
        if abs(ox) <= radius + 1:
            px, py = cx + ox, cy + oy
            pset(img, px, py, fol[s_idx])
            placed.add((px, py))

    # Crisp dark foliage[0] outer contour where leaves meet air on top/sides
    for (px, py) in list(placed):
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1)):
            if 0 <= nx < img.size[0] and 0 <= ny < img.size[1]:
                if img.getpixel((nx, ny))[3] == 0:
                    pset(img, nx, ny, fol[0])


def draw_drooping_berry(img: Image.Image, bx: int, by: int, hero: bool = True, stem_dx: int = 0) -> None:
    red = PAL["red"]
    fol = PAL["foliage"]
    cream = PAL["cream"]
    wood = PAL["wood"]

    # Cast shadow on the woven wicker basket underneath/right of the drooping berry
    if hero:
        for sy in range(by + 2, by + 7):
            for sx in range(bx - 1, bx + 4):
                if 0 <= sx < img.size[0] and 0 <= sy < img.size[1]:
                    if img.getpixel((sx, sy))[3] == 255:
                        pset(img, sx, sy, wood[0])
    else:
        for sy in range(by + 2, by + 6):
            for sx in range(bx - 1, bx + 3):
                if 0 <= sx < img.size[0] and 0 <= sy < img.size[1]:
                    if img.getpixel((sx, sy))[3] == 255:
                        pset(img, sx, sy, wood[0])

    # Trailing green stem arching over the rim from the basket's foliage bed
    pset(img, bx + stem_dx, by - 2, fol[3])
    pset(img, bx, by - 1, fol[5])
    pset(img, bx + 1, by - 1, fol[2])

    if hero:
        # Plump 6x6 ripe strawberry with leafy green calyx cap & seed flecks
        rows = [
            (0, -1, [fol[0], fol[6], fol[4], fol[2]]),
            (1, -2, [red[0], red[5], fol[4], red[3], red[2], red[0]]),
            (2, -2, [red[0], red[4], cream[5], red[3], red[1], red[0]]),
            (3, -2, [red[0], red[3], red[3], cream[4], red[1], red[0]]),
            (4, -1, [red[0], red[2], red[1], red[0]]),
            (5, 0, [red[0], red[0]]),
        ]
    else:
        # Compact 5x5 ripe strawberry for side curves of the rim
        rows = [
            (0, -1, [fol[0], fol[5], fol[3]]),
            (1, -2, [red[0], red[5], fol[4], red[3], red[0]]),
            (2, -2, [red[0], red[4], cream[5], red[2], red[0]]),
            (3, -1, [red[0], red[3], red[1], red[0]]),
            (4, -1, [red[0], red[1], red[0]]),
        ]

    for dy, x_off, cols in rows:
        for i, col in enumerate(cols):
            pset(img, bx + x_off + i, by + dy, col)


def draw_strawberry_wattle_pyramid() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    fol = PAL["foliage"]

    # 1. Soft contact shadow beneath the bottom wicker basket (y=45..47)
    hline(img, 5, 27, 46, ink[0])
    hline(img, 8, 24, 46, wood[0])
    hline(img, 9, 24, 47, ink[0])
    pset(img, 27, 45, ink[0])

    # 2. Tier 1 (Bottom widest open wicker basket: rim at y=31, width 28; base at y=42.2)
    draw_wattle_tier(img, 15.5, 31.0, 12.6, 3.8, 42.2, 10.5, 2.8)

    # 3. Tier 2 (Middle tapered open wicker basket nested inside Tier 1's soil: rim at y=19.5, base at y=29.8)
    draw_wattle_tier(img, 15.5, 19.5, 9.6, 3.2, 29.8, 8.2, 2.3)

    # Leafy green strawberry shoots in Tier 1's annular soil ring (in front/sides of Tier 2 base)
    for fx, fy in [(5, 31), (9, 33), (13, 33), (18, 33), (22, 33), (26, 31)]:
        draw_foliage_cluster(img, fx, fy, 2, tall=False)

    # Tier 1 front braided projecting rim & ripe red berries drooping over it
    draw_front_braided_rim(img, 15.5, 31.0, 12.6, 3.8)
    draw_drooping_berry(img, 5, 32, hero=False, stem_dx=1)
    draw_drooping_berry(img, 11, 34, hero=True, stem_dx=0)
    draw_drooping_berry(img, 19, 34, hero=True, stem_dx=0)
    draw_drooping_berry(img, 26, 32, hero=False, stem_dx=-1)

    # 4. Tier 3 (Top smallest open wicker basket nested inside Tier 2's soil: rim at y=9.5, base at y=18.2)
    draw_wattle_tier(img, 15.5, 9.5, 6.8, 2.5, 18.2, 5.8, 1.8)

    # Leafy green strawberry shoots in Tier 2's annular soil ring (in front/sides of Tier 3 base)
    for fx, fy in [(8, 19), (12, 21), (16, 21), (20, 21), (23, 19)]:
        draw_foliage_cluster(img, fx, fy, 2, tall=False)

    # Tier 2 front braided projecting rim & ripe red berries drooping over it
    draw_front_braided_rim(img, 15.5, 19.5, 9.6, 3.2)
    draw_drooping_berry(img, 7, 20, hero=False, stem_dx=1)
    draw_drooping_berry(img, 14, 22, hero=True, stem_dx=0)
    draw_drooping_berry(img, 22, 20, hero=False, stem_dx=-1)

    # 5. Lush green strawberry crowns filling the open top basket (y=1..10)
    draw_foliage_cluster(img, 12, 7, 3, tall=True)
    draw_foliage_cluster(img, 19, 7, 3, tall=True)
    draw_foliage_cluster(img, 16, 5, 4, tall=True)

    # Sculpted crown leaf details so top rosettes read crisply at 1x
    crown_accents = [
        (15, 1, fol[0]), (16, 1, fol[0]),
        (14, 2, fol[0]), (15, 2, fol[6]), (16, 2, fol[5]), (17, 2, fol[0]),
        (11, 3, fol[0]), (12, 3, fol[6]), (13, 3, fol[5]), (14, 3, fol[4]),
        (18, 3, fol[4]), (19, 3, fol[5]), (20, 3, fol[0]),
        (10, 5, fol[6]), (11, 5, fol[5]), (13, 5, fol[1]), (15, 4, fol[6]),
        (16, 5, fol[2]), (17, 5, fol[4]), (19, 5, fol[3]), (21, 5, fol[2]),
        (10, 7, fol[5]), (12, 8, fol[4]), (15, 7, fol[5]), (16, 8, fol[3]),
        (18, 8, fol[4]), (20, 8, fol[2]),
    ]
    for cx_p, cy_p, cc in crown_accents:
        pset(img, cx_p, cy_p, cc)

    # Tier 3 front braided projecting rim & ripe red berries drooping over it
    draw_front_braided_rim(img, 15.5, 9.5, 6.8, 2.5)
    # Trailing green leaf tips peeking over the top rim sides
    pset(img, 9, 10, fol[5])
    pset(img, 9, 11, fol[3])
    pset(img, 22, 10, fol[3])
    pset(img, 22, 11, fol[1])
    draw_drooping_berry(img, 11, 11, hero=False, stem_dx=1)
    draw_drooping_berry(img, 17, 11, hero=True, stem_dx=0)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm standard Pillow drawing module availability if needed
    _ = ImageDraw

    sprites = [
        ("fa-red-cabbage-split-head", (32, 16), draw_red_cabbage_split_head()),
        ("fa-garden-gazing-ball", (32, 32), draw_garden_gazing_ball()),
        ("fa-strawberry-wattle-pyramid", (32, 48), draw_strawberry_wattle_pyramid()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()