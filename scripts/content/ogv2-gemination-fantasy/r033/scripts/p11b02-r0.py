import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(1337)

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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, col)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"Off-palette color {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_petal_sewing_box():
    """32x32 3/4 top-down open cherrywood sewing box with propped 5-petal lid,
    thread spools, smooth plum pincushion (no pins sticking up), silver scissors,
    and a low front drawer."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cha = PAL["cha"]
    brick = PAL["brick"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    pink = PAL["pink"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    teal = PAL["teal"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    moss = PAL["moss"]
    ink = PAL["ink"]

    # 1. Soft opaque ground contact shadow
    hline(img, 4, 27, 29, ink[0])
    px(img, 3, 29, ink[1])
    px(img, 28, 29, ink[1])
    hline(img, 5, 26, 30, ink[0])
    px(img, 4, 30, ink[1])
    px(img, 27, 30, ink[1])

    # 2. Propped-open 5-petal blossom lid at back (y=1..10, x=4..27)
    lid_spans = {
        1: [(14, 17)],
        2: [(13, 18)],
        3: [(9, 10), (12, 19), (21, 22)],
        4: [(8, 23)],
        5: [(5, 6), (8, 23), (25, 26)],
        6: [(4, 27)],
        7: [(4, 27)],
        8: [(4, 27)],
        9: [(4, 27)],
        10: [(5, 26)],
    }
    lid_mask = set()
    for y, spans in lid_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                lid_mask.add((x, y))

    # Base cherrywood fill for lid
    for (x, y) in lid_mask:
        if x < 12:
            px(img, x, y, brick[4] if y <= 7 else brick[3])
        elif x <= 19:
            px(img, x, y, cha[4] if y <= 6 else brick[3])
        else:
            px(img, x, y, brick[3] if y <= 7 else brick[2])

    # Top-left inner petal highlights (1px inside top outline)
    for hx, hy in [(14, 2), (15, 2), (16, 2), (13, 3)]:
        px(img, hx, hy, cha[6])
    px(img, 17, 2, brick[5])
    for hx, hy in [(9, 4), (10, 4)]:
        px(img, hx, hy, brick[6])
    for hx, hy in [(5, 6), (6, 6), (21, 4), (22, 4)]:
        px(img, hx, hy, brick[5])
    for hx, hy in [(25, 6), (26, 6)]:
        px(img, hx, hy, brick[4])

    # Carved vertical petal rib creases & adjacent bevel highlights
    vline(img, 7, 6, 9, brick[1])
    vline(img, 8, 5, 9, cha[5])
    vline(img, 11, 4, 9, brick[1])
    vline(img, 12, 3, 9, cha[5])
    vline(img, 19, 3, 9, brick[2])
    vline(img, 20, 4, 9, brick[1])
    vline(img, 23, 5, 9, brick[2])
    vline(img, 24, 6, 9, brick[1])

    # Delicate elven floral bud inlay on center petal
    px(img, 15, 5, cream[5])
    px(img, 16, 5, cream[4])
    px(img, 15, 6, cream[4])
    px(img, 16, 6, cream[3])
    px(img, 15, 7, moss[3])
    px(img, 16, 7, moss[2])

    # Dark cherrywood outline around lid perimeter
    for (x, y) in lid_mask:
        is_edge = False
        for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
            if ny <= 10 and (nx, ny) not in lid_mask:
                is_edge = True
                break
        if is_edge:
            px(img, x, y, brick[0] if (y <= 5 and x <= 18) else cha[0])
    hline(img, 5, 26, 10, cha[0])

    # 3. Open top plane of rectangular cherrywood sewing box (y=11..20, x=3..28)
    rect(img, 3, 11, 28, 20, cha[0])
    # Wooden outer rim of open box
    hline(img, 4, 15, 11, cha[5])
    hline(img, 16, 27, 11, cha[4])
    vline(img, 4, 11, 16, cha[6])
    vline(img, 4, 17, 20, cha[5])
    vline(img, 27, 11, 15, cha[4])
    vline(img, 27, 16, 20, cha[3])
    hline(img, 4, 17, 20, cha[6])
    hline(img, 18, 27, 20, cha[5])

    # Brass hinges joining propped lid to back rim
    for hx in (8, 22):
        px(img, hx, 10, yellow[4])
        px(img, hx + 1, 10, yellow[3])
        px(img, hx, 11, yellow[3])
        px(img, hx + 1, 11, yellow[1])

    # Recessed interior walls & dark tray lining (x=5..26, y=12..19)
    rect(img, 5, 12, 26, 19, darkwood[1])
    hline(img, 5, 26, 12, cedar[1])
    vline(img, 5, 12, 19, cedar[1])

    # Two wooden interior compartment dividers (x=12 and x=19)
    vline(img, 12, 12, 19, cedar[4])
    px(img, 12, 12, cedar[3])
    vline(img, 19, 12, 19, cedar[4])
    px(img, 19, 12, cedar[3])

    # --- Left Compartment (x=5..11, y=13..19): 3 Thread Spools ---
    # Spool 1: Horizontal teal thread spool (x=5..10, y=13..15)
    px(img, 5, 13, cedar[5])
    px(img, 5, 14, cedar[4])
    px(img, 5, 15, cedar[2])
    px(img, 10, 13, cedar[4])
    px(img, 10, 14, cedar[3])
    px(img, 10, 15, cedar[1])
    for idx, tx in enumerate(range(6, 10)):
        px(img, tx, 13, teal[5] if idx == 1 else teal[4])
        px(img, tx, 14, teal[4] if idx % 2 == 1 else teal[3])
        px(img, tx, 15, teal[2] if idx % 2 == 1 else teal[1])

    # Spool 2: Horizontal gold thread spool (x=5..9, y=17..19)
    px(img, 5, 17, cedar[5])
    px(img, 5, 18, cedar[4])
    px(img, 5, 19, cedar[2])
    px(img, 9, 17, cedar[4])
    px(img, 9, 18, cedar[3])
    px(img, 9, 19, cedar[1])
    px(img, 6, 17, yellow[4])
    px(img, 7, 17, yellow[5])
    px(img, 8, 17, yellow[4])
    px(img, 6, 18, yellow[3])
    px(img, 7, 18, yellow[4])
    px(img, 8, 18, yellow[2])
    px(img, 6, 19, yellow[1])
    px(img, 7, 19, yellow[2])
    px(img, 8, 19, yellow[1])

    # Spool 3: Upright blue bobbin (x=10..11, y=16..19)
    px(img, 10, 16, cedar[5])
    px(img, 11, 16, cedar[3])
    px(img, 10, 17, blue[5])
    px(img, 11, 17, blue[3])
    px(img, 10, 18, blue[4])
    px(img, 11, 18, blue[2])
    px(img, 10, 19, cedar[3])
    px(img, 11, 19, cedar[1])

    # --- Center Compartment (x=13..18, y=12..19): Smooth Plum Pincushion (NO pins) ---
    # Rounded cushion dome (6x7, smooth velvet top)
    hline(img, 14, 15, 12, pink[2])
    hline(img, 16, 17, 12, pink[1])
    vline(img, 13, 13, 15, pink[2])
    vline(img, 13, 16, 17, pink[1])
    vline(img, 18, 13, 17, pink[0])
    hline(img, 14, 17, 18, pink[0])

    rect(img, 14, 13, 17, 17, pink[2])
    # Top-left plump cushion highlight
    px(img, 14, 13, pink[4])
    px(img, 15, 13, pink[4])
    px(img, 14, 14, pink[4])
    px(img, 16, 13, pink[3])
    px(img, 15, 14, pink[3])
    px(img, 16, 14, pink[3])
    px(img, 14, 15, pink[3])
    # Subtle center tufted dimple & right/bottom shading
    px(img, 15, 15, pink[1])
    vline(img, 17, 15, 17, pink[1])
    hline(img, 14, 16, 17, pink[1])
    px(img, 17, 17, pink[0])

    # --- Right Compartment (x=20..26, y=13..19): Silver Sewing Scissors ---
    # Left finger ring (x=20..22, y=17..19, hole at 21,18)
    px(img, 20, 17, steel[5])
    px(img, 21, 17, steel[5])
    px(img, 22, 17, steel[4])
    px(img, 20, 18, steel[5])
    px(img, 21, 18, darkwood[1])
    px(img, 22, 18, steel[4])
    px(img, 20, 19, steel[3])
    px(img, 21, 19, steel[4])
    px(img, 22, 19, steel[2])

    # Right finger ring (x=24..26, y=16..18, hole at 25,17)
    px(img, 24, 16, steel[5])
    px(img, 25, 16, steel[5])
    px(img, 26, 16, steel[3])
    px(img, 24, 17, steel[4])
    px(img, 25, 17, darkwood[1])
    px(img, 26, 17, steel[3])
    px(img, 24, 18, steel[2])
    px(img, 25, 18, steel[3])
    px(img, 26, 18, steel[2])

    # Pivot & open V-blades pointing up-left / up
    px(img, 22, 16, steel[4])
    px(img, 23, 17, steel[3])
    px(img, 23, 16, steel[6])
    # Blade 1 (angled up-left)
    px(img, 22, 15, steel[5])
    px(img, 21, 15, steel[3])
    px(img, 21, 14, steel[6])
    px(img, 20, 14, steel[3])
    px(img, 20, 13, steel[6])
    # Blade 2 (angled up)
    px(img, 23, 15, steel[5])
    px(img, 23, 14, steel[6])
    px(img, 24, 14, steel[3])
    px(img, 24, 13, steel[6])

    # 4. Front Vertical Face & Low Front Drawer (y=21..29, x=3..28)
    rect(img, 3, 21, 28, 28, cha[0])
    # Top overhang shadow under box rim
    hline(img, 4, 16, 21, cha[2])
    hline(img, 17, 27, 21, cha[1])

    # Corner posts
    vline(img, 4, 22, 27, brick[4])
    vline(img, 5, 22, 27, brick[3])
    vline(img, 26, 22, 27, cha[3])
    vline(img, 27, 22, 27, cha[2])

    # Recessed front drawer seam (x=6..25, y=22..27)
    rect(img, 6, 22, 25, 27, cha[1])
    hline(img, 6, 25, 22, cha[0])
    vline(img, 25, 22, 27, cha[0])

    # Drawer front wood panel (x=7..24, y=23..26)
    hline(img, 7, 16, 23, cha[5])
    hline(img, 17, 24, 23, brick[4])
    rect(img, 7, 24, 24, 25, brick[3])
    hline(img, 8, 12, 24, cha[4])
    hline(img, 19, 22, 25, cha[4])
    hline(img, 7, 16, 26, brick[2])
    hline(img, 17, 24, 26, cha[2])

    # Brass drawer pull handle (x=14..17, y=24..25)
    px(img, 14, 24, yellow[3])
    px(img, 15, 24, yellow[5])
    px(img, 16, 24, yellow[4])
    px(img, 17, 24, yellow[2])
    px(img, 14, 25, cha[1])
    px(img, 15, 25, yellow[2])
    px(img, 16, 25, yellow[1])
    px(img, 17, 25, cha[1])

    # Sturdy wooden bracket feet at left & right corners
    hline(img, 4, 6, 28, brick[2])
    hline(img, 25, 27, 28, cha[2])
    hline(img, 3, 7, 29, cha[0])
    hline(img, 24, 28, 29, cha[0])

    return img


def draw_split_log(img, fx0, fy0, length, dx, split_type):
    """Draws one 3/4 top-down split firewood log of front-end size 5x4 at (fx0, fy0),
    receding upward-right by (dx, -length), with bark & split-wood top facets and a
    pale wedge/D-shaped cut face (no eye-like center dots)."""
    wood = PAL["wood"]
    cream = PAL["cream"]

    # Receding 3D log body (back-to-front)
    for s in range(length, 0, -1):
        sy = fy0 - s
        sx = fx0 + int(round(dx * s / float(length)))
        if s == length:
            hline(img, sx + 1, sx + 3, sy, wood[0])
            continue

        px(img, sx, sy, wood[0])
        px(img, sx + 4, sy, wood[0])
        # Right cylinder depth skirt
        px(img, sx + 4, sy + 1, wood[1])
        px(img, sx + 4, sy + 2, wood[0])

        if split_type == "half_bark_top":
            px(img, sx + 1, sy, wood[5] if s % 4 == 2 else wood[4])
            px(img, sx + 2, sy, wood[2] if s % 3 == 0 else wood[3])
            px(img, sx + 3, sy, wood[2])
        elif split_type == "split_left":
            px(img, sx + 1, sy, cream[3])
            px(img, sx + 2, sy, cream[3] if s % 3 == 1 else cream[2])
            px(img, sx + 3, sy, wood[3])
        else:  # split_right
            px(img, sx + 1, sy, wood[4])
            px(img, sx + 2, sy, wood[2])
            px(img, sx + 3, sy, cream[2] if s % 2 == 0 else cream[3])

    # Front pale split cut face (5x4 wedge / half-log)
    if split_type == "half_bark_top":
        px(img, fx0, fy0, wood[1])
        hline(img, fx0 + 1, fx0 + 3, fy0, wood[1])
        px(img, fx0 + 4, fy0, wood[0])

        px(img, fx0, fy0 + 1, wood[1])
        px(img, fx0 + 1, fy0 + 1, cream[6])
        px(img, fx0 + 2, fy0 + 1, cream[5])
        px(img, fx0 + 3, fy0 + 1, cream[4])
        px(img, fx0 + 4, fy0 + 1, wood[0])

        px(img, fx0, fy0 + 2, wood[1])
        px(img, fx0 + 1, fy0 + 2, cream[5])
        px(img, fx0 + 2, fy0 + 2, cream[4])
        px(img, fx0 + 3, fy0 + 2, cream[3])
        px(img, fx0 + 4, fy0 + 2, wood[0])

        px(img, fx0, fy0 + 3, cream[0])
        hline(img, fx0 + 1, fx0 + 3, fy0 + 3, cream[1])
        px(img, fx0 + 4, fy0 + 3, wood[0])

    elif split_type == "split_left":
        px(img, fx0, fy0, cream[1])
        px(img, fx0 + 1, fy0, cream[5])
        px(img, fx0 + 2, fy0, cream[4])
        px(img, fx0 + 3, fy0, wood[2])
        px(img, fx0 + 4, fy0, wood[0])

        px(img, fx0, fy0 + 1, cream[1])
        px(img, fx0 + 1, fy0 + 1, cream[6])
        px(img, fx0 + 2, fy0 + 1, cream[5])
        px(img, fx0 + 3, fy0 + 1, cream[4])
        px(img, fx0 + 4, fy0 + 1, wood[1])

        px(img, fx0, fy0 + 2, cream[0])
        px(img, fx0 + 1, fy0 + 2, cream[4])
        px(img, fx0 + 2, fy0 + 2, cream[4])
        px(img, fx0 + 3, fy0 + 2, cream[3])
        px(img, fx0 + 4, fy0 + 2, wood[0])

        px(img, fx0, fy0 + 3, wood[0])
        hline(img, fx0 + 1, fx0 + 3, fy0 + 3, wood[1])
        px(img, fx0 + 4, fy0 + 3, wood[0])

    else:  # split_right
        px(img, fx0, fy0, wood[0])
        px(img, fx0 + 1, fy0, wood[2])
        px(img, fx0 + 2, fy0, cream[5])
        px(img, fx0 + 3, fy0, cream[4])
        px(img, fx0 + 4, fy0, cream[1])

        px(img, fx0, fy0 + 1, wood[1])
        px(img, fx0 + 1, fy0 + 1, cream[5])
        px(img, fx0 + 2, fy0 + 1, cream[6])
        px(img, fx0 + 3, fy0 + 1, cream[4])
        px(img, fx0 + 4, fy0 + 1, cream[1])

        px(img, fx0, fy0 + 2, wood[1])
        px(img, fx0 + 1, fy0 + 2, cream[4])
        px(img, fx0 + 2, fy0 + 2, cream[4])
        px(img, fx0 + 3, fy0 + 2, cream[3])
        px(img, fx0 + 4, fy0 + 2, cream[0])

        px(img, fx0, fy0 + 3, wood[0])
        hline(img, fx0 + 1, fx0 + 3, fy0 + 3, wood[0])
        px(img, fx0 + 4, fy0 + 3, wood[0])


def draw_chestnut_firewood_cradle():
    """32x32 3/4 top-down low open cradle made of a split chestnut husk shell,
    concave interior visible from above, holding a neat 6-log pyramid pile of
    split firewood logs with pale cut ends facing forward through a deep V-notch."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    ink = PAL["ink"]

    # 1. Ground contact shadow & low wooden cradle skid feet (y=26..30)
    hline(img, 5, 26, 28, ink[0])
    px(img, 4, 28, ink[1])
    px(img, 27, 28, ink[1])
    hline(img, 5, 26, 29, ink[0])
    hline(img, 8, 23, 30, ink[0])

    # Left & right wooden cradle skid feet
    rect(img, 5, 25, 9, 28, wood[0])
    hline(img, 6, 8, 26, wood[4])
    hline(img, 6, 8, 27, wood[2])

    rect(img, 22, 25, 26, 28, wood[0])
    hline(img, 23, 25, 26, wood[3])
    hline(img, 23, 25, 27, wood[1])

    # 2. Back rim & concave open interior of split chestnut husk bowl (y=6..25)
    bowl_spans = {
        6: (11, 20),
        7: (8, 23),
        8: (6, 25),
        9: (5, 26),
        10: (4, 27),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (6, 25),
        24: (8, 23),
        25: (10, 21),
        26: (12, 19),
    }
    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 6:
                px(img, x, y, wood[0])
            elif y == 7:
                px(img, x, y, floorwood[4] if x <= 16 else floorwood[3])
            elif y <= 10:
                # Pale tan velvety inner chestnut husk lining visible at back of open cradle
                if x <= x0 + 1:
                    px(img, x, y, floorwood[4])
                elif x >= x1 - 1:
                    px(img, x, y, floorwood[3])
                else:
                    px(img, x, y, cedar[5] if x <= 14 else (cedar[4] if x <= 19 else cedar[3]))
            elif y <= 13:
                px(img, x, y, cedar[3] if x <= 12 else cedar[2])
            else:
                px(img, x, y, wood[1])

    # Back rim inner bevel shadow separating outer rim from pale husk lining
    hline(img, 10, 21, 7, floorwood[4])
    px(img, 8, 7, wood[0])
    px(img, 9, 7, wood[0])
    px(img, 22, 7, wood[0])
    px(img, 23, 7, wood[0])

    # 3. Neat 6-log stacked firewood pile inside the open bowl (bottom-to-top)
    # Bottom layer: 3 split logs cradled along the shell floor
    draw_split_log(img, fx0=8, fy0=19, length=8, dx=1, split_type="split_right")
    draw_split_log(img, fx0=19, fy0=19, length=8, dx=1, split_type="split_left")
    draw_split_log(img, fx0=13, fy0=21, length=9, dx=1, split_type="half_bark_top")

    # Middle layer: 2 split logs resting in the valleys (staggered 1px for natural 3/4 depth)
    draw_split_log(img, fx0=10, fy0=16, length=7, dx=1, split_type="split_left")
    draw_split_log(img, fx0=16, fy0=17, length=8, dx=1, split_type="half_bark_top")

    # Top peak log: 1 split log crowning the pile
    draw_split_log(img, fx0=13, fy0=13, length=5, dx=1, split_type="split_right")

    # 4. Front curved chestnut-brown sides & deep V-shaped front notch cradling the logs
    # Left side wall span per row: (outer_x, inner_notch_x)
    left_wall = {
        10: (4, 6),
        11: (3, 6),
        12: (3, 6),
        13: (3, 6),
        14: (3, 6),
        15: (3, 7),
        16: (3, 7),
        17: (3, 7),
        18: (3, 7),
        19: (3, 7),
        20: (4, 7),
        21: (4, 8),
        22: (5, 9),
        23: (6, 11),
        24: (8, 12),
    }
    for y, (lx0, lx1) in left_wall.items():
        for x in range(lx0, lx1 + 1):
            if x == lx0:
                px(img, x, y, wood[0])
            elif x == lx1:
                # Pale inner husk lip along upper rim & V-notch slope
                px(img, x, y, cedar[5] if y <= 18 else cedar[4])
            elif x == lx1 - 1:
                px(img, x, y, floorwood[5] if y <= 19 else floorwood[4])
            elif x == lx0 + 1:
                px(img, x, y, floorwood[2] if y >= 19 else floorwood[3])
            else:
                px(img, x, y, floorwood[4] if y <= 18 else floorwood[3])

    # Right side wall span per row: (inner_notch_x, outer_x)
    right_wall = {
        10: (25, 27),
        11: (25, 28),
        12: (25, 28),
        13: (25, 28),
        14: (25, 28),
        15: (24, 28),
        16: (24, 28),
        17: (24, 28),
        18: (24, 28),
        19: (24, 28),
        20: (24, 27),
        21: (23, 27),
        22: (22, 26),
        23: (20, 25),
        24: (19, 23),
    }
    for y, (rx0, rx1) in right_wall.items():
        for x in range(rx0, rx1 + 1):
            if x == rx1:
                px(img, x, y, wood[0])
            elif x == rx0:
                px(img, x, y, cedar[4] if y <= 19 else cedar[3])
            elif x == rx0 + 1:
                px(img, x, y, floorwood[4] if y <= 18 else floorwood[3])
            elif x == rx1 - 1:
                px(img, x, y, wood[1] if y >= 18 else floorwood[1])
            else:
                px(img, x, y, floorwood[2])

    # Bottom vertex of the deep V-shaped notch (y=25..27) underneath the front center log
    hline(img, 9, 22, 25, floorwood[2])
    px(img, 9, 25, wood[0])
    px(img, 10, 25, floorwood[3])
    px(img, 11, 25, floorwood[3])
    px(img, 12, 25, cedar[4])
    hline(img, 13, 18, 25, cedar[3])
    px(img, 19, 25, cedar[3])
    px(img, 22, 25, wood[0])

    hline(img, 11, 20, 26, floorwood[1])
    px(img, 11, 26, wood[0])
    px(img, 12, 26, floorwood[2])
    px(img, 13, 26, floorwood[2])
    px(img, 20, 26, wood[0])
    hline(img, 13, 18, 27, wood[0])

    # Spiky chestnut-husk burr pips & outer husk texture
    # Outer left burr spikes (x=2)
    for by in (12, 15, 18, 21):
        px(img, 2, by, wood[0])
        px(img, 3, by, straw[3] if by <= 15 else cedar[4])
    # Outer right burr spikes (x=29)
    for by in (12, 15, 18, 21):
        px(img, 29, by, wood[0])
        px(img, 28, by, cedar[3] if by <= 15 else wood[3])

    # Subtle raised prickly burr nubs across the left & right chestnut shell faces
    for bx, by in [(5, 14), (4, 17), (6, 20), (8, 23)]:
        px(img, bx, by, straw[4])
        px(img, bx, by + 1, floorwood[2])
    for bx, by in [(26, 14), (27, 17), (25, 20), (22, 23)]:
        px(img, bx, by, cedar[4])
        px(img, bx, by + 1, wood[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-petal-sewing-box": draw_petal_sewing_box(),
        "fa-elven-chestnut-firewood-cradle": draw_chestnut_firewood_cradle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()