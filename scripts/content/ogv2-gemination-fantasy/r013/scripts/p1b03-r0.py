import math
import os
from pathlib import Path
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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(
    img: Image.Image,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=color)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_drill_core_rack() -> Image.Image:
    """48x32: Five stone drill cores side by side in a sloped iron cradle."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    stone = PAL["stone"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    kawara = PAL["kawara"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under cradle feet and front beam
    hline(img, 2, 44, 28, ink[1])
    hline(img, 3, 43, 28, ink[0])
    hline(img, 1, 45, 29, ink[1])
    hline(img, 2, 44, 29, ink[0])
    hline(img, 2, 8, 30, ink[1])
    hline(img, 3, 7, 30, ink[0])
    hline(img, 20, 26, 30, ink[1])
    hline(img, 21, 25, 30, ink[0])
    hline(img, 38, 44, 30, ink[1])
    hline(img, 39, 43, 30, ink[0])

    # 2. Rear iron headboard & dark sloped cradle bed
    rect(img, 5, 5, 41, 23, kuro[1])
    hline(img, 3, 43, 2, steel[0])
    hline(img, 3, 24, 3, steel[5])
    hline(img, 25, 43, 3, steel[4])
    hline(img, 3, 43, 4, steel[3])
    hline(img, 3, 43, 5, steel[1])

    # Left sloped iron side cheek & rear post (x = 2..5)
    rect(img, 2, 2, 5, 25, steel[2])
    vline(img, 2, 2, 25, steel[0])
    vline(img, 5, 2, 22, steel[0])
    hline(img, 2, 5, 2, steel[0])
    px(img, 3, 3, steel[6])
    px(img, 4, 3, steel[4])
    vline(img, 3, 4, 10, steel[4])
    vline(img, 4, 4, 10, steel[3])
    px(img, 3, 6, steel[6])  # rivet on rear post
    # Sloped top step of left cheek descending forward
    hline(img, 3, 4, 11, steel[5])
    vline(img, 3, 12, 16, steel[4])
    vline(img, 4, 12, 16, steel[3])
    hline(img, 3, 4, 17, steel[5])
    vline(img, 3, 18, 24, steel[4])
    vline(img, 4, 18, 24, steel[2])

    # Right sloped iron side cheek & rear post (x = 41..44)
    rect(img, 41, 2, 44, 25, steel[2])
    vline(img, 41, 2, 22, steel[0])
    vline(img, 44, 2, 25, steel[0])
    hline(img, 41, 44, 2, steel[0])
    px(img, 42, 3, steel[4])
    px(img, 43, 3, steel[3])
    vline(img, 42, 4, 10, steel[3])
    vline(img, 43, 4, 10, steel[1])
    px(img, 42, 6, steel[5])  # rivet
    hline(img, 42, 43, 11, steel[4])
    vline(img, 42, 12, 16, steel[3])
    vline(img, 43, 12, 16, steel[1])
    hline(img, 42, 43, 17, steel[4])
    vline(img, 42, 18, 24, steel[3])
    vline(img, 43, 18, 24, steel[1])

    # 3. Five cylindrical drill cores (x = 6..40, each 7px wide)
    def core_band(core_idx: int, u: int) -> str:
        if core_idx == 0:
            if u <= 5:
                return "stone"
            if u <= 8:
                return "ochre"
            if u <= 10:
                return "stone"
            if u <= 13:
                return "slate"
            return "ochre"
        if core_idx == 1:
            if u <= 6:
                return "slate"
            if u <= 8:
                return "stone"
            if u <= 11:
                return "ochre"
            if u <= 14:
                return "slate"
            return "stone"
        if core_idx == 2:
            if u <= 6:
                return "ochre"
            if u <= 9:
                return "slate"
            if u <= 11:
                return "stone"
            if u <= 14:
                return "ochre"
            return "slate"
        if core_idx == 3:
            if u <= 5:
                return "stone"
            if u <= 8:
                return "slate"
            if u <= 11:
                return "ochre"
            if u <= 13:
                return "stone"
            return "slate"
        # core_idx == 4
        if u <= 6:
            return "ochre"
        if u <= 8:
            return "stone"
        if u <= 11:
            return "slate"
        if u <= 14:
            return "ochre"
        return "stone"

    stone_shades = [stone[1], stone[3], stone[5], stone[4], stone[3], stone[2], stone[0]]
    ochre_shades = [orange[1], orange[3], yellow[4], orange[4], orange[3], orange[2], orange[0]]
    slate_shades = [kawara[1], kawara[3], kawara[5], kawara[4], kawara[3], kawara[2], kawara[0]]
    ring_offset = [2, 1, 0, 0, 0, 1, 2]

    for i in range(5):
        cx = 6 + i * 7
        # Draw sloped cylindrical back (y = 4..18)
        for y in range(4, 19):
            for dx in range(7):
                if y == 4 and dx not in (2, 3, 4):
                    continue
                if y == 5 and dx in (0, 6):
                    continue
                u = y - ring_offset[dx]
                btype = core_band(i, u)
                if btype == "ochre":
                    shades = ochre_shades
                    dark_out = orange[0]
                elif btype == "slate":
                    shades = slate_shades
                    dark_out = kawara[0]
                else:
                    shades = stone_shades
                    dark_out = stone[0]

                if y == 4 or (y == 5 and dx in (1, 5)):
                    col = dark_out
                elif i == 0 and dx == 0:
                    col = dark_out
                else:
                    col = shades[dx]
                    # Subtle mineral texture speckle along cylinder top
                    if dx == 4 and (y + i * 2) % 5 == 0 and btype == "stone":
                        col = stone[2]
                px(img, cx + dx, y, col)

        # Draw pale circular cut end facing forward (7x7 disc at y = 16..22)
        circle_spans = [
            (2, 4),  # ry = 0 (y = 16)
            (1, 5),  # ry = 1 (y = 17)
            (0, 6),  # ry = 2 (y = 18)
            (0, 6),  # ry = 3 (y = 19)
            (0, 6),  # ry = 4 (y = 20)
            (1, 5),  # ry = 5 (y = 21)
            (2, 4),  # ry = 6 (y = 22)
        ]
        for ry, (x_min, x_max) in enumerate(circle_spans):
            y = 16 + ry
            for dx in range(x_min, x_max + 1):
                is_edge = (
                    ry in (0, 6)
                    or dx in (x_min, x_max)
                    or (ry == 1 and dx in (1, 5))
                    or (ry == 5 and dx in (1, 5))
                )
                if is_edge:
                    if ry == 0 or (ry == 1 and dx == 1) or (ry == 2 and dx == 0):
                        col = cream[2]  # lit top-left sawed rim
                    elif ry <= 2 and dx >= 5:
                        col = cream[1]
                    elif ry >= 5 or dx == 6:
                        col = cream[0]  # dark bottom-right outline
                    else:
                        col = cream[1]
                else:
                    # Pale cut rock interior lit from top-left
                    if dx <= 2 and ry <= 2:
                        col = cream[6]
                    elif dx + ry <= 5:
                        col = cream[5]
                    elif dx == 3 and ry == 3:
                        col = cream[3]  # subtle drill center pit
                    elif dx + ry >= 8:
                        col = cream[3]
                    else:
                        col = cream[4]
                px(img, cx + dx, y, col)

    # 4. Front scalloped iron cradle beam, saddle teeth, and flared feet
    # Saddle teeth rising between circular core ends
    for sx in (5, 12, 19, 26, 33, 40):
        px(img, sx, 21, steel[4] if sx < 30 else steel[3])
        px(img, sx, 22, steel[3] if sx < 30 else steel[2])
        if sx in (12, 19, 26, 33):
            px(img, sx + 1, 22, steel[1])

    # Main front cross-beam (y = 23..26)
    hline(img, 2, 44, 23, steel[3])
    px(img, 2, 23, steel[0])
    px(img, 44, 23, steel[0])
    for i in range(5):
        cx = 6 + i * 7
        hline(img, cx + 2, cx + 4, 23, steel[1])  # core shadow in iron notch
    for sx in (5, 12, 19, 26, 33, 40):
        px(img, sx, 23, steel[5] if sx <= 26 else steel[4])

    hline(img, 3, 43, 24, steel[2])
    px(img, 2, 24, steel[0])
    px(img, 44, 24, steel[0])
    for rx in (4, 12, 19, 26, 33, 42):
        px(img, rx, 24, steel[5] if rx <= 26 else steel[4])  # dwarven rivets

    hline(img, 3, 43, 25, steel[1])
    px(img, 2, 25, steel[0])
    px(img, 44, 25, steel[0])
    hline(img, 7, 20, 26, steel[0])
    hline(img, 26, 39, 26, steel[0])

    # Flared left iron foot (x = 1..7, y = 25..29)
    rect(img, 2, 25, 6, 28, steel[2])
    vline(img, 2, 25, 26, steel[0])
    px(img, 1, 27, steel[0])
    px(img, 1, 28, steel[0])
    px(img, 3, 25, steel[4])
    px(img, 3, 26, steel[4])
    px(img, 2, 27, steel[5])
    px(img, 3, 27, steel[4])
    px(img, 2, 28, steel[3])
    vline(img, 6, 26, 28, steel[1])
    vline(img, 7, 27, 28, steel[0])
    hline(img, 2, 6, 29, steel[0])

    # Center iron support bracket (x = 21..25, y = 26..28)
    rect(img, 21, 26, 25, 28, steel[1])
    vline(img, 21, 26, 28, steel[0])
    vline(img, 25, 26, 28, steel[0])
    vline(img, 22, 26, 27, steel[3])
    hline(img, 21, 25, 28, steel[0])

    # Flared right iron foot (x = 39..45, y = 25..29)
    rect(img, 40, 25, 44, 28, steel[1])
    vline(img, 39, 27, 28, steel[0])
    vline(img, 44, 25, 26, steel[0])
    px(img, 45, 27, steel[0])
    px(img, 45, 28, steel[0])
    px(img, 40, 27, steel[3])
    px(img, 41, 26, steel[3])
    px(img, 41, 27, steel[2])
    px(img, 44, 27, steel[2])
    hline(img, 40, 44, 29, steel[0])

    return img


def draw_piston_stool() -> Image.Image:
    """32x32: Square oxblood leather seat, thick brass piston, 2 steel collars, flared cast-iron foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow around flared foot
    hline(img, 4, 27, 28, ink[1])
    hline(img, 3, 28, 29, ink[1])
    hline(img, 5, 26, 29, ink[0])
    hline(img, 7, 24, 30, ink[1])
    hline(img, 9, 22, 30, ink[0])

    # 2. Broad cast-iron foot flaring toward the viewer (y = 22..29, x = 4..27)
    # Upper hub socket receiving piston (y = 22..23)
    hline(img, 10, 21, 22, kuro[2])
    px(img, 10, 22, kuro[0])
    px(img, 11, 22, kuro[4])
    px(img, 20, 22, kuro[1])
    px(img, 21, 22, kuro[0])

    # Bell neck & flaring conical skirt (y = 23..27)
    flare_rows = [
        (23, 9, 22, [0, 3, 5, 4, 4, 3, 3, 3, 2, 2, 1, 1, 1, 0]),
        (24, 7, 24, [0, 3, 5, 5, 4, 4, 3, 3, 4, 3, 3, 2, 2, 2, 1, 1, 1, 0]),
        (25, 5, 26, [0, 3, 5, 6, 4, 4, 3, 3, 3, 5, 4, 3, 3, 2, 2, 3, 2, 2, 1, 1, 1, 0]),
        (26, 4, 27, [0, 4, 5, 4, 3, 3, 4, 3, 3, 3, 5, 4, 3, 3, 2, 2, 2, 3, 2, 2, 1, 1, 1, 0]),
        (27, 4, 27, [0, 2, 3, 3, 2, 2, 2, 3, 3, 3, 4, 3, 3, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 0]),
    ]
    for y, x1, x2, idxs in flare_rows:
        for i, x in enumerate(range(x1, x2 + 1)):
            px(img, x, y, kuro[idxs[i]])

    # Forward-curving heavy flange lip & rivets (flaring toward viewer at y = 27..29)
    hline(img, 5, 26, 28, kuro[0])
    hline(img, 8, 16, 28, kuro[2])
    hline(img, 17, 23, 28, kuro[1])
    hline(img, 8, 23, 29, kuro[0])

    # Heavy cast-iron anchor bolts on the flared flange
    for bx, by in ((6, 26), (11, 27), (20, 27), (25, 26)):
        px(img, bx, by, kuro[6] if bx < 16 else kuro[5])
        px(img, bx + 1, by, kuro[1])

    # 3. Thick brass piston (x = 12..19, y = 13..22)
    brass_row = [
        yellow[0],
        yellow[3],
        yellow[5],
        yellow[4],
        yellow[3],
        yellow[2],
        yellow[1],
        yellow[0],
    ]
    brass_shadow_row = [
        yellow[0],
        yellow[2],
        yellow[3],
        yellow[3],
        yellow[2],
        yellow[1],
        yellow[1],
        yellow[0],
    ]
    for y in range(13, 23):
        row_cols = brass_shadow_row if y in (13, 17, 21) else brass_row
        for dx, col in enumerate(row_cols):
            px(img, 12 + dx, y, col)
    # Curved piston seating seam into cast-iron hub
    hline(img, 13, 18, 23, kuro[0])
    hline(img, 14, 17, 23, yellow[1])
    hline(img, 14, 17, 24, kuro[0])

    # 4. Two exposed steel collars (x = 10..21 at y = 15..16 and y = 19..20)
    collar_top = [
        steel[0],
        steel[4],
        steel[6],
        steel[6],
        steel[5],
        steel[4],
        steel[4],
        steel[3],
        steel[3],
        steel[2],
        steel[1],
        steel[0],
    ]
    collar_bot = [
        steel[0],
        steel[2],
        steel[4],
        steel[4],
        steel[3],
        steel[3],
        steel[2],
        steel[2],
        steel[1],
        steel[1],
        steel[0],
        steel[0],
    ]
    for cy in (15, 19):
        for dx in range(12):
            px(img, 10 + dx, cy, collar_top[dx])
            px(img, 10 + dx, cy + 1, collar_bot[dx])
        # Machined locking pin detail on each collar
        px(img, 17, cy, steel[1])
        px(img, 17, cy + 1, steel[0])

    # 5. Iron under-seat mounting plate (y = 12, x = 9..22)
    hline(img, 9, 22, 12, kuro[1])
    px(img, 9, 12, kuro[0])
    hline(img, 10, 14, 12, kuro[2])
    px(img, 22, 12, kuro[0])

    # 6. Square oxblood leather seat (y = 2..11, x = 6..25)
    # Top plane (y = 2..8, 7px tall = clearly visible 3/4 square top)
    hline(img, 8, 23, 2, maple[0])

    hline(img, 7, 24, 3, maple[4])
    px(img, 7, 3, maple[0])
    hline(img, 8, 17, 3, maple[5])
    px(img, 23, 3, maple[3])
    px(img, 24, 3, maple[0])

    for y in range(4, 8):
        px(img, 6, y, maple[0])
        px(img, 7, y, maple[5] if y <= 5 else maple[4])
        hline(img, 8, 22, y, maple[3])
        px(img, 8, y, maple[4])
        px(img, 23, y, maple[2])
        px(img, 24, y, maple[2] if y <= 5 else maple[1])
        px(img, 25, y, maple[0])

    # Four tufted leather button dimples on top cushion
    for tx, ty in ((11, 5), (20, 5), (11, 7), (20, 7)):
        px(img, tx, ty, maple[1])
        px(img, tx + 1, ty, maple[4])
    # Subtle stitched cushion crease connecting tufts
    hline(img, 13, 19, 5, maple[2])
    hline(img, 13, 19, 7, maple[2])

    # Front cushion top-to-front bevel ridge (y = 8)
    px(img, 6, 8, maple[0])
    hline(img, 7, 17, 8, maple[4])
    hline(img, 18, 23, 8, maple[3])
    px(img, 24, 8, maple[2])
    px(img, 25, 8, maple[0])

    # Front vertical leather apron & brass tacks (y = 9..11)
    px(img, 6, 9, maple[0])
    hline(img, 7, 16, 9, maple[2])
    hline(img, 17, 24, 9, maple[1])
    px(img, 25, 9, maple[0])

    px(img, 6, 10, maple[0])
    hline(img, 7, 24, 10, maple[1])
    px(img, 7, 10, maple[2])
    px(img, 25, 10, maple[0])
    # Brass upholstery tacks along front skirt
    for sx in (9, 13, 18, 22):
        px(img, sx, 10, yellow[4] if sx < 16 else yellow[3])

    hline(img, 7, 24, 11, maple[0])

    return img


