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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def paste_opaque(dst: Image.Image, src: Image.Image) -> None:
    w, h = src.size
    spx = src.load()
    dpx = dst.load()
    for y in range(h):
        for x in range(w):
            c = spx[x, y]
            if c[3] == 255:
                dpx[x, y] = c


def apply_inner_outline(layer: Image.Image, outline_color: tuple[int, int, int, int]) -> None:
    w, h = layer.size
    px = layer.load()
    border = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255:
                if (
                    x == 0
                    or x == w - 1
                    or y == 0
                    or y == h - 1
                    or px[x - 1, y][3] == 0
                    or px[x + 1, y][3] == 0
                    or px[x, y - 1][3] == 0
                    or px[x, y + 1][3] == 0
                ):
                    border.append((x, y))
    for x, y in border:
        px[x, y] = outline_color


def shade_strand_span(
    layer: Image.Image,
    x0: int,
    x1: int,
    y: int,
    ramp: list[tuple[int, int, int, int]],
    bright_bias: int = 0,
) -> None:
    if x1 < x0:
        return
    span = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        t = (x - x0) / span
        if t < 0.28:
            idx = min(len(ramp) - 1, 5 + bright_bias)
        elif t < 0.55:
            idx = min(len(ramp) - 1, 4 + bright_bias)
        elif t < 0.80:
            idx = max(1, 3 + bright_bias)
        else:
            idx = max(1, 2 + bright_bias)
        pset(layer, x, y, ramp[idx])


