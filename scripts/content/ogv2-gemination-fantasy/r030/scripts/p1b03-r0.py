import os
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for shades in C.values() for (r, g, b, _) in shades}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if not (0 <= x < img.width and 0 <= y < img.height):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")
    img.putpixel((x, y), color)


def hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def draw_spiral_orange_peel() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    O = C["orange"]
    Y = C["yellow"]
    CR = C["cream"]
    W = C["white"]
    P = C["pavement"]

    # 1. Soft opaque contact shadow under peeled fruit and two rind turns
    hline(draw, 3, 11, 14, P[0])
    px(img, 2, 14, P[1])
    px(img, 12, 14, P[1])
    px(img, 2, 13, P[1])
    px(img, 12, 13, P[1])

    hline(draw, 13, 19, 13, P[0])
    hline(draw, 14, 19, 14, P[1])

    hline(draw, 21, 28, 14, P[0])
    px(img, 20, 14, P[1])
    px(img, 29, 14, P[1])
    hline(draw, 23, 27, 15, P[1])

    # 2. Turn 1 back arc (inner pith facing forward into coil 1)
    hline(draw, 15, 19, 2, O[0])
    px(img, 13, 3, O[0])
    px(img, 14, 3, O[0])
    hline(draw, 15, 19, 3, O[4])
    px(img, 20, 3, O[0])
    px(img, 21, 3, O[0])

    px(img, 12, 4, O[0])
    px(img, 13, 4, O[4])
    px(img, 14, 4, O[5])
    hline(draw, 15, 19, 4, CR[5])
    px(img, 20, 4, O[3])
    px(img, 21, 4, O[2])
    px(img, 22, 4, O[0])

    px(img, 12, 5, O[0])
    px(img, 13, 5, CR[5])
    px(img, 14, 5, W[5])
    hline(draw, 15, 19, 5, CR[4])
    px(img, 20, 5, CR[3])
    px(img, 21, 5, O[2])
    px(img, 22, 5, O[0])

    px(img, 12, 6, O[0])
    px(img, 13, 6, CR[4])
    px(img, 14, 6, CR[3])
    hline(draw, 15, 19, 6, O[0])
    px(img, 20, 6, CR[3])
    px(img, 21, 6, O[2])
    px(img, 22, 6, O[0])

    hline(draw, 14, 18, 7, P[0])

    # 3. Turn 2 back and outer right arc
    hline(draw, 23, 27, 3, O[0])
    px(img, 21, 4, O[0])
    px(img, 22, 4, O[0])
    hline(draw, 23, 26, 4, O[4])
    px(img, 27, 4, O[3])
    px(img, 28, 4, O[0])

    px(img, 20, 5, O[3])
    px(img, 21, 5, O[4])
    px(img, 22, 5, O[4])
    hline(draw, 23, 26, 5, CR[5])
    px(img, 27, 5, CR[4])
    px(img, 28, 5, O[3])
    px(img, 29, 5, O[0])

    px(img, 20, 6, O[4])
    px(img, 21, 6, CR[5])
    px(img, 22, 6, W[5])
    hline(draw, 23, 26, 6, CR[4])
    px(img, 27, 6, CR[3])
    px(img, 28, 6, O[3])
    px(img, 29, 6, O[2])
    px(img, 30, 6, O[0])

    px(img, 20, 7, O[3])
    px(img, 21, 7, CR[4])
    hline(draw, 22, 26, 7, O[0])
    px(img, 27, 7, CR[3])
    px(img, 28, 7, O[2])
    px(img, 29, 7, O[1])
    px(img, 30, 7, O[0])

    # 4. Turn 1 front wall (thick dimpled orange rind sweeping into Turn 2)
    px(img, 19, 7, CR[5])
    px(img, 20, 7, O[4])

    px(img, 13, 8, CR[5])
    hline(draw, 14, 18, 8, W[5])
    px(img, 19, 8, O[5])
    px(img, 20, 8, O[3])

    row9 = [O[5], O[5], O[4], O[5], O[4], O[4], O[3], O[2]]
    for i, col in enumerate(row9):
        px(img, 13 + i, 9, col)

    row10 = [O[4], O[4], O[3], O[4], O[4], O[3], O[3], O[2], O[0]]
    for i, col in enumerate(row10):
        px(img, 12 + i, 10, col)

    row11 = [O[3], O[2], O[3], O[2], O[3], O[2], O[2], O[1], O[0]]
    for i, col in enumerate(row11):
        px(img, 12 + i, 11, col)

    hline(draw, 12, 19, 12, O[0])

    # 5. Turn 2 lifted front end with white pith facing forward
    px(img, 21, 7, O[0])
    hline(draw, 22, 24, 7, W[0])

    px(img, 21, 8, O[0])
    px(img, 22, 8, O[5])
    px(img, 23, 8, W[6])
    px(img, 24, 8, W[6])
    hline(draw, 25, 27, 8, W[0])
    px(img, 28, 8, CR[4])
    px(img, 29, 8, O[3])
    px(img, 30, 8, O[0])

    px(img, 21, 9, O[0])
    px(img, 22, 9, O[5])
    px(img, 23, 9, W[6])
    px(img, 24, 9, W[5])
    px(img, 25, 9, CR[5])
    px(img, 26, 9, W[6])
    px(img, 27, 9, W[4])
    px(img, 28, 9, CR[4])
    px(img, 29, 9, O[2])
    px(img, 30, 9, O[0])

    px(img, 21, 10, O[0])
    px(img, 22, 10, O[4])
    px(img, 23, 10, W[5])
    px(img, 24, 10, CR[5])
    px(img, 25, 10, W[5])
    px(img, 26, 10, CR[4])
    px(img, 27, 10, W[4])
    px(img, 28, 10, CR[3])
    px(img, 29, 10, O[2])
    px(img, 30, 10, O[0])

    px(img, 21, 11, O[0])
    px(img, 22, 11, O[3])
    px(img, 23, 11, W[5])
    px(img, 24, 11, W[4])
    px(img, 25, 11, CR[4])
    px(img, 26, 11, W[3])
    px(img, 27, 11, CR[3])
    px(img, 28, 11, O[2])
    px(img, 29, 11, O[1])
    px(img, 30, 11, O[0])

    px(img, 22, 12, O[0])
    px(img, 23, 12, O[4])
    px(img, 24, 12, O[3])
    px(img, 25, 12, O[3])
    px(img, 26, 12, O[2])
    px(img, 27, 12, O[2])
    px(img, 28, 12, O[1])
    px(img, 29, 12, O[0])

    hline(draw, 23, 28, 13, O[0])

    # 6. Pale peeled fruit on left (3/4 top navel + pale flesh segments + pith membranes)
    fruit_rows = {
        1: (5, [Y[0], Y[0], Y[0], Y[0], Y[0]]),
        2: (3, [Y[0], Y[0], CR[6], Y[5], CR[6], Y[5], Y[4], Y[0], Y[0]]),
        3: (2, [Y[0], Y[5], CR[6], Y[5], W[6], CR[4], W[5], O[5], CR[5], Y[4], Y[0]]),
        4: (1, [Y[0], Y[5], O[5], CR[6], Y[5], W[6], Y[2], W[5], O[5], CR[4], Y[3], Y[2], Y[0]]),
        5: (1, [Y[0], Y[5], O[5], CR[5], O[5], Y[5], W[5], O[5], O[4], CR[4], Y[3], Y[2], Y[0]]),
        6: (1, [Y[0], Y[5], O[5], CR[5], O[5], O[5], CR[5], O[4], O[4], CR[4], Y[3], Y[2], Y[0]]),
        7: (1, [Y[0], Y[4], O[5], CR[5], O[5], O[4], CR[5], O[4], Y[3], CR[3], Y[3], Y[2], Y[0]]),
        8: (1, [Y[0], Y[4], O[4], CR[4], O[4], O[4], CR[4], O[4], Y[3], CR[3], Y[2], Y[1], Y[0]]),
        9: (1, [Y[0], Y[3], O[4], CR[4], O[4], Y[3], CR[4], Y[3], Y[3], CR[3], Y[2], Y[1], Y[0]]),
        10: (2, [Y[0], Y[3], CR[3], Y[3], Y[3], CR[3], Y[3], Y[2], CR[2], Y[1], Y[0]]),
        11: (2, [Y[0], Y[2], Y[2], CR[3], Y[2], CR[2], Y[2], Y[1], Y[1], Y[1], Y[0]]),
        12: (3, [Y[0], Y[0], Y[2], Y[1], CR[2], Y[1], Y[1], Y[0], Y[0]]),
        13: (5, [Y[0], Y[0], Y[0], Y[0], Y[0]]),
    }
    for y, (x_start, cols) in fruit_rows.items():
        for dx, col in enumerate(cols):
            px(img, x_start + dx, y, col)

    return img


