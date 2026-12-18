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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def build_pirate_ruffled_shirt_hamper():
    """32x32: White pirate shirt spilling over a square wicker hamper."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    INK = RAMPS["ink"]
    CEDAR = RAMPS["cedar"]
    WOOD = RAMPS["wood"]
    WHITE = RAMPS["white"]
    CREAM = RAMPS["cream"]

    # 1. Soft opaque contact shadow under hamper & drooping cuffs
    hline(img, 5, 26, 28, INK[1])
    hline(img, 4, 27, 29, INK[1])
    hline(img, 6, 25, 29, INK[0])
    hline(img, 7, 24, 30, INK[1])
    hline(img, 9, 22, 30, INK[0])

    # 2. Square wicker hamper top opening (3/4 view: y=7..15, x=6..25)
    hline(img, 7, 24, 7, CEDAR[0])
    put(img, 6, 8, CEDAR[0])
    put(img, 25, 8, CEDAR[0])
    for x in range(7, 25):
        if x % 3 == 0:
            c = CEDAR[3] if x < 16 else CEDAR[2]
        else:
            c = CEDAR[5] if x < 15 else CEDAR[4]
        put(img, x, 8, c)
    put(img, 6, 9, CEDAR[0])
    put(img, 25, 9, CEDAR[0])
    hline(img, 7, 15, 9, CEDAR[3])
    hline(img, 16, 24, 9, CEDAR[2])

    # Hamper side rims & dark hollow interior before shirt fills center
    fill_rect(img, 8, 10, 23, 14, WOOD[1])
    fill_rect(img, 8, 10, 12, 13, WOOD[2])
    for y in range(10, 15):
        put(img, 6, y, CEDAR[0])
        put(img, 7, y, CEDAR[5] if y % 2 == 0 else CEDAR[4])
        put(img, 24, y, CEDAR[3] if y % 2 == 0 else CEDAR[2])
        put(img, 25, y, CEDAR[0])

    # 3. Square wicker hamper front face (y=15..28, x=6..25) + braided front rim (y=14..16, x=5..26)
    hline(img, 6, 15, 14, CEDAR[2])
    hline(img, 16, 25, 14, CEDAR[1])
    put(img, 5, 15, CEDAR[0])
    put(img, 26, 15, CEDAR[0])
    for x in range(6, 26):
        if x % 3 == 1:
            c = CEDAR[3] if x < 16 else CEDAR[2]
        else:
            c = CEDAR[6] if x < 12 else (CEDAR[5] if x < 19 else CEDAR[4])
        put(img, x, 15, c)
    put(img, 5, 16, CEDAR[0])
    put(img, 26, 16, CEDAR[0])
    for x in range(6, 26):
        c = CEDAR[3] if x < 13 else (CEDAR[2] if x < 20 else CEDAR[1])
        put(img, x, 16, c)

    # Front wicker body outlines
    vline(img, 6, 17, 27, CEDAR[0])
    vline(img, 25, 17, 27, CEDAR[0])
    hline(img, 7, 24, 28, CEDAR[0])

    # Rim under-shadow
    hline(img, 7, 15, 17, CEDAR[2])
    hline(img, 16, 24, 17, CEDAR[1])

    # Corner vertical basket stakes
    for y in range(18, 27):
        put(img, 7, y, CEDAR[5] if y % 2 == 0 else CEDAR[4])
        put(img, 24, y, CEDAR[2] if y % 2 == 0 else CEDAR[1])

    # Woven wicker basketweave pattern
    for y in range(18, 27):
        for x in range(8, 24):
            phase = (x + (y % 2) * 2) % 4
            light = 2 if x <= 13 else (1 if x <= 18 else 0)
            if y >= 25 and light > 0:
                light -= 1
            if phase in (0, 1):
                shade = 3 + light
                if phase == 0 and 9 <= x <= 12 and 18 <= y <= 21:
                    shade = 6
                put(img, x, y, CEDAR[shade])
            elif phase == 2:
                put(img, x, y, CEDAR[2 if light == 2 else 1])
            else:
                put(img, x, y, CEDAR[2 + light])

    # Braided bottom trim row
    for x in range(7, 25):
        base = 3 if x <= 13 else (2 if x <= 19 else 1)
        if x % 3 == 0 and base > 1:
            base -= 1
        put(img, x, 27, CEDAR[base])

    # Cast shadows from spilling shirt & side cuffs onto wicker hamper
    vline(img, 7, 16, 24, CEDAR[1])
    vline(img, 8, 18, 23, CEDAR[2])
    vline(img, 24, 16, 24, CEDAR[0])
    vline(img, 23, 18, 23, CEDAR[1])
    hline(img, 12, 19, 19, CEDAR[1])
    hline(img, 13, 18, 20, CEDAR[1])

    # 4. Pirate shirt mounded inside hamper & spilling over front center rim
    fill_rect(img, 9, 9, 22, 14, WHITE[5])
    fill_rect(img, 9, 9, 14, 13, WHITE[6])
    fill_rect(img, 17, 10, 22, 14, WHITE[4])
    put(img, 9, 8, WHITE[0])
    put(img, 10, 8, WHITE[5])
    put(img, 21, 8, WHITE[4])
    put(img, 22, 8, WHITE[0])
    # Soft linen folds inside opening
    hline(img, 10, 13, 12, WHITE[4])
    hline(img, 18, 21, 12, WHITE[3])

    # Front chest fabric & ruffled jabot spilling over front rim (x=11..20, y=11..18)
    fill_rect(img, 12, 11, 19, 17, WHITE[5])
    vline(img, 11, 13, 16, WHITE[0])
    vline(img, 20, 13, 16, WHITE[0])
    put(img, 12, 17, WHITE[0])
    put(img, 19, 17, WHITE[0])
    # Pleated vertical jabot ruffles on front spill
    for y in range(11, 18):
        put(img, 13, y, WHITE[6])
        put(img, 14, y, WHITE[3])
        put(img, 15, y, WHITE[6])
        put(img, 16, y, WHITE[5])
        put(img, 17, y, WHITE[2])
        put(img, 18, y, WHITE[4])
    # Wavy scalloped bottom edge of front spill
    put(img, 13, 18, WHITE[0])
    put(img, 14, 17, WHITE[2])
    put(img, 14, 18, WHITE[0])
    put(img, 15, 18, WHITE[6])
    put(img, 16, 18, WHITE[4])
    put(img, 15, 19, WHITE[0])
    put(img, 16, 19, WHITE[0])
    put(img, 17, 18, WHITE[0])
    put(img, 18, 18, WHITE[0])

    # 5. Open flared pirate collar rising above hamper rim (y=1..10, x=8..23)
    # Back collar stand
    hline(img, 13, 18, 1, WHITE[0])
    put(img, 12, 2, WHITE[0])
    hline(img, 13, 18, 2, WHITE[3])
    put(img, 19, 2, WHITE[0])
    hline(img, 13, 18, 3, WHITE[2])
    hline(img, 13, 18, 4, WHITE[1])

    # Deep V-neck opening
    fill_rect(img, 14, 4, 17, 6, WHITE[1])
    fill_rect(img, 15, 4, 16, 9, WHITE[0])
    put(img, 14, 7, WHITE[0])
    put(img, 17, 7, WHITE[0])
    put(img, 15, 10, WHITE[1])
    put(img, 16, 10, WHITE[1])

    # Pirate collar laces at V-neck base
    put(img, 14, 8, CREAM[4])
    put(img, 17, 8, CREAM[3])
    put(img, 15, 9, CREAM[5])
    put(img, 16, 9, CREAM[4])
    put(img, 14, 10, CREAM[5])
    put(img, 17, 10, CREAM[3])
    put(img, 14, 11, CREAM[3])
    put(img, 17, 11, CREAM[2])

    # Left wide pointed collar flap (flaring top-left: x=8..14, y=2..9)
    put(img, 11, 2, WHITE[0])
    put(img, 10, 3, WHITE[0])
    put(img, 9, 4, WHITE[0])
    put(img, 8, 5, WHITE[0])
    put(img, 8, 6, WHITE[0])
    put(img, 9, 7, WHITE[0])
    put(img, 10, 8, WHITE[0])
    hline(img, 11, 13, 9, WHITE[2])  # under-collar shadow on chest
    # Fill left collar lapel
    hline(img, 11, 12, 3, WHITE[6])
    hline(img, 10, 13, 4, WHITE[6])
    hline(img, 9, 13, 5, WHITE[6])
    hline(img, 9, 13, 6, WHITE[6])
    put(img, 13, 6, WHITE[5])
    hline(img, 10, 13, 7, WHITE[5])
    put(img, 10, 7, WHITE[6])
    hline(img, 11, 14, 8, WHITE[5])
    put(img, 14, 9, WHITE[4])

    # Right wide pointed collar flap (flaring top-right: x=17..23, y=2..9)
    put(img, 20, 2, WHITE[0])
    put(img, 21, 3, WHITE[0])
    put(img, 22, 4, WHITE[0])
    put(img, 23, 5, WHITE[0])
    put(img, 23, 6, WHITE[0])
    put(img, 22, 7, WHITE[0])
    put(img, 21, 8, WHITE[0])
    hline(img, 18, 20, 9, WHITE[2])
    # Fill right collar lapel (shaded slightly cooler than left)
    hline(img, 19, 20, 3, WHITE[5])
    hline(img, 18, 21, 4, WHITE[5])
    hline(img, 18, 22, 5, WHITE[5])
    put(img, 22, 5, WHITE[4])
    hline(img, 18, 22, 6, WHITE[4])
    put(img, 18, 6, WHITE[5])
    hline(img, 18, 21, 7, WHITE[4])
    hline(img, 17, 20, 8, WHITE[4])
    put(img, 17, 9, WHITE[3])

    # 6. Left sleeve & broad ruffled cuff drooping over left side (x=1..9, y=9..24)
    # Puffed sleeve arching over left rim
    hline(img, 6, 8, 9, WHITE[0])
    put(img, 5, 10, WHITE[0])
    put(img, 4, 11, WHITE[0])
    vline(img, 3, 12, 15, WHITE[0])
    vline(img, 8, 13, 15, WHITE[0])
    hline(img, 6, 8, 10, WHITE[6])
    hline(img, 5, 8, 11, WHITE[6])
    hline(img, 4, 8, 12, WHITE[6])
    put(img, 8, 12, WHITE[4])
    for y in range(13, 16):
        put(img, 4, y, WHITE[6])
        put(img, 5, y, WHITE[6] if y < 15 else WHITE[5])
        put(img, 6, y, WHITE[5])
        put(img, 7, y, WHITE[3])

    # Gathered wrist smocking band (x=2..7, y=16..17)
    for y in (16, 17):
        put(img, 2, y, WHITE[0])
        put(img, 3, y, WHITE[4])
        put(img, 4, y, WHITE[6] if y == 16 else WHITE[5])
        put(img, 5, y, WHITE[3])
        put(img, 6, y, WHITE[4] if y == 16 else WHITE[3])
        put(img, 7, y, WHITE[0])

    # Broad flared ruffled cuff (8px wide: x=1..8, y=18..24)
    put(img, 1, 18, WHITE[0])
    put(img, 8, 18, WHITE[0])
    vline(img, 1, 19, 23, WHITE[0])
    vline(img, 8, 19, 23, WHITE[0])
    # Ruffle pleats across x=2..7
    for y in range(18, 23):
        put(img, 2, y, WHITE[6])
        put(img, 3, y, WHITE[3] if y < 21 else WHITE[1])
        put(img, 4, y, WHITE[6])
        put(img, 5, y, WHITE[5])
        put(img, 6, y, WHITE[2] if y < 21 else WHITE[1])
        put(img, 7, y, WHITE[4])
    # Wavy 3-lobe scalloped ruffle bottom hem
    put(img, 2, 23, WHITE[0])
    put(img, 3, 22, WHITE[0])
    put(img, 3, 23, (0, 0, 0, 0))
    put(img, 4, 23, WHITE[6])
    put(img, 5, 23, WHITE[4])
    put(img, 4, 24, WHITE[0])
    put(img, 5, 24, WHITE[0])
    put(img, 3, 23, WHITE[0])  # side outline of center lobe
    put(img, 6, 23, WHITE[0])  # side outline of center lobe
    put(img, 6, 22, WHITE[1])
    put(img, 7, 23, WHITE[0])

    # 7. Right sleeve & broad ruffled cuff drooping over right side (x=22..30, y=9..24)
    hline(img, 23, 25, 9, WHITE[0])
    put(img, 26, 10, WHITE[0])
    put(img, 27, 11, WHITE[0])
    vline(img, 28, 12, 15, WHITE[0])
    vline(img, 23, 13, 15, WHITE[0])
    hline(img, 23, 25, 10, WHITE[5])
    hline(img, 23, 26, 11, WHITE[5])
    hline(img, 23, 27, 12, WHITE[4])
    put(img, 24, 12, WHITE[5])
    for y in range(13, 16):
        put(img, 24, y, WHITE[3])
        put(img, 25, y, WHITE[5])
        put(img, 26, y, WHITE[4])
        put(img, 27, y, WHITE[3])

    # Gathered right wrist band (x=24..29, y=16..17)
    for y in (16, 17):
        put(img, 24, y, WHITE[0])
        put(img, 25, y, WHITE[3])
        put(img, 26, y, WHITE[5] if y == 16 else WHITE[4])
        put(img, 27, y, WHITE[2])
        put(img, 28, y, WHITE[3])
        put(img, 29, y, WHITE[0])

    # Broad flared right ruffled cuff (8px wide: x=23..30, y=18..24)
    put(img, 23, 18, WHITE[0])
    put(img, 30, 18, WHITE[0])
    vline(img, 23, 19, 23, WHITE[0])
    vline(img, 30, 19, 23, WHITE[0])
    for y in range(18, 23):
        put(img, 24, y, WHITE[5])
        put(img, 25, y, WHITE[2] if y < 21 else WHITE[1])
        put(img, 26, y, WHITE[5])
        put(img, 27, y, WHITE[4])
        put(img, 28, y, WHITE[2] if y < 21 else WHITE[1])
        put(img, 29, y, WHITE[3])
    # Wavy 3-lobe scalloped bottom hem
    put(img, 24, 23, WHITE[0])
    put(img, 25, 22, WHITE[1])
    put(img, 25, 23, WHITE[0])
    put(img, 26, 23, WHITE[5])
    put(img, 27, 23, WHITE[3])
    put(img, 26, 24, WHITE[0])
    put(img, 27, 24, WHITE[0])
    put(img, 28, 22, WHITE[1])
    put(img, 28, 23, WHITE[0])
    put(img, 29, 23, WHITE[0])

    return img


def build_sea_chest_foldout_piano():
    """48x32: Teal sea chest opened into a squat piano with standing brass-bound lid and fold-out keyboard."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    INK = RAMPS["ink"]
    TEAL = RAMPS["teal"]
    YELLOW = RAMPS["yellow"]
    ORANGE = RAMPS["orange"]
    DARKWOOD = RAMPS["darkwood"]
    WOOD = RAMPS["wood"]
    RED = RAMPS["red"]
    CREAM = RAMPS["cream"]
    KURO = RAMPS["kuro"]
    STEEL = RAMPS["steel"]

    # 1. Soft opaque contact shadow
    hline(img, 4, 43, 29, INK[1])
    hline(img, 5, 42, 29, INK[0])
    hline(img, 5, 42, 30, INK[1])
    hline(img, 7, 40, 30, INK[0])

    # 2. Standing brass-bound teal lid at rear (x=5..42, y=1..12)
    # Top thickness plane of standing lid (y=1..4)
    hline(img, 6, 41, 1, TEAL[0])
    hline(img, 6, 20, 2, TEAL[5])
    hline(img, 21, 33, 2, TEAL[4])
    hline(img, 34, 41, 2, TEAL[3])
    hline(img, 6, 24, 3, TEAL[4])
    hline(img, 25, 41, 3, TEAL[3])
    hline(img, 6, 24, 4, TEAL[2])
    hline(img, 25, 41, 4, TEAL[1])

    # Brass corner caps wrapping over lid top (x=5..8 and x=39..42)
    hline(img, 6, 8, 1, YELLOW[0])
    vline(img, 5, 2, 4, YELLOW[0])
    fill_rect(img, 6, 2, 8, 3, YELLOW[4])
    put(img, 6, 2, YELLOW[5])
    put(img, 7, 2, YELLOW[5])
    hline(img, 6, 8, 4, YELLOW[2])

    hline(img, 39, 41, 1, YELLOW[0])
    vline(img, 42, 2, 4, YELLOW[0])
    fill_rect(img, 39, 2, 41, 3, YELLOW[3])
    put(img, 39, 2, YELLOW[4])
    hline(img, 39, 41, 4, YELLOW[1])

    # Two vertical brass lid straps wrapping over top (x=14..15, x=32..33)
    for sx, hi, mid, lo in ((14, YELLOW[5], YELLOW[4], YELLOW[2]), (32, YELLOW[4], YELLOW[3], YELLOW[1])):
        hline(img, sx, sx + 1, 1, YELLOW[0])
        hline(img, sx, sx + 1, 2, hi)
        hline(img, sx, sx + 1, 3, mid)
        hline(img, sx, sx + 1, 4, lo)

    # Inner/front face of standing open lid (y=5..12, x=5..42)
    # Brass side bindings
    vline(img, 5, 5, 12, YELLOW[0])
    vline(img, 6, 5, 12, YELLOW[4])
    put(img, 6, 6, YELLOW[5])
    put(img, 6, 10, YELLOW[5])

    vline(img, 42, 5, 12, YELLOW[0])
    vline(img, 41, 5, 12, YELLOW[2])
    put(img, 41, 6, YELLOW[3])
    put(img, 41, 10, YELLOW[3])

    # Teal inner lid frame surround
    vline(img, 7, 5, 12, TEAL[3])
    vline(img, 8, 5, 12, TEAL[2])
    vline(img, 39, 5, 12, TEAL[1])
    vline(img, 40, 5, 12, TEAL[2])
    hline(img, 7, 21, 5, TEAL[2])
    hline(img, 26, 40, 5, TEAL[1])

    # Recessed piano harp & golden strings cavity inside open lid (x=9..38, y=6..11)
    fill_rect(img, 9, 6, 38, 11, DARKWOOD[2])
    hline(img, 9, 38, 6, DARKWOOD[0])
    vline(img, 9, 6, 11, DARKWOOD[0])
    vline(img, 38, 6, 11, DARKWOOD[1])

    # Cast-brass harp rail & tuning pins inside lid
    hline(img, 10, 37, 7, YELLOW[2])
    hline(img, 10, 22, 7, YELLOW[3])
    for px in range(11, 37, 2):
        put(img, px, 7, STEEL[5] if px < 25 else STEEL[4])

    # Vertical treble strings & diagonal copper-gold bass strings
    for sx in range(21, 37, 2):
        vline(img, sx, 8, 11, YELLOW[3] if sx < 29 else YELLOW[2])
    for idx, bx in enumerate((11, 13, 15, 17)):
        for dy in range(4):
            put(img, bx + (dy // 2), 8 + dy, ORANGE[4] if idx < 2 else YELLOW[3])
    # Diagonal brass harp over-strut
    for dy in range(4):
        put(img, 19 + dy, 8 + dy, YELLOW[4])
        put(img, 20 + dy, 8 + dy, YELLOW[2])

    # Brass stay-hinges propping lid open
    vline(img, 9, 9, 12, YELLOW[4])
    put(img, 10, 11, YELLOW[3])
    vline(img, 38, 9, 12, YELLOW[2])
    put(img, 37, 11, YELLOW[1])

    # Central brass lid latch hasp overhanging top inner frame (x=22..25, y=2..6)
    hline(img, 22, 25, 2, YELLOW[0])
    vline(img, 21, 3, 5, YELLOW[0])
    vline(img, 26, 3, 5, YELLOW[0])
    fill_rect(img, 22, 3, 25, 5, YELLOW[4])
    put(img, 22, 3, YELLOW[5])
    put(img, 23, 3, YELLOW[5])
    vline(img, 25, 3, 5, YELLOW[2])
    put(img, 23, 5, INK[0])
    put(img, 24, 5, INK[0])
    hline(img, 22, 25, 6, YELLOW[0])

    # 3. Chest soundboard opening & red hammer-rail felt (y=12..13)
    put(img, 5, 12, YELLOW[0])
    put(img, 6, 12, TEAL[3])
    put(img, 41, 12, TEAL[1])
    put(img, 42, 12, YELLOW[0])
    hline(img, 7, 40, 12, DARKWOOD[1])
    for hx in range(8, 40, 2):
        put(img, hx, 12, CREAM[3] if hx < 26 else CREAM[2])
    hline(img, 7, 24, 13, RED[3])
    hline(img, 25, 40, 13, RED[2])

    # 4. Fold-out broad ivory keyboard projecting over front edge (x=3..44, y=13..21)
    # Left mahogany & brass cheek block (x=3..6, y=13..21)
    hline(img, 4, 6, 13, DARKWOOD[0])
    vline(img, 3, 14, 20, DARKWOOD[0])
    fill_rect(img, 4, 14, 6, 19, WOOD[4])
    vline(img, 4, 14, 19, WOOD[5])
    hline(img, 4, 6, 20, WOOD[3])
    hline(img, 4, 6, 21, DARKWOOD[0])
    # Brass fold hinge & front corner cap on left cheek
    put(img, 5, 14, YELLOW[5])
    put(img, 6, 14, YELLOW[4])
    put(img, 3, 20, YELLOW[0])
    put(img, 4, 20, YELLOW[4])
    put(img, 3, 21, YELLOW[0])
    put(img, 4, 21, YELLOW[2])

    # Right mahogany & brass cheek block (x=41..44, y=13..21)
    hline(img, 41, 43, 13, DARKWOOD[0])
    vline(img, 44, 14, 20, DARKWOOD[0])
    fill_rect(img, 41, 14, 43, 19, WOOD[3])
    vline(img, 41, 14, 19, WOOD[4])
    hline(img, 41, 43, 20, WOOD[2])
    hline(img, 41, 43, 21, DARKWOOD[0])
    # Brass fold hinge & front corner cap on right cheek
    put(img, 41, 14, YELLOW[3])
    put(img, 42, 14, YELLOW[2])
    put(img, 44, 20, YELLOW[0])
    put(img, 43, 20, YELLOW[3])
    put(img, 44, 21, YELLOW[0])
    put(img, 43, 21, YELLOW[1])

    # Broad two-octave ivory & ebony keyboard (x=7..40 = 34px = 2 x 17px octaves)
    seams = {1, 4, 6, 9, 11, 14, 16}
    for oct_idx in range(2):
        ox = 7 + oct_idx * 17
        for dx in range(17):
            x = ox + dx
            is_seam = (dx in seams) and (x < 40)
            top_bright = CREAM[6] if x < 28 else CREAM[5]
            top_seam = CREAM[3] if x < 28 else CREAM[2]
            for y in range(14, 20):
                if is_seam:
                    c = top_seam
                elif y == 14:
                    c = CREAM[5] if x < 28 else CREAM[4]
                else:
                    c = top_bright
                put(img, x, y, c)
            # Front vertical key lip at y=20
            if is_seam:
                put(img, x, 20, CREAM[1])
            else:
                put(img, x, 20, CREAM[4] if x < 26 else CREAM[3])

        # Ebony raised black keys (2-3 grouping: dx_start in 1, 4, 8, 11, 14)
        for dx_start in (1, 4, 8, 11, 14):
            bx = ox + dx_start
            put(img, bx, 14, KURO[4])
            put(img, bx, 15, KURO[3])
            put(img, bx, 16, KURO[3])
            vline(img, bx + 1, 14, 16, KURO[1])
            put(img, bx, 17, KURO[0])
            put(img, bx + 1, 17, KURO[0])
            if bx + 2 <= 40:
                put(img, bx + 2, 17, CREAM[3])

    # Fold-out keybed under-lip (y=21, x=5..42)
    hline(img, 7, 25, 21, WOOD[2])
    hline(img, 26, 40, 21, WOOD[1])
    put(img, 5, 21, DARKWOOD[0])
    put(img, 6, 21, WOOD[2])
    put(img, 41, 21, WOOD[1])
    put(img, 42, 21, DARKWOOD[0])

    # 5. Squat teal sea chest front face below overhanging keyboard (y=22..29, x=5..42)
    # Teal painted planks (x=9..38, y=22..28)
    hline(img, 9, 38, 22, TEAL[0])  # overhang shadow from fold-out keyboard
    hline(img, 9, 23, 23, TEAL[2])
    hline(img, 24, 38, 23, TEAL[1])
    hline(img, 9, 22, 24, TEAL[4])
    hline(img, 23, 33, 24, TEAL[3])
    hline(img, 34, 38, 24, TEAL[2])
    hline(img, 9, 24, 25, TEAL[1])  # horizontal plank seam
    hline(img, 25, 38, 25, TEAL[0])
    hline(img, 9, 20, 26, TEAL[4])
    hline(img, 21, 32, 26, TEAL[3])
    hline(img, 33, 38, 26, TEAL[2])
    hline(img, 9, 22, 27, TEAL[3])
    hline(img, 23, 34, 27, TEAL[2])
    hline(img, 35, 38, 27, TEAL[1])
    hline(img, 9, 24, 28, TEAL[1])
    hline(img, 25, 38, 28, TEAL[0])
    hline(img, 10, 37, 29, TEAL[0])

    # Left & right heavy brass corner straps, fold-out support brackets & squat feet
    vline(img, 5, 22, 29, YELLOW[0])
    hline(img, 5, 9, 29, YELLOW[0])
    put(img, 9, 28, YELLOW[0])
    hline(img, 6, 8, 22, YELLOW[1])
    vline(img, 6, 23, 28, YELLOW[4])
    vline(img, 7, 23, 28, YELLOW[3])
    vline(img, 8, 23, 28, YELLOW[2])
    # Brass fold-out support bracket on left
    put(img, 7, 21, YELLOW[4])
    put(img, 8, 21, YELLOW[3])
    put(img, 7, 22, YELLOW[5])
    put(img, 8, 23, YELLOW[4])

    vline(img, 42, 22, 29, YELLOW[0])
    hline(img, 38, 42, 29, YELLOW[0])
    put(img, 38, 28, YELLOW[0])
    hline(img, 39, 41, 22, YELLOW[1])
    vline(img, 39, 23, 28, YELLOW[3])
    vline(img, 40, 23, 28, YELLOW[2])
    vline(img, 41, 23, 28, YELLOW[1])
    # Brass fold-out support bracket on right
    put(img, 39, 21, YELLOW[2])
    put(img, 40, 21, YELLOW[3])
    put(img, 40, 22, YELLOW[3])
    put(img, 39, 23, YELLOW[2])

    # Two vertical brass chest straps (x=14..15 and x=32..33)
    for sx, c_left, c_right in ((14, YELLOW[4], YELLOW[3]), (32, YELLOW[3], YELLOW[2])):
        hline(img, sx, sx + 1, 22, YELLOW[1])
        vline(img, sx, 23, 28, c_left)
        vline(img, sx + 1, 23, 28, c_right)
        hline(img, sx, sx + 1, 29, YELLOW[0])

    # Central brass sea-chest keyhole escutcheon (x=22..25, y=23..27)
    fill_rect(img, 22, 23, 25, 27, YELLOW[3])
    hline(img, 22, 24, 23, YELLOW[4])
    vline(img, 22, 23, 26, YELLOW[4])
    vline(img, 25, 24, 27, YELLOW[1])
    hline(img, 23, 25, 27, YELLOW[1])
    put(img, 23, 24, INK[0])
    put(img, 24, 24, INK[0])
    put(img, 23, 25, INK[0])
    put(img, 24, 25, INK[0])
    put(img, 23, 26, YELLOW[1])

    # Side brass sea-chest ring handles (x=3..4 and x=43..44, y=23..27)
    put(img, 4, 23, YELLOW[0])
    vline(img, 3, 24, 26, YELLOW[0])
    put(img, 4, 24, YELLOW[4])
    put(img, 4, 25, YELLOW[5])
    put(img, 4, 26, YELLOW[3])
    put(img, 4, 27, YELLOW[0])

    put(img, 43, 23, YELLOW[0])
    vline(img, 44, 24, 26, YELLOW[0])
    put(img, 43, 24, YELLOW[3])
    put(img, 43, 25, YELLOW[2])
    put(img, 43, 26, YELLOW[1])
    put(img, 43, 27, YELLOW[0])

    return img


def build_pirate_flag_patchwork_quilt():
    """48x32: Three broad overlapping swallowtail pennants forming a ground quilt with points past a thick red hem."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    INK = RAMPS["ink"]
    RED = RAMPS["red"]
    MAPLE = RAMPS["maple"]
    YELLOW = RAMPS["yellow"]
    ORANGE = RAMPS["orange"]
    KURO = RAMPS["kuro"]
    CREAM = RAMPS["cream"]

    # 1. Plump rectangular quilt base framed by a thick red hem in 3/4 view (y=3..22)
    def hem_bounds(y):
        if y <= 8:
            return 4, 43
        if y <= 14:
            return 3, 44
        return 2, 45

    # Contact shadow under thick red hem base
    hline(img, 2, 45, 23, INK[1])
    hline(img, 3, 44, 23, INK[0])
    hline(img, 5, 42, 24, INK[1])

    # Top (back) outline & thick rolled red hem (y=3..6)
    xl0, xr0 = hem_bounds(3)
    hline(img, xl0 + 1, xr0 - 1, 3, RED[0])
    for y in range(4, 20):
        xl, xr = hem_bounds(y)
        put(img, xl, y, RED[0])
        put(img, xr, y, RED[0])
        for x in range(xl + 1, xr):
            if y == 4:
                c = RED[5] if x < 20 else (RED[4] if x < 35 else RED[3])
            elif y == 5:
                c = RED[4] if x < 26 else RED[3]
            elif y == 6:
                c = RED[2] if (x % 4 != 0) else RED[1]
            else:
                # Left & right thick red borders + interior base
                if x <= xl + 3:
                    if x == xl + 1:
                        c = RED[5] if y < 13 else RED[4]
                    else:
                        c = RED[2] if (y % 4 == 0) else (RED[4] if y < 14 else RED[3])
                elif x == xl + 4:
                    c = RED[2]
                elif x >= xr - 3:
                    if x == xr - 1:
                        c = RED[2]
                    else:
                        c = RED[1] if (y % 4 == 0) else (RED[3] if y < 12 else RED[2])
                elif x == xr - 4:
                    c = RED[1]
                else:
                    c = RED[3]
            put(img, x, y, c)

    # Bottom thick red hem: rolled top surface (y=17..19) + 3px vertical front face (y=20..22)
    for x in range(3, 45):
        put(img, x, 17, RED[2] if (x % 5 != 0) else RED[1])
        put(img, x, 18, RED[5] if x < 17 else (RED[4] if x < 33 else RED[3]))
        if x % 5 == 0:
            put(img, x, 19, RED[2])
        else:
            put(img, x, 19, RED[4] if x < 22 else RED[3])

    for y, row_l, row_r in ((20, RED[2], RED[1]), (21, RED[1], MAPLE[1])):
        put(img, 2, y, RED[0])
        put(img, 45, y, RED[0])
        for x in range(3, 45):
            if x % 5 == 0:
                put(img, x, y, RED[0] if y == 21 else RED[1])
            else:
                put(img, x, y, row_l if x < 25 else row_r)
    hline(img, 3, 44, 22, RED[0])

    # Helper to render a broad quilted swallowtail pennant with 2 extending points
    def draw_swallowtail_pennant(spans_by_y, ramp_cols, cast_shadow_left=False):
        """
        spans_by_y: dict[y] -> list of (x1, x2) inclusive horizontal intervals.
        ramp_cols: [outline, deep_shadow, shadow, mid, lit, highlight]
        """
        c_out, c_deep, c_shd, c_mid, c_lit, c_hi = ramp_cols
        ys = sorted(spans_by_y.keys())
        min_y, max_y = ys[0], ys[-1]

        # Pre-pass: ground contact shadow under points extending past y=22 & drape shadow on red hem
        for y in ys:
            for x1, x2 in spans_by_y[y]:
                if 17 <= y <= 21:
                    if x1 - 1 >= 3:
                        put(img, x1 - 1, y, RED[1] if y < 20 else RED[0])
                    if x2 + 1 <= 44:
                        put(img, x2 + 1, y, RED[0])
                if y >= 22:
                    for sx in range(x1, x2 + 2):
                        if y + 1 <= 30:
                            put(img, sx, y + 1, INK[0])
                        if y + 2 <= 30:
                            put(img, sx, y + 2, INK[1])
                if cast_shadow_left and 7 <= y <= 16:
                    # Cast 1px overlap shadow onto the pennant underneath
                    px_under = img.getpixel((x1 - 1, y))
                    if px_under[3] == 255:
                        if px_under[:3] in {c[:3] for c in YELLOW + ORANGE}:
                            put(img, x1 - 1, y, YELLOW[1])
                        elif px_under[:3] in {c[:3] for c in KURO}:
                            put(img, x1 - 1, y, KURO[0])

        # Build fast occupancy set for outline detection
        occ = set()
        for y, segs in spans_by_y.items():
            for x1, x2 in segs:
                for x in range(x1, x2 + 1):
                    occ.add((x, y))

        for (x, y) in sorted(occ, key=lambda p: (p[1], p[0])):
            is_top = (x, y - 1) not in occ
            is_bot = (x, y + 1) not in occ
            is_left = (x - 1, y) not in occ
            is_right = (x + 1, y) not in occ

            if is_top or is_bot or is_left or is_right:
                put(img, x, y, c_out)
                continue

            # Front 3D fabric thickness just above bottom outline on extending points
            if (x, y + 2) not in occ and y >= 18:
                put(img, x, y, c_deep)
                continue

            # Quilted diagonal diamond puff-batting texture + top-left directional light
            d1 = (x + y) % 5 == 0
            d2 = (x - y) % 5 == 0
            is_quilt_crease = (d1 or d2) and y <= 21

            # Drape ridge highlight where points ride over the thick red hem (y=18)
            if y == 18:
                put(img, x, y, c_hi if not is_quilt_crease else c_mid)
                continue
            if y in (20, 21):
                # Sloping downward over front of red hem
                put(img, x, y, c_shd if is_quilt_crease else c_mid)
                continue

            if is_quilt_crease:
                put(img, x, y, c_shd if y > 13 else c_mid)
            else:
                # Lit quilted puff centers biased toward top-left
                puff_center = ((x + y) % 5 in (2, 3)) and ((x - y) % 5 in (2, 3))
                if puff_center and y <= 16:
                    put(img, x, y, c_hi)
                elif y <= 14:
                    put(img, x, y, c_lit)
                elif y <= 23:
                    put(img, x, y, c_mid if (x % 3 == 0) else c_lit)
                else:
                    put(img, x, y, c_mid)

    # 2. Pennant 1 (Left): OCHRE broad swallowtail pennant
    ochre_spans = {}
    for y in range(6, 15):
        xl = 7 if y <= 11 else 6
        ochre_spans[y] = [(xl, 20)]
    ochre_pts = {
        15: [(6, 12), (14, 20)],
        16: [(6, 12), (14, 19)],
        17: [(6, 11), (15, 19)],
        18: [(6, 10), (15, 18)],
        19: [(6, 10), (15, 18)],
        20: [(6, 10), (15, 18)],
        21: [(7, 10), (15, 18)],
        22: [(7, 10), (15, 17)],
        23: [(7, 9), (16, 18)],
        24: [(7, 9), (16, 18)],
        25: [(7, 9), (16, 17)],
        26: [(8, 9), (16, 17)],
        27: [(8, 9), (16, 17)],
        28: [(8, 8), (17, 17)],
    }
    ochre_spans.update(ochre_pts)
    ochre_ramp = [YELLOW[0], YELLOW[1], ORANGE[2], ORANGE[3], YELLOW[3], YELLOW[4]]
    draw_swallowtail_pennant(ochre_spans, ochre_ramp, cast_shadow_left=False)

    # 3. Pennant 2 (Center): BLACK broad swallowtail pennant overlapping Ochre
    black_spans = {}
    for y in range(6, 15):
        black_spans[y] = [(17, 31)]
    black_pts = {
        15: [(17, 23), (25, 31)],
        16: [(18, 23), (25, 30)],
        17: [(18, 22), (26, 30)],
        18: [(19, 22), (26, 29)],
        19: [(19, 22), (26, 29)],
        20: [(19, 22), (26, 29)],
        21: [(19, 22), (26, 29)],
        22: [(20, 22), (26, 28)],
        23: [(20, 22), (26, 28)],
        24: [(20, 22), (26, 28)],
        25: [(20, 21), (27, 28)],
        26: [(20, 21), (27, 28)],
        27: [(20, 21), (27, 28)],
        28: [(20, 21), (27, 28)],
        29: [(21, 21), (27, 27)],
    }
    black_spans.update(black_pts)
    black_ramp = [KURO[0], KURO[1], KURO[1], KURO[2], KURO[3], KURO[4]]
    draw_swallowtail_pennant(black_spans, black_ramp, cast_shadow_left=True)

    # 4. Pennant 3 (Right): CREAM broad swallowtail pennant overlapping Black
    cream_spans = {}
    for y in range(6, 15):
        xr = 40 if y <= 11 else 41
        cream_spans[y] = [(28, xr)]
    cream_pts = {
        15: [(28, 34), (36, 41)],
        16: [(29, 34), (36, 41)],
        17: [(29, 33), (37, 41)],
        18: [(30, 33), (37, 41)],
        19: [(30, 33), (37, 41)],
        20: [(30, 33), (37, 41)],
        21: [(30, 33), (37, 40)],
        22: [(31, 33), (37, 40)],
        23: [(31, 32), (38, 40)],
        24: [(31, 32), (38, 40)],
        25: [(31, 32), (38, 39)],
        26: [(31, 32), (38, 39)],
        27: [(31, 32), (38, 39)],
        28: [(31, 31), (39, 39)],
    }
    cream_spans.update(cream_pts)
    cream_ramp = [CREAM[0], CREAM[1], CREAM[2], CREAM[4], CREAM[5], CREAM[6]]
    draw_swallowtail_pennant(cream_spans, cream_ramp, cast_shadow_left=True)

    # 5. Hand-stitched patchwork whip-stitches along overlapping pennant seams & top red hem
    for sy in (8, 11, 14):
        # Black overlapping Ochre at x=17
        put(img, 17, sy, CREAM[5])
        put(img, 18, sy, CREAM[4])
        # Cream overlapping Black at x=28
        put(img, 28, sy, RED[4])
        put(img, 29, sy, RED[3])

    for sx in (10, 14, 21, 25, 32, 37):
        put(img, sx, 6, CREAM[5] if sx < 28 else RED[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-ruffled-shirt-hamper", (32, 32), build_pirate_ruffled_shirt_hamper()),
        ("fa-sea-chest-foldout-piano", (48, 32), build_sea_chest_foldout_piano()),
        ("fa-pirate-flag-patchwork-quilt", (48, 32), build_pirate_flag_patchwork_quilt()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()