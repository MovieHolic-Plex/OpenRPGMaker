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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_hammerhead_quilt_chest():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = P["ink"]
    steel = P["steel"]
    wood = P["wood"]
    cedar = P["cedar"]
    darkwood = P["darkwood"]
    red = P["red"]
    cream = P["cream"]

    # 1. Opaque contact shadow matching the flared square-hammerhead silhouette
    hline(img, 3, 11, 28, ink[0])
    hline(img, 4, 10, 29, ink[1])
    px(img, 2, 27, ink[1])

    hline(img, 12, 35, 27, ink[0])
    hline(img, 13, 34, 28, ink[1])

    hline(img, 36, 44, 28, ink[0])
    hline(img, 37, 43, 29, ink[1])
    px(img, 45, 27, ink[1])

    # 2. Central wooden chest lower box (x=12..35, y=16..26)
    fill_rect(img, 12, 16, 35, 25, wood[3])
    hline(img, 12, 35, 26, wood[0])
    hline(img, 12, 35, 25, wood[2])
    fill_rect(img, 30, 17, 35, 25, wood[2])

    # Plank seams and wood grain on base front
    hline(img, 12, 35, 21, wood[1])
    hline(img, 13, 27, 22, wood[4])
    fill_rect(img, 12, 17, 25, 20, wood[4])
    hline(img, 14, 17, 18, wood[5])
    hline(img, 15, 19, 23, wood[4])
    vline(img, 17, 17, 20, wood[3])
    vline(img, 28, 22, 25, wood[1])
    hline(img, 12, 20, 16, wood[1])

    # 3. Exposed dark chest interior cavity under lifted right lid corner
    fill_rect(img, 18, 12, 35, 16, darkwood[0])
    hline(img, 20, 35, 16, darkwood[2])
    hline(img, 22, 35, 13, darkwood[1])

    # 4. Wooden chest lid, hinged at back and lifted at front-right corner by the quilt
    for x in range(12, 36):
        if x <= 16:
            y_back, y_front = 6, 14
        elif x <= 20:
            y_back, y_front = 6, 13
        elif x <= 25:
            y_back, y_front = 6, 12
        elif x <= 30:
            y_back, y_front = 5, 11
        else:
            y_back, y_front = 5, 10

        # Back outline
        px(img, x, y_back - 1, wood[0])

        # Top plane of wooden lid
        y_mid = (y_back + y_front) // 2
        for y in range(y_back, y_front + 1):
            if y == y_back:
                c = cedar[4] if x < 26 else wood[5]
            elif y == y_mid:
                c = wood[2]
            elif y == y_mid + 1:
                c = cedar[4] if x < 24 else wood[5]
            elif y == y_front:
                c = cedar[5] if x < 24 else cedar[4]
            else:
                c = wood[5] if x < 25 else wood[4]
            px(img, x, y, c)

        # Lid front thickness rim + bottom outline
        px(img, x, y_front + 1, wood[4] if x < 27 else wood[3])
        px(img, x, y_front + 2, wood[0])

    # Subtle wood grain flecks on lid top plane
    hline(img, 14, 17, 8, cedar[4])
    hline(img, 26, 29, 7, wood[5])
    hline(img, 31, 34, 8, wood[3])

    # 5. Hammer-eye iron medallion on lid top & unlatched center lock clasp
    # Recessed hammer-eye plate on top of lid (reinforces smithing hammer head anatomy)
    fill_rect(img, 19, 8, 23, 11, steel[0])
    hline(img, 20, 22, 8, steel[4])
    px(img, 19, 9, steel[4])
    fill_rect(img, 20, 9, 22, 10, steel[1])
    px(img, 20, 9, steel[2])

    # Lower iron lock escutcheon on chest base front
    fill_rect(img, 19, 17, 23, 22, steel[0])
    fill_rect(img, 20, 18, 22, 21, steel[3])
    px(img, 20, 18, steel[5])
    px(img, 21, 18, steel[4])
    px(img, 21, 19, steel[0])
    px(img, 21, 20, steel[0])

    # Upper iron clasp tab lifted slightly with the ajar lid
    fill_rect(img, 20, 13, 22, 15, steel[0])
    px(img, 21, 13, steel[4])
    px(img, 21, 14, steel[3])

    # 6. Folded red quilt wedged in the front-right corner, propping the lid up
    # Cast shadow from overhanging quilt onto chest wood front
    fill_rect(img, 25, 19, 35, 23, wood[1])
    hline(img, 27, 34, 23, wood[1])
    px(img, 25, 22, wood[2])
    px(img, 35, 23, wood[2])

    # Upper rolled fold tucked right under lifted lid edge (x=23..35, y=12..17)
    hline(img, 24, 30, 14, red[1])
    hline(img, 31, 35, 13, red[1])
    fill_rect(img, 25, 15, 35, 17, red[3])
    fill_rect(img, 30, 14, 34, 16, red[4])
    hline(img, 31, 33, 14, red[5])
    px(img, 24, 15, red[0])
    px(img, 24, 16, red[0])
    px(img, 23, 15, darkwood[0])

    # Fold crease separating upper fold from lower hanging corner fold
    hline(img, 25, 28, 17, red[1])
    hline(img, 29, 34, 17, red[0])
    px(img, 35, 16, red[1])

    # Lower thick folded corner draping over front edge (x=25..35, y=18..22)
    fill_rect(img, 26, 18, 34, 20, red[3])
    hline(img, 27, 32, 18, red[4])
    hline(img, 28, 30, 18, red[5])
    hline(img, 28, 33, 21, red[2])
    px(img, 34, 19, red[2])
    px(img, 34, 20, red[1])

    # Red[0] outline around draping quilt flap
    vline(img, 25, 17, 20, red[0])
    px(img, 26, 21, red[0])
    px(img, 27, 21, red[0])
    hline(img, 28, 33, 22, red[0])
    px(img, 34, 21, red[0])
    vline(img, 35, 14, 20, red[0])

    # Quilt stitch tufts & cream hem piping
    px(img, 28, 15, cream[5])
    px(img, 32, 15, cream[5])
    px(img, 29, 19, cream[5])
    px(img, 33, 19, cream[4])
    hline(img, 28, 32, 20, cream[3])
    px(img, 30, 20, red[3])

    # 7. Broad Square Iron End Caps (Left: x=2..11, Right: x=36..45, y=4..27)
    # --- Left Broad Iron Hammer Face ---
    fill_rect(img, 3, 5, 9, 13, steel[4])
    fill_rect(img, 3, 15, 9, 26, steel[3])
    fill_rect(img, 4, 21, 9, 26, steel[2])

    # Outer forged chamfers & steel[0] outline
    hline(img, 3, 9, 4, steel[0])
    vline(img, 2, 5, 26, steel[0])
    hline(img, 3, 9, 27, steel[0])

    # Top-left bright bevels and specular corner on hammer face
    vline(img, 3, 5, 13, steel[5])
    hline(img, 4, 8, 5, steel[5])
    px(img, 3, 5, steel[6])
    px(img, 4, 5, steel[6])
    fill_rect(img, 6, 8, 8, 11, steel[3])
    hline(img, 3, 10, 13, steel[5])
    hline(img, 3, 10, 14, steel[1])
    vline(img, 3, 15, 25, steel[4])
    hline(img, 3, 9, 26, steel[1])

    # Left chamfered iron neck collar (x=10..11, y=5..26) clasping the wood
    px(img, 10, 5, steel[0])
    px(img, 11, 5, steel[0])
    px(img, 10, 26, steel[0])
    px(img, 11, 26, steel[0])
    vline(img, 10, 6, 12, steel[3])
    vline(img, 10, 15, 25, steel[2])
    vline(img, 11, 6, 25, steel[0])
    # Clamping strap teeth gripping onto wooden chest
    fill_rect(img, 11, 8, 12, 9, steel[0])
    px(img, 11, 8, steel[4])
    fill_rect(img, 11, 19, 12, 20, steel[0])
    px(img, 11, 19, steel[3])

    # Rivets on left iron cap
    for rx, ry in [(5, 7), (8, 7), (5, 17), (8, 17), (5, 24), (8, 24)]:
        px(img, rx, ry, steel[5])
        px(img, rx, ry + 1, steel[1])

    # --- Right Broad Iron Hammer Face ---
    # Right chamfered iron neck collar (x=36..37, y=5..26)
    px(img, 36, 5, steel[0])
    px(img, 37, 5, steel[0])
    px(img, 36, 26, steel[0])
    px(img, 37, 26, steel[0])
    vline(img, 36, 6, 25, steel[0])
    vline(img, 37, 6, 12, steel[4])
    px(img, 37, 13, steel[5])
    px(img, 37, 14, steel[1])
    vline(img, 37, 15, 25, steel[2])
    # Clamping strap tooth on lower front
    fill_rect(img, 35, 22, 36, 23, steel[0])
    px(img, 36, 22, steel[3])

    # Main right broad square striking block (x=38..45, y=4..27)
    fill_rect(img, 38, 5, 44, 13, steel[3])
    fill_rect(img, 38, 15, 44, 26, steel[2])
    fill_rect(img, 42, 15, 44, 26, steel[1])
    hline(img, 38, 44, 26, steel[1])

    hline(img, 38, 44, 4, steel[0])
    vline(img, 45, 5, 26, steel[0])
    hline(img, 38, 44, 27, steel[0])

    # Top-left edge catchlights and right-side shadow on right iron cap
    hline(img, 38, 42, 5, steel[4])
    vline(img, 38, 5, 12, steel[4])
    vline(img, 44, 6, 12, steel[2])
    hline(img, 38, 43, 13, steel[4])
    px(img, 44, 13, steel[3])
    hline(img, 38, 44, 14, steel[1])
    vline(img, 38, 15, 22, steel[3])

    # Rivets on right iron cap
    for rx, ry in [(39, 7), (42, 7), (39, 17), (42, 17), (39, 24), (42, 24)]:
        px(img, rx, ry, steel[4])
        px(img, rx, ry + 1, steel[0])

    return img


