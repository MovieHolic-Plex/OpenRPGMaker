import math
import os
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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_slate_slab_xylophone() -> Image.Image:
    """48x16 px: Five blue-gray slate bars shorten from left to right across two
    copper rails, leaving wide dark gaps and a stepped front edge."""
    img = Image.new("RGBA", (48, 16), CLEAR)
    slate = PAL["tile"]
    copper = PAL["orange"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]

    # Five 5px-wide bars separated by four 4px-wide gaps; rails extend to x=1..46
    bars = [
        (4, 8, 13),   # Bar 1: x=4..8, y=0..13
        (13, 17, 12), # Bar 2: x=13..17, y=0..12
        (22, 26, 11), # Bar 3: x=22..26, y=0..11
        (31, 35, 10), # Bar 4: x=31..35, y=0..10
        (40, 44, 9),  # Bar 5: x=40..44, y=0..9
    ]

    def front_rail_y0(x: int) -> int:
        if x <= 12:
            return 10
        if x <= 21:
            return 9
        if x <= 30:
            return 8
        return 7

    # 1. Stepped contact shadow under legs, rails, and overhanging slate slabs
    for x in range(1, 47):
        fy = front_rail_y0(x)
        sy = fy + 4
        if 1 <= x <= 4:
            put(img, x, 14, kuro[0])
            put(img, x, 15, kuro[1])
        elif 44 <= x <= 46:
            put(img, x, 11, kuro[0])
            put(img, x, 12, kuro[1])
        else:
            put(img, x, min(15, sy), kuro[1])

    for bx0, bx1, y_bot in bars:
        for x in range(bx0, bx1 + 2):
            if y_bot + 1 < 16:
                put(img, x, y_bot + 1, kuro[0] if x <= bx1 else kuro[1])
            if y_bot + 2 < 16 and bx0 + 1 <= x <= bx1:
                put(img, x, y_bot + 2, kuro[1])

    # 2. Wide dark resonator gaps between the back rail and stepped front rail
    gaps = [(9, 12), (18, 21), (27, 30), (36, 39)]
    for gx0, gx1 in gaps:
        fy = front_rail_y0(gx0)
        for y in range(4, fy):
            for x in range(gx0, gx1 + 1):
                # Darker shadow cast just right of each bar and just below back rail
                if x == gx0 or y == 4:
                    put(img, x, y, kuro[0])
                elif x == gx1 and y == fy - 1:
                    put(img, x, y, kuro[1])
                else:
                    put(img, x, y, ink[0])

    # 3. Back copper rail (y=1..3, x=1..46)
    for x in range(1, 47):
        put(img, x, 1, copper[0])
        if x in (1, 46):
            put(img, x, 2, copper[0])
            put(img, x, 3, copper[0])
        else:
            # Top plane of back rail
            if x in (2, 11, 20, 29):
                put(img, x, 2, copper[5])
            elif x in (9, 18, 27, 36, 45):
                put(img, x, 2, copper[2])  # Cast shadow from adjacent slate bar
            elif x >= 38:
                put(img, x, 2, copper[3])
            else:
                put(img, x, 2, copper[4])
            # Front edge of back rail
            if x in (9, 18, 27, 36, 45):
                put(img, x, 3, copper[1])
            else:
                put(img, x, 3, copper[2])

    # 4. Left and right copper end-cheeks & squat frame feet
    # Left end-cheek (x=1..3, y=1..14)
    for y in range(2, 15):
        put(img, 1, y, copper[0])
        if y == 14:
            put(img, 2, y, copper[0])
            put(img, 3, y, copper[0])
        elif y in (2, 11):
            put(img, 2, y, copper[5])
            put(img, 3, y, copper[4])
        elif y < 10:
            put(img, 2, y, copper[3])
            put(img, 3, y, copper[1])
        else:
            put(img, 2, y, copper[3])
            put(img, 3, y, copper[2])

    # Right end-cheek (x=45..46, y=1..11)
    for y in range(2, 12):
        put(img, 46, y, copper[0])
        if y == 11:
            put(img, 45, y, copper[0])
        elif y in (2, 8):
            put(img, 45, y, copper[3])
        else:
            put(img, 45, y, copper[1] if y > 8 else copper[2])

    # 5. Stepped front copper rail (visible across gaps and frame ends)
    for x in range(2, 46):
        fy = front_rail_y0(x)
        put(img, x, fy, copper[0])
        if x in (9, 18, 27, 36, 45):
            put(img, x, fy + 1, copper[2])
            put(img, x, fy + 2, copper[1])
        elif x in (2, 11, 20):
            put(img, x, fy + 1, copper[5])
            put(img, x, fy + 2, copper[2])
        else:
            put(img, x, fy + 1, copper[4] if x < 35 else copper[3])
            put(img, x, fy + 2, copper[2])
        put(img, x, fy + 3, copper[0])

    # 6. Five shortening blue-gray slate bars with top planes, bevels, and thick front faces
    rng = random.Random(42)
    for idx, (x0, x1, y_bot) in enumerate(bars):
        # Outline in darkest slate shade
        for x in range(x0, x1 + 1):
            put(img, x, 0, slate[0])
            put(img, x, y_bot, slate[0])
        for y in range(0, y_bot + 1):
            put(img, x0, y, slate[0])
            put(img, x1, y, slate[0])

        y_bevel = y_bot - 4
        # Top plane: y = 1 .. y_bevel - 1
        for y in range(1, y_bevel):
            put(img, x0 + 1, y, slate[6] if y == 1 else slate[5])
            put(img, x0 + 2, y, slate[5] if y == 1 else slate[4])
            put(img, x0 + 3, y, slate[4] if y == 1 else slate[3])

        # Subtle natural slate cleavage texture on longer bars
        if y_bevel >= 6:
            ty = 3 + (idx % 2)
            if ty < y_bevel - 1:
                put(img, x0 + 2, ty, slate[3])
                put(img, x0 + 3, ty, slate[2])

        # Small copper mounting pins over the back and front rails
        put(img, x0 + 2, 2, copper[4])
        if y_bevel - 1 >= 4:
            put(img, x0 + 2, y_bevel - 1, copper[4])

        # Chiseled front-edge highlight bevel
        put(img, x0 + 1, y_bevel, slate[6])
        put(img, x0 + 2, y_bevel, slate[5] if rng.random() > 0.3 else slate[6])
        put(img, x0 + 3, y_bevel, slate[4])

        # 3px thick vertical slate front face showing material depth
        put(img, x0 + 1, y_bot - 3, slate[3])
        put(img, x0 + 2, y_bot - 3, slate[3])
        put(img, x0 + 3, y_bot - 3, slate[2])

        put(img, x0 + 1, y_bot - 2, slate[3])
        put(img, x0 + 2, y_bot - 2, slate[2])
        put(img, x0 + 3, y_bot - 2, slate[1])

        put(img, x0 + 1, y_bot - 1, slate[2])
        put(img, x0 + 2, y_bot - 1, slate[1])
        put(img, x0 + 3, y_bot - 1, slate[1])

    return img


