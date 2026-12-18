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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for size {img.size}")
    img.putpixel((x, y), color)


def hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_mandrake_root_pot() -> Image.Image:
    """16x32: Two broad green leaves sprout from a forked ocher mandrake root
    that straddles the front rim of a small red clay pot."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A0, A1 = PAL["asphalt"][0], PAL["asphalt"][1]
    B0, B1, B2, B3, B4, B5, B6 = PAL["brick"]
    S0, S1, S2, S3 = PAL["soil"][:4]
    R0, R1, R2, R3, R4 = PAL["yellow"][:5]
    F0, F1, F2, F3, F4, F5, F6 = PAL["foliage"]

    # 1. Soft opaque contact shadow under the pot
    px(img, 4, 29, A1)
    hline(draw, 11, 12, 29, A1)
    px(img, 4, 30, A1)
    hline(draw, 5, 11, 30, A0)
    px(img, 12, 30, A1)
    hline(draw, 6, 10, 31, A1)

    # 2. Red clay pot back rim & soil bed (3/4 mouth top plane)
    hline(draw, 5, 10, 14, B0)
    hline(draw, 3, 4, 15, B0)
    hline(draw, 5, 7, 15, B5)
    hline(draw, 8, 10, 15, B4)
    hline(draw, 11, 12, 15, B0)

    px(img, 2, 16, B0)
    hline(draw, 3, 4, 16, B5)
    hline(draw, 5, 10, 16, S0)
    hline(draw, 11, 12, 16, B3)
    px(img, 13, 16, B0)

    for y in (17, 18):
        px(img, 1, y, B0)
        px(img, 2, y, B6)
        hline(draw, 3, 12, y, S1)
        px(img, 13, y, B3 if y == 17 else B2)
        px(img, 14, y, B0)
    # Soil texture granules inside pot mouth
    px(img, 4, 17, S2)
    px(img, 7, 17, S2)
    px(img, 5, 18, S3)
    px(img, 8, 18, S2)
    px(img, 11, 17, S0)

    px(img, 1, 19, B0)
    hline(draw, 2, 3, 19, B5)
    hline(draw, 4, 11, 19, S1)
    px(img, 7, 19, S2)
    hline(draw, 12, 13, 19, B2)
    px(img, 14, 19, B0)

    # 3. Pot lower front body (below collar)
    px(img, 3, 22, B0)
    hline(draw, 4, 11, 22, B1)
    px(img, 12, 22, B0)

    for y in range(23, 26):
        px(img, 3, y, B0)
        px(img, 4, y, B4)
        hline(draw, 5, 6, y, B5)
        hline(draw, 7, 8, y, B4)
        px(img, 9, y, B3)
        px(img, 10, y, B2)
        px(img, 11, y, B1)
        px(img, 12, y, B0)
    px(img, 5, 23, B6)

    for y in (26, 27):
        px(img, 4, y, B0)
        px(img, 5, y, B4)
        px(img, 6, y, B5 if y == 26 else B4)
        px(img, 7, y, B4)
        px(img, 8, y, B3)
        px(img, 9, y, B2)
        px(img, 10, y, B1)
        px(img, 11, y, B0)

    px(img, 4, 28, B0)
    hline(draw, 5, 7, 28, B3)
    hline(draw, 8, 9, 28, B2)
    px(img, 10, 28, B1)
    px(img, 11, 28, B0)
    hline(draw, 5, 10, 29, B0)

    # 4. Mandrake root torso & inner forked leg (sunk behind the front rim)
    px(img, 5, 11, R0)
    hline(draw, 6, 7, 11, R3)
    px(img, 8, 11, R2)
    px(img, 9, 11, R1)
    px(img, 10, 11, R0)

    px(img, 4, 12, R0)
    px(img, 5, 12, R4)
    hline(draw, 6, 7, 12, R3)
    hline(draw, 8, 9, 12, R2)
    px(img, 10, 12, R1)
    px(img, 11, 12, R0)

    # Gnarly rootlet shoulders at y=12..14
    px(img, 3, 12, R0)
    px(img, 2, 13, R0)
    px(img, 3, 13, R3)
    px(img, 4, 13, R4)
    px(img, 5, 13, R3)
    hline(draw, 6, 8, 13, R1)  # mandrake horizontal wrinkle
    px(img, 9, 13, R2)
    px(img, 10, 13, R1)
    px(img, 11, 13, R2)
    px(img, 12, 13, R0)
    hline(draw, 2, 3, 14, R0)
    px(img, 11, 12, R0)

    px(img, 4, 14, R0)
    px(img, 5, 14, R4)
    hline(draw, 6, 7, 14, R3)
    hline(draw, 8, 9, 14, R2)
    px(img, 10, 14, R1)
    hline(draw, 11, 12, 14, R0)

    px(img, 4, 15, R0)
    px(img, 5, 15, R3)
    px(img, 6, 15, R2)
    hline(draw, 7, 8, 15, R1)
    px(img, 9, 15, R2)
    px(img, 10, 15, R1)
    px(img, 11, 15, R0)

    # Fork split at y=16 (crotch arch at x=7..8)
    px(img, 3, 16, R0)
    px(img, 4, 16, R4)
    hline(draw, 5, 6, 16, R3)
    hline(draw, 7, 8, 16, R0)
    px(img, 9, 16, R3)
    px(img, 10, 16, R2)
    px(img, 11, 16, R1)
    px(img, 12, 16, R0)

    # Back/inner root leg planted inside pot behind front rim
    for y, c_mid in ((17, R3), (18, R2)):
        px(img, 9, y, R0)
        px(img, 10, y, c_mid)
        px(img, 11, y, R1)
        px(img, 12, y, R0)
    px(img, 9, 19, S0)
    hline(draw, 10, 11, 19, R1)
    px(img, 12, 19, S0)

    # 5. Pot front rim collar (occludes bottom of inner leg, passed over by outer leg)
    px(img, 1, 20, B0)
    hline(draw, 2, 5, 20, B6)
    hline(draw, 6, 9, 20, B5)
    hline(draw, 10, 12, 20, B4)
    px(img, 13, 20, B3)
    px(img, 14, 20, B0)

    px(img, 2, 21, B0)
    hline(draw, 3, 5, 21, B5)
    hline(draw, 6, 9, 21, B4)
    hline(draw, 10, 11, 21, B3)
    px(img, 12, 21, B2)
    px(img, 13, 21, B0)

    # 6. Front/outer forked leg straddling OVER the front rim down the pot face
    for y in (17, 18):
        px(img, 3, y, R0)
        px(img, 4, y, R4)
        px(img, 5, y, R3)
        px(img, 6, y, R0)

    px(img, 2, 19, R0)
    px(img, 3, 19, R4)
    px(img, 4, 19, R3)
    px(img, 5, 19, R2)
    px(img, 6, 19, R0)

    px(img, 2, 20, R0)
    px(img, 3, 20, R4)
    px(img, 4, 20, R3)
    px(img, 5, 20, R1)
    px(img, 6, 20, R0)

    px(img, 2, 21, R0)
    px(img, 3, 21, R4)
    px(img, 4, 21, R2)
    px(img, 5, 21, R1)
    px(img, 6, 21, R0)
    px(img, 7, 21, B2)  # cast shadow on front rim collar

    for y, c_r in ((22, R2), (23, R2), (24, R1)):
        px(img, 3, y, R0)
        px(img, 4, y, R3)
        px(img, 5, y, c_r)
        px(img, 6, y, R0)
        px(img, 7, y, B1 if y < 24 else B2)  # cast shadow on clay wall

    px(img, 4, 25, R0)
    px(img, 5, 25, R2)
    px(img, 6, 25, R0)
    hline(draw, 4, 5, 26, R0)

    # 7. Two broad green leaves sprouting from root crown
    # Left broad leaf (x=0..7, y=1..10)
    hline(draw, 2, 4, 1, F0)
    px(img, 1, 2, F0)
    hline(draw, 2, 3, 2, F6)
    px(img, 4, 2, F5)
    px(img, 5, 2, F0)

    px(img, 0, 3, F0)
    px(img, 1, 3, F6)
    px(img, 2, 3, F5)
    px(img, 3, 3, F6)
    hline(draw, 4, 5, 3, F4)
    px(img, 6, 3, F0)

    px(img, 0, 4, F0)
    hline(draw, 1, 3, 4, F5)
    px(img, 4, 4, F6)
    px(img, 5, 4, F4)
    px(img, 6, 4, F0)

    px(img, 0, 5, F0)
    px(img, 1, 5, F4)
    hline(draw, 2, 4, 5, F5)
    px(img, 5, 5, F6)
    px(img, 6, 5, F3)
    px(img, 7, 5, F0)

    px(img, 1, 6, F0)
    px(img, 2, 6, F3)
    hline(draw, 3, 4, 6, F4)
    px(img, 5, 6, F5)
    px(img, 6, 6, F3)
    px(img, 7, 6, F0)

    px(img, 1, 7, F0)
    hline(draw, 2, 3, 7, F2)
    hline(draw, 4, 5, 7, F4)
    px(img, 6, 7, F5)
    px(img, 7, 7, F0)

    hline(draw, 2, 3, 8, F0)
    hline(draw, 4, 5, 8, F2)
    px(img, 6, 8, F4)
    px(img, 7, 8, F2)

    # Right broad leaf (x=8..15, y=2..10)
    hline(draw, 11, 13, 2, F0)
    px(img, 10, 3, F0)
    hline(draw, 11, 12, 3, F5)
    px(img, 13, 3, F4)
    px(img, 14, 3, F0)

    px(img, 9, 4, F0)
    hline(draw, 10, 11, 4, F5)
    px(img, 12, 4, F6)
    px(img, 13, 4, F4)
    px(img, 14, 4, F3)
    px(img, 15, 4, F0)

    px(img, 9, 5, F0)
    px(img, 10, 5, F5)
    px(img, 11, 5, F6)
    hline(draw, 12, 13, 5, F4)
    px(img, 14, 5, F2)
    px(img, 15, 5, F0)

    px(img, 8, 6, F0)
    px(img, 9, 6, F4)
    px(img, 10, 6, F5)
    hline(draw, 11, 12, 6, F3)
    hline(draw, 13, 14, 6, F2)
    px(img, 15, 6, F0)

    px(img, 8, 7, F0)
    px(img, 9, 7, F5)
    hline(draw, 10, 11, 7, F3)
    hline(draw, 12, 13, 7, F1)
    px(img, 14, 7, F0)

    px(img, 8, 8, F4)
    px(img, 9, 8, F3)
    hline(draw, 10, 11, 8, F2)
    hline(draw, 12, 13, 8, F0)

    # Stem junction into root crown (y=9..10)
    hline(draw, 4, 5, 9, F0)
    px(img, 6, 9, F3)
    px(img, 7, 9, F4)
    px(img, 8, 9, F3)
    px(img, 9, 9, F2)
    hline(draw, 10, 11, 9, F0)

    px(img, 5, 10, R0)
    px(img, 6, 10, F2)
    px(img, 7, 10, F3)
    px(img, 8, 10, F2)
    px(img, 9, 10, R0)

    return img


def draw_mercury_rocker() -> Image.Image:
    """32x16: A shallow black iron trough sits on two crescent rockers,
    with a bright silver pool in its open top and a thick pouring lip at one end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A0, A1 = PAL["asphalt"][0], PAL["asphalt"][1]
    K0, K1, K2, K3, K4, K5 = PAL["kuro"][:6]
    M1, M2, M3, M4, M5 = PAL["coolwhite"][:5]
    M6 = PAL["white"][6]

    # 1. Soft opaque contact shadows beneath the two crescent rockers
    for ox in (0, 12):
        px(img, 5 + ox, 14, A1)
        hline(draw, 10 + ox, 11 + ox, 14, A1)
        px(img, 5 + ox, 15, A1)
        hline(draw, 6 + ox, 10 + ox, 15, A0)
        px(img, 11 + ox, 15, A1)

    # 2. Two crescent rockers (left x=3..12, right x=15..24, y=10..14)
    # Left crescent rocker
    px(img, 3, 10, K0)
    px(img, 4, 10, K4)
    px(img, 7, 10, K0)
    px(img, 8, 10, K2)
    px(img, 9, 10, K0)
    px(img, 11, 10, K3)
    px(img, 12, 10, K0)

    px(img, 3, 11, K0)
    px(img, 4, 11, K4)
    px(img, 5, 11, K3)
    px(img, 6, 11, K0)
    px(img, 7, 11, K2)
    px(img, 8, 11, K3)
    px(img, 9, 11, K1)
    px(img, 10, 11, K0)
    px(img, 11, 11, K2)
    px(img, 12, 11, K0)

    px(img, 4, 12, K0)
    hline(draw, 5, 7, 12, K3)
    hline(draw, 8, 9, 12, K2)
    px(img, 10, 12, K1)
    px(img, 11, 12, K0)

    px(img, 5, 13, K0)
    hline(draw, 6, 8, 13, K2)
    px(img, 9, 13, K1)
    px(img, 10, 13, K0)

    hline(draw, 6, 9, 14, K0)

    # Right crescent rocker (shaded slightly darker on right side)
    px(img, 15, 10, K0)
    px(img, 16, 10, K3)
    px(img, 19, 10, K0)
    px(img, 20, 10, K2)
    px(img, 21, 10, K0)
    px(img, 23, 10, K2)
    px(img, 24, 10, K0)

    px(img, 15, 11, K0)
    px(img, 16, 11, K3)
    px(img, 17, 11, K2)
    px(img, 18, 11, K0)
    hline(draw, 19, 20, 11, K2)
    px(img, 21, 11, K1)
    px(img, 22, 11, K0)
    px(img, 23, 11, K2)
    px(img, 24, 11, K0)

    px(img, 16, 12, K0)
    px(img, 17, 12, K3)
    hline(draw, 18, 20, 12, K2)
    hline(draw, 21, 22, 12, K1)
    px(img, 23, 12, K0)

    px(img, 17, 13, K0)
    px(img, 18, 13, K2)
    hline(draw, 19, 21, 13, K1)
    px(img, 22, 13, K0)

    hline(draw, 18, 21, 14, K0)

    # 3. Shallow black iron trough & thick pouring lip (right end x=25..30)
    hline(draw, 3, 24, 1, K0)

    px(img, 2, 2, K0)
    hline(draw, 3, 14, 2, K4)
    hline(draw, 15, 24, 2, K3)
    hline(draw, 25, 28, 2, K0)

    # Row y=3: left rim, inner wall, silver pool upper meniscus, pouring lip back cheek
    px(img, 1, 3, K0)
    px(img, 2, 3, K5)
    px(img, 3, 3, K4)
    px(img, 4, 3, K1)  # inner left wall depth
    px(img, 5, 3, M2)
    hline(draw, 6, 7, 3, M4)
    hline(draw, 8, 14, 3, M5)
    hline(draw, 15, 20, 3, M4)
    hline(draw, 21, 23, 3, M3)
    px(img, 24, 3, K1)  # inner throat corner
    hline(draw, 25, 27, 3, K4)
    px(img, 28, 3, K3)
    px(img, 29, 3, K0)

    # Row y=4: silver pool core + bright specular streak + pouring channel stream
    px(img, 1, 4, K0)
    px(img, 2, 4, K4)
    px(img, 3, 4, K3)
    px(img, 4, 4, K1)
    px(img, 5, 4, M3)
    hline(draw, 6, 8, 4, M5)
    hline(draw, 9, 14, 4, M6)  # bright specular reflection
    hline(draw, 15, 19, 4, M5)
    hline(draw, 20, 22, 4, M4)
    hline(draw, 23, 25, 4, M5)  # mercury necking into lip
    px(img, 26, 4, M4)
    px(img, 27, 4, M3)
    px(img, 28, 4, K2)  # open iron lip channel tip
    px(img, 29, 4, K3)
    px(img, 30, 4, K0)

    # Row y=5: silver pool lower convex edge + thick pouring lip front cheek top
    px(img, 1, 5, K0)
    px(img, 2, 5, K4)
    px(img, 3, 5, K3)
    px(img, 4, 5, K1)
    px(img, 5, 5, M1)
    hline(draw, 6, 8, 5, M3)
    hline(draw, 9, 16, 5, M4)
    hline(draw, 17, 21, 5, M3)
    hline(draw, 22, 23, 5, M2)
    px(img, 24, 5, K2)
    hline(draw, 25, 27, 5, K5)
    hline(draw, 28, 29, 5, K4)
    px(img, 30, 5, K0)

    # Row y=6: front rim top plane + thick pouring lip upper wall
    px(img, 1, 6, K0)
    hline(draw, 2, 11, 6, K5)
    hline(draw, 12, 20, 6, K4)
    hline(draw, 21, 25, 6, K3)
    hline(draw, 26, 28, 6, K4)
    px(img, 29, 6, K3)
    px(img, 30, 6, K0)

    # Row y=7: shallow trough front iron face + rivets + thick pouring lip lower wall
    px(img, 1, 7, K0)
    hline(draw, 2, 10, 7, K3)
    px(img, 5, 7, K4)  # iron rivet highlight
    hline(draw, 11, 20, 7, K2)
    px(img, 21, 7, K3)  # iron rivet highlight
    hline(draw, 22, 25, 7, K2)
    hline(draw, 26, 28, 7, K2)
    px(img, 29, 7, K1)
    px(img, 30, 7, K0)

    # Row y=8: lower trough belly + thick pouring lip rounded chin outline
    px(img, 2, 8, K0)
    hline(draw, 3, 9, 8, K2)
    hline(draw, 10, 25, 8, K1)
    hline(draw, 26, 29, 8, K0)

    # Row y=9: shallow trough bottom outline
    hline(draw, 3, 25, 9, K0)

    return img


