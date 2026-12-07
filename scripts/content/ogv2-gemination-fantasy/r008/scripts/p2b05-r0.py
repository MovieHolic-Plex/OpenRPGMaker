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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_moth_screen():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under splayed feet and central crest base
    draw.polygon([(3, 28), (11, 28), (10, 30), (4, 30)], fill=c("kuro", 1))
    draw.polygon([(20, 28), (28, 28), (27, 30), (21, 30)], fill=c("kuro", 1))
    draw.rectangle([11, 27, 20, 28], fill=c("kuro", 1))
    hspan(img, 29, 5, 9, c("kuro", 0))
    hspan(img, 29, 22, 26, c("kuro", 0))
    hspan(img, 28, 13, 18, c("kuro", 0))

    # Rear stabilizing splayed toes (3/4 depth behind screen)
    draw.rectangle([3, 25, 6, 27], fill=c("cha", 0))
    put(img, 4, 25, c("cha", 3))
    put(img, 5, 25, c("cha", 3))
    put(img, 4, 26, c("cha", 2))
    put(img, 5, 26, c("cha", 2))

    draw.rectangle([25, 25, 28, 27], fill=c("cha", 0))
    put(img, 26, 25, c("cha", 2))
    put(img, 27, 25, c("cha", 2))
    put(img, 26, 26, c("cha", 1))
    put(img, 27, 26, c("cha", 1))

    # Blunt moth-wing row spans (left wing x0..x1; right wing mirrored 31-x1..31-x0)
    left_spans = {
        4: (5, 11),
        5: (3, 13),
        6: (2, 14),
        7: (1, 14),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
        11: (1, 14),
        12: (1, 14),
        13: (1, 14),
        14: (1, 14),
        15: (1, 14),
        16: (2, 14),
        17: (3, 14),  # blunt waist notch between forewing and hindwing lobes
        18: (2, 14),
        19: (2, 14),
        20: (2, 14),
        21: (2, 14),
        22: (3, 14),
        23: (4, 14),
        24: (5, 12),
    }

    # Base bronze fill for both wings
    for y, (lx0, lx1) in left_spans.items():
        hspan(img, y, lx0, lx1, c("cha", 0))
        rx0, rx1 = 31 - lx1, 31 - lx0
        hspan(img, y, rx0, rx1, c("cha", 0))

    # 3/4 Top plane: broad curved bronze wing hoods (y=5..9, ~25-30% height with crest)
    for y in range(5, 9):
        lx0, lx1 = left_spans[y]
        for x in range(lx0 + 1, lx1):
            if y == 5:
                shade = 7 if x <= 9 else 6
            elif y == 6:
                shade = 6 if x <= 10 else 5
            elif y == 7:
                shade = 5 if x <= 11 else 4
            else:  # y == 8: bright front brow ridge separating top plane from front face
                shade = 7 if 4 <= x <= 11 else 6
            put(img, x, y, c("cha", shade))

        rx0, rx1 = 31 - lx1, 31 - lx0
        for x in range(rx0 + 1, rx1):
            if y == 5:
                shade = 6 if x <= 23 else 5
            elif y == 6:
                shade = 5 if x <= 24 else 4
            elif y == 7:
                shade = 4 if x <= 25 else 3
            else:  # y == 8: front brow ridge on right wing
                shade = 6 if 19 <= x <= 26 else 5
            put(img, x, y, c("cha", shade))

    # Underside lip & outer bronze wing bezels (y=9..23)
    for y in range(9, 24):
        lx0, lx1 = left_spans[y]
        rx0, rx1 = 31 - lx1, 31 - lx0
        # Left wing outer lit bronze rim
        if y < 23:
            put(img, lx0 + 1, y, c("cha", 6 if y <= 14 else 5))
            if lx0 + 2 <= 4:
                put(img, lx0 + 2, y, c("cha", 4 if y <= 15 else 3))
        else:
            hspan(img, 23, 5, 13, c("cha", 4))
            put(img, 5, 23, c("cha", 5))
            put(img, 13, 23, c("cha", 2))

        # Right wing outer shaded bronze rim
        if y < 23:
            put(img, rx1 - 1, y, c("cha", 3 if y <= 14 else 2))
            if rx1 - 2 >= 27:
                put(img, rx1 - 2, y, c("cha", 4 if y <= 15 else 3))
        else:
            hspan(img, 23, 18, 26, c("cha", 3))
            put(img, 18, 23, c("cha", 4))
            put(img, 26, 23, c("cha", 2))

    # Overhang shadow row directly beneath curved top hood
    hspan(img, 9, 3, 13, c("cha", 1))
    put(img, 2, 9, c("cha", 5))
    hspan(img, 9, 18, 28, c("cha", 1))
    put(img, 29, 9, c("cha", 3))

    # Recessed amber mesh panels on both blunt moth wings
    for y in range(10, 23):
        lx_min = max(left_spans[y][0] + 2, 4)
        lx_max = 13
        if y == 22:
            lx_min, lx_max = 5, 12
        for x in range(lx_min, lx_max + 1):
            if y == 10:
                col = c("orange", 0 if (x + y) % 2 else 1)
            elif x == lx_min:
                col = c("orange", 1 if (x + y) % 2 else 2)
            else:
                if (x + y) % 2 == 0:
                    col = c("orange", 5 if (x >= 9 and y <= 16) else (4 if y <= 18 else 3))
                else:
                    col = c("orange", 2 if y <= 18 else 1)
            put(img, x, y, col)

        rx_min = 18
        rx_max = min(31 - left_spans[y][0] - 2, 27)
        if y == 22:
            rx_min, rx_max = 19, 26
        for x in range(rx_min, rx_max + 1):
            if y == 10 or x == rx_min:
                col = c("orange", 0 if (x + y) % 2 else 1)
            else:
                if (x + y) % 2 == 0:
                    col = c("orange", 4 if (x <= 23 and y <= 17) else 3)
                else:
                    col = c("orange", 2 if (x <= 24 and y <= 17) else 1)
            put(img, x, y, col)

    # Subtle amber wing venation lines radiating from central crest
    for px_x, px_y in [(12, 12), (11, 13), (12, 18), (11, 19), (19, 12), (20, 13), (19, 18), (20, 19)]:
        put(img, px_x, px_y, c("orange", 1))

    # Two dark eyespots facing forward (centered in left & right wings with glowing amber ocellus rings)
    def draw_eyespot(cx, cy):
        ring_coords = [
            (cx - 1, cy - 3, 5), (cx, cy - 3, 5), (cx + 1, cy - 3, 5),
            (cx - 2, cy - 2, 5), (cx + 2, cy - 2, 4),
            (cx - 3, cy - 1, 5), (cx + 3, cy - 1, 4),
            (cx - 3, cy, 5),     (cx + 3, cy, 4),
            (cx - 3, cy + 1, 4), (cx + 3, cy + 1, 3),
            (cx - 2, cy + 2, 4), (cx + 2, cy + 2, 3),
            (cx - 1, cy + 3, 3), (cx, cy + 3, 3), (cx + 1, cy + 3, 3),
        ]
        for rx, ry, shade in ring_coords:
            put(img, rx, ry, c("orange", shade))

        for dy in range(-2, 3):
            span = 1 if abs(dy) == 2 else 2
            for dx in range(-span, span + 1):
                if (dx, dy) in [(-1, -1), (0, -2)]:
                    shade = 2  # tiny dark-violet sheen
                elif dx + dy >= 1:
                    shade = 1
                else:
                    shade = 0
                put(img, cx + dx, cy + dy, c("ink", shade))

    draw_eyespot(8, 15)
    draw_eyespot(23, 15)

    # Raised central bronze crest (3/4 domed moth thorax + swept antennae plumes + central spine)
    draw.rectangle([14, 7, 17, 25], fill=c("cha", 0))
    for y in range(8, 25):
        put(img, 13, y, c("cha", 0 if y in (8, 24) else 1))
        put(img, 18, y, c("cha", 0))
        put(img, 14, y, c("cha", 6 if y <= 16 else 5))
        put(img, 15, y, c("cha", 7 if y <= 13 else 6))
        put(img, 16, y, c("cha", 5 if y <= 15 else 4))
        put(img, 17, y, c("cha", 3 if y <= 15 else 2))

    # Lower central spine finial drop
    hspan(img, 25, 14, 17, c("cha", 0))
    put(img, 15, 25, c("cha", 5))
    put(img, 16, 25, c("cha", 3))
    hspan(img, 26, 15, 16, c("cha", 0))

    # Sculpted raised crest dome & plumed moth antennae (y=1..8)
    hspan(img, 1, 11, 12, c("cha", 0))
    hspan(img, 1, 19, 20, c("cha", 0))
    hspan(img, 2, 10, 21, c("cha", 0))
    put(img, 11, 2, c("cha", 7))
    put(img, 12, 2, c("cha", 6))
    put(img, 19, 2, c("cha", 5))
    put(img, 20, 2, c("cha", 5))

    hspan(img, 3, 10, 21, c("cha", 0))
    put(img, 11, 3, c("cha", 6))
    put(img, 12, 3, c("cha", 5))
    hspan(img, 3, 14, 16, c("cha", 7))
    put(img, 17, 3, c("cha", 6))
    put(img, 19, 3, c("cha", 4))
    put(img, 20, 3, c("cha", 3))

    # 3/4 top surface of central raised crest boss (y=4..7)
    for y in range(4, 8):
        put(img, 12, y, c("cha", 0))
        put(img, 19, y, c("cha", 0))
    hspan(img, 4, 13, 16, c("cha", 7))
    hspan(img, 4, 17, 18, c("cha", 5))
    put(img, 13, 5, c("cha", 6))
    hspan(img, 5, 14, 16, c("cha", 7))
    put(img, 17, 5, c("cha", 5))
    put(img, 18, 5, c("cha", 4))
    hspan(img, 6, 13, 16, c("cha", 6))
    hspan(img, 6, 17, 18, c("cha", 4))
    hspan(img, 7, 13, 18, c("cha", 2))
    put(img, 14, 7, c("cha", 5))
    put(img, 15, 7, c("cha", 6))

    # Warm amber-gold inset cabochon on crest chest
    put(img, 15, 9, c("orange", 5))
    put(img, 16, 9, c("orange", 4))
    put(img, 15, 10, c("orange", 4))
    put(img, 16, 10, c("orange", 2))

    # Forward-splaying bronze feet (visible 3/4 top planes + front edges)
    # Left front splayed foot
    draw.polygon([(8, 24), (10, 24), (9, 28), (5, 29), (4, 27)], fill=c("cha", 0))
    hspan(img, 25, 7, 9, c("cha", 5))
    put(img, 6, 25, c("cha", 0))
    put(img, 10, 25, c("cha", 0))
    hspan(img, 26, 5, 8, c("cha", 6))
    put(img, 5, 26, c("cha", 7))
    put(img, 4, 26, c("cha", 0))
    put(img, 9, 26, c("cha", 0))
    hspan(img, 27, 5, 8, c("cha", 5))
    put(img, 5, 27, c("cha", 6))
    put(img, 4, 27, c("cha", 0))
    put(img, 9, 27, c("cha", 0))
    hspan(img, 28, 5, 8, c("cha", 3))
    put(img, 4, 28, c("cha", 0))
    put(img, 9, 28, c("cha", 0))
    hspan(img, 29, 5, 8, c("cha", 0))

    # Right front splayed foot
    draw.polygon([(21, 24), (23, 24), (27, 27), (26, 29), (22, 28)], fill=c("cha", 0))
    hspan(img, 25, 22, 24, c("cha", 4))
    put(img, 21, 25, c("cha", 0))
    put(img, 25, 25, c("cha", 0))
    hspan(img, 26, 23, 26, c("cha", 5))
    put(img, 22, 26, c("cha", 0))
    put(img, 27, 26, c("cha", 0))
    hspan(img, 27, 23, 26, c("cha", 4))
    put(img, 26, 27, c("cha", 3))
    put(img, 22, 27, c("cha", 0))
    put(img, 27, 27, c("cha", 0))
    hspan(img, 28, 23, 26, c("cha", 2))
    put(img, 22, 28, c("cha", 0))
    put(img, 27, 28, c("cha", 0))
    hspan(img, 29, 23, 26, c("cha", 0))

    return img