def draw_copper_kettle_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = P["ink"]
    steel = P["steel"]
    orange = P["orange"]
    soil = P["soil"]
    foliage = P["foliage"]
    moss = P["moss"]
    cream = P["cream"]

    # 1. Ground contact shadow under tripod feet and kettle base
    hline(img, 7, 24, 28, ink[1])
    hline(img, 9, 22, 29, ink[1])
    hline(img, 10, 21, 28, ink[0])
    hline(img, 13, 18, 29, ink[0])
    hline(img, 14, 17, 30, ink[1])

    # 2. Flanking left & right iron feet (tripod feet 1 and 2)
    # Left iron foot (x=7..10, y=24..28)
    fill_rect(img, 7, 25, 10, 27, steel[0])
    hline(img, 7, 9, 28, steel[0])
    px(img, 8, 25, steel[4])
    px(img, 9, 25, steel[3])
    px(img, 8, 26, steel[3])
    px(img, 9, 26, steel[2])
    px(img, 7, 27, steel[3])
    px(img, 8, 27, steel[2])

    # Right iron foot (x=21..24, y=24..28)
    fill_rect(img, 21, 25, 24, 27, steel[0])
    hline(img, 22, 24, 28, steel[0])
    px(img, 22, 25, steel[3])
    px(img, 23, 25, steel[2])
    px(img, 22, 26, steel[2])
    px(img, 23, 26, steel[1])
    px(img, 23, 27, steel[2])
    px(img, 24, 27, steel[1])

    # 3. Small copper ear loop handle on right side (x=25..29, y=16..22)
    fill_rect(img, 25, 16, 28, 22, orange[0])
    vline(img, 29, 17, 21, orange[0])
    hline(img, 26, 28, 17, orange[3])
    vline(img, 28, 18, 20, orange[2])
    hline(img, 26, 28, 21, orange[1])
    # Transparent hole inside handle loop
    fill_rect(img, 26, 18, 27, 20, (0, 0, 0, 0))
    px(img, 26, 18, orange[0])

    # 4. Squat copper kettle body (centered around cx=16, y=13..26)
    row_spans = {
        13: (8, 23),
        14: (8, 23),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (10, 21),
        26: (12, 19),
    }
    for y, (x1, x2) in row_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                x == x1
                or x == x2
                or y == 26
                or (y - 1 in row_spans and (x < row_spans[y - 1][0] or x > row_spans[y - 1][1]))
                or (y + 1 in row_spans and (x < row_spans[y + 1][0] or x > row_spans[y + 1][1]))
            )
            if is_edge and y >= 15:
                px(img, x, y, orange[0])
            else:
                # Smooth ellipsoidal top-left lighting centered at (11.0, 18.0)
                dx = (x - 11.0) / 8.5
                dy = (y - 18.0) / 5.5
                d = math.sqrt(dx * dx + dy * dy)
                if d < 0.32:
                    c = orange[5]
                elif d < 0.65:
                    c = orange[4]
                elif d < 1.05:
                    c = orange[3]
                elif d < 1.42:
                    c = orange[2]
                else:
                    c = orange[1]
                px(img, x, y, c)

    # Hammered copper belly band & metallic rim bounce highlight
    for x in range(7, 25):
        if x in (9, 10, 11):
            px(img, x, 20, orange[5])
        elif x < 17:
            px(img, x, 20, orange[2])
        else:
            px(img, x, 20, orange[1])
    px(img, 22, 23, orange[2])
    px(img, 23, 22, orange[2])

    # 5. Third iron foot at front-center (x=14..17, y=25..30) for unmistakable 3-foot tripod
    fill_rect(img, 14, 25, 17, 29, steel[0])
    hline(img, 15, 16, 30, steel[0])
    px(img, 15, 26, steel[5])
    px(img, 16, 26, steel[3])
    px(img, 15, 27, steel[4])
    px(img, 16, 27, steel[2])
    px(img, 15, 28, steel[3])
    px(img, 16, 28, steel[2])
    px(img, 15, 29, steel[2])
    px(img, 16, 29, steel[1])

    # 6. Broken copper spout jutting from lower-left belly (x=2..7, y=14..21)
    # Spout outline and body merging cleanly into left kettle wall
    spout_pixels = [
        (5, 17, orange[0]), (6, 18, orange[4]), (7, 19, orange[3]),
        (4, 16, orange[0]), (5, 18, orange[4]), (6, 19, orange[3]), (6, 20, orange[2]),
        (2, 15, orange[0]), (3, 16, orange[4]), (4, 17, orange[5]), (5, 19, orange[3]), (5, 20, orange[1]), (6, 21, orange[1]),
        (2, 16, orange[0]), (3, 17, orange[4]), (4, 18, orange[3]), (4, 19, orange[2]), (5, 21, orange[0]),
        (2, 17, orange[0]), (3, 18, orange[2]), (3, 19, orange[1]), (4, 20, orange[0]),
        (3, 20, orange[0]),
        # Jagged snapped spout rim & dark interior opening
        (5, 14, orange[0]), (5, 15, orange[4]), (5, 16, orange[3]),
        (4, 14, orange[0]), (3, 14, orange[0]),
        (3, 15, soil[0]), (4, 15, soil[0]), (4, 16, orange[1]),
        (2, 14, orange[0]),
    ]
    for sx, sy, sc in spout_pixels:
        px(img, sx, sy, sc)

    # 7. Open kettle top rim (back half) and dark potting soil inside
    for y in range(11, 16):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.8
            dy = (y - 13.3) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.72:
                    px(img, x, y, orange[0] if y == 11 else (orange[4] if x < 16 else orange[2]))
                else:
                    px(img, x, y, soil[1])

    hline(img, 10, 21, 10, orange[0])
    hline(img, 9, 22, 11, orange[0])
    hline(img, 10, 15, 11, orange[3])
    hline(img, 16, 21, 11, orange[2])

    # Soil texture lumps inside rim
    hline(img, 11, 20, 13, soil[2])
    px(img, 12, 13, soil[3])
    px(img, 15, 12, soil[3])
    px(img, 18, 13, soil[0])
    hline(img, 11, 20, 14, soil[0])

    # 8. Green onion shoot curling gracefully out of the broken left spout
    # Core pixels of curling spout shoot + explicit foliage[0] outline
    curl_outline = [
        (2, 14), (1, 13), (1, 12), (1, 11), (1, 10), (1, 9),
        (2, 8), (3, 7), (4, 7), (5, 7), (6, 8), (6, 9), (6, 10),
        (5, 10), (4, 9), (3, 10), (3, 11), (3, 12), (4, 13),
    ]
    for ox, oy in curl_outline:
        px(img, ox, oy, foliage[0])

    curl_fill = [
        (3, 15, moss[5]), (4, 15, foliage[4]),
        (2, 13, moss[5]), (3, 14, moss[4]), (3, 13, foliage[4]),
        (2, 12, foliage[5]), (2, 11, foliage[5]), (2, 10, foliage[6]),
        (2, 9, foliage[5]), (3, 9, foliage[4]),
        (3, 8, foliage[6]), (4, 8, foliage[6]), (5, 8, foliage[5]),
        (5, 9, foliage[4]),
    ]
    for cx, cy, cc in curl_fill:
        px(img, cx, cy, cc)

    # 9. Thick tubular green onion shoots rising from the open top
    def draw_shoot(points, widths, is_back=False):
        # First pass: dark green outline
        body_cells = []
        for idx, (sx, sy) in enumerate(points):
            w = widths[idx]
            x_start = sx
            x_end = sx + w - 1
            for bx in range(x_start, x_end + 1):
                body_cells.append((bx, sy, idx, bx - x_start, w))
                for nx, ny in [(bx - 1, sy), (bx + 1, sy), (bx, sy - 1), (bx, sy + 1)]:
                    if ny <= 14:
                        px(img, nx, ny, foliage[0])

        # Second pass: tubular shaded scallion body (pale base -> lush green stalk)
        total = len(points)
        for bx, sy, idx, offset, w in body_cells:
            if sy >= 14:
                c = cream[5] if (offset == 0 and not is_back) else moss[5]
            elif sy == 13:
                c = moss[5] if not is_back else foliage[3]
            elif is_back:
                c = foliage[3] if offset == 0 else foliage[2]
            else:
                if w == 1:
                    c = foliage[6] if idx > total - 3 else foliage[5]
                elif offset == 0:
                    c = foliage[6] if (4 <= sy <= 9) else foliage[5]
                elif offset == 1 and w >= 3:
                    c = foliage[4]
                else:
                    c = foliage[3]
            px(img, bx, sy, c)

    # Back shoots for cluster depth
    draw_shoot(
        [(15, 13), (15, 12), (15, 11), (15, 10), (15, 9), (15, 8), (15, 7), (15, 6), (16, 5), (16, 4), (16, 3)],
        [2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1],
        is_back=True,
    )
    draw_shoot(
        [(19, 14), (19, 13), (20, 12), (20, 11), (21, 10), (22, 9), (23, 8), (24, 7), (25, 7), (26, 8)],
        [2, 2, 2, 2, 2, 2, 2, 2, 1, 1],
        is_back=True,
    )

    # Front hero thick shoots (left, tall center, right-arching)
    draw_shoot(
        [(11, 14), (11, 13), (10, 12), (10, 11), (9, 10), (9, 9), (8, 8), (8, 7), (8, 6), (7, 5), (7, 4)],
        [2, 2, 3, 3, 3, 2, 2, 2, 2, 2, 1],
        is_back=False,
    )
    draw_shoot(
        [(17, 14), (17, 13), (17, 12), (18, 11), (18, 10), (18, 9), (19, 8), (19, 7), (20, 6), (21, 5), (22, 4)],
        [3, 3, 2, 2, 2, 2, 2, 2, 2, 1, 1],
        is_back=False,
    )
    draw_shoot(
        [(13, 14), (13, 13), (13, 12), (13, 11), (13, 10), (13, 9), (12, 8), (12, 7), (12, 6), (12, 5), (12, 4), (13, 3), (13, 2), (14, 1)],
        [3, 3, 3, 3, 3, 2, 3, 2, 2, 2, 2, 2, 1, 1],
        is_back=False,
    )

    # 10. Re-draw front arc of rolled copper kettle lip wrapping cleanly in front of shoot bases
    hline(img, 10, 21, 15, orange[4])
    hline(img, 10, 14, 15, orange[5])
    hline(img, 18, 21, 15, orange[3])
    px(img, 8, 14, orange[4])
    px(img, 9, 14, orange[5])
    px(img, 9, 15, orange[3])
    px(img, 22, 14, orange[2])
    px(img, 23, 14, orange[2])
    px(img, 22, 15, orange[2])

    # Crisp dark crease right beneath rolled front lip
    hline(img, 10, 21, 16, orange[1])
    hline(img, 10, 13, 16, orange[2])
    px(img, 8, 15, orange[1])
    px(img, 23, 15, orange[1])

    return img


