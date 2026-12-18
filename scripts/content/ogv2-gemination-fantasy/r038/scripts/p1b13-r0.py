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
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_tipped_avocado_crate() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    ST = PAL["steel"]
    FL = PAL["foliage"]
    SW = PAL["straw"]
    AS = PAL["asphalt"]

    # Soft opaque contact shadow under crate and lowered front board
    hspan(img, 20, 4, 28, AS[0])
    hspan(img, 21, 3, 28, AS[0])
    fill_rect(img, 3, 27, 29, 29, AS[0])
    hspan(img, 30, 5, 27, AS[1])
    put_px(img, 29, 27, AS[1])
    put_px(img, 29, 29, AS[1])
    put_px(img, 3, 29, AS[1])

    # --- Tipped Slat Crate Top Plane (y=2..11) ---
    # 3/4 perspective slight flare: back y=2 spans x=6..25, expanding to x=4..27 at y=6..11
    hspan(img, 2, 6, 25, W[0])

    # Back top slat (y=3..4)
    for y in (3, 4):
        put_px(img, 5, y, W[0])
        put_px(img, 26, y, W[0])
        # End-frame tops
        put_px(img, 6, y, W[6] if y == 3 else W[5])
        put_px(img, 7, y, W[5])
        put_px(img, 24, y, W[4])
        put_px(img, 25, y, W[4] if y == 3 else W[3])
    hspan(img, 3, 8, 15, W[6])
    hspan(img, 3, 16, 21, W[5])
    hspan(img, 3, 22, 23, W[4])
    hspan(img, 4, 8, 13, W[5])
    hspan(img, 4, 14, 20, W[4])
    hspan(img, 4, 21, 23, W[3])
    put_px(img, 11, 4, W[4])
    put_px(img, 18, 3, W[4])

    # Slat gap 1 (y=5)
    put_px(img, 5, 5, W[0])
    put_px(img, 6, 5, W[5])
    put_px(img, 7, 5, W[4])
    hspan(img, 5, 8, 23, DW[0])
    put_px(img, 8, 5, W[1])
    put_px(img, 23, 5, W[1])
    put_px(img, 24, 5, W[4])
    put_px(img, 25, 5, W[3])
    put_px(img, 26, 5, W[0])

    # Middle top slat (y=6..7)
    for y in (6, 7):
        put_px(img, 4, y, W[0])
        put_px(img, 27, y, W[0])
        put_px(img, 5, y, W[6] if y == 6 else W[5])
        put_px(img, 6, y, W[5])
        put_px(img, 25, y, W[4])
        put_px(img, 26, y, W[3])
    hspan(img, 6, 7, 15, W[6])
    hspan(img, 6, 16, 22, W[5])
    hspan(img, 6, 23, 24, W[4])
    hspan(img, 7, 7, 14, W[5])
    hspan(img, 7, 15, 21, W[4])
    hspan(img, 7, 22, 24, W[3])
    put_px(img, 6, 6, ST[5])
    put_px(img, 25, 6, ST[4])

    # Slat gap 2 (y=8)
    put_px(img, 4, 8, W[0])
    put_px(img, 5, 8, W[5])
    put_px(img, 6, 8, W[4])
    hspan(img, 8, 7, 24, DW[0])
    put_px(img, 7, 8, W[1])
    put_px(img, 24, 8, W[1])
    put_px(img, 25, 8, W[4])
    put_px(img, 26, 8, W[3])
    put_px(img, 27, 8, W[0])

    # Front top slat & upper front lip (y=9..11)
    for y in (9, 10):
        put_px(img, 4, y, W[0])
        put_px(img, 27, y, W[0])
        put_px(img, 5, y, W[6] if y == 9 else W[5])
        put_px(img, 6, y, W[5])
        put_px(img, 25, y, W[4])
        put_px(img, 26, y, W[3])
    hspan(img, 9, 7, 17, W[6])
    hspan(img, 9, 18, 24, W[5])
    hspan(img, 10, 7, 14, W[5])
    hspan(img, 10, 15, 24, W[4])
    put_px(img, 5, 9, ST[5])
    put_px(img, 26, 9, ST[4])

    # Front thickness of top rim (y=11)
    put_px(img, 4, 11, W[0])
    hspan(img, 11, 5, 15, W[3])
    hspan(img, 11, 16, 26, W[2])
    put_px(img, 27, 11, W[0])

    # --- Open Crate Mouth & Front Posts (y=12..19) ---
    fill_rect(img, 7, 12, 24, 19, DW[0])
    hspan(img, 12, 7, 24, W[0])
    # Faint interior rear slats and side planks
    hspan(img, 14, 8, 23, DW[1])
    hspan(img, 15, 8, 23, DW[2])
    hspan(img, 17, 8, 23, DW[1])
    hspan(img, 18, 7, 24, W[1])
    hspan(img, 19, 7, 24, W[2])
    vspan(img, 7, 13, 18, DW[1])
    vspan(img, 24, 13, 18, DW[0])

    # Left and right front vertical end posts
    for y in range(12, 20):
        put_px(img, 4, y, W[0])
        put_px(img, 5, y, W[4] if y < 17 else W[3])
        put_px(img, 6, y, W[2])
        put_px(img, 7, y, W[0] if y < 18 else W[1])

        put_px(img, 24, y, W[0])
        put_px(img, 25, y, W[1])
        put_px(img, 26, y, W[3] if y < 16 else W[2])
        put_px(img, 27, y, W[0])
    put_px(img, 5, 13, W[5])
    put_px(img, 5, 14, W[5])
    put_px(img, 5, 12, ST[4])
    put_px(img, 5, 18, ST[4])
    put_px(img, 26, 12, ST[3])
    put_px(img, 26, 18, ST[3])

    # --- Lowered Front Board (y=20..28, hinged flat on ground) ---
    # Hinge crease at y=20
    put_px(img, 4, 20, W[0])
    hspan(img, 20, 5, 26, W[1])
    put_px(img, 27, 20, W[0])
    # Small iron hinge straps connecting crate floor to lowered board
    hspan(img, 20, 6, 7, ST[3])
    hspan(img, 21, 6, 7, ST[4])
    hspan(img, 20, 24, 25, ST[2])
    hspan(img, 21, 24, 25, ST[3])

    # Upper slat of lowered front board (y=21..23)
    for y in range(21, 24):
        xL = 4 if y == 21 else 3
        xR = 27 if y == 21 else 28
        put_px(img, xL, y, W[0])
        put_px(img, xR, y, W[0])
        for x in range(xL + 1, xR):
            if x < 14:
                put_px(img, x, y, W[5] if y < 23 else W[4])
            elif x < 22:
                put_px(img, x, y, W[5] if y == 21 else W[4])
            else:
                put_px(img, x, y, W[4] if y == 21 else W[3])

    # Slat seam across lowered front board (y=24)
    put_px(img, 3, 24, W[0])
    hspan(img, 24, 4, 27, W[2])
    put_px(img, 28, 24, W[0])

    # Lower slat of lowered front board (y=25..26)
    for y in (25, 26):
        put_px(img, 3, y, W[0])
        put_px(img, 28, y, W[0])
        for x in range(4, 28):
            if x < 13:
                put_px(img, x, y, W[6] if y == 25 else W[5])
            elif x < 22:
                put_px(img, x, y, W[5] if y == 25 else W[4])
            else:
                put_px(img, x, y, W[4] if y == 25 else W[3])

    # Vertical cross-cleats on lowered front board (x=5..6 and x=25..26)
    for y in range(22, 27):
        put_px(img, 5, y, W[6] if y < 25 else W[5])
        put_px(img, 6, y, W[4])
        put_px(img, 25, y, W[4])
        put_px(img, 26, y, W[3])
    put_px(img, 5, 25, ST[4])
    put_px(img, 26, 25, ST[3])

    # Front thickness of lowered board (y=27) and bottom outline (y=28)
    put_px(img, 3, 27, W[0])
    hspan(img, 27, 4, 15, W[3])
    hspan(img, 27, 16, 27, W[2])
    put_px(img, 28, 27, W[0])
    hspan(img, 28, 3, 28, W[0])

    # Cast shadows of spilled avocados onto the wooden board
    hspan(img, 23, 10, 13, W[2])
    hspan(img, 24, 9, 13, W[1])
    hspan(img, 25, 7, 11, W[2])
    hspan(img, 25, 21, 25, W[1])
    hspan(img, 26, 19, 24, W[2])

    # --- Avocado 1: Whole Pear-Shaped Green Avocado (left, x=5..12, y=16..24) ---
    avo1_rows = {
        16: (9, 10),
        17: (8, 11),
        18: (6, 11),
        19: (5, 12),
        20: (5, 12),
        21: (5, 12),
        22: (5, 11),
        23: (6, 10),
        24: (7, 9),
    }
    for y, (x0, x1) in avo1_rows.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (16, 24):
                put_px(img, x, y, FL[0])
            else:
                if x <= 7 and y <= 20:
                    put_px(img, x, y, FL[4])
                elif x <= 9 and y <= 21:
                    put_px(img, x, y, FL[3])
                elif x <= 10 and y <= 22:
                    put_px(img, x, y, FL[2])
                else:
                    put_px(img, x, y, FL[1])
    # Outline closure & bumpy highlight texture on Avocado 1
    put_px(img, 8, 17, FL[0])
    put_px(img, 6, 18, FL[0])
    put_px(img, 7, 18, FL[0])
    put_px(img, 12, 19, FL[0])
    put_px(img, 11, 22, FL[0])
    put_px(img, 10, 23, FL[0])
    put_px(img, 6, 23, FL[0])
    put_px(img, 9, 17, FL[3])
    put_px(img, 10, 17, FL[2])
    put_px(img, 8, 18, FL[4])
    put_px(img, 9, 18, FL[3])
    put_px(img, 7, 20, FL[4])
    put_px(img, 8, 19, FL[4])
    put_px(img, 9, 20, FL[2])
    put_px(img, 7, 22, FL[2])
    put_px(img, 8, 22, FL[1])
    put_px(img, 10, 16, W[4])  # stem nub

    # --- Avocado 2: Whole Pear-Shaped Green Avocado (back-right in mouth, x=14..23, y=13..18) ---
    avo2_rows = {
        13: (16, 19),
        14: (15, 21),
        15: (14, 22),
        16: (14, 22),
        17: (14, 20),
        18: (15, 19),
    }
    for y, (x0, x1) in avo2_rows.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (13, 18):
                put_px(img, x, y, FL[0])
            else:
                if y == 14 and x <= 18:
                    put_px(img, x, y, FL[4])
                elif x <= 17 and y <= 16:
                    put_px(img, x, y, FL[3])
                elif x <= 19 and y <= 16:
                    put_px(img, x, y, FL[2])
                else:
                    put_px(img, x, y, FL[1])
    put_px(img, 20, 14, FL[0])
    put_px(img, 21, 14, FL[0])
    put_px(img, 21, 17, FL[0])
    put_px(img, 20, 15, FL[3])
    put_px(img, 21, 15, FL[2])
    put_px(img, 16, 15, FL[4])
    put_px(img, 18, 15, FL[3])
    put_px(img, 23, 15, W[4])  # stem nub

    # --- Avocado 3: Cut Pear-Shaped Half with Single Large Brown Pit (x=13..24, y=18..26) ---
    # 1. Outer silhouette filled with dark green skin outline FL[0]
    avo3_rows = {
        18: (19, 22),
        19: (17, 23),
        20: (14, 24),
        21: (13, 24),
        22: (13, 24),
        23: (14, 24),
        24: (15, 23),
        25: (17, 23),
        26: (18, 22),
    }
    for y, (x0, x1) in avo3_rows.items():
        hspan(img, y, x0, x1, FL[0])

    # 2. 3/4 lower green skin cradle (visible thickness below cut face)
    hspan(img, 24, 16, 19, FL[2])
    hspan(img, 24, 20, 22, FL[1])
    hspan(img, 25, 18, 20, FL[2])
    hspan(img, 25, 21, 22, FL[1])

    # 3. Green rind border around the pear-shaped cut top plane
    hspan(img, 19, 18, 22, FL[4])
    hspan(img, 20, 15, 23, FL[4])
    hspan(img, 21, 14, 23, FL[4])
    hspan(img, 22, 14, 23, FL[3])
    hspan(img, 23, 15, 23, FL[3])
    put_px(img, 23, 20, FL[3])
    put_px(img, 23, 21, FL[3])
    put_px(img, 23, 22, FL[2])
    put_px(img, 23, 23, FL[2])

    # 4. Creamy yellow-green flesh interior
    hspan(img, 19, 19, 21, FL[6])
    hspan(img, 20, 17, 22, FL[6])
    hspan(img, 21, 15, 22, FL[6])
    hspan(img, 22, 15, 22, FL[5])
    hspan(img, 23, 17, 22, FL[5])
    # Bright creamy yellow core around neck & pit
    put_px(img, 16, 21, SW[5])
    put_px(img, 17, 21, SW[5])
    put_px(img, 16, 22, SW[5])
    put_px(img, 17, 22, FL[6])
    put_px(img, 18, 20, SW[5])

    # 5. Single large round brown pit (4x4 sphere in belly: x=18..21, y=20..23)
    # Rounded corners keep it spherical rather than square
    put_px(img, 19, 20, W[4])
    put_px(img, 20, 20, W[3])
    put_px(img, 18, 21, W[4])
    put_px(img, 19, 21, W[6])  # glossy top-left specular gleam
    put_px(img, 20, 21, W[4])
    put_px(img, 21, 21, W[2])
    put_px(img, 18, 22, W[3])
    put_px(img, 19, 22, W[4])
    put_px(img, 20, 22, W[2])
    put_px(img, 21, 22, W[0])
    put_px(img, 19, 23, W[2])
    put_px(img, 20, 23, W[0])

    return img


