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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in colors] for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for colors in PAL.values() for c in colors
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def draw_folding_spell_fan() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    teal = PAL["teal"]
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    dwood = PAL["darkwood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    glass = PAL["glass"]

    # 1. Soft opaque contact shadow under the slotted black foot
    hline(img, 12, 35, 30, pave[0])
    hline(img, 13, 18, 30, ink[0])
    hline(img, 29, 34, 30, ink[0])
    hline(img, 10, 37, 29, ink[0])
    px(img, 10, 29, pave[0])
    px(img, 37, 29, pave[0])
    hline(img, 11, 36, 28, ink[0])

    # 2. Back jaw & dark slot of the slotted black foot (3/4 top-down)
    hline(img, 14, 33, 21, kuro[0])
    hline(img, 13, 34, 22, kuro[0])
    hline(img, 14, 22, 22, kuro[4])
    hline(img, 23, 33, 22, kuro[3])
    # Row 23: deep dark slot across top plane
    hline(img, 12, 35, 23, kuro[0])
    hline(img, 13, 14, 23, kuro[4])
    hline(img, 33, 34, 23, kuro[2])
    hline(img, 15, 32, 23, kuro[0])

    # 3. Compute 12 symmetric stepped pleat sectors (13 fold rays)
    px0, py0 = 23.5, 21.0
    n_sectors = 12
    bx_list: list[int] = []
    by_list: list[int] = []
    fx_list: list[int] = []
    fy_list: list[int] = []
    ix_list: list[int] = []
    iy_list: list[int] = []

    for j in range(n_sectors + 1):
        deg = -78.0 + j * (156.0 / n_sectors)
        rad = math.radians(deg)
        s = math.sin(rad)
        c = math.cos(rad)
        is_valley = (j % 2 == 0)

        fx = round(px0 + 20.5 * s)
        fy_base = py0 - 12.6 * c
        fy = round(fy_base + (-1.4 if is_valley else 1.2))

        bx = round(px0 + 21.6 * s)
        by = round(fy - (3.3 + 1.9 * c))

        ix = round(px0 + 8.4 * s)
        iy = round(py0 - 5.4 * c + (-0.5 if is_valley else 0.5))

        bx_list.append(bx)
        by_list.append(by)
        fx_list.append(fx)
        fy_list.append(fy)
        ix_list.append(ix)
        iy_list.append(iy)

    # 4. Fan throat backing & radiating wooden ribs into the slot
    throat_poly = [(ix_list[j], iy_list[j]) for j in range(n_sectors + 1)] + [
        (29, 23),
        (18, 23),
    ]
    draw.polygon(throat_poly, fill=dwood[0])

    for j in range(1, n_sectors):
        rib_col = dwood[4] if j <= 5 else (dwood[3] if j <= 8 else dwood[2])
        tx = round(23.5 + (j - 6) * 0.7)
        draw.line([(tx, 22), (ix_list[j], iy_list[j])], fill=rib_col, width=1)

    # Outer guard ribs (left and right supporting edges entering the slot)
    draw.polygon([(17, 23), (22, 22), (fx_list[0], fy_list[0] + 1), (fx_list[0], fy_list[0] + 2)], fill=dwood[0])
    draw.line([(18, 22), (fx_list[0] + 1, fy_list[0] + 1)], fill=dwood[4], width=1)
    draw.polygon([(30, 23), (25, 22), (fx_list[12], fy_list[12] + 1), (fx_list[12], fy_list[12] + 2)], fill=dwood[0])
    draw.line([(29, 22), (fx_list[12] - 1, fy_list[12] + 1)], fill=dwood[2], width=1)

    # 5. Stepped teal silk pleats onto dedicated layer for clean material outlining
    silk_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(silk_layer)

    # Front faces of all 12 pleats
    for k in range(n_sectors):
        faces_left = (k % 2 == 0)
        if faces_left:
            front_col = teal[4] if k <= 2 else (teal[3] if k <= 8 else teal[2])
        else:
            front_col = teal[2] if k <= 5 else teal[1]

        quad_front = [
            (fx_list[k], fy_list[k]),
            (fx_list[k + 1], fy_list[k + 1]),
            (ix_list[k + 1], iy_list[k + 1]),
            (ix_list[k], iy_list[k]),
        ]
        sdraw.polygon(quad_front, fill=front_col)

        # Stepped arcane silk mid-band on the front face
        mx0 = round((fx_list[k] * 0.52) + (ix_list[k] * 0.48))
        my0 = round((fy_list[k] * 0.52) + (iy_list[k] * 0.48))
        mx1 = round((fx_list[k + 1] * 0.52) + (ix_list[k + 1] * 0.48))
        my1 = round((fy_list[k + 1] * 0.52) + (iy_list[k + 1] * 0.48))
        band_col = teal[5] if (faces_left and k <= 6) else (teal[4] if faces_left else teal[3] if k <= 5 else teal[2])
        sdraw.line([(mx0, my0), (mx1, my1)], fill=band_col, width=1)

    # Top planes (3/4 top-down accordion facets) of all 12 pleats
    for k in range(n_sectors):
        faces_left = (k % 2 == 0)
        if faces_left:
            top_col = teal[5] if k <= 6 else teal[4]
        else:
            top_col = teal[3] if k <= 5 else teal[2]

        quad_top = [
            (bx_list[k], by_list[k]),
            (bx_list[k + 1], by_list[k + 1]),
            (fx_list[k + 1], fy_list[k + 1]),
            (fx_list[k], fy_list[k]),
        ]
        sdraw.polygon(quad_top, fill=top_col)

    # Crisp fold creases and mountain knuckle highlights
    for j in range(1, n_sectors):
        is_valley = (j % 2 == 0)
        if is_valley:
            crease_top = teal[2] if j <= 6 else teal[1]
            crease_front = teal[1] if j <= 4 else teal[0]
            sdraw.line([(bx_list[j], by_list[j]), (fx_list[j], fy_list[j])], fill=crease_top, width=1)
            sdraw.line([(fx_list[j], fy_list[j]), (ix_list[j], iy_list[j])], fill=crease_front, width=1)
        else:
            knuckle_top = glass[6] if j <= 5 else teal[5]
            knuckle_front = teal[4] if j <= 5 else teal[3]
            sdraw.line([(bx_list[j], by_list[j]), (fx_list[j], fy_list[j])], fill=knuckle_top, width=1)
            sdraw.line([(fx_list[j], fy_list[j] + 1), (ix_list[j], iy_list[j])], fill=knuckle_front, width=1)

    # Front knuckle ridge separating 3/4 top plane from front silk face
    for k in range(n_sectors):
        ridge_col = glass[6] if (k % 2 == 0 and k <= 4) else (teal[5] if k % 2 == 0 else teal[3])
        sdraw.line([(fx_list[k], fy_list[k]), (fx_list[k + 1], fy_list[k + 1])], fill=ridge_col, width=1)

    # Subtle golden spell-rune dots on central mountain pleats
    for j in (3, 5, 7, 9):
        rx = round(fx_list[j] * 0.56 + ix_list[j] * 0.44)
        ry = round(fy_list[j] * 0.56 + iy_list[j] * 0.44)
        px(silk_layer, rx, ry, yellow[4] if j <= 5 else yellow[3])
        px(silk_layer, rx, ry + 1, yellow[2])

    # Apply strict material outline (teal[0]) to outer boundary of silk_layer
    silk_mask = [[silk_layer.getpixel((x, y))[3] > 0 for x in range(w)] for y in range(h)]
    for y in range(h):
        for x in range(w):
            if silk_mask[y][x]:
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < w and 0 <= ny < h) or not silk_mask[ny][nx]:
                        is_edge = True
                        break
                if is_edge:
                    px(silk_layer, x, y, teal[0])

    # Composite silk layer onto main canvas
    for y in range(h):
        for x in range(w):
            c = silk_layer.getpixel((x, y))
            if c[3] == 255:
                px(img, x, y, c)

    # Reinforce outer left & right darkwood guard rib tips below silk corners
    px(img, fx_list[0], fy_list[0] + 1, dwood[3])
    px(img, fx_list[0] - 1, fy_list[0] + 1, dwood[0])
    px(img, fx_list[12], fy_list[12] + 1, dwood[1])
    px(img, fx_list[12] + 1, fy_list[12] + 1, dwood[0])

    # 6. Front jaw of the slotted black foot (in front of fan slot base)
    # Row 24: top plane of front jaw with center cradle under the gold pivot
    hline(img, 12, 35, 24, kuro[0])
    hline(img, 13, 20, 24, kuro[4])
    hline(img, 21, 26, 24, kuro[2])
    hline(img, 27, 34, 24, kuro[3])

    # Row 25: top-front bevel edge catching top-left light
    hline(img, 12, 35, 25, kuro[0])
    hline(img, 13, 20, 25, kuro[5])
    hline(img, 21, 26, 25, kuro[3])
    hline(img, 27, 32, 25, kuro[4])
    hline(img, 33, 34, 25, kuro[3])

    # Rows 26..27: vertical front face of the lacquered black foot
    for y in (26, 27):
        hline(img, 12, 35, y, kuro[0])
        hline(img, 13, 22, y, kuro[2])
        hline(img, 23, 34, y, kuro[1])
    hline(img, 14, 17, 26, kuro[3])

    # Row 28..29: carved block legs on left & right with recessed underside arch
    hline(img, 12, 18, 28, kuro[0])
    hline(img, 13, 17, 28, kuro[2])
    hline(img, 19, 28, 28, kuro[0])
    hline(img, 29, 35, 28, kuro[0])
    hline(img, 30, 34, 28, kuro[1])

    hline(img, 12, 18, 29, kuro[0])
    hline(img, 29, 35, 29, kuro[0])

    # 7. Single gleaming gold pivot at the front (6x5 boss above the slot front)
    hline(img, 22, 25, 19, yellow[0])
    hline(img, 21, 26, 20, yellow[0])
    px(img, 22, 20, yellow[5])
    px(img, 23, 20, yellow[5])
    px(img, 24, 20, yellow[4])
    px(img, 25, 20, yellow[3])

    hline(img, 21, 26, 21, yellow[0])
    px(img, 22, 21, yellow[5])
    px(img, 23, 21, yellow[4])
    px(img, 24, 21, yellow[3])
    px(img, 25, 21, yellow[2])

    hline(img, 21, 26, 22, yellow[0])
    px(img, 22, 22, yellow[3])
    px(img, 23, 22, yellow[2])
    px(img, 24, 22, yellow[1])
    px(img, 25, 22, yellow[1])

    hline(img, 22, 25, 23, yellow[0])

    return img


