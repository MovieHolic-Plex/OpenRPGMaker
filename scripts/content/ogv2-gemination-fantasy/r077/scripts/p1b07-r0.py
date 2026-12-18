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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_beehive_stool() -> Image.Image:
    """32x32: Flat round oak seat above three thick coils of golden straw,
    with a single book tucked into a dark opening at the base."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sh0, sh1 = PAL["ink"][0], PAL["pavement"][0]
    oak0 = PAL["wood"][0]
    oak1, oak2, oak3, oak4, oak5, oak6, oak7 = PAL["cedar"]

    str0 = PAL["straw"][0]
    str1 = PAL["yellow"][1]
    str2 = PAL["straw"][2]
    str3 = PAL["yellow"][2]
    str4 = PAL["yellow"][3]
    str5 = PAL["straw"][4]
    str6 = PAL["yellow"][4]
    str7 = PAL["straw"][5]

    hol0 = PAL["darkwood"][0]
    hol1 = PAL["ink"][0]
    hol2 = PAL["darkwood"][1]

    bk0, bk1, bk2, bk3, bk4, _ = PAL["red"]
    pg0, pg1, pg2, pg3 = PAL["cream"][1], PAL["cream"][3], PAL["cream"][5], PAL["cream"][6]
    pg_out = PAL["cream"][0]
    gld = PAL["yellow"][4]

    # 1. Soft opaque contact shadow on floor
    for y in range(25, 31):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.0) ** 2 + ((y - 28.1) / 2.5) ** 2
            if d <= 0.65:
                put(img, x, y, sh0)
            elif d <= 1.0:
                put(img, x, y, sh1)

    # 2. Backing block behind coil seams to avoid pinhole transparency
    draw.rectangle([6, 11, 25, 27], fill=str0)

    # 3. Three thick coils of golden straw in 3/4 cylindrical curve
    def front_dip(x: int) -> int:
        val = 1.0 - ((x - 15.5) / 12.5) ** 2
        return int(round(2.0 * max(0.0, val)))

    coils = [
        # (coil_idx, base_y, height, outer_x_min, outer_x_max)
        (0, 11, 5, 4, 27),
        (1, 16, 5, 3, 28),
        (2, 21, 6, 4, 27),
    ]

    for c_idx, base_y, ch, xmin_full, xmax_full in coils:
        for t in range(ch):
            inset = 1 if (t == 0 or t == ch - 1) else 0
            if c_idx == 2 and t == ch - 1:
                inset = 2
            xmin = xmin_full + inset
            xmax = xmax_full - inset
            for x in range(xmin, xmax + 1):
                y = base_y + front_dip(x) + t
                if x == xmin or x == xmax:
                    put(img, x, y, str0)
                    continue
                if c_idx == 2 and t == ch - 1:
                    put(img, x, y, str0)
                    continue
                if t == ch - 1:
                    # Deep crease between coils
                    put(img, x, y, str1 if x < 10 else str0)
                    continue

                # Base 3D lighting across the plump straw coil tube
                if t == 0:
                    if x < 11:
                        col = str5
                    elif x < 19:
                        col = str4
                    elif x < 23:
                        col = str3
                    else:
                        col = str1
                elif t == 1:
                    if x < 11:
                        col = str7 if (6 <= x <= 9) else str6
                    elif x < 18:
                        col = str6
                    elif x < 23:
                        col = str4
                    else:
                        col = str2
                elif t == 2:
                    if x < 12:
                        col = str6 if x < 8 else str4
                    elif x < 19:
                        col = str4
                    elif x < 24:
                        col = str3
                    else:
                        col = str1
                else:
                    if x < 12:
                        col = str4 if t == 3 else str3
                    elif x < 19:
                        col = str3 if t == 3 else str1
                    else:
                        col = str1

                # Diagonal bound-skep stitching & straw fiber texture
                stitch = (x + c_idx * 2 + (t // 2)) % 4
                if stitch == 0 and x < xmax - 1:
                    if col in (str7, str6):
                        col = str4
                    elif col in (str5, str4):
                        col = str2
                    elif col == str3:
                        col = str1
                elif stitch == 3 and t in (1, 2) and x < 16:
                    if col == str6:
                        col = str7
                    elif col == str4:
                        col = str6

                if x == xmax - 1 and col not in (str0, str1):
                    col = str1

                put(img, x, y, col)

    # 4. Arched dark opening at the base (cuts into Coil 2 lower half and Coil 3)
    # Coiled straw arch lintel and posts
    for x in range(12, 20):
        put(img, x, 18, str4 if x < 16 else str3)
        put(img, x, 19, str0)
    put(img, 10, 20, str4)
    put(img, 11, 20, str0)
    put(img, 20, 20, str0)
    put(img, 21, 20, str2)

    for y in range(21, 28):
        put(img, 9, y, str4 if y != 23 else str0)
        put(img, 10, y, str0)
        put(img, 21, y, str0)
        put(img, 22, y, str2 if y != 23 else str0)

    # Deep hollow interior
    for x in range(12, 20):
        put(img, x, 20, hol0)
    for y in range(21, 28):
        for x in range(11, 21):
            if y <= 22 or x <= 12:
                put(img, x, y, hol0)
            elif y <= 24:
                put(img, x, y, hol1)
            else:
                put(img, x, y, hol2)

    # 5. Single hardcover book tucked into the dark opening at a 3/4 angle
    # Back of book receding into shadow
    for x, c in [(13, bk0), (14, bk1), (15, bk1), (16, bk1), (17, bk0), (18, bk0)]:
        put(img, x, 22, c)
    for x, c in [(12, bk0), (13, bk1), (14, bk2), (15, bk2), (16, bk2), (17, bk1), (18, bk1), (19, bk0)]:
        put(img, x, 23, c)
    # Emerging cover with tiny gold emblem
    row24 = [(11, bk0), (12, bk2), (13, bk3), (14, bk3), (15, gld), (16, bk2), (17, bk2), (18, bk1), (19, bk0)]
    for x, c in row24:
        put(img, x, 24, c)
    row25 = [
        (11, bk0), (12, bk3), (13, bk4), (14, bk4), (15, bk3),
        (16, bk3), (17, bk2), (18, bk2), (19, pg1), (20, pg_out),
    ]
    for x, c in row25:
        put(img, x, 25, c)
    # Spine on left + cream page block fore-edge
    row26 = [
        (11, bk0), (12, bk3), (13, gld), (14, pg3), (15, pg3),
        (16, pg2), (17, pg2), (18, pg1), (19, pg1), (20, pg_out),
    ]
    for x, c in row26:
        put(img, x, 26, c)
    row27 = [
        (11, bk0), (12, bk2), (13, bk1), (14, pg2), (15, pg2),
        (16, pg1), (17, pg1), (18, pg0), (19, bk1), (20, bk0),
    ]
    for x, c in row27:
        put(img, x, 27, c)
    for x in range(11, 20):
        put(img, x, 28, bk0)

    # 6. Flat round oak seat (top plane y=2..11 + 2px front rim y=12..13)
    cx, cy, rx, ry = 15.5, 6.5, 11.7, 4.6

    def in_top(px: int, py: int) -> bool:
        return ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0

    # Cast shadow from seat overhang onto top straw coil
    for y in range(9, 16):
        for x in range(4, 28):
            if not in_top(x, y) and not in_top(x, y - 2) and (in_top(x, y - 3) or in_top(x, y - 4)):
                cur = img.getpixel((x, y))
                if cur[3] == 255 and cur not in (str0, oak0):
                    put(img, x, y, str0 if in_top(x, y - 3) else str1)

    # Vertical 2px front oak rim
    for y in range(4, 14):
        for x in range(4, 28):
            if not in_top(x, y) and (in_top(x, y - 1) or in_top(x, y - 2)):
                is_bottom = not in_top(x, y - 2)
                is_side = not (in_top(x - 1, y - 1) or in_top(x - 1, y - 2)) or not (
                    in_top(x + 1, y - 1) or in_top(x + 1, y - 2)
                )
                if is_bottom or is_side:
                    put(img, x, y, oak0)
                else:
                    if x < 10:
                        rc = oak5
                    elif x < 16:
                        rc = oak4
                    elif x < 22:
                        rc = oak3
                    else:
                        rc = oak2 if x < 25 else oak1
                    if x % 4 == 0 and rc in (oak5, oak4):
                        rc = oak3
                    put(img, x, y, rc)

    # Flat round oak top surface
    for y in range(2, 12):
        for x in range(4, 28):
            if not in_top(x, y):
                continue
            top_out = not in_top(x, y - 1)
            left_out = not in_top(x - 1, y)
            right_out = not in_top(x + 1, y)
            bot_out = not in_top(x, y + 1)

            if top_out or ((left_out or right_out) and y <= 7):
                put(img, x, y, oak0)
            elif left_out or right_out:
                put(img, x, y, oak0)
            elif bot_out:
                # Crisp front bevel separating top plane from vertical rim
                if x < 14:
                    put(img, x, y, oak7)
                elif x < 20:
                    put(img, x, y, oak6)
                else:
                    put(img, x, y, oak5 if x < 24 else oak4)
            else:
                # Top-left lit oak wood planks & grain
                light = (15.5 - x) * 0.6 + (6.5 - y) * 1.1
                if light > 4.2:
                    col = oak6
                elif light > -2.5:
                    col = oak5
                else:
                    col = oak4

                # Plank seams & subtle oak grain
                if y in (5, 8):
                    col = oak4 if x < 13 else oak3
                elif y in (6, 9) and x < 18 and (x + y) % 3 != 0:
                    col = oak6 if col == oak5 else col
                elif y == 4 and 8 <= x <= 14:
                    col = oak7 if x in (9, 10, 11) else oak6

                # Small wood grain ring on right plank
                if (x, y) in ((20, 6), (21, 6)):
                    col = oak3
                elif (x, y) in ((19, 6), (22, 6), (20, 7), (21, 7)):
                    col = oak4

                put(img, x, y, col)

    return img


def draw_map_table() -> Image.Image:
    """48x32: Broad ivory map covers a narrow walnut table and drops almost
    to the floor at the near end, where a blue river bends across the curled edge."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sh0, sh1 = PAL["ink"][0], PAL["pavement"][0]
    wal0, wal1, wal2, wal3, wal4, wal5 = PAL["darkwood"]
    wal6 = PAL["wood"][5]

    map0, map1, map2, map3, map4, map5, map6 = PAL["cream"]
    riv0, riv1, riv2, riv3, riv4, riv5 = PAL["blue"]

    moss2, moss3, moss4 = PAL["moss"][2], PAL["moss"][3], PAL["moss"][4]
    ink_br1, ink_br2 = PAL["cha"][4], PAL["cha"][5]
    route_red = PAL["brick"][3]
    brs0, brs1, brs2 = PAL["yellow"][1], PAL["yellow"][3], PAL["yellow"][5]

    # 1. Floor contact shadows under walnut legs and hanging map edge
    draw.rectangle([3, 29, 7, 29], fill=sh0)
    draw.rectangle([4, 30, 6, 30], fill=sh1)
    draw.rectangle([6, 24, 10, 24], fill=sh1)
    draw.rectangle([7, 24, 9, 24], fill=sh0)

    draw.rectangle([40, 29, 44, 29], fill=sh0)
    draw.rectangle([41, 30, 43, 30], fill=sh1)
    draw.rectangle([37, 24, 41, 24], fill=sh1)
    draw.rectangle([38, 24, 40, 24], fill=sh0)

    # Connecting soft ground shadow beneath the low hanging map
    draw.rectangle([8, 29, 39, 29], fill=sh0)
    draw.rectangle([10, 30, 37, 30], fill=sh1)
    put(img, 8, 29, sh1)
    put(img, 39, 29, sh1)

    # 2. Recessed back walnut legs (x=7..9 and x=38..40, y=18..23)
    for lx in (7, 38):
        for y in range(18, 24):
            put(img, lx, y, wal0)
            put(img, lx + 1, y, wal2 if lx == 7 and y < 22 else wal1)
            put(img, lx + 2, y, wal0)
        put(img, lx + 1, 23, wal0)

    # 3. Walnut apron frame under tabletop overhang (x=4..43, y=14..18)
    for x in range(4, 44):
        put(img, x, 14, wal1)
        put(img, x, 18, wal0)
        for y in range(15, 18):
            if x < 24:
                c = wal4 if y == 16 else (wal3 if y == 15 else wal2)
            else:
                c = wal3 if y == 16 else wal2
            put(img, x, y, c)
    # Recessed apron panel trim on visible flanks
    put(img, 8, 16, wal5)
    put(img, 9, 16, wal5)
    put(img, 38, 16, wal2)

    # 4. Sturdy front tapered walnut legs (y=14..29)
    # Left front leg
    for y in range(14, 30):
        xmax = 7 if y <= 21 else 6
        for x in range(3, xmax + 1):
            if x == 3 or x == xmax or y == 29:
                put(img, x, y, wal0)
            elif y == 14:
                put(img, x, y, wal1)
            elif y == 27:
                put(img, x, y, wal5 if x == 4 else wal4)
            else:
                if x == 4:
                    put(img, x, y, wal5 if y < 23 else wal4)
                elif x == 5:
                    put(img, x, y, wal4 if y < 20 else wal3)
                else:
                    put(img, x, y, wal2)

    # Right front leg
    for y in range(14, 30):
        xmin = 40 if y <= 21 else 41
        for x in range(xmin, 45):
            if x == xmin or x == 44 or y == 29:
                put(img, x, y, wal0)
            elif y == 14:
                put(img, x, y, wal1)
            elif y == 27:
                put(img, x, y, wal4 if x == 42 else wal3)
            else:
                if x == xmin + 1:
                    put(img, x, y, wal4 if y < 21 else wal3)
                else:
                    put(img, x, y, wal2 if y < 24 else wal1)

    # 5. Narrow walnut tabletop (x=2..45, top plane y=3..11 + 2px lip y=12..13)
    for y in range(3, 14):
        for x in range(2, 46):
            if y == 3 and x in (2, 45):
                continue
            if y == 3 or y == 13 or x == 2 or x == 45:
                put(img, x, y, wal0)
            elif (x == 3 or x == 44) and y == 4:
                put(img, x, y, wal0)
            elif y == 11:
                # Front tabletop bevel highlight
                put(img, x, y, wal6 if x < 16 else (wal5 if x < 34 else wal4))
            elif y == 12:
                # Front vertical tabletop lip
                put(img, x, y, wal3 if x < 24 else wal2)
            else:
                # Top plane walnut planks & horizontal grain
                base = wal4 if x < 18 else (wal3 if x < 38 else wal2)
                if y in (6, 9):
                    base = wal2 if x >= 12 else wal3
                elif y in (4, 7) and x < 10 and (x + y) % 2 == 0:
                    base = wal5
                put(img, x, y, base)

    # Cast shadow of the broad map onto the right walnut tabletop & apron
    for y in range(4, 13):
        if y == 11:
            put(img, 39, y, wal3)
        elif y == 12:
            put(img, 39, y, wal1)
        else:
            put(img, 39, y, wal1)
    for y in range(14, 18):
        put(img, 39, y, wal1)

    # 6. Broad ivory map covering tabletop and dropping almost to the floor (y=2..28)
    def map_bounds(py: int) -> tuple[int, int]:
        if py == 2:
            return (10, 37)
        if py <= 22:
            return (9, 38)
        if py <= 27:
            return (8, 39)
        return (9, 38)

    for y in range(2, 29):
        xl, xr = map_bounds(y)
        for x in range(xl, xr + 1):
            if y == 2 or y == 28 or x == xl or x == xr:
                put(img, x, y, map0)
                continue
            if y == 3 and x in (9, 38):
                put(img, x, y, map0)
                continue

            # 3D parchment shading across tabletop, front crease, hang, and bottom curl
            if y <= 11:
                if x + y * 1.5 < 29:
                    c = map6
                elif x < 33:
                    c = map5
                else:
                    c = map4
            elif y == 12:
                # Rounded fold over front edge of walnut table
                c = map6 if x < 29 else map5
            elif y <= 15:
                c = map4 if x < 26 else map3
            elif y <= 21:
                if x < 13:
                    c = map4
                elif x < 33:
                    c = map3
                else:
                    c = map2
            elif y <= 23:
                # Valley dip directly above the curled scroll edge
                c = map2 if x < 30 else map1
            elif y == 24:
                # Upper highlight crest of the plump curled edge
                c = map6 if x < 28 else map5
            elif y == 25:
                c = map5 if x < 29 else map4
            elif y == 26:
                c = map3 if x < 31 else map2
            else:
                # y == 27 underside curve of the curled scroll
                c = map2 if x < 18 else map1

            put(img, x, y, c)

    # Rolled spiral C-curl end profiles on left (x=8..10) and right (x=37..39)
    put(img, 9, 23, map0)
    put(img, 9, 24, map6)
    put(img, 9, 25, map1)
    put(img, 10, 25, map1)
    put(img, 9, 26, map4)
    put(img, 9, 27, map0)

    put(img, 38, 23, map0)
    put(img, 38, 24, map4)
    put(img, 38, 25, map0)
    put(img, 37, 25, map1)
    put(img, 38, 26, map2)
    put(img, 38, 27, map0)

    # 7. River polyline helper so cartography & river integrate cleanly
    waypoints = [
        (16.5, 3.5),
        (19.5, 5.5),
        (24.5, 7.5),
        (27.0, 10.0),
        (27.0, 13.0),
        (25.5, 16.5),
        (28.0, 20.5),
        (27.0, 23.2),
        (22.5, 24.8),
        (16.5, 24.6),
        (14.0, 26.2),
        (13.5, 27.8),
    ]
    samples: list[tuple[float, float]] = []
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        steps = 24
        for s in range(steps + 1):
            f = s / steps
            samples.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))

    def river_dist(px: int, py: int) -> float:
        y_scale = 1.25 if py <= 11 else 1.0
        best = 999.0
        for sx, sy in samples:
            d = math.hypot(px - sx, (py - sy) * y_scale)
            if d < best:
                best = d
        return best

    # 8. Subtle cartography border, terrain icons & brass map weight
    for x in range(12, 36):
        if river_dist(x, 4) > 2.2:
            put(img, x, 4, map3)
    for y in range(4, 23):
        if river_dist(12, y) > 2.2:
            put(img, 12, y, map3 if y <= 12 else map2)
        if river_dist(35, y) > 2.2:
            put(img, 35, y, map3 if y <= 12 else map1)

    # Forest clusters
    forest_pixels = [
        (30, 5, moss4), (31, 5, moss3), (29, 6, moss3), (30, 6, moss4),
        (31, 6, moss2), (32, 6, moss3), (30, 7, moss2), (32, 7, moss2),
        (15, 16, moss3), (16, 16, moss4), (14, 17, moss3), (15, 17, moss2),
        (16, 17, moss3), (17, 17, moss2), (15, 18, moss2),
    ]
    for fx, fy, fc in forest_pixels:
        if river_dist(fx, fy) > 2.4:
            put(img, fx, fy, fc)

    # Drawn hill chevrons & dotted red route
    hills = [
        (31, 15, ink_br1), (30, 16, ink_br2), (32, 16, ink_br1),
        (33, 17, ink_br1), (32, 18, ink_br2), (34, 18, ink_br1),
        (15, 9, ink_br2), (16, 8, ink_br1), (17, 9, ink_br2),
    ]
    for hx, hy, hc in hills:
        if river_dist(hx, hy) > 2.3:
            put(img, hx, hy, hc)

    for rx_p, ry_p in [(18, 10), (20, 11), (21, 14), (20, 16), (21, 19), (19, 21)]:
        if river_dist(rx_p, ry_p) > 2.2:
            put(img, rx_p, ry_p, route_red)

    # Small brass paperweight on top-left corner of map
    put(img, 13, 5, brs2)
    put(img, 14, 5, brs1)
    put(img, 13, 6, brs1)
    put(img, 14, 6, brs0)

    # 9. Blue river winding across tabletop, down apron drape, and bending across curled edge
    for y in range(3, 28):
        xl, xr = map_bounds(y)
        for x in range(xl + 1, xr):
            if (x <= 10 or x >= 37) and y >= 23:
                continue
            d = river_dist(x, y)
            max_r = 1.55 if y <= 11 else 1.72
            if d <= max_r:
                is_core = d <= (0.85 if y <= 11 else 1.02)
                is_center = d <= 0.48
                if y <= 11:
                    col = riv5 if is_center else (riv4 if is_core else riv3)
                elif y == 12:
                    col = riv5 if is_core else riv4
                elif y <= 21:
                    col = riv4 if is_center else (riv3 if is_core else riv2)
                elif y <= 23:
                    # Shaded fold dip just above the curl
                    col = riv3 if is_center else (riv2 if is_core else riv1)
                elif y == 24:
                    # Bright highlight across the rounded curl crest
                    col = riv5 if is_core else riv4
                elif y == 25:
                    col = riv4 if is_core else riv3
                elif y == 26:
                    col = riv3 if is_core else riv2
                else:
                    # y == 27 wrapping under the curled bottom lip
                    col = riv2 if is_core else riv1
                put(img, x, y, col)

    # Dark blue river outline where the bend crosses the bottom edge of the curl
    for x in range(12, 16):
        if river_dist(x, 27) <= 1.75:
            put(img, x, 28, riv0)

    return img


