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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    shades = RAMP_RGBA[ramp]
    idx = max(0, min(len(shades) - 1, idx))
    return shades[idx]


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, rgba)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=rgba)


def draw_truckle_bed() -> Image.Image:
    """48x32: Shallow oak bed on four squat wooden wheels, striped straw mattress, thick front pull loop."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Opaque floor contact shadow beneath bed frame and four wheels
    rect(img, 1, 13, 4, 15, col("ink", 1))
    rect(img, 2, 13, 4, 14, col("ink", 0))
    rect(img, 43, 13, 46, 15, col("ink", 1))
    rect(img, 43, 13, 45, 14, col("ink", 0))

    rect(img, 5, 25, 42, 28, col("ink", 1))
    rect(img, 7, 25, 40, 27, col("ink", 0))
    rect(img, 4, 28, 11, 29, col("ink", 1))
    hline(img, 5, 10, 30, col("ink", 1))
    rect(img, 5, 28, 10, 29, col("ink", 0))
    rect(img, 36, 28, 43, 29, col("ink", 1))
    hline(img, 37, 42, 30, col("ink", 1))
    rect(img, 37, 28, 42, 29, col("ink", 0))

    # Two back squat wooden wheels peeking out at left and right rear corners
    # Back-left wheel (x=1..3, y=8..13)
    hline(img, 2, 3, 8, col("wood", 0))
    vline(img, 1, 9, 12, col("wood", 0))
    hline(img, 2, 3, 13, col("wood", 0))
    put(img, 2, 9, col("wood", 5))
    put(img, 3, 9, col("wood", 4))
    put(img, 2, 10, col("wood", 4))
    put(img, 3, 10, col("wood", 3))
    put(img, 2, 11, col("steel", 4))
    put(img, 3, 11, col("wood", 2))
    put(img, 2, 12, col("wood", 2))
    put(img, 3, 12, col("wood", 1))

    # Back-right wheel (x=44..46, y=8..13)
    hline(img, 44, 45, 8, col("wood", 0))
    vline(img, 46, 9, 12, col("wood", 0))
    hline(img, 44, 45, 13, col("wood", 0))
    put(img, 44, 9, col("wood", 4))
    put(img, 45, 9, col("wood", 4))
    put(img, 44, 10, col("wood", 3))
    put(img, 45, 10, col("wood", 3))
    put(img, 45, 11, col("steel", 3))
    put(img, 44, 11, col("wood", 2))
    put(img, 44, 12, col("wood", 1))
    put(img, 45, 12, col("wood", 1))

    # Back low oak headboard rail (x=6..41, y=3..5)
    hline(img, 6, 41, 3, col("wood", 0))
    for x in range(6, 42):
        sh = 5 if x < 20 else (4 if x < 34 else 3)
        if x in (9, 10, 11, 22, 23):
            sh = min(6, sh + 1)
        elif x in (16, 29, 38):
            sh = max(2, sh - 1)
        put(img, x, 4, col("wood", sh))
    hline(img, 6, 41, 5, col("wood", 2))

    # Back-left oak post (x=3..6, y=2..6)
    rect(img, 3, 2, 6, 6, col("wood", 0))
    put(img, 4, 3, col("wood", 6))
    put(img, 5, 3, col("wood", 5))
    put(img, 4, 4, col("wood", 5))
    put(img, 5, 4, col("wood", 4))
    put(img, 4, 5, col("wood", 4))
    put(img, 5, 5, col("wood", 3))

    # Back-right oak post (x=41..44, y=2..6)
    rect(img, 41, 2, 44, 6, col("wood", 0))
    put(img, 42, 3, col("wood", 5))
    put(img, 43, 3, col("wood", 4))
    put(img, 42, 4, col("wood", 4))
    put(img, 43, 4, col("wood", 3))
    put(img, 42, 5, col("wood", 3))
    put(img, 43, 5, col("wood", 2))

    # Shallow oak side rails (y=6..16)
    for y in range(6, 17):
        put(img, 3, y, col("wood", 0))
        l_sh = 6 if y in (7, 8, 9) else (5 if y < 14 else 4)
        put(img, 4, y, col("wood", l_sh))
        put(img, 5, y, col("wood", 3 if y < 12 else 2))

        put(img, 42, y, col("wood", 1))
        r_sh = 4 if y < 11 else 3
        put(img, 43, y, col("wood", r_sh))
        put(img, 44, y, col("wood", 0))

    # Striped straw mattress (x=6..41, y=5..17)
    # 3/4 top plane y=5..14, rounded front rollover y=15..16, tucked seam y=17
    hline(img, 6, 41, 5, col("straw", 0))
    put(img, 6, 5, col("wood", 1))
    put(img, 41, 5, col("wood", 1))

    for y in range(6, 17):
        for x in range(6, 42):
            phase = (x - 6) % 5
            is_straw = phase in (0, 1, 2)
            ramp = "straw" if is_straw else "tile"

            # Pillowy 3D top-left lit cushion shading
            if y <= 13:
                nx = (x - 23.5) / 18.0
                ny = (y - 9.5) / 5.0
                edge_dist = min(x - 6, 41 - x, y - 5)
                light = 0.72 - 0.22 * nx - 0.20 * ny
                if edge_dist == 0:
                    light -= 0.16
                elif edge_dist == 1:
                    light -= 0.06
                # Subtle woven straw/ticking texture
                if (x + y) % 4 == 0:
                    light -= 0.05
                elif (x * 3 + y) % 7 == 0:
                    light += 0.04

                if light > 0.76:
                    idx = 5
                elif light > 0.62:
                    idx = 4
                elif light > 0.46:
                    idx = 3
                else:
                    idx = 2
            elif y == 14:
                # Front bolster rollover lip
                idx = 4 if x < 20 else (3 if x < 35 else 2)
            elif y == 15:
                idx = 3 if x < 22 else 2
            else:
                idx = 2 if x < 24 else 1

            if not is_straw:
                idx = min(6, idx + 1) if idx >= 4 else idx

            put(img, x, y, col(ramp, idx))

    # Quilted mattress button tufts on top plane
    for tx in (13, 24, 34):
        put(img, tx, 10, col("straw", 1))
        put(img, tx + 1, 10, col("straw", 2))
        put(img, tx + 1, 11, col("straw", 5))
        put(img, tx - 1, 9, col("straw", 3))

    # Golden loose straw wisps poking from the lower mattress seam
    for wx, wy, ws in ((10, 15, 5), (11, 16, 4), (12, 16, 5), (17, 16, 4), (31, 16, 4), (35, 15, 5), (36, 16, 4)):
        put(img, wx, wy, col("straw", ws))

    # Front oak corner posts (y=15..25)
    rect(img, 3, 15, 6, 25, col("wood", 0))
    put(img, 4, 16, col("wood", 6))
    put(img, 5, 16, col("wood", 5))
    for y in range(17, 25):
        put(img, 4, y, col("wood", 5 if y < 23 else 3))
        put(img, 5, y, col("wood", 4 if y < 23 else 2))

    rect(img, 41, 15, 44, 25, col("wood", 0))
    put(img, 42, 16, col("wood", 5))
    put(img, 43, 16, col("wood", 4))
    for y in range(17, 25):
        put(img, 42, y, col("wood", 3 if y < 23 else 2))
        put(img, 43, y, col("wood", 2 if y < 23 else 1))

    # Low oak front board (x=7..40, y=17..24)
    hline(img, 7, 40, 17, col("wood", 0))
    for x in range(7, 41):
        sh = 6 if 9 <= x <= 16 else (5 if x < 27 else 4)
        put(img, x, 18, col("wood", sh))
        put(img, x, 19, col("wood", 4 if x < 28 else 3))
        put(img, x, 20, col("wood", 3 if x < 30 else 2))
        put(img, x, 21, col("wood", 3 if x < 26 else 2))
        put(img, x, 22, col("wood", 3 if x < 24 else 2))
        put(img, x, 23, col("wood", 1))
    hline(img, 7, 40, 24, col("wood", 0))

    # Recessed oak panels flanking the center pull loop
    hline(img, 8, 16, 20, col("wood", 1))
    hline(img, 8, 16, 21, col("wood", 3))
    put(img, 11, 21, col("wood", 4))
    put(img, 12, 21, col("wood", 4))
    hline(img, 8, 16, 22, col("wood", 4))

    hline(img, 31, 39, 20, col("wood", 1))
    hline(img, 31, 39, 21, col("wood", 2))
    put(img, 34, 21, col("wood", 3))
    hline(img, 31, 39, 22, col("wood", 3))

    # Two front squat wooden wheels (x=5..10 and x=37..42, y=24..29)
    # Front-left squat wooden wheel
    rect(img, 5, 24, 10, 28, col("wood", 0))
    hline(img, 6, 9, 29, col("wood", 0))
    put(img, 6, 25, col("wood", 5))
    put(img, 7, 25, col("wood", 5))
    put(img, 8, 25, col("wood", 4))
    put(img, 6, 26, col("wood", 4))
    put(img, 7, 26, col("steel", 4))
    put(img, 8, 26, col("wood", 3))
    put(img, 6, 27, col("wood", 3))
    put(img, 7, 27, col("steel", 1))
    put(img, 8, 27, col("wood", 2))
    hline(img, 6, 8, 28, col("wood", 2))
    vline(img, 9, 25, 28, col("darkwood", 2))

    # Front-right squat wooden wheel
    rect(img, 37, 24, 42, 28, col("wood", 0))
    hline(img, 38, 41, 29, col("wood", 0))
    put(img, 38, 25, col("wood", 4))
    put(img, 39, 25, col("wood", 4))
    put(img, 40, 25, col("wood", 3))
    put(img, 38, 26, col("wood", 3))
    put(img, 39, 26, col("steel", 3))
    put(img, 40, 26, col("wood", 2))
    put(img, 38, 27, col("wood", 2))
    put(img, 39, 27, col("steel", 1))
    put(img, 40, 27, col("wood", 1))
    hline(img, 38, 40, 28, col("wood", 1))
    vline(img, 41, 25, 28, col("darkwood", 1))

    # Thick pull loop centered on the low front board (x=18..29, y=19..27)
    # Iron mounting brackets
    rect(img, 18, 19, 20, 22, col("steel", 0))
    put(img, 19, 20, col("steel", 5))
    put(img, 19, 21, col("steel", 3))

    rect(img, 27, 19, 29, 22, col("steel", 0))
    put(img, 28, 20, col("steel", 4))
    put(img, 28, 21, col("steel", 2))

    # Interior dark recess behind loop opening (x=22..25, y=21..23)
    rect(img, 21, 21, 26, 23, col("wood", 1))
    hline(img, 22, 25, 21, col("wood", 0))

    # Thick braided rope U-shaped pull loop outline & body
    vline(img, 19, 22, 25, col("straw", 0))
    vline(img, 28, 22, 25, col("straw", 0))
    vline(img, 21, 22, 23, col("straw", 0))
    vline(img, 26, 22, 23, col("straw", 0))
    hline(img, 22, 25, 24, col("straw", 0))
    put(img, 20, 26, col("straw", 0))
    put(img, 27, 26, col("straw", 0))
    hline(img, 21, 26, 27, col("straw", 0))

    # Braided thick rope strand highlights (2px thick arch)
    put(img, 20, 22, col("cream", 5))
    put(img, 20, 23, col("straw", 4))
    put(img, 20, 24, col("cream", 4))
    put(img, 20, 25, col("straw", 3))
    put(img, 21, 24, col("straw", 4))
    put(img, 21, 25, col("cream", 5))
    put(img, 21, 26, col("straw", 3))
    put(img, 22, 25, col("straw", 4))
    put(img, 22, 26, col("straw", 2))
    put(img, 23, 25, col("cream", 5))
    put(img, 23, 26, col("straw", 3))
    put(img, 24, 25, col("straw", 4))
    put(img, 24, 26, col("straw", 2))
    put(img, 25, 25, col("straw", 3))
    put(img, 25, 26, col("straw", 2))
    put(img, 26, 24, col("straw", 3))
    put(img, 26, 25, col("straw", 4))
    put(img, 26, 26, col("straw", 1))
    put(img, 27, 22, col("straw", 4))
    put(img, 27, 23, col("straw", 3))
    put(img, 27, 24, col("straw", 2))
    put(img, 27, 25, col("straw", 2))

    return img


def draw_vinegar_cruet() -> Image.Image:
    """32x32: Squat chestnut stoneware jug, short pouring beak, single thick handle, cream cloth cap tied on neck."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Opaque floor contact shadow beneath stoneware base
    hline(img, 8, 21, 27, col("ink", 1))
    hline(img, 6, 23, 28, col("ink", 1))
    hline(img, 7, 22, 29, col("ink", 1))
    hline(img, 9, 20, 30, col("ink", 1))
    hline(img, 8, 21, 28, col("ink", 0))
    hline(img, 9, 20, 29, col("ink", 0))

    # Single thick stoneware strap handle on right side (x=20..30, y=10..23)
    # Drawn with clear 2x5 transparent inner hole at x=25..26, y=14..18
    handle_pixels: dict[tuple[int, int], int] = {}
    # Upper arch of thick handle (y=10..13)
    for x in range(21, 28):
        handle_pixels[(x, 10)] = 0
    for x in range(21, 29):
        handle_pixels[(x, 11)] = 0 if x in (21, 28) else (6 if x in (23, 24, 25) else 5)
    for x in range(22, 30):
        handle_pixels[(x, 12)] = 0 if x == 29 else (5 if x < 27 else 4)
    for x in range(23, 30):
        if x == 29:
            handle_pixels[(x, 13)] = 0
        elif x in (25, 26):
            handle_pixels[(x, 13)] = 0  # inner hole top outline
        else:
            handle_pixels[(x, 13)] = 4 if x < 28 else 3

    # Vertical thick strap (y=14..18) with open hole at x=25..26
    for y in range(14, 19):
        handle_pixels[(24, y)] = 0  # inner hole left outline (merges cleanly with belly outline)
        handle_pixels[(27, y)] = 0  # inner hole right outline
        handle_pixels[(28, y)] = 4 if y < 16 else 3
        handle_pixels[(29, y)] = 3 if y < 16 else 2
        handle_pixels[(30, y)] = 0  # outer outline

    # Lower return bend of thick handle into lower belly (y=19..23)
    for x in range(24, 30):
        if x in (25, 26):
            handle_pixels[(x, 19)] = 0  # inner hole bottom outline
        elif x == 29:
            handle_pixels[(x, 19)] = 0
        else:
            handle_pixels[(x, 19)] = 3 if x == 27 else 2
    for x in range(23, 30):
        handle_pixels[(x, 20)] = 0 if x == 29 else (3 if x in (25, 26) else 2)
    for x in range(22, 29):
        handle_pixels[(x, 21)] = 0 if x == 28 else (2 if x < 26 else 1)
    for x in range(22, 28):
        handle_pixels[(x, 22)] = 0 if x >= 26 else 1
    for x in range(22, 26):
        handle_pixels[(x, 23)] = 0

    for (hx, hy), h_idx in handle_pixels.items():
        put(img, hx, hy, col("cha", h_idx))

    # Squat chestnut stoneware jug body centered at cx = 14.0 (x=4..24 at widest belly)
    spans: dict[int, tuple[int, int]] = {
        11: (9, 19),
        12: (7, 21),
        13: (6, 22),
        14: (5, 23),
        15: (4, 24),
        16: (4, 24),
        17: (4, 24),
        18: (4, 24),
        19: (4, 24),
        20: (4, 24),
        21: (4, 24),
        22: (5, 23),
        23: (5, 23),
        24: (6, 22),
        25: (7, 21),
        26: (7, 21),
        27: (8, 20),
        28: (10, 18),
    }

    for y, (xl, xr) in spans.items():
        half_w = max(1.0, (xr - xl) / 2.0)
        mid_x = (xl + xr) / 2.0
        ny = (y - 18.0) / 8.5

        for x in range(xl, xr + 1):
            # Exterior outline of stoneware body
            is_left_edge = x == xl
            is_right_edge = x == xr
            is_bottom_edge = (y == 28) or (y in (26, 27) and (x < spans[y + 1][0] or x > spans[y + 1][1]))

            if is_left_edge or is_right_edge or is_bottom_edge:
                # Blend handle weld smoothly on right shoulder/lower belly
                if is_right_edge and y in (11, 12):
                    put(img, x, y, col("cha", 3))
                elif is_right_edge and y in (20, 21):
                    put(img, x, y, col("cha", 2))
                else:
                    put(img, x, y, col("cha", 0))
                continue

            nx = (x - mid_x) / half_w
            nz_sq = max(0.05, 1.0 - 0.75 * nx * nx - 0.55 * ny * ny)
            nz = math.sqrt(nz_sq)

            # Top-left directional light for 3/4 view
            dot = -0.52 * nx - 0.55 * ny + 0.65 * nz

            # Subtle salt-glaze stoneware stipple
            if (x * 5 + y * 3) % 11 == 0:
                dot += 0.06
            elif (x * 7 + y * 2) % 13 == 0:
                dot -= 0.05

            if dot > 0.78:
                idx = 6
            elif dot > 0.56:
                idx = 5
            elif dot > 0.34:
                idx = 4
            elif dot > 0.12:
                idx = 3
            elif dot > -0.12:
                idx = 2
            else:
                idx = 1

            # Stoneware foot ring at y=26..27
            if y >= 26:
                idx = max(1, min(4, idx - 1))
                if y == 26 and 8 <= x <= 11:
                    idx = 4

            put(img, x, y, col("cha", idx))

    # 3/4 curved wheel-thrown pottery rib across upper belly (curves downward in front)
    for x in range(5, 24):
        curve = int(round(1.6 * math.sin(math.pi * (x - 4) / 20.0)))
        gy = 16 + curve
        put(img, x, gy, col("cha", 2 if x < 17 else 1))
        put(img, x, gy + 1, col("cha", 6 if x < 13 else (5 if x < 19 else 3)))

    # Crisp salt-glaze specular window highlight on upper-left shoulder
    for sx, sy in ((8, 13), (9, 13), (7, 14), (8, 14), (9, 14), (7, 15), (8, 15)):
        put(img, sx, sy, col("cha", 7))
    put(img, 7, 18, col("cha", 6))
    put(img, 7, 19, col("cha", 7))

    # Cast shadow under handle junction on right belly
    put(img, 23, 13, col("cha", 1))
    put(img, 23, 22, col("cha", 1))

    # Short pouring beak on upper-left neck/rim (x=2..9, y=6..11) showing 3/4 top open channel
    # Outer beak outline
    hline(img, 4, 8, 6, col("cha", 0))
    put(img, 3, 7, col("cha", 0))
    put(img, 2, 7, col("cha", 0))
    put(img, 2, 8, col("cha", 0))
    put(img, 3, 9, col("cha", 0))
    put(img, 4, 10, col("cha", 0))
    put(img, 5, 11, col("cha", 0))
    put(img, 6, 11, col("cha", 0))

    # Open recessed V-trough inside beak (seen from 3/4 top)
    hline(img, 4, 8, 7, col("cha", 1))
    put(img, 3, 8, col("cha", 5))
    hline(img, 5, 8, 8, col("cha", 2))
    # Glazed front lip & underside curve of short beak
    put(img, 4, 8, col("cha", 6))
    put(img, 4, 9, col("cha", 6))
    put(img, 5, 9, col("cha", 6))
    put(img, 6, 9, col("cha", 5))
    put(img, 7, 9, col("cha", 4))
    put(img, 5, 10, col("cha", 4))
    put(img, 6, 10, col("cha", 4))
    put(img, 7, 10, col("cha", 3))
    put(img, 8, 10, col("cha", 3))
    put(img, 7, 11, col("cha", 4))
    put(img, 8, 11, col("cha", 3))

    # Shadow cast onto stoneware shoulder beneath cream cloth skirt (y=12..13)
    for x in range(8, 21):
        cy = 12 if x in (8, 9, 19, 20) else 13
        put(img, x, cy, col("cha", 1))

    # Cream cloth cap covering wide mouth & tied around wide neck (x=7..21, y=2..12)
    # 3/4 elliptical top plane of cream cloth cap (y=2..8, x=8..20)
    cap_top_spans: dict[int, tuple[int, int]] = {
        2: (11, 17),
        3: (9, 19),
        4: (8, 20),
        5: (8, 20),
        6: (8, 20),
        7: (8, 20),
        8: (9, 19),
    }
    for y, (xl, xr) in cap_top_spans.items():
        for x in range(xl, xr + 1):
            is_border = (
                y == 2
                or x == xl
                or x == xr
                or (y == 3 and (x < cap_top_spans[2][0] or x > cap_top_spans[2][1]))
            )
            if is_border and y <= 7:
                put(img, x, y, col("cream", 0))
            else:
                # Top-left lit stretched linen cap
                dist_tl = (x - 11.5) * 0.12 + (y - 4.0) * 0.18
                if dist_tl < 0.15:
                    c_idx = 6
                elif dist_tl < 0.55:
                    c_idx = 5
                elif dist_tl < 0.95:
                    c_idx = 4
                else:
                    c_idx = 3
                # Radial cloth fold lines pulling toward neck tie
                if (x, y) in ((12, 6), (12, 7), (16, 6), (15, 7), (18, 5)):
                    c_idx = max(2, c_idx - 1)
                put(img, x, y, col("cream", c_idx))

    # Pleated cream cloth frill/skirt flaring below tie string (y=9..12, x=7..21)
    for x in range(7, 22):
        wave = 1 if (x % 3 == 1) else 0
        y_bot = 11 + wave
        if x in (7, 21):
            y_bot = 10
        for y in range(9, y_bot + 1):
            if x in (7, 21) or y == y_bot:
                put(img, x, y, col("cream", 0))
            else:
                # Vertical cloth pleats shaded left-to-right
                pleat = 5 if (x % 3 == 0 and x < 16) else (4 if x < 17 else 3)
                if x % 3 == 2:
                    pleat = max(1, pleat - 2)
                put(img, x, y, col("cream", pleat))

    # Twine tie cinched snugly around wide neck in 3/4 curve (y=8..9) + knot & tails
    for x in range(8, 21):
        ty = 8 if x in (8, 9, 19, 20) else 9
        if x in (8, 20):
            put(img, x, ty, col("straw", 0))
        else:
            t_sh = 4 if x < 12 else (3 if x < 16 else 2)
            put(img, x, ty, col("straw", t_sh))
            put(img, x, ty - 1, col("cream", 2 if x > 14 else 3))

    # Tied twine knot and two short hanging tails at front-right of neck (x=15..18, y=9..12)
    put(img, 15, 9, col("straw", 0))
    put(img, 16, 9, col("straw", 4))
    put(img, 17, 9, col("straw", 2))
    put(img, 16, 10, col("straw", 3))
    put(img, 15, 11, col("straw", 4))
    put(img, 15, 12, col("straw", 0))
    put(img, 17, 10, col("straw", 2))
    put(img, 18, 11, col("straw", 3))
    put(img, 18, 12, col("straw", 0))

    return img


