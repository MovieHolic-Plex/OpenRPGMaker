import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


VALID_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def px(img: Image.Image, x: int, y: int, color_hex: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def clear_px(img: Image.Image, x: int, y: int) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color_hex: str) -> None:
    rgba = hex_to_rgba(color_hex)
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, color_hex: str) -> None:
    rect(img, x0, y, x1, y, color_hex)


def vline(img: Image.Image, x: int, y0: int, y1: int, color_hex: str) -> None:
    rect(img, x, y0, x, y1, color_hex)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_ring_biscuit_9x9(img: Image.Image, x0: int, y0: int, board_bottom_y: int) -> None:
    wood_shadow = PALETTE["darkwood"][1]
    hole_dark = PALETTE["darkwood"][0]
    hole_mid = PALETTE["darkwood"][1]

    crust_dark = PALETTE["floorwood"][0]
    crust_soft = PALETTE["floorwood"][1]
    bread_shd = PALETTE["orange"][2]
    bread_mid = PALETTE["orange"][3]
    bread_lit = PALETTE["orange"][4]
    bread_hi = PALETTE["orange"][5]
    bread_spec = PALETTE["cream"][5]

    peg_top = PALETTE["cream"][5]
    peg_front = PALETTE["straw"][3]

    def in_outer(dx: int, dy: int) -> bool:
        if dy in (0, 8):
            return 2 <= dx <= 6
        if dy in (1, 7):
            return 1 <= dx <= 7
        return 0 <= dx <= 8

    def in_hole(dx: int, dy: int) -> bool:
        return 3 <= dx <= 5 and 3 <= dy <= 5

    # Soft cast shadow onto the plain wooden board behind (down-right by 1 px)
    for dy in range(9):
        for dx in range(9):
            if in_outer(dx, dy) and not in_hole(dx, dy):
                sx, sy = x0 + dx + 1, y0 + dy + 1
                if 2 <= sx <= 29 and 10 <= sy <= board_bottom_y:
                    px(img, sx, sy, wood_shadow)

    # Ring body and open center hole
    for dy in range(9):
        for dx in range(9):
            if not in_outer(dx, dy):
                continue
            x, y = x0 + dx, y0 + dy
            if in_hole(dx, dy):
                if dx == 4 and dy == 3:
                    px(img, x, y, peg_top)
                elif dx == 4 and dy == 4:
                    px(img, x, y, peg_front)
                elif dy <= 4:
                    px(img, x, y, hole_dark)
                else:
                    px(img, x, y, hole_mid)
                continue

            # Outer boundary detection
            is_outer_edge = (
                not in_outer(dx - 1, dy)
                or not in_outer(dx + 1, dy)
                or not in_outer(dx, dy - 1)
                or not in_outer(dx, dy + 1)
            )
            # Inner hole rim detection
            is_inner_rim = (
                in_hole(dx - 1, dy)
                or in_hole(dx + 1, dy)
                or in_hole(dx, dy - 1)
                or in_hole(dx, dy + 1)
            )

            if is_outer_edge:
                if dx + dy <= 6:
                    px(img, x, y, crust_soft)
                else:
                    px(img, x, y, crust_dark)
            elif is_inner_rim:
                if dy == 2:
                    px(img, x, y, crust_soft)
                elif dx == 2:
                    px(img, x, y, bread_shd)
                elif dy == 6 and dx in (3, 4):
                    px(img, x, y, bread_mid)
                elif dx == 6 and dy in (4, 5):
                    px(img, x, y, bread_mid)
                else:
                    px(img, x, y, bread_shd)
            else:
                # Plump baked biscuit middle crown
                if (dx, dy) in ((2, 1), (1, 2)):
                    px(img, x, y, bread_spec)
                elif (dy == 1 and 2 <= dx <= 4) or (dx == 1 and 2 <= dy <= 4) or (dx == 2 and dy == 2):
                    px(img, x, y, bread_hi)
                elif (dy == 1 and dx in (5, 6)) or (dx == 6 and dy == 2) or (dx == 1 and dy in (5, 6)) or (dx == 2 and dy == 6):
                    px(img, x, y, bread_lit)
                elif (dx == 7 and dy in (2, 3, 4)) or (dy == 7 and dx in (2, 3, 4)):
                    px(img, x, y, bread_mid)
                else:
                    px(img, x, y, bread_shd)