def draw_boat_hook_bench() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    BL = PAL["blue"]
    ST = PAL["steel"]
    W = PAL["wood"]
    AS = PAL["asphalt"]

    # --- Ground Contact Shadows ---
    # Left leg cluster shadow
    hspan(img, 27, 6, 12, AS[1])
    hspan(img, 28, 4, 13, AS[0])
    hspan(img, 29, 4, 13, AS[0])
    hspan(img, 30, 5, 11, AS[1])
    # Right leg cluster shadow
    hspan(img, 27, 35, 41, AS[1])
    hspan(img, 28, 34, 43, AS[0])
    hspan(img, 29, 34, 43, AS[0])
    hspan(img, 30, 36, 42, AS[1])
    # Subtle drop shadow span beneath the plank
    hspan(img, 28, 14, 33, AS[1])

    # --- Bench Rear Legs & Side Trestle Stretchers (3/4 depth) ---
    # Rear-left leg (x=9..11, y=22..26)
    for y in range(22, 26):
        put_px(img, 9, y, W[0])
        put_px(img, 10, y, W[2])
        put_px(img, 11, y, W[0])
    hspan(img, 26, 9, 11, W[0])
    # Left side stretcher bar (y=24..25)
    hspan(img, 24, 7, 10, W[3])
    hspan(img, 25, 7, 10, W[0])

    # Rear-right leg (x=36..38, y=22..26)
    for y in range(22, 26):
        put_px(img, 36, y, W[0])
        put_px(img, 37, y, W[2])
        put_px(img, 38, y, W[0])
    hspan(img, 26, 36, 38, W[0])
    # Right side stretcher bar (y=24..25)
    hspan(img, 24, 37, 40, W[3])
    hspan(img, 25, 37, 40, W[0])

    # Front wooden legs (lower shafts of the salvaged boat-hook poles: y=22..29)
    for y in range(22, 29):
        # Left shaft leg (x=5..8)
        put_px(img, 5, y, W[0])
        put_px(img, 6, y, W[5] if y < 26 else W[4])
        put_px(img, 7, y, W[3])
        put_px(img, 8, y, W[0])
        # Right shaft leg (x=39..42)
        put_px(img, 39, y, W[0])
        put_px(img, 40, y, W[4])
        put_px(img, 41, y, W[2])
        put_px(img, 42, y, W[0])
    hspan(img, 29, 5, 8, W[0])
    hspan(img, 29, 39, 42, W[0])

    # --- Broad Blue Plank (Backless Bench Seat: x=4..43, y=13..22) ---
    # 3/4 perspective flare: y=13 spans x=6..41, y=14..15 spans x=5..42, y=16..22 spans x=4..43
    hspan(img, 13, 6, 41, BL[0])

    for y in range(14, 20):
        xL = 5 if y <= 15 else 4
        xR = 42 if y <= 15 else 43
        put_px(img, xL, y, BL[0])
        put_px(img, xR, y, BL[0])
        for x in range(xL + 1, xR):
            if y == 14:
                put_px(img, x, y, BL[5] if x < 26 else BL[4])
            elif y == 19:
                put_px(img, x, y, BL[4] if x < 30 else BL[3])
            else:
                put_px(img, x, y, BL[4] if (x + y * 3) < 58 and y == 15 else BL[3])

    # Weathered wood-grain texture & driftwood plank character on top plane
    hspan(img, 15, 11, 20, BL[4])
    hspan(img, 16, 13, 23, BL[2])
    hspan(img, 16, 28, 35, BL[4])
    hspan(img, 17, 9, 15, BL[4])
    hspan(img, 17, 25, 36, BL[2])
    hspan(img, 18, 16, 26, BL[2])
    put_px(img, 21, 17, BL[4])
    put_px(img, 22, 17, BL[5])
    # End-grain check splits
    hspan(img, 16, 9, 11, BL[1])
    hspan(img, 17, 36, 38, BL[1])
    # Recessed iron deck bolts securing plank to trestles
    for bx, by in [(10, 15), (10, 18), (37, 15), (37, 18)]:
        put_px(img, bx, by, ST[1])
        put_px(img, bx + 1, by, ST[4])

    # Front thickness face of the heavy blue plank (y=20..21) and bottom outline (y=22)
    for y in (20, 21):
        put_px(img, 4, y, BL[0])
        put_px(img, 43, y, BL[0])
        for x in range(5, 43):
            if y == 20:
                put_px(img, x, y, BL[2] if x < 30 else BL[1])
            else:
                put_px(img, x, y, BL[1])
    hspan(img, 20, 16, 23, BL[1])
    hspan(img, 21, 9, 15, BL[2])
    hspan(img, 22, 4, 43, BL[0])

    # --- Salvaged Boat-Hook Wooden Poles & Iron Clamps on Plank Ends (y=16..22) ---
    # Wooden pole shafts rising through heavy iron U-straps bolted at plank ends
    for y in range(16, 19):
        # Left wooden shaft section between upper iron socket and plank clamp
        put_px(img, 5, y, W[0])
        put_px(img, 6, y, W[5])
        put_px(img, 7, y, W[3])
        put_px(img, 8, y, W[0])
        # Right wooden shaft section
        put_px(img, 39, y, W[0])
        put_px(img, 40, y, W[4])
        put_px(img, 41, y, W[2])
        put_px(img, 42, y, W[0])

    # Heavy forged iron U-clamp straps bolting the boat-hook poles to the plank ends (y=19..21)
    for y in range(19, 22):
        # Left clamp (x=4..9)
        put_px(img, 4, y, ST[0])
        put_px(img, 5, y, ST[5] if y == 19 else ST[4])
        put_px(img, 6, y, ST[4] if y == 19 else ST[3])
        put_px(img, 7, y, ST[3] if y == 19 else ST[2])
        put_px(img, 8, y, ST[2])
        put_px(img, 9, y, ST[0])
        # Right clamp (x=38..43)
        put_px(img, 38, y, ST[0])
        put_px(img, 39, y, ST[4] if y == 19 else ST[3])
        put_px(img, 40, y, ST[3])
        put_px(img, 41, y, ST[2])
        put_px(img, 42, y, ST[1])
        put_px(img, 43, y, ST[0])
    hspan(img, 18, 5, 8, ST[0])
    hspan(img, 18, 39, 42, ST[0])
    hspan(img, 22, 4, 9, ST[0])
    hspan(img, 22, 38, 43, ST[0])
    # Rear iron stabilizing brace diagonal onto back corner of plank (y=13..15)
    put_px(img, 9, 13, ST[0])
    put_px(img, 9, 14, ST[3])
    put_px(img, 10, 14, ST[0])
    put_px(img, 38, 13, ST[0])
    put_px(img, 38, 14, ST[2])
    put_px(img, 37, 14, ST[0])

    # --- Two High Forged-Iron Boat Hooks Curving Inward as Armrests (y=2..15) ---
    # Left Boat Hook (x=2..16, y=2..15): outer gaff spike + socket collar + high inward C-hook
    left_hook = {
        2: [(8, 0), (9, 0), (10, 0), (11, 0), (12, 0)],
        3: [(2, 0), (3, 0), (6, 0), (7, 0), (8, 6), (9, 6), (10, 5), (11, 5), (12, 4), (13, 0), (14, 0)],
        4: [(2, 0), (3, 6), (4, 0), (5, 0), (6, 5), (7, 5), (8, 4), (9, 4), (10, 4), (11, 3), (12, 3), (13, 3), (14, 2), (15, 0)],
        5: [(2, 0), (3, 5), (4, 3), (5, 5), (6, 5), (7, 3), (8, 0), (9, 0), (10, 0), (11, 0), (12, 0), (13, 4), (14, 3), (15, 1), (16, 0)],
        6: [(3, 0), (4, 4), (5, 4), (6, 5), (7, 2), (8, 0), (13, 0), (14, 4), (15, 2), (16, 0)],
        7: [(4, 0), (5, 4), (6, 4), (7, 2), (8, 0), (13, 0), (14, 3), (15, 1), (16, 0)],
        8: [(5, 0), (6, 4), (7, 2), (8, 0), (11, 0), (12, 0), (13, 4), (14, 2), (15, 0)],
        9: [(5, 0), (6, 4), (7, 2), (8, 0), (10, 0), (11, 5), (12, 3), (13, 1), (14, 0)],
        10: [(5, 0), (6, 4), (7, 2), (8, 0), (11, 0), (12, 0), (13, 0)],
        11: [(5, 0), (6, 4), (7, 2), (8, 0)],
        12: [(5, 0), (6, 5), (7, 3), (8, 0)],
        13: [(4, 0), (5, 5), (6, 4), (7, 2), (8, 0)],
        14: [(4, 0), (5, 4), (6, 6), (7, 2), (8, 0)],
        15: [(4, 0), (5, 5), (6, 4), (7, 2), (8, 0)],
    }
    for y, row_pixels in left_hook.items():
        for x, shade_idx in row_pixels:
            put_px(img, x, y, ST[shade_idx])
    hspan(img, 16, 4, 8, ST[0])
    put_px(img, 6, 16, W[5])
    put_px(img, 7, 16, W[3])

    # Right Boat Hook (x=31..45, y=2..15): mirrored geometry with top-left lighting preserved
    right_hook = {
        2: [(35, 0), (36, 0), (37, 0), (38, 0), (39, 0)],
        3: [(33, 0), (34, 0), (35, 6), (36, 5), (37, 5), (38, 4), (39, 4), (40, 0), (41, 0), (44, 0), (45, 0)],
        4: [(32, 0), (33, 5), (34, 5), (35, 4), (36, 4), (37, 4), (38, 3), (39, 3), (40, 3), (41, 2), (42, 0), (43, 0), (44, 5), (45, 0)],
        5: [(31, 0), (32, 5), (33, 3), (34, 1), (35, 0), (36, 0), (37, 0), (38, 0), (39, 0), (40, 4), (41, 3), (42, 2), (43, 4), (44, 2), (45, 0)],
        6: [(31, 0), (32, 5), (33, 2), (34, 0), (39, 0), (40, 4), (41, 2), (42, 3), (43, 2), (44, 0)],
        7: [(31, 0), (32, 4), (33, 2), (34, 0), (39, 0), (40, 4), (41, 2), (42, 2), (43, 0)],
        8: [(32, 0), (33, 4), (34, 2), (35, 0), (36, 0), (39, 0), (40, 4), (41, 2), (42, 0)],
        9: [(33, 0), (34, 5), (35, 3), (36, 1), (37, 0), (39, 0), (40, 4), (41, 2), (42, 0)],
        10: [(34, 0), (35, 0), (36, 0), (39, 0), (40, 4), (41, 2), (42, 0)],
        11: [(39, 0), (40, 4), (41, 2), (42, 0)],
        12: [(39, 0), (40, 4), (41, 2), (42, 0)],
        13: [(39, 0), (40, 4), (41, 3), (42, 1), (43, 0)],
        14: [(39, 0), (40, 3), (41, 5), (42, 1), (43, 0)],
        15: [(39, 0), (40, 4), (41, 3), (42, 1), (43, 0)],
    }
    for y, row_pixels in right_hook.items():
        for x, shade_idx in row_pixels:
            put_px(img, x, y, ST[shade_idx])
    hspan(img, 16, 39, 43, ST[0])
    put_px(img, 40, 16, W[4])
    put_px(img, 41, 16, W[2])

    return img


