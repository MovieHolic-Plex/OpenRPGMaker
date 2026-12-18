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
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), c)


def hline(img: Image.Image, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, c)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, c)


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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def build_rain_gauge() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PAL["orange"]
    gls = PAL["glass"]
    cwh = PAL["coolwhite"]
    blu = PAL["blue"]
    brs = PAL["yellow"]
    grn = PAL["green"]
    shd = PAL["asphalt"]

    # Soft opaque contact shadow under the heavy green foot
    hline(img, 5, 26, 29, shd[1])
    hline(img, 6, 25, 29, shd[0])
    hline(img, 6, 25, 30, shd[1])
    hline(img, 8, 23, 30, shd[0])

    # Heavy green cast-iron foot back rim
    hline(img, 7, 24, 26, grn[0])
    hline(img, 8, 13, 26, grn[4])
    hline(img, 14, 19, 26, grn[3])
    hline(img, 20, 23, 26, grn[2])

    # Upper socket collar side walls behind glass base
    px(img, 8, 24, grn[0])
    px(img, 9, 24, grn[4])
    px(img, 22, 24, grn[2])
    px(img, 23, 24, grn[0])

    # Clear upright cylinder (x=9..22, y=10..24)
    for y in range(10, 25):
        px(img, 9, y, gls[0])
        px(img, 22, y, gls[0])

    # Air gap at top of cylinder (y=10) showing glass walls and copper spout tip
    px(img, 10, 10, gls[4])
    px(img, 11, 10, cwh[5])
    hline(img, 12, 13, 10, gls[5])
    px(img, 14, 10, cop[3])
    px(img, 15, 10, cop[2])
    px(img, 16, 10, cop[2])
    px(img, 17, 10, cop[1])
    hline(img, 18, 19, 10, gls[3])
    hline(img, 20, 21, 10, gls[2])

    # Blue water column and 3/4 top meniscus (y=11..24)
    px(img, 10, 11, gls[5])
    hline(img, 11, 16, 11, blu[4])
    hline(img, 17, 20, 11, blu[3])
    px(img, 21, 11, gls[3])

    px(img, 10, 12, blu[5])
    hline(img, 11, 12, 12, cwh[5])
    hline(img, 13, 16, 12, blu[5])
    hline(img, 17, 19, 12, blu[4])
    px(img, 20, 12, blu[3])
    px(img, 21, 12, gls[2])

    for y in range(13, 25):
        px(img, 10, y, gls[4])
        px(img, 11, y, cwh[4])
        px(img, 12, y, blu[5])
        hline(img, 13, 14, y, blu[4])
        hline(img, 15, 17, y, blu[3])
        hline(img, 18, 19, y, blu[2])
        px(img, 20, y, blu[1])
        px(img, 21, y, gls[2])

    # Three broad brass bands wrapping across front with 1px 3/4 curvature
    for yb in (12, 16, 20):
        for x in range(9, 23):
            dy = 1 if 12 <= x <= 19 else 0
            yt = yb + dy
            yb2 = yt + 1
            if x in (9, 22):
                px(img, x, yt, brs[0])
                px(img, x, yb2, brs[0])
            elif x == 10:
                px(img, x, yt, brs[3])
                px(img, x, yb2, brs[2])
            elif x in (11, 12):
                px(img, x, yt, brs[5])
                px(img, x, yb2, brs[4])
            elif 13 <= x <= 15:
                px(img, x, yt, brs[4])
                px(img, x, yb2, brs[1] if x == 15 else brs[3])
            elif 16 <= x <= 18:
                px(img, x, yt, brs[3])
                px(img, x, yb2, brs[2])
            elif x in (19, 20):
                px(img, x, yt, brs[2])
                px(img, x, yb2, brs[1])
            else:
                px(img, x, yt, brs[1])
                px(img, x, yb2, brs[1])

    # Heavy green foot upper collar and broad stepped plinth (y=25..29)
    px(img, 8, 25, grn[0])
    hline(img, 9, 10, 25, grn[3])
    hline(img, 11, 14, 25, grn[4])
    hline(img, 15, 18, 25, grn[3])
    hline(img, 19, 20, 25, grn[2])
    hline(img, 21, 22, 25, grn[1])
    px(img, 23, 25, grn[0])

    px(img, 8, 26, grn[0])
    hline(img, 9, 12, 26, grn[3])
    hline(img, 13, 17, 26, grn[2])
    hline(img, 18, 22, 26, grn[1])
    px(img, 23, 26, grn[0])

    # Lower broad plinth top plane & front face
    px(img, 5, 27, grn[0])
    hline(img, 6, 9, 27, grn[5])
    hline(img, 10, 15, 27, grn[4])
    hline(img, 16, 20, 27, grn[3])
    hline(img, 21, 25, 27, grn[2])
    px(img, 26, 27, grn[0])

    hline(img, 5, 6, 28, grn[0])
    hline(img, 7, 11, 28, grn[3])
    hline(img, 12, 17, 28, grn[2])
    hline(img, 18, 24, 28, grn[1])
    hline(img, 25, 26, 28, grn[0])
    px(img, 9, 28, grn[4])
    px(img, 15, 28, grn[3])
    px(img, 21, 28, grn[2])

    hline(img, 7, 24, 29, grn[0])

    # Wide copper funnel (y=1..9): elliptical 3/4 opening + tapered cone
    hline(img, 9, 22, 1, cop[0])

    hline(img, 6, 8, 2, cop[0])
    hline(img, 9, 12, 2, cop[1])
    hline(img, 13, 16, 2, cop[2])
    hline(img, 17, 19, 2, cop[3])
    hline(img, 20, 22, 2, cop[4])
    hline(img, 23, 25, 2, cop[0])

    hline(img, 4, 5, 3, cop[0])
    px(img, 6, 3, cop[4])
    hline(img, 7, 11, 3, cop[1])
    hline(img, 12, 15, 3, cop[2])
    hline(img, 16, 19, 3, cop[3])
    hline(img, 20, 22, 3, cop[4])
    hline(img, 23, 24, 3, cop[5])
    px(img, 25, 3, cop[3])
    hline(img, 26, 27, 3, cop[0])

    px(img, 4, 4, cop[0])
    px(img, 5, 4, cop[5])
    hline(img, 6, 10, 4, cop[1])
    hline(img, 11, 12, 4, cop[2])
    hline(img, 13, 18, 4, cop[0])  # dark central funnel throat
    hline(img, 19, 20, 4, cop[2])
    hline(img, 21, 23, 4, cop[3])
    hline(img, 24, 25, 4, cop[4])
    px(img, 26, 4, cop[2])
    px(img, 27, 4, cop[0])

    # Rolled front lip of wide funnel mouth
    px(img, 5, 5, cop[0])
    hline(img, 6, 8, 5, cop[4])
    hline(img, 9, 15, 5, cop[5])
    hline(img, 16, 20, 5, cop[4])
    hline(img, 21, 23, 5, cop[3])
    hline(img, 24, 25, 5, cop[2])
    px(img, 26, 5, cop[0])

    # Funnel cone tapering into cylinder neck
    px(img, 6, 6, cop[0])
    hline(img, 7, 10, 6, cop[4])
    hline(img, 11, 12, 6, cop[5])
    hline(img, 13, 18, 6, cop[3])
    hline(img, 19, 22, 6, cop[2])
    hline(img, 23, 24, 6, cop[1])
    px(img, 25, 6, cop[0])

    px(img, 8, 7, cop[0])
    hline(img, 9, 11, 7, cop[4])
    px(img, 12, 7, cop[5])
    hline(img, 13, 17, 7, cop[3])
    hline(img, 18, 20, 7, cop[2])
    hline(img, 21, 22, 7, cop[1])
    px(img, 23, 7, cop[0])

    px(img, 9, 8, cop[0])
    hline(img, 10, 12, 8, cop[4])
    px(img, 13, 8, cop[5])
    hline(img, 14, 17, 8, cop[3])
    hline(img, 18, 19, 8, cop[2])
    hline(img, 20, 21, 8, cop[1])
    px(img, 22, 8, cop[0])

    px(img, 9, 9, cop[0])
    hline(img, 10, 13, 9, cop[4])
    hline(img, 14, 17, 9, cop[3])
    hline(img, 18, 20, 9, cop[2])
    px(img, 21, 9, cop[1])
    px(img, 22, 9, cop[0])

    return img