def draw_spell_shell() -> Image.Image:
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    conc = PAL["concrete"]
    pave = PAL["pavement"]
    white = PAL["white"]
    stone = PAL["stone"]
    navy = PAL["navy"]
    blue = PAL["blue"]

    # Shorthand palette tokens for the 16x16 squat spiral lavender shell-stone
    S = ink[0]      # #1a1226 contact shadow
    s = pave[0]     # #2a2640 soft contact shadow edge
    O = ink[1]      # #2b203f dark violet stone outline
    o = conc[0]     # #3a3452 upper-left lit violet stone outline
    D = ink[2]      # #3d2f52 deep violet stone crease / shadow
    W = stone[1]    # #4a3a52 warm plum-stone lower shade
    M = conc[1]     # #544c68 mid-dark lavender stone
    L = white[0]    # #6e6a84 mid lavender stone
    l = white[1]    # #9490a4 light lavender stone
    H = white[2]    # #b4b0be bright lavender crown highlight

    r = white[3]    # #d0ccd4 pale crown ridge shadow
    R = white[4]    # #e4e0e2 pale crown ridge mid
    E = white[5]    # #f2eeea pale crown ridge bright
    G = white[6]    # #fcfaf4 pale crown ridge top-left glint

    b = navy[0]     # #0e1030 hollow deepest recess
    B = blue[0]     # #101a40 hollow dark blue
    u = blue[1]     # #1c3068 hollow mid-dark blue
    U = blue[2]     # #2c4c90 hollow mid blue
    c = blue[3]     # #4470b0 hollow inner spiral lip
    C = blue[4]     # #6c98cc hollow inner magic glint

    # 1. Contact shadow at base (y=13..14)
    hline(img, 4, 11, 14, S)
    px(img, 3, 14, s)
    px(img, 12, 14, s)
    px(img, 13, 13, S)
    px(img, 2, 13, s)

    # 2. Squat curved lavender stone silhouette & base shading
    hline(img, 4, 10, 1, o)
    px(img, 9, 1, O)
    px(img, 10, 1, O)

    hline(img, 2, 12, 2, O)
    px(img, 2, 2, o)
    px(img, 3, 2, o)

    hline(img, 1, 13, 3, O)
    px(img, 1, 3, o)
    hline(img, 1, 13, 4, O)
    px(img, 1, 4, o)

    for y in range(5, 11):
        hline(img, 0, 14, y, O)
    px(img, 0, 5, o)
    px(img, 0, 6, o)

    hline(img, 1, 14, 11, O)
    hline(img, 1, 13, 12, O)
    hline(img, 3, 12, 13, O)

    # 3. Crown top plane (y=2..6): coiled lavender spiral + pale ridge around crown
    # Back & side loop of pale ridge around the crown
    row2 = [R, E, E, E, R, R, r]
    for i, col in enumerate(row2):
        px(img, 4 + i, 2, col)

    row3 = [E, H, H, H, l, l, L, L, M, r, R]
    for i, col in enumerate(row3):
        px(img, 2 + i, 3, col)

    # Spiral suture coiling inward on top plane (y=4..5)
    row4 = [G, H, l, D, D, D, D, l, L, M, R]
    for i, col in enumerate(row4):
        px(img, 2 + i, 4, col)

    row5 = [R, E, l, D, H, H, D, l, L, M, r, r, D]
    for i, col in enumerate(row5):
        px(img, 1 + i, 5, col)

    # Front sculpted pale crown ridge overarching the body and hollow (y=6)
    row6 = [L, r, G, G, E, E, E, R, R, R, r, D, M]
    for i, col in enumerate(row6):
        px(img, 1 + i, 6, col)

    # 4. Squat front lavender coil (left wall, right lip, and sweeping base)
    # Row 7
    for i, col in enumerate([l, l, L, r, R]):
        px(img, 1 + i, 7, col)
    px(img, 12, 7, D)
    px(img, 13, 7, M)

    # Row 8
    for i, col in enumerate([l, l, L, M]):
        px(img, 1 + i, 8, col)
    px(img, 12, 8, D)
    px(img, 13, 8, W)

    # Row 9
    for i, col in enumerate([L, l, L, M]):
        px(img, 1 + i, 9, col)
    px(img, 12, 9, D)
    px(img, 13, 9, W)

    # Row 10
    for i, col in enumerate([M, L, L, D]):
        px(img, 1 + i, 10, col)
    px(img, 12, 10, D)
    px(img, 13, 10, W)

    # Row 11
    for i, col in enumerate([M, L, L, M, D]):
        px(img, 2 + i, 11, col)
    px(img, 11, 11, D)
    px(img, 12, 11, W)
    px(img, 13, 11, D)

    # Row 12 (squat stone tail curling across bottom under the hollow)
    for i, col in enumerate([D, M, L, L, L, M, D, D, W, W, D]):
        px(img, 2 + i, 12, col)

    # 5. Deep blue hollow facing forward (x=5..11, y=7..11)
    for i, col in enumerate([b, b, b, B, B, u]):
        px(img, 6 + i, 7, col)

    for i, col in enumerate([b, b, B, B, u, U, u]):
        px(img, 5 + i, 8, col)

    for i, col in enumerate([b, B, u, c, C, U, B]):
        px(img, 5 + i, 9, col)

    for i, col in enumerate([B, B, u, U, c, U, B]):
        px(img, 5 + i, 10, col)

    for i, col in enumerate([B, u, U, B]):
        px(img, 7 + i, 11, col)

    return img