def draw_petal_footstool():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Opaque dark contact shadow beneath stool and between the 3 root feet
    hspan(img, 13, 4, 11, c("kuro", 1))
    hspan(img, 14, 3, 12, c("kuro", 1))
    hspan(img, 14, 5, 10, c("kuro", 0))
    hspan(img, 15, 6, 9, c("kuro", 1))

    # Pale root wood under-ring
    draw.rectangle([3, 10, 12, 12], fill=c("cream", 0))
    hspan(img, 11, 4, 11, c("cream", 1))

    # Left pale root foot curling outward to the left
    put(img, 1, 10, c("cream", 0))
    put(img, 0, 11, c("cream", 0))
    put(img, 1, 11, c("cream", 5))
    put(img, 2, 11, c("cream", 0))
    put(img, 3, 11, c("cream", 3))
    put(img, 4, 11, c("cream", 2))

    put(img, 0, 12, c("cream", 0))
    put(img, 1, 12, c("cream", 4))
    put(img, 2, 12, c("cream", 4))
    put(img, 3, 12, c("cream", 3))
    put(img, 4, 12, c("cream", 1))
    put(img, 5, 12, c("cream", 0))

    put(img, 1, 13, c("cream", 0))
    put(img, 2, 13, c("cream", 2))
    put(img, 3, 13, c("cream", 1))
    put(img, 4, 13, c("cream", 0))
    put(img, 2, 14, c("cream", 0))
    put(img, 3, 14, c("cream", 0))

    # Right pale root foot curling outward to the right
    put(img, 14, 10, c("cream", 0))
    put(img, 15, 11, c("cream", 0))
    put(img, 14, 11, c("cream", 4))
    put(img, 13, 11, c("cream", 0))
    put(img, 12, 11, c("cream", 2))
    put(img, 11, 11, c("cream", 1))

    put(img, 15, 12, c("cream", 0))
    put(img, 14, 12, c("cream", 3))
    put(img, 13, 12, c("cream", 3))
    put(img, 12, 12, c("cream", 2))
    put(img, 11, 12, c("cream", 1))
    put(img, 10, 12, c("cream", 0))

    put(img, 14, 13, c("cream", 0))
    put(img, 13, 13, c("cream", 1))
    put(img, 12, 13, c("cream", 1))
    put(img, 11, 13, c("cream", 0))
    put(img, 13, 14, c("cream", 0))
    put(img, 12, 14, c("cream", 0))

    # Front-center pale root foot curling outward/forward beneath front edge
    put(img, 6, 11, c("cream", 0))
    put(img, 7, 11, c("cream", 2))
    put(img, 8, 11, c("cream", 1))
    put(img, 9, 11, c("cream", 0))

    put(img, 6, 12, c("cream", 0))
    put(img, 7, 12, c("cream", 3))
    put(img, 8, 12, c("cream", 2))
    put(img, 9, 12, c("cream", 0))

    put(img, 6, 13, c("cream", 0))
    put(img, 7, 13, c("cream", 5))
    put(img, 8, 13, c("cream", 4))
    put(img, 9, 13, c("cream", 2))
    put(img, 10, 13, c("cream", 0))

    put(img, 6, 14, c("cream", 0))
    put(img, 7, 14, c("cream", 3))
    put(img, 8, 14, c("cream", 2))
    put(img, 9, 14, c("cream", 0))
    put(img, 10, 14, c("cream", 0))

    put(img, 7, 15, c("cream", 0))
    put(img, 8, 15, c("cream", 0))

    # Violet cushion pinched into 5 fat petals (true violet ramp outlined in ink[0])
    # Shorthand violet palette: V0=ink[0], V1=ink[1], V2=ink[2], V3=concrete[1], V4=white[0], V5=white[1]
    V = [
        c("ink", 0),       # 0: darkest violet outline & center pinch
        c("ink", 1),       # 1: deep crease & lower-right shadow
        c("ink", 2),       # 2: dark violet bolster shade
        c("concrete", 1),  # 3: mid violet body
        c("white", 0),     # 4: lit lavender-violet top
        c("white", 1),     # 5: bright top-left petal highlight
    ]

    cushion_rows = {
        1: (0, [None, None, None, None, 0, 0, 0, None, None, 0, 0, 0]),
        2: (3, [0, 5, 5, 4, 0, 0, 4, 4, 3, 0]),
        3: (3, [0, 5, 4, 3, 2, 1, 4, 3, 3, 0]),
        4: (1, [0, 0, 1, 1, 3, 2, 1, 1, 2, 3, 1, 1, 0, 0]),
        5: (1, [0, 5, 5, 4, 2, 1, 0, 0, 1, 2, 4, 3, 3, 0]),
        6: (1, [0, 5, 4, 4, 3, 1, 5, 4, 1, 3, 3, 2, 2, 0]),
        7: (1, [0, 4, 3, 2, 1, 5, 4, 4, 3, 1, 3, 2, 1, 0]),
        8: (2, [0, 2, 1, 0, 4, 3, 3, 2, 0, 1, 1, 0]),
        9: (3, [0, 0, 0, 2, 2, 1, 1, 0, 0, 0]),
        10: (6, [0, 0, 0, 0]),
    }

    for y, (start_x, vals) in cushion_rows.items():
        for offset, v_idx in enumerate(vals):
            if v_idx is not None:
                put(img, start_x + offset, y, V[v_idx])

    return img