def draw_poppy_petal_pressbook() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    WD = C["wood"]
    CR = C["cream"]
    R = C["red"]
    INK = C["ink"]
    M = C["moss"]
    F = C["foliage"]
    Y = C["yellow"]
    W = C["white"]
    P = C["pavement"]

    # 1. Soft opaque contact shadow
    hline(draw, 2, 29, 14, P[0])
    px(img, 1, 14, P[1])
    px(img, 30, 14, P[1])
    hline(draw, 13, 18, 15, P[1])
    hline(draw, 20, 25, 15, P[1])

    # 2. Open brown herbarium leather boards (3/4 perspective)
    rect(draw, 2, 2, 29, 12, fill=WD[2])
    hline(draw, 3, 13, 1, WD[0])
    hline(draw, 18, 28, 1, WD[0])
    hline(draw, 2, 4, 2, WD[0])
    hline(draw, 14, 17, 2, WD[0])
    hline(draw, 27, 29, 2, WD[0])

    # Left splayed cover edge + brass clasp
    for y in range(3, 6):
        px(img, 2, y, WD[0])
        px(img, 3, y, WD[5])
    for y in range(6, 12):
        px(img, 1, y, WD[0])
        px(img, 2, y, WD[5] if y >= 8 else Y[4])
        px(img, 3, y, WD[4])

    # Right splayed cover edge + shaded brass clasp
    for y in range(3, 6):
        px(img, 28, y, WD[2])
        px(img, 29, y, WD[0])
    for y in range(6, 12):
        px(img, 28, y, WD[2])
        px(img, 29, y, WD[1] if y >= 8 else Y[2])
        px(img, 30, y, WD[0])

    # Front cover board thickness & central spine cradle
    px(img, 1, 12, WD[0])
    hline(draw, 2, 8, 12, WD[4])
    hline(draw, 9, 13, 12, WD[3])
    hline(draw, 14, 17, 12, WD[2])
    hline(draw, 18, 24, 12, WD[2])
    hline(draw, 25, 29, 12, WD[1])
    px(img, 30, 12, WD[0])

    hline(draw, 1, 13, 13, WD[0])
    px(img, 14, 13, WD[1])
    px(img, 15, 13, WD[3])
    px(img, 16, 13, WD[2])
    px(img, 17, 13, WD[1])
    hline(draw, 18, 30, 13, WD[0])
    hline(draw, 14, 17, 14, WD[0])

    # 3. Open cream pages (top plane y=2..7)
    px(img, 4, 2, CR[4])
    hline(draw, 5, 12, 2, CR[6])
    px(img, 13, 2, CR[4])
    px(img, 15, 2, WD[3])
    px(img, 16, 2, WD[1])
    px(img, 18, 2, CR[4])
    hline(draw, 19, 25, 2, CR[5])
    px(img, 26, 2, CR[4])

    for y in range(3, 8):
        px(img, 4, y, CR[6])
        hline(draw, 5, 12, y, CR[5])
        px(img, 13, y, CR[4])
        px(img, 14, y, CR[3])
        px(img, 15, y, CR[2])
        px(img, 16, y, CR[1])
        px(img, 17, y, CR[4])
        hline(draw, 18, 24, y, CR[5])
        hline(draw, 25, 26, y, CR[4])
        px(img, 27, y, CR[3])

    # Small pressed botanical leaf & specimen label lines on left cream page
    px(img, 6, 3, M[3])
    px(img, 7, 3, M[4])
    px(img, 7, 4, M[2])
    px(img, 8, 4, M[3])
    px(img, 9, 4, M[4])
    px(img, 8, 5, M[2])
    px(img, 9, 5, W[6])
    px(img, 10, 5, M[1])
    hline(draw, 6, 11, 6, CR[3])
    px(img, 7, 6, CR[2])
    px(img, 10, 6, CR[2])

    # 4. Stepped front page edges (y=8..11 fanning outward in crisp terraces)
    # y=8: upper page lip riser
    px(img, 4, 8, CR[5])
    hline(draw, 5, 13, 8, CR[3])
    px(img, 14, 8, CR[2])
    px(img, 15, 8, CR[1])
    px(img, 16, 8, CR[0])
    px(img, 17, 8, CR[2])
    hline(draw, 18, 26, 8, CR[3])
    px(img, 27, 8, CR[4])

    # y=9: first stepped page shelf (wider: x=3..28)
    hline(draw, 3, 12, 9, CR[5])
    px(img, 13, 9, CR[4])
    px(img, 14, 9, CR[3])
    px(img, 15, 9, CR[2])
    px(img, 16, 9, CR[1])
    px(img, 17, 9, CR[3])
    hline(draw, 18, 27, 9, CR[4])
    px(img, 28, 9, CR[3])

    # y=10: second stepped page riser
    px(img, 3, 10, CR[3])
    hline(draw, 4, 13, 10, CR[2])
    px(img, 14, 10, CR[1])
    px(img, 15, 10, CR[1])
    px(img, 16, 10, CR[0])
    px(img, 17, 10, CR[1])
    hline(draw, 18, 27, 10, CR[2])
    px(img, 28, 10, CR[1])

    # y=11: lowest stepped front page shelf above leather board
    hline(draw, 3, 12, 11, CR[4])
    px(img, 13, 11, CR[2])
    px(img, 14, 11, CR[1])
    px(img, 15, 11, WD[1])
    px(img, 16, 11, WD[0])
    px(img, 17, 11, CR[0])
    hline(draw, 18, 27, 11, CR[3])
    px(img, 28, 11, CR[2])

    # 5. Large scarlet poppy pressed across right cream page, outer petal projecting beyond stepped edges
    # Pressed stem & paper tape strip
    px(img, 19, 6, F[2])
    px(img, 18, 7, F[3])
    px(img, 17, 8, F[1])
    px(img, 18, 6, W[6])
    px(img, 19, 7, CR[6])

    poppy_pixels = {
        2: [(20, R[0]), (21, R[0]), (22, R[0]), (24, R[0]), (25, R[0])],
        3: [(19, R[0]), (20, R[5]), (21, R[4]), (22, R[4]), (23, R[1]), (24, R[4]), (25, R[3]), (26, R[0])],
        4: [(18, R[0]), (19, R[5]), (20, R[4]), (21, R[3]), (22, R[0]), (23, INK[2]), (24, R[3]), (25, R[4]), (26, R[3]), (27, R[0])],
        5: [(18, R[0]), (19, R[4]), (20, R[3]), (21, INK[0]), (22, M[4]), (23, INK[0]), (24, R[2]), (25, R[4]), (26, R[3]), (27, R[2]), (28, R[0])],
        6: [(20, R[1]), (21, R[4]), (22, R[0]), (23, R[0]), (24, R[3]), (25, R[3]), (26, R[2]), (27, R[1]), (28, R[0])],
        7: [(19, R[0]), (20, R[5]), (21, R[4]), (22, R[4]), (23, R[3]), (24, R[4]), (25, R[3]), (26, R[2]), (27, R[0])],
        8: [(19, R[0]), (20, R[5]), (21, R[4]), (22, R[3]), (23, R[2]), (24, R[4]), (25, R[3]), (26, R[2]), (27, R[0])],
        9: [(19, R[0]), (20, R[4]), (21, R[4]), (22, R[3]), (23, R[2]), (24, R[3]), (25, R[2]), (26, R[0]), (27, CR[1])],
        10: [(19, R[0]), (20, R[3]), (21, R[3]), (22, R[2]), (23, R[1]), (24, R[3]), (25, R[2]), (26, R[0]), (27, CR[0])],
        11: [(20, R[0]), (21, R[3]), (22, R[2]), (23, R[1]), (24, R[2]), (25, R[1]), (26, R[0]), (27, CR[0])],
        12: [(20, R[0]), (21, R[2]), (22, R[1]), (23, R[0]), (24, R[2]), (25, R[1]), (26, R[0])],
        13: [(21, R[0]), (22, R[0]), (23, WD[0]), (24, R[0]), (25, R[0])],
    }
    for y, row in poppy_pixels.items():
        for x, col in row:
            px(img, x, y, col)

    return img