def draw_deep_cubby_interior(img: Image.Image, x0: int, y0: int, x1: int, y1: int) -> None:
    """Draws a deep 3/4-perspective open pine pigeonhole cubby interior."""
    floor_top = y1 - 3
    side_x = x1 - 2

    # Deep recessed back wall (shaded top-left cast shadow from cabinet frame)
    for y in range(y0, floor_top):
        for x in range(x0, side_x + 1):
            if y <= y0 + 1 or x <= x0 + 1:
                put(img, x, y, col("wood", 0))
            elif y <= y0 + 3:
                put(img, x, y, col("cedar", 0))
            else:
                put(img, x, y, col("cedar", 1))
        # Subtle back-board horizontal plank seam
        if y == y0 + 4:
            hline(img, x0 + 2, side_x, y, col("cedar", 0))

    # Visible inner right side wall going back in 3/4 depth
    for y in range(y0, y1 + 1):
        for x in range(side_x + 1, x1 + 1):
            diag_floor_y = floor_top + (x - side_x)
            if y < diag_floor_y:
                sh = 1 if y < y0 + 3 else 2
                put(img, x, y, col("cedar", sh))
            elif y == diag_floor_y:
                put(img, x, y, col("cedar", 0))

    # Visible horizontal recessed cubby floor plane
    hline(img, x0, side_x, floor_top, col("cedar", 0))
    for y in range(floor_top + 1, y1 + 1):
        depth_t = y - floor_top  # 1..3 from back to front opening
        max_x = min(x1, side_x + depth_t)
        for x in range(x0, max_x + 1):
            if x == max_x and x > side_x:
                put(img, x, y, col("cedar", 0))
            else:
                sh = min(4, 1 + depth_t)
                if x <= x0 + 1:
                    sh = max(1, sh - 1)
                put(img, x, y, col("cedar", sh))