def draw_miners_helmet_washstand() -> Image.Image:
    """32x32 px: An upturned copper miner's helmet holds blue water on a squat
    iron stand, with its brim forming the basin lip and its round lamp facing forward."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    copper = PAL["orange"]
    iron = PAL["steel"]
    water = PAL["blue"]
    brass = PAL["yellow"]
    glass = PAL["glass"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    kuro = PAL["kuro"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    for y in range(27, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 28.6) / 2.1
            d = dx * dx + dy * dy
            if d <= 0.52:
                put(img, x, y, kuro[0])
            elif d <= 1.0:
                put(img, x, y, kuro[1])

    # 2. Back legs and lower curved wrought-iron stretcher ring
    for bx in (8, 22):
        fill_rect(img, bx, 22, bx + 2, 26, iron[0])
        for y in range(23, 26):
            put(img, bx + 1, y, iron[1])

    for x in range(5, 27):
        dip = int(round(1.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 11.5) ** 2))))
        yc = 24 + dip
        put(img, x, yc - 1, iron[0])
        put(img, x, yc, iron[3] if x < 14 else (iron[2] if x < 21 else iron[1]))
        put(img, x, yc + 1, iron[0])

    # 3. Upturned copper helmet dome (bowl hanging inside the stand)
    cx = 15.5
    for y in range(11, 25):
        for x in range(5, 27):
            dx = (x - cx) / 10.6
            dy = (y - 11.2) / 13.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Check if boundary pixel of dome
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1)):
                    ndx = (nx - cx) / 10.6
                    ndy = (ny - 11.2) / 13.2
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, copper[0])
                else:
                    # 3/4 top-left spherical lighting on copper bowl
                    lx = (x - 10.0) / 11.0
                    ly = (y - 15.5) / 9.5
                    ld = math.sqrt(lx * lx + ly * ly)
                    if y <= 14 and x >= 18:
                        col = copper[1]
                    elif ld < 0.23:
                        col = copper[5]
                    elif ld < 0.48:
                        col = copper[4]
                    elif ld < 0.82:
                        col = copper[3]
                    elif ld < 1.15:
                        col = copper[2]
                    else:
                        col = copper[1]
                    put(img, x, y, col)

    # Subtle helmet rib seam & rivets on copper dome
    for y in range(15, 22):
        put(img, 9, y, copper[4] if y < 19 else copper[3])
        put(img, 22, y, copper[1])
    put(img, 8, 16, copper[5])
    put(img, 8, 19, copper[4])
    put(img, 23, 17, copper[2])

    # 4. Squat outer wrought-iron legs & rim clamps
    # Left leg + clamp (lit from top-left)
    fill_rect(img, 3, 13, 6, 27, iron[0])
    fill_rect(img, 2, 27, 6, 28, iron[0])
    for y in range(14, 27):
        put(img, 4, y, iron[3] if y < 22 else iron[2])
        put(img, 5, y, iron[2] if y < 22 else iron[1])
    put(img, 3, 27, iron[3])
    put(img, 4, 27, iron[2])
    put(img, 5, 27, iron[1])

    # Right leg + clamp (shaded darker on right)
    fill_rect(img, 25, 13, 28, 27, iron[0])
    fill_rect(img, 25, 27, 29, 28, iron[0])
    for y in range(14, 27):
        put(img, 26, y, iron[2] if y < 20 else iron[1])
        put(img, 27, y, iron[1])
    put(img, 26, 27, iron[2])
    put(img, 27, 27, iron[1])
    put(img, 28, 27, iron[1])

    # 5. Upturned helmet brim forming the wide oval basin lip (y=2..14, x=3..28)
    def in_outer_brim(px: int, py: int) -> bool:
        dx = (px - 15.5) / 12.6
        # Slight front visor peak around x=11..20 on front lip
        visor = 0.45 if (py > 8 and abs(px - 15.5) < 5.5) else 0.0
        dy = (py - 7.6) / (5.6 + visor)
        return dx * dx + dy * dy <= 1.0

    # 1px thick front vertical edge of copper brim
    for y in range(8, 15):
        for x in range(3, 29):
            if in_outer_brim(x, y - 1) and not in_outer_brim(x, y):
                put(img, x, y, copper[0])
                # Shadow directly under front brim lip onto the dome
                if 7 <= x <= 24 and y + 1 <= 16:
                    put(img, x, y + 1, copper[1] if x < 17 else copper[0])

    # Flat/curved top plane of copper brim
    for y in range(2, 15):
        for x in range(3, 29):
            if in_outer_brim(x, y):
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not in_outer_brim(nx, ny):
                        edge = True
                        break
                if edge:
                    # Front lip rim shows copper thickness above the dark bottom edge
                    if y >= 9 and in_outer_brim(x, y - 1) and not in_outer_brim(x, y + 1):
                        put(img, x, y, copper[3] if x < 17 else copper[2])
                    else:
                        put(img, x, y, copper[0])
                else:
                    if x < 12 and (y <= 5 or y >= 11):
                        put(img, x, y, copper[5])
                    elif x < 18:
                        put(img, x, y, copper[4])
                    elif x < 24:
                        put(img, x, y, copper[3])
                    else:
                        put(img, x, y, copper[2])

    # Iron stand upper gripping claws overlapping outer left/right edges of brim
    fill_rect(img, 2, 9, 5, 13, iron[0])
    put(img, 3, 10, iron[5])
    put(img, 4, 10, iron[4])
    put(img, 3, 11, iron[3])
    put(img, 4, 11, iron[2])
    put(img, 3, 12, iron[2])
    put(img, 4, 12, iron[1])

    fill_rect(img, 26, 9, 29, 13, iron[0])
    put(img, 27, 10, iron[3])
    put(img, 28, 10, iron[2])
    put(img, 27, 11, iron[2])
    put(img, 28, 11, iron[1])
    put(img, 27, 12, iron[1])
    put(img, 28, 12, iron[1])

    # 6. Inner helmet wall and blue water basin (x=6..25, y=4..11)
    def in_inner_basin(px: int, py: int) -> bool:
        dx = (px - 15.5) / 9.7
        dy = (py - 7.6) / 3.7
        return dx * dx + dy * dy <= 1.0

    for y in range(4, 12):
        for x in range(6, 26):
            if in_inner_basin(x, y):
                top_wall = not in_inner_basin(x, y - 1)
                bot_wall = not in_inner_basin(x, y + 1)
                side_wall = not in_inner_basin(x - 1, y) or not in_inner_basin(x + 1, y)
                if top_wall:
                    # Inner copper helmet wall peeking above waterline at back
                    put(img, x, y, copper[1] if x < 16 else copper[2])
                elif bot_wall or side_wall:
                    put(img, x, y, water[0] if x < 12 or y == 5 else water[1])
                else:
                    # Rich blue water pool shaded for depth
                    if y == 5:
                        put(img, x, y, water[1] if x < 16 else water[2])
                    elif y <= 7:
                        put(img, x, y, water[3] if x < 20 else water[2])
                    elif y <= 9:
                        put(img, x, y, water[4] if x < 19 else water[3])
                    else:
                        put(img, x, y, water[3] if x < 17 else water[2])

    # Crisp blue water surface ripples and specular glints
    for rx in range(9, 16):
        put(img, rx, 7, water[5])
    put(img, 10, 7, white[5])
    put(img, 11, 7, glass[6])
    for rx in range(13, 20):
        put(img, rx, 9, water[5])
    put(img, 15, 9, glass[6])
    put(img, 19, 6, water[4])

    # 7. Round miner's lamp mounted on front brow facing forward (x=12..19, y=15..22)
    # Cast shadow on copper dome to bottom-right of protruding lamp housing
    for sy in range(17, 22):
        put(img, 20, sy, copper[0])
    for sx in range(14, 20):
        put(img, sx, 23, copper[0])
    put(img, 19, 22, copper[0])

    # Top brass mounting lug joining lamp to helmet visor lip
    put(img, 15, 14, brass[2])
    put(img, 16, 14, brass[1])

    # 8x8 circular housing & brass bezel
    lamp_spans = {
        15: (14, 17),
        16: (13, 18),
        17: (12, 19),
        18: (12, 19),
        19: (12, 19),
        20: (12, 19),
        21: (13, 18),
        22: (14, 17),
    }
    for y, (lx0, lx1) in lamp_spans.items():
        for x in range(lx0, lx1 + 1):
            if y in (15, 22) or x in (lx0, lx1):
                put(img, x, y, iron[0])
            else:
                # Brass bezel ring
                if x + y <= 31:
                    put(img, x, y, brass[5] if (x == 14 and y == 16) else brass[4])
                elif x + y <= 34:
                    put(img, x, y, brass[3])
                elif x + y <= 36:
                    put(img, x, y, brass[2])
                else:
                    put(img, x, y, brass[1])

    # 4x4 convex glass reflector lens inside bezel (x=14..17, y=17..20)
    lens_pixels = [
        [white[6], glass[6], glass[4], glass[2]],
        [glass[6], cwhite[5], glass[5], glass[2]],
        [glass[4], glass[5], glass[3], glass[1]],
        [glass[2], glass[3], glass[2], glass[1]],
    ]
    for dy in range(4):
        for dx in range(4):
            put(img, 14 + dx, 17 + dy, lens_pixels[dy][dx])

    return img


def draw_stoneware_accordion_flask() -> Image.Image:
    """32x32 px: A squat ochre stoneware flask has three broad accordion folds
    around its body, a flat lead-gray stopper and a rectangular handle projecting to one side."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    ochre = PAL["yellow"]
    burnt = PAL["floorwood"]
    lead = PAL["steel"]
    kuro = PAL["kuro"]

    cx = 12.0

    # 1. Opaque ground contact shadow under squat flask base
    for y in range(27, 31):
        for x in range(2, 24):
            dx = (x - 12.5) / 10.5
            dy = (y - 28.6) / 2.0
            d = dx * dx + dy * dy
            if d <= 0.55:
                put(img, x, y, kuro[0])
            elif d <= 1.0:
                put(img, x, y, kuro[1])

    # 2. Rectangular handle projecting to the right side (x=21..30, y=11..24)
    # Drawn with 3/4 top-down visible upper planes and crisp transparent rectangular cut-out
    # Upper horizontal bar (y=11..15)
    fill_rect(img, 21, 11, 30, 15, ochre[0])
    for x in range(21, 30):
        put(img, x, 12, ochre[4] if x < 27 else ochre[3])  # Top plane
        put(img, x, 13, ochre[3] if x < 28 else ochre[2])  # Bevel
        put(img, x, 14, ochre[2] if x < 27 else ochre[1])  # Front face

    # Lower horizontal bar (y=21..24)
    fill_rect(img, 21, 21, 30, 24, ochre[0])
    for x in range(21, 30):
        put(img, x, 22, ochre[3] if x < 27 else ochre[2])  # Visible 3/4 top ledge inside loop
        put(img, x, 23, ochre[1] if x < 28 else burnt[2])  # Shaded front face

    # Outer vertical bar (x=27..30, y=11..24)
    for y in range(12, 24):
        put(img, 27, y, ochre[0])
        put(img, 28, y, ochre[3] if y <= 13 else ochre[2])
        put(img, 29, y, ochre[2] if y <= 13 else (ochre[1] if y < 22 else burnt[2]))
        put(img, 30, y, ochre[0])
    # Re-open continuous interior stoneware corner joins at top-right and bottom-right
    put(img, 27, 12, ochre[3])
    put(img, 27, 13, ochre[2])
    put(img, 27, 14, ochre[1])
    put(img, 27, 22, ochre[2])
    put(img, 27, 23, ochre[1])

    # Ensure rectangular handle cut-out hole (x=24..26, y=16..20) is strictly transparent
    fill_rect(img, 24, 16, 26, 20, CLEAR)

    # 3. Squat ochre stoneware body with three broad 3D accordion folds (x=1..23, y=5..28)
    # Define outer horizontal half-width profile with 3 distinct broad bulges and 2 deep valleys
    def half_width_at_ylocal(yl: float) -> float:
        if yl < 7.0 or yl > 26.2:
            return -1.0
        if yl < 9.5:
            # Upper shoulder curve
            t = (9.5 - yl) / 2.5
            return 10.8 * math.sqrt(max(0.0, 1.0 - t * t))
        if yl <= 13.4:
            # Accordion Fold 1 broad bulge
            t = (yl - 11.4) / 2.2
            return 11.2 - 1.6 * min(1.0, t * t)
        if yl <= 15.2:
            # Valley 1 deep pinch
            t = abs(yl - 14.3) / 0.9
            return 9.1 + 0.5 * t
        if yl <= 19.2:
            # Accordion Fold 2 broad bulge
            t = (yl - 17.2) / 2.0
            return 11.2 - 1.6 * min(1.0, t * t)
        if yl <= 21.0:
            # Valley 2 deep pinch
            t = abs(yl - 20.1) / 0.9
            return 9.1 + 0.5 * t
        if yl <= 24.8:
            # Accordion Fold 3 broad bulge
            t = (yl - 22.8) / 2.0
            return 11.2 - 1.7 * min(1.0, t * t)
        # Tucked stoneware base foot (24.8 .. 26.2)
        t = (yl - 24.8) / 1.4
        return 8.3 * math.sqrt(max(0.0, 1.0 - t * t))

    def in_flask_body(px: int, py: int) -> bool:
        dx = abs(px - cx)
        if dx > 11.3:
            return False
        # Top shoulder back ellipse arc (y=5..10)
        if py <= 10:
            edx = (px - cx) / 10.6
            edy = (py - 9.4) / 4.2
            if edx * edx + edy * edy <= 1.0:
                return True
        # Front 3/4 elliptical downward dip across cylinder
        dip = 2.5 * math.sqrt(max(0.0, 1.0 - (dx / 11.5) ** 2))
        yl = py - dip
        hw = half_width_at_ylocal(yl)
        return hw >= 0.0 and dx <= hw

    for y in range(5, 30):
        for x in range(1, 24):
            if not in_flask_body(x, y):
                continue

            # Dark stoneware outline on exterior edges (except where handle merges cleanly)
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not in_flask_body(nx, ny):
                    is_edge = True
                    break
            if is_edge:
                if x >= 21 and (12 <= y <= 14 or 22 <= y <= 23):
                    put(img, x, y, ochre[2] if y in (12, 13, 22) else ochre[1])
                else:
                    put(img, x, y, ochre[0])
                continue

            # Horizontal lighting gradient from left (lit) to right (shaded)
            nx_norm = (x - cx) / 11.0  # -1.0 left .. +1.0 right
            dip = 2.5 * math.sqrt(max(0.0, 1.0 - (abs(x - cx) / 11.5) ** 2))
            yl = y - dip

            # Check if on the 3/4 top shoulder plane (ellipse centered at (12, 9.2))
            sh_d = ((x - cx) / 9.8) ** 2 + ((y - 9.2) / 3.7) ** 2
            if sh_d <= 1.0 and yl < 11.4:
                if nx_norm < -0.25 and y <= 10:
                    col = ochre[5] if (-0.65 < nx_norm < -0.3 and 7 <= y <= 9) else ochre[4]
                elif nx_norm < 0.35:
                    col = ochre[4] if y <= 9 else ochre[3]
                elif nx_norm < 0.72:
                    col = ochre[3]
                else:
                    col = ochre[2]
                put(img, x, y, col)
                continue

            # Shade the three broad accordion folds (Fold 1, Fold 2, Fold 3) and two deep creases
            if 13.8 <= yl <= 14.8 or 19.6 <= yl <= 20.6:
                # Deep pinched accordion valley crease
                col = ochre[0] if nx_norm > 0.25 else burnt[1]
            else:
                # Determine local vertical phase within whichever fold we are on
                if yl < 13.8:
                    phase = (yl - 10.6) / 3.2  # Fold 1 front face: 0 top .. 1 bottom
                elif yl < 19.6:
                    phase = (yl - 14.8) / 4.8  # Fold 2: 0 top shelf .. 1 bottom slope
                elif yl <= 24.8:
                    phase = (yl - 20.6) / 4.2  # Fold 3: 0 top shelf .. 1 bottom slope
                else:
                    phase = 1.0  # Tucked base foot

                if phase < 0.34:
                    # Upward-facing top shelf of accordion fold catching top-left light
                    if -0.62 <= nx_norm <= -0.22:
                        col = ochre[5]
                    elif nx_norm < 0.25:
                        col = ochre[4]
                    elif nx_norm < 0.68:
                        col = ochre[3]
                    else:
                        col = ochre[2]
                elif phase < 0.68:
                    # Broad outward-bulging apex of accordion fold
                    if nx_norm < -0.2:
                        col = ochre[4] if nx_norm > -0.65 else ochre[3]
                    elif nx_norm < 0.35:
                        col = ochre[3]
                    elif nx_norm < 0.72:
                        col = ochre[2]
                    else:
                        col = ochre[1]
                else:
                    # Downward-angled underslope tucking into the crease/base
                    if nx_norm < -0.15:
                        col = ochre[2] if phase < 0.85 else ochre[1]
                    elif nx_norm < 0.45:
                        col = ochre[1]
                    else:
                        col = burnt[2] if nx_norm < 0.78 else burnt[1]

            put(img, x, y, col)

    # 4. Raised stoneware neck collar & cast shadow under stopper (cx=12, y=6..10)
    for y in range(7, 11):
        for x in range(6, 19):
            dx = (x - cx) / 6.2
            dy = (y - 8.2) / 2.3
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, burnt[2] if x >= 13 else ochre[2])

    # 5. Flat lead-gray disc stopper seated on top (x=6..18, y=3..8)
    def in_stopper_top(px: int, py: int) -> bool:
        dx = (px - cx) / 6.1
        dy = (py - 5.0) / 2.2
        return dx * dx + dy * dy <= 1.0

    # 2px thick vertical front rim of flat lead-gray disc
    for y in range(5, 9):
        for x in range(6, 19):
            if in_stopper_top(x, y - 2) or in_stopper_top(x, y - 1):
                if not in_stopper_top(x, y):
                    if not in_stopper_top(x, y - 1):
                        put(img, x, y, lead[0])
                    else:
                        if x in (6, 18):
                            put(img, x, y, lead[0])
                        elif x < 11:
                            put(img, x, y, lead[3])
                        elif x < 15:
                            put(img, x, y, lead[2])
                        else:
                            put(img, x, y, lead[1])

    # Flat matte lead-gray top surface of stopper
    for y in range(3, 8):
        for x in range(6, 19):
            if in_stopper_top(x, y):
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not in_stopper_top(nx, ny):
                        edge = True
                        break
                if edge:
                    if y >= 6 and in_stopper_top(x, y - 1):
                        # Front bevel ridge between flat top and short vertical rim
                        put(img, x, y, lead[6] if 8 <= x <= 10 else (lead[5] if x < 14 else lead[3]))
                    else:
                        put(img, x, y, lead[0])
                else:
                    if x <= 12 and y <= 5:
                        put(img, x, y, lead[5])
                    elif x <= 15:
                        put(img, x, y, lead[4])
                    else:
                        put(img, x, y, lead[3])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-slate-slab-xylophone", (48, 16), draw_slate_slab_xylophone()),
        ("fa-miners-helmet-washstand", (32, 32), draw_miners_helmet_washstand()),
        ("fa-stoneware-accordion-flask", (32, 32), draw_stoneware_accordion_flask()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()