def draw_rolling_starmap() -> Image.Image:
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    navy = PAL["navy"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow along floor (y=14)
    hline(img, 2, 45, 14, ink[0])
    px(img, 1, 14, pave[0])
    px(img, 46, 14, pave[0])
    px(img, 10, 14, pave[0])
    px(img, 37, 14, pave[0])

    # 2. Unrolled center midnight-blue floor chart (x=10..37, y=3..13)
    # Back edge outline (y=3) with slight upward tuck at roll edges
    hline(img, 10, 37, 3, navy[0])
    px(img, 10, 2, navy[0])
    px(img, 37, 2, navy[0])

    # Top plane of midnight-blue chart (y=4..11) shaded from top-left
    for y in range(4, 12):
        for x in range(10, 38):
            if x == 10 or x == 37:
                col = navy[0]
            elif x == 11 or x == 36:
                col = navy[1]
            elif x + y < 27:
                col = navy[3] if (x < 18 and y < 7) else navy[2]
            elif x + y < 38:
                col = navy[2]
            else:
                col = navy[1]
            px(img, x, y, col)

    # Subtle astrological chart margin ticks (y=4 and y=11)
    for x in range(13, 35, 2):
        px(img, x, 4, navy[3] if x % 4 != 1 else yellow[1])
        px(img, x, 11, navy[2] if x % 4 != 1 else yellow[1])

    # Background stars and faint constellation lines
    px(img, 13, 5, cwhite[4])
    px(img, 16, 5, navy[4])
    px(img, 15, 6, navy[3])
    px(img, 21, 5, blue[4])
    px(img, 34, 5, cwhite[3])
    px(img, 34, 10, blue[4])
    px(img, 24, 10, navy[5])
    px(img, 19, 10, yellow[3])

    # 3. Broad gold comet sweeping across the chart (x=12..34, y=4..10)
    # Upper & lower forked tail streamers (x=12..28)
    hline(img, 13, 16, 6, yellow[2])
    hline(img, 17, 21, 6, yellow[3])
    hline(img, 22, 28, 5, yellow[3])
    hline(img, 24, 28, 6, yellow[4])
    hline(img, 19, 23, 5, yellow[2])

    # Broad golden tail core (3-4 px tall)
    hline(img, 12, 14, 7, yellow[2])
    hline(img, 15, 19, 7, yellow[3])
    hline(img, 20, 28, 7, yellow[4])

    hline(img, 15, 18, 8, yellow[2])
    hline(img, 19, 24, 8, yellow[3])
    hline(img, 25, 28, 8, yellow[4])

    # Warm shaded lower tail plume
    hline(img, 13, 16, 9, orange[3])
    hline(img, 17, 22, 9, yellow[2])
    hline(img, 23, 27, 9, orange[3])
    hline(img, 14, 19, 10, yellow[1])
    hline(img, 20, 24, 10, yellow[1])

    # Radiant broad comet head / coma (x=28..34, y=4..9)
    px(img, 30, 4, yellow[3])
    hline(img, 28, 32, 5, yellow[3])
    hline(img, 29, 31, 5, yellow[4])

    hline(img, 28, 33, 6, yellow[4])
    px(img, 30, 6, yellow[5])
    px(img, 31, 6, yellow[5])

    hline(img, 28, 33, 7, yellow[4])
    px(img, 29, 7, yellow[5])
    px(img, 30, 7, yellow[5])
    px(img, 31, 7, yellow[5])
    px(img, 34, 7, yellow[3])

    hline(img, 28, 32, 8, yellow[3])
    px(img, 29, 8, yellow[4])
    px(img, 30, 8, yellow[4])
    px(img, 32, 8, orange[3])

    hline(img, 28, 31, 9, yellow[2])
    px(img, 30, 9, yellow[3])
    px(img, 30, 10, yellow[1])

    # Front cream parchment thickness edge of flat chart (y=12..13)
    hline(img, 10, 37, 12, cream[3])
    hline(img, 12, 24, 12, cream[4])
    hline(img, 14, 19, 12, cream[5])
    px(img, 10, 12, cream[1])
    px(img, 11, 12, cream[2])
    px(img, 36, 12, cream[2])
    px(img, 37, 12, cream[1])
    hline(img, 10, 37, 13, cream[0])

    # 4. Fat cylindrical rolls at left (x=1..9) and right (x=38..46) ends
    for rx0 in (1, 38):
        # Top curved midnight-blue roll barrel (y=1..6, 38% of roll height)
        hline(img, rx0 + 2, rx0 + 6, 1, navy[0])

        px(img, rx0 + 1, 2, navy[0])
        px(img, rx0 + 2, 2, navy[4])
        px(img, rx0 + 3, 2, navy[4])
        px(img, rx0 + 4, 2, navy[3])
        px(img, rx0 + 5, 2, navy[2])
        px(img, rx0 + 6, 2, navy[2])
        px(img, rx0 + 7, 2, navy[0])

        for y in (3, 4, 5, 6):
            px(img, rx0, y, navy[0])
            px(img, rx0 + 1, y, navy[3])
            px(img, rx0 + 2, y, navy[5] if y <= 4 else navy[4])
            px(img, rx0 + 3, y, navy[4] if y <= 4 else navy[3])
            px(img, rx0 + 4, y, navy[3])
            px(img, rx0 + 5, y, navy[2])
            px(img, rx0 + 6, y, navy[2] if y <= 4 else navy[1])
            px(img, rx0 + 7, y, navy[1])
            px(img, rx0 + 8, y, navy[0])

    # 5. Two cream spiral ends facing forward (9x8 disk at y=6..13 on each roll)
    # Continuous 1.5-turn spiral template:
    # '.'=keep barrel, 'N'=navy top rim, 'O'=cream[0] outline,
    # 'S'=cream[0] deep spiral groove, 's'=cream[1] soft spiral groove,
    # 'G'=lit cream, 'C'=bright cream, 'c'=mid cream, 'd'=shaded cream
    left_spiral = [
        "..NNNNN..",
        ".NGGGCcN.",
        "OGCsSSccO",
        "OGSCGGscO",
        "OCsCSsccO",
        "OcsccccdO",
        ".OcsSSdO.",
        "..OOOOO..",
    ]

    token_map_left = {
        "N": navy[0],
        "O": cream[0],
        "S": cream[0],
        "s": cream[1],
        "G": cream[6],
        "C": cream[5],
        "c": cream[4],
        "d": cream[2],
    }

    for v, row in enumerate(left_spiral):
        for u, ch in enumerate(row):
            if ch != ".":
                px(img, 1 + u, 6 + v, token_map_left[ch])

    # Right spiral end: horizontally mirrored coil path, shaded with top-left light
    for v, row in enumerate(left_spiral):
        for u, ch in enumerate(row):
            if ch == ".":
                continue
            um = 8 - u
            x = 38 + um
            y = 6 + v
            if ch == "N":
                col = navy[0]
            elif ch == "O":
                col = cream[0]
            elif ch in ("S", "s"):
                col = cream[0] if (ch == "S" or um >= 5) else cream[1]
            else:
                # Top-left lighting across the right cream spiral face
                light_score = um + v
                if light_score <= 4:
                    col = cream[6]
                elif light_score <= 6:
                    col = cream[5]
                elif light_score <= 8:
                    col = cream[4]
                elif light_score <= 10:
                    col = cream[3]
                else:
                    col = cream[2]
            px(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Output directory argument sys.argv[1] is required.")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-folding-spell-fan", (48, 32), draw_folding_spell_fan()),
        ("fa-spell-shell", (16, 16), draw_spell_shell()),
        ("fa-rolling-starmap", (48, 16), draw_rolling_starmap()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()