def build_compost_tumbler() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    mos = PAL["moss"]
    kur = PAL["kuro"]
    stl = PAL["steel"]
    wod = PAL["wood"]
    shd = PAL["asphalt"]

    # Ground contact shadows under trestle feet and suspended drum
    hline(img, 2, 6, 26, shd[1])
    hline(img, 3, 5, 26, shd[0])
    hline(img, 3, 8, 27, shd[0])
    hline(img, 4, 9, 29, shd[0])
    hline(img, 4, 9, 30, shd[1])
    hline(img, 5, 8, 30, shd[0])

    hline(img, 12, 34, 27, shd[1])
    hline(img, 11, 35, 28, shd[1])
    hline(img, 14, 32, 28, shd[0])
    hline(img, 13, 33, 29, shd[1])

    hline(img, 40, 44, 26, shd[1])
    hline(img, 41, 43, 26, shd[0])
    hline(img, 39, 43, 27, shd[0])
    hline(img, 37, 42, 29, shd[0])
    hline(img, 37, 42, 30, shd[1])
    hline(img, 38, 41, 30, shd[0])

    # Left trestle back leg and 3/4 ground runner bar
    for i, y in enumerate(range(15, 26)):
        bx = 6 - (i // 3)
        px(img, bx - 1, y, kur[0])
        px(img, bx, y, kur[2])
        px(img, bx + 1, y, kur[0])
    rect(img, 2, 24, 5, 25, kur[0])
    hline(img, 3, 4, 24, kur[2])
    # Left runner connecting back foot (3,25) to front foot (6,29)
    for step in range(5):
        rx = 3 + (step * 3) // 4
        ry = 25 + step
        px(img, rx - 1, ry, kur[0])
        px(img, rx, ry, kur[3])
        px(img, rx + 1, ry, kur[1])
        px(img, rx + 2, ry, kur[0])

    # Right trestle back leg and 3/4 ground runner bar
    for i, y in enumerate(range(15, 26)):
        bx = 40 + (i // 4)
        px(img, bx - 1, y, kur[0])
        px(img, bx, y, kur[1])
        px(img, bx + 1, y, kur[0])
    rect(img, 41, 24, 44, 25, kur[0])
    hline(img, 42, 43, 24, kur[2])
    for step in range(5):
        rx = 42 - (step * 3) // 4
        ry = 25 + step
        px(img, rx - 1, ry, kur[0])
        px(img, rx, ry, kur[2])
        px(img, rx + 1, ry, kur[1])
        px(img, rx + 2, ry, kur[0])

    # Moss-green octagonal drum sitting sideways (x=9..37, y=3..24)
    # Top outline
    hline(img, 12, 34, 3, mos[0])

    # Facet 1: Back-top receding facet (y=4..5)
    px(img, 11, 4, mos[0])
    hline(img, 12, 30, 4, mos[3])
    hline(img, 31, 34, 4, mos[2])
    px(img, 35, 4, mos[0])

    px(img, 10, 5, mos[0])
    hline(img, 11, 30, 5, mos[3])
    hline(img, 31, 35, 5, mos[2])
    px(img, 36, 5, mos[0])

    # Ridge 1: Upper-back octagon edge (y=6)
    px(img, 10, 6, mos[0])
    hline(img, 11, 29, 6, mos[5])
    hline(img, 30, 35, 6, mos[4])
    px(img, 36, 6, mos[0])

    # Facet 2: Upper face / top plane (y=7..12, ~35% of drum height)
    for y in range(7, 13):
        px(img, 9, y, mos[0])
        hline(img, 10, 33, y, mos[4])
        hline(img, 34, 36, y, mos[3])
        px(img, 37, y, mos[0])
    rect(img, 10, 7, 16, 9, mos[5])

    # Ridge 2: Front-top octagon edge (y=13)
    px(img, 9, 13, mos[0])
    hline(img, 10, 29, 13, mos[5])
    hline(img, 30, 36, 13, mos[4])
    px(img, 37, 13, mos[0])

    # Facet 3: Upper-front angled face (y=14..17)
    for y in range(14, 18):
        px(img, 9, y, mos[0])
        hline(img, 10, 12, y, mos[4] if y == 14 else mos[3])
        hline(img, 13, 32, y, mos[3])
        hline(img, 33, 36, y, mos[2])
        px(img, 37, y, mos[0])

    # Ridge 3: Mid-front octagon crease (y=18)
    px(img, 9, 18, mos[0])
    hline(img, 10, 31, 18, mos[2])
    hline(img, 32, 36, 18, mos[1])
    px(img, 37, 18, mos[0])

    # Facet 4: Lower-front vertical/angled face (y=19..21)
    for y in range(19, 22):
        px(img, 10, y, mos[0])
        hline(img, 11, 31, y, mos[2])
        hline(img, 32, 35, y, mos[1])
        px(img, 36, y, mos[0])

    # Facet 5: Bottom-front tucked facet (y=22..23) & bottom outline (y=24)
    for y in (22, 23):
        px(img, 11, y, mos[0])
        hline(img, 12, 34, y, mos[1])
        px(img, 35, y, mos[0])
    hline(img, 12, 34, 24, mos[0])

    # Molded octagonal reinforcement ribs & corner rivets
    for rx in (11, 15, 31, 35):
        if rx in (15, 31):
            vline(img, rx, 4, 5, mos[2])
            px(img, rx, 6, mos[5])
            vline(img, rx, 7, 12, mos[3])
            px(img, rx, 13, mos[5])
            vline(img, rx, 14, 17, mos[2])
            px(img, rx, 18, mos[1])
            vline(img, rx, 19, 21, mos[1])
            vline(img, rx, 22, 23, mos[0])
        else:
            px(img, rx, 6, mos[5])
            px(img, rx, 13, mos[5] if rx == 11 else mos[4])
            px(img, rx, 18, mos[3] if rx == 11 else mos[2])

    # Tumbler aeration holes along front facets
    for hx in (13, 19, 27, 33):
        px(img, hx, 15, mos[0])
        px(img, hx, 16, mos[4] if hx < 30 else mos[3])
    for hx in (13, 19, 23, 27, 33):
        px(img, hx, 20, mos[0])

    # Closed square hatch across the drum's upper face (x=18..28, y=6..13)
    rect(img, 18, 6, 28, 13, mos[0])
    rect(img, 19, 7, 27, 12, mos[4])
    hline(img, 19, 26, 7, mos[5])
    vline(img, 19, 7, 11, mos[5])
    vline(img, 27, 8, 12, mos[2])
    hline(img, 20, 27, 12, mos[2])
    # Molded grip recess on closed hatch lid
    hline(img, 21, 25, 9, mos[5])
    hline(img, 21, 25, 10, mos[3])

    # Two rear hinges on hatch
    for hx in (20, 25):
        rect(img, hx, 5, hx + 1, 6, stl[0])
        px(img, hx, 5, stl[4])
        px(img, hx, 6, stl[5])

    # Front latch locking the closed hatch across front ridge
    rect(img, 22, 12, 24, 15, stl[0])
    px(img, 23, 12, stl[5])
    px(img, 23, 13, stl[4])
    px(img, 23, 14, stl[3])

    # Left black trestle axle hub & front leg
    rect(img, 6, 13, 8, 16, kur[0])
    rect(img, 6, 14, 7, 15, kur[3])
    px(img, 6, 13, kur[4])
    px(img, 7, 15, stl[4])
    vline(img, 8, 13, 16, kur[1])

    for i, y in enumerate(range(17, 29)):
        fx = 6 - (i // 8)
        px(img, fx - 1, y, kur[0])
        px(img, fx, y, kur[4] if y < 24 else kur[3])
        px(img, fx + 1, y, kur[2])
        px(img, fx + 2, y, kur[0])
    hline(img, 4, 7, 21, kur[0])
    hline(img, 4, 6, 22, kur[3])
    hline(img, 4, 7, 23, kur[0])
    rect(img, 4, 28, 8, 29, kur[0])
    hline(img, 5, 7, 28, kur[3])

    # Right black trestle axle hub & front leg
    rect(img, 38, 13, 40, 16, kur[0])
    rect(img, 39, 14, 40, 15, kur[3])
    px(img, 39, 13, kur[4])
    vline(img, 38, 13, 16, kur[1])

    for i, y in enumerate(range(17, 29)):
        fx = 39 - (i // 9)
        px(img, fx - 1, y, kur[0])
        px(img, fx, y, kur[3])
        px(img, fx + 1, y, kur[2])
        px(img, fx + 2, y, kur[0])
    hline(img, 39, 42, 21, kur[0])
    hline(img, 40, 42, 22, kur[2])
    hline(img, 39, 42, 23, kur[0])
    rect(img, 37, 28, 41, 29, kur[0])
    hline(img, 38, 40, 28, kur[3])

    # Stubby crank on the near/right end (x=40..46, y=13..20)
    # Axle shaft extending from bearing hub
    hline(img, 40, 43, 13, stl[0])
    hline(img, 40, 42, 14, stl[5])
    px(img, 43, 14, stl[0])
    hline(img, 40, 41, 15, stl[2])

    # Crank arm dropping downward
    vline(img, 41, 15, 19, stl[0])
    px(img, 42, 15, stl[5])
    px(img, 42, 16, stl[4])
    px(img, 42, 17, stl[4])
    px(img, 42, 18, stl[3])
    px(img, 42, 19, stl[2])
    vline(img, 43, 15, 17, stl[0])
    hline(img, 41, 42, 20, stl[0])

    # Stubby wooden handle grip projecting outward
    hline(img, 43, 45, 17, wod[0])
    px(img, 43, 18, wod[5])
    px(img, 44, 18, wod[5])
    px(img, 45, 18, wod[4])
    px(img, 46, 18, wod[0])
    px(img, 43, 19, wod[3])
    px(img, 44, 19, wod[3])
    px(img, 45, 19, wod[2])
    px(img, 46, 19, wod[0])
    hline(img, 43, 45, 20, wod[0])

    return img


def draw_soil_plug(img: Image.Image, x0: int, y0: int) -> None:
    sol = PAL["soil"]
    # 9x5 square plug of dark earth in 3/4 view
    rect(img, x0, y0, x0 + 8, y0 + 4, sol[1])
    hline(img, x0, x0 + 8, y0, sol[0])
    vline(img, x0, y0, y0 + 4, sol[0])
    vline(img, x0 + 8, y0 + 1, y0 + 4, sol[0])
    hline(img, x0 + 1, x0 + 8, y0 + 4, sol[0])

    # Mounded dark earth body and crumbly highlights
    rect(img, x0 + 1, y0 + 1, x0 + 6, y0 + 3, sol[2])
    px(img, x0 + 7, y0 + 1, sol[1])
    px(img, x0 + 7, y0 + 2, sol[1])
    px(img, x0 + 1, y0 + 3, sol[1])
    px(img, x0 + 6, y0 + 3, sol[1])

    px(img, x0 + 2, y0 + 1, sol[3])
    px(img, x0 + 5, y0 + 1, sol[3])
    px(img, x0 + 3, y0 + 2, sol[3])
    px(img, x0 + 6, y0 + 2, sol[2])


def draw_paired_leaves(img: Image.Image, cx: int, sy: int) -> None:
    fol = PAL["foliage"]
    # Stem emerging from dark earth plug
    px(img, cx, sy, fol[3])
    px(img, cx, sy - 1, fol[4])

    # Left lime-green leaf arching up-left
    px(img, cx - 3, sy - 5, fol[1])
    px(img, cx - 2, sy - 5, fol[1])

    px(img, cx - 4, sy - 4, fol[1])
    px(img, cx - 3, sy - 4, fol[6])
    px(img, cx - 2, sy - 4, fol[6])
    px(img, cx - 1, sy - 4, fol[1])

    px(img, cx - 4, sy - 3, fol[1])
    px(img, cx - 3, sy - 3, fol[6])
    px(img, cx - 2, sy - 3, fol[5])
    px(img, cx - 1, sy - 3, fol[5])
    px(img, cx, sy - 3, fol[1])

    px(img, cx - 4, sy - 2, fol[0])
    px(img, cx - 3, sy - 2, fol[5])
    px(img, cx - 2, sy - 2, fol[4])
    px(img, cx - 1, sy - 2, fol[5])
    px(img, cx, sy - 2, fol[5])

    px(img, cx - 3, sy - 1, fol[0])
    px(img, cx - 2, sy - 1, fol[0])
    px(img, cx - 1, sy - 1, fol[2])

    # Right lime-green leaf arching up-right
    px(img, cx + 2, sy - 5, fol[1])
    px(img, cx + 3, sy - 5, fol[1])

    px(img, cx + 1, sy - 4, fol[1])
    px(img, cx + 2, sy - 4, fol[6])
    px(img, cx + 3, sy - 4, fol[5])
    px(img, cx + 4, sy - 4, fol[0])

    px(img, cx + 1, sy - 3, fol[5])
    px(img, cx + 2, sy - 3, fol[5])
    px(img, cx + 3, sy - 3, fol[4])
    px(img, cx + 4, sy - 3, fol[0])

    px(img, cx + 1, sy - 2, fol[4])
    px(img, cx + 2, sy - 2, fol[4])
    px(img, cx + 3, sy - 2, fol[3])
    px(img, cx + 4, sy - 2, fol[0])

    px(img, cx + 1, sy - 1, fol[2])
    px(img, cx + 2, sy - 1, fol[0])
    px(img, cx + 3, sy - 1, fol[0])


def build_nursery_tray() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    och = PAL["yellow"]
    shd = PAL["asphalt"]

    # Contact shadow matching clipped-corner footprint
    px(img, 4, 26, shd[1])
    px(img, 27, 26, shd[1])
    hline(img, 5, 26, 27, shd[1])
    hline(img, 6, 25, 27, shd[0])
    hline(img, 6, 25, 28, shd[1])
    hline(img, 7, 24, 28, shd[0])
    hline(img, 8, 23, 29, shd[1])
    hline(img, 9, 22, 29, shd[0])

    # Shallow ochre seed tray top plane (y=6..20, x=3..28) with clipped corners
    hline(img, 6, 25, 6, och[0])

    px(img, 5, 7, och[0])
    hline(img, 6, 18, 7, och[4])
    hline(img, 19, 25, 7, och[3])
    px(img, 26, 7, och[0])

    px(img, 4, 8, och[0])
    px(img, 5, 8, och[5])
    hline(img, 6, 25, 8, och[3])
    px(img, 26, 8, och[3])
    px(img, 27, 8, och[0])

    for y in range(9, 19):
        px(img, 3, y, och[0])
        px(img, 4, y, och[5] if y < 15 else och[4])
        px(img, 5, y, och[4])
        hline(img, 6, 25, y, och[3])
        px(img, 26, y, och[3])
        px(img, 27, y, och[2])
        px(img, 28, y, och[0])

    px(img, 4, 19, och[0])
    hline(img, 5, 6, 19, och[4])
    hline(img, 7, 24, 19, och[3])
    hline(img, 25, 26, 19, och[3])
    px(img, 27, 19, och[0])

    # Front rim top lip (y=20)
    px(img, 5, 20, och[0])
    hline(img, 6, 13, 20, och[5])
    hline(img, 14, 20, 20, och[4])
    hline(img, 21, 25, 20, och[3])
    px(img, 26, 20, och[0])

    # Four square plugs of dark earth in 2x2 grid
    draw_soil_plug(img, 6, 8)
    draw_soil_plug(img, 17, 8)
    draw_soil_plug(img, 6, 15)
    draw_soil_plug(img, 17, 15)

    # Restore crisp ochre tray dividers & clipped inner corner bevels
    for y in range(8, 20):
        px(img, 15, y, och[4])
        px(img, 16, y, och[3])
    hline(img, 6, 19, 13, och[4])
    hline(img, 20, 25, 13, och[3])
    hline(img, 6, 19, 14, och[3])
    hline(img, 20, 25, 14, och[2])
    px(img, 6, 19, och[4])
    px(img, 25, 19, och[3])

    # Low front board with clipped corners (y=18..27)
    # Left clipped-corner facet (x=3..5)
    vline(img, 3, 18, 24, och[0])
    px(img, 4, 19, och[5])
    vline(img, 4, 20, 24, och[4])
    px(img, 4, 25, och[0])
    px(img, 5, 20, och[5])
    vline(img, 5, 21, 25, och[3])
    px(img, 5, 26, och[0])

    # Right clipped-corner facet (x=26..28)
    px(img, 26, 20, och[3])
    vline(img, 26, 21, 25, och[1])
    px(img, 26, 26, och[0])
    px(img, 27, 19, och[2])
    vline(img, 27, 20, 24, och[1])
    px(img, 27, 25, och[0])
    vline(img, 28, 18, 24, och[0])

    # Main low front board face (x=6..25, y=21..27) with clipped bottom corners
    hline(img, 6, 13, 21, och[3])
    hline(img, 14, 25, 21, och[2])

    for y in range(22, 26):
        px(img, 6, y, och[4])
        hline(img, 7, 14, y, och[3])
        hline(img, 15, 21, y, och[2])
        hline(img, 22, 25, y, och[1])

    # Subtle ochre plank grain & corner joinery pins
    hline(img, 7, 12, 22, och[4])
    hline(img, 15, 19, 23, och[3])
    hline(img, 9, 13, 24, och[4])
    px(img, 8, 23, och[1])
    px(img, 8, 25, och[1])
    px(img, 23, 23, och[0])
    px(img, 23, 25, och[0])

    px(img, 6, 26, och[0])
    hline(img, 7, 15, 26, och[2])
    hline(img, 16, 24, 26, och[1])
    px(img, 25, 26, och[0])

    hline(img, 7, 24, 27, och[0])

    # Paired lime-green leaves topping each of the four earth plugs (back-to-front)
    draw_paired_leaves(img, 10, 9)
    draw_paired_leaves(img, 21, 9)
    draw_paired_leaves(img, 10, 17)
    draw_paired_leaves(img, 21, 17)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-garden-rain-gauge", (32, 32), build_rain_gauge()),
        ("fa-garden-compost-tumbler", (48, 32), build_compost_tumbler()),
        ("fa-garden-nursery-tray", (32, 32), build_nursery_tray()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()