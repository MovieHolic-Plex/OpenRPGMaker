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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)
    else:
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def frect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_lodge_sled_chair() -> Image.Image:
    """32x32 px: A low pine reading chair sits on two long upturned sled runners,
    with a square red wool seat tucked against its slatted back."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    pine = P["cedar"]
    wool = P["red"]
    ash = P["wood"]
    stl = P["steel"]
    shd = P["asphalt"]

    # 1. Soft opaque contact shadows under chair base and two long sled runners
    hline(img, 8, 23, 22, shd[0])
    hline(img, 8, 23, 23, shd[1])
    for y in range(22, 29):
        px(img, 8, y, shd[1])
        px(img, 23, y, shd[1])
    # Shadow pads under front upturned runner curves
    hline(img, 4, 7, 29, shd[0])
    hline(img, 4, 8, 30, shd[1])
    px(img, 3, 29, shd[1])
    hline(img, 24, 27, 29, shd[0])
    hline(img, 23, 27, 30, shd[1])
    px(img, 28, 29, shd[1])

    # 2. Rear runner tails peeking out behind armrests (y=5..8) showing runner length
    # Left rear runner heel
    hline(img, 4, 5, 5, stl[0])
    px(img, 4, 6, stl[0])
    px(img, 5, 6, ash[5])
    px(img, 4, 7, stl[0])
    px(img, 5, 7, ash[4])
    # Right rear runner heel
    hline(img, 26, 27, 5, stl[0])
    px(img, 26, 6, ash[4])
    px(img, 27, 6, stl[0])
    px(img, 26, 7, ash[3])
    px(img, 27, 7, stl[0])

    # 3. Slatted pine backrest (x=6..25, y=1..9)
    # Top rail top plane (y=1..4)
    hline(img, 7, 24, 1, pine[0])
    px(img, 6, 2, pine[0])
    hline(img, 7, 15, 2, pine[6])
    hline(img, 16, 24, 2, pine[5])
    px(img, 25, 2, pine[0])

    px(img, 6, 3, pine[0])
    hline(img, 7, 13, 3, pine[5])
    hline(img, 14, 24, 3, pine[4])
    px(img, 25, 3, pine[0])

    # Front lip of top rail (y=4)
    px(img, 6, 4, pine[0])
    hline(img, 7, 14, 4, pine[4])
    hline(img, 15, 24, 4, pine[3])
    px(img, 25, 4, pine[0])

    # Underside outline over the 4 transparent slat gaps
    for gx in (9, 13, 18, 22):
        px(img, gx, 4, pine[0])

    # Vertical posts and 3 vertical slats (y=5..8) with crisp transparent gaps at x=9,13,18,22
    for y in range(5, 9):
        c_lit = pine[5] if y < 7 else pine[4]
        c_mid = pine[4] if y < 7 else pine[3]
        c_shd = pine[3] if y < 7 else pine[2]
        # Left post (x=6..8)
        px(img, 6, y, pine[0])
        px(img, 7, y, c_lit)
        px(img, 8, y, pine[0])
        # Slat 1 (x=10..12)
        px(img, 10, y, pine[0])
        px(img, 11, y, c_lit)
        px(img, 12, y, pine[0])
        # Center slat (x=14..17)
        px(img, 14, y, pine[0])
        px(img, 15, y, c_lit)
        px(img, 16, y, c_mid)
        px(img, 17, y, pine[0])
        # Slat 3 (x=19..21)
        px(img, 19, y, pine[0])
        px(img, 20, y, c_mid)
        px(img, 21, y, pine[0])
        # Right post (x=23..25)
        px(img, 23, y, pine[0])
        px(img, 24, y, c_shd)
        px(img, 25, y, pine[0])

    # 4. Square red wool seat cushion tucked tightly against slatted back (x=8..23, y=9..19)
    hline(img, 8, 23, 9, wool[0])
    # Wool top plane (y=10..16)
    for y in range(10, 17):
        px(img, 8, y, wool[0])
        px(img, 23, y, wool[0])
        for x in range(9, 23):
            if y == 10:
                col = wool[2] if x < 16 else wool[1]
            elif y <= 13 and x <= 16:
                col = wool[4]
            elif x >= 21 or y == 16 and x >= 19:
                col = wool[2]
            else:
                col = wool[3]
            px(img, x, y, col)

    # Wool top-left puff highlight and subtle woven wool tuft texture
    px(img, 10, 11, wool[5])
    px(img, 11, 11, wool[5])
    px(img, 10, 12, wool[5])
    for tx, ty in ((12, 12), (16, 12), (19, 12), (11, 14), (15, 14), (18, 14), (13, 15)):
        px(img, tx, ty, wool[2])
    for tx, ty in ((13, 12), (17, 12), (12, 14), (16, 14)):
        px(img, tx, ty, wool[4])
    hline(img, 9, 15, 16, wool[4])

    # Thick wool front cushion roll (y=17..18) & bottom outline (y=19)
    px(img, 8, 17, wool[0])
    hline(img, 9, 15, 17, wool[2])
    hline(img, 16, 22, 17, wool[1])
    px(img, 23, 17, wool[0])

    px(img, 8, 18, wool[0])
    hline(img, 9, 13, 18, wool[2])
    hline(img, 14, 22, 18, wool[1])
    px(img, 23, 18, wool[0])

    hline(img, 9, 22, 19, wool[0])

    # 5. Low wide pine reading armrests (left x=4..8, right x=23..27, y=8..17)
    hline(img, 5, 7, 8, pine[0])
    hline(img, 24, 26, 8, pine[0])
    for y in range(9, 16):
        # Left armrest top plane
        px(img, 4, y, pine[0])
        px(img, 5, y, pine[6] if y < 14 else pine[5])
        px(img, 6, y, pine[5])
        px(img, 7, y, pine[5] if y < 13 else pine[4])
        px(img, 8, y, pine[0])
        # Right armrest top plane
        px(img, 23, y, pine[0])
        px(img, 24, y, pine[5] if y < 12 else pine[4])
        px(img, 25, y, pine[4])
        px(img, 26, y, pine[3])
        px(img, 27, y, pine[0])
    # Wood grain accent on armrests
    vline(img, 6, 11, 13, pine[4])
    vline(img, 25, 10, 12, pine[3])

    # Armrest front faces (y=16) and bottom outline (y=17)
    px(img, 4, 16, pine[0])
    hline(img, 5, 7, 16, pine[3])
    px(img, 8, 16, pine[0])
    hline(img, 4, 8, 17, pine[0])

    px(img, 23, 16, pine[0])
    hline(img, 24, 26, 16, pine[2])
    px(img, 27, 16, pine[0])
    hline(img, 23, 27, 17, pine[0])

    # 6. Low pine seat apron & short leg blocks mounted to runners (y=18..21)
    for y in range(18, 21):
        px(img, 5, y, pine[0])
        px(img, 6, y, pine[4])
        px(img, 7, y, pine[3])
        px(img, 24, y, pine[3])
        px(img, 25, y, pine[2])
        px(img, 26, y, pine[0])
    px(img, 8, 19, pine[3])
    px(img, 23, 19, pine[2])
    hline(img, 8, 15, 20, pine[4])
    hline(img, 16, 23, 20, pine[3])
    hline(img, 5, 26, 21, pine[0])

    # 7. Two long forward-projecting upturned sled runners (y=21..29)
    # Steel mounting brackets under front legs (y=21..22)
    px(img, 5, 21, stl[0])
    px(img, 6, 21, stl[4])
    px(img, 7, 21, stl[2])
    px(img, 24, 21, stl[2])
    px(img, 25, 21, stl[3])
    px(img, 26, 21, stl[0])

    # Flat projecting wood+steel runner rails coming forward along floor (y=22..28)
    for y in range(22, 28):
        # Left flat rail (x=5..7)
        px(img, 4, y, stl[0])
        px(img, 5, y, ash[5])
        px(img, 6, y, ash[4])
        px(img, 7, y, ash[0])
        # Right flat rail (x=24..26)
        px(img, 24, y, ash[0])
        px(img, 25, y, ash[4])
        px(img, 26, y, ash[3])
        px(img, 27, y, stl[0])

    # Left upturned sled scroll curving up & curling back at front tip (x=3..7, y=21..29)
    # Bottom steel shoe sweeping off floor
    hline(img, 5, 7, 28, stl[3])
    px(img, 4, 28, stl[0])
    px(img, 7, 28, stl[0])
    hline(img, 5, 6, 29, stl[0])

    # Rising curved stem & scroll curl on left runner
    px(img, 3, 26, stl[0])
    px(img, 4, 26, stl[4])
    px(img, 5, 26, ash[5])
    px(img, 6, 26, ash[3])

    px(img, 3, 27, stl[0])
    px(img, 4, 27, stl[3])
    px(img, 5, 27, stl[4])
    px(img, 6, 27, ash[4])

    px(img, 3, 25, stl[0])
    px(img, 4, 25, stl[5])
    px(img, 5, 25, ash[5])
    px(img, 6, 25, stl[0])

    px(img, 3, 24, stl[0])
    px(img, 4, 24, stl[5])
    px(img, 5, 24, ash[6])
    px(img, 6, 24, stl[0])

    # Scroll top curling inward (y=22..23)
    px(img, 3, 23, stl[0])
    px(img, 4, 23, stl[5])
    px(img, 5, 23, stl[4])
    px(img, 6, 23, stl[3])
    px(img, 7, 23, stl[0])

    px(img, 4, 22, stl[0])
    px(img, 5, 22, stl[5])
    px(img, 6, 22, stl[4])
    px(img, 7, 22, stl[0])
    hline(img, 5, 6, 21, stl[0])

    # Right upturned sled scroll curving up & curling back at front tip (x=24..28, y=21..29)
    hline(img, 24, 26, 28, stl[2])
    px(img, 24, 28, stl[0])
    px(img, 27, 28, stl[0])
    hline(img, 25, 26, 29, stl[0])

    px(img, 25, 27, ash[3])
    px(img, 26, 27, stl[3])
    px(img, 27, 27, stl[2])
    px(img, 28, 27, stl[0])

    px(img, 25, 26, ash[3])
    px(img, 26, 26, ash[4])
    px(img, 27, 26, stl[3])
    px(img, 28, 26, stl[0])

    px(img, 25, 25, stl[0])
    px(img, 26, 25, ash[4])
    px(img, 27, 25, stl[4])
    px(img, 28, 25, stl[0])

    px(img, 25, 24, stl[0])
    px(img, 26, 24, ash[5])
    px(img, 27, 24, stl[4])
    px(img, 28, 24, stl[0])

    px(img, 24, 23, stl[0])
    px(img, 25, 23, stl[3])
    px(img, 26, 23, stl[4])
    px(img, 27, 23, stl[3])
    px(img, 28, 23, stl[0])

    px(img, 24, 22, stl[0])
    px(img, 25, 22, stl[4])
    px(img, 26, 22, stl[5])
    px(img, 27, 22, stl[0])
    hline(img, 25, 26, 21, stl[0])

    return img


def draw_trail_biscuit_sack() -> Image.Image:
    """32x16 px: A squat brown trail sack sits open with its cuff rolled down
    and three thick triangular oatcakes projecting above the rim."""
    img = Image.new("RGBA", (32, 16), CLEAR)
    sack = P["wood"]
    oat = P["cha"]
    fleck = P["cream"]
    cord = P["straw"]
    shd = P["asphalt"]

    # 1. Soft opaque contact shadow under the squat sack (y=14..15)
    hline(img, 7, 24, 15, shd[0])
    px(img, 6, 15, shd[1])
    px(img, 25, 15, shd[1])
    px(img, 5, 14, shd[1])
    px(img, 6, 14, shd[0])
    px(img, 25, 14, shd[0])
    px(img, 26, 14, shd[1])

    # 2. Back rim of rolled cuff & dark open sack cavity (y=3..8)
    hline(img, 8, 23, 3, sack[0])
    px(img, 6, 4, sack[0])
    px(img, 7, 4, sack[0])
    hline(img, 8, 15, 4, sack[5])
    hline(img, 16, 23, 4, sack[4])
    px(img, 24, 4, sack[0])
    px(img, 25, 4, sack[0])

    frect(img, 7, 5, 24, 8, sack[1])
    hline(img, 8, 23, 5, sack[0])

    # 3. Three thick triangular oatcakes projecting above the rim (y=1..7)
    # Left triangular oatcake (x=6..12, y=2..7, tilted slightly left with thick right bevel)
    hline(img, 8, 10, 2, oat[0])
    px(img, 7, 3, oat[0])
    px(img, 8, 3, oat[7])
    px(img, 9, 3, oat[7])
    px(img, 10, 3, oat[5])
    px(img, 11, 3, oat[0])

    px(img, 7, 4, oat[0])
    px(img, 8, 4, fleck[5])
    px(img, 9, 4, oat[7])
    px(img, 10, 4, oat[6])
    px(img, 11, 4, oat[5])
    px(img, 12, 4, oat[0])

    px(img, 6, 5, oat[0])
    px(img, 7, 5, oat[7])
    px(img, 8, 5, oat[7])
    px(img, 9, 5, oat[5])  # docked oat dimple
    px(img, 10, 5, oat[6])
    px(img, 11, 5, oat[4])  # thick baked crust
    px(img, 12, 5, oat[0])

    px(img, 6, 6, oat[0])
    px(img, 7, 6, oat[7])
    px(img, 8, 6, oat[6])
    px(img, 9, 6, fleck[5])
    px(img, 10, 6, oat[6])
    px(img, 11, 6, oat[4])
    px(img, 12, 6, oat[0])

    hline(img, 7, 11, 7, oat[5])

    # Right triangular oatcake (x=19..25, y=2..7, tilted slightly right with thick right bevel)
    hline(img, 21, 23, 2, oat[0])
    px(img, 20, 3, oat[0])
    px(img, 21, 3, oat[7])
    px(img, 22, 3, oat[7])
    px(img, 23, 3, oat[5])
    px(img, 24, 3, oat[0])

    px(img, 20, 4, oat[0])
    px(img, 21, 4, fleck[5])
    px(img, 22, 4, oat[7])
    px(img, 23, 4, oat[6])
    px(img, 24, 4, oat[5])
    px(img, 25, 4, oat[0])

    px(img, 19, 5, oat[0])
    px(img, 20, 5, oat[7])
    px(img, 21, 5, oat[6])
    px(img, 22, 5, oat[5])  # docked oat dimple
    px(img, 23, 5, oat[6])
    px(img, 24, 5, oat[4])
    px(img, 25, 5, oat[0])

    px(img, 19, 6, oat[0])
    px(img, 20, 6, oat[6])
    px(img, 21, 6, fleck[5])
    px(img, 22, 6, oat[6])
    px(img, 23, 6, oat[5])
    px(img, 24, 6, oat[4])
    px(img, 25, 6, oat[0])

    hline(img, 20, 24, 7, oat[5])

    # Center triangular oatcake (x=12..19, y=1..7, tallest wedge overlapping slightly in front)
    hline(img, 15, 16, 1, oat[0])

    px(img, 14, 2, oat[0])
    px(img, 15, 2, fleck[5])
    px(img, 16, 2, oat[5])
    px(img, 17, 2, oat[0])

    px(img, 13, 3, oat[0])
    px(img, 14, 3, oat[7])
    px(img, 15, 3, oat[7])
    px(img, 16, 3, oat[6])
    px(img, 17, 3, oat[5])
    px(img, 18, 3, oat[0])

    px(img, 13, 4, oat[0])
    px(img, 14, 4, fleck[5])
    px(img, 15, 4, oat[7])
    px(img, 16, 4, oat[7])
    px(img, 17, 4, oat[5])
    px(img, 18, 4, oat[0])

    px(img, 12, 5, oat[0])
    px(img, 13, 5, oat[7])
    px(img, 14, 5, oat[7])
    px(img, 15, 5, oat[5])  # docked oat dimple
    px(img, 16, 5, oat[6])
    px(img, 17, 5, oat[5])
    px(img, 18, 5, oat[4])
    px(img, 19, 5, oat[0])

    px(img, 12, 6, oat[0])
    px(img, 13, 6, oat[7])
    px(img, 14, 6, oat[6])
    px(img, 15, 6, oat[6])
    px(img, 16, 6, fleck[5])
    px(img, 17, 6, oat[5])
    px(img, 18, 6, oat[4])
    px(img, 19, 6, oat[0])

    px(img, 12, 7, oat[0])
    hline(img, 13, 16, 7, oat[6])
    hline(img, 17, 18, 7, oat[4])
    px(img, 19, 7, oat[0])

    # 4. Rolled-down sack cuff wrapping around open mouth (x=5..26, y=5..10)
    # Left & right side curves of the rolled cuff
    for y in (5, 6):
        px(img, 5, y, sack[0])
        px(img, 6, y, sack[6] if y == 6 else sack[5])
        px(img, 25, y, sack[3])
        px(img, 26, y, sack[0])

    # Inner front lip of rolled cuff at y=7
    px(img, 5, 7, sack[0])
    px(img, 6, 7, sack[6])
    px(img, 7, 7, sack[5])
    hline(img, 8, 23, 7, sack[0])
    px(img, 24, 7, sack[4])
    px(img, 25, 7, sack[3])
    px(img, 26, 7, sack[0])

    # Plump top roll of front cuff (y=8)
    px(img, 5, 8, sack[0])
    hline(img, 6, 12, 8, sack[6])
    hline(img, 13, 20, 8, sack[5])
    hline(img, 21, 25, 8, sack[4])
    px(img, 26, 8, sack[0])
    # Roll fold creases
    px(img, 10, 8, sack[4])
    px(img, 16, 8, sack[4])
    px(img, 21, 8, sack[3])

    # Mid-front curve of rolled cuff (y=9)
    px(img, 5, 9, sack[0])
    hline(img, 6, 11, 9, sack[5])
    hline(img, 12, 19, 9, sack[4])
    hline(img, 20, 24, 9, sack[3])
    px(img, 25, 9, sack[2])
    px(img, 26, 9, sack[0])
    px(img, 11, 9, sack[3])
    px(img, 17, 9, sack[3])
    px(img, 22, 9, sack[2])

    # Bottom overhanging edge of rolled cuff (y=10)
    px(img, 5, 10, sack[0])
    px(img, 6, 10, sack[3])
    hline(img, 7, 25, 10, sack[0])
    px(img, 26, 10, sack[0])

    # 5. Squat lower brown sack body with fabric gathers & pleated corners (y=11..14)
    # y=11: cast shadow directly under rolled cuff
    px(img, 5, 11, sack[0])
    hline(img, 6, 9, 11, sack[3])
    hline(img, 10, 21, 11, sack[2])
    hline(img, 22, 25, 11, sack[1])
    px(img, 26, 11, sack[0])

    # y=12: plump squat canvas belly
    px(img, 5, 12, sack[0])
    hline(img, 6, 11, 12, sack[4])
    px(img, 12, 12, sack[3])
    hline(img, 13, 17, 12, sack[4])
    px(img, 18, 12, sack[2])
    hline(img, 19, 23, 12, sack[3])
    hline(img, 24, 25, 12, sack[2])
    px(img, 26, 12, sack[0])

    # y=13: lower bottom rounding & pleated corner ears
    px(img, 5, 13, sack[0])
    px(img, 6, 13, sack[3])
    hline(img, 7, 13, 13, sack[3])
    px(img, 14, 13, sack[2])
    hline(img, 15, 20, 13, sack[2])
    hline(img, 21, 25, 13, sack[1])
    px(img, 26, 13, sack[0])

    # y=14: bottom outline
    hline(img, 7, 24, 14, sack[0])

    # 6. Little hemp drawstring cord toggle hanging out on the left (x=3..4, y=9..12)
    px(img, 4, 9, cord[0])
    px(img, 3, 10, cord[0])
    px(img, 4, 10, cord[4])
    px(img, 3, 11, cord[0])
    px(img, 4, 11, cord[3])
    px(img, 4, 12, cord[0])

    return img


def canoe_half_width(y: int) -> int:
    if y <= 1:
        return 1
    if y == 2:
        return 2
    if y == 3:
        return 3
    if y <= 5:
        return 4
    if y <= 7:
        return 5
    if y <= 10:
        return 6
    if y <= 14:
        return 7
    if y <= 19:
        return 8
    if y <= 27:
        return 9
    return 10


def draw_canoe_bookcase() -> Image.Image:
    """32x48 px: Half a green canoe stands upright on its cut end,
    with two pale shelves of field guides fitted across the tapered hull."""
    img = Image.new("RGBA", (32, 48), CLEAR)
    hull = P["green"]
    trim = P["cedar"]
    inner = P["wood"]
    shelf = P["cream"]
    pages = P["white"]
    brass = P["yellow"]
    shd = P["asphalt"]

    # 1. Contact shadow following the U-shaped cut-end footprint on the floor (y=42..46)
    hline(img, 9, 22, 42, shd[0])
    hline(img, 9, 22, 43, shd[1])
    for y in (44, 45):
        px(img, 8, y, shd[0])
        px(img, 9, y, shd[1])
        px(img, 22, y, shd[1])
        px(img, 23, y, shd[0])
    hline(img, 5, 8, 46, shd[0])
    px(img, 9, 46, shd[1])
    px(img, 22, 46, shd[1])
    hline(img, 23, 26, 46, shd[0])

    # 2. Curved green top bow hood (3/4 top-down upper plane, y=1..13)
    hline(img, 14, 17, 1, hull[0])
    for y in range(2, 14):
        hw = canoe_half_width(y)
        xl = 15 - hw
        xr = 16 + hw
        px(img, xl, y, hull[0])
        px(img, xr, y, hull[0])
        for x in range(xl + 1, xr):
            if x == 15:
                # Raised center keel / brass stem strip on bow hood
                col = brass[4] if y >= 8 else hull[4]
            elif x == 16:
                col = brass[2] if y >= 8 else hull[2]
            elif x < 15:
                # Top-left lit curved green bow planking
                if x <= xl + 2 and y <= 8:
                    col = hull[5]
                elif x <= 12 or y <= 6:
                    col = hull[4]
                else:
                    col = hull[3]
            else:
                # Right shaded curved green bow planking
                if x >= xr - 2:
                    col = hull[1]
                elif x >= 19:
                    col = hull[2]
                else:
                    col = hull[3]
            px(img, x, y, col)

    # Subtle curved canvas seam contour on bow hood
    px(img, 12, 6, hull[3])
    px(img, 13, 7, hull[3])
    px(img, 18, 7, hull[2])
    px(img, 19, 6, hull[2])

    # 3. Tapered canoe side walls, green outer tumblehome, cedar gunwales & ribbed interior (y=14..45)
    for y in range(14, 46):
        hw = canoe_half_width(y)
        xl = 15 - hw
        xr = 16 + hw

        # Left outer green hull + cedar gunwale rail (3px wide: xl..xl+2)
        px(img, xl, y, hull[0])
        px(img, xl + 1, y, hull[4] if y < 26 else hull[3])
        px(img, xl + 2, y, trim[5] if y < 32 else trim[4])

        # Right cedar gunwale rail + outer shaded green hull (3px wide: xr-2..xr)
        px(img, xr - 2, y, trim[3] if y < 32 else trim[2])
        px(img, xr - 1, y, hull[2] if y < 26 else hull[1])
        px(img, xr, y, hull[0])

        # Hollow curved cedar interior (only above the U-cut floor opening y=14..41)
        if y <= 41:
            is_rib = y in (17, 20, 28, 31, 39)
            for x in range(xl + 3, xr - 2):
                if y == 41:
                    col = inner[0]
                elif x == xl + 3:
                    col = inner[0]  # inner overhang shadow behind left gunwale
                elif x == xr - 3:
                    col = inner[1]
                elif is_rib:
                    col = inner[3] if x < 17 else inner[2]
                else:
                    col = inner[2] if x < 16 else inner[1]
                px(img, x, y, col)

    # U-shaped cut base rim at bottom (y=41..45): left & right hull walls come forward to y=45
    for y in range(42, 46):
        # Inner edge outline of the two forward U-legs (x=8 on left, x=23 on right)
        px(img, 8, y, trim[0])
        px(img, 23, y, trim[0])
    # Flat horizontal cut cross-section at y=44..45 on both U-legs
    px(img, 6, 44, hull[3])
    px(img, 7, 44, trim[5])
    hline(img, 5, 8, 45, hull[0])
    px(img, 7, 45, trim[0])

    px(img, 24, 44, trim[3])
    px(img, 25, 44, hull[1])
    hline(img, 23, 26, 45, hull[0])
    px(img, 24, 45, trim[0])

    # 4. Triangular wooden bow deck plate fitted at top of front opening (y=10..15)
    hline(img, 14, 17, 10, trim[0])
    px(img, 13, 11, trim[0])
    hline(img, 14, 15, 11, trim[6])
    hline(img, 16, 17, 11, trim[5])
    px(img, 18, 11, trim[0])

    px(img, 12, 12, trim[0])
    hline(img, 13, 15, 12, trim[6])
    hline(img, 16, 18, 12, trim[5])
    px(img, 19, 12, trim[0])

    px(img, 11, 13, trim[0])
    hline(img, 12, 15, 13, trim[5])
    hline(img, 16, 19, 13, trim[4])
    px(img, 20, 13, trim[0])

    # Front bevel thickness of bow deck cap (y=14..15)
    px(img, 10, 14, trim[0])
    hline(img, 11, 15, 14, trim[3])
    hline(img, 16, 20, 14, trim[2])
    px(img, 21, 14, trim[0])
    hline(img, 11, 20, 15, trim[0])
    hline(img, 11, 20, 16, inner[0])

    # 5. Upper Pale Shelf (fitted across narrower upper taper: x=9..22, y=24..26)
    hline(img, 9, 16, 24, shelf[5])
    hline(img, 17, 22, 24, shelf[4])
    hline(img, 9, 14, 25, shelf[4])
    hline(img, 15, 19, 25, shelf[3])
    hline(img, 20, 22, 25, shelf[2])
    hline(img, 9, 22, 26, shelf[0])
    hline(img, 9, 22, 27, inner[0])

    # Field guides on Upper Shelf (showing 3/4 top page blocks + colorful spines)
    def draw_book(x0: int, x1: int, y_top: int, y_bot: int, ramp: list, band_col: tuple, band_y: int) -> None:
        # Top edge / page block (2px deep in 3/4 view)
        for x in range(x0, x1 + 1):
            px(img, x, y_top, ramp[3] if x in (x0, x1) else pages[5])
        for x in range(x0, x1):
            px(img, x, y_top + 1, pages[5] if x > x0 else ramp[4])
        px(img, x1, y_top + 1, ramp[0])
        # Vertical spine
        for y in range(y_top + 2, y_bot + 1):
            for x in range(x0, x1):
                col = band_col if y == band_y else (ramp[4] if x == x0 else ramp[3])
                px(img, x, y, col)
            px(img, x1, y, ramp[0])

    # Upper shelf books (resting on y=24)
    draw_book(9, 11, 18, 23, P["moss"], shelf[5], 21)      # Moss green tree guide
    draw_book(12, 13, 19, 23, P["brick"], brass[4], 21)    # Rust bird guide
    draw_book(14, 16, 17, 23, P["tile"], pages[5], 20)     # Slate waterway guide
    draw_book(17, 18, 19, 23, P["yellow"], P["brick"][3], 22)  # Ochre wildflower guide

    # Leaning tan field guide on right end of upper shelf (x=19..21, y=19..23)
    tan = P["cha"]
    px(img, 19, 19, tan[6])
    px(img, 20, 19, pages[5])
    px(img, 19, 20, tan[6])
    px(img, 20, 20, tan[5])
    px(img, 21, 20, tan[0])
    px(img, 19, 21, tan[5])
    px(img, 20, 21, shelf[5])
    px(img, 21, 21, tan[0])
    px(img, 20, 22, tan[6])
    px(img, 21, 22, tan[4])
    px(img, 20, 23, tan[5])
    px(img, 21, 23, tan[0])

    # 6. Lower Pale Shelf (fitted across wider lower taper: x=8..23, y=36..38)
    hline(img, 8, 16, 36, shelf[5])
    hline(img, 17, 23, 36, shelf[4])
    hline(img, 8, 14, 37, shelf[4])
    hline(img, 15, 20, 37, shelf[3])
    hline(img, 21, 23, 37, shelf[2])
    hline(img, 8, 23, 38, shelf[0])
    hline(img, 8, 23, 39, inner[0])

    # Lower shelf field guides (resting on y=36)
    draw_book(8, 10, 29, 35, P["maple"], shelf[5], 32)     # Crimson mushroom guide
    draw_book(11, 12, 30, 35, P["teal"], pages[5], 33)     # Teal coastal guide
    draw_book(13, 15, 29, 35, P["cha"], brass[4], 32)      # Leather trail atlas
    draw_book(16, 17, 30, 35, P["moss"], shelf[5], 33)     # Fern & moss guide
    draw_book(18, 19, 29, 35, P["navy"], brass[4], 32)     # Night sky guide

    # Two horizontally stacked field guides on right side of lower shelf (x=20..23, y=32..35)
    org = P["orange"]
    mid = P["midori"]
    # Top flat book showing full 3/4 cover top plane
    hline(img, 20, 22, 32, org[4])
    px(img, 23, 32, org[0])
    hline(img, 20, 22, 33, org[3])
    px(img, 23, 33, org[0])
    # Page block front edge of top flat book
    hline(img, 20, 22, 34, pages[5])
    px(img, 20, 34, org[2])
    px(img, 23, 34, org[0])
    # Bottom flat book spine & page edge
    hline(img, 20, 22, 35, mid[4])
    px(img, 22, 35, pages[4])
    px(img, 23, 35, mid[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-sled-chair", (32, 32), draw_lodge_sled_chair()),
        ("fa-trail-biscuit-sack", (32, 16), draw_trail_biscuit_sack()),
        ("fa-canoe-bookcase", (32, 48), draw_canoe_bookcase()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()