def draw_biscuit_ring_rack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PALETTE["wood"]
    dwood = PALETTE["darkwood"]
    straw = PALETTE["straw"]
    cream = PALETTE["cream"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # 1. Opaque ground contact shadow
    hline(img, 8, 23, 28, asphalt[0])
    hline(img, 2, 8, 29, asphalt[0])
    hline(img, 3, 7, 30, ink[0])
    hline(img, 23, 30, 29, asphalt[0])
    hline(img, 24, 29, 30, ink[0])
    vline(img, 30, 27, 28, asphalt[0])

    # 2. 3/4 Top plane of thick upright wooden pegboard header/ledge (y=2..8, ~26% of height)
    hline(img, 2, 29, 2, wood[0])
    vline(img, 1, 3, 7, wood[1])
    vline(img, 30, 3, 7, wood[0])

    hline(img, 2, 21, 3, wood[6])
    hline(img, 22, 29, 3, wood[5])

    hline(img, 2, 23, 4, wood[5])
    hline(img, 24, 29, 4, wood[4])
    px(img, 2, 4, wood[6])

    # Subtle plank seam across the 3/4 top surface
    hline(img, 3, 28, 5, wood[3])
    px(img, 2, 5, wood[5])
    px(img, 29, 5, wood[4])
    px(img, 11, 5, wood[4])
    px(img, 22, 5, wood[4])

    hline(img, 2, 19, 6, wood[5])
    hline(img, 20, 29, 6, wood[4])

    hline(img, 2, 16, 7, wood[6])
    hline(img, 17, 26, 7, wood[5])
    hline(img, 27, 29, 7, wood[4])

    # Front lip bevel of top wooden header
    px(img, 1, 8, wood[1])
    hline(img, 2, 18, 8, wood[3])
    hline(img, 19, 29, 8, wood[2])
    px(img, 30, 8, dwood[0])

    # 3. Upright plain wooden backing board (x=1..30, y=9..27)
    vline(img, 1, 9, 18, wood[1])
    vline(img, 1, 19, 27, dwood[0])
    vline(img, 30, 9, 27, dwood[0])

    # Under-header 1px shadow across top of plain board
    hline(img, 2, 29, 9, dwood[1])

    # Clean, plain warm-dark wooden board surface so bright ring biscuits stand out cleanly
    for y in range(10, 26):
        for x in range(2, 30):
            s = x + y
            if s < 30:
                px(img, x, y, dwood[4])
            elif s < 45:
                px(img, x, y, dwood[3])
            else:
                px(img, x, y, dwood[2])

    # Minimal subtle plain-wood grain accents in open areas
    px(img, 13, 11, dwood[4])
    px(img, 8, 20, dwood[4])
    px(img, 24, 22, dwood[2])

    # Bottom wooden rail of the board
    hline(img, 2, 29, 26, wood[2])
    hline(img, 1, 30, 27, dwood[0])

    # 4. Sturdy protruding 3/4 wooden feet (left x=2..7, right x=24..29)
    # Left foot
    hline(img, 2, 7, 25, wood[1])
    px(img, 2, 26, wood[1])
    hline(img, 3, 4, 26, wood[6])
    hline(img, 5, 6, 26, wood[5])
    px(img, 7, 26, wood[1])
    px(img, 2, 27, dwood[0])
    hline(img, 3, 5, 27, wood[3])
    px(img, 6, 27, wood[2])
    px(img, 7, 27, dwood[0])
    hline(img, 2, 7, 28, dwood[0])

    # Right foot
    hline(img, 24, 29, 25, wood[1])
    px(img, 24, 26, wood[1])
    hline(img, 25, 26, 26, wood[5])
    hline(img, 27, 28, 26, wood[4])
    px(img, 29, 26, dwood[0])
    px(img, 24, 27, dwood[0])
    px(img, 25, 27, wood[3])
    hline(img, 26, 28, 27, wood[2])
    px(img, 29, 27, dwood[0])
    hline(img, 24, 29, 28, dwood[0])

    # 5. Unoccupied wooden pegs protruding from the plain pegboard
    for px0, py0 in ((5, 21), (14, 12)):
        px(img, px0 + 1, py0 + 2, dwood[1])
        px(img, px0 + 2, py0 + 1, dwood[1])
        px(img, px0 + 2, py0 + 2, dwood[1])
        px(img, px0, py0, cream[5])
        px(img, px0 + 1, py0, straw[3])
        px(img, px0, py0 + 1, straw[2])
        px(img, px0 + 1, py0 + 1, straw[0])

    # 6. Round golden ring biscuits hanging on pegs at three distinct heights
    draw_ring_biscuit_9x9(img, 2, 10, board_bottom_y=24)
    draw_ring_biscuit_9x9(img, 20, 12, board_bottom_y=24)
    draw_ring_biscuit_9x9(img, 11, 17, board_bottom_y=25)

    return img


def draw_deep_pocket(img: Image.Image, x0: int, y0: int) -> None:
    fol = PALETTE["foliage"]
    grn = PALETTE["green"]
    mid = PALETTE["midori"]
    cedar = PALETTE["cedar"]
    wood = PALETTE["wood"]

    # Right drop shadow of bulging pocket onto the cape behind (y=11..17)
    for y in range(y0 + 1, 18):
        px(img, x0 + 7, y, grn[1])

    # Shadow of hanging pocket bottom onto the oak bench seat below (y=19..20)
    px(img, x0 + 6, y0 + 9, wood[2])
    hline(img, x0 + 1, x0 + 6, y0 + 10, wood[2])

    # Top outline of pocket flap (y0 = 10)
    hline(img, x0, x0 + 5, y0, grn[1])
    px(img, x0 + 6, y0, fol[0])

    # Pocket top flap with small wooden toggle button (y0 + 1 = 11)
    px(img, x0, y0 + 1, grn[1])
    px(img, x0 + 1, y0 + 1, mid[5])
    px(img, x0 + 2, y0 + 1, mid[4])
    px(img, x0 + 3, y0 + 1, cedar[5])
    px(img, x0 + 4, y0 + 1, fol[3])
    px(img, x0 + 5, y0 + 1, fol[3])
    px(img, x0 + 6, y0 + 1, fol[0])

    # Deep dark pocket opening shadow slit under flap (y0 + 2 = 12)
    px(img, x0, y0 + 2, grn[1])
    hline(img, x0 + 1, x0 + 6, y0 + 2, fol[0])

    # Deep hanging pouch body (y = 13..18, extending past y=17 cape hem)
    for dy in range(3, 9):
        y = y0 + dy
        px(img, x0, y, grn[1] if dy < 8 else fol[0])
        px(img, x0 + 1, y, mid[4] if dy <= 5 else (fol[4] if dy <= 7 else fol[2]))
        px(img, x0 + 2, y, fol[4] if dy <= 4 else (fol[3] if dy <= 7 else fol[2]))
        px(img, x0 + 3, y, fol[4] if dy == 3 else (fol[3] if dy <= 7 else fol[2]))
        px(img, x0 + 4, y, fol[3] if dy <= 5 else fol[2])
        px(img, x0 + 5, y, fol[2] if dy <= 5 else grn[1])
        px(img, x0 + 6, y, fol[0])

    # Weighted rounded bottom of deep hanging pocket at y = 19
    hline(img, x0 + 1, x0 + 5, y0 + 9, fol[0])


def draw_lodge_cape_bench() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    fol = PALETTE["foliage"]
    grn = PALETTE["green"]
    mid = PALETTE["midori"]
    straw = PALETTE["straw"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # 1. Soft opaque ground contact shadow
    hline(img, 7, 11, 28, asphalt[0])
    hline(img, 37, 41, 28, asphalt[0])
    hline(img, 2, 45, 29, asphalt[0])
    hline(img, 3, 8, 30, ink[0])
    hline(img, 39, 45, 30, ink[0])

    # 2. Recessed back oak legs
    rect(img, 8, 25, 10, 27, wood[0])
    vline(img, 9, 25, 26, wood[2])
    rect(img, 37, 25, 39, 27, wood[0])
    vline(img, 38, 25, 26, wood[1])

    # 3. Long oak wooden bench backrest (x=3..44, y=3..15)
    # Horizontal top rail (3/4 top plane y=3..6)
    hline(img, 6, 41, 3, wood[0])
    hline(img, 6, 25, 4, cedar[4])
    hline(img, 26, 41, 4, wood[6])
    hline(img, 6, 30, 5, wood[5])
    hline(img, 31, 41, 5, wood[4])
    hline(img, 6, 41, 6, wood[2])

    # Upper horizontal oak slat (y=7..10)
    hline(img, 6, 28, 7, wood[5])
    hline(img, 29, 41, 7, wood[4])
    rect(img, 6, 8, 41, 9, wood[4])
    px(img, 8, 8, wood[5])
    px(img, 38, 9, wood[3])
    hline(img, 6, 41, 10, wood[1])

    # y=11 is left transparent between slats so daylight shows on exposed left/right bench ends

    # Lower horizontal oak slat (y=12..15)
    hline(img, 6, 41, 12, wood[2])
    hline(img, 6, 30, 13, wood[4])
    hline(img, 31, 41, 13, wood[3])
    hline(img, 6, 41, 14, wood[3])
    hline(img, 6, 41, 15, wood[1])

    # Left sturdy oak backrest post (x=3..6, y=3..15)
    hline(img, 3, 6, 3, wood[0])
    vline(img, 3, 4, 15, wood[0])
    vline(img, 6, 4, 15, wood[1])
    rect(img, 4, 4, 5, 5, cedar[5])
    hline(img, 4, 5, 6, wood[2])
    vline(img, 4, 7, 15, wood[5])
    vline(img, 5, 7, 15, wood[4])

    # Right sturdy oak backrest post (x=41..44, y=3..15)
    hline(img, 41, 44, 3, wood[0])
    vline(img, 41, 4, 15, wood[1])
    vline(img, 44, 4, 15, wood[0])
    rect(img, 42, 4, 43, 5, wood[5])
    hline(img, 42, 43, 6, wood[2])
    vline(img, 42, 7, 15, wood[4])
    vline(img, 43, 7, 15, wood[2])

    # 4. Continuous horizontal 3/4 oak plank bench seat (x=6..41, y=16..21)
    hline(img, 6, 41, 16, wood[3])
    hline(img, 6, 30, 17, wood[5])
    hline(img, 31, 41, 17, wood[4])
    hline(img, 6, 41, 18, wood[3])
    px(img, 14, 18, wood[4])
    px(img, 34, 18, wood[4])
    hline(img, 6, 28, 19, wood[6])
    hline(img, 29, 41, 19, wood[5])
    hline(img, 6, 32, 20, wood[5])
    hline(img, 33, 41, 20, wood[4])
    hline(img, 6, 26, 21, cedar[5])
    hline(img, 27, 41, 21, cedar[4])

    # 5. Left and right oak armrests with 3/4 top planes (y=12..21)
    # Left armrest (x=2..6)
    hline(img, 2, 6, 12, wood[0])
    vline(img, 2, 13, 16, wood[0])
    vline(img, 3, 13, 15, cedar[5])
    vline(img, 4, 13, 15, wood[6])
    vline(img, 5, 13, 15, wood[5])
    vline(img, 6, 13, 21, wood[1])
    hline(img, 3, 5, 16, wood[3])
    vline(img, 3, 17, 21, wood[0])
    vline(img, 4, 17, 21, wood[4])
    vline(img, 5, 17, 21, wood[3])

    # Right armrest (x=41..45)
    hline(img, 41, 45, 12, wood[0])
    vline(img, 41, 13, 21, wood[1])
    rect(img, 42, 13, 43, 15, wood[5])
    vline(img, 44, 13, 15, wood[4])
    vline(img, 45, 13, 16, wood[0])
    hline(img, 42, 44, 16, wood[2])
    vline(img, 42, 17, 21, wood[3])
    vline(img, 43, 17, 21, wood[2])
    vline(img, 44, 17, 21, wood[0])

    # 6. Continuous oak front seat apron (y=22..24) & front oak legs (y=25..29)
    px(img, 3, 22, wood[0])
    hline(img, 4, 24, 22, wood[4])
    hline(img, 25, 43, 22, wood[3])
    px(img, 44, 22, wood[0])

    px(img, 3, 23, wood[0])
    hline(img, 4, 20, 23, wood[3])
    hline(img, 21, 43, 23, wood[2])
    px(img, 44, 23, wood[0])

    hline(img, 3, 44, 24, wood[0])

    # Front-left leg (x=3..7, y=25..29)
    vline(img, 3, 25, 29, wood[0])
    vline(img, 4, 25, 28, wood[4])
    vline(img, 5, 25, 28, wood[3])
    vline(img, 6, 25, 28, wood[2])
    vline(img, 7, 25, 29, wood[0])
    hline(img, 3, 7, 29, wood[0])

    # Front-right leg (x=40..44, y=25..29)
    vline(img, 40, 25, 29, wood[0])
    vline(img, 41, 25, 28, wood[3])
    vline(img, 42, 25, 28, wood[2])
    vline(img, 43, 25, 28, wood[1])
    vline(img, 44, 25, 29, wood[0])
    hline(img, 40, 44, 29, wood[0])

    # 7. Broad green wool cape draped FLAT over the backrest (x=10..35, y=3..17, no hood bump)
    # Subtle drop shadow of cape right edge onto exposed right oak backrest & seat
    for y in range(4, 18):
        if y != 11:
            px(img, 36, y, wood[2] if y not in (6, 10, 15) else wood[1])
    hline(img, 11, 35, 18, wood[2])

    # Flat top plane of draped wool cape wrapping smoothly over backrest top rail (y=3..6)
    hline(img, 10, 35, 3, fol[0])

    px(img, 10, 4, grn[1])
    hline(img, 11, 21, 4, mid[5])
    hline(img, 22, 23, 4, fol[4])
    hline(img, 24, 29, 4, mid[5])
    hline(img, 30, 34, 4, fol[4])
    px(img, 35, 4, fol[0])

    px(img, 10, 5, grn[1])
    hline(img, 11, 30, 5, fol[4])
    hline(img, 31, 34, 5, fol[3])
    for fold_x in (17, 22, 29):
        px(img, fold_x, 5, fol[3])
    px(img, 35, 5, fol[0])

    px(img, 10, 6, grn[1])
    hline(img, 11, 27, 6, mid[4])
    hline(img, 28, 34, 6, fol[3])
    px(img, 22, 6, grn[1])
    px(img, 35, 6, fol[0])

    # Flat front wool drape hanging down backrest (y=7..15)
    for y in range(7, 16):
        px(img, 10, y, grn[1])
        for x in range(11, 35):
            if x == 11:
                px(img, x, y, mid[4] if y < 13 else fol[4])
            elif x in (19, 20):
                px(img, x, y, mid[4] if x == 19 else fol[2])
            elif x == 21:
                # Subtle woven front-opening trim on overlapping cape front
                px(img, x, y, straw[2])
            elif x == 22:
                # Center cape front opening/lapel seam
                px(img, x, y, grn[1])
            elif x == 23:
                px(img, x, y, fol[4] if y < 12 else fol[3])
            elif x >= 33:
                px(img, x, y, fol[2])
            else:
                px(img, x, y, fol[3])
        px(img, 35, y, fol[0])

    # Woven trail hem border & bottom edge of main cape (y=16..17)
    px(img, 10, 16, grn[1])
    hline(img, 11, 21, 16, straw[3])
    px(img, 22, 16, grn[1])
    hline(img, 23, 34, 16, straw[2])
    px(img, 35, 16, fol[0])

    hline(img, 11, 34, 17, fol[0])

    # 8. Two deep wool pockets hanging prominently down from the cape (y=10..19)
    draw_deep_pocket(img, 12, 10)
    draw_deep_pocket(img, 26, 10)

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-trail-biscuit-ring-rack", (32, 32), draw_biscuit_ring_rack()),
        ("fa-lodge-trail-cape-bench", (48, 32), draw_lodge_cape_bench()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()