def draw_root_lectern() -> Image.Image:
    w, h = 32, 48
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cream = PAL["cream"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]
    shadow_dark = PAL["asphalt"][0]
    shadow_soft = PAL["asphalt"][1]

    # 1. Soft contact shadow beneath the flaring roots
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hline(shadow, 3, 13, 44, shadow_soft)
    hline(shadow, 18, 28, 44, shadow_soft)
    hline(shadow, 4, 27, 45, shadow_soft)
    hline(shadow, 6, 13, 46, shadow_soft)
    hline(shadow, 18, 25, 46, shadow_soft)
    hline(shadow, 5, 12, 45, shadow_dark)
    hline(shadow, 19, 26, 45, shadow_dark)
    hline(shadow, 4, 8, 43, shadow_dark)
    hline(shadow, 23, 27, 43, shadow_dark)
    paste_opaque(canvas, shadow)

    # 2. Back root strand (starts upper-right, bows right around open gap, crosses behind to front-left base)
    back_root = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    back_spans = {
        20: (15, 22),
        21: (16, 22),
        22: (17, 23),
        23: (18, 24),
        24: (19, 25),
        25: (20, 26),
        26: (21, 26),
        27: (21, 27),
        28: (21, 27),
        29: (21, 27),
        30: (21, 27),
        31: (21, 26),
        32: (20, 26),
        33: (19, 25),
        34: (18, 24),
        35: (16, 22),
        36: (14, 20),
        37: (12, 18),
        38: (10, 16),
        39: (8, 15),
        40: (6, 14),
        41: (4, 13),
        42: (3, 13),
        43: (4, 13),
        44: (5, 12),
        45: (6, 11),
    }
    for y, (x0, x1) in back_spans.items():
        bias = -1 if 35 <= y <= 39 else 0
        shade_strand_span(back_root, x0, x1, y, cream, bright_bias=bias)
    # Side root spur on outer left foot
    hline(back_root, 3, 7, 41, cream[4])
    hline(back_root, 2, 6, 42, cream[4])
    hline(back_root, 3, 6, 43, cream[3])
    apply_inner_outline(back_root, cream[0])
    # Bark twist striations on back root
    pset(back_root, 23, 25, cream[5])
    pset(back_root, 23, 26, cream[5])
    pset(back_root, 24, 28, cream[2])
    pset(back_root, 24, 29, cream[2])
    pset(back_root, 23, 31, cream[2])
    pset(back_root, 8, 42, cream[5])
    pset(back_root, 7, 43, cream[5])
    pset(back_root, 10, 43, cream[2])
    paste_opaque(canvas, back_root)

    # 3. Front root strand (starts upper-left, bows left around open gap, crosses IN FRONT to front-right base)
    front_root = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    front_spans = {
        20: (9, 16),
        21: (9, 15),
        22: (8, 14),
        23: (7, 13),
        24: (6, 12),
        25: (5, 11),
        26: (5, 10),
        27: (4, 10),
        28: (4, 10),
        29: (4, 10),
        30: (4, 10),
        31: (5, 10),
        32: (5, 11),
        33: (6, 12),
        34: (7, 13),
        35: (9, 15),
        36: (11, 17),
        37: (13, 19),
        38: (15, 21),
        39: (16, 23),
        40: (17, 25),
        41: (18, 27),
        42: (18, 28),
        43: (18, 27),
        44: (19, 26),
        45: (20, 25),
    }
    for y, (x0, x1) in front_spans.items():
        shade_strand_span(front_root, x0, x1, y, cream, bright_bias=0)
    # Side root spur on outer right foot
    hline(front_root, 24, 28, 41, cream[4])
    hline(front_root, 25, 29, 42, cream[3])
    hline(front_root, 25, 28, 43, cream[2])
    apply_inner_outline(front_root, cream[0])
    # Sculpted top-left highlights and organic bark lines along the twisting front root
    for y in range(25, 32):
        pset(front_root, 6, y, cream[6])
    pset(front_root, 7, 23, cream[5])
    pset(front_root, 8, 33, cream[6])
    pset(front_root, 10, 35, cream[6])
    pset(front_root, 12, 36, cream[6])
    pset(front_root, 14, 37, cream[5])
    pset(front_root, 16, 38, cream[5])
    pset(front_root, 18, 40, cream[5])
    pset(front_root, 20, 42, cream[5])
    pset(front_root, 21, 43, cream[5])
    pset(front_root, 24, 43, cream[2])
    pset(front_root, 23, 44, cream[1])
    paste_opaque(canvas, front_root)

    # Calyx collar where both pale roots spread into the underside of the reading top
    collar = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hline(collar, 8, 23, 19, cream[3])
    hline(collar, 9, 22, 20, cream[3])
    hline(collar, 10, 21, 21, cream[2])
    hline(collar, 11, 14, 22, cream[2])
    hline(collar, 17, 20, 22, cream[1])
    apply_inner_outline(collar, cream[0])
    hline(collar, 10, 15, 20, cream[4])
    hline(collar, 16, 21, 20, cream[2])
    paste_opaque(canvas, collar)

    # 4. Tilted leaf-shaped reading top (approx 40% of sprite height: y = 2..20)
    leaf_top = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    leaf_spans = {
        2: (15, 16),
        3: (13, 18),
        4: (10, 21),
        5: (8, 23),
        6: (6, 25),
        7: (5, 26),
        8: (3, 28),
        9: (3, 28),
        10: (4, 27),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (4, 27),
        15: (4, 27),
        16: (5, 26),
        17: (5, 26),
        18: (6, 25),
        19: (7, 24),
        20: (9, 22),
    }
    for y, (x0, x1) in leaf_spans.items():
        for x in range(x0, x1 + 1):
            # Top-left lighting across the tilted leaf surface
            diag = (x - 4) * 0.6 + (y - 2) * 0.8
            if diag < 8.5:
                c = cream[5]
            elif diag < 15.5:
                c = cream[4]
            else:
                c = cream[3]
            pset(leaf_top, x, y, c)

    apply_inner_outline(leaf_top, cream[0])

    # Crisp top-left leaf rim highlight
    for x, y in [(14, 3), (11, 4), (12, 4), (9, 5), (7, 6), (6, 7), (4, 8), (4, 9), (5, 10), (4, 11), (4, 12)]:
        pset(leaf_top, x, y, cream[6])

    # Carved elven leaf midrib and branching veins on the exposed pale wood reading surface
    vline(leaf_top, 15, 3, 6, cream[3])
    vline(leaf_top, 16, 3, 6, cream[5])
    for vx, vy in [(7, 8), (6, 9), (5, 10), (7, 12), (6, 13), (5, 14), (7, 15), (6, 16)]:
        pset(leaf_top, vx, vy, cream[3])
        pset(leaf_top, vx + 1, vy, cream[5])
    for vx, vy in [(24, 8), (25, 9), (26, 10), (24, 12), (25, 13), (26, 14), (24, 15), (25, 16)]:
        pset(leaf_top, vx, vy, cream[2])
        pset(leaf_top, vx - 1, vy, cream[4])

    # Raised front book-stop lip along the lower curve of the leaf reading top (y = 17..19)
    hline(leaf_top, 6, 25, 17, cream[2])  # Recessed shadow groove behind lip
    hline(leaf_top, 6, 14, 18, cream[6])  # Top-left lit ridge of lip
    hline(leaf_top, 15, 22, 18, cream[5])
    hline(leaf_top, 23, 25, 18, cream[4])
    pset(leaf_top, 6, 17, cream[6])
    pset(leaf_top, 25, 17, cream[4])
    pset(leaf_top, 5, 17, cream[0])
    pset(leaf_top, 26, 17, cream[0])
    pset(leaf_top, 6, 18, cream[0])
    pset(leaf_top, 25, 18, cream[0])
    # Front thickness of the lip at y = 19
    hline(leaf_top, 8, 13, 19, cream[3])
    hline(leaf_top, 14, 19, 19, cream[2])
    hline(leaf_top, 20, 23, 19, cream[1])
    pset(leaf_top, 7, 19, cream[0])
    pset(leaf_top, 24, 19, cream[0])

    paste_opaque(canvas, leaf_top)

    # 5. Dark green book resting on the tilted leaf surface against its lip
    book = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw_b = ImageDraw.Draw(book)
    # Book block footprint (x = 9..22, y = 6..17) resting right against the lip at y = 18
    draw_b.rectangle([9, 6, 22, 17], fill=foliage[2])
    apply_inner_outline(book, foliage[0])

    # Left spine ridge (x = 10..11)
    vline(book, 10, 7, 15, foliage[3])
    pset(book, 10, 7, foliage[4])
    pset(book, 10, 10, foliage[4])
    pset(book, 10, 13, foliage[4])
    vline(book, 11, 7, 15, foliage[1])

    # Dark green front cover planes (x = 12..20, y = 7..15)
    for y in range(7, 16):
        for x in range(12, 21):
            if x + y < 23:
                pset(book, x, y, foliage[3])
            elif x + y < 29:
                pset(book, x, y, foliage[2])
            else:
                pset(book, x, y, foliage[1])
    hline(book, 12, 17, 7, foliage[4])
    vline(book, 12, 7, 11, foliage[4])

    # Small gold leaf clasp/emblem on the dark green book cover
    pset(book, 16, 10, yellow[4])
    pset(book, 15, 11, yellow[4])
    pset(book, 16, 11, yellow[3])
    pset(book, 17, 11, yellow[2])
    pset(book, 16, 12, yellow[2])
    pset(book, 20, 11, yellow[3])
    pset(book, 21, 11, yellow[1])

    # 3D page-block thickness visible at bottom (y = 16) and right fore-edge (x = 21) resting on the lip
    hline(book, 10, 16, 16, cream[5])
    hline(book, 17, 21, 16, cream[4])
    vline(book, 21, 8, 15, cream[3])
    pset(book, 21, 7, foliage[0])
    hline(book, 9, 22, 17, foliage[0])

    paste_opaque(canvas, book)
    return canvas