def draw_basalt_rolling_pin_rack():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = P["ink"]
    wood = P["wood"]
    cedar = P["cedar"]
    kuro = P["kuro"]
    orange = P["orange"]

    pin_centers = [12, 24, 36]

    # 1. Ground contact shadow under oak rack and under overhanging front copper handles
    hline(img, 3, 45, 26, ink[0])
    hline(img, 4, 44, 27, ink[1])
    px(img, 2, 26, ink[1])
    px(img, 46, 26, ink[1])

    for cx in pin_centers:
        hline(img, cx - 2, cx + 3, 28, ink[0])
        hline(img, cx - 2, cx + 3, 29, ink[0])
        hline(img, cx - 1, cx + 2, 30, ink[1])
        px(img, cx - 3, 29, ink[1])
        px(img, cx + 4, 29, ink[1])

    # 2. Back stout copper handles peeking behind the back notched oak rail (y=2..7)
    for cx in pin_centers:
        hline(img, cx - 1, cx + 1, 2, orange[0])
        for y in range(3, 7):
            px(img, cx - 2, y, orange[0])
            px(img, cx - 1, y, orange[5] if y == 3 else orange[4])
            px(img, cx, y, orange[3])
            px(img, cx + 1, y, orange[1])
            px(img, cx + 2, y, orange[0])
        hline(img, cx - 1, cx + 1, 6, orange[2])

    # 3. Back notched oak rail (x=3..45, y=5..11) & low recessed rack floor (y=11..20)
    fill_rect(img, 6, 11, 42, 20, wood[1])
    hline(img, 6, 42, 14, wood[2])
    hline(img, 6, 42, 17, wood[2])

    # Back rail body with 3 carved U-notches at cx = 12, 24, 36
    for x in range(3, 46):
        in_notch = any(abs(x - cx) <= 2 for cx in pin_centers)
        notch_edge = any(abs(x - cx) == 3 for cx in pin_centers)
        if in_notch:
            px(img, x, 7, wood[0])
            px(img, x, 8, wood[3])
            px(img, x, 9, wood[2])
            px(img, x, 10, wood[1])
        elif notch_edge:
            px(img, x, 6, wood[0])
            px(img, x, 7, cedar[4])
            px(img, x, 8, wood[3])
            px(img, x, 9, wood[2])
            px(img, x, 10, wood[1])
        else:
            px(img, x, 5, wood[0])
            px(img, x, 6, cedar[5] if x < 28 else cedar[4])
            px(img, x, 7, cedar[4] if x < 28 else cedar[3])
            px(img, x, 8, wood[4])
            px(img, x, 9, wood[3])
            px(img, x, 10, wood[2])

    # 4. Left & right sturdy oak side cheeks (x=3..6 and x=42..45, y=5..26)
    # Left cheek
    vline(img, 3, 5, 25, wood[0])
    fill_rect(img, 4, 6, 5, 19, cedar[4])
    vline(img, 4, 6, 18, cedar[5])
    vline(img, 6, 8, 19, wood[2])
    # Wood grain on left cheek top
    vline(img, 5, 9, 12, cedar[3])
    vline(img, 5, 15, 17, cedar[3])
    # Front face + low bracket foot of left cheek
    hline(img, 4, 6, 19, cedar[5])
    fill_rect(img, 4, 20, 6, 25, wood[4])
    fill_rect(img, 4, 22, 5, 23, wood[2])  # mortise tenon end-grain
    hline(img, 3, 6, 26, wood[0])
    hline(img, 4, 6, 25, wood[2])

    # Right cheek
    vline(img, 45, 5, 25, wood[0])
    fill_rect(img, 43, 6, 44, 19, cedar[3])
    vline(img, 43, 6, 18, cedar[4])
    vline(img, 42, 8, 19, wood[0])
    vline(img, 44, 10, 14, wood[4])
    hline(img, 42, 44, 19, cedar[4])
    fill_rect(img, 42, 20, 44, 25, wood[3])
    fill_rect(img, 43, 22, 44, 23, wood[1])  # mortise tenon end-grain
    hline(img, 42, 45, 26, wood[0])
    hline(img, 42, 44, 25, wood[2])

    # 5. Three heavy dark basalt stone rolling pin barrels (cx = 12, 24, 36; 9px wide each)
    speckle_offsets = [
        (-1, 9, 2), (1, 10, 4), (-2, 13, 4), (0, 12, 1), (2, 14, 3), (-1, 14, 5), (1, 8, 3),
    ]
    for idx, cx in enumerate(pin_centers):
        # Rounded back shoulder of stone cylinder (y=6..7)
        hline(img, cx - 2, cx + 2, 6, kuro[0])
        px(img, cx - 3, 7, kuro[0])
        px(img, cx - 2, 7, kuro[4])
        px(img, cx - 1, 7, kuro[5])
        px(img, cx, 7, kuro[3])
        px(img, cx + 1, 7, kuro[2])
        px(img, cx + 2, 7, kuro[1])
        px(img, cx + 3, 7, kuro[0])

        # Cylindrical top barrel surface (y=8..16, dx=-4..+4)
        col_shades = {
            -4: kuro[0],
            -3: kuro[3],
            -2: kuro[5],
            -1: kuro[4],
            0: kuro[3],
            1: kuro[2],
            2: kuro[1],
            3: kuro[2],
            4: kuro[0],
        }
        for y in range(8, 17):
            for dx in range(-4, 5):
                c = col_shades[dx]
                if dx == -2 and 9 <= y <= 12:
                    c = kuro[6]
                px(img, cx + dx, y, c)

        # Natural basalt mineral speckles (shifted slightly per pin for organic variation)
        for sdx, sy, k_idx in speckle_offsets:
            sy_var = 8 + ((sy - 8 + idx * 2) % 7)
            px(img, cx + sdx, sy_var, kuro[k_idx])

        # Front circular/elliptical end-face of stone cylinder (y=15..19)
        # Rim highlight separating top curved barrel from flat front stone face
        px(img, cx - 3, 16, kuro[4])
        px(img, cx - 2, 15, kuro[6])
        px(img, cx - 1, 15, kuro[5])
        px(img, cx, 15, kuro[4])
        px(img, cx + 1, 15, kuro[3])
        px(img, cx + 2, 15, kuro[2])
        px(img, cx + 3, 16, kuro[2])

        # Flat front stone disk face (y=16..19)
        for dx in range(-3, 4):
            px(img, cx + dx, 17, kuro[2] if dx <= 0 else kuro[1])
            px(img, cx + dx, 18, kuro[2] if dx < 0 else kuro[1])
        for dx in range(-2, 3):
            px(img, cx + dx, 16, kuro[2] if dx <= 0 else kuro[1])
            px(img, cx + dx, 19, kuro[1])
        px(img, cx - 4, 17, kuro[0])
        px(img, cx + 4, 17, kuro[0])
        px(img, cx - 3, 19, kuro[0])
        px(img, cx + 3, 19, kuro[0])

    # 6. Front notched oak rail (x=6..42, y=18..25) cradling the three rolling pin necks
    for x in range(7, 42):
        dists = [x - cx for cx in pin_centers]
        nearest_dx = min(dists, key=abs)
        adx = abs(nearest_dx)

        if adx <= 2:
            # Deep carved U-notch saddle (y=21..25)
            px(img, x, 21, wood[0])
            px(img, x, 22, cedar[4])
            px(img, x, 23, wood[4])
            px(img, x, 24, wood[2])
            px(img, x, 25, wood[0])
        elif adx == 3:
            # Sloped oak notch side wall (y=19..25)
            px(img, x, 19, wood[0])
            # Left wall of notch faces right (shaded), right wall faces top-left (lit)
            wall_top = wood[3] if nearest_dx < 0 else cedar[5]
            px(img, x, 20, wall_top)
            px(img, x, 21, cedar[3] if nearest_dx > 0 else wood[3])
            px(img, x, 22, wood[4])
            px(img, x, 23, wood[3])
            px(img, x, 24, wood[2])
            px(img, x, 25, wood[0])
        else:
            # Raised oak divider posts between notches (y=18..25)
            px(img, x, 17, wood[0])
            px(img, x, 18, cedar[5] if x < 30 else cedar[4])
            px(img, x, 19, cedar[4] if x < 30 else cedar[3])
            px(img, x, 20, cedar[3])
            px(img, x, 21, wood[4])
            px(img, x, 22, wood[4])
            px(img, x, 23, wood[3])
            px(img, x, 24, wood[2])
            px(img, x, 25, wood[0])

    # Subtle oak grain on front rail divider posts
    hline(img, 17, 19, 22, cedar[3])
    hline(img, 29, 31, 21, wood[3])
    # Low bracket foot extensions at corners (x=7, x=41)
    px(img, 7, 26, wood[0])
    px(img, 7, 25, wood[2])
    px(img, 41, 26, wood[0])
    px(img, 41, 25, wood[2])

    # 7. Cast shadow from overhanging stout copper handles onto the front oak rail
    for cx in pin_centers:
        for sy in range(21, 25):
            px(img, cx + 3, sy, wood[1])
            if sy >= 22:
                px(img, cx + 4, sy, wood[2])

    # 8. Three stout copper handles extending boldly past the front oak rail (y=18..28)
    for cx in pin_centers:
        # Copper bolster/ferrule against stone end-face (y=18..19)
        hline(img, cx - 1, cx + 1, 17, orange[0])
        for y in (18, 19):
            px(img, cx - 2, y, orange[0])
            px(img, cx - 1, y, orange[4])
            px(img, cx, y, orange[3])
            px(img, cx + 1, y, orange[1])
            px(img, cx + 2, y, orange[0])

        # Turned neck sitting in the carved oak U-notch (y=20..21)
        px(img, cx - 2, 20, orange[0])
        px(img, cx - 1, 20, orange[3])
        px(img, cx, 20, orange[2])
        px(img, cx + 1, 20, orange[1])
        px(img, cx + 2, 20, orange[0])

        # Swollen stout copper grip barrel projecting forward past front rail (y=21..26, 7px wide!)
        px(img, cx - 2, 21, orange[0])
        px(img, cx - 1, 21, orange[5])
        px(img, cx, 21, orange[4])
        px(img, cx + 1, 21, orange[2])
        px(img, cx + 2, 21, orange[0])

        grip_cols = {
            -3: orange[0],
            -2: orange[3],
            -1: orange[5],
            0: orange[3],
            1: orange[2],
            2: orange[1],
            3: orange[0],
        }
        for y in range(22, 26):
            for dx, c in grip_cols.items():
                if y == 25 and dx == -1:
                    c = orange[4]
                px(img, cx + dx, y, c)

        # Rounded front copper pommel end-cap facing viewer (y=25..28)
        px(img, cx - 1, 25, orange[4])
        px(img, cx, 25, orange[4])
        px(img, cx + 1, 25, orange[2])

        for y in (26, 27):
            px(img, cx - 2, y, orange[0])
            px(img, cx - 1, y, orange[3] if y == 26 else orange[2])
            px(img, cx, y, orange[2] if y == 26 else orange[1])
            px(img, cx + 1, y, orange[1])
            px(img, cx + 2, y, orange[0])

        # Center spindle rivet gleam on pommel tip + bottom outline
        px(img, cx, 26, orange[5])
        hline(img, cx - 1, cx + 1, 28, orange[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hammerhead-quilt-chest", (48, 32), draw_hammerhead_quilt_chest()),
        ("fa-copper-kettle-planter", (32, 32), draw_copper_kettle_planter()),
        ("fa-basalt-rolling-pin-rack", (48, 32), draw_basalt_rolling_pin_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()