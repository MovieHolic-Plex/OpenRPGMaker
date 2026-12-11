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

VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"{sprite_id}: pure black #000000 forbidden")
            if (r, g, b) not in VALID_RGBS:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_anchor_back_chair() -> Image.Image:
    """32x48 3/4 top-down pirate chair with black iron anchor backrest & fluke armrests."""
    img = Image.Image()
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    iron = PAL["kuro"]
    red = PAL["red"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    gold = PAL["yellow"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on floor (y=41..46)
    hline(img, 8, 23, 41, pav[1])
    hline(img, 6, 25, 42, pav[1])
    hline(img, 8, 23, 42, pav[0])
    hline(img, 5, 26, 43, pav[1])
    hline(img, 7, 24, 43, pav[0])
    hline(img, 4, 27, 44, pav[1])
    hline(img, 6, 25, 44, pav[0])
    hline(img, 4, 27, 45, pav[1])
    hline(img, 5, 26, 45, pav[0])
    hline(img, 5, 9, 46, pav[0])
    hline(img, 22, 26, 46, pav[0])
    # Deepest contact patches right under the legs
    hline(img, 7, 9, 42, ink[0])
    hline(img, 22, 24, 42, ink[0])
    hline(img, 5, 8, 45, ink[0])
    hline(img, 23, 26, 45, ink[0])

    # 2. Rear wooden legs and lower stretchers (y=34..42)
    # Left rear leg
    rect(img, 7, 35, 9, 41, dwood[0])
    vline(img, 8, 36, 40, dwood[3])
    # Right rear leg
    rect(img, 22, 35, 24, 41, dwood[0])
    vline(img, 23, 36, 40, dwood[2])
    # Cross stretcher between rear/side legs
    hline(img, 9, 22, 39, dwood[0])
    hline(img, 9, 22, 40, dwood[2])
    hline(img, 16, 22, 40, dwood[1])
    hline(img, 9, 22, 41, dwood[0])
    # Left & right side stretchers connecting rear to front legs
    px(img, 7, 40, dwood[3])
    px(img, 7, 41, dwood[2])
    px(img, 24, 40, dwood[2])
    px(img, 24, 41, dwood[1])

    # 3. Black iron anchor backrest: ring, stock crossbar, central shank, and rear arm sweep
    # Anchor Ring (y=1..9, x=11..20) with transparent hole at x=14..17, y=4..6
    hline(img, 14, 17, 1, iron[0])
    hline(img, 12, 19, 2, iron[0])
    hline(img, 13, 15, 2, iron[6])
    hline(img, 16, 18, 2, iron[4])

    hline(img, 11, 20, 3, iron[0])
    px(img, 12, 3, iron[6])
    px(img, 13, 3, iron[5])
    px(img, 18, 3, iron[4])
    px(img, 19, 3, iron[3])

    for ry in range(4, 7):
        px(img, 11, ry, iron[0])
        px(img, 12, ry, iron[5] if ry < 6 else iron[4])
        px(img, 13, ry, iron[0])
        # x=14..17 left transparent for ring opening
        px(img, 18, ry, iron[0])
        px(img, 19, ry, iron[3] if ry == 4 else iron[2])
        px(img, 20, ry, iron[0])

    hline(img, 11, 20, 7, iron[0])
    px(img, 12, 7, iron[4])
    px(img, 13, 7, iron[3])
    px(img, 18, 7, iron[2])
    px(img, 19, 7, iron[1])

    hline(img, 12, 19, 8, iron[0])
    hline(img, 13, 15, 8, iron[3])
    hline(img, 16, 18, 8, iron[2])

    # Shackle collar below ring (y=9..10)
    hline(img, 13, 18, 9, iron[0])
    px(img, 14, 9, iron[5])
    hline(img, 15, 16, 9, iron[3])
    px(img, 17, 9, iron[1])

    # Horizontal Anchor Stock Crossbar (y=10..14, x=3..28) with ball-capped ends
    hline(img, 6, 25, 11, iron[0])
    hline(img, 6, 12, 12, iron[5])
    hline(img, 19, 25, 12, iron[4])
    hline(img, 6, 12, 13, iron[3])
    hline(img, 19, 25, 13, iron[2])
    hline(img, 6, 25, 14, iron[0])

    # Left stock ball finial (x=3..6, y=10..14)
    hline(img, 4, 5, 10, iron[0])
    hline(img, 3, 6, 11, iron[0])
    px(img, 4, 11, iron[6])
    px(img, 5, 11, iron[5])
    hline(img, 3, 6, 12, iron[4])
    px(img, 3, 12, iron[0])
    px(img, 4, 12, iron[5])
    hline(img, 3, 6, 13, iron[2])
    px(img, 3, 13, iron[0])
    hline(img, 4, 5, 14, iron[0])

    # Right stock ball finial (x=25..28, y=10..14)
    hline(img, 26, 27, 10, iron[0])
    hline(img, 25, 28, 11, iron[0])
    px(img, 26, 11, iron[5])
    px(img, 27, 11, iron[4])
    hline(img, 25, 27, 12, iron[3])
    px(img, 26, 12, iron[4])
    px(img, 28, 12, iron[0])
    hline(img, 25, 27, 13, iron[1])
    px(img, 28, 13, iron[0])
    hline(img, 26, 27, 14, iron[0])

    # Central intersection collar block (x=12..19, y=10..14)
    rect(img, 12, 10, 19, 14, iron[0])
    hline(img, 13, 18, 11, iron[5])
    px(img, 18, 11, iron[3])
    vline(img, 13, 11, 13, iron[5])
    rect(img, 14, 12, 17, 13, iron[3])
    vline(img, 18, 12, 13, iron[1])
    px(img, 15, 12, iron[6])  # heavy central rivet highlight
    px(img, 16, 13, iron[1])

    # Heavy vertical anchor shank (y=15..24, x=13..18)
    for sy in range(15, 24):
        px(img, 13, sy, iron[0])
        px(img, 14, sy, iron[5])
        px(img, 15, sy, iron[3])
        px(img, 16, sy, iron[4])
        px(img, 17, sy, iron[2])
        px(img, 18, sy, iron[0])
    # Rivet details along shank spine
    px(img, 15, 17, iron[6])
    px(img, 15, 20, iron[6])

    # Anchor Crown & Rear Arm Sweep behind seat (y=21..25, x=6..25)
    hline(img, 11, 20, 21, iron[0])
    hline(img, 13, 18, 21, iron[3])
    px(img, 14, 21, iron[5])

    hline(img, 9, 22, 22, iron[0])
    hline(img, 11, 15, 22, iron[4])
    hline(img, 16, 20, 22, iron[3])

    hline(img, 7, 24, 23, iron[0])
    hline(img, 9, 15, 23, iron[4])
    hline(img, 16, 22, 23, iron[2])

    hline(img, 6, 25, 24, iron[0])
    hline(img, 7, 11, 24, iron[3])
    hline(img, 20, 24, 24, iron[2])

    # 4. Red Leather Seat (3/4 top plane y=24..33 + front bolster y=34..36)
    hline(img, 8, 23, 24, red[0])
    for sy in range(25, 34):
        lx = 7 if sy < 29 else 6
        rx = 24 if sy < 29 else 25
        px(img, lx, sy, red[0])
        px(img, rx, sy, red[0])
        for sx in range(lx + 1, rx):
            if sy == 25:
                col = red[2] if sx < 16 else red[1]
            elif sy == 33:
                # Rounded front cushion highlight edge
                col = red[5] if 8 <= sx <= 14 else (red[4] if sx < 20 else red[3])
            else:
                if sx < 13 and sy > 26:
                    col = red[4]
                elif sx < 19:
                    col = red[3]
                else:
                    col = red[2]
            px(img, sx, sy, col)

    # Specular leather sheen on front-left cushion puff
    hline(img, 9, 13, 32, red[5])

    # Four diamond-tufted buttons on leather top plane
    for bx, by in [(11, 27), (20, 27), (10, 30), (21, 30)]:
        px(img, bx, by, red[0])
        px(img, bx + 1, by, red[1])
        px(img, bx - 1, by - 1, red[2])
        px(img, bx + 1, by - 1, red[2])
        px(img, bx, by + 1, red[4] if bx < 16 else red[3])

    # Front red leather bolster & brass nailhead trim (y=34..36)
    hline(img, 6, 25, 34, red[0])
    hline(img, 7, 15, 34, red[2])
    hline(img, 16, 24, 34, red[1])

    hline(img, 6, 25, 35, red[0])
    hline(img, 7, 15, 35, red[1])
    hline(img, 16, 24, 35, red[0])
    for tx in (8, 11, 14, 17, 20, 23):
        px(img, tx, 35, gold[4] if tx < 16 else gold[3])
    hline(img, 6, 25, 36, red[0])

    # 5. Wooden front seat rail & turned front legs (y=36..45)
    hline(img, 7, 24, 37, wood[4])
    hline(img, 16, 24, 37, wood[3])
    hline(img, 7, 15, 38, wood[2])
    hline(img, 16, 24, 38, wood[1])
    hline(img, 7, 24, 39, wood[0])

    # Front-left leg (x=5..8, y=35..45)
    rect(img, 5, 35, 8, 39, wood[0])
    vline(img, 6, 36, 38, wood[5])
    vline(img, 7, 36, 38, wood[3])
    # Turned neck
    hline(img, 5, 8, 40, wood[0])
    px(img, 6, 40, wood[4])
    px(img, 7, 40, wood[2])
    hline(img, 5, 8, 41, wood[0])
    px(img, 6, 41, wood[3])
    px(img, 7, 41, wood[1])
    # Bun foot
    rect(img, 5, 42, 8, 44, wood[0])
    px(img, 6, 42, wood[5])
    px(img, 7, 42, wood[3])
    px(img, 6, 43, wood[4])
    px(img, 7, 43, wood[2])
    hline(img, 6, 7, 44, wood[1])
    hline(img, 6, 7, 45, wood[0])

    # Front-right leg (x=23..26, y=35..45)
    rect(img, 23, 35, 26, 39, wood[0])
    vline(img, 24, 36, 38, wood[4])
    vline(img, 25, 36, 38, wood[2])
    hline(img, 23, 26, 40, wood[0])
    px(img, 24, 40, wood[3])
    px(img, 25, 40, wood[1])
    hline(img, 23, 26, 41, wood[0])
    px(img, 24, 41, wood[2])
    px(img, 25, 41, wood[1])
    rect(img, 23, 42, 26, 44, wood[0])
    px(img, 24, 42, wood[4])
    px(img, 25, 42, wood[2])
    px(img, 24, 43, wood[3])
    px(img, 25, 43, wood[1])
    hline(img, 24, 25, 44, wood[1])
    hline(img, 24, 25, 45, wood[0])

    # 6. Two Broad Anchor Flukes Curling Up into Armrests (y=17..35)
    # Left fluke palm & curling arm pattern: list of (y, x_start, shade_indices)
    left_fluke_rows = [
        (17, 4, [0]),
        (18, 3, [0, 6, 0]),
        (19, 2, [0, 6, 5, 4, 0]),
        (20, 2, [0, 6, 5, 3, 3, 0]),
        (21, 1, [0, 5, 5, 6, 4, 3, 3, 0]),
        (22, 1, [0, 5, 5, 5, 4, 3, 3, 2, 0]),
        (23, 1, [0, 4, 5, 5, 4, 2, 2, 0, 0]),
        (24, 1, [0, 0, 5, 5, 4, 3, 2, 0]),
        (25, 3, [0, 5, 5, 3, 2, 0]),
        (26, 3, [0, 4, 4, 3, 2, 0]),
        (27, 3, [0, 4, 4, 2, 1, 0]),
        (28, 4, [0, 4, 3, 2, 0]),
        (29, 4, [0, 3, 3, 2, 1, 0]),
        (30, 5, [0, 3, 2, 0]),
        (31, 5, [0, 3, 2, 0]),
        (32, 5, [0, 3, 1, 0]),
        (33, 5, [0, 5, 1, 0]),
        (34, 5, [0, 2, 1, 0]),
        (35, 5, [0, 0, 0, 0]),
    ]
    for fy, fx0, shades in left_fluke_rows:
        for i, s in enumerate(shades):
            px(img, fx0 + i, fy, iron[s])

    # Right fluke palm & curling arm (mirrored across x=31, shaded with top-left light)
    right_shade_map = {0: 0, 6: 5, 5: 4, 4: 3, 3: 2, 2: 2, 1: 1}
    for fy, fx0, shades in left_fluke_rows:
        n = len(shades)
        for i, s in enumerate(shades):
            rx = 31 - (fx0 + i)
            # Keep left-facing inner facet of right fluke brighter than outer-right facet
            if s != 0:
                if i >= n // 2:
                    rs = min(6, right_shade_map[s] + 1)
                else:
                    rs = max(1, right_shade_map[s] - 1)
            else:
                rs = 0
            px(img, rx, fy, iron[rs])
    # Crisp specular tip & bolt highlights on right fluke
    px(img, 27, 18, iron[5])
    px(img, 26, 19, iron[5])
    px(img, 25, 33, iron[4])

    return img


def draw_pineapple_bed() -> Image.Image:
    """48x32 3/4 top-down short teak bed with carved pineapple headboard, striped blue cover, scalloped footboard."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    teak = PAL["floorwood"]
    wood0 = PAL["wood"][0]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    cwhite = PAL["coolwhite"]
    blue = PAL["blue"]
    pav = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground Contact Shadow (y=28..31, x=3..44)
    hline(img, 4, 43, 28, ink[0])
    hline(img, 3, 44, 29, pav[1])
    hline(img, 4, 43, 29, pav[0])
    hline(img, 8, 39, 29, ink[0])
    hline(img, 3, 44, 30, pav[1])
    hline(img, 5, 42, 30, pav[0])
    hline(img, 4, 8, 31, pav[0])
    hline(img, 39, 43, 31, pav[0])
    hline(img, 5, 7, 31, ink[0])
    hline(img, 40, 42, 31, ink[0])

    # 2. Teak Headboard (y=4..14, x=4..43)
    # Rear corner posts (x=4..7 and x=40..43)
    for px0, is_left in [(4, True), (40, False)]:
        hline(img, px0 + 1, px0 + 2, 4, wood0)
        rect(img, px0, 5, px0 + 3, 14, wood0)
        px(img, px0 + 1, 5, teak[5] if is_left else teak[4])
        px(img, px0 + 2, 5, teak[4] if is_left else teak[3])
        vline(img, px0 + 1, 6, 13, teak[4] if is_left else teak[3])
        vline(img, px0 + 2, 6, 13, teak[2] if is_left else teak[1])
        hline(img, px0 + 1, px0 + 2, 7, wood0)  # neck ring below finial

    # Stepped/arched headboard panel between posts (x=8..39, y=5..13)
    for hx in range(8, 40):
        dist = abs(hx - 23.5)
        if dist < 5.5:
            top_y = 4
        elif dist < 9.5:
            top_y = 5
        else:
            top_y = 6
        px(img, hx, top_y, wood0)
        # 3/4 top edge thickness of headboard
        px(img, hx, top_y + 1, teak[5] if hx < 24 else teak[4])
        # Front face of headboard
        for hy in range(top_y + 2, 14):
            if hy == top_y + 2:
                col = teak[3] if hx < 24 else teak[2]
            else:
                # Recessed headboard panel detail
                if hx in (9, 38) or hy == 9:
                    col = teak[1]
                else:
                    col = teak[2] if hx < 24 else teak[1]
            px(img, hx, hy, col)

    # 3. Carved Pineapple Crown Centerpiece on Headboard (x=18..29, y=1..10)
    # Spiky carved wooden crown leaves (y=1..4)
    # Center spike
    hline(img, 23, 24, 1, wood0)
    px(img, 22, 2, wood0)
    px(img, 23, 2, cedar[6])
    px(img, 24, 2, teak[4])
    px(img, 25, 2, wood0)
    # Side radiating leaf spikes
    for lx in (20, 21, 26, 27):
        px(img, lx, 2, wood0)
    hline(img, 19, 28, 3, wood0)
    px(img, 20, 3, teak[5])
    px(img, 21, 3, teak[3])
    px(img, 22, 3, teak[1])
    px(img, 23, 3, cedar[6])
    px(img, 24, 3, teak[4])
    px(img, 25, 3, teak[1])
    px(img, 26, 3, teak[4])
    px(img, 27, 3, teak[2])

    hline(img, 18, 29, 4, wood0)
    px(img, 19, 4, teak[4])
    px(img, 20, 4, teak[2])
    px(img, 21, 4, teak[5])
    px(img, 22, 4, teak[3])
    px(img, 23, 4, teak[5])
    px(img, 24, 4, teak[3])
    px(img, 25, 4, teak[2])
    px(img, 26, 4, teak[4])
    px(img, 27, 4, teak[1])
    px(img, 28, 4, teak[3])

    # Plump carved pineapple oval body with diamond cross-hatch relief (y=5..10, x=19..28)
    for py in range(5, 11):
        x_min = 20 if py in (5, 10) else 19
        x_max = 27 if py in (5, 10) else 28
        px(img, x_min - 1, py, teak[0])  # relief shadow on headboard
        px(img, x_max + 1, py, teak[0])
        px(img, x_min, py, wood0)
        px(img, x_max, py, wood0)
        for px_x in range(x_min + 1, x_max):
            if py == 10:
                px(img, px_x, py, wood0)
            elif (px_x + py) % 2 == 0:
                # Raised diamond berry pip
                if px_x <= 22 and py <= 7:
                    col = cedar[6]
                elif px_x <= 25:
                    col = teak[5]
                else:
                    col = teak[4]
                px(img, px_x, py, col)
            else:
                # Carved diagonal groove between pips
                col = teak[2] if px_x <= 23 else teak[1]
                px(img, px_x, py, col)

    # 4. Teak Side Rails & Two Plump Cream Pillows (y=9..21)
    # Teak bed side rails flanking mattress
    for sy in range(12, 22):
        px(img, 4, sy, wood0)
        px(img, 5, sy, teak[4])
        px(img, 42, sy, teak[2])
        px(img, 43, sy, wood0)

    # Left Pillow (x=9..22, y=9..13) & Right Pillow (x=25..38, y=9..13)
    for p0, p1 in [(9, 22), (25, 38)]:
        hline(img, p0 + 1, p1 - 1, 9, cream[1])
        for py in range(10, 13):
            px(img, p0, py, cream[1])
            px(img, p1, py, cream[1])
            for px_x in range(p0 + 1, p1):
                if py == 10:
                    col = cream[6] if px_x < p0 + 8 else cream[5]
                elif py == 11:
                    col = cream[5] if px_x < p0 + 9 else cream[4]
                else:
                    col = cream[4] if px_x < p0 + 7 else cream[3]
                px(img, px_x, py, col)
        hline(img, p0 + 1, p1 - 1, 13, cream[0])

    # Folded crisp top sheet across mattress (y=13..14, x=6..41)
    px(img, 6, 13, cwhite[0])
    px(img, 41, 13, cwhite[0])
    for sx in range(7, 41):
        if img.getpixel((sx, 13))[3] == 0 or img.getpixel((sx, 13)) == cream[0]:
            pass
    hline(img, 6, 24, 13, cwhite[5])
    hline(img, 25, 41, 13, cwhite[4])
    px(img, 6, 13, cwhite[0])
    px(img, 41, 13, cwhite[0])
    # Keep subtle pillow bottom tuck shadow over sheet
    hline(img, 10, 21, 13, cwhite[2])
    hline(img, 26, 37, 13, cwhite[2])

    hline(img, 6, 24, 14, cwhite[4])
    hline(img, 25, 41, 14, cwhite[3])
    px(img, 6, 14, cwhite[0])
    px(img, 41, 14, cwhite[0])

    # 5. Mattress Top Plane with Striped Blue Cover (y=15..22, x=5..42)
    # 40% visible top plane (pillows + sheet + quilt y=9..21) above front footboard
    hline(img, 6, 41, 15, blue[0])
    for my in range(15, 23):
        px(img, 5, my, blue[0])
        px(img, 42, my, blue[0])
        for mx in range(6, 42):
            stripe_idx = (mx - 6) // 4  # 9 crisp 4px stripes across 36px width
            in_stripe_x = (mx - 6) % 4
            is_dark_stripe = (stripe_idx % 2 == 0)

            # Plump rounded mattress shading from top-left to right/tuck
            if is_dark_stripe:
                if my == 15:
                    col = blue[1]
                elif my in (16, 17) and mx < 28:
                    col = blue[4] if in_stripe_x == 0 else blue[3]
                elif my <= 19:
                    col = blue[3] if mx < 30 else blue[2]
                else:
                    col = blue[2] if mx < 26 else blue[1]
            else:
                if my == 15:
                    col = cwhite[2]
                elif my in (16, 17) and mx < 28:
                    col = cwhite[5]
                elif my <= 19:
                    col = blue[5] if mx >= 30 else cwhite[4]
                else:
                    col = blue[4] if mx >= 28 else blue[5]
            px(img, mx, my, col)

    # 6. Scalloped Teak Footboard Facing Forward (y=18..30, x=4..43)
    # Front-left and front-right corner posts (x=4..7 and x=40..43)
    for px0, is_left in [(4, True), (40, False)]:
        # Turned ball finial cap showing 3/4 top plane (y=18..20)
        hline(img, px0 + 1, px0 + 2, 18, wood0)
        rect(img, px0, 19, px0 + 3, 29, wood0)
        px(img, px0 + 1, 19, teak[5] if is_left else teak[4])
        px(img, px0 + 2, 19, teak[4] if is_left else teak[3])
        px(img, px0 + 1, 20, teak[4] if is_left else teak[3])
        px(img, px0 + 2, 20, teak[2] if is_left else teak[1])
        hline(img, px0 + 1, px0 + 2, 21, wood0)
        # Front post shaft (y=22..27)
        vline(img, px0 + 1, 22, 27, teak[4] if is_left else teak[3])
        vline(img, px0 + 2, 22, 27, teak[2] if is_left else teak[1])
        # Carved collar & sturdy foot (y=28..30)
        hline(img, px0 + 1, px0 + 2, 27, wood0)
        px(img, px0 + 1, 28, teak[4] if is_left else teak[3])
        px(img, px0 + 2, 28, teak[2] if is_left else teak[1])
        px(img, px0 + 1, 29, teak[3] if is_left else teak[2])
        px(img, px0 + 2, 29, teak[1])
        hline(img, px0 + 1, px0 + 2, 30, wood0)

    # 4 Scalloped arches across the 32px front footboard panel (x=8..39)
    # Wave height profile within each 8px scallop: [21, 20, 19, 19, 19, 19, 20, 21]
    crest_offsets = [21, 20, 19, 19, 19, 19, 20, 21]
    bottom_offsets = [27, 27, 28, 28, 28, 28, 27, 27]

    for fx in range(8, 40):
        dx = (fx - 8) % 8
        top_y = crest_offsets[dx]
        bot_y = bottom_offsets[dx]
        is_left_half = fx < 24

        # Clear any mattress pixel at or below top_y and draw crisp scalloped crest
        px(img, fx, top_y, wood0)
        # 3/4 top bevel of scalloped footboard rim
        if dx in (2, 3, 4):
            rim_col = teak[5] if is_left_half else teak[4]
        elif dx in (1, 5, 6):
            rim_col = teak[4] if is_left_half else teak[3]
        else:
            rim_col = teak[3] if is_left_half else teak[2]
        px(img, fx, top_y + 1, rim_col)

        # Carved front face with radiating scallop-shell fluting
        for fy in range(top_y + 2, bot_y):
            if dx in (0, 7):
                # Deep vertical cusp groove between adjacent scallops
                col = teak[1] if dx == 0 else teak[0]
            elif dx in (2, 4, 6) and fy < bot_y - 1:
                # Raised carved scallop flute rib
                col = teak[4] if is_left_half else teak[3]
            else:
                col = teak[3] if is_left_half else teak[2]
            if fy == bot_y - 1:
                col = teak[1] if not is_left_half else teak[2]
            px(img, fx, fy, col)

        # Scalloped lower apron outline
        px(img, fx, bot_y, wood0)

    return img


def draw_silver_ingot(img: Image.Image, ix: int, iy: int) -> None:
    """Draw a broad 8x5 beveled 3/4 trapezoidal silver bullion bar at (ix, iy)."""
    st = PAL["steel"]
    cw = PAL["coolwhite"]

    # Row 0: top bevel outline (width 6)
    hline(img, ix + 1, ix + 6, iy, st[0])

    # Row 1: upper-back lit edge of broad silver top plane
    px(img, ix, iy + 1, st[0])
    hline(img, ix + 1, ix + 3, iy + 1, cw[5])
    hline(img, ix + 4, ix + 5, iy + 1, st[6])
    px(img, ix + 6, iy + 1, st[5])
    px(img, ix + 7, iy + 1, st[0])

    # Row 2: front half of broad top plane + sloped right end bevel
    px(img, ix, iy + 2, st[0])
    px(img, ix + 1, iy + 2, cw[5])
    hline(img, ix + 2, ix + 4, iy + 2, st[6])
    px(img, ix + 5, iy + 2, st[5])
    px(img, ix + 6, iy + 2, st[3])
    px(img, ix + 7, iy + 2, st[0])

    # Row 3: sloped trapezoidal front skirt + shaded right face
    px(img, ix, iy + 3, st[0])
    hline(img, ix + 1, ix + 2, iy + 3, st[5])
    hline(img, ix + 3, ix + 5, iy + 3, st[4])
    px(img, ix + 6, iy + 3, st[2])
    px(img, ix + 7, iy + 3, st[0])

    # Row 4: crisp base outline
    hline(img, ix, ix + 7, iy + 4, st[0])


def draw_tipped_booty_bucket() -> Image.Image:
    """32x16 3/4 top-down tipped copper bucket on loop handle spilling 3 broad silver ingots onto sand."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    cop = PAL["orange"]
    iron = PAL["kuro"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # 1. Sculpted Beach Sand Mound underneath bucket mouth, handle & spilled ingots (y=6..15, x=1..30)
    sand_spans = {
        6: (17, 27),
        7: (15, 29),
        8: (13, 30),
        9: (3, 30),
        10: (1, 30),
        11: (1, 30),
        12: (1, 30),
        13: (2, 30),
        14: (3, 29),
        15: (16, 26),
    }
    for sy, (x0, x1) in sand_spans.items():
        for sx in range(x0, x1 + 1):
            is_border = (
                sx == x0
                or sx == x1
                or (sy - 1 not in sand_spans or not (sand_spans[sy - 1][0] <= sx <= sand_spans[sy - 1][1]))
                or (sy + 1 not in sand_spans or not (sand_spans[sy + 1][0] <= sx <= sand_spans[sy + 1][1]))
            )
            if is_border:
                # Darkest shade of cream ramp on lower/right edges, softer dark on upper-left edge
                col = cream[0] if (sy >= 12 or sx >= 28) else cream[1]
            else:
                if sy <= 8 and sx < 26:
                    col = cream[5]
                elif sy >= 13:
                    col = cream[3]
                else:
                    col = cream[4]
            px(img, sx, sy, col)

    # Contact shadow on sand beneath bucket belly, handle, and ingots
    hline(img, 4, 15, 10, cream[1])
    hline(img, 4, 14, 11, cream[2])
    hline(img, 3, 11, 13, cream[1])
    hline(img, 23, 29, 10, cream[1])
    hline(img, 17, 24, 14, cream[1])

    # 2. Loop Handle on Sand underneath Tipped Bucket (x=1..13, y=9..13)
    # Left end emerging from under bucket belly
    px(img, 2, 9, iron[0])
    px(img, 3, 9, iron[5])
    px(img, 4, 9, iron[0])

    # Open curved loop resting on sand (sand remains visible inside x=4..10, y=10..11)
    px(img, 1, 10, iron[0])
    px(img, 2, 10, iron[6])
    px(img, 3, 10, iron[0])
    px(img, 11, 10, iron[0])
    px(img, 12, 10, iron[5])
    px(img, 13, 10, iron[0])

    px(img, 1, 11, iron[0])
    px(img, 2, 11, iron[5])
    px(img, 3, 11, iron[0])
    hline(img, 4, 9, 11, iron[0])  # inner upper outline of front wire bar
    px(img, 10, 11, iron[0])
    px(img, 11, 11, iron[4])
    px(img, 12, 11, iron[0])

    px(img, 2, 12, iron[0])
    px(img, 3, 12, iron[5])
    hline(img, 4, 8, 12, iron[4])
    hline(img, 9, 10, 12, iron[3])
    px(img, 11, 12, iron[0])

    hline(img, 3, 10, 13, iron[0])

    # 3. Tipped Copper Bucket Body (x=3..18, y=1..11)
    # Tapered cylinder widening from closed base (x=3..4, y=2..8) to open rim (x=12..18, y=1..11)
    vline(img, 3, 3, 7, cop[0])
    px(img, 4, 2, cop[0])
    px(img, 4, 3, cop[4])
    px(img, 4, 4, cop[5])
    px(img, 4, 5, cop[3])
    px(img, 4, 6, cop[2])
    px(img, 4, 7, cop[1])
    px(img, 4, 8, cop[0])

    for bx in range(5, 14):
        top_y = 2 if bx < 8 else 1
        if bx <= 6:
            bot_y = 8
        elif bx <= 9:
            bot_y = 9
        elif bx <= 11:
            bot_y = 10
        else:
            bot_y = 11

        px(img, bx, top_y, cop[0])
        px(img, bx, bot_y, cop[0])

        span = bot_y - top_y
        for by in range(top_y + 1, bot_y):
            rel = (by - top_y) / float(span)
            if rel <= 0.25:
                col = cop[4]
            elif rel <= 0.42:
                col = cop[5]  # bright top-left specular streak along upper barrel
            elif rel <= 0.65:
                col = cop[3]
            elif rel <= 0.82:
                col = cop[2]
            else:
                col = cop[1]
            px(img, bx, by, col)

    # Riveted copper hoop band curving around mid-barrel (x=7..8)
    for hy in range(2, 9):
        hx = 8 if hy in (2, 8) else 7
        if hy == 2:
            px(img, hx, hy, cop[0])
        elif hy == 4:
            px(img, hx, hy, cop[5])
            px(img, hx + 1, hy, cop[2])
        elif hy < 6:
            px(img, hx, hy, cop[4])
            px(img, hx + 1, hy, cop[1])
        else:
            px(img, hx, hy, cop[2])
            px(img, hx + 1, hy, cop[0])

    # Elliptical Copper Mouth Rim & Dark Hollow Mouth (x=12..18, y=1..11)
    # Far (right) copper lip & dark mouth interior
    mouth_rows = {
        1: (13, 16),
        2: (13, 17),
        3: (12, 18),
        4: (12, 18),
        5: (12, 18),
        6: (12, 18),
        7: (12, 18),
        8: (12, 18),
        9: (13, 17),
        10: (13, 17),
        11: (14, 16),
    }
    for my, (mx0, mx1) in mouth_rows.items():
        if my in (1, 11):
            hline(img, mx0, mx1, my, cop[0])
        else:
            # Outer-right rim outline & inner copper lip
            px(img, mx1, my, cop[0])
            px(img, mx1 - 1, my, cop[2] if my > 5 else cop[3])
            # Deep dark mouth interior
            for ix in range(mx0 + 2, mx1 - 1):
                px(img, ix, my, ink[0] if my < 9 else cop[0])
            # Near (front-left) rolled copper rim lip + crease
            px(img, mx0, my, cop[0])
            if my <= 4:
                rim_c = cop[5]
            elif my <= 7:
                rim_c = cop[4]
            else:
                rim_c = cop[3]
            px(img, mx0 + 1, my, rim_c)

    # Iron handle attachment lug riveted onto front-lower rim (x=11..12, y=8..9)
    rect(img, 11, 8, 12, 9, iron[0])
    px(img, 11, 8, iron[5])
    px(img, 12, 9, iron[4])

    # 4. Three Broad Silver Ingots Sliding from Dark Mouth onto Sand
    # Ingot 2: slid furthest right onto sand (x=23..30, y=5..9)
    draw_silver_ingot(img, 23, 5)

    # Ingot 1: emerging directly out of the upper-mid dark mouth (x=15..22, y=4..8)
    draw_silver_ingot(img, 15, 4)
    # Tuck left corner slightly behind front copper rim & dark upper mouth shadow
    px(img, 13, 4, cop[5])
    px(img, 13, 5, cop[4])
    px(img, 14, 3, ink[0])
    px(img, 15, 3, ink[0])

    # Ingot 3: sliding out onto foreground sand (x=17..24, y=9..13)
    draw_silver_ingot(img, 17, 9)

    # Sunlit displaced sand crests pushed up in front of the sliding ingots
    px(img, 30, 8, cream[6])
    px(img, 30, 9, cream[5])
    hline(img, 27, 29, 10, cream[5])
    px(img, 25, 12, cream[6])
    px(img, 25, 13, cream[5])
    hline(img, 20, 24, 14, cream[5])
    px(img, 7, 14, cream[5])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-anchor-back-chair", (32, 48), draw_anchor_back_chair()),
        ("fa-pirate-pineapple-bed", (48, 32), draw_pineapple_bed()),
        ("fa-pirate-tipped-booty-bucket", (32, 16), draw_tipped_booty_bucket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()