def draw_split_log(
    canvas: Image.Image,
    top_poly: list[tuple[int, int]],
    face_poly: list[tuple[int, int]],
    pith: tuple[int, int],
    bark_side: str,
) -> None:
    w, h = canvas.size
    cream = PAL["cream"]
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    if top_poly:
        d.polygon(top_poly, fill=cream[5])
    d.polygon(face_poly, fill=cream[4])
    apply_inner_outline(layer, cream[0])

    # Shade receding 3/4 split top plane brighter than forward-facing cut end
    px = layer.load()
    face_Layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(face_Layer).polygon(face_poly, fill=cream[4])
    fpx = face_Layer.load()

    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255 and px[x, y] != cream[0]:
                if fpx[x, y][3] == 0:
                    # Receding top plane of split log
                    if bark_side == "left" and (x - 1 >= 0 and px[x - 1, y] == cream[0]):
                        px[x, y] = cream[3]
                    elif bark_side == "right" and (x + 1 < w and px[x + 1, y] == cream[0]):
                        px[x, y] = cream[2]
                    elif (x + y) % 5 == 0:
                        px[x, y] = cream[4]
                    elif x < 15:
                        px[x, y] = cream[6] if (x + y) % 3 == 0 else cream[5]
                    else:
                        px[x, y] = cream[5] if x < 19 else cream[4]
                else:
                    # Forward-facing cut end
                    dx = x - pith[0]
                    dy = y - pith[1]
                    dist = math.hypot(dx, dy)
                    if dist < 0.7:
                        px[x, y] = cream[1]
                    elif 1.7 <= dist <= 2.35:
                        px[x, y] = cream[2]
                    elif dx + dy < -1:
                        px[x, y] = cream[5]
                    elif dx + dy > 2:
                        px[x, y] = cream[3]
                    else:
                        px[x, y] = cream[4]

    # Crisp highlight bevel along the top-front cut edge where top plane meets cut face
    min_fy = min(pt[1] for pt in face_poly)
    for x in range(w):
        if fpx[x, min_fy][3] == 255 and px[x, min_fy] != cream[0]:
            px[x, min_fy] = cream[6] if x < 16 else cream[5]

    paste_opaque(canvas, layer)