def draw_parcel_pigeonholes() -> Image.Image:
    """32x48: Narrow pine cabinet, four deep open cubbies, bulging blue knotted bundle, rolled red cloak."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Opaque floor contact shadow beneath narrow cabinet feet
    rect(img, 2, 44, 29, 46, col("ink", 1))
    rect(img, 4, 44, 27, 45, col("ink", 0))
    put(img, 2, 46, (0, 0, 0, 0))
    put(img, 29, 46, (0, 0, 0, 0))

    # Visible 3/4 top plane of narrow pine cabinet (x=2..29, y=2..14 -> ~30% of cabinet height)
    rect(img, 2, 2, 29, 14, col("cedar", 0))
    for y in range(3, 13):
        for x in range(3, 29):
            # Warm honey-pine planks lit from top-left
            if y in (6, 10):
                # Plank join seams
                put(img, x, y, col("cedar", 3 if x < 20 else 2))
            else:
                base = 6 if (x + y < 22) else (5 if (x + y < 34) else 4)
                if y in (7, 11) and x < 22:
                    base = 6
                # Subtle pine woodgrain streaks and small knot
                if (y == 4 and 14 <= x <= 18) or (y == 8 and 8 <= x <= 12) or (y == 12 and 20 <= x <= 25):
                    base = max(4, base - 1)
                put(img, x, y, col("cedar", base))
    # Tiny pine wood knot on top surface
    put(img, 21, 5, col("cedar", 3))
    put(img, 22, 5, col("cedar", 4))

    # Overhanging front moulded cornice edge (y=13..14)
    for x in range(3, 29):
        put(img, x, 13, col("cedar", 6 if x < 17 else 5))
        put(img, x, 14, col("cedar", 3 if x < 18 else 2))

    # Main narrow pine cabinet body (x=3..28, y=15..45)
    rect(img, 3, 15, 28, 42, col("cedar", 0))

    # Under-cornice shadow & upper frame rail (y=15..16)
    hline(img, 4, 27, 15, col("cedar", 1))
    for x in range(4, 28):
        put(img, x, 16, col("cedar", 4 if x < 17 else 3))

    # Outer vertical pine side walls (x=4 and x=27)
    for y in range(16, 42):
        put(img, 4, y, col("cedar", 5 if y < 30 else 4))
        put(img, 27, y, col("cedar", 3 if y < 30 else 2))

    # Center vertical pine divider (x=15..16, y=17..40)
    for y in range(17, 41):
        put(img, 15, y, col("cedar", 4 if y < 32 else 3))
        put(img, 16, y, col("cedar", 2))

    # Middle horizontal shelf (y=28..29, x=4..27)
    for x in range(4, 28):
        put(img, x, 28, col("cedar", 5 if x < 17 else 4))
        put(img, x, 29, col("cedar", 3 if x < 17 else 2))

    # Bottom shelf sill & notched pine bracket-foot plinth (y=41..45, x=3..28)
    for x in range(4, 28):
        put(img, x, 41, col("cedar", 5 if x < 17 else 4))
        put(img, x, 42, col("cedar", 3 if x < 17 else 2))
    hline(img, 3, 28, 43, col("cedar", 0))
    hline(img, 4, 9, 43, col("cedar", 2))
    hline(img, 22, 27, 43, col("cedar", 1))

    # Left and right pine bracket feet (y=43..45)
    rect(img, 3, 43, 9, 45, col("cedar", 0))
    hline(img, 4, 8, 43, col("cedar", 3))
    hline(img, 4, 7, 44, col("cedar", 2))

    rect(img, 22, 43, 28, 45, col("cedar", 0))
    hline(img, 23, 27, 43, col("cedar", 2))
    hline(img, 24, 27, 44, col("cedar", 1))

    # Draw all four deep open 3/4 cubbies first (2x2 pigeonhole layout: each 10x11 px)
    draw_deep_cubby_interior(img, 5, 17, 14, 27)   # Top-left cubby
    draw_deep_cubby_interior(img, 17, 17, 26, 27)  # Top-right cubby (remains open & empty)
    draw_deep_cubby_interior(img, 5, 30, 14, 40)   # Bottom-left cubby (remains open & empty)
    draw_deep_cubby_interior(img, 17, 30, 26, 40)  # Bottom-right cubby

    # Item 1: Blue knotted cloth bundle bulging out of top-left cubby (x=4..14, y=17..28)
    # Cast shadow of bulging bundle onto middle shelf & top of lower cubby rail
    hline(img, 6, 13, 29, col("cedar", 0))
    put(img, 5, 28, col("cedar", 1))
    put(img, 14, 28, col("cedar", 1))

    # Knot & two tied cloth bunny-ears at top of bundle (y=17..20)
    # Left knot ear
    put(img, 6, 17, col("blue", 0))
    put(img, 7, 17, col("blue", 0))
    put(img, 5, 18, col("blue", 0))
    put(img, 6, 18, col("blue", 5))
    put(img, 7, 18, col("blue", 4))
    put(img, 8, 18, col("blue", 0))
    put(img, 6, 19, col("blue", 0))
    put(img, 7, 19, col("blue", 3))

    # Right knot ear
    put(img, 12, 17, col("blue", 0))
    put(img, 13, 17, col("blue", 0))
    put(img, 11, 18, col("blue", 0))
    put(img, 12, 18, col("blue", 4))
    put(img, 13, 18, col("blue", 3))
    put(img, 14, 18, col("blue", 0))
    put(img, 12, 19, col("blue", 2))
    put(img, 13, 19, col("blue", 0))

    # Central tight knot (x=8..11, y=18..20)
    put(img, 9, 18, col("blue", 0))
    put(img, 10, 18, col("blue", 0))
    put(img, 8, 19, col("blue", 4))
    put(img, 9, 19, col("blue", 5))
    put(img, 10, 19, col("blue", 4))
    put(img, 11, 19, col("blue", 2))
    hline(img, 8, 11, 20, col("blue", 1))

    # Plump bulging blue sack body protruding past pine frame & middle shelf (y=20..28)
    bundle_spans: dict[int, tuple[int, int]] = {
        20: (6, 13),
        21: (5, 14),
        22: (4, 14),
        23: (4, 14),
        24: (4, 14),
        25: (4, 14),
        26: (5, 14),
        27: (5, 13),
        28: (6, 12),
    }
    for y, (xl, xr) in bundle_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl
                or x == xr
                or y == 28
                or (y == 20 and x in (6, 7, 12, 13))
                or (y == 27 and x == 13)
            )
            if is_edge:
                put(img, x, y, col("blue", 0))
            else:
                nx = (x - 9.0) / 4.8
                ny = (y - 24.0) / 4.2
                nz = math.sqrt(max(0.05, 1.0 - 0.7 * nx * nx - 0.7 * ny * ny))
                dot = -0.5 * nx - 0.5 * ny + 0.7 * nz
                if dot > 0.75:
                    b_idx = 5
                elif dot > 0.50:
                    b_idx = 4
                elif dot > 0.22:
                    b_idx = 3
                else:
                    b_idx = 2
                put(img, x, y, col("blue", b_idx))

    # Cloth tension creases radiating from the top knot
    put(img, 8, 21, col("blue", 2))
    put(img, 7, 22, col("blue", 3))
    put(img, 10, 21, col("blue", 2))
    put(img, 11, 22, col("blue", 1))
    put(img, 11, 23, col("blue", 2))

    # Item 2: Rolled red cloak inside bottom-right cubby (x=18..25, y=31..41)
    # Shadow cast onto bottom pine sill beneath protruding cloak roll
    hline(img, 19, 24, 41, col("cedar", 1))
    hline(img, 20, 23, 42, col("cedar", 1))

    # Upper cylindrical wool roll receding back into cubby (y=31..35, x=18..25)
    hline(img, 19, 24, 31, col("red", 0))
    for y in range(32, 36):
        put(img, 18, y, col("red", 0))
        put(img, 19, y, col("red", 4 if y == 32 else 5))
        put(img, 20, y, col("red", 5))
        put(img, 21, y, col("red", 4))
        put(img, 22, y, col("red", 3))
        put(img, 23, y, col("red", 2))
        put(img, 24, y, col("red", 1))
        put(img, 25, y, col("red", 0))

    # Leather tie strap & brass buckle cinching the rolled red cloak (y=32..34)
    put(img, 19, 33, col("darkwood", 3))
    put(img, 20, 32, col("darkwood", 4))
    put(img, 21, 32, col("straw", 5))  # small brass buckle catchlight
    put(img, 22, 32, col("darkwood", 3))
    put(img, 23, 33, col("darkwood", 2))
    put(img, 24, 34, col("darkwood", 1))

    # Protruding circular front face of rolled red cloak showing tight spiral swirl (y=35..41)
    cloak_front: list[tuple[int, int, int]] = [
        # Outer rim outline of front roll face
        (19, 34, 0), (20, 34, 0), (21, 34, 0), (22, 34, 0), (23, 34, 0), (24, 34, 0),
        (18, 35, 0), (25, 35, 0),
        (18, 36, 0), (25, 36, 0),
        (18, 37, 0), (25, 37, 0),
        (18, 38, 0), (25, 38, 0),
        (18, 39, 0), (25, 39, 0),
        (19, 40, 0), (24, 40, 0),
        (20, 41, 0), (21, 41, 0), (22, 41, 0), (23, 41, 0),
        # Rolled wool layers & clockwise spiral coil
        (19, 35, 5), (20, 35, 5), (21, 35, 4), (22, 35, 4), (23, 35, 3), (24, 35, 2),
        (19, 36, 5), (20, 36, 1), (21, 36, 0), (22, 36, 1), (23, 36, 4), (24, 36, 2),
        (19, 37, 4), (20, 37, 0), (21, 37, 5), (22, 37, 4), (23, 37, 0), (24, 37, 2),
        (19, 38, 4), (20, 38, 1), (21, 38, 4), (22, 38, 0), (23, 38, 1), (24, 38, 2),
        (19, 39, 3), (20, 39, 3), (21, 39, 2), (22, 39, 2), (23, 39, 2), (24, 39, 1),
        (20, 40, 2), (21, 40, 2), (22, 40, 1), (23, 40, 1),
    ]
    for cx, cy, r_idx in cloak_front:
        put(img, cx, cy, col("red", r_idx))

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-tavern-truckle-bed", (48, 32), draw_truckle_bed()),
        ("fa-pub-vinegar-cruet", (32, 32), draw_vinegar_cruet()),
        ("fa-guest-parcel-pigeonholes", (32, 48), draw_parcel_pigeonholes()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()