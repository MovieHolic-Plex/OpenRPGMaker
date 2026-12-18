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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_cave_survey_model():
    """32x32: Hand-sized mountain of gray clay on a square board, front cut away
    to show two ochre chambers joined by a broad slanting passage."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    clay = PAL["ibushi"]
    ochre = PAL["orange"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the wooden board
    for x in range(3, 30):
        c = ink[0] if 5 <= x <= 27 else ink[1]
        put(img, x, 29, c)
    for y in range(25, 29):
        put(img, 30, y, ink[1])
    put(img, 29, 29, ink[1])

    # 2. Square wooden board in 3/4 top-down perspective (trapezoid top + front face)
    board_top = set()
    for y in range(15, 26):
        t = (y - 15) / 10.0
        xl = int(round(5 - 3 * t))
        xr = int(round(26 + 3 * t))
        for x in range(xl, xr + 1):
            board_top.add((x, y))

    board_front = {(x, y) for y in range(26, 29) for x in range(2, 30)}
    board_all = board_top | board_front

    for (x, y) in board_top:
        if (
            (x - 1, y) not in board_all
            or (x + 1, y) not in board_all
            or (x, y - 1) not in board_all
            or (x, y + 1) not in board_all
        ):
            put(img, x, y, wood[0])
        elif y == 25:
            # Crisp lit front bevel separating top plane from front vertical face
            if x < 11:
                put(img, x, y, wood[6])
            elif x < 22:
                put(img, x, y, wood[5])
            else:
                put(img, x, y, wood[4])
        else:
            # Wood top plane with top-left light, wood grain, and right cast shadow
            if x >= 24 and y >= 18:
                c = wood[2] if (x + y) % 2 == 0 else wood[3]
            elif x <= 9 or y == 16:
                c = wood[6] if (y in (16, 18) and x <= 8) else wood[5]
            elif x >= 22:
                c = wood[3]
            else:
                c = wood[5] if y % 2 == 0 else wood[4]
            put(img, x, y, c)

    # Front vertical face of the wooden board (y=26..28)
    draw.line([(2, 28), (29, 28)], fill=wood[0])
    for y in (26, 27):
        put(img, 2, y, wood[0])
        put(img, 29, y, wood[0])
        for x in range(3, 29):
            if y == 26:
                if x < 11:
                    c = wood[4] if x in (5, 6, 9) else wood[3]
                elif x < 21:
                    c = wood[3] if x in (13, 14, 18) else wood[2]
                else:
                    c = wood[2] if x == 23 else wood[1]
            else:
                if x < 10:
                    c = wood[3] if x in (4, 8) else wood[2]
                elif x < 20:
                    c = wood[2] if x in (12, 16) else wood[1]
                else:
                    c = wood[1]
            put(img, x, y, c)

    # 3. Hand-sized gray clay mountain sitting on the board
    y_top_map = {
        4: 19, 5: 16, 6: 13, 7: 10, 8: 8, 9: 6, 10: 4, 11: 3,
        12: 2, 13: 2, 14: 3, 15: 4, 16: 5, 17: 5, 18: 4, 19: 3,
        20: 3, 21: 4, 22: 6, 23: 8, 24: 11, 25: 14, 26: 17, 27: 19,
    }
    y_bot_map = {
        4: 21, 5: 22, 6: 23, 7: 23, 8: 23, 9: 23, 10: 23, 11: 23,
        12: 23, 13: 23, 14: 23, 15: 23, 16: 23, 17: 23, 18: 23, 19: 23,
        20: 23, 21: 23, 22: 23, 23: 23, 24: 23, 25: 23, 26: 22, 27: 21,
    }
    # Top lip of the vertical front cutaway cross-section (x=6..25)
    y_cut_map = {
        6: 17, 7: 14, 8: 12, 9: 10, 10: 9, 11: 9, 12: 9, 13: 9,
        14: 10, 15: 10, 16: 11, 17: 11, 18: 10, 19: 10, 20: 10,
        21: 11, 22: 12, 23: 13, 24: 15, 25: 17,
    }

    mtn = {
        (x, y)
        for x in range(4, 28)
        for y in range(y_top_map[x], y_bot_map[x] + 1)
    }

    for (x, y) in mtn:
        is_outline = (
            (x - 1, y) not in mtn
            or (x + 1, y) not in mtn
            or (x, y - 1) not in mtn
            or (x, y + 1) not in mtn
        )
        if is_outline:
            put(img, x, y, clay[0])
            continue

        # Side flanks outside the cutaway slice
        if x < 6:
            put(img, x, y, clay[5] if y <= 18 else clay[4])
            continue
        if x > 25:
            put(img, x, y, clay[2] if y <= 19 else clay[1])
            continue

        yc = y_cut_map[x]
        if y < yc:
            # 3D sculpted upper mountain slopes & ridges (top-left lit)
            if x <= 12:
                if y <= y_top_map[x] + 2 and x >= 8:
                    c = clay[7] if (x, y) in ((10, 5), (11, 4), (12, 3)) else clay[6]
                elif x <= 8:
                    c = clay[6] if y <= y_top_map[x] + 2 else clay[5]
                else:
                    c = clay[5]
            elif x <= 16:
                # Inner valley slope descending from main peak to saddle
                c = clay[3] if x in (14, 15) and y >= 6 else clay[4]
            elif x <= 19:
                # Left-facing lit slope of secondary right peak
                c = clay[7] if (x, y) == (19, 4) else (clay[6] if y <= 6 else clay[5])
            else:
                # Shaded right outer slope
                c = clay[3] if x <= 22 else clay[2]
            put(img, x, y, c)
        elif y == yc:
            # Sharp knife-cut bevel rim at top of cutaway face
            if x <= 14:
                put(img, x, y, clay[6])
            elif x <= 20:
                put(img, x, y, clay[5])
            else:
                put(img, x, y, clay[4])
        else:
            # Flat vertical cutaway gray clay cross-section
            if x == 7:
                c = clay[4]
            elif x == 24 or y == 22:
                c = clay[1] if x >= 21 else clay[2]
            elif x + y < 24:
                c = clay[4]
            elif x + y > 37:
                c = clay[2]
            else:
                c = clay[3]
            # Subtle wire-cut clay striations
            if (x, y) in ((8, 18), (9, 19), (14, 12), (16, 20), (22, 14)):
                c = clay[2]
            elif (x, y) in ((8, 14), (15, 13), (13, 20)):
                c = clay[4]
            put(img, x, y, c)

    # Extra cast shadow on right board surface next to mountain base
    for (sx, sy) in ((27, 22), (28, 21), (28, 22), (26, 23), (27, 23)):
        put(img, sx, sy, wood[1])

    # 4. Two ochre chambers joined by a broad slanting passage inside the cutaway
    cavity = set()
    # Upper-left domed chamber (x=9..13, y=12..16)
    for x in range(10, 13):
        cavity.add((x, 12))
    for y in range(13, 17):
        for x in range(9, 14):
            cavity.add((x, y))

    # Broad slanting passage (4px tall vertical cross-section sloping down-right)
    passage_cols = {
        13: (13, 16),
        14: (14, 17),
        15: (15, 18),
        16: (15, 18),
        17: (16, 19),
        18: (17, 20),
    }
    for x, (ya, yb) in passage_cols.items():
        for y in range(ya, yb + 1):
            cavity.add((x, y))

    # Lower-right domed chamber (x=18..22, y=16..20)
    for x in range(19, 22):
        cavity.add((x, 16))
    for y in range(17, 21):
        for x in range(18, 23):
            cavity.add((x, y))

    # Outline the carved ochre cavity with ochre[0]
    for (x, y) in cavity:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in cavity:
                put(img, nx, ny, ochre[0])

    # Shade recessed interior of ochre chambers & passage (top-left light -> upper/left shadow, lit floor)
    for (x, y) in sorted(cavity):
        top_wall = (x, y - 1) not in cavity
        left_wall = (x - 1, y) not in cavity
        bot_floor = (x, y + 1) not in cavity
        if top_wall:
            c = ochre[1]
        elif left_wall:
            c = ochre[2]
        elif bot_floor:
            if (x, y) in ((11, 16), (12, 16), (20, 20), (21, 20)):
                c = ochre[5]
            else:
                c = ochre[4]
        else:
            if (x >= 11 and y == 15) or (x >= 20 and y == 19):
                c = ochre[4]
            else:
                c = ochre[3]
        put(img, x, y, c)

    return img


def draw_bronze_disk(img, cx, cy, rx, ry, has_bite=False):
    """Draws one thick upright 3/4 top-down bronze disk using the 'cha' ramp."""
    bronze = PAL["cha"]

    def in_bite_front(x, y):
        if not has_bite:
            return False
        # Crisp triangular V-bite missing from the upper-right exposed rim
        # Inner apex at (20, 16), opening wide through the outer right rim (y=13..18)
        if y == 13 and x >= 23:
            return True
        if y == 14 and x >= 22:
            return True
        if y == 15 and x >= 21:
            return True
        if y == 16 and x >= 20:
            return True
        if y == 17 and x >= 22:
            return True
        if y == 18 and x >= 24:
            return True
        return False

    front = set()
    for y in range(0, 32):
        for x in range(0, 32):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0 and not in_bite_front(x, y):
                front.add((x, y))

    # Extrude 3px back/top-left thickness for chunky 3/4 disk edge
    offsets = [(0, -1), (-1, -1), (0, -2), (-1, -2), (0, -3), (-1, -3)]
    thick = set()
    for (fx, fy) in front:
        for dx, dy in offsets:
            px, py = fx + dx, fy + dy
            if 0 <= px < 32 and 0 <= py < 32:
                # Carve matching triangular wedge out of the extruded thickness too
                if has_bite and in_bite_front(px - dx, py - dy):
                    continue
                if has_bite and in_bite_front(px, py + 1) and py <= 16:
                    continue
                thick.add((px, py))

    # Keep the triangular bite opening crisp and unobstructed
    if has_bite:
        bite_clear = {
            (23, 12), (24, 12), (25, 12),
            (22, 13), (23, 13), (24, 13), (25, 13),
            (21, 14), (22, 14), (23, 14), (24, 14), (25, 14),
            (21, 15), (22, 15), (23, 15), (24, 15), (25, 15),
            (20, 16), (21, 16), (22, 16), (23, 16), (24, 16), (25, 16),
            (23, 17), (24, 17), (25, 17),
        }
        front -= bite_clear
        thick -= bite_clear

    disk_all = front | thick
    side_only = disk_all - front

    for (x, y) in disk_all:
        is_outer = (
            (x - 1, y) not in disk_all
            or (x + 1, y) not in disk_all
            or (x, y - 1) not in disk_all
            or (x, y + 1) not in disk_all
        )
        if is_outer:
            put(img, x, y, bronze[0])
            continue

        if (x, y) in side_only:
            # 3D cylindrical rim thickness of the bronze disk
            if has_bite and y >= 15 and x >= 20:
                # Visible 3D cut thickness of the lower jaw of the triangular bite
                put(img, x, y, bronze[2])
            elif x < cx - 1:
                put(img, x, y, bronze[6] if y < cy - 2 else bronze[5])
            elif x <= cx + 2:
                put(img, x, y, bronze[5])
            else:
                put(img, x, y, bronze[4] if y < cy - 3 else bronze[3])
        else:
            # Flat vertical front face of the bronze token
            is_front_rim = (
                (x - 1, y) not in front
                or (x, y - 1) not in front
                or (x + 1, y) not in front
            )
            dx = x - cx
            dy = y - cy
            dist = math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2)

            if has_bite and (
                (x + 1, y) not in disk_all
                or (x, y - 1) not in disk_all
                or (x, y + 1) not in disk_all
            ):
                put(img, x, y, bronze[0])
                continue

            if is_front_rim and (dx + dy < 1.5):
                # Bright metallic 90-degree front bevel gleam
                c = bronze[7] if (dx < 0 and dy < -1) else bronze[6]
            else:
                # Metallic diagonal sheen across token face
                sheen = dx * 0.7 + dy * 0.9
                if sheen < -3.5:
                    c = bronze[6]
                elif sheen < -0.5:
                    c = bronze[5]
                elif sheen < 2.8:
                    c = bronze[4]
                else:
                    c = bronze[3]

                # Embossed concentric vault-token inner ring & center stamp
                if 0.46 <= dist <= 0.62:
                    c = bronze[6] if (dx + dy > 0) else bronze[2]
                elif dist <= 0.22:
                    c = bronze[2] if dy < 0 else bronze[6]

            put(img, x, y, c)

    # Reinforce crisp outline along the cut jaws of the triangular bite
    if has_bite:
        jaw_outline = [
            (22, 12), (21, 13), (20, 14), (20, 15), (19, 16),
            (20, 17), (21, 18), (22, 18), (23, 19), (24, 19),
        ]
        for jx, jy in jaw_outline:
            if (jx, jy) in disk_all:
                put(img, jx, jy, bronze[0])
        # Exposed 3D bronze thickness on lower jaw interior of the V-notch
        put(img, 21, 17, bronze[3])
        put(img, 22, 17, bronze[0])
        put(img, 22, 18, bronze[3])
        put(img, 23, 18, bronze[2])

    return disk_all


def apply_overlap_shadow(img, back_set, front_set):
    """Darkens pixels of a rear bronze disk immediately behind a front disk."""
    bronze = PAL["cha"]
    dark_map = {
        bronze[7]: bronze[3],
        bronze[6]: bronze[2],
        bronze[5]: bronze[2],
        bronze[4]: bronze[1],
        bronze[3]: bronze[1],
        bronze[2]: bronze[1],
    }
    for (x, y) in back_set - front_set:
        near = False
        for dx in range(-2, 3):
            for dy in range(-1, 3):
                if (x + dx, y + dy) in front_set:
                    near = True
                    break
            if near:
                break
        if near:
            cur = img.getpixel((x, y))
            if cur in dark_map:
                put(img, x, y, dark_map[cur])


def draw_vault_token_trough():
    """32x32: Three thick bronze disks stand on edge in a low black stone holder,
    with a triangular bite missing from the exposed rim of the foremost disk."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    stone = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the low black stone holder
    for x in range(3, 30):
        c = ink[0] if 5 <= x <= 27 else asphalt[1]
        put(img, x, 29, c)
    for y in range(25, 29):
        put(img, 30, y, asphalt[1])

    # 2. Back and side top rims + deep recessed pit of the low black stone holder
    holder_top = {}
    for y in range(16, 24):
        t = (y - 16) / 7.0
        xl = int(round(4 - 2 * t))
        xr = int(round(27 + 2 * t))
        holder_top[y] = (xl, xr)
        for x in range(xl, xr + 1):
            if y == 16 or x == xl or x == xr:
                put(img, x, y, stone[0])
            elif y == 17 and xl + 1 <= x <= xr - 1:
                put(img, x, y, stone[4] if x < 16 else stone[3])
            elif x <= xl + 3:
                # Left chiseled stone side wall top plane (lit from top-left)
                put(img, x, y, stone[5] if (x == xl + 1 and y <= 20) else stone[4])
            elif x >= xr - 3:
                # Right chiseled stone side wall top plane
                put(img, x, y, stone[3] if x == xr - 2 else stone[2])
            else:
                # Deep recessed interior trough pit cradling the disks
                if x == xl + 4 or y == 18:
                    put(img, x, y, stone[0])
                elif x >= xr - 5:
                    put(img, x, y, stone[2] if x == xr - 4 else stone[1])
                else:
                    put(img, x, y, stone[1] if (x + y) % 3 == 0 else stone[0])

    # 3. Three thick upright bronze disks stepped back-to-front in the trough
    d3 = draw_bronze_disk(img, cx=12.8, cy=10.8, rx=7.0, ry=5.8, has_bite=False)
    d2 = draw_bronze_disk(img, cx=15.3, cy=14.8, rx=7.0, ry=5.8, has_bite=False)
    apply_overlap_shadow(img, d3, d2)

    d1 = draw_bronze_disk(img, cx=17.8, cy=18.8, rx=7.0, ry=5.8, has_bite=True)
    apply_overlap_shadow(img, d2, d1)

    # Extra deep shadow on middle disk right behind the missing bite mouth so the V-bite pops
    for bx in range(19, 23):
        for by in range(13, 19):
            if (bx, by) in d2 - d1:
                cur = img.getpixel((bx, by))
                if cur != PAL["cha"][0]:
                    put(img, bx, by, PAL["cha"][1])

    # 4. Front stone lip (y=22..23) & low front vertical stone wall (y=24..28) occluding disk bases
    # Inner trough front edge at y=22 cradling the foremost disk
    xl22, xr22 = holder_top[22]
    for x in range(xl22 + 4, xr22 - 3):
        put(img, x, 22, stone[0])
    for x in range(xl22 + 1, xl22 + 4):
        put(img, x, 22, stone[5] if x == xl22 + 1 else stone[4])
    for x in range(xr22 - 3, xr22):
        put(img, x, 22, stone[3] if x == xr22 - 2 else stone[2])
    put(img, xl22, 22, stone[0])
    put(img, xr22, 22, stone[0])

    # Top bevel of front stone lip at y=23
    put(img, 2, 23, stone[0])
    put(img, 29, 23, stone[0])
    for x in range(3, 29):
        if x < 12:
            c = stone[5]
        elif x < 23:
            c = stone[4]
        else:
            c = stone[3]
        put(img, x, 23, c)

    # Low chiseled black stone front face (y=24..28)
    draw.line([(2, 28), (29, 28)], fill=stone[0])
    for y in range(24, 28):
        put(img, 2, y, stone[0])
        put(img, 29, y, stone[0])
        for x in range(3, 29):
            if y == 24:
                c = stone[3] if x < 17 else stone[2]
            elif y in (25, 26):
                # Recessed carved stone bevel panel on the front face
                if 6 <= x <= 25:
                    if y == 25:
                        c = stone[1]
                    else:
                        c = stone[3] if x < 18 else stone[2]
                else:
                    c = stone[3] if x < 6 else stone[1]
            else:
                c = stone[2] if x < 14 else stone[1]
            # Chiseled stone grain ticks
            if (x, y) in ((4, 25), (11, 24), (19, 27)):
                c = stone[4] if y == 24 else stone[1]
            put(img, x, y, c)

    return img