def draw_harbor_oilskin_hat() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    YL = PAL["yellow"]
    AS = PAL["asphalt"]
    PV = PAL["pavement"]

    # --- Soft Opaque Contact Shadow on the Harbor Quay ---
    hspan(img, 11, 4, 8, AS[0])
    put_px(img, 3, 11, PV[0])
    hspan(img, 12, 8, 12, AS[0])
    hspan(img, 13, 12, 16, AS[0])
    put_px(img, 28, 13, PV[0])
    hspan(img, 14, 16, 27, AS[0])
    put_px(img, 15, 14, PV[0])
    put_px(img, 28, 14, PV[0])

    # --- Mustard Oilskin Sou'wester Rain Hat (Crown-Up, Short Front Brim -> Long Downturned Back Flap) ---
    # Row-by-row pixel map using yellow ramp indices (0 = darkest outline #4a3020 .. 5 = wet sheen #f8eca0)
    hat_rows = {
        1: [
            (11, 0), (12, 0), (13, 0), (14, 0), (15, 0), (16, 0),
        ],
        2: [
            (9, 0), (10, 0), (11, 5), (12, 5), (13, 4), (14, 4), (15, 3), (16, 3), (17, 0), (18, 0),
        ],
        3: [
            (8, 0), (9, 5), (10, 5), (11, 4), (12, 2), (13, 4), (14, 3), (15, 3), (16, 2), (17, 2), (18, 2), (19, 0),
        ],
        4: [
            (7, 0), (8, 4), (9, 4), (10, 4), (11, 4), (12, 1), (13, 4), (14, 3), (15, 3), (16, 3), (17, 1), (18, 2), (19, 2), (20, 0),
        ],
        5: [
            (6, 0), (7, 4), (8, 4), (9, 3), (10, 3), (11, 1), (12, 4), (13, 3), (14, 3), (15, 3), (16, 1), (17, 2), (18, 2), (19, 1),
            (20, 0), (21, 0), (22, 0), (23, 0),
        ],
        6: [
            (6, 0), (7, 3), (8, 3), (9, 3), (10, 3), (11, 1), (12, 3), (13, 3), (14, 2), (15, 2), (16, 1), (17, 2), (18, 1), (19, 1),
            (20, 3), (21, 4), (22, 3), (23, 3), (24, 0), (25, 0),
        ],
        7: [
            (3, 0), (4, 0), (5, 0), (6, 1), (7, 3), (8, 2), (9, 2), (10, 2), (11, 1), (12, 2), (13, 2), (14, 2), (15, 1), (16, 1), (17, 1), (18, 1), (19, 2),
            (20, 3), (21, 4), (22, 4), (23, 3), (24, 3), (25, 2), (26, 0), (27, 0),
        ],
        8: [
            (2, 0), (3, 4), (4, 5), (5, 4), (6, 3), (7, 1), (8, 1), (9, 1), (10, 1), (11, 1), (12, 1), (13, 1), (14, 1), (15, 1), (16, 2), (17, 3), (18, 3), (19, 3),
            (20, 3), (21, 4), (22, 4), (23, 3), (24, 3), (25, 3), (26, 2), (27, 2), (28, 0),
        ],
        9: [
            (2, 0), (3, 3), (4, 4), (5, 4), (6, 3), (7, 3), (8, 4), (9, 4), (10, 3), (11, 3), (12, 3), (13, 3), (14, 3), (15, 3), (16, 3), (17, 2), (18, 2), (19, 3),
            (20, 3), (21, 3), (22, 3), (23, 3), (24, 3), (25, 2), (26, 1), (27, 2), (28, 2), (29, 0),
        ],
        10: [
            (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (8, 2), (9, 3), (10, 4), (11, 4), (12, 3), (13, 3), (14, 3), (15, 3), (16, 2), (17, 2), (18, 2), (19, 3),
            (20, 3), (21, 3), (22, 3), (23, 2), (24, 2), (25, 2), (26, 1), (27, 2), (28, 2), (29, 0),
        ],
        11: [
            (8, 0), (9, 0), (10, 0), (11, 0), (12, 2), (13, 2), (14, 3), (15, 3), (16, 2), (17, 2), (18, 2), (19, 2),
            (20, 2), (21, 2), (22, 2), (23, 2), (24, 1), (25, 1), (26, 1), (27, 2), (28, 1), (29, 0),
        ],
        12: [
            (12, 0), (13, 0), (14, 0), (15, 0), (16, 2), (17, 2), (18, 2), (19, 1),
            (20, 1), (21, 1), (22, 1), (23, 2), (24, 2), (25, 2), (26, 1), (27, 1), (28, 0),
        ],
        13: [
            (16, 0), (17, 0), (18, 1), (19, 1), (20, 1), (21, 1), (22, 1), (23, 1), (24, 1), (25, 1), (26, 0), (27, 0),
        ],
        14: [
            (18, 0), (19, 0), (20, 0), (21, 0), (22, 0), (23, 0), (24, 0), (25, 0),
        ],
    }

    for y, row_pixels in hat_rows.items():
        for x, shade_idx in row_pixels:
            put_px(img, x, y, YL[shade_idx])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tipped-avocado-crate", (32, 32), draw_tipped_avocado_crate()),
        ("fa-boat-hook-bench", (48, 32), draw_boat_hook_bench()),
        ("fa-harbor-oilskin-hat", (32, 16), draw_harbor_oilskin_hat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()