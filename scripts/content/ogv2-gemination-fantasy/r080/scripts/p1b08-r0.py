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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def ramp(name: str) -> list[tuple[int, int, int, int]]:
    return [hex_to_rgba(c) for c in PALETTE[name]]


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgba(c)[:3] for shades in PALETTE.values() for c in shades
}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w: int, h: int, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def draw_line(
    px, w: int, h: int, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(px, w, h, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_inkcap_writing_chair() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    brass = ramp("yellow")
    indigo = ramp("navy")
    ink = ramp("ink")
    shadow = ramp("asphalt")

    # 1. Soft opaque contact shadow on floor under chair and feet
    hline(px, w, h, 6, 25, 42, shadow[1])
    hline(px, w, h, 7, 24, 42, shadow[0])
    for sy in (43, 44):
        hline(px, w, h, 4, 27, sy, shadow[1])
        hline(px, w, h, 5, 26, sy, shadow[0])
    hline(px, w, h, 4, 27, 45, shadow[1])
    hline(px, w, h, 6, 25, 45, shadow[0])
    hline(px, w, h, 5, 11, 46, shadow[1])
    hline(px, w, h, 20, 26, 46, shadow[1])
    hline(px, w, h, 12, 19, 46, shadow[1])

    # 2. Brass fountain-pen-nib chair backrest (y = 2..26)
    nib_hw = {
        2: 1,
        3: 2,
        4: 3,
        5: 4,
        6: 5,
        7: 6,
        8: 7,
        9: 8,
        10: 8,
        11: 9,
        12: 10,
        13: 10,
        14: 11,
        15: 11,
        16: 11,
        17: 11,
        18: 10,
        19: 10,
        20: 10,
        21: 9,
        22: 9,
        23: 9,
        24: 9,
        25: 9,
        26: 9,
    }

    for y in range(2, 27):
        hw = nib_hw[y]
        xl = 16 - hw
        xr = 15 + hw
        for x in range(xl, xr + 1):
            # Outline check against neighbors
            is_edge = (
                y == 2
                or x == xl
                or x == xr
                or (y > 2 and (x < 16 - nib_hw[y - 1] or x > 15 + nib_hw[y - 1]))
                or (y < 26 and (x < 16 - nib_hw[y + 1] or x > 15 + nib_hw[y + 1]))
            )
            if is_edge:
                put(px, w, h, x, y, brass[0])
                continue

            # 3/4 top-plane bevel thickness along upper sloped shoulders of nib
            if y <= 15 and x <= xl + 2:
                if x == xl + 1:
                    put(px, w, h, x, y, brass[4])
                else:
                    put(px, w, h, x, y, brass[5] if 6 <= y <= 13 else brass[4])
            elif y <= 13 and x == xr - 1:
                put(px, w, h, x, y, brass[3])
            else:
                # Curved metallic front face of broad nib (top-left light)
                if x <= 9:
                    c = brass[4]
                elif x <= 14:
                    c = brass[3]
                elif x <= 19:
                    c = brass[2]
                elif x <= 22:
                    c = brass[1] if y >= 17 else brass[2]
                else:
                    c = brass[1]
                # Specular sheen streak on left wing
                if 9 <= x <= 10 and 9 <= y <= 16:
                    c = brass[5] if x == 9 and y <= 13 else brass[4]
                put(px, w, h, x, y, c)

    # Engraved nib decorative stamp / collar ridge on backrest shank
    for x in (10, 11, 12):
        put(px, w, h, x, 20, brass[2])
        put(px, w, h, x, 21, brass[4])
    for x in (19, 20, 21):
        put(px, w, h, x, 20, brass[1])
        put(px, w, h, x, 21, brass[3])
    hline(px, w, h, 8, 13, 23, brass[4])
    hline(px, w, h, 14, 18, 23, brass[3])
    hline(px, w, h, 19, 23, 23, brass[2])
    hline(px, w, h, 8, 23, 24, brass[1])

    # Single dark slit down the center of the pen-nib back (above the indigo seat)
    for y in range(4, 20):
        put(px, w, h, 15, y, ink[0])
        put(px, w, h, 16, y, ink[0])
        if y >= 5:
            put(px, w, h, 14, y, brass[2] if y <= 13 else brass[1])
            put(px, w, h, 17, y, brass[5] if y <= 11 else brass[4])
    # Crisp slit base termination lip at y = 20
    put(px, w, h, 15, 20, brass[4])
    put(px, w, h, 16, 20, brass[3])

    # 3. Square Indigo Seat in 3/4 top-down view (top plane y = 25..34, front face y = 35..38)
    seat_bounds = {
        25: (6, 25),
        26: (5, 26),
        27: (5, 26),
        28: (4, 27),
        29: (4, 27),
        30: (4, 27),
        31: (4, 27),
        32: (4, 27),
        33: (4, 27),
        34: (4, 27),
        35: (4, 27),
        36: (4, 27),
        37: (4, 27),
        38: (5, 26),
    }

    for y in range(25, 39):
        xl, xr = seat_bounds[y]
        for x in range(xl, xr + 1):
            if y == 25 or y == 38 or x == xl or x == xr:
                put(px, w, h, x, y, indigo[0])
                continue
            if (y == 26 and (x == 5 or x == 26)) or (y == 28 and (x == 4 or x == 27)):
                put(px, w, h, x, y, indigo[0])
                continue
            if y == 37 and (x == 5 or x == 26):
                put(px, w, h, x, y, indigo[0])
                continue

            if y <= 34:
                # Top plane of square cushion
                if y == 26:
                    c = indigo[2] if x <= 7 else indigo[1]
                elif y == 27:
                    c = indigo[3] if x <= 10 else (indigo[2] if x <= 22 else indigo[1])
                elif y == 34:
                    # Front top bevel highlight separating top plane from front face
                    if x <= 15:
                        c = indigo[5]
                    elif x <= 21:
                        c = indigo[4]
                    else:
                        c = indigo[3]
                else:
                    if x <= 14 and y <= 32:
                        c = indigo[5] if (7 <= x <= 12 and 29 <= y <= 31) else indigo[4]
                    elif x <= 17:
                        c = indigo[4]
                    elif x <= 22:
                        c = indigo[3]
                    else:
                        c = indigo[2]
                put(px, w, h, x, y, c)
            else:
                # Front upholstered face of cushion (y = 35..37)
                if y == 35:
                    c = indigo[3] if x <= 14 else (indigo[2] if x <= 21 else indigo[1])
                elif y == 36:
                    c = indigo[2] if x <= 13 else indigo[1]
                else:
                    c = indigo[1]
                put(px, w, h, x, y, c)

    # 4 upholstered button-tuft dimples on top plane of square cushion
    for tx, ty, hi in ((10, 29, indigo[5]), (20, 29, indigo[4]), (10, 32, indigo[5]), (21, 32, indigo[4])):
        put(px, w, h, tx, ty, indigo[1])
        put(px, w, h, tx + 1, ty, indigo[2])
        put(px, w, h, tx + 1, ty + 1, hi)

    # 4. Brass under-seat apron frame (y = 39..40)
    put(px, w, h, 5, 39, brass[0])
    hline(px, w, h, 6, 12, 39, brass[4])
    hline(px, w, h, 13, 19, 39, brass[3])
    hline(px, w, h, 20, 25, 39, brass[2])
    put(px, w, h, 26, 39, brass[0])
    hline(px, w, h, 12, 19, 40, brass[0])

    # 5. Two blunt brass feet (left x = 5..11, right x = 20..26, y = 40..45)
    for y in range(40, 45):
        # Left blunt foot
        put(px, w, h, 5, y, brass[0])
        put(px, w, h, 6, y, brass[4] if y <= 42 else brass[3])
        put(px, w, h, 7, y, brass[5] if 41 <= y <= 42 else brass[4])
        put(px, w, h, 8, y, brass[3])
        put(px, w, h, 9, y, brass[2])
        put(px, w, h, 10, y, brass[1])
        put(px, w, h, 11, y, brass[0])

        # Right blunt foot
        put(px, w, h, 20, y, brass[0])
        put(px, w, h, 21, y, brass[3])
        put(px, w, h, 22, y, brass[4] if 41 <= y <= 42 else brass[3])
        put(px, w, h, 23, y, brass[2])
        put(px, w, h, 24, y, brass[1])
        put(px, w, h, 25, y, brass[1] if y <= 43 else brass[0])
        put(px, w, h, 26, y, brass[0])

    hline(px, w, h, 6, 10, 45, brass[0])
    hline(px, w, h, 21, 25, 45, brass[0])

    return img


def draw_unrolling_carpet_hamper() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    crimson = ramp("maple")
    gold = ramp("yellow")
    fringe = ramp("cream")
    ink = ramp("ink")
    shadow = ramp("asphalt")

    # 1. Soft opaque contact shadow on the floor
    for y in range(22, 31):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.6
            ny = (y - 26.2) / 4.2
            d = nx * nx + ny * ny
            if d <= 0.72:
                put(px, w, h, x, y, shadow[0])
            elif d <= 1.0:
                put(px, w, h, x, y, shadow[1])

    # 2. Two rising rolled carpet ends at the back (left scroll x=5..14, right scroll x=17..26)
    # Left scroll vertical pillar (y = 5..12)
    for y in range(5, 13):
        put(px, w, h, 5, y, crimson[0])
        put(px, w, h, 6, y, crimson[4])
        put(px, w, h, 7, y, crimson[5] if y <= 9 else crimson[4])
        put(px, w, h, 8, y, crimson[4])
        put(px, w, h, 9, y, crimson[3])
        put(px, w, h, 10, y, crimson[3])
        put(px, w, h, 11, y, crimson[2])
        put(px, w, h, 12, y, crimson[1])
        put(px, w, h, 13, y, crimson[1])
        put(px, w, h, 14, y, crimson[0])

    # Right scroll vertical pillar (y = 6..12)
    for y in range(6, 13):
        put(px, w, h, 17, y, crimson[0])
        put(px, w, h, 18, y, crimson[3])
        put(px, w, h, 19, y, crimson[3])
        put(px, w, h, 20, y, crimson[2])
        put(px, w, h, 21, y, crimson[2])
        put(px, w, h, 22, y, crimson[2])
        put(px, w, h, 23, y, crimson[1])
        put(px, w, h, 24, y, crimson[1])
        put(px, w, h, 25, y, crimson[1])
        put(px, w, h, 26, y, crimson[0])

    # Dark back seam gap between the two rolled ends
    for y in range(8, 12):
        put(px, w, h, 15, y, ink[0])
        put(px, w, h, 16, y, crimson[0])

    # Left rolled end 3/4 top spiral cross-section (y = 2..7, x = 5..14)
    hline(px, w, h, 7, 12, 2, crimson[0])
    put(px, w, h, 6, 3, crimson[0])
    hline(px, w, h, 7, 10, 3, crimson[5])
    hline(px, w, h, 11, 12, 3, crimson[3])
    put(px, w, h, 13, 3, crimson[0])

    put(px, w, h, 5, 4, crimson[0])
    hline(px, w, h, 6, 7, 4, crimson[4])
    hline(px, w, h, 8, 11, 4, fringe[5])
    put(px, w, h, 12, 4, crimson[3])
    put(px, w, h, 13, 4, crimson[2])
    put(px, w, h, 14, 4, crimson[0])

    put(px, w, h, 5, 5, crimson[0])
    put(px, w, h, 6, 5, crimson[4])
    put(px, w, h, 7, 5, fringe[4])
    put(px, w, h, 8, 5, crimson[3])
    hline(px, w, h, 9, 10, 5, crimson[0])
    put(px, w, h, 11, 5, crimson[2])
    put(px, w, h, 12, 5, fringe[3])
    put(px, w, h, 13, 5, crimson[2])
    put(px, w, h, 14, 5, crimson[0])

    put(px, w, h, 6, 6, crimson[0])
    put(px, w, h, 7, 6, crimson[3])
    hline(px, w, h, 8, 11, 6, fringe[3])
    put(px, w, h, 12, 6, crimson[2])
    put(px, w, h, 13, 6, crimson[0])
    hline(px, w, h, 7, 12, 7, crimson[0])

    # Right rolled end 3/4 top spiral cross-section (y = 3..8, x = 17..26)
    hline(px, w, h, 19, 24, 3, crimson[0])
    put(px, w, h, 18, 4, crimson[0])
    hline(px, w, h, 19, 21, 4, crimson[4])
    hline(px, w, h, 22, 24, 4, crimson[2])
    put(px, w, h, 25, 4, crimson[0])

    put(px, w, h, 17, 5, crimson[0])
    hline(px, w, h, 18, 19, 5, crimson[3])
    hline(px, w, h, 20, 23, 5, fringe[4])
    hline(px, w, h, 24, 25, 5, crimson[2])
    put(px, w, h, 26, 5, crimson[0])

    put(px, w, h, 17, 6, crimson[0])
    put(px, w, h, 18, 6, crimson[3])
    put(px, w, h, 19, 6, fringe[3])
    put(px, w, h, 20, 6, crimson[2])
    hline(px, w, h, 21, 22, 6, crimson[0])
    put(px, w, h, 23, 6, crimson[2])
    put(px, w, h, 24, 6, fringe[2])
    put(px, w, h, 25, 6, crimson[1])
    put(px, w, h, 26, 6, crimson[0])

    put(px, w, h, 18, 7, crimson[0])
    put(px, w, h, 19, 7, crimson[2])
    hline(px, w, h, 20, 23, 7, fringe[2])
    put(px, w, h, 24, 7, crimson[1])
    put(px, w, h, 25, 7, crimson[0])
    hline(px, w, h, 19, 24, 8, crimson[0])

    # 3. Main curled stiff crimson carpet oval hamper body (x = 4..27)
    y_bot = {}
    for x in range(4, 28):
        t = (x - 15.5) / 12.0
        y_bot[x] = int(round(21.5 + 4.5 * math.sqrt(max(0.0, 1.0 - t * t))))

    for x in range(4, 28):
        t = (x - 15.5) / 12.0
        y_front_rim = int(round(12.2 + 4.2 * math.sqrt(max(0.0, 1.0 - t * t))))
        y_start = 12 if 5 <= x <= 26 else 11
        yb = y_bot[x]
        for y in range(y_start, yb + 1):
            if x == 4 or x == 27 or y == yb:
                put(px, w, h, x, y, crimson[0])
                continue
            if x <= 6:
                c = crimson[3]
            elif x <= 10:
                c = crimson[5] if (x in (8, 9) and y >= y_front_rim + 1 and y <= yb - 3) else crimson[4]
            elif x <= 16:
                c = crimson[3]
            elif x <= 21:
                c = crimson[2]
            else:
                c = crimson[1]
            put(px, w, h, x, y, c)

    # Ornate woven carpet border lines and diamond motifs curving along front face
    for x in range(6, 26):
        dy = y_bot[x] - 26
        g_col = gold[4] if x <= 10 else (gold[3] if x <= 16 else (gold[2] if x <= 21 else gold[1]))
        put(px, w, h, x, 18 + dy, g_col)
        put(px, w, h, x, 24 + dy, g_col)

    for cx in (8, 13, 18, 23):
        dy = y_bot[cx] - 26
        cy = 21 + dy
        g_hi = gold[4] if cx <= 13 else (gold[3] if cx == 18 else gold[2])
        g_lo = gold[3] if cx <= 13 else (gold[2] if cx == 18 else gold[1])
        put(px, w, h, cx, cy - 1, g_hi)
        put(px, w, h, cx - 1, cy, g_hi)
        put(px, w, h, cx + 1, cy, g_lo)
        put(px, w, h, cx, cy + 1, g_lo)
        put(px, w, h, cx, cy, crimson[1] if cx <= 18 else crimson[0])

    # 4. Open oval hamper mouth & rim (3/4 top plane opening, y = 8..16)
    for y in range(8, 17):
        for x in range(4, 28):
            # Keep the upper part of the two back spiral rolls intact where they rise above y=8
            if y <= 7 and (5 <= x <= 14 or 17 <= x <= 26):
                continue
            if y == 8 and (18 <= x <= 25):
                continue

            nx_out = (x - 15.5) / 11.6
            ny_out = (y - 12.2) / 4.3
            d_out = nx_out * nx_out + ny_out * ny_out

            nx_mid = (x - 15.5) / 10.3
            ny_mid = (y - 12.2) / 3.4
            d_mid = nx_mid * nx_mid + ny_mid * ny_mid

            nx_in = (x - 15.5) / 9.0
            ny_in = (y - 12.3) / 2.6
            d_in = nx_in * nx_in + ny_in * ny_in

            if d_out <= 1.0:
                if d_out > 0.80 and (y >= 12 or x <= 5 or x >= 26 or (14 <= x <= 17 and y <= 10)):
                    put(px, w, h, x, y, crimson[0])
                elif d_mid > 1.0:
                    # Stiff crimson carpet rim thickness
                    if x <= 12:
                        put(px, w, h, x, y, crimson[5] if y >= 13 else crimson[4])
                    elif x <= 19:
                        put(px, w, h, x, y, crimson[4] if y >= 14 else crimson[3])
                    else:
                        put(px, w, h, x, y, crimson[2])
                elif d_in > 1.0:
                    # Woven cream/gold inner carpet edge piping
                    put(px, w, h, x, y, fringe[5] if x <= 12 else (fringe[4] if x <= 19 else fringe[2]))
                else:
                    # Deep open hamper hollow (top-left light hits inner back-right wall)
                    if x <= 14 or y >= 14:
                        put(px, w, h, x, y, ink[0])
                    elif x <= 17:
                        put(px, w, h, x, y, crimson[0])
                    elif y <= 12 and 19 <= x <= 23:
                        put(px, w, h, x, y, gold[1] if x == 21 else crimson[2])
                    else:
                        put(px, w, h, x, y, crimson[1])

    # Clean outer oval outline continuity at left/right shoulders
    put(px, w, h, 4, 10, crimson[0])
    put(px, w, h, 4, 11, crimson[0])
    put(px, w, h, 27, 10, crimson[0])
    put(px, w, h, 27, 11, crimson[0])

    # 5. Fringe brushing the floor in front (y = 24..29, flaring slightly forward on floor)
    for x in range(5, 27):
        ys = y_bot[x]
        # Selvedge woven cream binding along front bottom edge
        sc = fringe[5] if x <= 11 else (fringe[4] if x <= 17 else (fringe[3] if x <= 22 else fringe[2]))
        put(px, w, h, x, ys, sc)

        # Tassel strands sweeping forward onto the floor
        flare = -1 if x <= 9 else (1 if x >= 22 else 0)
        is_tuft = (x % 2 == 0)
        if is_tuft:
            c1 = fringe[6] if x <= 11 else (fringe[5] if x <= 17 else (fringe[4] if x <= 22 else fringe[3]))
            c2 = fringe[5] if x <= 11 else (fringe[4] if x <= 17 else (fringe[3] if x <= 22 else fringe[2]))
            put(px, w, h, x, ys + 1, c1)
            put(px, w, h, x + flare, ys + 2, c2)
            if 8 <= x <= 23:
                put(px, w, h, x + flare, ys + 3, fringe[3] if x <= 16 else fringe[1])
        else:
            put(px, w, h, x, ys + 1, fringe[1] if x <= 17 else fringe[0])
            put(px, w, h, x, ys + 2, fringe[0])

    return img


def draw_wizards_umbrella_sled() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink_r = ramp("ink")
    rooftile_r = ramp("rooftile")
    concrete_r = ramp("concrete")
    white_r = ramp("white")
    # 8-shade palette-locked violet ramp from dark violet outline to pale lilac highlight
    violet = [
        ink_r[0],       # 0: #1a1226 outline
        ink_r[1],       # 1: #2b203f deep violet shadow
        ink_r[2],       # 2: #3d2f52 dark violet
        rooftile_r[1],  # 3: #562945 rich royal purple mid-shadow
        concrete_r[1],  # 4: #544c68 mid violet
        white_r[0],     # 5: #6e6a84 lit violet
        white_r[1],     # 6: #9490a4 lavender highlight
        white_r[2],     # 7: #b4b0be specular lilac rim
    ]
    brass = ramp("yellow")
    wood = ramp("wood")
    cedar = ramp("cedar")
    shadow = ramp("asphalt")

    # 1. Soft opaque contact shadow on the floor under runners and bowl
    for y in range(24, 31):
        for x in range(5, 43):
            nx = (x - 23.5) / 18.2
            ny = (y - 27.3) / 3.4
            d = nx * nx + ny * ny
            if d <= 0.70:
                put(px, w, h, x, y, shadow[0])
            elif d <= 1.0:
                put(px, w, h, x, y, shadow[1])

    # 2. Brass sled runners (receding blades, open struts, front sleigh C-scroll curls & spreader bar)
    # Front horizontal spreader tie-bar linking the two runners under the bowl
    hline(px, w, h, 16, 23, 26, brass[3])
    hline(px, w, h, 24, 31, 26, brass[2])
    hline(px, w, h, 16, 31, 27, brass[0])

    # Left runner struts (x=8..9 and x=12..13) & right runner struts (x=38..39 and x=34..35)
    for y in range(21, 26):
        put(px, w, h, 8, y, brass[0])
        put(px, w, h, 9, y, brass[3])
        put(px, w, h, 10, y, brass[0])

        put(px, w, h, 37, y, brass[0])
        put(px, w, h, 38, y, brass[2])
        put(px, w, h, 39, y, brass[0])

    for y in range(23, 28):
        put(px, w, h, 12, y, brass[0])
        put(px, w, h, 13, y, brass[4])
        put(px, w, h, 14, y, brass[0])

        put(px, w, h, 33, y, brass[0])
        put(px, w, h, 34, y, brass[3])
        put(px, w, h, 35, y, brass[0])

    # Left & right continuous brass glide blades along the snow/floor
    left_rail = {6: 22, 7: 23, 8: 24, 9: 25, 10: 26, 11: 27, 12: 28, 13: 28, 14: 28, 15: 28}
    for lx, ry in left_rail.items():
        put(px, w, h, lx, ry - 1, brass[0])
        put(px, w, h, lx, ry, brass[5] if 10 <= lx <= 14 else brass[4])
        put(px, w, h, lx, ry + 1, brass[3] if lx >= 9 else brass[2])
        if ry + 2 <= 29:
            put(px, w, h, lx, ry + 2, brass[0])
    put(px, w, h, 5, 22, brass[0])

    for lx, ry in left_rail.items():
        rx = 47 - lx
        put(px, w, h, rx, ry - 1, brass[0])
        put(px, w, h, rx, ry, brass[4] if 10 <= lx <= 14 else brass[3])
        put(px, w, h, rx, ry + 1, brass[2] if lx >= 11 else brass[1])
        if ry + 2 <= 29:
            put(px, w, h, rx, ry + 2, brass[0])
    put(px, w, h, 42, 22, brass[0])

    # Left runner front curled sleigh scroll (x = 14..17, y = 23..28)
    hline(px, w, h, 14, 16, 23, brass[0])
    put(px, w, h, 13, 24, brass[0])
    hline(px, w, h, 14, 16, 24, brass[5])
    put(px, w, h, 17, 24, brass[0])
    put(px, w, h, 13, 25, brass[0])
    put(px, w, h, 14, 25, brass[3])
    put(px, w, h, 15, 25, brass[0])
    put(px, w, h, 16, 25, brass[4])
    put(px, w, h, 17, 25, brass[0])
    put(px, w, h, 16, 26, brass[4])
    put(px, w, h, 17, 26, brass[0])
    put(px, w, h, 15, 27, brass[0])
    put(px, w, h, 16, 27, brass[3])
    put(px, w, h, 17, 27, brass[0])
    put(px, w, h, 16, 28, brass[0])

    # Right runner front curled sleigh scroll (x = 30..33, y = 23..28)
    hline(px, w, h, 31, 33, 23, brass[0])
    put(px, w, h, 30, 24, brass[0])
    hline(px, w, h, 31, 33, 24, brass[4])
    put(px, w, h, 34, 24, brass[0])
    put(px, w, h, 30, 25, brass[0])
    put(px, w, h, 31, 25, brass[3])
    put(px, w, h, 32, 25, brass[0])
    put(px, w, h, 33, 25, brass[2])
    put(px, w, h, 34, 25, brass[0])
    put(px, w, h, 30, 26, brass[0])
    put(px, w, h, 31, 26, brass[3])
    put(px, w, h, 30, 27, brass[0])
    put(px, w, h, 31, 27, brass[2])
    put(px, w, h, 32, 27, brass[0])
    put(px, w, h, 31, 28, brass[0])

    # 3. Upturned Violet Umbrella Shallow Bowl (x = 3..44, y = 8..25)
    back_spans = [((3, 15), (12, 9), 1.0), ((12, 9), (23, 8), 1.2), ((23, 8), (35, 9), 1.2), ((35, 9), (44, 15), 1.0)]
    front_spans = [
        ((3, 15), (10, 19), 2.0),
        ((10, 19), (19, 21), 2.7),
        ((19, 21), (28, 21), 2.8),
        ((28, 21), (37, 19), 2.7),
        ((37, 19), (44, 15), 2.0),
    ]

    y_back = {}
    for (x0, y0), (x1, y1), dip in back_spans:
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            y_back[x] = int(round(y0 + (y1 - y0) * t + dip * math.sin(math.pi * t)))

    y_front = {}
    for (x0, y0), (x1, y1), arch in front_spans:
        for x in range(x0, x1 + 1):
            t = (x - x0) / float(x1 - x0)
            y_front[x] = int(round(y0 + (y1 - y0) * t - arch * math.sin(math.pi * t)))

    y_hull = {}
    for x in range(3, 45):
        nx = (x - 23.5) / 20.6
        y_hull[x] = int(round(15.0 + 10.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        if y_hull[x] < y_front[x]:
            y_hull[x] = y_front[x]

    # Fill open concave umbrella bowl interior (between y_back and y_front)
    for x in range(3, 45):
        yb = y_back[x]
        yf = y_front[x]
        for y in range(yb, yf + 1):
            if y == yb or x == 3 or x == 44:
                put(px, w, h, x, y, violet[0])
            elif y == yb + 1:
                put(px, w, h, x, y, violet[4] if x <= 19 else (violet[6] if x <= 36 else violet[5]))
            else:
                # Concave bowl lighting: left wall in soft shadow, right-back slope lit by top-left light
                if x <= 11:
                    c = violet[1] if x <= 8 else violet[2]
                elif x <= 18:
                    c = violet[2] if y <= 14 else violet[3]
                elif x <= 25:
                    c = violet[4] if y <= 15 else violet[2]
                elif x <= 36:
                    c = violet[6] if (28 <= x <= 34 and y <= 14) else violet[5]
                else:
                    c = violet[4] if x <= 40 else violet[2]
                put(px, w, h, x, y, c)

    # Radial brass umbrella ribs inside the open bowl radiating from central hub (23..24, 16)
    back_rib_targets = [((23, 16), (12, 10), brass[1]), ((23, 15), (23, 9), brass[2]), ((24, 16), (35, 10), brass[3])]
    front_rib_targets = [
        ((22, 16), (5, 15), brass[1]),
        ((22, 16), (11, 18), brass[2]),
        ((23, 17), (19, 20), brass[2]),
        ((24, 17), (28, 20), brass[3]),
        ((25, 16), (36, 18), brass[3]),
        ((25, 16), (42, 15), brass[2]),
    ]
    for (x0, y0), (x1, y1), rc in back_rib_targets + front_rib_targets:
        draw_line(px, w, h, x0, y0, x1, y1, rc)

    # Fill front exterior belly gores & prominent scalloped edge facing forward
    for x in range(3, 45):
        yf = y_front[x]
        yh = y_hull[x]

        # 1px dark interior tuck behind front scalloped rim for sharp 3/4 depth separation
        if yf - 1 > y_back[x] and 4 <= x <= 43:
            put(px, w, h, x, yf - 1, violet[0] if x >= 26 or x <= 7 else violet[1])

        for y in range(yf, yh + 1):
            if x == 3 or x == 44 or y == yh:
                put(px, w, h, x, y, violet[0])
                continue
            if y == yf:
                # Forward-facing scalloped edge highlight
                if x <= 18:
                    c = violet[7] if x in (6, 7, 13, 14, 15, 16) else violet[6]
                elif x <= 27:
                    c = violet[7] if x in (23, 24) else violet[6]
                elif x <= 36:
                    c = violet[5]
                else:
                    c = violet[4]
                put(px, w, h, x, y, c)
            else:
                # Convex exterior gores below the scalloped edge
                if x <= 10:
                    c = violet[5] if y <= yf + 2 else violet[4]
                elif x <= 19:
                    c = violet[6] if (y == yf + 1 and 12 <= x <= 16) else (violet[5] if y <= yh - 2 else violet[4])
                elif x <= 28:
                    c = violet[4] if x <= 23 else (violet[3] if y <= yh - 2 else violet[2])
                elif x <= 37:
                    c = violet[3] if (y == yf + 1 and x <= 33) else (violet[2] if y <= yh - 2 else violet[1])
                else:
                    c = violet[1]
                put(px, w, h, x, y, c)

    # Curved exterior gore seam lines from front rib tips down toward bottom keel
    draw_line(px, w, h, 10, 20, 12, 23, violet[2])
    draw_line(px, w, h, 19, 21, 20, 24, violet[2])
    draw_line(px, w, h, 28, 21, 27, 24, violet[1])
    draw_line(px, w, h, 37, 20, 35, 23, violet[1])

    # Gleaming brass rib-tip beads at every scallop point along the forward rim
    for rx, ry, hi, lo in (
        (3, 15, brass[4], brass[2]),
        (10, 19, brass[5], brass[3]),
        (19, 21, brass[5], brass[3]),
        (28, 21, brass[4], brass[2]),
        (37, 19, brass[3], brass[1]),
        (44, 15, brass[3], brass[1]),
    ):
        put(px, w, h, rx, ry, hi)
        if ry + 1 <= y_hull[rx]:
            put(px, w, h, rx, ry + 1, lo)

    # 4. Thick hooked handle rising from the central hub inside the open bowl (y = 1..17)
    # Central brass rib hub anchored inside the bowl floor
    hline(px, w, h, 22, 25, 17, brass[0])
    put(px, w, h, 21, 16, brass[0])
    put(px, w, h, 22, 16, brass[4])
    put(px, w, h, 23, 16, brass[5])
    put(px, w, h, 24, 16, brass[3])
    put(px, w, h, 25, 16, brass[2])
    put(px, w, h, 26, 16, brass[0])

    put(px, w, h, 22, 15, brass[0])
    put(px, w, h, 23, 15, brass[4])
    put(px, w, h, 24, 15, brass[2])
    put(px, w, h, 25, 15, brass[0])

    # Thick vertical shaft rising out of the bowl (x = 22..25, y = 5..14)
    for y in range(5, 15):
        if y == 10:
            # Brass collar band
            put(px, w, h, 22, y, brass[0])
            put(px, w, h, 23, y, brass[5])
            put(px, w, h, 24, y, brass[3])
            put(px, w, h, 25, y, brass[0])
        else:
            put(px, w, h, 22, y, wood[0])
            put(px, w, h, 23, y, wood[6] if y < 10 else wood[5])
            put(px, w, h, 24, y, wood[4] if y < 10 else wood[3])
            put(px, w, h, 25, y, wood[0])

    # Thick curved J-hook crook crowning above the back rim (y = 1..8, x = 22..32)
    hline(px, w, h, 25, 29, 1, wood[0])

    hline(px, w, h, 23, 24, 2, wood[0])
    hline(px, w, h, 25, 27, 2, cedar[5])
    hline(px, w, h, 28, 29, 2, wood[6])
    hline(px, w, h, 30, 31, 2, wood[0])

    put(px, w, h, 22, 3, wood[0])
    hline(px, w, h, 23, 24, 3, cedar[5])
    hline(px, w, h, 25, 28, 3, wood[5])
    hline(px, w, h, 29, 30, 3, wood[4])
    put(px, w, h, 31, 3, wood[3])
    put(px, w, h, 32, 3, wood[0])

    put(px, w, h, 22, 4, wood[0])
    put(px, w, h, 23, 4, wood[6])
    put(px, w, h, 24, 4, wood[5])
    put(px, w, h, 25, 4, wood[3])
    hline(px, w, h, 26, 28, 4, wood[0])
    put(px, w, h, 29, 4, wood[5])
    put(px, w, h, 30, 4, wood[4])
    put(px, w, h, 31, 4, wood[2])
    put(px, w, h, 32, 4, wood[0])

    # Descending right tip of the thick hooked handle with blunt brass end-cap
    put(px, w, h, 29, 5, wood[0])
    put(px, w, h, 30, 5, wood[5])
    put(px, w, h, 31, 5, wood[3])
    put(px, w, h, 32, 5, wood[0])

    put(px, w, h, 29, 6, wood[0])
    put(px, w, h, 30, 6, wood[4])
    put(px, w, h, 31, 6, wood[2])
    put(px, w, h, 32, 6, wood[0])

    put(px, w, h, 29, 7, brass[0])
    put(px, w, h, 30, 7, brass[4])
    put(px, w, h, 31, 7, brass[2])
    put(px, w, h, 32, 7, brass[0])

    hline(px, w, h, 30, 31, 8, brass[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-inkcap-writing-chair", (32, 48), draw_inkcap_writing_chair()),
        ("fa-unrolling-carpet-hamper", (32, 32), draw_unrolling_carpet_hamper()),
        ("fa-wizards-umbrella-sled", (48, 32), draw_wizards_umbrella_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()