def draw_reed_pipes():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under crescent elm foot
    draw.polygon([(3, 28), (11, 27), (20, 27), (28, 28), (27, 30), (22, 30), (19, 28), (12, 28), (9, 30), (4, 30)], fill=c("kuro", 1))
    hspan(img, 29, 4, 8, c("kuro", 0))
    hspan(img, 29, 23, 27, c("kuro", 0))
    hspan(img, 27, 11, 20, c("kuro", 0))

    # Crescent elm foot (3/4 curved top deck + forward-sweeping crescent horns + front face)
    crescent_spans = {
        20: (10, 21),
        21: (5, 26),
        22: (2, 29),
        23: (1, 30),
        24: (1, 30),
        25: (1, 30),
        26: (2, 29),
    }
    for y, (x0, x1) in crescent_spans.items():
        hspan(img, y, x0, x1, c("wood", 0))

    # Fill 3/4 crescent elm top deck (y=21..26 on horns, y=21..24 in central saddle)
    for y in range(21, 27):
        x0, x1 = crescent_spans[y]
        for x in range(x0 + 1, x1):
            # Carve central concave crescent bay below y=24
            if y >= 25 and 10 <= x <= 21:
                continue
            if y == 26 and 9 <= x <= 22:
                continue
            # Top-left to bottom-right elm wood lighting & curved wood grain
            if x <= 8:
                shade = 6 if (y <= 24 and (x + y) % 3 != 0) else 5
            elif x <= 18:
                shade = 5 if (x + y) % 4 != 0 else 4
            elif x <= 24:
                shade = 4
            else:
                shade = 4 if (y <= 24 and x <= 27) else 3
            put(img, x, y, c("wood", shade))

    # Front vertical thickness & curved inner crescent bay of elm foot
    # Central concave saddle front face (x=10..21, y=24..27)
    hspan(img, 24, 10, 21, c("wood", 6))
    for x in range(15, 22):
        put(img, x, 24, c("wood", 5))
    for x in range(10, 22):
        put(img, x, 25, c("wood", 3 if x <= 15 else 2))
        put(img, x, 26, c("wood", 2 if x <= 14 else 1))
        put(img, x, 27, c("wood", 0))

    # Transition steps into left and right forward crescent horns
    for x in (9, 10):
        put(img, x, 25, c("wood", 5))
        put(img, x, 26, c("wood", 3))
        put(img, x, 27, c("wood", 2))
        put(img, x, 28, c("wood", 0))
    for x in (21, 22):
        put(img, x, 25, c("wood", 4))
        put(img, x, 26, c("wood", 2))
        put(img, x, 27, c("wood", 1))
        put(img, x, 28, c("wood", 0))

    # Left forward crescent horn tip (x=2..8, y=26..29)
    hspan(img, 26, 3, 8, c("wood", 6))
    put(img, 8, 26, c("wood", 5))
    put(img, 9, 26, c("wood", 0))  # inner horn curl outline
    put(img, 2, 26, c("wood", 0))
    put(img, 2, 27, c("wood", 0))
    hspan(img, 27, 3, 8, c("wood", 4))
    put(img, 8, 27, c("wood", 3))
    put(img, 9, 27, c("wood", 0))
    put(img, 3, 28, c("wood", 0))
    hspan(img, 28, 4, 8, c("wood", 2))
    put(img, 9, 28, c("wood", 0))
    hspan(img, 29, 4, 8, c("wood", 0))

    # Right forward crescent horn tip (x=23..29, y=26..29)
    hspan(img, 26, 23, 28, c("wood", 5))
    put(img, 27, 26, c("wood", 4))
    put(img, 28, 26, c("wood", 4))
    put(img, 22, 26, c("wood", 0))  # inner horn curl outline
    put(img, 29, 26, c("wood", 0))
    put(img, 29, 27, c("wood", 0))
    hspan(img, 27, 23, 28, c("wood", 2))
    put(img, 22, 27, c("wood", 0))
    put(img, 28, 28, c("wood", 0))
    hspan(img, 28, 23, 27, c("wood", 1))
    put(img, 22, 28, c("wood", 0))
    hspan(img, 29, 23, 27, c("wood", 0))

    # Five thick golden reeds of descending height standing in the crescent elm foot
    # Each reed: (x0, top_y, base_y, node_y, brightness_bias)
    reeds = [
        (3, 1, 24, 9, 1),
        (8, 3, 23, 11, 1),
        (13, 5, 22, 12, 0),
        (18, 8, 23, None, 0),
        (23, 10, 24, None, -1),
    ]

    for idx, (x0, ty, by, node_y, bias) in enumerate(reeds):
        # Socket collar in crescent elm deck
        put(img, x0 + 1, by + 1, c("wood", 1))
        put(img, x0 + 2, by + 1, c("wood", 0))
        put(img, x0 + 3, by + 1, c("wood", 0))
        put(img, x0 + 4, by + 1, c("wood", 1))

        # Cylindrical reed shaft (y = ty+3 .. by)
        for y in range(ty + 3, by + 1):
            put(img, x0, y, c("yellow", 0))
            put(img, x0 + 5, y, c("yellow", 0))

            s1 = max(2, min(5, 5 + (0 if bias >= 0 else -1) - (1 if y > by - 3 else 0)))
            s2 = max(2, min(5, 4 + bias if bias < 0 else 4))
            s3 = max(1, min(4, 3 + (bias if bias < 0 else 0)))
            s4 = 1

            if node_y is not None and y == node_y:
                # Subtle horizontal reed joint ring
                put(img, x0 + 1, y, c("yellow", 3))
                put(img, x0 + 2, y, c("yellow", 2))
                put(img, x0 + 3, y, c("yellow", 1))
                put(img, x0 + 4, y, c("yellow", 0))
            elif node_y is not None and y == node_y + 1:
                put(img, x0 + 1, y, c("yellow", 5))
                put(img, x0 + 2, y, c("yellow", 5))
                put(img, x0 + 3, y, c("yellow", 3))
                put(img, x0 + 4, y, c("yellow", 1))
            else:
                put(img, x0 + 1, y, c("yellow", s1))
                put(img, x0 + 2, y, c("yellow", s2))
                put(img, x0 + 3, y, c("yellow", s3))
                put(img, x0 + 4, y, c("yellow", s4))

        # Rounded cylinder base curve sitting inside elm socket
        put(img, x0 + 1, by, c("yellow", 2))
        put(img, x0 + 2, by, c("yellow", 3))
        put(img, x0 + 3, by, c("yellow", 2))
        put(img, x0 + 4, by, c("yellow", 1))

        # 3/4 elliptical dark open mouth at the sloping top of each reed (ty .. ty+3)
        hspan(img, ty, x0 + 1, x0 + 4, c("yellow", 0))

        put(img, x0, ty + 1, c("yellow", 0))
        put(img, x0 + 1, ty + 1, c("yellow", 2))
        put(img, x0 + 2, ty + 1, c("darkwood", 0))
        put(img, x0 + 3, ty + 1, c("darkwood", 0))
        put(img, x0 + 4, ty + 1, c("yellow", 0))
        put(img, x0 + 5, ty + 1, c("yellow", 0))

        put(img, x0, ty + 2, c("yellow", 0))
        put(img, x0 + 1, ty + 2, c("darkwood", 0))
        put(img, x0 + 2, ty + 2, c("darkwood", 0))
        put(img, x0 + 3, ty + 2, c("darkwood", 1))
        put(img, x0 + 4, ty + 2, c("yellow", 0))
        put(img, x0 + 5, ty + 2, c("yellow", 0))

        # Crisp front golden mouth rim catching top-left light
        put(img, x0, ty + 3, c("yellow", 0))
        put(img, x0 + 1, ty + 3, c("yellow", 5 if idx <= 3 else 4))
        put(img, x0 + 2, ty + 3, c("yellow", 5))
        put(img, x0 + 3, ty + 3, c("yellow", 4))
        put(img, x0 + 4, ty + 3, c("yellow", 3 if idx <= 2 else 2))
        put(img, x0 + 5, ty + 3, c("yellow", 0))

    # Broad green binding across the front (curved 3/4 wrap around all 5 reeds)
    for x in range(2, 30):
        # Follows the crescent curve: outer reeds sit 1px further forward
        y_top = 16 if (x <= 7 or x >= 24) else 15
        y_bot = y_top + 5

        if x in (2, 29):
            for y in range(y_top + 1, y_bot):
                put(img, x, y, c("green", 0))
            continue

        put(img, x, y_top, c("green", 0))
        put(img, x, y_bot, c("green", 0))

        # Cast shadow on golden reed shaft right below binding
        if 3 < x < 28 and x not in (8, 13, 18, 23):
            put(img, x, y_bot + 1, c("yellow", 1 if (x % 5 in (1, 2)) else 0))

        # Vertical lashing seams & cord knots between adjacent reeds
        if x in (8, 13, 18, 23):
            put(img, x, y_top + 1, c("green", 3 if x <= 18 else 2))
            put(img, x, y_top + 2, c("green", 1))
            put(img, x, y_top + 3, c("green", 0))
            put(img, x, y_top + 4, c("green", 1))
        elif x in (7, 9, 12, 14, 17, 19, 22, 24):
            # Raised vertical binding cord cinching the reeds
            lit = x < 18
            put(img, x, y_top + 1, c("green", 5 if lit else 4))
            put(img, x, y_top + 2, c("green", 4 if lit else 3))
            put(img, x, y_top + 3, c("green", 3 if lit else 2))
            put(img, x, y_top + 4, c("green", 2 if lit else 1))
        else:
            # Horizontal broad double-braided green strap across each reed belly
            if x <= 12:
                s_lip, s_hi, s_mid, s_lo = 5, 4, 2, 3
            elif x <= 22:
                s_lip, s_hi, s_mid, s_lo = 4, 3, 1, 2
            else:
                s_lip, s_hi, s_mid, s_lo = 3, 2, 1, 1
            put(img, x, y_top + 1, c("green", s_lip))
            put(img, x, y_top + 2, c("green", s_hi))
            put(img, x, y_top + 3, c("green", s_mid))
            put(img, x, y_top + 4, c("green", s_lo))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-moth-screen", (32, 32), draw_moth_screen()),
        ("fa-elven-petal-footstool", (16, 16), draw_petal_footstool()),
        ("fa-elven-reed-pipes", (32, 32), draw_reed_pipes()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()