def draw_bluebell_bookends() -> Image.Image:
    """32x16: Two chunky blue stone bellflowers tilt outward on a shared low base,
    bracing a single gold volume between their squared backs."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    cmap = {
        "s": PAL["ink"][0],
        "z": PAL["pavement"][0],
        # Shared low blue-slate stone base
        "T": PAL["tile"][0],
        "t": PAL["tile"][1],
        "u": PAL["tile"][2],
        "v": PAL["tile"][3],
        "w": PAL["tile"][4],
        "x": PAL["tile"][5],
        "y": PAL["tile"][6],
        # Chunky blue stone bellflowers and squared backs
        "B": PAL["blue"][0],
        "1": PAL["blue"][1],
        "2": PAL["blue"][2],
        "3": PAL["blue"][3],
        "4": PAL["blue"][4],
        "5": PAL["blue"][5],
        "6": PAL["tile"][6],
        # Single gold volume + ivory/gilt page block
        "G": PAL["yellow"][0],
        "g": PAL["yellow"][1],
        "a": PAL["yellow"][2],
        "d": PAL["yellow"][3],
        "e": PAL["yellow"][4],
        "f": PAL["yellow"][5],
        "p": PAL["cream"][4],
        "q": PAL["cream"][5],
        "r": PAL["cream"][6],
    }

    grid = [
        "................................",
        "............GGGGGGGG............",
        "........BBBBGfrqqpeGBBBB........",
        ".....BBB6542GfrqpdeG3543BBB.....",
        "....B5655432gffeeadG2432543B....",
        "...B56543432gefddaaG23214543B...",
        ".BB654432432gffeeddG232144332BB.",
        ".B5435431432gdaggagG2321343232B.",
        ".BB245421432gefddaaG232124321BB.",
        "..B144332432gffeeddG232123321B..",
        "...BB322B321gdaggagG221B221BB...",
        "..TyyxxwB321gefddaaG221BwxxwwT..",
        ".TyyxxxxxvvvGGGGGGGGuuuwwwwwwvT.",
        ".TwwwwwvvvvvvvvvvvvvvuuuuuuuutT.",
        ".TTTTTTTTTTTTTTTTTTTTTTTTTTTTTT.",
        "..zzsssssssssssssssssssssssszz..",
    ]

    for y, row in enumerate(grid):
        if len(row) != 32:
            raise ValueError(f"Row {y} length {len(row)} != 32")
        for x, ch in enumerate(row):
            if ch != ".":
                put(img, x, y, cmap[ch])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-beehive-stool", (32, 32), draw_beehive_stool()),
        ("fa-open-map-apron-table", (48, 32), draw_map_table()),
        ("fa-bluebell-bookends", (32, 16), draw_bluebell_bookends()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()