def draw_honey_dipper_crock() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = C["yellow"]
    O = C["orange"]
    WD = C["wood"]
    CD = C["cedar"]
    DW = C["darkwood"]
    EA = C["earth"]
    CR = C["cream"]
    W = C["white"]
    P = C["pavement"]

    # 1. Soft opaque contact shadow
    hline(draw, 5, 26, 28, P[0])
    px(img, 4, 28, P[1])
    px(img, 27, 28, P[1])
    hline(draw, 6, 25, 29, P[0])
    px(img, 5, 29, P[1])
    px(img, 26, 29, P[1])
    hline(draw, 9, 22, 30, P[1])

    # 2. Squat yellow-glazed crock body (y=12..28)
    spans = {
        12: (5, 26),
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
        28: (9, 22),
    }

    for y, (xl, xr) in spans.items():
        if y == 28:
            hline(draw, xl, xr, y, Y[0])
            continue
        px(img, xl, y, Y[0])
        px(img, xr, y, Y[0])
        for x in range(xl + 1, xr):
            if y == 27:
                # Unglazed stoneware foot ring
                if x <= 14:
                    col = EA[3]
                elif x <= 19:
                    col = EA[1]
                else:
                    col = EA[0]
            elif y == 26:
                col = Y[2] if x <= 13 else Y[1]
            elif y == 25:
                if x <= 11:
                    col = Y[3]
                elif x <= 17:
                    col = Y[2]
                else:
                    col = Y[1]
            else:
                if x == xl + 1:
                    col = Y[3]
                elif x <= 12:
                    col = Y[4]
                elif x <= 18:
                    col = Y[3]
                elif x <= 22:
                    col = Y[2]
                else:
                    col = Y[1]
            px(img, x, y, col)

    # Side stoneware lug handles
    px(img, 3, 15, Y[0])
    px(img, 4, 15, Y[0])
    px(img, 2, 16, Y[0])
    px(img, 3, 16, Y[5])
    px(img, 4, 16, Y[4])
    px(img, 2, 17, Y[0])
    px(img, 3, 17, Y[4])
    px(img, 4, 17, Y[2])
    px(img, 2, 18, Y[0])
    px(img, 3, 18, Y[3])
    px(img, 4, 18, Y[2])
    px(img, 3, 19, Y[0])
    px(img, 4, 19, Y[0])

    px(img, 27, 15, Y[0])
    px(img, 28, 15, Y[0])
    px(img, 27, 16, Y[3])
    px(img, 28, 16, Y[3])
    px(img, 29, 16, Y[0])
    px(img, 27, 17, Y[1])
    px(img, 28, 17, Y[2])
    px(img, 29, 17, Y[0])
    px(img, 27, 18, Y[1])
    px(img, 28, 18, Y[1])
    px(img, 29, 18, Y[0])
    px(img, 27, 19, Y[0])
    px(img, 28, 19, Y[0])

    # Wheel-thrown incised shoulder line & glossy ceramic glaze specular highlights
    for x in range(6, 9):
        px(img, x, 17, Y[3])
    for x in range(9, 16):
        px(img, x, 18, Y[2])
    for x in range(16, 23):
        px(img, x, 18, Y[1])
    for x in range(23, 26):
        px(img, x, 17, Y[1])

    for y in (15, 16, 17, 19, 20, 21, 22):
        px(img, 8, y, Y[5])
        px(img, 9, y, Y[5])
    px(img, 8, 16, CR[6])
    hline(draw, 10, 13, 19, Y[4])
    px(img, 9, 24, Y[5])

    # 3. Dark glazed stoneware rim & open mouth filled with amber honey (y=6..16)
    hline(draw, 10, 21, 6, DW[0])

    hline(draw, 7, 9, 7, DW[0])
    hline(draw, 10, 16, 7, WD[4])
    hline(draw, 17, 21, 7, DW[3])
    hline(draw, 22, 24, 7, DW[0])

    px(img, 6, 8, DW[0])
    px(img, 7, 8, WD[5])
    px(img, 8, 8, WD[4])
    hline(draw, 9, 22, 8, DW[1])
    px(img, 23, 8, DW[3])
    px(img, 24, 8, DW[2])
    px(img, 25, 8, DW[0])

    px(img, 5, 9, DW[0])
    px(img, 6, 9, WD[5])
    px(img, 7, 9, DW[2])
    hline(draw, 8, 23, 9, O[1])
    px(img, 24, 9, DW[2])
    px(img, 25, 9, DW[2])
    px(img, 26, 9, DW[0])

    px(img, 5, 10, DW[0])
    px(img, 6, 10, WD[4])
    px(img, 7, 10, DW[1])
    hline(draw, 8, 13, 10, O[3])
    hline(draw, 14, 20, 10, O[2])
    hline(draw, 21, 23, 10, O[1])
    px(img, 24, 10, DW[1])
    px(img, 25, 10, DW[2])
    px(img, 26, 10, DW[0])

    px(img, 5, 11, DW[0])
    px(img, 6, 11, WD[4])
    px(img, 7, 11, DW[2])
    px(img, 8, 11, O[3])
    hline(draw, 9, 14, 11, O[4])
    hline(draw, 15, 21, 11, O[3])
    hline(draw, 22, 23, 11, O[2])
    px(img, 24, 11, DW[2])
    px(img, 25, 11, DW[1])
    px(img, 26, 11, DW[0])

    px(img, 5, 12, DW[0])
    px(img, 6, 12, DW[3])
    px(img, 7, 12, WD[4])
    px(img, 8, 12, WD[4])
    px(img, 9, 12, WD[3])
    hline(draw, 10, 14, 12, O[4])
    hline(draw, 15, 21, 12, O[3])
    px(img, 22, 12, DW[3])
    px(img, 23, 12, DW[2])
    px(img, 24, 12, DW[2])
    px(img, 25, 12, DW[1])
    px(img, 26, 12, DW[0])

    # Thick dark front rim (y=13..16)
    px(img, 5, 13, DW[0])
    px(img, 6, 13, DW[2])
    px(img, 7, 13, DW[3])
    hline(draw, 8, 13, 13, WD[4])
    px(img, 9, 13, WD[5])
    px(img, 10, 13, WD[5])
    hline(draw, 14, 21, 13, DW[3])
    hline(draw, 22, 24, 13, DW[2])
    px(img, 25, 13, DW[1])
    px(img, 26, 13, DW[0])

    px(img, 6, 14, DW[0])
    hline(draw, 7, 9, 14, DW[2])
    hline(draw, 10, 15, 14, DW[3])
    hline(draw, 16, 22, 14, DW[2])
    hline(draw, 23, 24, 14, DW[1])
    px(img, 25, 14, DW[0])

    hline(draw, 7, 9, 15, DW[0])
    hline(draw, 10, 21, 15, DW[1])
    hline(draw, 22, 24, 15, DW[0])

    hline(draw, 10, 21, 16, DW[0])

    # 4. Broad ribbed wooden dipper resting across open mouth (x=1..29, y=3..11)
    # Turned left pommel & shaft
    hline(draw, 2, 3, 5, WD[0])
    px(img, 1, 6, WD[0])
    px(img, 2, 6, CD[6])
    px(img, 3, 6, CD[5])
    px(img, 1, 7, WD[0])
    px(img, 2, 7, CD[4])
    px(img, 3, 7, CD[3])
    hline(draw, 2, 3, 8, WD[0])

    hline(draw, 4, 12, 6, WD[0])
    hline(draw, 4, 9, 7, CD[5])
    hline(draw, 10, 12, 7, CD[4])
    hline(draw, 4, 9, 8, CD[3])
    hline(draw, 10, 12, 8, CD[2])
    hline(draw, 4, 12, 9, WD[0])

    # Broad 5-ribbed wooden dipper head (x=13..26, y=3..11)
    ribs_7px = [
        (13, [WD[0], CD[6], CD[5], CD[4], CD[3], O[4], O[1]]),
        (14, [WD[0], CD[5], CD[4], CD[3], CD[2], O[3], WD[0]]),
        (25, [WD[0], CD[5], CD[4], CD[3], CD[2], CD[1], WD[0]]),
        (26, [WD[0], CD[3], CD[3], CD[2], CD[1], WD[0], WD[0]]),
    ]
    for x, cols in ribs_7px:
        for dy, col in enumerate(cols):
            px(img, x, 4 + dy, col)

    ribs_9px = [
        (16, [WD[0], CD[6], CD[5], CD[5], CD[4], CD[3], O[4], O[3], O[2]]),
        (17, [WD[0], CD[5], CD[4], CD[4], CD[3], CD[2], O[4], O[4], O[3]]),
        (19, [WD[0], CD[6], CD[5], CD[4], CD[4], CD[3], O[4], O[4], O[3]]),
        (20, [WD[0], CD[5], CD[4], CD[4], CD[3], CD[2], O[3], O[3], O[2]]),
        (22, [WD[0], CD[5], CD[5], CD[4], CD[3], CD[2], O[3], O[2], WD[0]]),
        (23, [WD[0], CD[4], CD[4], CD[3], CD[2], CD[1], O[2], O[1], WD[0]]),
    ]
    for x, cols in ribs_9px:
        for dy, col in enumerate(cols):
            px(img, x, 3 + dy, col)

    # Recessed grooves between wooden ribs
    grooves = {
        15: (4, [WD[0], CD[1], WD[0], WD[0], O[2], O[2], O[1]]),
        18: (4, [WD[0], CD[1], WD[0], WD[0], O[1], O[3], O[3], O[3]]),
        21: (4, [WD[0], CD[1], WD[0], WD[0], O[2], O[2], O[1]]),
        24: (4, [WD[0], CD[1], WD[0], WD[0], WD[0], O[1], WD[0]]),
    }
    for x, (y0, cols) in grooves.items():
        for dy, col in enumerate(cols):
            px(img, x, y0 + dy, col)

    # Right finial nub resting on right dark rim
    hline(draw, 27, 28, 6, WD[0])
    px(img, 27, 7, CD[4])
    px(img, 28, 7, CD[3])
    px(img, 29, 7, WD[0])
    px(img, 27, 8, CD[2])
    px(img, 28, 8, CD[1])
    px(img, 29, 8, WD[0])
    hline(draw, 27, 28, 9, WD[0])

    # 5. Thick amber honey drip crossing the dark front rim onto the yellow belly
    # Small secondary honey bead on rim left of main drip
    px(img, 13, 12, O[4])
    px(img, 14, 12, O[3])
    px(img, 13, 13, O[4])
    px(img, 14, 13, O[2])
    px(img, 13, 14, O[1])
    px(img, 14, 14, O[0])

    drip_rows = {
        11: [(15, O[2]), (16, O[4]), (17, O[5]), (18, O[4]), (19, O[4]), (20, O[3]), (21, O[2])],
        12: [(15, O[1]), (16, O[4]), (17, Y[5]), (18, O[5]), (19, O[4]), (20, O[3]), (21, O[1])],
        13: [(15, O[0]), (16, O[4]), (17, Y[5]), (18, O[5]), (19, O[4]), (20, O[2]), (21, O[0])],
        14: [(15, O[0]), (16, O[3]), (17, O[5]), (18, O[4]), (19, O[3]), (20, O[2]), (21, O[0])],
        15: [(15, O[0]), (16, O[3]), (17, O[4]), (18, O[4]), (19, O[3]), (20, O[2]), (21, O[0])],
        16: [(16, O[1]), (17, O[4]), (18, O[4]), (19, O[3]), (20, O[2]), (21, O[0])],
        17: [(16, O[1]), (17, O[4]), (18, O[3]), (19, O[3]), (20, O[1]), (21, Y[1])],
        18: [(15, O[1]), (16, O[3]), (17, Y[5]), (18, O[4]), (19, O[3]), (20, O[2]), (21, O[0])],
        19: [(15, O[1]), (16, O[4]), (17, W[6]), (18, O[4]), (19, O[3]), (20, O[2]), (21, O[0]), (22, Y[1])],
        20: [(15, O[1]), (16, O[3]), (17, O[4]), (18, O[3]), (19, O[2]), (20, O[1]), (21, O[0]), (22, Y[1])],
        21: [(16, O[1]), (17, O[3]), (18, O[3]), (19, O[2]), (20, O[0]), (21, Y[1])],
        22: [(17, O[0]), (18, O[0]), (19, O[0]), (20, Y[1])],
        23: [(18, Y[1]), (19, Y[1])],
    }
    for y, row in drip_rows.items():
        for x, col in row:
            px(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spiral-orange-peel", (32, 16), draw_spiral_orange_peel()),
        ("fa-poppy-petal-pressbook", (32, 16), draw_poppy_petal_pressbook()),
        ("fa-honey-dipper-crock", (32, 32), draw_honey_dipper_crock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()