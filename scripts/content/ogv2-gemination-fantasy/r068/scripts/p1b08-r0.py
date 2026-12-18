import math
import os
import random
import sys
from PIL import Image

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
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(px, w, h, x, y, col)


def vline(px, w, h, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(px, w, h, x, y, col)


def fill_rect(px, w, h, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(px, w, h, x0, x1, y, col)


def fill_ellipse(px, w, h, cx, cy, rx, ry, col):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(px, w, h, x, y, col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} not in locked palette at index {idx}")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-fan-trained-apple-tree (48x48)
# ---------------------------------------------------------------------------
def draw_clipped_tuft(px, w, h, x0, y0, x1, y1, rng):
    fol = PAL["foliage"]
    tw = x1 - x0 + 1
    th = y1 - y0 + 1
    cx = 0.5 * (x0 + x1)
    top_split = y0 + max(2, int(round(th * 0.42)))

    interior = set()
    for y in range(y0 + 1, y1):
        ry_norm = (y - 0.5 * (y0 + y1)) / (0.5 * th)
        for x in range(x0 + 1, x1):
            rx_norm = (x - cx) / (0.5 * tw)
            # Clipped cushion silhouette: slightly flatter bottom, rounded dome top
            if y >= (y0 + y1) * 0.5:
                val = (rx_norm ** 2) * 0.92 + (ry_norm ** 4) * 0.85
            else:
                val = (rx_norm ** 2) * 0.96 + (ry_norm ** 2) * 0.96
            # Slight organic clipped leaf scallops
            scallop = 0.06 * math.sin(x * 1.7 + y * 0.9)
            if val + scallop <= 0.88:
                interior.add((x, y))

    # Ensure core block is solid so clipped pad never has pinholes
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            if ((x in (x0 + 2, x1 - 2)) and (y in (y0 + 2, y1 - 1))):
                continue
            interior.add((x, y))

    # 4-connected 1px foliage[0] outline
    outline = set()
    for (x, y) in interior:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in interior and x0 <= nx <= x1 and y0 <= ny <= y1:
                outline.add((nx, ny))

    for (x, y) in outline:
        put_px(px, w, h, x, y, fol[0])

    for (x, y) in sorted(interior):
        rel_x = (x - x0) / max(1, tw - 1)
        # 3/4 top plane vs clipped front face
        brow_y = top_split + (1 if ((x // 2) % 2 == 0) else 0)
        if y < brow_y:
            # Sunlit top plane of clipped tuft
            col = fol[5]
            if rel_x < 0.62 and y <= y0 + 3 and ((x + y) % 3 != 0):
                col = fol[6]
            elif rel_x > 0.78:
                col = fol[4]
            elif (x * 3 + y * 5) % 11 == 0:
                col = fol[4]
        elif y == brow_y:
            col = fol[5] if rel_x < 0.48 else fol[4]
        else:
            # Front vertical/curved clipped leaf face
            rel_front = (y - brow_y) / max(1, (y1 - 1 - brow_y))
            if rel_front >= 0.78 or (y == y1 - 1):
                col = fol[1] if rel_x > 0.35 else fol[2]
            elif rel_x < 0.32 and rel_front < 0.5:
                col = fol[4]
            elif rel_x > 0.68 or rel_front > 0.52:
                col = fol[2]
            else:
                col = fol[3]
            # Leaf cluster texture highlights on front face
            if (x + y * 2) % 7 == 0 and rel_front < 0.55 and rel_x < 0.65:
                col = fol[4]
            elif (x * 2 + y) % 9 == 0 and rel_front > 0.35:
                col = fol[1]
        if rng.random() < 0.03 and y < brow_y and rel_x < 0.5:
            col = fol[6]
        put_px(px, w, h, x, y, col)


def draw_red_apple(px, w, h, ax, ay, stem_up=1):
    red = PAL["red"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    # 6x6 crisp red apple silhouette
    rows = [
        [None, red[0], wood[1], red[0], red[0], None],
        [red[0], red[5], red[4], red[3], red[2], red[0]],
        [red[0], red[4], red[4], red[3], red[2], red[0]],
        [red[0], red[3], red[3], red[2], red[1], red[0]],
        [red[0], red[2], red[3], red[2], red[1], red[0]],
        [None, red[0], red[0], red[0], red[0], None],
    ]
    for dy, row in enumerate(rows):
        for dx, col in enumerate(row):
            if col is not None:
                put_px(px, w, h, ax + dx, ay + dy, col)
    # Stem reaching upward to bough/tuft
    for sy in range(1, stem_up + 1):
        put_px(px, w, h, ax + 2, ay - sy, wood[1] if sy == 1 else wood[2])
    # Tiny crown dimple shadow under stem
    put_px(px, w, h, ax + 2, ay + 1, red[2])
    # Tiny bright specular dot
    put_px(px, w, h, ax + 1, ay + 1, red[5])
    # Tiny 1px leaf detail at top of stem where space permits
    if stem_up >= 2:
        put_px(px, w, h, ax + 3, ay - 1, fol[5])


def make_fan_trained_apple_tree():
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(101)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    soil = PAL["soil"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(px, w, h, 23.5, 44.2, 16.0, 2.5, asphalt[0])
    fill_ellipse(px, w, h, 23.5, 44.0, 12.0, 1.8, ink[0])

    # 2. 3/4 Top-Down Wooden Orchard Planter Box (x=12..35, y=34..44)
    # Top plane (y=34..38) - 5px visible top plane above 6px front face
    hline(px, w, h, 14, 33, 34, cedar[0])
    hline(px, w, h, 13, 34, 38, wood[0])
    for y in range(35, 38):
        put_px(px, w, h, 12, y, cedar[0])
        put_px(px, w, h, 35, y, cedar[0])
    put_px(px, w, h, 13, 34, cedar[0])
    put_px(px, w, h, 34, 34, cedar[0])

    # Planter wooden rim top surface
    for x in range(13, 35):
        rim_col = cedar[6] if x < 22 else (cedar[5] if x < 29 else cedar[4])
        if x not in (13, 34):
            put_px(px, w, h, x, 35, rim_col)
    for y in range(35, 38):
        put_px(px, w, h, 13, y, cedar[5])
        put_px(px, w, h, 14, y, cedar[4])
        put_px(px, w, h, 33, y, cedar[3])
        put_px(px, w, h, 34, y, cedar[2])

    # Mulched soil bed inside top plane (x=15..32, y=36..37)
    for y in range(36, 38):
        for x in range(15, 33):
            col = soil[2] if x < 24 else soil[1]
            if (x + y) % 3 == 0 and x < 22:
                col = soil[3]
            if x in (17, 19) and y == 36:
                col = soil[4]
            if 21 <= x <= 26:
                col = soil[0]
            put_px(px, w, h, x, y, col)
    # Front lip of planter top rim at y=38 inner highlight
    for x in range(14, 34):
        put_px(px, w, h, x, 38, cedar[4] if x < 24 else cedar[3])
    put_px(px, w, h, 13, 38, wood[0])
    put_px(px, w, h, 34, 38, wood[0])

    # Planter front face (y=39..44, x=13..34)
    for y in range(39, 44):
        put_px(px, w, h, 13, y, wood[0])
        put_px(px, w, h, 34, y, wood[0])
        for x in range(14, 34):
            if x < 18:
                base = wood[5]
            elif x < 24:
                base = wood[4]
            elif x < 29:
                base = wood[3]
            else:
                base = wood[2]
            # Overhang lip shadow at y=39
            if y == 39:
                base = wood[3] if x < 23 else wood[1]
            # Vertical plank stave grooves
            elif x in (18, 23, 29):
                base = wood[2] if x < 25 else wood[1]
            # Rustic darkwood hoop strap at y=42
            if y == 42:
                base = darkwood[4] if x < 21 else (darkwood[3] if x < 28 else darkwood[1])
            put_px(px, w, h, x, y, base)
    hline(px, w, h, 14, 33, 44, wood[0])

    # 3. Candelabrum Trunk & Two Low Outward-Then-Straight-Up Boughs
    # Central trunk rising out of soil (x=21..26, y=27..37)
    for y in range(27, 37):
        put_px(px, w, h, 21, y, wood[0])
        put_px(px, w, h, 22, y, wood[5] if y > 28 else wood[4])
        put_px(px, w, h, 23, y, wood[4])
        put_px(px, w, h, 24, y, wood[3])
        put_px(px, w, h, 25, y, wood[2])
        put_px(px, w, h, 26, y, wood[0])
    # Root flare in soil at y=36..37
    put_px(px, w, h, 20, 36, soil[0])
    put_px(px, w, h, 21, 36, wood[4])
    put_px(px, w, h, 26, 36, wood[1])
    put_px(px, w, h, 27, 36, soil[0])

    # Two low horizontal boughs bending outward at y=29..33
    # Left horizontal bough (x=10..21)
    for x in range(11, 22):
        put_px(px, w, h, x, 29, wood[0])
        put_px(px, w, h, x, 30, wood[6] if x < 17 else wood[5])
        put_px(px, w, h, x, 31, wood[4])
        put_px(px, w, h, x, 32, wood[2])
        put_px(px, w, h, x, 33, wood[0])

    # Right horizontal bough (x=26..37)
    for x in range(26, 37):
        put_px(px, w, h, x, 29, wood[0])
        put_px(px, w, h, x, 30, wood[5] if x < 31 else wood[4])
        put_px(px, w, h, x, 31, wood[3])
        put_px(px, w, h, x, 32, wood[1])
        put_px(px, w, h, x, 33, wood[0])

    # Smooth fork junction on central trunk (y=30..32)
    put_px(px, w, h, 21, 30, wood[5])
    put_px(px, w, h, 21, 31, wood[4])
    put_px(px, w, h, 21, 32, wood[3])
    put_px(px, w, h, 26, 30, wood[4])
    put_px(px, w, h, 26, 31, wood[3])
    put_px(px, w, h, 26, 32, wood[1])

    # Left vertical candelabrum arm turning straight up (x=7..11, y=6..29) + rounded elbow
    for y in range(6, 30):
        put_px(px, w, h, 7, y, wood[0])
        put_px(px, w, h, 8, y, wood[5])
        put_px(px, w, h, 9, y, wood[4])
        put_px(px, w, h, 10, y, wood[2])
        put_px(px, w, h, 11, y, wood[0])
    # Left rounded elbow (x=7..12, y=28..33)
    put_px(px, w, h, 7, 30, wood[0])
    put_px(px, w, h, 7, 31, wood[0])
    put_px(px, w, h, 8, 30, wood[5])
    put_px(px, w, h, 8, 31, wood[4])
    put_px(px, w, h, 8, 32, wood[0])
    put_px(px, w, h, 9, 30, wood[5])
    put_px(px, w, h, 9, 31, wood[4])
    put_px(px, w, h, 9, 32, wood[2])
    put_px(px, w, h, 9, 33, wood[0])
    put_px(px, w, h, 10, 30, wood[5])
    put_px(px, w, h, 10, 31, wood[4])
    put_px(px, w, h, 10, 32, wood[2])
    put_px(px, w, h, 10, 33, wood[0])
    put_px(px, w, h, 11, 29, wood[0])
    put_px(px, w, h, 11, 30, wood[5])
    put_px(px, w, h, 11, 31, wood[4])
    put_px(px, w, h, 11, 32, wood[2])

    # Right vertical candelabrum arm turning straight up (x=36..40, y=6..29) + rounded elbow
    for y in range(6, 30):
        put_px(px, w, h, 36, y, wood[0])
        put_px(px, w, h, 37, y, wood[4])
        put_px(px, w, h, 38, y, wood[3])
        put_px(px, w, h, 39, y, wood[1])
        put_px(px, w, h, 40, y, wood[0])
    # Right rounded elbow (x=35..40, y=28..33)
    put_px(px, w, h, 40, 30, wood[0])
    put_px(px, w, h, 40, 31, wood[0])
    put_px(px, w, h, 39, 30, wood[3])
    put_px(px, w, h, 39, 31, wood[1])
    put_px(px, w, h, 39, 32, wood[0])
    put_px(px, w, h, 38, 30, wood[4])
    put_px(px, w, h, 38, 31, wood[3])
    put_px(px, w, h, 38, 32, wood[1])
    put_px(px, w, h, 38, 33, wood[0])
    put_px(px, w, h, 37, 30, wood[4])
    put_px(px, w, h, 37, 31, wood[3])
    put_px(px, w, h, 37, 32, wood[1])
    put_px(px, w, h, 37, 33, wood[0])
    put_px(px, w, h, 36, 29, wood[0])
    put_px(px, w, h, 36, 30, wood[4])
    put_px(px, w, h, 36, 31, wood[3])
    put_px(px, w, h, 36, 32, wood[1])

    # Slender top horizontal training spur connecting the two upper crown tufts (x=20..27, y=6..8)
    for x in range(20, 28):
        put_px(px, w, h, x, 6, wood[0])
        put_px(px, w, h, x, 7, wood[4] if x < 24 else wood[3])
        put_px(px, w, h, x, 8, wood[0])

    # 4. Five Clipped 3/4 Top-Down Green Tufts leaving crisp gaps for the 3 red apples
    # Top-left tuft (x=2..21, y=2..10)
    draw_clipped_tuft(px, w, h, 2, 2, 21, 10, rng)
    # Top-right tuft (x=26..45, y=2..10)
    draw_clipped_tuft(px, w, h, 26, 2, 45, 10, rng)
    # Lower-left tuft (x=2..16, y=19..26) - leaves low bough elbow y=27..33 clearly exposed
    draw_clipped_tuft(px, w, h, 2, 19, 16, 26, rng)
    # Lower-right tuft (x=31..45, y=19..26)
    draw_clipped_tuft(px, w, h, 31, 19, 45, 26, rng)
    # Center-low tuft (x=18..29, y=19..27) sitting on central trunk stub above low fork
    draw_clipped_tuft(px, w, h, 18, 19, 29, 27, rng)

    # Cast shadows from clipped tufts onto upright boughs immediately below them
    for x in (8, 9, 10):
        put_px(px, w, h, x, 11, wood[2] if x == 8 else wood[1])
        put_px(px, w, h, x, 27, wood[2] if x == 8 else wood[1])
    for x in (37, 38, 39):
        put_px(px, w, h, x, 11, wood[2] if x == 37 else wood[1])
        put_px(px, w, h, x, 27, wood[2] if x == 37 else wood[1])
    for x in (22, 23, 24, 25):
        put_px(px, w, h, x, 28, wood[2] if x < 24 else wood[1])

    # 5. Three Red Apples silhouetted cleanly in the three open gaps between clipped green tufts
    # Left gap apple (x=13..18, y=12..17)
    draw_red_apple(px, w, h, 13, 12, stem_up=1)
    # Center archway gap apple (x=21..26, y=11..16), hanging from top spur at y=8
    draw_red_apple(px, w, h, 21, 11, stem_up=2)
    # Right gap apple (x=29..34, y=12..17)
    draw_red_apple(px, w, h, 29, 12, stem_up=1)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-birdnest-fern-bowl (32x32)
# ---------------------------------------------------------------------------
def draw_broad_frond(px, w, h, p0, p1, p2, max_hw, phase, lit_bias=0.0, front_droop=False):
    fol = PAL["foliage"]
    samples = []
    steps = 90
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-5, math.hypot(tx, ty))
        nx = -ty / tlen
        ny = tx / tlen

        # Broad bird's-nest fern lance profile: narrow base, wide undulating mid-upper blade, rounded tip
        if t < 0.18:
            profile = 0.35 + 0.65 * (t / 0.18)
        elif t < 0.78:
            profile = 1.0
        else:
            u = (t - 0.78) / 0.22
            profile = math.sqrt(max(0.0, 1.0 - u * u))
        ruffle = 1.0 + 0.16 * math.sin(t * 15.0 + phase)
        hw = max(0.75, max_hw * profile * ruffle)
        samples.append((cx, cy, nx, ny, t, hw))

    interior = {}
    for y in range(0, h):
        for x in range(0, w):
            best_d = 999.0
            best_info = None
            for (cx, cy, nx, ny, t, hw) in samples:
                dx = x - cx
                dy = y - cy
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    lat = dx * nx + dy * ny
                    best_info = (t, lat, hw, nx, ny, dx, dy)
            if best_info is not None:
                t, lat, hw, nx, ny, dx, dy = best_info
                if best_d <= hw:
                    interior[(x, y)] = (t, lat, hw, nx, ny, dx, dy)

    # 1px 4-connected dark foliage[0] outline (skip right at funnel throat t < 0.10 so bases fuse smoothly)
    for (x, y), (t, _, _, _, _, _, _) in interior.items():
        if t < 0.08:
            continue
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (ox, oy) not in interior:
                put_px(px, w, h, ox, oy, fol[0])

    # Shade broad apple-green frond surface with top-left light (-0.7, -0.7)
    for (x, y), (t, lat, hw, nx, ny, dx, dy) in interior.items():
        # Midrib
        if abs(lat) <= 0.46 and 0.10 < t < 0.86:
            col = fol[2] if t < 0.30 else (fol[3] if t < 0.68 else fol[4])
            put_px(px, w, h, x, y, col)
            continue

        # Light facing factor across leaf half
        side_x = nx if lat >= 0 else -nx
        side_y = ny if lat >= 0 else -ny
        light_dot = (-0.72 * side_x - 0.69 * side_y) + lit_bias
        ripple = math.sin(t * 14.0 + phase)

        if t < 0.16:
            # Emerging from funnel hollow
            col = fol[2] if light_dot < 0.1 else fol[4]
        elif front_droop and t > 0.72:
            # Foreshortened front tip drooping downward over bowl rim
            col = fol[4] if (light_dot > 0.0 and t < 0.86) else fol[3]
            if t > 0.88:
                col = fol[2]
        else:
            if light_dot >= 0.15:
                col = fol[6] if (ripple > 0.18 and 0.24 < t < 0.82) else fol[5]
            elif light_dot >= -0.25:
                col = fol[5] if (ripple > 0.05) else fol[4]
            else:
                col = fol[4] if (ripple > 0.25 and t < 0.75) else fol[3]
                if t > 0.84 or abs(lat) > hw * 0.78:
                    col = fol[2]
        put_px(px, w, h, x, y, col)


def make_birdnest_fern_bowl():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    kuro = PAL["kuro"]
    fol = PAL["foliage"]
    soil = PAL["soil"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the bowl
    fill_ellipse(px, w, h, 15.5, 29.0, 9.8, 2.0, asphalt[0])
    fill_ellipse(px, w, h, 15.5, 28.8, 7.2, 1.4, ink[0])

    # 2. Shallow Black Bowl in 3/4 Top-Down View (x=5..26, y=18..28)
    bowl_pixels = set()
    for y in range(18, 29):
        for x in range(5, 27):
            # Rim ellipse centered at (15.5, 21.2), rx=10.5, ry=3.2
            dx = (x - 15.5) / 10.5
            dy_top = (y - 21.2) / 3.2
            in_rim = (dx * dx + dy_top * dy_top) <= 1.0
            # Shallow lower belly curving to foot at y=28
            dy_bot = (y - 21.2) / 7.2
            in_belly = (y >= 21) and ((dx * dx * 0.96 + dy_bot * dy_bot) <= 1.0)
            if in_rim or in_belly:
                bowl_pixels.add((x, y))

    # Flat foot trim at y=28
    for x in range(5, 27):
        if (x, 28) in bowl_pixels and (x < 10 or x > 21):
            bowl_pixels.remove((x, 28))

    bowl_outline = set()
    for (x, y) in bowl_pixels:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in bowl_pixels:
                bowl_outline.add((x, y))
                break

    for (x, y) in bowl_pixels:
        if (x, y) in bowl_outline:
            put_px(px, w, h, x, y, kuro[0])
            continue
        # Check if inside soil opening of shallow bowl
        dx = (x - 15.5) / 9.2
        dy_inner = (y - 21.0) / 2.3
        if dx * dx + dy_inner * dy_inner <= 1.0 and y <= 23:
            put_px(px, w, h, x, y, soil[0] if y < 21 else soil[1])
            continue

        # Front rim lip highlight (3/4 top edge of front bowl wall around y=23..24)
        front_rim_y = int(round(21.2 + 2.5 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.2) ** 2))))
        if y == front_rim_y:
            col = kuro[5] if x < 14 else (kuro[4] if x < 20 else kuro[3])
        elif y < front_rim_y:
            col = kuro[2] if x > 15 else kuro[1]
        else:
            # Curved exterior front face of shallow black bowl
            if x < 11:
                col = kuro[4] if y <= 25 else kuro[3]
            elif x < 17:
                col = kuro[3] if y <= 25 else kuro[2]
            elif x < 22:
                col = kuro[2] if y <= 25 else kuro[1]
            else:
                col = kuro[1]
            # Subtle glazed ceramic specular highlight on front-left belly
            if 8 <= x <= 11 and y == front_rim_y + 1:
                col = kuro[6] if x in (9, 10) else kuro[5]
        put_px(px, w, h, x, y, col)

    # 3. Single Funnel of Broad Apple-Green Fronds
    # Back-center upright broad frond
    draw_broad_frond(px, w, h, (15.5, 17.5), (15.2, 9.0), (15.8, 2.0), 2.9, 0.4, lit_bias=0.22)
    # Back-left broad frond (catches strong top-left light)
    draw_broad_frond(px, w, h, (13.6, 17.8), (9.0, 9.2), (3.8, 3.8), 2.7, 1.5, lit_bias=0.35)
    # Back-right broad frond
    draw_broad_frond(px, w, h, (17.4, 17.8), (22.0, 9.5), (27.2, 4.2), 2.7, 2.6, lit_bias=-0.05)
    # Mid-left arching broad frond
    draw_broad_frond(px, w, h, (12.4, 18.8), (5.8, 12.2), (1.8, 14.8), 2.6, 0.9, lit_bias=0.28, front_droop=True)
    # Mid-right arching broad frond
    draw_broad_frond(px, w, h, (18.6, 18.8), (25.2, 12.4), (29.2, 15.2), 2.6, 2.1, lit_bias=-0.12, front_droop=True)

    # Front-left and front-right foreshortened fronds arching out from funnel sides over bowl sides
    # Positioned to leave central funnel throat (x=13..18, y=17..22) and front black bowl rim clearly visible
    draw_broad_frond(px, w, h, (12.6, 20.0), (8.2, 18.4), (5.2, 22.4), 2.1, 1.2, lit_bias=0.25, front_droop=True)
    draw_broad_frond(px, w, h, (18.4, 20.0), (22.8, 18.4), (25.8, 22.4), 2.1, 2.4, lit_bias=-0.10, front_droop=True)

    # Cast 1px shadows from overhanging front fronds onto the black bowl rim/belly
    for sx, sy in ((5, 24), (6, 24), (7, 24), (24, 24), (25, 24), (26, 24)):
        if (sx, sy) in bowl_pixels and (sx, sy) not in bowl_outline:
            put_px(px, w, h, sx, sy, kuro[1])

    # 4. Crisp Dark Hollow & Curled Leaf Bases in the Funnel Center (x=12..19, y=16..21)
    # Deep nest hollow (x=14..17, y=17..19)
    for y in range(17, 20):
        for x in range(14, 18):
            put_px(px, w, h, x, y, fol[0])
    put_px(px, w, h, 15, 18, soil[0])
    put_px(px, w, h, 16, 18, soil[0])
    put_px(px, w, h, 15, 19, soil[0])
    put_px(px, w, h, 16, 19, fol[0])

    # Dark crevices separating individual curled leaf bases around the hollow
    put_px(px, w, h, 13, 18, fol[1])
    put_px(px, w, h, 18, 18, fol[1])
    put_px(px, w, h, 14, 16, fol[1])
    put_px(px, w, h, 17, 16, fol[1])
    put_px(px, w, h, 14, 20, fol[1])
    put_px(px, w, h, 15, 20, soil[1])
    put_px(px, w, h, 16, 20, soil[0])
    put_px(px, w, h, 17, 20, fol[1])

    # Curled apple-green leaf bases / young crosier hooks framing the dark hollow
    # Back curled bases
    put_px(px, w, h, 15, 16, fol[5])
    put_px(px, w, h, 16, 16, fol[4])
    put_px(px, w, h, 13, 16, fol[6])
    put_px(px, w, h, 18, 16, fol[5])
    # Left curled leaf base hook
    put_px(px, w, h, 12, 17, fol[6])
    put_px(px, w, h, 13, 17, fol[5])
    put_px(px, w, h, 12, 18, fol[5])
    put_px(px, w, h, 12, 19, fol[6])
    put_px(px, w, h, 13, 19, fol[5])
    put_px(px, w, h, 13, 20, fol[4])
    # Right curled leaf base hook
    put_px(px, w, h, 19, 17, fol[5])
    put_px(px, w, h, 18, 17, fol[4])
    put_px(px, w, h, 19, 18, fol[4])
    put_px(px, w, h, 19, 19, fol[5])
    put_px(px, w, h, 18, 19, fol[4])
    put_px(px, w, h, 18, 20, fol[3])
    # Low front-center curled sprout base & soil tucking cleanly behind the black bowl's front rim (y=21..23)
    put_px(px, w, h, 13, 21, fol[2])
    put_px(px, w, h, 14, 21, fol[4])
    put_px(px, w, h, 15, 21, fol[3])
    put_px(px, w, h, 16, 21, fol[2])
    put_px(px, w, h, 17, 21, fol[3])
    put_px(px, w, h, 18, 21, fol[2])

    # Re-assert front-center lip of the shallow black bowl (x=11..20, y=23..24) so 3/4 overlap is crisp
    for x in range(11, 21):
        put_px(px, w, h, x, 22, soil[0] if 13 <= x <= 18 else kuro[1])
        put_px(px, w, h, x, 23, kuro[5] if x < 15 else (kuro[4] if x < 19 else kuro[3]))

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-strawberry-rhubarb-swap-basket (32x16)
# Two broad halves of a green bean pod lie opened across a shallow straw basket,
# with four pale beans exposed above its low brown front rim.
# ---------------------------------------------------------------------------
def make_bean_pod_straw_basket():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    straw = PAL["straw"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    midori = PAL["midori"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow on ground (y=14..15)
    hline(px, w, h, 6, 25, 15, ink[0])
    hline(px, w, h, 4, 5, 14, asphalt[0])
    hline(px, w, h, 26, 27, 14, asphalt[0])

    # 2. Shallow Woven Straw Basket in 3/4 Top-Down View (x=1..30, y=3..14)
    # Basket tray top plane & wide woven straw side wings (y=3..11)
    hline(px, w, h, 7, 24, 3, straw[0])
    hline(px, w, h, 4, 6, 4, straw[0])
    hline(px, w, h, 25, 27, 4, straw[0])
    put_px(px, w, h, 2, 5, straw[0])
    put_px(px, w, h, 3, 5, straw[0])
    put_px(px, w, h, 28, 5, straw[0])
    put_px(px, w, h, 29, 5, straw[0])
    for y in range(6, 11):
        put_px(px, w, h, 1, y, straw[0])
        put_px(px, w, h, 30, y, straw[0])
    put_px(px, w, h, 2, 11, straw[0])
    put_px(px, w, h, 29, 11, straw[0])

    # Fill woven straw tray interior & side rims with twill weave pattern
    row_spans = {
        4: (7, 24),
        5: (4, 27),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
    }
    for y, (sx0, sx1) in row_spans.items():
        for x in range(sx0, sx1 + 1):
            weave = ((x + y) % 2 == 0)
            on_rim = (x <= sx0 + 2) or (x >= sx1 - 2) or (y == 4)
            if on_rim:
                if x < 16:
                    col = straw[5] if weave else straw[4]
                else:
                    col = straw[4] if weave else straw[3]
            else:
                # Shaded shallow interior floor of straw basket
                if x < 10:
                    col = straw[3] if weave else straw[2]
                elif x < 22:
                    col = straw[2] if weave else straw[1]
                else:
                    col = straw[2] if (weave and y < 7) else straw[1]
            put_px(px, w, h, x, y, col)

    # Shallow woven straw lower base peeking below the low brown front rim (y=13, outline y=14)
    for x in range(5, 27):
        weave = (x % 2 == 0)
        if x < 13:
            col = straw[4] if weave else straw[3]
        elif x < 21:
            col = straw[3] if weave else straw[2]
        else:
            col = straw[2] if weave else straw[1]
        put_px(px, w, h, x, 13, col)
    hline(px, w, h, 6, 25, 14, straw[0])
    put_px(px, w, h, 4, 13, straw[0])
    put_px(px, w, h, 5, 14, straw[0])
    put_px(px, w, h, 26, 14, straw[0])
    put_px(px, w, h, 27, 13, straw[0])

    # Low Brown Front Rim curving across the front of the shallow straw basket
    # Outer ends at x=3..5 and x=26..28 sit at y=10..12; main front span x=6..25 sits at y=11..12
    for x in range(3, 6):
        put_px(px, w, h, x, 10, wood[5] if x < 5 else wood[6])
        put_px(px, w, h, x, 11, wood[3])
        put_px(px, w, h, x, 12, wood[0] if x == 3 else straw[3])
    for x in range(26, 29):
        put_px(px, w, h, x, 10, wood[3] if x < 28 else wood[2])
        put_px(px, w, h, x, 11, wood[1])
        put_px(px, w, h, x, 12, wood[0] if x == 28 else straw[1])
    for x in range(6, 26):
        # Bound wooden/bark front rim with subtle binding notches every 4px
        notch = (x % 4 == 1)
        if x < 14:
            top_c = wood[4] if notch else wood[6]
            bot_c = wood[3] if notch else wood[4]
        elif x < 21:
            top_c = wood[3] if notch else wood[5]
            bot_c = wood[2] if notch else wood[3]
        else:
            top_c = wood[2] if notch else wood[4]
            bot_c = wood[1] if notch else wood[2]
        put_px(px, w, h, x, 11, top_c)
        put_px(px, w, h, x, 12, bot_c)

    # 3. Two Broad Halves of an Opened Green Bean Pod Lying Across the Basket
    # Pod spans x=4..27 in the basket, with curved left stem (x=1..4) and pointed right beak (x=27..30),
    # keeping woven golden straw sides (x=2..5, y=7..10 and x=26..29, y=7..10) clearly visible.

    # Broad Half 1: Upper/Back Pod Valve hinged open at y=1..6
    # Outer dorsal arch outline in foliage[0]
    hline(px, w, h, 9, 22, 1, fol[0])
    hline(px, w, h, 6, 8, 2, fol[0])
    hline(px, w, h, 23, 25, 2, fol[0])
    put_px(px, w, h, 4, 3, fol[0])
    put_px(px, w, h, 5, 3, fol[0])
    put_px(px, w, h, 26, 3, fol[0])
    put_px(px, w, h, 27, 4, fol[0])

    # Plump outer green dorsal wall of upper pod half
    for x in range(9, 23):
        put_px(px, w, h, x, 2, fol[6] if x < 16 else (fol[5] if x < 20 else fol[4]))
    for x in range(6, 9):
        put_px(px, w, h, x, 3, fol[5])
    for x in range(23, 26):
        put_px(px, w, h, x, 3, fol[4] if x < 25 else fol[3])
    put_px(px, w, h, 5, 4, fol[5])
    put_px(px, w, h, 26, 4, fol[3])

    # Broad pale-green concave inner wall of upper pod half (y=3..5)
    for x in range(9, 23):
        put_px(px, w, h, x, 3, midori[6] if x < 17 else midori[5])
    for x in range(6, 26):
        put_px(px, w, h, x, 4, midori[6] if x < 13 else (midori[5] if x < 21 else midori[4]))
    for x in range(5, 27):
        put_px(px, w, h, x, 5, midori[4] if x < 18 else midori[3])
    # Hinge crease shadow between the two opened broad pod halves
    hline(px, w, h, 6, 25, 6, midori[2])

    # Broad Half 2: Lower/Front Pod Valve opened forward across the basket (y=6..10)
    # Dark moist seed-pocket cavity interior (x=6..25, y=6..9)
    for y in range(6, 10):
        for x in range(6, 26):
            put_px(px, w, h, x, y, midori[1] if y in (7, 8) else midori[2])

    # Broad green left & right outer flares and front fleshy lip of lower pod half
    for y in range(6, 9):
        put_px(px, w, h, 4, y, fol[0])
        put_px(px, w, h, 5, y, fol[5] if y < 8 else fol[4])
        put_px(px, w, h, 6, y, fol[4] if y == 9 else midori[3])
        put_px(px, w, h, 26, y, fol[3] if y < 8 else fol[2])
        put_px(px, w, h, 27, y, fol[0])
    put_px(px, w, h, 5, 9, fol[0])
    put_px(px, w, h, 6, 9, fol[4])
    put_px(px, w, h, 25, 9, fol[2])
    put_px(px, w, h, 26, 9, fol[0])

    # Fleshy green front margin of lower pod half at y=10 directly above low brown front rim (y=11)
    for x in range(6, 26):
        if x in (6, 25):
            col = fol[0]
        elif x < 15:
            col = fol[4]
        elif x < 21:
            col = fol[3]
        else:
            col = fol[2]
        put_px(px, w, h, x, 10, col)

    # Left curved pod stem/calyx (x=1..4, y=3..6)
    put_px(px, w, h, 1, 3, fol[0])
    put_px(px, w, h, 2, 3, fol[0])
    put_px(px, w, h, 1, 4, fol[4])
    put_px(px, w, h, 2, 4, fol[5])
    put_px(px, w, h, 3, 4, fol[5])
    put_px(px, w, h, 4, 4, fol[4])
    put_px(px, w, h, 2, 5, fol[0])
    put_px(px, w, h, 3, 5, fol[3])
    put_px(px, w, h, 4, 5, fol[4])
    put_px(px, w, h, 3, 6, fol[0])

    # Right pointed pod beak/tip (x=27..30, y=5..7)
    put_px(px, w, h, 27, 5, fol[4])
    put_px(px, w, h, 28, 5, fol[0])
    put_px(px, w, h, 29, 5, fol[0])
    put_px(px, w, h, 27, 6, fol[3])
    put_px(px, w, h, 28, 6, fol[3])
    put_px(px, w, h, 29, 6, fol[2])
    put_px(px, w, h, 30, 6, fol[0])
    put_px(px, w, h, 28, 7, fol[0])
    put_px(px, w, h, 29, 7, fol[0])

    # 4. Four Plump Pale Beans Exposed in a Row Above the Low Brown Front Rim (y=6..9)
    # Bean X positions: 7..10, 12..15, 17..20, 22..25 (separated by 1px dark pod pockets at x=11, 16, 21)
    bean_xs = [7, 12, 17, 22]
    for bx in bean_xs:
        # Rounded 4x4 tilted oval pale bean with top-left highlight and creamy volume shading
        bean_grid = [
            [cream[5], cream[6], cream[5], None],
            [cream[6], cream[6], midori[7], cream[4]],
            [cream[5], midori[7], cream[4], cream[3]],
            [None, cream[4], cream[3], midori[6]],
        ]
        for dy in range(4):
            for dx in range(4):
                col = bean_grid[dy][dx]
                if col is not None:
                    put_px(px, w, h, bx + dx, 6 + dy, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fan-trained-apple-tree", (48, 48), make_fan_trained_apple_tree()),
        ("fa-birdnest-fern-bowl", (32, 32), make_birdnest_fern_bowl()),
        ("fa-strawberry-rhubarb-swap-basket", (32, 16), make_bean_pod_straw_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()