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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for ramp in PALETTE.values()
    for c in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def plot_many(img: Image.Image, coords: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        px(img, x, y, color)


def draw_duchess_writing_chair() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Walnut wood & polished cedar highlight shades
    W0 = hex_to_rgba(PALETTE["wood"][0])
    W1 = hex_to_rgba(PALETTE["wood"][1])
    W2 = hex_to_rgba(PALETTE["wood"][2])
    W3 = hex_to_rgba(PALETTE["wood"][3])
    W4 = hex_to_rgba(PALETTE["wood"][4])
    W5 = hex_to_rgba(PALETTE["wood"][5])
    W6 = hex_to_rgba(PALETTE["wood"][6])
    C5 = hex_to_rgba(PALETTE["cedar"][5])
    C6 = hex_to_rgba(PALETTE["cedar"][6])

    # Rose / plum velvet shades
    P0 = hex_to_rgba(PALETTE["pink"][0])
    P1 = hex_to_rgba(PALETTE["pink"][1])
    P2 = hex_to_rgba(PALETTE["pink"][2])
    P3 = hex_to_rgba(PALETTE["pink"][3])
    P4 = hex_to_rgba(PALETTE["pink"][4])
    P5 = hex_to_rgba(PALETTE["pink"][5])

    # Brass / gold hardware shades
    G0 = hex_to_rgba(PALETTE["yellow"][0])
    G2 = hex_to_rgba(PALETTE["yellow"][2])
    G3 = hex_to_rgba(PALETTE["yellow"][3])
    G4 = hex_to_rgba(PALETTE["yellow"][4])

    # Glass inkpot & dark ink shades
    K0 = hex_to_rgba(PALETTE["ink"][0])
    B0 = hex_to_rgba(PALETTE["glass"][0])
    B1 = hex_to_rgba(PALETTE["glass"][1])
    B2 = hex_to_rgba(PALETTE["glass"][2])
    B4 = hex_to_rgba(PALETTE["glass"][4])
    B6 = hex_to_rgba(PALETTE["glass"][6])

    # Feather quill shades
    Q0 = hex_to_rgba(PALETTE["white"][0])
    Q2 = hex_to_rgba(PALETTE["white"][2])
    Q3 = hex_to_rgba(PALETTE["white"][3])
    Q4 = hex_to_rgba(PALETTE["white"][4])
    Q6 = hex_to_rgba(PALETTE["white"][6])
    QS = hex_to_rgba(PALETTE["cream"][4])

    # Contact shadow shades (opaque binary alpha)
    S0 = hex_to_rgba(PALETTE["asphalt"][0])
    S1 = hex_to_rgba(PALETTE["pavement"][0])
    S2 = hex_to_rgba(PALETTE["asphalt"][1])

    # 1. Soft opaque contact shadow on the floor beneath the 4 legs
    hline(img, 9, 13, 25, S1)
    hline(img, 9, 13, 26, S1)
    hline(img, 10, 12, 26, S0)

    hline(img, 24, 28, 26, S1)
    hline(img, 23, 28, 27, S1)
    hline(img, 25, 27, 27, S0)

    hline(img, 8, 14, 27, S2)
    hline(img, 20, 22, 27, S2)
    hline(img, 7, 16, 28, S2)
    hline(img, 20, 25, 28, S2)

    hline(img, 3, 7, 28, S1)
    hline(img, 3, 7, 29, S1)
    hline(img, 4, 6, 29, S0)

    hline(img, 15, 21, 29, S1)
    hline(img, 16, 20, 30, S1)
    hline(img, 17, 19, 30, S0)

    # 2. Rear walnut legs (angled 3/4 view)
    draw.rectangle([10, 22, 12, 24], fill=W0)
    px(img, 11, 22, W2)
    px(img, 11, 23, W2)
    px(img, 11, 24, W1)
    px(img, 10, 25, G0)
    px(img, 11, 25, G2)
    px(img, 12, 25, G0)

    draw.rectangle([25, 20, 27, 25], fill=W0)
    vline(img, 26, 20, 22, W3)
    vline(img, 26, 23, 24, W2)
    px(img, 26, 25, W1)
    px(img, 25, 26, G0)
    px(img, 26, 26, G2)
    px(img, 27, 26, G0)

    # 3. Arched walnut backrest frame & brass finials
    draw.polygon([(7, 3), (12, 1), (17, 1), (22, 3), (22, 13), (7, 14)], fill=W3, outline=W0)
    # Clean top corners for crisp brass finials and arched top plane
    for cx, cy in [(7, 1), (9, 1), (10, 1), (11, 1), (18, 1), (19, 1), (20, 1), (21, 1), (22, 1)]:
        img.putpixel((cx, cy), (0, 0, 0, 0))

    # Left & right brass finials
    px(img, 8, 1, G0)
    px(img, 7, 2, G0)
    px(img, 8, 2, G4)
    px(img, 9, 2, G0)
    px(img, 7, 3, W0)
    px(img, 8, 3, G2)
    px(img, 9, 3, W0)

    px(img, 20, 2, G0)
    px(img, 21, 2, G4)
    px(img, 22, 2, G0)
    px(img, 20, 3, W0)
    px(img, 21, 3, G2)
    px(img, 22, 3, W0)

    # Crest rail top plane & front carved molding
    hline(img, 12, 17, 1, W0)
    hline(img, 10, 11, 2, W0)
    hline(img, 12, 15, 2, W6)
    hline(img, 16, 17, 2, W5)
    hline(img, 18, 19, 2, W0)

    hline(img, 10, 11, 3, W6)
    hline(img, 12, 15, 3, W4)
    hline(img, 16, 17, 3, W3)
    hline(img, 18, 19, 3, W5)

    # Left & right walnut backrest posts
    vline(img, 7, 4, 13, W0)
    vline(img, 8, 4, 8, W5)
    vline(img, 8, 9, 13, W4)
    px(img, 9, 4, W2)
    vline(img, 9, 5, 13, P0)

    px(img, 20, 4, W2)
    vline(img, 20, 5, 12, P0)
    vline(img, 21, 4, 8, W3)
    vline(img, 21, 9, 12, W2)
    vline(img, 22, 4, 11, W0)

    # 4. Plush diamond-tufted rose/plum velvet backrest cushion
    hline(img, 10, 11, 4, W3)
    hline(img, 12, 17, 4, P0)
    hline(img, 18, 19, 4, W2)

    draw.rectangle([10, 5, 19, 14], fill=P2)
    draw.polygon([(11, 5), (16, 5), (15, 10), (10, 10), (10, 6)], fill=P3)
    draw.rectangle([11, 5, 14, 7], fill=P4)
    px(img, 10, 6, P4)
    px(img, 10, 7, P4)

    # Arched velvet top corners & lower/right deep plum shading
    px(img, 10, 5, P0)
    px(img, 18, 5, P0)
    px(img, 19, 5, P0)
    draw.rectangle([18, 8, 19, 14], fill=P1)
    hline(img, 10, 19, 13, P1)
    hline(img, 9, 19, 14, P1)
    px(img, 9, 14, P0)

    # Three diamond-tufted velvet button indents with top-left puffs
    px(img, 13, 7, P0)
    px(img, 12, 6, P5)
    px(img, 13, 6, P4)
    px(img, 14, 8, P1)

    px(img, 17, 8, P0)
    px(img, 16, 7, P4)
    px(img, 17, 7, P3)
    px(img, 18, 9, P1)

    px(img, 15, 11, P0)
    px(img, 14, 10, P4)
    px(img, 15, 10, P3)
    px(img, 16, 12, P1)

    # 5. Rose velvet seat cushion (top plane + plush front bolster) & walnut apron
    hline(img, 9, 19, 14, P1)
    px(img, 9, 14, P0)
    px(img, 13, 14, P0)
    px(img, 14, 14, P0)

    # Seat top plane
    draw.rectangle([6, 15, 19, 18], fill=P2)
    draw.rectangle([7, 15, 11, 17], fill=P3)
    draw.rectangle([8, 15, 10, 16], fill=P4)
    px(img, 8, 17, P4)
    px(img, 9, 17, P4)
    px(img, 9, 16, P5)

    # Cast shadow on rose velvet seat just left of overhanging walnut writing leaf
    px(img, 13, 15, P1)
    vline(img, 12, 16, 18, P1)

    # Seat front bolster thickness
    hline(img, 7, 10, 18, P3)
    px(img, 6, 18, P2)
    px(img, 11, 18, P2)
    px(img, 5, 19, P0)
    hline(img, 6, 10, 19, P2)
    hline(img, 11, 13, 19, P1)
    px(img, 5, 20, P0)
    hline(img, 6, 11, 20, P1)
    hline(img, 12, 13, 20, P0)

    # Carved walnut front seat apron with brass upholstery tacks & scalloped arch
    hline(img, 5, 14, 21, P0)
    for tack_x in (7, 10, 13):
        px(img, tack_x, 21, G3)
    hline(img, 5, 10, 22, W4)
    hline(img, 11, 15, 22, W3)
    hline(img, 9, 12, 22, W0)
    hline(img, 7, 8, 23, W0)
    hline(img, 13, 15, 23, W0)

    # 6. Ordinary left armrest (rose-velvet padded top roll + carved walnut scroll)
    draw.polygon([(7, 10), (9, 11), (6, 15), (2, 14), (4, 12)], fill=P3, outline=P0)
    px(img, 7, 10, P0)
    px(img, 8, 10, P0)
    plot_many(img, [(5, 11), (6, 11), (9, 11)], P0)
    px(img, 7, 11, P4)
    px(img, 8, 11, P3)

    px(img, 4, 12, P0)
    px(img, 5, 12, P5)
    px(img, 6, 12, P4)
    px(img, 7, 12, P3)
    px(img, 8, 12, P2)
    px(img, 9, 12, P0)

    px(img, 3, 13, P0)
    px(img, 4, 13, P4)
    px(img, 5, 13, P3)
    px(img, 6, 13, P2)
    px(img, 7, 13, P1)
    px(img, 8, 13, P0)

    px(img, 2, 14, P0)
    px(img, 3, 14, P3)
    px(img, 4, 14, P2)
    px(img, 5, 14, P1)
    px(img, 6, 14, P0)

    px(img, 2, 15, W0)
    hline(img, 3, 6, 15, P0)

    # Walnut scroll knuckle & arm support
    px(img, 2, 16, W0)
    px(img, 3, 16, W6)
    px(img, 4, 16, G3)
    px(img, 5, 16, W2)
    px(img, 6, 16, P0)

    for ay, col_l in ((17, W5), (18, W4)):
        px(img, 3, ay, W0)
        px(img, 4, ay, col_l)
        px(img, 5, ay, W2)
        px(img, 6, ay, P0)

    for ay, col_m in ((19, W3), (20, W2)):
        px(img, 4, ay, W0)
        px(img, 5, ay, col_m)
        px(img, 6, ay, P0)

    # 7. Front cabriole walnut legs with brass toe ferrules
    # Front-left leg
    for ly in (21, 22):
        px(img, 4, ly, W0)
        px(img, 5, ly, W5)
        px(img, 6, ly, W3)
    for ly, c_l, c_r in ((23, W5, W3), (24, W5, W2), (25, W4, W2), (26, W4, W1)):
        px(img, 3, ly, W0)
        px(img, 4, ly, c_l)
        px(img, 5, ly, c_r)
        px(img, 6, ly, W0)
    px(img, 4, 27, W0)
    px(img, 5, 27, W3)
    px(img, 6, 27, W0)
    px(img, 4, 28, G0)
    px(img, 5, 28, G4)
    px(img, 6, 28, G0)

    # Front-center/right leg (nearest corner in 3/4 view)
    for ly in (22, 23):
        px(img, 16, ly, W0)
        px(img, 17, ly, W5)
        px(img, 18, ly, W3)
        px(img, 19, ly, W2)
    px(img, 16, 24, W0)
    px(img, 17, 24, W4)
    px(img, 18, 24, W3)
    px(img, 19, 24, W1)
    px(img, 20, 24, W0)
    for ly in (25, 26):
        px(img, 16, ly, W0)
        px(img, 17, ly, W4)
        px(img, 18, ly, W2)
        px(img, 19, ly, W0)
    px(img, 17, 27, W0)
    px(img, 18, 27, W3)
    px(img, 19, 27, W0)
    px(img, 17, 28, W0)
    px(img, 18, 28, W2)
    px(img, 19, 28, W0)
    px(img, 17, 29, G0)
    px(img, 18, 29, G3)
    px(img, 19, 29, G0)

    # 8. Right armrest & broad kidney-shaped polished walnut writing leaf
    # Base polygon for kidney leaf top plane + front vertical slab
    draw.polygon(
        [
            (21, 11), (24, 11), (28, 14), (29, 15), (29, 18),
            (27, 19), (24, 20), (23, 21), (15, 21), (14, 20),
            (13, 18), (13, 16), (15, 14), (16, 14), (17, 15),
            (19, 15), (20, 14), (20, 12),
        ],
        fill=W5,
        outline=W0,
    )

    # Restore exact concave kidney waist notch (exposing rose velvet seat behind it)
    hline(img, 17, 19, 14, P1)
    hline(img, 15, 16, 14, W0)
    hline(img, 17, 19, 15, W0)

    # Right armrest anchor & outer kidney outline precision
    hline(img, 21, 23, 11, W0)
    px(img, 24, 11, (0, 0, 0, 0))
    px(img, 20, 12, W0)
    hline(img, 21, 23, 12, W5)
    px(img, 20, 13, W0)
    hline(img, 21, 26, 13, W5)
    px(img, 27, 13, W0)
    px(img, 28, 13, (0, 0, 0, 0))

    px(img, 20, 14, W0)
    hline(img, 21, 26, 14, W5)
    px(img, 27, 14, W4)
    px(img, 28, 14, W0)
    px(img, 29, 14, (0, 0, 0, 0))

    # Row-by-row polished walnut top plane, specular woodgrain, and 2px front thickness
    # y=15
    px(img, 14, 15, W0)
    hline(img, 15, 16, 15, C5)
    hline(img, 20, 21, 15, W6)
    hline(img, 27, 28, 15, W4)
    px(img, 29, 15, W0)

    # y=16
    px(img, 13, 16, W0)
    px(img, 14, 16, C5)
    px(img, 15, 16, C6)
    px(img, 16, 16, C5)
    hline(img, 17, 19, 16, W6)
    hline(img, 20, 22, 16, W5)
    hline(img, 27, 28, 16, W4)
    px(img, 29, 16, W0)

    # y=17
    px(img, 13, 17, W0)
    px(img, 14, 17, W6)
    px(img, 15, 17, C5)
    px(img, 16, 17, C6)
    hline(img, 17, 18, 17, C5)
    hline(img, 19, 21, 17, W6)
    hline(img, 22, 25, 17, W5)
    px(img, 26, 17, W4)
    hline(img, 27, 28, 17, W5)
    px(img, 29, 17, W0)

    # y=18
    px(img, 13, 18, W0)
    hline(img, 14, 15, 18, W6)
    hline(img, 16, 18, 18, W5)
    hline(img, 19, 21, 18, C5)
    hline(img, 22, 26, 18, W5)
    hline(img, 27, 28, 18, W2)
    px(img, 29, 18, W0)

    # y=19 (bright front rim bevel + right vertical edge)
    px(img, 13, 19, P1)
    px(img, 14, 19, W0)
    hline(img, 15, 21, 19, W6)
    hline(img, 22, 23, 19, W5)
    hline(img, 24, 26, 19, W2)
    hline(img, 27, 28, 19, W0)
    px(img, 29, 19, (0, 0, 0, 0))

    # y=20 (front vertical walnut thickness)
    px(img, 14, 20, W0)
    hline(img, 15, 18, 20, W3)
    hline(img, 19, 23, 20, W2)
    hline(img, 24, 26, 20, W0)

    # y=21 (sweeping bottom outline of kidney writing leaf)
    hline(img, 15, 23, 21, W0)

    # Under-shelf walnut support bracket connecting writing leaf to legs
    px(img, 24, 21, W1)
    hline(img, 20, 22, 22, W2)
    px(img, 23, 22, W1)
    px(img, 24, 22, W0)
    px(img, 20, 23, W1)
    hline(img, 21, 23, 23, W0)

    # 9. Glass & brass inkpot sitting on the walnut writing shelf
    px(img, 23, 12, G0)
    px(img, 24, 12, K0)

    px(img, 22, 13, B0)
    px(img, 23, 13, G4)
    px(img, 24, 13, G2)
    px(img, 25, 13, G0)
    px(img, 26, 13, B0)

    px(img, 22, 14, B0)
    px(img, 23, 14, B6)
    px(img, 24, 14, B4)
    px(img, 25, 14, B2)
    px(img, 26, 14, B0)

    px(img, 22, 15, B0)
    px(img, 23, 15, B2)
    px(img, 24, 15, K0)
    px(img, 25, 15, B1)
    px(img, 26, 15, B0)

    hline(img, 23, 25, 16, B0)
    px(img, 26, 16, W2)

    # 10. Crisp white feather quill dipping into inkpot and sweeping up-right
    draw.polygon([(25, 12), (24, 10), (29, 4), (30, 6), (30, 8), (27, 10)], fill=Q4, outline=Q0)

    # Refine quill shaft & feather vane shading row by row
    px(img, 25, 12, QS)
    px(img, 26, 12, Q0)

    px(img, 24, 11, Q0)
    px(img, 25, 11, QS)
    px(img, 26, 11, Q0)
    px(img, 27, 11, (0, 0, 0, 0))

    px(img, 24, 10, Q0)
    px(img, 25, 10, Q6)
    px(img, 26, 10, Q3)
    px(img, 27, 10, Q0)
    px(img, 28, 10, (0, 0, 0, 0))

    px(img, 24, 9, (0, 0, 0, 0))
    px(img, 25, 9, Q0)
    px(img, 26, 9, Q6)
    px(img, 27, 9, Q4)
    px(img, 28, 9, Q2)
    px(img, 29, 9, Q0)
    px(img, 30, 9, (0, 0, 0, 0))

    px(img, 25, 8, Q0)
    px(img, 26, 8, Q6)
    px(img, 27, 8, Q6)
    px(img, 28, 8, Q3)
    px(img, 29, 8, Q2)
    px(img, 30, 8, Q0)

    px(img, 25, 7, (0, 0, 0, 0))
    px(img, 26, 7, Q0)
    px(img, 27, 7, Q6)
    px(img, 28, 7, Q4)
    px(img, 29, 7, Q3)
    px(img, 30, 7, Q0)

    px(img, 26, 6, (0, 0, 0, 0))
    px(img, 27, 6, Q0)
    px(img, 28, 6, Q6)
    px(img, 29, 6, Q4)
    px(img, 30, 6, Q0)

    px(img, 27, 5, (0, 0, 0, 0))
    px(img, 28, 5, Q0)
    px(img, 29, 5, Q6)
    px(img, 30, 5, Q0)

    px(img, 28, 4, (0, 0, 0, 0))
    px(img, 29, 4, Q0)
    px(img, 30, 4, (0, 0, 0, 0))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-duchess-writing-chair"
    img = draw_duchess_writing_chair()
    validate_sprite(img, (32, 32))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()