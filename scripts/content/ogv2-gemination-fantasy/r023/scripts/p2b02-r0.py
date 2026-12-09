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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def pset(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, col)


def outline_silhouette(layer, outline_col):
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or px[nx, ny][3] == 0:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        px[x, y] = outline_col


def composite_over(dst, src):
    w, h = dst.size
    dpx = dst.load()
    spx = src.load()
    for y in range(h):
        for x in range(w):
            if spx[x, y][3] == 255:
                dpx[x, y] = spx[x, y]


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_staurolite():
    """
    fa-dwarven-amethyst-alternative-staurolite (32x32):
    Two blunt cinnamon-brown mineral bars cross diagonally through one another
    above a low gray matrix, leaving all four square tips exposed.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pav = PAL["pavement"]
    cha = PAL["cha"]
    kuro = PAL["kuro"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath the low gray matrix
    hline(img, 5, 26, 28, asph[0])
    hline(img, 7, 24, 29, kuro[0])
    hline(img, 9, 22, 30, asph[0])

    # 2. Low gray rock matrix (3/4 stepped top shelf + craggy front cliff)
    mat = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    md = ImageDraw.Draw(mat)

    # Rock base silhouette: low outer wings (y=21..28) so lower crystal tips stay fully exposed,
    # with a center rock saddle (y=16..28) cradling the X-intersection from below.
    md.polygon([(11, 16), (20, 16), (22, 20), (9, 20)], fill=pav[4])
    md.polygon(
        [
            (3, 22), (8, 20), (23, 20), (28, 22),
            (29, 25), (27, 27), (21, 28), (10, 28), (4, 27), (2, 25),
        ],
        fill=pav[3],
    )

    # Top planes of the low gray matrix (sunlit top-left shelves)
    md.polygon([(4, 22), (10, 20), (15, 20), (14, 24), (4, 24)], fill=pav[5])
    md.polygon([(15, 20), (22, 20), (27, 22), (26, 24), (15, 24)], fill=pav[4])
    hline(mat, 5, 11, 21, pav[6])
    hline(mat, 12, 18, 17, pav[5])
    hline(mat, 18, 24, 21, pav[5])

    # Cast shadows on the matrix top plane directly under overhanging bottom crystal tips
    hline(mat, 5, 10, 22, pav[1])
    hline(mat, 6, 11, 23, pav[2])
    hline(mat, 21, 26, 22, pav[1])
    hline(mat, 20, 25, 23, pav[2])

    # Front craggy vertical faces of the matrix (y=24..27) showing 3/4 depth
    md.polygon([(3, 24), (10, 24), (10, 27), (4, 27)], fill=pav[3])
    md.polygon([(10, 24), (17, 24), (17, 28), (10, 28)], fill=pav[2])
    md.polygon([(17, 24), (24, 24), (23, 28), (17, 28)], fill=pav[1])
    md.polygon([(24, 24), (28, 24), (27, 27), (23, 27)], fill=pav[1])

    # Rock facet step highlights and vertical cleavage cracks
    hline(mat, 4, 9, 24, pav[5])
    hline(mat, 11, 16, 24, pav[4])
    hline(mat, 18, 23, 24, pav[3])
    vline(mat, 10, 24, 27, pav[1])
    vline(mat, 17, 23, 27, pav[1])
    vline(mat, 23, 24, 26, pav[0])
    pset(mat, 6, 25, pav[4])
    pset(mat, 13, 25, pav[3])
    pset(mat, 14, 25, pav[3])

    outline_silhouette(mat, pav[0])
    composite_over(img, mat)

    # 3. Crossed blunt cinnamon-brown mineral bars (orthorhombic penetration twin)
    crys = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cd = ImageDraw.Draw(crys)

    # Bar 2: Top-Right (21..27, 2..6) -> Bottom-Left (4..10, 17..21)
    # Upper-left prism face (directly catches top-left light)
    cd.polygon([(21, 2), (22, 6), (5, 21), (4, 17)], fill=cha[5])
    # Front-right prism face (shaded side facing front-right)
    cd.polygon([(22, 6), (27, 6), (10, 21), (5, 21)], fill=cha[2])
    # Top-Right blunt square end-cap (3/4 top plane)
    cd.polygon([(21, 2), (26, 2), (27, 6), (22, 6)], fill=cha[5])

    # Bar 2 texture striations and prism ridge
    for step in range(16):
        rx = round(22 - 17 * step / 15.0)
        ry = round(6 + 15 * step / 15.0)
        pset(crys, rx, ry, cha[6] if step < 10 else cha[5])
        pset(crys, rx - 1, ry - 1, cha[6] if step % 3 != 2 else cha[5])
        if step < 14:
            pset(crys, rx + 2, ry, cha[3])

    # Bar 1: Top-Left (4..10, 2..6) -> Bottom-Right (21..27, 17..21)
    # Front-left prism face (warm mid-lit front plane)
    cd.polygon([(4, 6), (9, 6), (26, 21), (21, 21)], fill=cha[4])
    # Upper-right prism face (angled right, mid-shaded)
    cd.polygon([(9, 6), (10, 2), (27, 17), (26, 21)], fill=cha[3])
    # Top-Left blunt square end-cap (brightest 3/4 top plane)
    cd.polygon([(5, 2), (10, 2), (9, 6), (4, 6)], fill=cha[6])

    # Bar 1 longitudinal mineral striations and central prism ridge
    for step in range(16):
        rx = round(9 + 17 * step / 15.0)
        ry = round(6 + 15 * step / 15.0)
        pset(crys, rx, ry, cha[6] if step < 11 else cha[5])
        pset(crys, rx - 2, ry, cha[5] if step < 9 else cha[4])
        pset(crys, rx - 3, ry, cha[4] if step < 12 else cha[3])
        if ry - 2 >= 3:
            pset(crys, rx, ry - 2, cha[2] if step > 6 else cha[3])

    # Outline entire crossed twin silhouette with darkest cinnamon-brown shade
    outline_silhouette(crys, cha[0])

    # Crisp 3D square end-cap rims and highlights on all four exposed blunt square tips
    # Top-Left square tip
    hline(crys, 5, 8, 3, cha[7])
    hline(crys, 5, 8, 4, cha[6])
    hline(crys, 5, 8, 5, cha[6])
    hline(crys, 5, 9, 6, cha[7])
    pset(crys, 9, 4, cha[5])
    pset(crys, 9, 5, cha[5])

    # Top-Right square tip
    hline(crys, 22, 25, 3, cha[6])
    hline(crys, 22, 25, 4, cha[5])
    hline(crys, 22, 25, 5, cha[5])
    hline(crys, 22, 26, 6, cha[6])
    pset(crys, 22, 4, cha[6])

    # Bottom-Left blunt square tip (protruding cleanly above left matrix wing)
    pset(crys, 5, 18, cha[5])
    pset(crys, 5, 19, cha[5])
    pset(crys, 6, 19, cha[6])
    hline(crys, 6, 9, 20, cha[3])
    pset(crys, 6, 20, cha[5])

    # Bottom-Right blunt square tip (protruding cleanly above right matrix wing)
    hline(crys, 22, 25, 20, cha[3])
    pset(crys, 25, 20, cha[5])
    pset(crys, 26, 18, cha[2])
    pset(crys, 26, 19, cha[2])

    # Interpenetration twin seam creases where Bar 2 crosses cleanly through Bar 1
    for cx, cy in ((16, 8), (17, 9), (18, 10), (19, 11)):
        pset(crys, cx, cy, cha[1])
        pset(crys, cx + 1, cy - 1, cha[6])
    for cx, cy in ((12, 13), (13, 14), (14, 15), (15, 16)):
        pset(crys, cx, cy, cha[1])
        pset(crys, cx - 1, cy + 1, cha[5])

    composite_over(img, crys)
    return img


def draw_copper_float_valve():
    """
    fa-dwarven-copper-float-valve (32x32):
    A large copper float ball rests beside a squat iron valve body,
    joined to its hinged cap by a thick bent brass arm.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    brass = PAL["yellow"]
    copper = PAL["aka"]
    kuro = PAL["kuro"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadows under squat iron valve and large copper float ball
    hline(img, 3, 13, 27, kuro[0])
    hline(img, 4, 12, 28, asph[0])
    hline(img, 18, 27, 27, kuro[0])
    hline(img, 17, 28, 28, kuro[0])
    hline(img, 19, 26, 29, asph[0])
    pset(img, 14, 27, asph[0])
    pset(img, 16, 27, asph[0])

    # 2. Squat iron valve body on the left (x=1..13, y=8..27)
    iron = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Broad bottom pipe flange (y=23..27, x=2..13)
    hline(iron, 3, 12, 23, steel[4])
    for x, sh in zip(range(2, 14), [0, 5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0]):
        pset(iron, x, 24, steel[sh])
    for x, sh in zip(range(2, 14), [0, 3, 4, 3, 3, 2, 2, 2, 1, 1, 1, 0]):
        pset(iron, x, 25, steel[sh])
        pset(iron, x, 26, steel[max(0, sh - 1)] if sh > 0 else steel[0])
    hline(iron, 3, 12, 27, steel[0])
    # Flange bolts
    pset(iron, 4, 25, steel[6])
    pset(iron, 9, 25, steel[5])

    # Squat cylindrical cast-iron valve barrel (x=3..12, y=13..23)
    barrel_row = [0, 4, 5, 4, 3, 3, 2, 2, 1, 0]
    for y in range(13, 24):
        for dx, sh in enumerate(barrel_row):
            pset(iron, 3 + dx, y, steel[sh])
    # Cast waist band detail across valve body
    for dx, sh in enumerate([0, 5, 6, 5, 4, 3, 3, 2, 1, 0]):
        pset(iron, 3 + dx, 18, steel[sh])
    for dx, sh in enumerate([0, 2, 3, 2, 2, 1, 1, 1, 1, 0]):
        pset(iron, 3 + dx, 19, steel[sh])

    # Side inlet pipe stub on far left (x=1..3, y=15..21)
    vline(iron, 1, 16, 20, steel[0])
    pset(iron, 2, 15, steel[0])
    pset(iron, 3, 15, steel[0])
    pset(iron, 2, 16, steel[5])
    pset(iron, 3, 16, steel[5])
    pset(iron, 2, 17, steel[4])
    pset(iron, 3, 17, steel[4])
    pset(iron, 2, 18, steel[3])
    pset(iron, 3, 18, steel[3])
    pset(iron, 2, 19, steel[2])
    pset(iron, 3, 19, steel[2])
    pset(iron, 2, 20, steel[1])
    pset(iron, 3, 20, steel[1])
    pset(iron, 2, 21, steel[0])
    pset(iron, 3, 21, steel[0])

    # Hinged cap on top of valve body (3/4 oval top plane at y=8..12 + left hinge knuckle)
    hline(iron, 4, 11, 13, steel[1])
    hline(iron, 4, 11, 12, steel[0])
    hline(iron, 4, 11, 8, steel[0])
    for dx, sh in enumerate([0, 5, 6, 5, 5, 4, 4, 3, 3, 0]):
        pset(iron, 3 + dx, 9, steel[sh])
    for dx, sh in enumerate([0, 5, 5, 4, 4, 4, 3, 3, 2, 0]):
        pset(iron, 3 + dx, 10, steel[sh])
    for dx, sh in enumerate([0, 3, 3, 3, 2, 2, 2, 1, 1, 0]):
        pset(iron, 3 + dx, 11, steel[sh])

    # Hinge knuckle & pivot pin on the left edge of the hinged cap (x=1..3, y=9..13)
    vline(iron, 1, 10, 12, steel[0])
    pset(iron, 2, 9, steel[0])
    pset(iron, 2, 10, steel[5])
    pset(iron, 3, 10, steel[4])
    pset(iron, 2, 11, steel[6])  # bright hinge pin
    pset(iron, 3, 11, steel[2])
    pset(iron, 2, 12, steel[2])
    pset(iron, 3, 12, steel[1])
    pset(iron, 2, 13, steel[0])
    pset(iron, 3, 13, steel[0])

    composite_over(img, iron)

    # 3. Large 16x16 copper float ball resting beside the valve (x=15..30, y=12..27)
    ball = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    row_spans = [
        (20, 25),  # y=12 (6)
        (18, 27),  # y=13 (10)
        (17, 28),  # y=14 (12)
        (16, 29),  # y=15 (14)
        (16, 29),  # y=16 (14)
        (15, 30),  # y=17 (16)
        (15, 30),  # y=18 (16)
        (15, 30),  # y=19 (16)
        (15, 30),  # y=20 (16)
        (15, 30),  # y=21 (16)
        (15, 30),  # y=22 (16)
        (16, 29),  # y=23 (14)
        (16, 29),  # y=24 (14)
        (17, 28),  # y=25 (12)
        (18, 27),  # y=26 (10)
        (20, 25),  # y=27 (6)
    ]
    lx, ly = 19.3, 15.8
    for dy, (x0, x1) in enumerate(row_spans):
        y = 12 + dy
        for x in range(x0, x1 + 1):
            d = math.hypot(x - lx, y - ly)
            if d < 1.7:
                sh = 7
            elif d < 3.3:
                sh = 6
            elif d < 5.2:
                sh = 5
            elif d < 7.3:
                sh = 4
            elif d < 9.4:
                sh = 3
            elif d < 11.2:
                sh = 2
            else:
                sh = 1
            # Subtle bottom-right reflected bounce light inside the dark edge
            if x >= 25 and y >= 23 and d >= 10.5:
                sh = 2
            pset(ball, x, y, copper[sh])

    # 3/4 rolled equatorial copper seam curving downward across the front
    for x in range(16, 30):
        t = (x - 15.0) / 15.0
        sy = int(round(19.2 + 1.8 * math.sin(math.pi * t)))
        top_sh = 6 if x < 20 else (5 if x < 25 else 3)
        bot_sh = 2 if x < 23 else 1
        pset(ball, x, sy, copper[top_sh])
        pset(ball, x, sy + 1, copper[bot_sh])

    outline_silhouette(ball, copper[0])
    composite_over(img, ball)

    # 4. Thick bent brass arm joining the hinged cap to the copper float ball
    arm = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Clevis bracket & bolt seated onto the top plane of the hinged cap (x=6..9, y=7..10)
    for y in range(7, 11):
        for x, sh in zip(range(6, 10), [0, 4, 3, 0]):
            pset(arm, x, y, brass[sh])
    hline(arm, 6, 9, 10, brass[0])
    pset(arm, 7, 8, brass[5])  # bright brass pin

    # Thick upper horizontal beam (x=7..23, y=4..8) with lit 3/4 top plane & shaded front face
    hline(arm, 8, 22, 4, brass[0])
    for x in range(7, 24):
        pset(arm, x, 5, brass[5] if x < 16 else brass[4])  # 3/4 top plane
        pset(arm, x, 6, brass[4] if x < 15 else brass[3])  # upper front bevel
        pset(arm, x, 7, brass[2] if x < 18 else brass[1])  # shaded front face
    pset(arm, 7, 5, brass[0])
    pset(arm, 7, 6, brass[0])
    pset(arm, 23, 5, brass[0])
    hline(arm, 10, 20, 8, brass[0])

    # Thick downward bent elbow & vertical drop into float ball boss (x=20..24, y=6..11)
    for y in range(6, 12):
        pset(arm, 20, y, brass[0] if y >= 8 else brass[2])
        pset(arm, 21, y, brass[4])
        pset(arm, 22, y, brass[3])
        pset(arm, 23, y, brass[1])
        pset(arm, 24, y, brass[0])
    pset(arm, 23, 5, brass[4])
    pset(arm, 24, 5, brass[0])

    # Brass socket nut/collar on top of the copper float ball (x=19..25, y=11..13)
    for dx, sh in enumerate([0, 5, 4, 3, 2, 1, 0]):
        pset(arm, 19 + dx, 11, brass[sh])
    for dx, sh in enumerate([0, 3, 2, 2, 1, 1, 0]):
        pset(arm, 19 + dx, 12, brass[sh])
    hline(arm, 20, 24, 13, brass[0])

    composite_over(img, arm)
    return img


def draw_casting_tree():
    """
    fa-dwarven-casting-tree (32x32):
    An untrimmed bronze casting stands on its broad pour cup,
    with three pairs of chunky square buckles branching from the central sprue.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    brz = PAL["cedar"]
    wood = PAL["wood"]
    kuro = PAL["kuro"]

    # 1. Soft opaque ground contact shadow under the broad pour cup
    hline(img, 7, 24, 30, wood[0])
    hline(img, 9, 22, 31, kuro[0])

    tree = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 2. Central vertical sprue column (x=13..18, y=0..26) with raw cast 3/4 top face
    hline(tree, 14, 17, 0, brz[0])
    for dx, sh in enumerate([0, 6, 5, 5, 4, 0]):
        pset(tree, 13 + dx, 1, brz[sh])  # flat 3/4 top cut of sprue
    for dx, sh in enumerate([0, 4, 4, 3, 2, 0]):
        pset(tree, 13 + dx, 2, brz[sh])
    for y in range(3, 27):
        for dx, sh in enumerate([0, 5, 4, 3, 2, 0]):
            pset(tree, 13 + dx, y, brz[sh])
        # Subtle untrimmed rough cast surface texture along the sprue
        if y in (6, 14, 22):
            pset(tree, 15, y, brz[5])
        elif y in (9, 17):
            pset(tree, 16, y, brz[2])

    # 3. Broad flared conical pour cup base at bottom (y=26..31, x=7..24)
    for dx, sh in enumerate([0, 5, 4, 4, 3, 2, 1, 0]):
        pset(tree, 12 + dx, 26, brz[sh])
    for dx, sh in enumerate([0, 0, 5, 5, 4, 4, 3, 3, 2, 1, 0, 0]):
        pset(tree, 10 + dx, 27, brz[sh])
    # Wide conical top slope of inverted pour cup (18px wide: x=7..24)
    pour_top = [0, 6, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 0]
    pour_rim = [0, 4, 3, 3, 3, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 0]
    for dx, sh in enumerate(pour_top):
        pset(tree, 7 + dx, 28, brz[sh])
    for dx, sh in enumerate(pour_rim):
        pset(tree, 7 + dx, 29, brz[sh])
    # Curved 3/4 elliptical bottom lip resting on ground
    for dx, sh in enumerate([0, 0, 3, 2, 2, 2, 2, 1, 1, 1, 1, 1, 0, 0]):
        pset(tree, 9 + dx, 30, brz[sh])
    hline(tree, 11, 20, 31, brz[0])

    # 4. Three pairs of chunky square buckles (10x8 px each) branching via runner gates
    # Left buckles at x=1..10, runners at x=11..13; Right buckles at x=21..30, runners at x=18..20
    left_buckle = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 6, 5, 5, 5, 5, 5, 4, 4, 0],  # 3/4 lit top plane of upper bar
        [0, 5, 4, 0, 0, 0, 0, 4, 3, 0],  # inner drop-face above square hole
        [0, 5, 0, -1, -1, -1, -1, 0, 4, 4],  # 4px hollow square opening
        [0, 5, 4, 0, 0, 6, 0, 4, 3, 3],  # inner outline + cast buckle prong tip
        [0, 4, 4, 5, 5, 6, 4, 4, 3, 2],  # 3/4 lit top plane of lower bar
        [0, 2, 2, 2, 2, 3, 2, 1, 1, 0],  # shaded front vertical depth face
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]

    right_buckle = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 5, 5, 4, 4, 4, 4, 4, 3, 0],  # 3/4 lit top plane (slightly dimmer on right)
        [0, 4, 4, 0, 0, 0, 0, 3, 2, 0],
        [4, 4, 0, -1, -1, -1, -1, 0, 3, 0],  # 4px hollow square opening
        [3, 4, 4, 0, 5, 0, 0, 3, 2, 0],  # inner outline + cast buckle prong tip
        [2, 4, 4, 4, 5, 4, 4, 3, 2, 0],  # 3/4 lit top plane of lower bar
        [0, 2, 2, 2, 3, 2, 1, 1, 1, 0],  # shaded front vertical depth face
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]

    tier_ys = [1, 10, 19]
    for ty in tier_ys:
        # Draw left & right chunky square buckles
        for dy in range(8):
            y = ty + dy
            for dx in range(10):
                lsh = left_buckle[dy][dx]
                if lsh >= 0:
                    pset(tree, 1 + dx, y, brz[lsh])
                rsh = right_buckle[dy][dx]
                if rsh >= 0:
                    pset(tree, 21 + dx, y, brz[rsh])

        # Left horizontal runner gate (x=11..13, y=ty+2..ty+6) + untrimmed gate burr
        hline(tree, 11, 13, ty + 2, brz[0])
        pset(tree, 11, ty + 3, brz[5])
        pset(tree, 12, ty + 3, brz[4])
        pset(tree, 13, ty + 3, brz[5])
        pset(tree, 11, ty + 4, brz[4])
        pset(tree, 12, ty + 4, brz[3])
        pset(tree, 13, ty + 4, brz[4])
        pset(tree, 11, ty + 5, brz[2])
        pset(tree, 12, ty + 5, brz[1])
        pset(tree, 13, ty + 5, brz[2])
        hline(tree, 11, 13, ty + 6, brz[0])

        # Right horizontal runner gate (x=18..20, y=ty+2..ty+6) + untrimmed gate burr
        hline(tree, 18, 20, ty + 2, brz[0])
        pset(tree, 18, ty + 3, brz[3])
        pset(tree, 19, ty + 3, brz[4])
        pset(tree, 20, ty + 3, brz[4])
        pset(tree, 18, ty + 4, brz[2])
        pset(tree, 19, ty + 4, brz[3])
        pset(tree, 20, ty + 4, brz[3])
        pset(tree, 18, ty + 5, brz[1])
        pset(tree, 19, ty + 5, brz[1])
        pset(tree, 20, ty + 5, brz[2])
        hline(tree, 18, 20, ty + 6, brz[0])

    composite_over(img, tree)
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-amethyst-alternative-staurolite": draw_staurolite(),
        "fa-dwarven-copper-float-valve": draw_copper_float_valve(),
        "fa-dwarven-casting-tree": draw_casting_tree(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()