def draw_firewood_cradle() -> Image.Image:
    w, h = 32, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cream = PAL["cream"]
    shadow_dark = PAL["asphalt"][0]
    shadow_soft = PAL["asphalt"][1]

    # 1. Soft contact shadow beneath the curved chestnut cradle base and feet
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hline(shadow, 4, 27, 28, shadow_soft)
    hline(shadow, 5, 11, 29, shadow_soft)
    hline(shadow, 20, 26, 29, shadow_soft)
    hline(shadow, 5, 10, 28, shadow_dark)
    hline(shadow, 12, 19, 27, shadow_dark)
    hline(shadow, 21, 26, 28, shadow_dark)
    paste_opaque(canvas, shadow)

    # 2. Back / receding 3/4 upper portions of the two curved chestnut-brown sides
    back_cradle = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    db = ImageDraw.Draw(back_cradle)
    # Left receding curved side wall (x = 3..11, y = 4..14)
    db.polygon([(4, 5), (7, 4), (12, 7), (12, 14), (3, 14), (3, 8)], fill=wood[3])
    # Right receding curved side wall (x = 20..28, y = 4..14)
    db.polygon([(24, 4), (27, 5), (28, 8), (28, 14), (19, 14), (19, 7)], fill=wood[4])
    # Back V-bridge behind logs
    db.polygon([(11, 6), (15, 9), (16, 9), (20, 6), (20, 12), (11, 12)], fill=wood[2])
    apply_inner_outline(back_cradle, wood[0])

    # Highlight 3/4 top rims of the receding curved sides
    pset(back_cradle, 5, 5, wood[6])
    pset(back_cradle, 6, 5, wood[6])
    pset(back_cradle, 7, 5, wood[5])
    pset(back_cradle, 4, 6, wood[5])
    pset(back_cradle, 4, 7, wood[5])
    pset(back_cradle, 24, 5, wood[5])
    pset(back_cradle, 25, 5, wood[5])
    pset(back_cradle, 26, 6, wood[4])
    # Inner concave wall shading
    for y in range(7, 13):
        hline(back_cradle, 6, 10, y, wood[2])
        hline(back_cradle, 21, 25, y, wood[4] if y < 10 else wood[3])
    paste_opaque(canvas, back_cradle)

    # 3. Three pale split logs cradled between the curved sides, cut ends facing forward in the V-notch
    # Log A: Bottom-center split wedge log nestled deep in the V-notch apex (projects 2px forward)
    draw_split_log(
        canvas,
        top_poly=[(11, 15), (20, 15), (20, 17), (11, 17)],
        face_poly=[(11, 17), (20, 17), (19, 21), (16, 24), (15, 24), (12, 21)],
        pith=(15, 20),
        bark_side="bottom",
    )

    # Log B: Upper-left pale split log (receding 3/4 split top y=4..10 + forward cut end y=10..16)
    draw_split_log(
        canvas,
        top_poly=[(9, 4), (15, 4), (15, 10), (7, 10), (7, 7)],
        face_poly=[(7, 10), (15, 10), (15, 16), (10, 16), (7, 13)],
        pith=(11, 13),
        bark_side="left",
    )
    # Explicit radial split crack line on left log cut end
    pset(canvas, 12, 12, cream[2])
    pset(canvas, 13, 11, cream[2])

    # Log C: Upper-right pale split log (receding 3/4 split top y=4..10 + forward cut end y=10..16)
    draw_split_log(
        canvas,
        top_poly=[(16, 4), (22, 4), (24, 7), (24, 10), (16, 10)],
        face_poly=[(16, 10), (24, 10), (24, 13), (21, 16), (16, 16)],
        pith=(20, 13),
        bark_side="right",
    )
    pset(canvas, 19, 12, cream[2])
    pset(canvas, 18, 11, cream[2])

    # 4. Front curved chestnut-brown sides forming a deep V-shaped notch (y = 10..24)
    front_sides = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Left curved side sweeps from outer left curve down to bottom base, inner edge = left diagonal of V
    left_outer = {
        9: 3,
        10: 2,
        11: 2,
        12: 2,
        13: 2,
        14: 2,
        15: 2,
        16: 2,
        17: 2,
        18: 3,
        19: 3,
        20: 4,
        21: 4,
        22: 5,
        23: 5,
        24: 6,
    }
    left_inner = {
        9: 5,
        10: 6,
        11: 7,
        12: 7,
        13: 8,
        14: 8,
        15: 9,
        16: 10,
        17: 10,
        18: 11,
        19: 11,
        20: 12,
        21: 12,
        22: 13,
        23: 14,
        24: 15,
    }
    for y in range(9, 25):
        lx0, lx1 = left_outer[y], left_inner[y]
        hline(front_sides, lx0, lx1, y, wood[4])
        rx0, rx1 = 31 - lx1, 31 - lx0
        hline(front_sides, rx0, rx1, y, wood[3])

    # Interlocking curved chestnut base and arched feet beneath the V-notch (y = 25..28)
    hline(front_sides, 5, 26, 25, wood[3])
    hline(front_sides, 4, 27, 26, wood[3])
    hline(front_sides, 4, 11, 27, wood[2])
    hline(front_sides, 20, 27, 27, wood[2])
    hline(front_sides, 5, 9, 28, wood[2])
    hline(front_sides, 22, 26, 28, wood[1])

    apply_inner_outline(front_sides, wood[0])

    # Volume shading, curved wood grain & top-left lighting on the two curved chestnut sides
    fpx = front_sides.load()
    for y in range(10, 28):
        for x in range(2, 30):
            if fpx[x, y][3] == 255 and fpx[x, y] != wood[0]:
                if x <= 15:
                    # Left curved side: bright top-left crescent rim, rich chestnut lower body
                    if y <= 14 and x <= 5:
                        fpx[x, y] = wood[6] if (x == 3 and y <= 13) else wood[5]
                    elif x <= left_outer.get(y, 4) + 2 and y <= 21:
                        fpx[x, y] = wood[5]
                    elif y >= 25:
                        fpx[x, y] = wood[3] if x < 10 else wood[2]
                    else:
                        fpx[x, y] = wood[4] if (x + y) % 4 != 0 else wood[3]
                else:
                    # Right curved side: inner V-slope catches top-left light, outer right shaded deeper
                    r_in = 31 - left_inner.get(y, 15)
                    if y <= 23 and x == r_in + 1:
                        fpx[x, y] = wood[5]
                    elif y <= 13 and x <= 27:
                        fpx[x, y] = wood[4]
                    elif x >= 26 or y >= 25:
                        fpx[x, y] = wood[1] if (x >= 27 or y >= 27) else wood[2]
                    else:
                        fpx[x, y] = wood[3] if (x + y) % 4 != 0 else wood[2]

    # Join seam where the two curved chestnut sides interlock below the deep V-notch
    pset(front_sides, 15, 25, wood[1])
    pset(front_sides, 16, 26, wood[0])

    paste_opaque(canvas, front_sides)
    return canvas


