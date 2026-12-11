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


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, rgba)


def vline(img: Image.Image, x: int, y1: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, rgba)


def rect_fill(img: Image.Image, x1: int, y1: int, x2: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: pixel #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def draw_mitten_mailbox() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the post
    hline(img, 7, 18, 44, col("pavement", 1))
    hline(img, 6, 19, 45, col("pavement", 1))
    hline(img, 7, 18, 45, col("pavement", 0))
    hline(img, 7, 18, 46, col("pavement", 0))
    hline(img, 9, 16, 46, col("asphalt", 0))

    # 2. Short wooden post in 3/4 view (x=9..16, y=35..45)
    for y in range(35, 43):
        px(img, 9, y, col("wood", 0))
        px(img, 10, y, col("wood", 5))
        px(img, 11, y, col("wood", 6))
        px(img, 12, y, col("wood", 4))
        px(img, 13, y, col("wood", 4))
        px(img, 14, y, col("wood", 3))
        px(img, 15, y, col("wood", 2))
        px(img, 16, y, col("wood", 0))

    # Under-cuff cast shadow on top of post
    hline(img, 10, 15, 35, col("wood", 1))
    hline(img, 10, 14, 36, col("wood", 2))
    px(img, 15, 36, col("wood", 1))
    # Subtle wood grain & peg on post
    vline(img, 12, 38, 41, col("wood", 3))
    px(img, 14, 40, col("wood", 2))

    # Grounded 3/4 post base collar (x=8..17, y=43..45)
    px(img, 8, 43, col("wood", 0))
    hline(img, 9, 12, 43, col("wood", 5))
    hline(img, 13, 15, 43, col("wood", 4))
    px(img, 16, 43, col("wood", 2))
    px(img, 17, 43, col("wood", 0))

    px(img, 8, 44, col("wood", 0))
    hline(img, 9, 11, 44, col("wood", 4))
    hline(img, 12, 14, 44, col("wood", 3))
    hline(img, 15, 16, 44, col("wood", 1))
    px(img, 17, 44, col("wood", 0))

    hline(img, 8, 17, 45, col("wood", 0))

    # 3. Upright Red Wooden Mitten body (x=5..20, y=2..25)
    palm_rows = {
        2: (9, 16),
        3: (7, 18),
        4: (6, 19),
        5: (5, 20),
    }
    for y in range(6, 25):
        palm_rows[y] = (5, 20)

    for y, (x1, x2) in palm_rows.items():
        for x in range(x1, x2 + 1):
            is_edge = (x == x1 or x == x2 or y == 2)
            if y == 3 and (x in (7, 8, 17, 18)):
                is_edge = True
            if y == 4 and (x in (6, 19)):
                is_edge = True
            if is_edge:
                px(img, x, y, col("red", 0))
            else:
                # 3/4 top dome plane (y=3..9) + front ridge (y=9..10) + front & right side planes (y=10..24)
                ridge_y = 9 if 9 <= x <= 15 else 10
                if y < ridge_y:
                    # Top plane of wooden mitten
                    if x >= 18:
                        px(img, x, y, col("red", 2))
                    elif x <= 14 and y <= 7:
                        px(img, x, y, col("red", 5))
                    elif x <= 16:
                        px(img, x, y, col("red", 4))
                    else:
                        px(img, x, y, col("red", 3))
                elif y == ridge_y:
                    # Front-top highlight bevel separating top plane from front face
                    if x >= 18:
                        px(img, x, y, col("red", 2))
                    elif x <= 14:
                        px(img, x, y, col("red", 5))
                    else:
                        px(img, x, y, col("red", 4))
                else:
                    # Vertical front face (x=6..16), corner bevel (x=17), shaded 3D right side plane (x=18..19)
                    if x >= 18:
                        px(img, x, y, col("red", 1) if x == 19 else col("maple", 2))
                    elif x == 17:
                        px(img, x, y, col("red", 2))
                    elif x <= 8 and y <= 19:
                        px(img, x, y, col("red", 4))
                    elif y >= 22 or x >= 15:
                        px(img, x, y, col("red", 2) if y >= 23 else col("red", 3))
                    else:
                        px(img, x, y, col("red", 3))

    # Carved wooden plank seams & wood grain on the red wooden mitten
    for y in range(4, 24):
        if y < 9:
            px(img, 10, y, col("red", 4))
            px(img, 14, y, col("red", 3))
        else:
            px(img, 10, y, col("maple", 2))
            px(img, 11, y, col("red", 4) if y < 20 else col("red", 3))
            px(img, 14, y, col("maple", 2))
            px(img, 15, y, col("red", 4) if y < 17 else col("red", 3))
    # Small wooden dowel/nail details & grain ticks
    px(img, 8, 13, col("red", 2))
    px(img, 8, 14, col("red", 2))
    px(img, 12, 17, col("red", 2))
    px(img, 12, 18, col("red", 2))
    px(img, 7, 21, col("maple", 2))
    px(img, 16, 21, col("maple", 2))

    # 4. Thumb jutting sideways (right side, x=19..28, y=12..22) with clear 3/4 top plane
    hline(img, 23, 26, 12, col("red", 0))

    # y=13: top plane of thumb
    px(img, 21, 13, col("red", 0))
    px(img, 22, 13, col("red", 0))
    hline(img, 23, 25, 13, col("red", 5))
    px(img, 26, 13, col("red", 4))
    px(img, 27, 13, col("red", 0))

    # y=14: crouch crease + broad lit top plane of thumb
    px(img, 20, 14, col("red", 0))
    px(img, 21, 14, col("red", 4))
    hline(img, 22, 26, 14, col("red", 5))
    px(img, 27, 14, col("red", 4))
    px(img, 28, 14, col("red", 0))

    # y=15: front-top bevel of thumb
    px(img, 19, 15, col("red", 0))
    px(img, 20, 15, col("red", 2))
    hline(img, 21, 25, 15, col("red", 5))
    hline(img, 26, 27, 15, col("red", 4))
    px(img, 28, 15, col("red", 0))

    # y=16..18: front face of wooden thumb
    px(img, 19, 16, col("red", 1))
    hline(img, 20, 25, 16, col("red", 3))
    hline(img, 26, 27, 16, col("red", 2))
    px(img, 28, 16, col("red", 0))

    px(img, 19, 17, col("red", 1))
    hline(img, 20, 24, 17, col("red", 3))
    hline(img, 25, 27, 17, col("red", 2))
    px(img, 28, 17, col("red", 0))

    px(img, 19, 18, col("red", 1))
    hline(img, 20, 23, 18, col("red", 3))
    hline(img, 24, 26, 18, col("red", 2))
    px(img, 27, 18, col("red", 0))

    # Wood seam across thumb
    px(img, 24, 14, col("red", 4))
    px(img, 24, 16, col("maple", 2))
    px(img, 24, 17, col("maple", 2))

    # y=19..22: shaded underside of thumb joining mitten side
    px(img, 19, 19, col("red", 1))
    hline(img, 20, 22, 19, col("red", 2))
    hline(img, 23, 25, 19, col("red", 1))
    px(img, 26, 19, col("red", 0))

    hline(img, 19, 21, 20, col("red", 2))
    hline(img, 22, 24, 20, col("red", 1))
    px(img, 25, 20, col("red", 0))

    hline(img, 19, 22, 21, col("red", 1))
    hline(img, 23, 24, 21, col("red", 0))

    hline(img, 20, 22, 22, col("red", 0))

    # 5. Thick White Cuff wrapping wrist (x=4..21, y=23..35)
    # Back wrap ears at y=23
    px(img, 4, 23, col("white", 0))
    px(img, 5, 23, col("white", 5))
    px(img, 20, 23, col("white", 3))
    px(img, 21, 23, col("white", 0))

    # y=24..25: 3/4 protruding top collar plane of the white cuff around the red mitten base
    px(img, 4, 24, col("white", 0))
    px(img, 5, 24, col("white", 6))
    hline(img, 6, 17, 24, col("red", 0))  # crisp contact seam where red wood enters white cuff
    hline(img, 18, 19, 24, col("red", 0))
    px(img, 20, 24, col("white", 3))
    px(img, 21, 24, col("white", 0))

    px(img, 4, 25, col("white", 0))
    hline(img, 5, 15, 25, col("white", 6))
    hline(img, 16, 18, 25, col("white", 5))
    hline(img, 19, 20, 25, col("white", 3))
    px(img, 21, 25, col("white", 0))

    # y=26: front-top ridge of thick white cuff
    px(img, 4, 26, col("white", 0))
    hline(img, 5, 16, 26, col("white", 6))
    px(img, 17, 26, col("white", 4))
    hline(img, 18, 19, 26, col("white", 3))
    px(img, 20, 26, col("white", 2))
    px(img, 21, 26, col("white", 0))

    # y=27..34: thick white cuff front face (x=5..17) & shaded 3D right side (x=18..20)
    for y in range(27, 35):
        px(img, 4, y, col("white", 0))
        px(img, 21, y, col("white", 0))
        for x in range(5, 21):
            if x >= 19:
                c = col("white", 1) if (x == 20 or y >= 33) else col("white", 2)
            elif x == 18:
                c = col("white", 2)
            elif x == 17:
                c = col("white", 3) if y < 33 else col("white", 2)
            elif y == 34:
                c = col("white", 2) if x >= 14 else col("white", 3)
            elif x <= 6:
                c = col("white", 5) if y < 33 else col("white", 4)
            elif y <= 28:
                c = col("white", 5)
            else:
                c = col("white", 4)
            px(img, x, y, c)

    # Subtle painted wood seam grooves on cuff
    for y in (27, 32, 33):
        px(img, 11, y, col("white", 3))

    # Cuff bottom outline (y=35) with rounded corners
    px(img, 4, 34, col("white", 0))
    px(img, 5, 34, col("white", 0))
    px(img, 20, 34, col("white", 0))
    px(img, 21, 34, col("white", 0))
    hline(img, 5, 20, 35, col("white", 0))

    # 6. Dark mail slot cut horizontally across the thick white cuff (x=7..16, y=28..31)
    hline(img, 7, 16, 28, col("white", 0))      # top overhang lip
    px(img, 7, 29, col("ink", 2))
    hline(img, 8, 15, 29, col("ink", 0))         # deep dark slot interior
    px(img, 16, 29, col("ink", 2))

    px(img, 7, 30, col("ink", 2))
    hline(img, 8, 15, 30, col("ink", 1))         # slot lower interior
    px(img, 16, 30, col("ink", 2))

    hline(img, 7, 14, 31, col("white", 6))       # bright top-lit lower bevel of cut slot
    hline(img, 15, 16, 31, col("white", 5))

    return img


def draw_upended_sled_shelf() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Opaque contact shadow under the flat sled tail
    hline(img, 4, 27, 44, col("pavement", 1))
    hline(img, 3, 28, 45, col("pavement", 1))
    hline(img, 4, 27, 45, col("pavement", 0))
    hline(img, 4, 27, 46, col("pavement", 0))
    hline(img, 6, 25, 46, col("asphalt", 0))

    # 2. Recessed horizontal blue cross-battens behind vertical sled deck slats
    for by in (11, 12, 24, 25, 37, 38):
        hline(img, 8, 23, by, col("blue", 1))
        px(img, 12, by, col("blue", 0))
        px(img, 19, by, col("blue", 0))

    # 3. Three vertical blue wooden sled deck slats against the wall (y=7..42)
    # Left slat: x=9..11, Center wide slat: x=13..18, Right slat: x=20..22
    for y in range(8, 43):
        # Left slat (starts at y=9 for tapered nose)
        if y >= 9:
            px(img, 8, y, col("blue", 0))
            px(img, 9, y, col("blue", 4) if y < 28 else col("blue", 3))
            px(img, 10, y, col("blue", 3))
            px(img, 11, y, col("blue", 2))
            px(img, 12, y, col("navy", 0))  # slat gap

        # Center slat (starts at y=7)
        px(img, 13, y, col("blue", 4))
        px(img, 14, y, col("blue", 4) if y < 25 else col("blue", 3))
        px(img, 15, y, col("blue", 3))
        px(img, 16, y, col("blue", 3))
        px(img, 17, y, col("blue", 2))
        px(img, 18, y, col("blue", 2))

        # Right slat (starts at y=9)
        if y >= 9:
            px(img, 19, y, col("navy", 0))  # slat gap
            px(img, 20, y, col("blue", 3))
            px(img, 21, y, col("blue", 2))
            px(img, 22, y, col("blue", 1))
            px(img, 23, y, col("blue", 0))

    # Tapered sled nose cap & top steering crossbar (y=5..9, x=8..23) with visible 3/4 top plane
    hline(img, 11, 20, 5, col("blue", 0))
    px(img, 9, 6, col("blue", 0))
    px(img, 10, 6, col("blue", 0))
    hline(img, 11, 17, 6, col("blue", 5))  # bright top plane of sled nose bar
    hline(img, 18, 20, 6, col("blue", 4))
    px(img, 21, 6, col("blue", 0))
    px(img, 22, 6, col("blue", 0))

    px(img, 8, 7, col("blue", 0))
    hline(img, 9, 16, 7, col("blue", 5))
    hline(img, 17, 21, 7, col("blue", 4))
    px(img, 22, 7, col("blue", 3))
    px(img, 23, 7, col("blue", 0))

    px(img, 8, 8, col("blue", 0))
    hline(img, 9, 17, 8, col("blue", 3))   # front thickness of nose bar
    hline(img, 18, 22, 8, col("blue", 2))
    px(img, 23, 8, col("blue", 0))

    hline(img, 9, 22, 9, col("blue", 1))    # shadow under nose bar

    # Subtle wood grain details on center blue slat
    vline(img, 15, 11, 13, col("blue", 2))
    vline(img, 16, 25, 26, col("blue", 2))
    vline(img, 14, 38, 40, col("blue", 2))

    # 4. Two Cream Shelves fitted snugly between the side rails (x=7..24)
    def draw_cream_shelf(y_top: int) -> None:
        # Back contact outline against blue slats
        hline(img, 8, 23, y_top, col("cream", 0))
        # 5px deep 3/4 top plane (y_top+1 .. y_top+5)
        for dy in range(1, 6):
            y = y_top + dy
            for x in range(7, 25):
                if dy == 1:
                    c = col("cream", 4) if x < 20 else col("cream", 3)
                elif dy == 5:
                    # Front-top highlight bevel
                    c = col("cream", 6) if x < 19 else col("cream", 5)
                else:
                    if x >= 22:
                        c = col("cream", 3)  # soft rail shadow on right end of shelf
                    elif x >= 19:
                        c = col("cream", 4)
                    else:
                        c = col("cream", 5)
                px(img, x, y, c)
        # Subtle cream wood grain highlight on top plane
        hline(img, 9, 14, y_top + 3, col("cream", 6))
        hline(img, 16, 20, y_top + 2, col("cream", 4))

        # 2px tall front face of shelf (y_top+6 .. y_top+7)
        for x in range(7, 25):
            px(img, x, y_top + 6, col("cream", 3) if x < 19 else col("cream", 2))
            px(img, x, y_top + 7, col("cream", 2) if x < 18 else col("cream", 1))

        # Bottom outline of shelf (y_top+8)
        hline(img, 7, 24, y_top + 8, col("cream", 0))

        # Cast shadow & wooden corner cleats under shelf (y_top+9 .. y_top+10)
        hline(img, 8, 23, y_top + 9, col("blue", 0))
        for sx in (9, 10, 11, 13, 14, 15, 16, 17, 18, 20, 21, 22):
            px(img, sx, y_top + 10, col("blue", 1))
        # Small cream support brackets under left & right corners
        px(img, 8, y_top + 9, col("cream", 1))
        px(img, 9, y_top + 9, col("cream", 0))
        px(img, 8, y_top + 10, col("cream", 0))
        px(img, 23, y_top + 9, col("cream", 1))
        px(img, 22, y_top + 9, col("cream", 0))
        px(img, 23, y_top + 10, col("cream", 0))

    draw_cream_shelf(14)  # Upper cream shelf: y=14..22
    draw_cream_shelf(27)  # Lower cream shelf: y=27..35

    # 5. Flat tail base resting on floor (x=5..26, y=41..45) with visible 3/4 top ledge
    hline(img, 7, 24, 41, col("blue", 0))
    hline(img, 7, 17, 42, col("blue", 5))  # top plane of tail crossbeam
    hline(img, 18, 24, 42, col("blue", 4))
    hline(img, 7, 18, 43, col("blue", 3))  # front face of tail crossbeam
    hline(img, 19, 24, 43, col("blue", 2))
    hline(img, 7, 17, 44, col("blue", 2))
    hline(img, 18, 24, 44, col("blue", 1))
    hline(img, 5, 26, 45, col("blue", 0))

    # 6. Upright blue side rails & steel-shod runners (x=5..8 left, x=23..26 right, y=10..44)
    for y in range(10, 45):
        # Left rail + steel runner strip
        px(img, 5, y, col("steel", 0) if y % 6 != 0 else col("blue", 0))
        px(img, 6, y, col("steel", 5) if y < 28 else col("steel", 4))
        px(img, 7, y, col("blue", 4) if y < 34 else col("blue", 3))
        if y not in range(15, 23) and y not in range(28, 36) and y < 41:
            px(img, 8, y, col("blue", 2))
        else:
            px(img, 8, y, col("blue", 0) if y in (14, 22, 27, 35, 41) else px_or_keep(img, 8, y))

        # Right rail + steel runner strip
        if y not in range(15, 23) and y not in range(28, 36) and y < 41:
            px(img, 23, y, col("blue", 3))
        px(img, 24, y, col("blue", 3) if y < 30 else col("blue", 2))
        px(img, 25, y, col("steel", 4) if y < 28 else col("steel", 3))
        px(img, 26, y, col("steel", 0) if y % 6 != 0 else col("blue", 0))

    # Clean rail-to-shelf side join seams at x=7 and x=24
    for sy in list(range(15, 23)) + list(range(28, 36)):
        px(img, 7, sy, col("blue", 4))
        px(img, 8, sy, col("cream", 0) if sy in (14, 22, 27, 35) else col("cream", 3))
        px(img, 24, sy, col("blue", 2))

    # Steel runner heel caps on flat tail (y=42..44)
    for y in (42, 43, 44):
        px(img, 5, y, col("steel", 0))
        px(img, 6, y, col("steel", 4) if y == 42 else col("steel", 3))
        px(img, 25, y, col("steel", 3) if y == 42 else col("steel", 2))
        px(img, 26, y, col("steel", 0))

    # 7. Curled Runner Tips at the top (y=2..10) with 3/4 top arches & open scroll loops
    # Left curled runner tip (x=2..8, y=2..10)
    hline(img, 4, 7, 2, col("steel", 0))
    px(img, 3, 3, col("steel", 0))
    px(img, 4, 3, col("steel", 6))  # bright 3/4 top surface of curled runner arch
    px(img, 5, 3, col("steel", 6))
    px(img, 6, 3, col("blue", 5))
    px(img, 7, 3, col("blue", 4))
    px(img, 8, 3, col("blue", 0))

    px(img, 2, 4, col("steel", 0))
    px(img, 3, 4, col("steel", 6))
    px(img, 4, 4, col("steel", 5))
    px(img, 5, 4, col("blue", 4))
    px(img, 6, 4, col("blue", 4))
    px(img, 7, 4, col("blue", 3))
    px(img, 8, 4, col("blue", 0))

    px(img, 2, 5, col("steel", 0))
    px(img, 3, 5, col("steel", 5))
    hline(img, 4, 6, 5, col("blue", 0))
    px(img, 7, 5, col("blue", 4))
    px(img, 8, 5, col("blue", 0))

    for y in (6, 7):
        px(img, 2, y, col("steel", 0))
        px(img, 3, y, col("steel", 5) if y == 6 else col("steel", 4))
        px(img, 4, y, col("steel", 0))
        px(img, 5, y, (0, 0, 0, 0))  # open daylight window inside curl
        px(img, 6, y, col("blue", 0))
        px(img, 7, y, col("blue", 4))
        if y == 6:
            px(img, 8, y, col("blue", 0))

    px(img, 2, 8, col("steel", 0))
    px(img, 3, 8, col("steel", 4))
    px(img, 4, 8, col("steel", 0))
    px(img, 5, 8, col("steel", 0))   # top outline of inward-curled tip
    px(img, 6, 8, col("blue", 0))
    px(img, 7, 8, col("blue", 4))

    px(img, 2, 9, col("steel", 0))
    px(img, 3, 9, col("steel", 4))
    px(img, 4, 9, col("blue", 3))
    px(img, 5, 9, col("steel", 5))   # bright inward curl tip
    px(img, 6, 9, col("blue", 0))
    px(img, 7, 9, col("blue", 4))

    hline(img, 3, 5, 10, col("steel", 0))

    # Right curled runner tip (x=23..29, y=2..10)
    hline(img, 24, 27, 2, col("steel", 0))
    px(img, 23, 3, col("blue", 0))
    px(img, 24, 3, col("blue", 5))
    px(img, 25, 3, col("blue", 5))
    px(img, 26, 3, col("steel", 6))  # 3/4 top surface of right curled runner arch
    px(img, 27, 3, col("steel", 5))
    px(img, 28, 3, col("steel", 0))

    px(img, 23, 4, col("blue", 0))
    px(img, 24, 4, col("blue", 4))
    px(img, 25, 4, col("blue", 4))
    px(img, 26, 4, col("blue", 3))
    px(img, 27, 4, col("steel", 5))
    px(img, 28, 4, col("steel", 4))
    px(img, 29, 4, col("steel", 0))

    px(img, 23, 5, col("blue", 0))
    px(img, 24, 5, col("blue", 3))
    hline(img, 25, 27, 5, col("blue", 0))
    px(img, 28, 5, col("steel", 4))
    px(img, 29, 5, col("steel", 0))

    for y in (6, 7):
        if y == 6:
            px(img, 23, y, col("blue", 0))
        px(img, 24, y, col("blue", 3))
        px(img, 25, y, col("blue", 0))
        px(img, 26, y, (0, 0, 0, 0))  # open daylight window inside curl
        px(img, 27, y, col("steel", 0))
        px(img, 28, y, col("steel", 4) if y == 6 else col("steel", 3))
        px(img, 29, y, col("steel", 0))

    px(img, 24, 8, col("blue", 3))
    px(img, 25, 8, col("blue", 0))
    px(img, 26, 8, col("steel", 0))   # top outline of inward-curled tip
    px(img, 27, 8, col("steel", 0))
    px(img, 28, 8, col("steel", 3))
    px(img, 29, 8, col("steel", 0))

    px(img, 24, 9, col("blue", 3))
    px(img, 25, 9, col("blue", 0))
    px(img, 26, 9, col("steel", 5))   # inward curl tip
    px(img, 27, 9, col("blue", 2))
    px(img, 28, 9, col("steel", 3))
    px(img, 29, 9, col("steel", 0))

    hline(img, 26, 28, 10, col("steel", 0))

    return img


def px_or_keep(img: Image.Image, x: int, y: int) -> tuple[int, int, int, int]:
    return img.getpixel((x, y))


def draw_ice_cream_cone_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the square frozen plinth
    hline(img, 5, 26, 44, col("pavement", 1))
    hline(img, 4, 27, 45, col("pavement", 1))
    hline(img, 5, 26, 45, col("pavement", 0))
    hline(img, 5, 26, 46, col("pavement", 0))
    hline(img, 7, 24, 46, col("asphalt", 0))

    # 2. Square Frozen Plinth in strict 3/4 top-down view (x=5..26, y=32..45)
    # Top plane (x=6..25, y=32..38 — 7px tall horizontal frozen square top)
    hline(img, 7, 24, 32, col("glass", 0))
    for y in range(33, 38):
        px(img, 6, y, col("glass", 0))
        px(img, 25, y, col("glass", 0))
        for x in range(7, 25):
            if x + (y - 33) * 2 <= 18:
                c = col("glass", 6)
            elif x <= 21:
                c = col("glass", 5)
            else:
                c = col("glass", 4)
            px(img, x, y, c)

    # Frost highlights & chiseled cracks on plinth top plane
    hline(img, 8, 13, 33, col("coolwhite", 4))
    px(img, 8, 34, col("coolwhite", 5))
    px(img, 9, 34, col("coolwhite", 4))
    px(img, 21, 35, col("glass", 3))
    px(img, 22, 36, col("glass", 3))

    # Frozen ice collar / cast shadow in center of plinth top where cone point fuses (x=12..18, y=35..37)
    hline(img, 13, 17, 35, col("glass", 4))
    hline(img, 12, 18, 36, col("glass", 3))
    hline(img, 13, 17, 37, col("glass", 4))
    px(img, 12, 36, col("coolwhite", 4))

    # Specular front-top bevel edge of square plinth (y=38)
    px(img, 6, 38, col("glass", 0))
    hline(img, 7, 18, 38, col("coolwhite", 5))
    hline(img, 19, 24, 38, col("glass", 6))
    px(img, 25, 38, col("glass", 0))

    # Front vertical face of square plinth (x=6..25, y=39..43)
    for y in range(39, 44):
        px(img, 6, y, col("glass", 0))
        px(img, 25, y, col("glass", 0))
        px(img, 7, y, col("glass", 5))   # left lit pillar edge
        px(img, 24, y, col("glass", 1))  # right shaded pillar edge
        for x in range(8, 24):
            if y == 39:
                c = col("glass", 2)      # chiseled recess under top lip
            elif y == 43:
                c = col("glass", 5) if x < 17 else col("glass", 4)
            else:
                if x < 14:
                    c = col("glass", 4)
                elif x < 20:
                    c = col("glass", 3)
                else:
                    c = col("glass", 2)
                # Diagonal icy sheen reflection streaks
                d = x + y
                if d in (51, 52):
                    c = col("glass", 6)
                elif d == 55:
                    c = col("glass", 5)
            px(img, x, y, c)

    # Stepped frozen plinth foot (x=5..26, y=44..45)
    px(img, 5, 44, col("glass", 0))
    hline(img, 6, 15, 44, col("glass", 5))
    hline(img, 16, 21, 44, col("glass", 3))
    hline(img, 22, 25, 44, col("glass", 2))
    px(img, 26, 44, col("glass", 0))
    hline(img, 5, 26, 45, col("glass", 0))

    # 3. Sharply Tapered Crosshatched Ice Cone (y=21..36, centered at x=15)
    for y in range(21, 37):
        half_w = round(7.0 * (36 - y) / 15.0)
        x_left = 15 - half_w
        x_right = 15 + half_w
        if x_left == x_right:
            px(img, 15, y, col("glass", 0))
            continue

        px(img, x_left, y, col("glass", 0))
        px(img, x_right, y, col("glass", 0))

        span = max(1, x_right - x_left)
        for x in range(x_left + 1, x_right):
            u = (x - x_left) / span
            if u < 0.36:
                base = 5
            elif u < 0.68:
                base = 4
            else:
                base = 3

            if y <= 22:
                # Shadow directly under overhanging scoops
                shade = max(1, base - 2)
            else:
                # Carved waffle crosshatching in pale blue ice
                is_groove = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
                if is_groove:
                    shade = max(1, base - 2)
                elif (x + y) % 4 == 1:
                    shade = min(6, base + 1)
                else:
                    shade = base
            px(img, x, y, col("glass", shade))

    # 4. Two Offset Pale Blue Ice Scoops (y=2..22)
    def build_scoop_mask(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        lobes: list[tuple[float, float, float, float]],
    ) -> set[tuple[int, int]]:
        pts: set[tuple[int, int]] = set()
        for y in range(1, 26):
            for x in range(2, 30):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))
                else:
                    for lcx, lcy, lrx, lry in lobes:
                        ldx = (x - lcx) / lrx
                        ldy = (y - lcy) / lry
                        if ldx * ldx + ldy * ldy <= 1.0:
                            pts.add((x, y))
                            break
        return pts

    def shade_ice_scoop(x: int, y: int, cx: float, cy: float, rx: float, ry: float) -> tuple[int, int, int, int]:
        nx = max(-0.98, min(0.98, (x - cx) / rx))
        ny = max(-0.98, min(0.98, (y - cy) / ry))
        nz = math.sqrt(max(0.02, 1.0 - nx * nx - ny * ny))
        # Top-left 3/4 light source emphasizing top dome plane
        lx, ly, lz = -0.46, -0.62, 0.63
        ndotl = nx * lx + ny * ly + nz * lz

        # Slight planar facet modulation for chiseled ice look
        facet = (((x // 2) + (y // 2)) % 2) * 0.03
        val = ndotl + facet

        if val > 0.85:
            return col("coolwhite", 5)
        if val > 0.67:
            return col("glass", 6)
        if val > 0.42:
            return col("glass", 5)
        if val > 0.14:
            return col("glass", 4)
        if val > -0.14:
            return col("glass", 3)
        # Subtle internal ice refraction bounce on far lower-right rim
        if nx > 0.55 and ny > 0.45:
            return col("glass", 3)
        return col("glass", 2)

    # Lower Scoop A (offset left & lower, sitting across cone rim x=8..22)
    lobes_a = [
        (8.2, 19.6, 2.3, 1.8),
        (11.8, 20.3, 2.6, 1.8),
        (16.0, 20.3, 2.6, 1.8),
        (19.8, 19.6, 2.3, 1.8),
    ]
    mask_a = build_scoop_mask(13.3, 15.6, 7.6, 5.4, lobes_a)

    # Upper Scoop B (offset right & higher, overlapping upper-right of Scoop A)
    lobes_b = [
        (13.2, 12.8, 2.3, 1.7),
        (16.8, 13.5, 2.6, 1.8),
        (20.6, 13.5, 2.6, 1.8),
        (23.6, 12.6, 2.1, 1.7),
    ]
    mask_b = build_scoop_mask(18.3, 8.6, 7.1, 5.7, lobes_b)

    # Render Lower Scoop A
    for (x, y) in mask_a:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        if any(nb not in mask_a for nb in neighbors):
            px(img, x, y, col("glass", 0))
        else:
            c = shade_ice_scoop(x, y, 13.3, 15.6, 7.6, 5.4)
            # Cast shadow from Upper Scoop B onto Lower Scoop A
            if (x, y - 1) in mask_b or (x, y - 2) in mask_b or (x + 1, y - 1) in mask_b:
                c = col("glass", 2) if x > 14 else col("glass", 3)
            px(img, x, y, c)

    # Chiseled ice facet & specular glint on Lower Scoop A's top-left dome
    px(img, 9, 13, col("white", 6))
    px(img, 10, 13, col("coolwhite", 5))
    px(img, 9, 14, col("coolwhite", 5))
    px(img, 12, 18, col("glass", 5))
    px(img, 13, 18, col("glass", 5))

    # Render Upper Scoop B over Lower Scoop A
    for (x, y) in mask_b:
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        outside = [nb for nb in neighbors if nb not in mask_b]
        if outside:
            if any(nb not in mask_a for nb in outside):
                px(img, x, y, col("glass", 0))
            else:
                # Crisp dark-blue ice crease where Upper Scoop rests on Lower Scoop
                px(img, x, y, col("glass", 1) if x < 15 else col("glass", 0))
        else:
            px(img, x, y, shade_ice_scoop(x, y, 18.3, 8.6, 7.1, 5.7))

    # Specular star glint & chiseled crystal facet highlights on Upper Scoop B
    px(img, 15, 6, col("white", 6))
    px(img, 14, 6, col("coolwhite", 5))
    px(img, 16, 6, col("coolwhite", 5))
    px(img, 15, 5, col("coolwhite", 5))
    px(img, 15, 7, col("coolwhite", 5))
    px(img, 19, 11, col("glass", 5))
    px(img, 20, 11, col("glass", 5))
    px(img, 21, 10, col("glass", 5))

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-winter-mitten-mailbox": draw_mitten_mailbox(),
        "fa-winter-upended-sled-shelf": draw_upended_sled_shelf(),
        "fa-winter-ice-cream-cone-statue": draw_ice_cream_cone_statue(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 48), sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()