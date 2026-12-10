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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def draw_slipper_bath_flask() -> Image.Image:
    """32x32 upright teal-glass slipper potion bottle with cork stopper, upturned pointed toe, flat sole, and amber liquid."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    teal = PAL["teal"]
    glass = PAL["glass"]
    white = PAL["white"]
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the flat slipper sole
    put(img, 4, 28, asphalt[1])
    hline(img, 11, 12, 28, asphalt[0])
    put(img, 23, 28, asphalt[1])
    hline(img, 4, 24, 29, asphalt[1])
    hline(img, 5, 22, 29, asphalt[0])
    hline(img, 6, 21, 30, asphalt[1])

    # 2. Cork stopper in 3/4 view (oval top plane + cylindrical side entering neck)
    hline(img, 8, 12, 2, cedar[0])

    put(img, 7, 3, cedar[0])
    hline(img, 8, 10, 3, cedar[6])
    hline(img, 11, 12, 3, cedar[5])
    put(img, 13, 3, cedar[0])

    put(img, 7, 4, cedar[0])
    put(img, 8, 4, cedar[5])
    put(img, 9, 4, cedar[6])
    put(img, 10, 4, cedar[4])  # cork pore texture
    put(img, 11, 4, cedar[5])
    put(img, 12, 4, cedar[4])
    put(img, 13, 4, cedar[0])

    put(img, 6, 5, teal[0])
    put(img, 7, 5, cedar[0])
    put(img, 8, 5, cedar[4])
    put(img, 9, 5, cedar[3])
    put(img, 10, 5, cedar[3])
    put(img, 11, 5, cedar[2])
    put(img, 12, 5, cedar[1])
    put(img, 13, 5, cedar[0])
    put(img, 14, 5, teal[0])

    # 3. Wide flared apothecary bottle mouth / glass rim around cork base
    put(img, 5, 6, teal[0])
    put(img, 6, 6, white[6])
    put(img, 7, 6, teal[5])
    put(img, 8, 6, cedar[3])
    put(img, 9, 6, cedar[3])
    put(img, 10, 6, cedar[2])
    put(img, 11, 6, cedar[2])
    put(img, 12, 6, cedar[1])
    put(img, 13, 6, teal[4])
    put(img, 14, 6, teal[2])
    put(img, 15, 6, teal[0])

    put(img, 5, 7, teal[0])
    put(img, 6, 7, teal[5])
    put(img, 7, 7, glass[6])
    put(img, 8, 7, white[6])
    put(img, 9, 7, teal[5])
    put(img, 10, 7, teal[4])
    put(img, 11, 7, teal[4])
    put(img, 12, 7, teal[3])
    put(img, 13, 7, teal[2])
    put(img, 14, 7, teal[1])
    put(img, 15, 7, teal[0])

    # Cork bottom refracted inside neck collar
    put(img, 6, 8, teal[0])
    put(img, 7, 8, teal[3])
    put(img, 8, 8, teal[4])
    put(img, 9, 8, moss[3])
    put(img, 10, 8, moss[2])
    put(img, 11, 8, moss[2])
    put(img, 12, 8, teal[2])
    put(img, 13, 8, teal[1])
    put(img, 14, 8, teal[0])

    # 4. Upright cylindrical bottle neck at slipper ankle/heel
    for y in range(9, 13):
        put(img, 6, y, teal[0])
        put(img, 7, y, teal[4])
        put(img, 8, y, glass[6] if y in (9, 10) else teal[5])
        put(img, 9, y, teal[3])
        put(img, 10, y, teal[3])
        put(img, 11, y, teal[2])
        put(img, 12, y, glass[3])
        put(img, 13, y, teal[1])
        put(img, 14, y, teal[0])
    put(img, 8, 10, white[6])

    # 5. Upper slipper body (heel + sloping 3/4 vamp top plane) & curled pointed toe
    # y = 13
    row13 = [
        teal[0], teal[3], teal[5], teal[4], teal[3], teal[3],
        teal[2], glass[3], teal[2], teal[3], teal[0],
    ]
    for i, c in enumerate(row13):
        put(img, 5 + i, 13, c)
    hline(img, 25, 26, 13, teal[0])

    # y = 14
    row14 = [
        teal[0], teal[4], white[6], teal[4], teal[3], teal[2],
        glass[3], teal[3], teal[4], teal[5], teal[4], teal[0],
    ]
    for i, c in enumerate(row14):
        put(img, 5 + i, 14, c)
    put(img, 24, 14, teal[0])  # inward slipper curl hook tip
    put(img, 25, 14, white[6])
    put(img, 26, 14, teal[4])
    put(img, 27, 14, teal[0])

    # y = 15
    row15 = [
        teal[0], teal[3], teal[5], glass[6], teal[3], teal[2], glass[3],
        teal[2], teal[3], teal[4], teal[5], glass[6], teal[5], teal[3], teal[0],
    ]
    for i, c in enumerate(row15):
        put(img, 4 + i, 15, c)
    put(img, 25, 15, teal[0])
    put(img, 26, 15, teal[5])
    put(img, 27, 15, teal[3])
    put(img, 28, 15, teal[0])

    # y = 16
    row16 = [
        teal[0], teal[4], white[6], teal[4], teal[3], teal[2], glass[2], glass[3],
        teal[2], teal[3], teal[4], teal[5], glass[6], white[6], teal[4], teal[0],
    ]
    for i, c in enumerate(row16):
        put(img, 4 + i, 16, c)
    put(img, 25, 16, teal[0])
    put(img, 26, 16, glass[6])
    put(img, 27, 16, teal[3])
    put(img, 28, 16, teal[2])
    put(img, 29, 16, teal[0])

    # y = 17
    row17 = [
        teal[0], teal[4], white[6], teal[3], teal[2], glass[3], glass[2], glass[3], teal[2],
        teal[2], teal[3], teal[4], teal[5], teal[5], glass[6], teal[5], teal[3], teal[0],
    ]
    for i, c in enumerate(row17):
        put(img, 4 + i, 17, c)
    put(img, 25, 17, teal[0])
    put(img, 26, 17, teal[5])
    put(img, 27, 17, teal[3])
    put(img, 28, 17, teal[1])
    put(img, 29, 17, teal[0])

    # y = 18
    row18 = [
        teal[0], teal[4], glass[6], teal[3], teal[2], teal[3], teal[3], teal[3], teal[3],
        teal[3], teal[3], teal[3], teal[4], teal[4], teal[5], glass[6], teal[5], teal[4], teal[0],
    ]
    for i, c in enumerate(row18):
        put(img, 4 + i, 18, c)
    put(img, 24, 18, teal[0])
    put(img, 25, 18, teal[4])
    put(img, 26, 18, teal[3])
    put(img, 27, 18, teal[2])
    put(img, 28, 18, teal[1])
    put(img, 29, 18, teal[0])

    # 6. Lower half filled with glowing amber liquid (3/4 meniscus top plane + deep amber volume)
    # y = 19: saddle crease at x=23 + back edge of amber meniscus
    put(img, 4, 19, teal[0])
    put(img, 5, 19, teal[4])
    put(img, 6, 19, teal[5])
    hline(img, 7, 14, 19, orange[3])
    hline(img, 15, 21, 19, orange[2])
    put(img, 22, 19, teal[4])
    put(img, 23, 19, teal[0])
    put(img, 24, 19, teal[4])
    put(img, 25, 19, orange[3])
    put(img, 26, 19, orange[2])
    put(img, 27, 19, teal[2])
    put(img, 28, 19, teal[1])
    put(img, 29, 19, teal[0])

    # y = 20: bright 3/4 elliptical top plane of amber liquid
    put(img, 4, 20, teal[0])
    put(img, 5, 20, teal[4])
    put(img, 6, 20, yellow[5])
    hline(img, 7, 15, 20, yellow[4])
    hline(img, 16, 22, 20, orange[4])
    put(img, 23, 20, orange[3])
    hline(img, 24, 25, 20, orange[4])
    put(img, 26, 20, orange[3])
    put(img, 27, 20, teal[2])
    put(img, 28, 20, teal[1])
    put(img, 29, 20, teal[0])

    # y = 21: luminous front meniscus rim against glass wall
    put(img, 4, 21, teal[0])
    put(img, 5, 21, teal[4])
    put(img, 6, 21, white[6])
    hline(img, 7, 13, 21, yellow[5])
    hline(img, 14, 20, 21, orange[5])
    hline(img, 21, 25, 21, orange[4])
    put(img, 26, 21, orange[2])
    put(img, 27, 21, teal[2])
    put(img, 28, 21, teal[1])
    put(img, 29, 21, teal[0])

    # y = 22
    put(img, 4, 22, teal[0])
    put(img, 5, 22, teal[3])
    put(img, 6, 22, yellow[5])
    hline(img, 7, 13, 22, orange[4])
    hline(img, 14, 20, 22, orange[3])
    put(img, 20, 22, yellow[5])  # rising potion bubble
    hline(img, 21, 25, 22, orange[2])
    put(img, 26, 22, orange[1])
    put(img, 27, 22, teal[1])
    put(img, 28, 22, teal[0])

    # y = 23
    put(img, 4, 23, teal[0])
    put(img, 5, 23, teal[3])
    put(img, 6, 23, orange[5])
    hline(img, 7, 12, 23, orange[4])
    put(img, 11, 23, yellow[5])  # rising potion bubble
    hline(img, 13, 19, 23, orange[3])
    hline(img, 20, 24, 23, orange[2])
    put(img, 25, 23, orange[1])
    put(img, 26, 23, teal[2])
    put(img, 27, 23, teal[1])
    put(img, 28, 23, teal[0])

    # y = 24
    put(img, 4, 24, teal[0])
    put(img, 5, 24, teal[3])
    hline(img, 6, 10, 24, orange[3])
    hline(img, 11, 18, 24, orange[2])
    put(img, 16, 24, orange[5])  # tiny deep bubble
    hline(img, 19, 24, 24, orange[1])
    put(img, 25, 24, teal[2])
    put(img, 26, 24, teal[1])
    put(img, 27, 24, teal[0])

    # y = 25
    put(img, 5, 25, teal[0])
    put(img, 6, 25, teal[3])
    hline(img, 7, 12, 25, orange[2])
    hline(img, 13, 21, 25, orange[1])
    hline(img, 22, 23, 25, orange[0])
    put(img, 24, 25, teal[2])
    put(img, 25, 25, teal[1])
    put(img, 26, 25, teal[0])

    # 7. Thick flat glass slipper sole (with subtle heel & forefoot sole profile)
    put(img, 5, 26, teal[0])
    put(img, 6, 26, teal[4])
    hline(img, 7, 14, 26, teal[3])
    hline(img, 15, 21, 26, teal[2])
    hline(img, 22, 23, 26, teal[1])
    put(img, 24, 26, teal[0])

    put(img, 5, 27, teal[0])
    hline(img, 6, 9, 27, teal[4])
    put(img, 10, 27, teal[2])
    hline(img, 11, 12, 27, teal[0])
    hline(img, 13, 18, 27, teal[3])
    hline(img, 19, 21, 27, teal[2])
    put(img, 22, 27, teal[1])
    put(img, 23, 27, teal[0])

    hline(img, 5, 10, 28, teal[0])
    hline(img, 13, 22, 28, teal[0])

    return img


def draw_split_lotus_root() -> Image.Image:
    """32x16 pale-beige lotus root cut in half with ivory cut face showing ring of dark round holes, whole second segment behind."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    cream = PAL["cream"]
    white = PAL["white"]
    soil = PAL["soil"]
    earth = PAL["earth"]
    darkwood = PAL["darkwood"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under both segments
    put(img, 3, 10, asphalt[1])
    hline(img, 4, 11, 10, asphalt[0])
    put(img, 4, 11, asphalt[1])
    hline(img, 5, 12, 11, asphalt[0])
    put(img, 13, 11, asphalt[1])

    put(img, 13, 12, asphalt[1])
    hline(img, 14, 18, 12, asphalt[0])
    put(img, 15, 13, asphalt[1])
    hline(img, 16, 19, 13, asphalt[0])

    put(img, 18, 14, asphalt[1])
    hline(img, 19, 20, 14, asphalt[0])
    hline(img, 27, 28, 14, asphalt[0])
    put(img, 29, 14, asphalt[1])
    put(img, 19, 15, asphalt[1])
    hline(img, 20, 27, 15, asphalt[0])
    put(img, 28, 15, asphalt[1])

    # 2. Back whole lotus-root segment (x=1..13, y=1..10) + far-left knobby fibrous node
    put(img, 2, 3, soil[1])
    put(img, 1, 4, soil[0])
    put(img, 2, 4, earth[3])
    put(img, 3, 4, soil[2])
    put(img, 1, 5, soil[0])
    put(img, 2, 5, soil[2])
    put(img, 3, 5, soil[1])
    put(img, 1, 6, soil[0])
    put(img, 2, 6, soil[1])
    put(img, 3, 6, soil[0])
    put(img, 2, 7, soil[0])

    hline(img, 6, 10, 1, cream[0])

    hline(img, 4, 5, 2, cream[0])
    hline(img, 6, 9, 2, cream[6])
    put(img, 10, 2, cream[5])
    hline(img, 11, 12, 2, cream[0])

    put(img, 3, 3, soil[1])
    hline(img, 4, 10, 3, cream[5])
    put(img, 11, 3, cream[4])
    put(img, 12, 3, cream[3])
    put(img, 13, 3, soil[1])

    hline(img, 4, 10, 4, cream[4])
    put(img, 7, 4, cream[5])
    hline(img, 11, 12, 4, cream[3])

    hline(img, 4, 11, 5, cream[3])
    put(img, 6, 5, cream[2])  # natural longitudinal lotus-skin mark
    put(img, 9, 5, cream[4])

    hline(img, 4, 11, 6, cream[3])
    put(img, 8, 6, cream[2])
    put(img, 10, 6, cream[2])

    put(img, 3, 7, soil[1])
    hline(img, 4, 11, 7, cream[2])
    put(img, 7, 7, earth[4])

    put(img, 3, 8, soil[0])
    put(img, 4, 8, cream[1])
    hline(img, 5, 11, 8, cream[2])
    hline(img, 9, 10, 8, cream[1])

    put(img, 4, 9, soil[0])
    hline(img, 5, 10, 9, cream[1])
    put(img, 11, 9, earth[1])

    hline(img, 5, 11, 10, soil[0])

    # 3. Pinched dark knobby middle joint between back whole segment and front half-segment
    hline(img, 13, 14, 2, soil[1])
    put(img, 13, 3, soil[1])
    put(img, 14, 3, earth[2])
    put(img, 12, 4, soil[1])
    put(img, 13, 4, soil[2])
    put(img, 12, 5, soil[0])
    put(img, 13, 5, soil[1])
    put(img, 12, 6, soil[1])
    put(img, 13, 6, soil[2])
    put(img, 12, 7, soil[0])
    put(img, 13, 7, soil[1])
    hline(img, 12, 13, 8, soil[1])
    hline(img, 12, 13, 9, soil[0])
    hline(img, 12, 13, 10, soil[0])

    # 4. Foreground cut half-segment pale-beige barrel (curved 3/4 top plane y=1..3 & side belly x=13..20)
    hline(img, 16, 23, 1, cream[0])

    put(img, 15, 2, cream[0])
    hline(img, 16, 21, 2, cream[6])
    hline(img, 22, 24, 2, cream[5])
    put(img, 25, 2, cream[0])

    put(img, 14, 3, cream[4])
    hline(img, 15, 22, 3, cream[5])
    hline(img, 23, 25, 3, cream[4])
    put(img, 26, 3, cream[3])
    put(img, 27, 3, cream[0])

    hline(img, 14, 19, 4, cream[4])
    put(img, 17, 4, cream[5])
    put(img, 20, 4, cream[3])
    put(img, 27, 4, cream[2])
    put(img, 28, 4, soil[1])

    put(img, 14, 5, cream[3])
    hline(img, 15, 18, 5, cream[4])
    put(img, 16, 5, cream[3])

    hline(img, 13, 18, 6, cream[3])

    put(img, 13, 7, cream[2])
    hline(img, 14, 17, 7, cream[3])
    put(img, 15, 7, cream[2])

    hline(img, 13, 17, 8, cream[2])

    put(img, 13, 9, cream[1])
    hline(img, 14, 17, 9, cream[2])
    put(img, 15, 9, earth[4])

    put(img, 13, 10, soil[1])
    hline(img, 14, 17, 10, cream[1])

    put(img, 14, 11, soil[0])
    hline(img, 15, 16, 11, cream[1])
    put(img, 17, 11, earth[1])

    put(img, 15, 12, soil[0])
    put(img, 16, 12, soil[1])
    hline(img, 17, 18, 12, cream[1])

    hline(img, 17, 18, 13, soil[0])

    # 5. Forward-facing ivory cut face (x=18..29, y=4..14)
    # Thin outer tan skin rim framing the cut face
    hline(img, 21, 24, 4, cream[2])
    hline(img, 25, 26, 4, cream[1])

    hline(img, 19, 20, 5, cream[2])
    put(img, 27, 5, earth[2])
    put(img, 28, 5, soil[1])

    put(img, 19, 6, cream[2])
    put(img, 28, 6, soil[1])

    put(img, 18, 7, cream[2])
    put(img, 18, 8, cream[2])
    put(img, 18, 9, cream[1])
    put(img, 18, 10, cream[1])
    put(img, 18, 11, earth[1])

    put(img, 29, 7, soil[1])
    put(img, 29, 8, soil[1])
    put(img, 29, 9, soil[0])
    put(img, 29, 10, soil[0])
    put(img, 29, 11, soil[0])

    put(img, 19, 12, earth[1])
    put(img, 28, 12, soil[0])

    put(img, 19, 13, soil[0])
    put(img, 20, 13, soil[1])
    hline(img, 27, 28, 13, soil[0])

    hline(img, 21, 26, 14, soil[0])

    # Crisp directional ivory flesh interior
    ivory_spans = {
        5: (21, 26),
        6: (20, 27),
        7: (19, 28),
        8: (19, 28),
        9: (19, 28),
        10: (19, 28),
        11: (19, 28),
        12: (20, 27),
        13: (21, 26),
    }
    for y, (x_start, x_end) in ivory_spans.items():
        for x in range(x_start, x_end + 1):
            d = x + y
            if d <= 31:
                c = white[6]
            elif d <= 35:
                c = cream[6]
            elif d <= 38:
                c = white[5]
            else:
                c = cream[5]
            put(img, x, y, c)

    # Ring of 6 distinct round 2x2 dark lotus-canal holes + central hole
    def draw_hole_2x2(hx: int, hy: int) -> None:
        put(img, hx, hy, darkwood[0])
        put(img, hx + 1, hy, soil[0])
        put(img, hx, hy + 1, soil[1])
        put(img, hx + 1, hy + 1, soil[2])

    ring_holes = [
        (23, 6),   # top
        (20, 7),   # upper-left
        (26, 7),   # upper-right
        (20, 10),  # lower-left
        (26, 10),  # lower-right
        (23, 11),  # bottom
    ]
    for hx, hy in ring_holes:
        draw_hole_2x2(hx, hy)

    # Central canal hole
    put(img, 23, 9, darkwood[0])
    put(img, 24, 9, soil[1])

    # Crisp ivory spoke highlights around central hole for unmistakable 1x readability
    for px, py in [(22, 8), (23, 8), (24, 8), (25, 8), (22, 9), (23, 10)]:
        put(img, px, py, white[6])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-slipper-bath-flask", (32, 32), draw_slipper_bath_flask()),
        ("fa-split-lotus-root", (32, 16), draw_split_lotus_root()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()