def draw_pedal_harpstool() -> Image.Image:
    w, h = 32, 32
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cream = PAL["cream"]
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    shadow_dark = PAL["asphalt"][0]
    shadow_soft = PAL["asphalt"][1]

    # 1. Soft contact shadow beneath the curled feet and low birch stool frame
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hline(shadow, 7, 24, 25, shadow_soft)
    hline(shadow, 3, 12, 28, shadow_soft)
    hline(shadow, 19, 28, 28, shadow_soft)
    hline(shadow, 3, 11, 29, shadow_soft)
    hline(shadow, 20, 28, 29, shadow_soft)
    hline(shadow, 4, 10, 29, shadow_dark)
    hline(shadow, 21, 27, 29, shadow_dark)
    hline(shadow, 4, 9, 30, shadow_soft)
    hline(shadow, 22, 27, 30, shadow_soft)
    paste_opaque(canvas, shadow)

    # 2. Low birch frame (apron, back support shadows, left & right carved side legs)
    frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    df = ImageDraw.Draw(frame)
    # Sculpted birch apron directly beneath the saddle seat (y = 14..18)
    df.rectangle([6, 14, 25, 17], fill=cream[4])
    hline(frame, 6, 11, 18, cream[3])
    hline(frame, 20, 25, 18, cream[3])
    # Left and right birch legs descending behind the footrest (y = 15..23)
    df.rectangle([6, 15, 10, 23], fill=cream[4])
    df.rectangle([21, 15, 25, 23], fill=cream[3])
    # Subtle rear leg/stretcher depth visible under the arched apron
    df.rectangle([10, 18, 12, 20], fill=cream[2])
    df.rectangle([19, 18, 21, 20], fill=cream[1])
    apply_inner_outline(frame, cream[0])

    # Birch wood volume & characteristic dark horizontal birch-bark lenticel flecks
    for y in range(15, 23):
        pset(frame, 7, y, cream[5])
        pset(frame, 8, y, cream[4])
        pset(frame, 9, y, cream[3])
        pset(frame, 22, y, cream[4])
        pset(frame, 23, y, cream[3])
        pset(frame, 24, y, cream[2])
    hline(frame, 11, 15, 15, cream[4])
    hline(frame, 16, 20, 15, cream[3])
    hline(frame, 11, 15, 16, cream[3])
    hline(frame, 16, 20, 16, cream[2])
    # Birch lenticel dashes
    pset(frame, 8, 17, cream[1])
    pset(frame, 9, 17, cream[1])
    pset(frame, 14, 16, cream[1])
    pset(frame, 23, 18, cream[1])
    pset(frame, 24, 18, cream[1])
    paste_opaque(canvas, frame)

    # 3. Two curled birch feet projecting forward beneath the broad brass footrest (y = 22..29)
    feet = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Left forward-projecting runner & curled volute scroll foot (x = 2..10, y = 23..29)
    left_foot_spans = {
        23: (6, 10),
        24: (3, 10),
        25: (2, 10),
        26: (2, 10),
        27: (2, 9),
        28: (3, 9),
        29: (4, 8),
    }
    for y, (x0, x1) in left_foot_spans.items():
        hline(feet, x0, x1, y, cream[4])
        # Right mirrored curled foot (x = 21..29, y = 23..29)
        hline(feet, 31 - x1, 31 - x0, y, cream[3])

    apply_inner_outline(feet, cream[0])

    # Shade & carve the curled spiral volute toes so both curls read unmistakably at 1x
    # Left curled foot highlights, shadow & inner scroll spiral eye
    hline(feet, 4, 6, 24, cream[0])
    pset(feet, 7, 24, cream[5])
    pset(feet, 8, 24, cream[4])
    pset(feet, 9, 24, cream[3])
    pset(feet, 3, 25, cream[6])
    pset(feet, 4, 25, cream[6])
    pset(feet, 5, 25, cream[5])
    pset(feet, 6, 25, cream[2])  # Notch tuck behind scroll head
    pset(feet, 7, 25, cream[5])
    pset(feet, 8, 25, cream[4])
    pset(feet, 9, 25, cream[3])
    pset(feet, 3, 26, cream[5])
    pset(feet, 4, 26, cream[4])
    pset(feet, 5, 26, cream[0])  # Inner curl spiral eye
    pset(feet, 6, 26, cream[1])
    pset(feet, 7, 26, cream[5])
    pset(feet, 8, 26, cream[4])
    pset(feet, 9, 26, cream[2])
    pset(feet, 3, 27, cream[4])
    pset(feet, 4, 27, cream[3])
    pset(feet, 5, 27, cream[1])
    pset(feet, 6, 27, cream[4])
    pset(feet, 7, 27, cream[4])
    pset(feet, 8, 27, cream[3])
    hline(feet, 4, 7, 28, cream[3])
    pset(feet, 8, 28, cream[2])

    # Right curled foot highlights, shadow & inner scroll spiral eye
    hline(feet, 25, 27, 24, cream[0])
    pset(feet, 22, 24, cream[4])
    pset(feet, 23, 24, cream[4])
    pset(feet, 24, 24, cream[3])
    pset(feet, 22, 25, cream[4])
    pset(feet, 23, 25, cream[4])
    pset(feet, 24, 25, cream[3])
    pset(feet, 25, 25, cream[2])  # Notch tuck behind scroll head
    pset(feet, 26, 25, cream[5])
    pset(feet, 27, 25, cream[5])
    pset(feet, 28, 25, cream[4])
    pset(feet, 22, 26, cream[4])
    pset(feet, 23, 26, cream[3])
    pset(feet, 24, 26, cream[2])
    pset(feet, 25, 26, cream[1])
    pset(feet, 26, 26, cream[0])  # Inner curl spiral eye
    pset(feet, 27, 26, cream[4])
    pset(feet, 28, 26, cream[3])
    pset(feet, 23, 27, cream[3])
    pset(feet, 24, 27, cream[3])
    pset(feet, 25, 27, cream[2])
    pset(feet, 26, 27, cream[1])
    pset(feet, 27, 27, cream[3])
    pset(feet, 28, 27, cream[2])
    hline(feet, 23, 26, 28, cream[2])
    pset(feet, 27, 28, cream[1])

    paste_opaque(canvas, feet)

    # 4. Broad brass footrest mounted across the front above the projecting curled feet (y = 19..23)
    footrest = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hline(footrest, 5, 26, 19, yellow[3])
    hline(footrest, 4, 27, 20, yellow[4])
    hline(footrest, 4, 27, 21, yellow[3])
    hline(footrest, 4, 27, 22, yellow[2])
    hline(footrest, 5, 26, 23, yellow[1])
    apply_inner_outline(footrest, yellow[0])

    # 3/4 top metallic brass tread plane (y = 20..21) & front bevel (y = 22)
    hline(footrest, 6, 13, 20, yellow[5])
    hline(footrest, 14, 21, 20, yellow[4])
    hline(footrest, 22, 25, 20, yellow[3])
    for x in range(5, 27):
        if x in (8, 11, 14, 17, 20, 23):
            pset(footrest, x, 21, yellow[2])  # Grooved pedal-rest tread lines
        elif x < 16:
            pset(footrest, x, 21, yellow[4])
        else:
            pset(footrest, x, 21, yellow[3])
    hline(footrest, 5, 13, 22, yellow[2])
    hline(footrest, 14, 26, 22, yellow[1])
    pset(footrest, 5, 20, yellow[4])
    pset(footrest, 26, 20, yellow[2])

    paste_opaque(canvas, footrest)

    # 5. Plum saddle seat in 3/4 top-down view (~40% of stool height: y = 5..15)
    seat = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Dipped concave saddle back (y = 5 raised left/right bolsters, y = 6 dipped center)
    hline(seat, 7, 11, 5, pink[3])
    hline(seat, 20, 24, 5, pink[3])
    hline(seat, 6, 25, 6, pink[2])
    for y in range(7, 13):
        hline(seat, 5, 26, y, pink[2])
    hline(seat, 5, 26, 13, pink[2])
    # Sculpted double-scooped ergonomic saddle front with central pommel (y = 14..15)
    hline(seat, 6, 25, 14, pink[1])
    hline(seat, 6, 9, 15, pink[1])
    hline(seat, 14, 17, 15, pink[1])
    hline(seat, 22, 25, 15, pink[1])

    apply_inner_outline(seat, pink[0])

    # 3D concave saddle shading: lit left bolster -> shaded bowl dip -> rising right slope -> lit right bolster
    spx = seat.load()
    for y in range(6, 14):
        for x in range(6, 26):
            if spx[x, y][3] == 255 and spx[x, y] != pink[0]:
                if y == 13:
                    # Front upholstered welt / thickness
                    spx[x, y] = pink[2] if x < 12 else pink[1]
                elif x <= 10:
                    # Raised left saddle bolster catching top-left light
                    spx[x, y] = pink[4] if (x in (7, 8) and y in (6, 7)) else pink[3]
                elif x <= 14:
                    # Inner downward slope into the concave saddle center
                    spx[x, y] = pink[1] if y <= 11 else pink[2]
                elif x <= 19:
                    # Concave center seat trough rising right, plus subtle central pommel catchlight
                    if x in (15, 16) and y in (11, 12):
                        spx[x, y] = pink[3]
                    else:
                        spx[x, y] = pink[2]
                elif x <= 23:
                    # Raised right bolster crest catching top-left light
                    spx[x, y] = pink[3] if y <= 10 else pink[2]
                else:
                    # Far right curved bolster slope in shade
                    spx[x, y] = pink[1]

    # Front pommel & bolster skirt details at y = 14
    for x in (7, 8):
        pset(seat, x, 14, pink[2])
    for x in (15, 16):
        pset(seat, x, 14, pink[2])
    for x in (23, 24):
        pset(seat, x, 14, pink[1])

    paste_opaque(canvas, seat)
    return canvas


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Output directory must be passed as sys.argv[1]")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    specs = [
        ("fa-elven-root-lectern", (32, 48), draw_root_lectern),
        ("fa-elven-chestnut-firewood-cradle", (32, 32), draw_firewood_cradle),
        ("fa-elven-birch-pedal-harpstool", (32, 32), draw_pedal_harpstool),
    ]

    for sprite_id, size, fn in specs:
        sprite = fn()
        validate_sprite(sprite, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()