def draw_cavern_bootprint_cast():
    """32x16: Pale clay cast of a giant boot sole lying tread-side up, with a
    squared heel, broad rounded toe, and three deep diagonal grooves across its
    raised front half."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    clay = PAL["concrete"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Column-wise vertical bounds for strict 3/4 top-down boot sole cast:
    # x=2..10: squared heel | x=11..13: narrower recessed arch | x=14..30: raised front half & broad rounded toe
    y_top = {}
    y_ridge = {}
    y_bot = {}

    for x in range(2, 11):
        y_top[x] = 2
        y_ridge[x] = 8
        y_bot[x] = 13

    for x in range(11, 14):
        y_top[x] = 3
        y_ridge[x] = 8
        y_bot[x] = 13

    forefoot_bounds = {
        14: (2, 8, 13),
        15: (1, 9, 13),
        16: (1, 9, 13),
        17: (1, 9, 13),
        18: (1, 9, 13),
        19: (1, 9, 13),
        20: (1, 9, 13),
        21: (1, 9, 13),
        22: (1, 9, 13),
        23: (1, 9, 13),
        24: (1, 9, 13),
        25: (1, 9, 13),
        26: (1, 9, 13),
        27: (2, 9, 13),
        28: (2, 8, 12),
        29: (3, 7, 11),
        30: (4, 6, 10),
    }
    for x, (yt, yr, yb) in forefoot_bounds.items():
        y_top[x] = yt
        y_ridge[x] = yr
        y_bot[x] = yb

    # 1. Soft opaque contact shadow underneath the clay cast (y=14 and curved right toe base)
    for x in range(3, 28):
        c = ink[0] if 5 <= x <= 25 else pave[0]
        put(img, x, 14, c)
    put(img, 28, 13, pave[0])
    put(img, 29, 12, pave[0])
    put(img, 30, 11, pave[0])

    sole_all = {
        (x, y)
        for x in range(2, 31)
        for y in range(y_top[x], y_bot[x] + 1)
    }

    # Three deep 45-degree diagonal grooves across the raised front half (x >= 15)
    groove_consts = (23, 27, 31)

    for (x, y) in sole_all:
        is_outer = (
            (x - 1, y) not in sole_all
            or (x + 1, y) not in sole_all
            or (x, y - 1) not in sole_all
            or (x, y + 1) not in sole_all
        )
        if is_outer:
            put(img, x, y, clay[0])
            continue

        yr = y_ridge[x]
        if y <= yr:
            # Upward-facing tread surface of the pale clay boot-sole cast
            if x <= 10:
                # Squared heel pad
                if x == 10:
                    # Crisp heel-breast step dropping down into the arch
                    c = clay[2] if y < yr else clay[3]
                elif y == 3 or x == 3:
                    c = clay[6]
                elif y == yr:
                    c = clay[6] if x <= 7 else clay[5]
                elif (5 <= x <= 8) and (4 <= y <= 6):
                    # Subtle molded inner heel contour
                    c = clay[4] if (x == 5 or y == 4) else clay[5]
                else:
                    c = clay[5]
            elif x <= 13:
                # Recessed narrower arch / shank waist
                if x == 11:
                    c = clay[2] if y < yr else clay[3]
                elif y == yr:
                    c = clay[4]
                else:
                    c = clay[3] if y == 4 else clay[4]
            else:
                # Raised front half + broad rounded toe
                in_deep_groove = False
                in_wall_groove = False
                catch_light = False
                if x >= 15:
                    for gc in groove_consts:
                        gx = gc - y
                        if x == gx:
                            in_deep_groove = True
                        elif x == gx + 1:
                            in_wall_groove = True
                        elif x == gx + 2:
                            catch_light = True

                if in_deep_groove:
                    c = clay[0]
                elif in_wall_groove:
                    c = clay[1]
                elif x == 14:
                    # Bright top-left lit step where the raised front half rises from the arch
                    c = clay[6]
                elif catch_light:
                    c = clay[6]
                elif y == y_top[x] + 1 and x <= 26:
                    c = clay[6]
                elif y == yr and x <= 25:
                    c = clay[6] if x <= 20 else clay[5]
                elif x >= 28:
                    c = clay[4]
                else:
                    c = clay[5]
            put(img, x, y, c)
        else:
            # Thick front vertical face of the pale clay cast (showing depth & groove notches)
            notched = False
            if x >= 14 and y <= yr + 1:
                for gc in groove_consts:
                    gx_at_ridge = gc - yr
                    if x in (gx_at_ridge, gx_at_ridge + 1):
                        notched = True

            if notched:
                c = clay[1]
            elif x <= 10:
                if x == 10:
                    c = clay[1]
                elif y == yr + 1:
                    c = clay[4] if x <= 7 else clay[3]
                else:
                    c = clay[3] if x <= 6 else clay[2]
            elif x <= 13:
                c = clay[2] if y == yr + 1 else clay[1]
            else:
                if x >= 28:
                    c = clay[1]
                elif x >= 25:
                    c = clay[2] if y == yr + 1 else clay[1]
                elif y == yr + 1:
                    c = clay[4] if x <= 20 else clay[3]
                else:
                    c = clay[3] if x <= 19 else clay[2]

                # Rough plaster/clay texture pockmarks on the vertical cast wall
                if (x, y) in ((5, 11), (17, 11), (21, 12)):
                    c = clay[2] if x < 20 else clay[1]
                elif (x, y) in ((4, 10), (15, 10)):
                    c = clay[4]

            put(img, x, y, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-survey-model", (32, 32), draw_cave_survey_model()),
        ("fa-vault-token-trough", (32, 32), draw_vault_token_trough()),
        ("fa-cavern-bootprint-cast", (32, 16), draw_cavern_bootprint_cast()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()