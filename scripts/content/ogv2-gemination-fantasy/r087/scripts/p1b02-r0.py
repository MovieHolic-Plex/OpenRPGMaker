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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, color)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color {(r, g, b)} at ({x},{y})")


def draw_reed_bottle_raft() -> Image.Image:
    """32x16: Three short bundles of golden reeds side by side cradling a sideways blue flask."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    yel = PAL["yellow"]
    strw = PAL["straw"]
    wood = PAL["wood"]
    blu = PAL["blue"]
    cw = PAL["coolwhite"]
    ced = PAL["cedar"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow underneath the 3 reed bundles
    hline(img, 3, 26, 14, ink[0])
    put_px(img, 2, 14, asp[1])
    put_px(img, 27, 14, asp[1])
    hline(img, 5, 25, 15, asp[1])
    hline(img, 8, 22, 15, ink[0])

    # 1) Back reed bundle (y=2..6, x=2..25)
    hline(img, 4, 24, 2, yel[0])
    hline(img, 4, 24, 6, yel[0])
    vline(img, 2, 3, 5, yel[0])
    put_px(img, 3, 2, yel[0])
    put_px(img, 3, 6, yel[0])

    # Back bundle horizontal golden reed stalks
    for x in range(3, 23):
        put_px(img, x, 3, yel[5] if x < 14 else yel[4])
        put_px(img, x, 4, yel[3] if x % 5 != 0 else strw[3])
        put_px(img, x, 5, yel[2] if x % 4 != 0 else strw[2])
    put_px(img, 3, 3, strw[4])
    put_px(img, 3, 5, yel[1])

    # Back bundle right cut cross-section (x=23..25, y=2..6)
    vline(img, 22, 3, 5, yel[1])
    vline(img, 25, 3, 5, yel[0])
    put_px(img, 23, 3, yel[5])
    put_px(img, 24, 3, yel[3])
    put_px(img, 23, 4, strw[2])
    put_px(img, 24, 4, strw[4])
    put_px(img, 23, 5, yel[2])
    put_px(img, 24, 5, yel[3])

    # Back bundle twine ties
    for tx in (5, 6, 20):
        put_px(img, tx, 2, wood[0])
        put_px(img, tx, 3, wood[5])
        put_px(img, tx, 4, wood[4])
        put_px(img, tx, 5, wood[2])

    # 2) Middle reed bundle (y=5..10, x=1..27) - slightly staggered & recessed under flask
    hline(img, 3, 25, 5, yel[0])
    hline(img, 3, 26, 10, yel[0])
    vline(img, 1, 6, 8, yel[0])
    put_px(img, 2, 5, yel[0])
    put_px(img, 2, 9, yel[0])
    put_px(img, 2, 6, yel[4])
    put_px(img, 2, 7, strw[2])
    put_px(img, 2, 8, yel[3])

    for x in range(3, 25):
        in_shadow = 8 <= x <= 21
        put_px(img, x, 6, yel[1] if in_shadow else (yel[4] if x < 8 else yel[3]))
        put_px(img, x, 7, yel[1] if in_shadow else yel[3])
        put_px(img, x, 8, strw[1] if in_shadow else (yel[2] if x % 3 != 0 else strw[2]))
        put_px(img, x, 9, yel[1])

    # Middle bundle right cut cross-section (x=25..27, y=5..10) under protruding cork
    vline(img, 24, 6, 9, yel[1])
    put_px(img, 26, 5, yel[0])
    vline(img, 27, 6, 9, yel[0])
    put_px(img, 25, 6, yel[4])
    put_px(img, 26, 6, strw[4])
    put_px(img, 25, 7, yel[2])
    put_px(img, 26, 7, yel[5])
    put_px(img, 25, 8, strw[3])
    put_px(img, 26, 8, yel[2])
    put_px(img, 25, 9, yel[1])
    put_px(img, 26, 9, yel[3])

    # Middle bundle twine ties
    for tx in (5, 6, 20, 21):
        put_px(img, tx, 5, wood[0])
        put_px(img, tx, 6, wood[5] if tx in (5, 20) else wood[4])
        put_px(img, tx, 7, wood[3])
        put_px(img, tx, 8, wood[2])
        put_px(img, tx, 9, wood[1])

    # 3) Sideways Blue Flask + Cork (x=8..29, y=1..9), cradled between the bundles
    # Flask rounded body (x=8..20, y=1..9)
    hline(img, 12, 17, 1, blu[0])
    hline(img, 10, 11, 2, blu[0])
    hline(img, 18, 19, 2, blu[0])
    hline(img, 12, 16, 2, blu[4])
    put_px(img, 17, 2, blu[3])

    put_px(img, 9, 3, blu[0])
    put_px(img, 10, 3, blu[4])
    hline(img, 11, 14, 3, cw[5])  # Crisp top-left glass specular highlight
    hline(img, 15, 17, 3, blu[5])
    hline(img, 18, 19, 3, blu[3])
    put_px(img, 20, 3, blu[0])

    put_px(img, 8, 4, blu[0])
    put_px(img, 9, 4, blu[4])
    put_px(img, 10, 4, cw[5])
    put_px(img, 11, 4, blu[5])
    hline(img, 12, 17, 4, blu[3])
    hline(img, 18, 19, 4, blu[2])
    put_px(img, 20, 4, blu[0])

    put_px(img, 8, 5, blu[0])
    hline(img, 9, 15, 5, blu[3])
    hline(img, 16, 19, 5, blu[2])
    put_px(img, 20, 5, blu[3])

    put_px(img, 8, 6, blu[0])
    hline(img, 9, 12, 6, blu[2])
    hline(img, 13, 18, 6, blu[1])
    hline(img, 19, 20, 6, blu[2])

    put_px(img, 8, 7, blu[0])
    hline(img, 9, 11, 7, blu[2])
    hline(img, 12, 17, 7, blu[1])
    hline(img, 18, 19, 7, blu[2])
    put_px(img, 20, 7, blu[0])

    put_px(img, 9, 8, blu[0])
    hline(img, 10, 12, 8, blu[1])
    hline(img, 13, 16, 8, blu[2])  # Subtle lower glass bounce light
    hline(img, 17, 18, 8, blu[1])
    hline(img, 19, 20, 8, blu[0])

    hline(img, 10, 18, 9, blu[0])

    # Flask bottleneck & lip (x=21..25, y=3..8)
    hline(img, 21, 23, 4, blu[0])
    put_px(img, 21, 5, blu[5])
    hline(img, 22, 23, 5, blu[4])
    hline(img, 21, 22, 6, blu[2])
    put_px(img, 23, 6, blu[1])
    hline(img, 21, 23, 7, blu[0])

    # Flared glass collar/lip at x=24..25
    hline(img, 24, 25, 3, blu[0])
    put_px(img, 24, 4, cw[5])
    put_px(img, 25, 4, blu[4])
    put_px(img, 24, 5, blu[4])
    put_px(img, 25, 5, blu[3])
    put_px(img, 24, 6, blu[2])
    put_px(img, 25, 6, blu[1])
    put_px(img, 24, 7, blu[1])
    put_px(img, 25, 7, blu[0])
    put_px(img, 24, 8, blu[0])

    # Cork stopper (x=26..29, y=4..7) pointing out right over the cut reed ends
    hline(img, 26, 28, 4, ced[0])
    put_px(img, 26, 5, ced[5])
    put_px(img, 27, 5, ced[6])
    put_px(img, 28, 5, ced[5])
    put_px(img, 29, 5, ced[0])
    put_px(img, 26, 6, ced[3])
    put_px(img, 27, 6, ced[4])
    put_px(img, 28, 6, ced[2])
    put_px(img, 29, 6, ced[0])
    hline(img, 26, 28, 7, ced[0])

    # 4) Front reed bundle (x=2..26, y=9..14) cradling the lower front side of the flask
    hline(img, 4, 9, 9, yel[0])
    hline(img, 19, 25, 9, yel[0])
    hline(img, 4, 25, 14, yel[0])

    # Left cut end of front bundle
    vline(img, 2, 10, 12, yel[0])
    put_px(img, 3, 9, yel[0])
    put_px(img, 3, 13, yel[0])
    put_px(img, 3, 10, yel[4])
    put_px(img, 3, 11, strw[3])
    put_px(img, 3, 12, yel[2])

    # Front bundle golden reed stalks (top plane y=10..11, front face y=12..13)
    for x in range(4, 24):
        put_px(img, x, 10, yel[5] if x < 15 else yel[4])
        if x in (11, 18):
            put_px(img, x, 10, yel[3])
        put_px(img, x, 11, yel[4] if (7 <= x <= 10) else (strw[3] if x % 5 == 0 else yel[3]))
        put_px(img, x, 12, strw[2] if x % 4 == 1 else yel[2])
        put_px(img, x, 13, yel[1])

    # Front bundle right cut cross-section (x=24..26, y=9..14)
    vline(img, 23, 10, 13, yel[1])
    vline(img, 26, 10, 13, yel[0])
    put_px(img, 24, 10, yel[5])
    put_px(img, 25, 10, yel[3])
    put_px(img, 24, 11, strw[3])
    put_px(img, 25, 11, yel[4])
    put_px(img, 24, 12, yel[2])
    put_px(img, 25, 12, strw[2])
    put_px(img, 24, 13, yel[1])
    put_px(img, 25, 13, yel[3])

    # Front bundle twine lashings aligning with raft ties
    for tx in (5, 6, 20, 21):
        put_px(img, tx, 9, wood[0])
        put_px(img, tx, 10, wood[6] if tx in (5, 20) else wood[5])
        put_px(img, tx, 11, wood[4])
        put_px(img, tx, 12, wood[3])
        put_px(img, tx, 13, wood[1])
        put_px(img, tx, 14, wood[0])

    return img


def draw_charcoal_block(
    img: Image.Image, x0: int, y0: int, w: int, h: int, ember_cols: list[tuple[int, int, int, int]]
) -> None:
    """Draws a faceted 3/4 chunky charcoal block with top plane, side faces, and base embers."""
    kuro = PAL["kuro"]
    flg = PAL["flagstone"]

    # Outer silhouette with rounded corners
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1)) and (dy in (0, h - 1)):
                continue
            px, py = x0 + dx, y0 + dy
            is_border = (
                dy == 0
                or dy == h - 1
                or dx == 0
                or dx == w - 1
                or (dx == 1 and dy == 1 and False)
                or ((dx in (1, w - 2)) and (dy in (0, h - 1)))
            )
            if dy == 0 or dy == h - 1 or dx == 0 or dx == w - 1:
                put_px(img, px, py, kuro[0])
            elif dy <= 2:
                # Top plane (3/4 view, top-left lit)
                if dy == 1 and dx <= w // 2:
                    put_px(img, px, py, flg[2])
                elif dx < w - 2:
                    put_px(img, px, py, flg[1])
                else:
                    put_px(img, px, py, kuro[3])
            else:
                # Front/right faceted charcoal faces
                if dx <= w // 2:
                    put_px(img, px, py, kuro[2])
                else:
                    put_px(img, px, py, kuro[1])

    # Crisp corner outlines where bevel skipped corners
    for cx, cy in ((x0 + 1, y0 + 1), (x0 + w - 2, y0 + 1), (x0 + 1, y0 + h - 2), (x0 + w - 2, y0 + h - 2)):
        pass
    put_px(img, x0 + 2, y0 + 1, flg[3])  # Specular charcoal facet ridge
    put_px(img, x0 + w // 2, y0 + 2, kuro[2])  # Facet seam

    # Warm glowing ember crevice at bottom base of the charcoal block
    for i, ecol in enumerate(ember_cols):
        ex = x0 + 2 + i
        if ex < x0 + w - 1:
            put_px(img, ex, y0 + h - 1, ecol)


def draw_ember_tongs_basket() -> Image.Image:
    """32x32: Broad iron basket holding 3 chunky charcoal blocks beneath crossed diamond handles."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    stl = PAL["steel"]
    kuro = PAL["kuro"]
    org = PAL["orange"]
    red = PAL["red"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1) Contact shadow under broad basket base & feet
    hline(img, 6, 25, 29, asp[1])
    hline(img, 8, 23, 29, ink[0])
    hline(img, 7, 24, 30, asp[1])
    hline(img, 5, 7, 30, ink[0])
    hline(img, 14, 17, 30, ink[0])
    hline(img, 24, 26, 30, ink[0])

    # 2) Broad iron basket - back rim & interior ash/coal bed (x=3..28, y=14..22)
    cx, cy, rx, ry = 15.5, 18.0, 12.2, 3.6
    for y in range(14, 23):
        for x in range(3, 29):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1.0:
                # Open interior pit of the basket
                put_px(img, x, y, kuro[0] if (x + y) % 3 != 0 else kuro[1])
            elif d <= 1.32 and y <= 18:
                # Back upper iron rim
                if d > 1.16:
                    put_px(img, x, y, stl[0])
                else:
                    put_px(img, x, y, stl[3] if x < 16 else stl[2])

    # Subtle glowing ember bed dots inside basket floor
    for ex, ey, ec in (
        (10, 19, org[2]),
        (11, 20, org[3]),
        (15, 20, org[4]),
        (20, 20, org[3]),
        (21, 19, red[3]),
    ):
        put_px(img, ex, ey, ec)

    # 3) Pair of crossed lifting handles rising in a tall diamond (y=1..15, x=9..22)
    handle_cores: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Upper-left & upper-right arms of the tall diamond (y=4..8)
    for step in range(1, 6):
        y = 3 + step  # y = 4..8
        lx = 15 - step
        rx_pos = 16 + step
        handle_cores[(lx, y)] = stl[5]
        handle_cores[(lx + 1, y)] = stl[3]
        handle_cores[(rx_pos - 1, y)] = stl[3]
        handle_cores[(rx_pos, y)] = stl[4]

    # Lower-left & lower-right arms of the tall diamond (y=9..12)
    for step in range(1, 5):
        y = 8 + step  # y = 9..12
        lx = 10 + step
        rx_pos = 21 - step
        handle_cores[(lx, y)] = stl[5]
        handle_cores[(lx + 1, y)] = stl[3]
        handle_cores[(rx_pos - 1, y)] = stl[4]
        handle_cores[(rx_pos, y)] = stl[2]

    # Top scissor crossing (y=3) & crossed tong grip ears at y=2
    handle_cores[(15, 3)] = stl[6]  # Top pivot rivet highlight
    handle_cores[(16, 3)] = stl[3]
    handle_cores[(13, 2)] = stl[5]
    handle_cores[(14, 2)] = stl[4]
    handle_cores[(17, 2)] = stl[4]
    handle_cores[(18, 2)] = stl[3]

    # Lower scissor crossing (y=13) & crossed mounting legs anchoring to basket rim (y=14..15)
    handle_cores[(15, 13)] = stl[6]  # Lower scissor rivet highlight
    handle_cores[(16, 13)] = stl[2]
    handle_cores[(13, 14)] = stl[4]
    handle_cores[(14, 14)] = stl[3]
    handle_cores[(17, 14)] = stl[3]
    handle_cores[(18, 14)] = stl[2]
    handle_cores[(12, 15)] = stl[3]
    handle_cores[(13, 15)] = stl[2]
    handle_cores[(18, 15)] = stl[2]
    handle_cores[(19, 15)] = stl[1]

    # Material-matched forged iron outline (stl[0]) around the crossed diamond handles
    for (hx, hy) in list(handle_cores.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = hx + dx, hy + dy
            if (nx, ny) not in handle_cores and ny <= 15:
                put_px(img, nx, ny, stl[0])
    for (hx, hy), col in handle_cores.items():
        put_px(img, hx, hy, col)

    # 4) Three chunky charcoal blocks nestled inside the broad basket
    # Left chunky charcoal block (x=5..12, y=14..19)
    draw_charcoal_block(img, 5, 14, 7, 6, [red[2], org[3], org[2]])
    # Right chunky charcoal block (x=20..26, y=14..19)
    draw_charcoal_block(img, 20, 14, 7, 6, [org[2], org[3], red[2]])
    # Center-front chunky charcoal block (x=12..19, y=16..21)
    draw_charcoal_block(img, 12, 16, 8, 6, [red[3], org[3], org[4], org[2]])

    # 5) Broad iron basket - front cage wall, vertical iron bars, front hoop rim & feet
    def front_rim_y(x_val: int) -> int:
        nx = max(-1.0, min(1.0, (x_val - 15.5) / 12.5))
        return int(round(17.5 + 3.6 * math.sqrt(1.0 - nx * nx)))

    def base_ring_y(x_val: int) -> int:
        nx = max(-1.0, min(1.0, (x_val - 15.5) / 10.5))
        return int(round(25.6 + 2.4 * math.sqrt(1.0 - nx * nx)))

    # Interior dark charcoal/ember peeks visible between front iron cage bars
    for x in range(5, 27):
        top_y = front_rim_y(x) + 1
        bot_y = base_ring_y(x) - 1
        for y in range(top_y, bot_y + 1):
            if y == bot_y and x in (8, 11, 12, 15, 16, 19, 20, 23):
                put_px(img, x, y, org[3] if x in (11, 15, 16, 20) else red[2])
            elif y == bot_y - 1 and x in (11, 15, 16, 20):
                put_px(img, x, y, org[2])
            else:
                put_px(img, x, y, kuro[0] if x > 16 else kuro[1])
            # Cage gap inner outline next to bars
            if y == top_y:
                put_px(img, x, y, stl[0])

    # Vertical forged iron ribs/bars across the broad basket front
    bar_columns = [
        (4, 5, True),    # Far-left tapered outer bar
        (9, 10, False),
        (13, 14, False),
        (17, 18, False),
        (21, 22, False),
        (26, 27, True),  # Far-right tapered outer bar
    ]
    for x_left, x_right, is_outer in bar_columns:
        y_start = front_rim_y(x_left if x_left < 16 else x_right)
        y_end = base_ring_y(x_right if x_left < 16 else x_left)
        for y in range(y_start, y_end + 1):
            shift = 0
            if is_outer and y >= 24:
                shift = 1 if x_left < 16 else -1
            xl = x_left + shift
            xr = x_right + shift
            if xl < 16:
                put_px(img, xl - 1 if is_outer else xl, y, stl[0] if is_outer else stl[4])
                if is_outer:
                    put_px(img, xl, y, stl[5])
                    put_px(img, xr, y, stl[3])
                    put_px(img, xr + 1, y, stl[0])
                else:
                    put_px(img, xl - 1, y, stl[0])
                    put_px(img, xl, y, stl[4] if xl < 14 else stl[3])
                    put_px(img, xr, y, stl[2])
                    put_px(img, xr + 1, y, stl[0])
            else:
                if is_outer:
                    put_px(img, xl - 1, y, stl[0])
                    put_px(img, xl, y, stl[3])
                    put_px(img, xr, y, stl[1])
                    put_px(img, xr + 1, y, stl[0])
                else:
                    put_px(img, xl - 1, y, stl[0])
                    put_px(img, xl, y, stl[3])
                    put_px(img, xr, y, stl[1])
                    put_px(img, xr + 1, y, stl[0])

    # Lower curved iron base ring
    for x in range(5, 27):
        by = base_ring_y(x)
        put_px(img, x, by - 1, stl[0])
        if x < 12:
            put_px(img, x, by, stl[4])
        elif x < 20:
            put_px(img, x, by, stl[3])
        else:
            put_px(img, x, by, stl[2])
        put_px(img, x, by + 1, stl[0])

    # Sturdy short iron feet (left, front-center, right)
    for fx1, fx2, fy in ((5, 6, 28), (15, 16, 29), (25, 26, 28)):
        put_px(img, fx1 - 1, fy, stl[0])
        put_px(img, fx1, fy, stl[4] if fx1 < 20 else stl[2])
        put_px(img, fx2, fy, stl[2] if fx1 < 20 else stl[1])
        put_px(img, fx2 + 1, fy, stl[0])
        hline(img, fx1, fx2, fy + 1, stl[0])

    # Thick forged front upper rim sweeping across x=3..28
    for x in range(3, 29):
        ry_pos = front_rim_y(x)
        if x in (3, 28):
            vline(img, x, ry_pos - 1, ry_pos + 1, stl[0])
        else:
            put_px(img, x, ry_pos - 1, stl[0])
            if x < 10:
                put_px(img, x, ry_pos, stl[6] if x in (5, 6, 7) else stl[5])
                put_px(img, x, ry_pos + 1, stl[3])
            elif x < 20:
                put_px(img, x, ry_pos, stl[4])
                put_px(img, x, ry_pos + 1, stl[2])
            else:
                put_px(img, x, ry_pos, stl[3])
                put_px(img, x, ry_pos + 1, stl[1])
            put_px(img, x, ry_pos + 2, stl[0])

    return img


def draw_drumhead_table() -> Image.Image:
    """32x32: Cream hide tabletop over shallow red hoop, 3 forked branch legs, wide leather tabs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    crm = PAL["cream"]
    red = PAL["red"]
    flw = PAL["floorwood"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1) Ground contact shadows under the 3 feet + soft table shadow pad
    hline(img, 11, 20, 27, asp[1])
    hline(img, 12, 19, 28, asp[1])

    # Left foot contact shadow
    hline(img, 5, 6, 28, ink[0])
    put_px(img, 4, 28, asp[1])
    put_px(img, 7, 28, asp[1])
    hline(img, 5, 6, 29, asp[1])

    # Right foot contact shadow
    hline(img, 25, 26, 28, ink[0])
    put_px(img, 24, 28, asp[1])
    put_px(img, 27, 28, asp[1])
    hline(img, 25, 26, 29, asp[1])

    # Front-center foot contact shadow
    hline(img, 15, 16, 30, ink[0])
    put_px(img, 14, 30, asp[1])
    put_px(img, 17, 30, asp[1])

    # 2) Three Y-forked wooden branch legs (drawn before hoop so fork tips cradle underside)
    leg_cores: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Left Y-forked branch leg: foot at (5..6, 27), crotch at y=22, outer prong -> (4,14), inner -> (10,16)
    for y in range(22, 28):
        leg_cores[(5, y)] = wood[6] if y == 23 else wood[5]
        leg_cores[(6, y)] = wood[2] if y == 25 else wood[3]
    # Left leg outer-left prong (y=14..21)
    for y, lx in ((21, 5), (20, 4), (19, 4), (18, 4), (17, 4), (16, 4), (15, 4), (14, 4)):
        leg_cores[(lx, y)] = wood[5]
        if y >= 19:
            leg_cores[(lx + 1, y)] = wood[3]
    # Left leg inner-right prong (y=16..21) - leaves x=6..7, y=17..19 open inside Y-fork
    for y, rx_p in ((21, 7), (20, 8), (19, 8), (18, 9), (17, 9), (16, 10)):
        leg_cores[(rx_p, y)] = wood[4] if y >= 18 else wood[2]
        if y in (20, 18):
            leg_cores[(rx_p + 1, y)] = wood[2]

    # Center-front Y-forked branch leg: foot at (15..16, 29), crotch at y=23, prongs -> (12,17) & (19,17)
    for y in range(23, 30):
        leg_cores[(15, y)] = wood[6] if y == 25 else wood[5]
        leg_cores[(16, y)] = wood[2] if y == 27 else wood[3]
    leg_cores[(14, 23)] = wood[5]
    leg_cores[(17, 23)] = wood[2]
    # Center leg left prong (y=17..22) & right prong (y=17..22) - leaves x=15..16, y=19..21 open
    for y, lx, rx_p in ((22, 13, 18), (21, 13, 18), (20, 12, 19), (19, 12, 19), (18, 12, 19), (17, 12, 19)):
        leg_cores[(lx, y)] = wood[5] if y >= 19 else wood[3]
        if y in (22, 21, 18):
            leg_cores[(lx + 1 if y >= 21 else lx - 1, y)] = wood[3]
        leg_cores[(rx_p, y)] = wood[3] if y >= 19 else wood[2]
        if y in (22, 21, 18):
            leg_cores[(rx_p - 1 if y >= 21 else rx_p + 1, y)] = wood[2]

    # Right Y-forked branch leg: foot at (25..26, 27), crotch at y=22, inner prong -> (21,16), outer -> (27,14)
    for y in range(22, 28):
        leg_cores[(25, y)] = wood[4]
        leg_cores[(26, y)] = wood[2] if y != 24 else wood[1]
    # Right leg outer-right prong (y=14..21)
    for y, rx_p in ((21, 26), (20, 27), (19, 27), (18, 27), (17, 27), (16, 27), (15, 27), (14, 27)):
        leg_cores[(rx_p, y)] = wood[3] if y >= 18 else wood[2]
        if y >= 19:
            leg_cores[(rx_p - 1, y)] = wood[4]
    # Right leg inner-left prong (y=16..21) - leaves x=24..25, y=17..19 open inside Y-fork
    for y, lx in ((21, 24), (20, 23), (19, 23), (18, 22), (17, 22), (16, 21)):
        leg_cores[(lx, y)] = wood[4] if y >= 18 else wood[2]
        if y in (20, 18):
            leg_cores[(lx - 1, y)] = wood[3]

    # Outline all 3 forked branch legs with wood[0]
    for (lx, ly) in list(leg_cores.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = lx + dx, ly + dy
            if (nx, ny) not in leg_cores and ny <= 29:
                # Preserve bottom shadow at y=28 under side feet
                if ny == 28 and (nx in (5, 6, 25, 26)):
                    put_px(img, nx, ny, wood[0])
                elif ny <= 29:
                    put_px(img, nx, ny, wood[0])
    hline(img, 15, 16, 30, wood[0])
    for (lx, ly), col in leg_cores.items():
        put_px(img, lx, ly, col)

    # 3) Shallow Red Hoop + Stretched Cream Hide Tabletop (3/4 top-down ellipse)
    # Tabletop top plane spans y=3..13 (11px out of 27px total height = 40.7%)
    cx, cy, rx, ry = 15.5, 8.0, 12.6, 5.0
    front_seam: dict[int, int] = {}
    top_seam: dict[int, int] = {}

    for x in range(3, 29):
        ys = []
        for y in range(2, 15):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                ys.append(y)
        if ys:
            top_seam[x] = min(ys)
            front_seam[x] = max(ys)

    # Draw shallow red cylindrical hoop (4px deep below front_seam)
    hoop_depth = 4
    for x in range(3, 29):
        yf = front_seam[x]
        yb = yf + hoop_depth
        if x in (3, 28):
            vline(img, x, top_seam[x], yb, red[0])
            continue
        for y in range(yf + 1, yb):
            if x < 8:
                col = red[5] if (x in (5, 6) and y < yb - 1) else red[4]
            elif x < 16:
                col = red[4] if (x < 12 and y == yf + 1) else red[3]
            elif x < 23:
                col = red[2] if y == yb - 1 else red[3]
            else:
                col = red[1] if (x >= 25 or y == yb - 1) else red[2]
            put_px(img, x, y, col)
        put_px(img, x, yb, red[0])

    # Draw stretched cream hide tabletop (top plane y=3..13)
    for x in range(3, 29):
        yt = top_seam[x]
        yf = front_seam[x]
        for y in range(yt, yf + 1):
            if x in (3, 28) or y == yt or y == yf:
                put_px(img, x, y, crm[0])
            else:
                # Top-left directional lighting + taut drumhead rim shading
                dist_tl = math.hypot((x - 11.5) / 8.0, (y - 6.2) / 3.2)
                if y == yf - 1:
                    put_px(img, x, y, crm[2] if x > 17 else crm[3])
                elif dist_tl < 0.55:
                    put_px(img, x, y, crm[6])
                elif dist_tl < 1.15:
                    put_px(img, x, y, crm[5])
                elif x < 21 and y < 11:
                    put_px(img, x, y, crm[4])
                else:
                    put_px(img, x, y, crm[3])

    # Clean outer rim contour on cream hide steep left/right curves
    for x in range(4, 28):
        yt = top_seam[x]
        yf = front_seam[x]
        if x > 4 and top_seam[x - 1] > yt + 1:
            vline(img, x - 1, yt + 1, top_seam[x - 1], crm[0])
        if x < 27 and top_seam[x + 1] > yt + 1:
            vline(img, x + 1, yt + 1, top_seam[x + 1], crm[0])
        if x > 4 and front_seam[x - 1] < yf - 1:
            vline(img, x - 1, front_seam[x - 1], yf - 1, crm[0])
        if x < 27 and front_seam[x + 1] < yf - 1:
            vline(img, x + 1, front_seam[x + 1], yf - 1, crm[0])

    # 4) Wide leather tabs hanging down the front rim over the shallow red hoop
    # Three wide 4px tabs leaving generous 3-4px windows of vivid red hoop visible between them
    tabs = [
        (6, 9),    # Left-front wide leather tab
        (14, 17),  # Center-front wide leather tab
        (22, 25),  # Right-front wide leather tab
    ]
    for tx1, tx2 in tabs:
        for x in range(tx1, tx2 + 1):
            yf = front_seam[x]
            yb = yf + hoop_depth + 1  # Overhangs hoop bottom by 1px for crisp tab silhouette
            is_side = x in (tx1, tx2)
            for y in range(yf, yb + 1):
                if y == yb or is_side:
                    put_px(img, x, y, flw[0])
                elif y == yf:
                    # Top seam where wide tab meets stretched hide, with rawhide stitch dot
                    put_px(img, x, y, crm[5] if x == tx1 + 1 else flw[4])
                else:
                    if tx1 < 12:
                        col = flw[5] if (x == tx1 + 1 and y <= yf + 2) else flw[4]
                    elif tx1 < 20:
                        col = flw[5] if (x == tx1 + 1 and y == yf + 1) else (flw[4] if x == tx1 + 1 else flw[3])
                    else:
                        col = flw[4] if (x == tx1 + 1 and y == yf + 1) else (flw[3] if y < yb - 1 else flw[2])
                    put_px(img, x, y, col)

    return img


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-reed-bottle-raft", (32, 16), draw_reed_bottle_raft()),
        ("fa-camp-ember-tongs-basket", (32, 32), draw_ember_tongs_basket()),
        ("fa-camp-drumhead-table", (32, 32), draw_drumhead_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()