def draw_sulfur_crust_pot() -> Image.Image:
    """16x16: A squat brown earthenware pot has a wide black mouth and
    a thick lemon-yellow sulfur crust spilling over one side in blunt lobes."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A0, A1 = PAL["asphalt"][0], PAL["asphalt"][1]
    W0, W1, W2, W3, W4, W5, W6 = PAL["wood"]
    K0, K1 = PAL["kuro"][:2]
    Y0, Y1, Y2, Y3, Y4, Y5 = PAL["yellow"]

    # 1. Soft opaque contact shadow
    px(img, 3, 14, A1)
    hline(draw, 11, 12, 14, A1)
    px(img, 3, 15, A1)
    hline(draw, 4, 11, 15, A0)
    px(img, 12, 15, A1)

    # 2. Squat brown earthenware pot & wide black mouth (x=1..13, y=1..14)
    hline(draw, 4, 10, 1, W0)

    hline(draw, 2, 3, 2, W0)
    hline(draw, 4, 6, 2, W6)
    hline(draw, 7, 10, 2, W5)
    hline(draw, 11, 12, 2, W0)

    px(img, 2, 3, W0)
    px(img, 3, 3, W6)
    hline(draw, 4, 8, 3, K0)
    px(img, 9, 3, K1)
    px(img, 10, 3, W4)
    px(img, 11, 3, W4)
    px(img, 12, 3, W0)

    px(img, 1, 4, W0)
    px(img, 2, 4, W6)
    hline(draw, 3, 7, 4, K0)
    px(img, 8, 4, K1)
    hline(draw, 9, 10, 4, K1)
    px(img, 11, 4, W4)
    px(img, 12, 4, W3)
    px(img, 13, 4, W0)

    px(img, 1, 5, W0)
    px(img, 2, 5, W6)
    px(img, 3, 5, W5)
    hline(draw, 4, 8, 5, K0)
    px(img, 9, 5, K1)
    hline(draw, 10, 11, 5, W4)
    px(img, 12, 5, W3)
    px(img, 13, 5, W0)

    px(img, 2, 6, W0)
    hline(draw, 3, 5, 6, W6)
    hline(draw, 6, 9, 6, W5)
    hline(draw, 10, 11, 6, W4)
    px(img, 12, 6, W0)

    # Squat neck crease & bulbous belly (y=7..14)
    px(img, 1, 7, W0)
    px(img, 2, 7, W4)
    hline(draw, 3, 5, 7, W3)
    hline(draw, 6, 9, 7, W2)
    hline(draw, 10, 12, 7, W1)
    px(img, 13, 7, W0)

    px(img, 1, 8, W0)
    px(img, 2, 8, W5)
    hline(draw, 3, 5, 8, W6)
    hline(draw, 6, 8, 8, W4)
    hline(draw, 9, 10, 8, W3)
    hline(draw, 11, 12, 8, W2)
    px(img, 13, 8, W0)

    px(img, 1, 9, W0)
    px(img, 2, 9, W5)
    hline(draw, 3, 4, 9, W6)
    hline(draw, 5, 6, 9, W5)
    hline(draw, 7, 8, 9, W4)
    hline(draw, 9, 10, 9, W3)
    hline(draw, 11, 12, 9, W2)
    px(img, 13, 9, W0)

    px(img, 1, 10, W0)
    px(img, 2, 10, W4)
    hline(draw, 3, 4, 10, W5)
    hline(draw, 5, 7, 10, W4)
    hline(draw, 8, 10, 10, W2)
    hline(draw, 11, 12, 10, W1)
    px(img, 13, 10, W0)

    px(img, 1, 11, W0)
    px(img, 2, 11, W3)
    hline(draw, 3, 5, 11, W4)
    hline(draw, 6, 8, 11, W3)
    hline(draw, 9, 12, 11, W1)
    px(img, 13, 11, W0)

    px(img, 2, 12, W0)
    hline(draw, 3, 5, 12, W3)
    hline(draw, 6, 7, 12, W2)
    hline(draw, 8, 11, 12, W1)
    px(img, 12, 12, W0)

    px(img, 3, 13, W0)
    hline(draw, 4, 6, 13, W2)
    hline(draw, 7, 9, 13, W1)
    hline(draw, 10, 11, 13, W0)

    hline(draw, 4, 10, 14, W0)

    # 3. Thick lemon-yellow sulfur crust spilling over right side in blunt lobes
    # Upper rim mound & back-right blunt lobe (y=2..4)
    hline(draw, 10, 13, 2, Y0)

    px(img, 10, 3, Y0)
    hline(draw, 11, 12, 3, Y5)
    px(img, 13, 3, Y4)
    px(img, 14, 3, Y0)

    px(img, 9, 4, Y0)
    px(img, 10, 4, Y5)
    hline(draw, 11, 12, 4, Y4)
    px(img, 13, 4, Y2)
    px(img, 14, 4, Y0)

    # Thick middle swell & far-right blunt lobe (x=11..15, y=5..9)
    px(img, 9, 5, Y0)
    px(img, 10, 5, Y5)
    hline(draw, 11, 13, 5, Y4)
    px(img, 14, 5, Y3)
    px(img, 15, 5, Y0)

    # Front-right blunt lobe (x=7..11, y=6..11) + far-right blunt lobe body
    px(img, 7, 6, Y0)
    hline(draw, 8, 9, 6, Y5)
    px(img, 10, 6, Y4)
    px(img, 11, 6, Y2)  # crease separating lobes
    px(img, 12, 6, Y5)
    px(img, 13, 6, Y4)
    px(img, 14, 6, Y3)
    px(img, 15, 6, Y0)

    px(img, 7, 7, Y0)
    px(img, 8, 7, Y5)
    hline(draw, 9, 10, 7, Y4)
    px(img, 11, 7, Y0)  # division outline between blunt lobes
    hline(draw, 12, 13, 7, Y4)
    px(img, 14, 7, Y2)
    px(img, 15, 7, Y0)

    px(img, 7, 8, Y0)
    hline(draw, 8, 9, 8, Y4)
    px(img, 10, 8, Y3)
    px(img, 11, 8, Y0)
    px(img, 12, 8, Y3)
    px(img, 13, 8, Y2)
    px(img, 14, 8, Y1)
    px(img, 15, 8, Y0)

    px(img, 7, 9, Y0)
    px(img, 8, 9, Y4)
    px(img, 9, 9, Y3)
    px(img, 10, 9, Y2)
    px(img, 11, 9, Y0)
    hline(draw, 12, 14, 9, Y0)  # blunt rounded bottom of far-right lobe

    px(img, 7, 10, Y0)
    hline(draw, 8, 9, 10, Y2)
    px(img, 10, 10, Y1)
    px(img, 11, 10, Y0)
    px(img, 12, 10, W1)  # shadow cast by far-right lobe

    px(img, 7, 11, W1)
    hline(draw, 8, 10, 11, Y0)  # blunt rounded bottom of front-right lobe
    hline(draw, 8, 10, 12, W1)  # shadow cast on pot wall beneath front lobe

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-mandrake-root-pot", (16, 32), draw_mandrake_root_pot()),
        ("fa-mercury-rocker", (32, 16), draw_mercury_rocker()),
        ("fa-sulfur-crust-pot", (16, 16), draw_sulfur_crust_pot()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()