def draw_sample_drawers() -> Image.Image:
    """32x48: Narrow slate-blue cabinet, 3 deep drawers with copper cup pulls, upper drawer open with striped rock samples."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    tile = PAL["tile"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    white = PAL["white"]
    kawara = PAL["kawara"]
    brick = PAL["brick"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow at cabinet base (y = 45..46)
    hline(img, 9, 22, 45, ink[0])
    hline(img, 3, 28, 46, ink[1])
    hline(img, 4, 27, 46, ink[0])

    # 2. Stepped slate-blue crown (y = 1..11)
    # Lower wider crown terrace wings (x = 3..28, y = 4..11)
    rect(img, 3, 4, 28, 11, tile[3])
    vline(img, 3, 4, 11, tile[0])
    vline(img, 28, 4, 11, tile[0])
    hline(img, 3, 6, 4, tile[0])
    hline(img, 25, 28, 4, tile[0])
    # Left & right terrace wing top lighting
    rect(img, 4, 5, 5, 8, tile[4])
    px(img, 4, 5, tile[5])
    rect(img, 26, 5, 27, 8, tile[3])

    # Upper narrower crown tier (x = 6..25, y = 1..8)
    hline(img, 7, 24, 1, tile[0])
    rect(img, 6, 2, 25, 6, tile[4])
    vline(img, 6, 2, 8, tile[0])
    vline(img, 25, 2, 8, tile[0])
    hline(img, 7, 19, 2, tile[5])
    px(img, 7, 2, tile[6])
    vline(img, 7, 3, 5, tile[5])
    # Recessed top panel detail on upper crown plane
    rect(img, 9, 3, 22, 4, tile[3])
    hline(img, 7, 18, 6, tile[5])
    hline(img, 19, 24, 6, tile[4])

    # Upper crown vertical step face (y = 7..8, x = 6..25)
    hline(img, 7, 17, 7, tile[2])
    hline(img, 18, 24, 7, tile[1])
    hline(img, 6, 25, 8, tile[1])
    px(img, 6, 8, tile[0])
    px(img, 25, 8, tile[0])

    # Lower wider crown front terrace ledge & cornice face (y = 9..11, x = 3..28)
    hline(img, 4, 19, 9, tile[5])
    hline(img, 20, 27, 9, tile[4])
    hline(img, 4, 17, 10, tile[3])
    hline(img, 18, 27, 10, tile[2])
    # Dwarven cornice dentil studs
    for dx in (6, 10, 14, 17, 21, 25):
        px(img, dx, 10, tile[4] if dx < 18 else tile[3])
    hline(img, 3, 28, 11, tile[0])

    # 3. Narrow slate-blue cabinet carcass (x = 5..26, y = 12..43)
    rect(img, 5, 12, 26, 43, tile[2])
    vline(img, 5, 12, 43, tile[0])
    vline(img, 6, 12, 43, tile[4])  # lit left frame stile
    vline(img, 25, 12, 43, tile[1])  # shaded right frame stile
    vline(img, 26, 12, 43, tile[0])

    # Under-crown shadow on recessed stiles
    px(img, 6, 12, tile[2])
    px(img, 25, 12, tile[0])

    # 4. Upper drawer jutting forward (open tray y = 12..17, front face y = 18..25)
    # Drawer wooden interior box & dividers (x = 7..24, y = 12..17)
    rect(img, 7, 12, 24, 17, darkwood[1])
    vline(img, 7, 12, 17, tile[4])   # jutting left slate-blue drawer wall
    vline(img, 24, 12, 17, tile[2])  # jutting right slate-blue drawer wall

    # Compartment 1 (x = 8..11, y = 12..17): Striped ochre & cream sandstone sample
    for y in range(12, 18):
        for x in range(8, 12):
            band = (x + y) % 4
            if y == 12:
                col = darkwood[0] if x == 8 else orange[1]
            elif band == 0:
                col = cream[5]
            elif band == 1:
                col = orange[4]
            elif band == 2:
                col = orange[2]
            else:
                col = cream[3]
            px(img, x, y, col)
    px(img, 9, 13, cream[6])

    # Wooden tray divider 1
    vline(img, 12, 12, 17, darkwood[1])
    vline(img, 12, 13, 16, darkwood[3])

    # Compartment 2 (x = 13..17, y = 12..17): Striped dark slate & white quartz sample
    for y in range(12, 18):
        for x in range(13, 18):
            band = (x - y) % 4
            if y == 12 and x in (13, 17):
                col = kawara[0]
            elif band == 0:
                col = white[5]
            elif band == 1:
                col = kawara[2]
            elif band == 2:
                col = kawara[4]
            else:
                col = white[3]
            px(img, x, y, col)
    px(img, 14, 12, white[6])  # chunky rock crest peeking up

    # Wooden tray divider 2
    vline(img, 18, 12, 17, darkwood[1])
    vline(img, 18, 13, 16, darkwood[3])

    # Compartment 3 (x = 19..23, y = 12..17): Striped red jasper & golden ochre sample
    for y in range(12, 18):
        for x in range(19, 24):
            band = (x + y) % 4
            if y == 12:
                col = brick[1]
            elif band == 0:
                col = brick[4]
            elif band == 1:
                col = yellow[4]
            elif band == 2:
                col = brick[2]
            else:
                col = cream[4]
            px(img, x, y, col)
    px(img, 23, 15, brick[1])
    px(img, 23, 16, brick[1])

    # Helper for drawing a beveled deep drawer face & copper cup pull
    def draw_copper_cup_pull(cy: int) -> None:
        # 6x3 inverted copper cup pull centered at x = 13..18
        px(img, 13, cy, orange[3])
        px(img, 14, cy, orange[5])
        px(img, 15, cy, orange[5])
        px(img, 16, cy, orange[4])
        px(img, 17, cy, orange[4])
        px(img, 18, cy, orange[2])

        px(img, 13, cy + 1, orange[2])
        px(img, 14, cy + 1, orange[4])
        px(img, 15, cy + 1, orange[3])
        px(img, 16, cy + 1, orange[3])
        px(img, 17, cy + 1, orange[2])
        px(img, 18, cy + 1, orange[1])

        px(img, 13, cy + 2, orange[1])
        hline(img, 14, 17, cy + 2, orange[0])  # dark recessed grip pocket under cup
        px(img, 18, cy + 2, tile[1])

    # Upper jutting drawer front face (y = 18..25, x = 6..25)
    # Top thickness rim of jutting drawer front (y = 18)
    px(img, 6, 18, tile[0])
    hline(img, 7, 19, 18, tile[5])
    hline(img, 20, 24, 18, tile[4])
    px(img, 25, 18, tile[0])

    rect(img, 7, 19, 24, 24, tile[3])
    vline(img, 6, 19, 25, tile[0])
    vline(img, 7, 19, 24, tile[4])
    rect(img, 20, 21, 23, 24, tile[2])
    vline(img, 24, 19, 24, tile[1])
    vline(img, 25, 19, 25, tile[0])
    hline(img, 6, 25, 25, tile[0])
    # Corner rivets on upper drawer
    px(img, 8, 19, tile[5])
    px(img, 23, 19, tile[4])
    draw_copper_cup_pull(20)

    # Cast drop shadow thrown by jutting upper drawer onto middle drawer & right stile
    hline(img, 7, 25, 26, tile[0])
    hline(img, 7, 25, 27, tile[1])

    # 5. Middle deep drawer (closed inside carcass: x = 7..24, y = 27..34)
    rect(img, 7, 28, 23, 33, tile[3])
    vline(img, 7, 28, 33, tile[4])
    rect(img, 19, 30, 22, 33, tile[2])
    vline(img, 23, 28, 33, tile[1])
    vline(img, 24, 27, 34, tile[0])
    hline(img, 7, 24, 34, tile[0])
    px(img, 8, 28, tile[4])
    px(img, 22, 28, tile[2])
    draw_copper_cup_pull(29)

    # Horizontal cabinet rail between middle and lower drawers (y = 35)
    hline(img, 6, 17, 35, tile[3])
    hline(img, 18, 25, 35, tile[2])

    # 6. Lower deep drawer (closed inside carcass: x = 7..24, y = 36..43)
    rect(img, 7, 36, 23, 42, tile[3])
    hline(img, 7, 18, 36, tile[4])
    vline(img, 7, 36, 42, tile[4])
    rect(img, 19, 38, 22, 42, tile[2])
    vline(img, 23, 36, 42, tile[1])
    vline(img, 24, 36, 43, tile[0])
    hline(img, 7, 24, 43, tile[0])
    px(img, 8, 37, tile[5])
    px(img, 22, 37, tile[3])
    draw_copper_cup_pull(38)

    # 7. Stepped cabinet base plinth & corner bracket feet (y = 44..45, x = 4..27)
    hline(img, 4, 27, 44, tile[2])
    px(img, 4, 44, tile[0])
    hline(img, 5, 16, 44, tile[4])
    hline(img, 17, 26, 44, tile[2])
    px(img, 27, 44, tile[0])

    # Left foot (x = 4..9, y = 45)
    px(img, 4, 45, tile[0])
    hline(img, 5, 7, 45, tile[3])
    px(img, 8, 45, tile[1])
    px(img, 9, 45, tile[0])

    # Under-skirt apron shadow trim
    hline(img, 10, 21, 44, tile[0])

    # Right foot (x = 22..27, y = 45)
    px(img, 22, 45, tile[0])
    hline(img, 23, 25, 45, tile[2])
    px(img, 26, 45, tile[1])
    px(img, 27, 45, tile[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-dwarven-drill-core-rack", (48, 32), draw_drill_core_rack()),
        ("fa-dwarven-piston-stool", (32, 32), draw_piston_stool()),
        ("fa-dwarven-sample-drawers", (32, 48), draw_sample_drawers()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()