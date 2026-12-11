import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgb for cols in PALETTE.values() for rgb in cols}


def col(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def put(px, w, h, x, y, rgba):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def hline(px, w, h, x1, x2, y, rgba):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(px, w, h, x, y, rgba)


def rect(px, w, h, x1, y1, x2, y2, rgba):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(px, w, h, x, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_sycamore_corner_shelf():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    def center_dx(x):
        return min(abs(x - 15), abs(x - 16))

    def shelf_bow(dx):
        if dx <= 2:
            return 2
        if dx <= 6:
            return 1
        return 0

    # 1. Ground contact shadow (opaque dark ramp pixels)
    hline(px, w, h, 4, 28, 45, col("ink", 0))
    hline(px, w, h, 6, 27, 46, col("ink", 0))
    hline(px, w, h, 11, 21, 47, col("ink", 0))

    # 2. Angled perpendicular wooden back walls meeting at center corner seam x=15..16
    for y in range(11, 44):
        for x in range(6, 26):
            if x <= 14:
                # Left wall faces down-right (away from top-left light -> shaded)
                plank = (y + (15 - x) // 2) % 4 == 0
                c_wall = col("wood", 2) if plank else col("cedar", 1)
                put(px, w, h, x, y, c_wall)
            elif x == 15:
                # Deep corner spine shadow
                put(px, w, h, x, y, col("wood", 1))
            elif x == 16:
                put(px, w, h, x, y, col("cedar", 2))
            else:
                # Right wall faces down-left (toward top-left light -> warmer/brighter)
                plank = (y + (x - 16) // 2) % 4 == 0
                c_wall = col("cedar", 2) if plank else col("cedar", 3)
                put(px, w, h, x, y, c_wall)

    # Under-shelf cavity cast shadows on the two back walls
    for y_top in (13, 23, 33):
        for dy in range(2):
            yy = y_top + dy
            for x in range(6, 26):
                if x <= 14:
                    put(px, w, h, x, yy, col("wood", 1))
                elif x == 15:
                    put(px, w, h, x, yy, col("wood", 0))
                else:
                    put(px, w, h, x, yy, col("cedar", 1) if dy == 0 else col("cedar", 2))

    # 3. Base apron and sturdy short corner feet (y=42..45)
    for x in range(6, 26):
        dx = center_dx(x)
        yf = 41 + shelf_bow(dx)
        put(px, w, h, x, yf + 2, col("cedar", 2) if x <= 15 else col("cedar", 1))
        # Carved arches on left and right, solid center corner foot x=13..18
        if dx <= 2 or dx >= 8:
            put(px, w, h, x, yf + 3, col("cedar", 0))
            if dx <= 1:
                put(px, w, h, x, yf + 2, col("cedar", 3) if x == 15 else col("cedar", 2))
        else:
            put(px, w, h, x, yf + 2, col("cedar", 0))

    # Helper to draw one triangular corner shelf at vertical anchor y_base
    def draw_triangular_shelf(y_base):
        for x in range(6, 26):
            dx = center_dx(x)
            y_back = y_base - 4 + (dx // 2)
            y_front = y_base + shelf_bow(dx)

            # Back V-seam where triangular shelf meets the two perpendicular walls
            put(px, w, h, x, y_back, col("wood", 2) if x <= 15 else col("cedar", 2))

            # Triangular horizontal top surface of the shelf
            for y in range(y_back + 1, y_front):
                if x <= 14 and y >= y_front - 2:
                    put(px, w, h, x, y, col("cedar", 5))
                elif x <= 19:
                    put(px, w, h, x, y, col("cedar", 4))
                else:
                    put(px, w, h, x, y, col("cedar", 3))

            # Front curved lip highlight & front thickness
            put(px, w, h, x, y_front, col("cedar", 5) if x <= 17 else col("cedar", 4))
            put(px, w, h, x, y_front + 1, col("cedar", 2) if x <= 15 else col("cedar", 1))

    # 4. Bottom-to-top painter's order for the 3 triangular shelves and their items

    # --- SHELF 3 (Bottom triangular shelf, y_base = 41) ---
    draw_triangular_shelf(41)

    # Shelf 3 Left Item: Painted kinari/stoneware pot (x=8..13, y=35..41)
    # Lid knob & rim
    hline(px, w, h, 10, 11, 35, col("kinari", 0))
    put(px, w, h, 10, 36, col("kinari", 5))
    put(px, w, h, 11, 36, col("kinari", 3))
    put(px, w, h, 9, 36, col("kinari", 0))
    put(px, w, h, 12, 36, col("kinari", 0))
    # Plump pot body
    for y in range(37, 41):
        put(px, w, h, 8, y, col("kinari", 0))
        put(px, w, h, 13, y, col("kinari", 0))
        put(px, w, h, 9, y, col("kinari", 5) if y <= 38 else col("kinari", 4))
        put(px, w, h, 10, y, col("kinari", 4))
        put(px, w, h, 11, y, col("kinari", 3))
        put(px, w, h, 12, y, col("kinari", 2))
    # Blue elven painted band across pot belly
    put(px, w, h, 9, 39, col("blue", 4))
    put(px, w, h, 10, 39, col("blue", 3))
    put(px, w, h, 11, 39, col("blue", 2))
    put(px, w, h, 12, 39, col("blue", 1))
    hline(px, w, h, 9, 12, 41, col("kinari", 0))

    # Shelf 3 Right Item: Stack of 2 flat books lying on right half (x=17..23, y=37..41)
    # Bottom flat book (maple binding + cream pages)
    hline(px, w, h, 17, 23, 41, col("maple", 0))
    put(px, w, h, 17, 40, col("maple", 0))
    put(px, w, h, 23, 40, col("maple", 0))
    hline(px, w, h, 18, 21, 40, col("cream", 5))
    put(px, w, h, 22, 40, col("maple", 3))
    hline(px, w, h, 17, 23, 39, col("maple", 3))
    # Top flat book (green cover visible in 3/4 view + cream fore-edge)
    hline(px, w, h, 18, 22, 37, col("green", 0))
    put(px, w, h, 17, 38, col("green", 0))
    put(px, w, h, 23, 38, col("green", 0))
    hline(px, w, h, 18, 21, 38, col("green", 4))
    put(px, w, h, 22, 38, col("green", 3))
    hline(px, w, h, 18, 21, 39, col("cream", 5))
    put(px, w, h, 17, 39, col("green", 0))
    put(px, w, h, 22, 39, col("green", 2))
    put(px, w, h, 23, 39, col("green", 0))

    # --- SHELF 2 (Middle triangular shelf, y_base = 31) ---
    draw_triangular_shelf(31)

    # Shelf 2 Left Item: Cluster of 3 small books (x=7..13, y=24..31)
    # Book 1: Emerald tome (x=7..8, y=24..30)
    rect(px, w, h, 7, 24, 8, 30, col("green", 0))
    put(px, w, h, 7, 25, col("cream", 5))
    put(px, w, h, 8, 25, col("green", 4))
    for y in range(26, 30):
        put(px, w, h, 7, y, col("green", 4) if y != 27 else col("yellow", 4))
        put(px, w, h, 8, y, col("green", 2))
    # Book 2: Warm amber tome (x=9..10, y=25..31)
    rect(px, w, h, 9, 25, 10, 31, col("orange", 0))
    put(px, w, h, 9, 26, col("cream", 5))
    put(px, w, h, 10, 26, col("orange", 4))
    for y in range(27, 31):
        put(px, w, h, 9, y, col("orange", 4))
        put(px, w, h, 10, y, col("orange", 2))
    # Book 3: Leaning navy book (x=11..13, y=25..31)
    put(px, w, h, 11, 25, col("navy", 0))
    put(px, w, h, 12, 25, col("navy", 0))
    put(px, w, h, 11, 26, col("cream", 5))
    put(px, w, h, 12, 26, col("navy", 4))
    for y in range(27, 31):
        dx_lean = 1 if y >= 29 else 0
        put(px, w, h, 11 + dx_lean, y, col("navy", 4))
        put(px, w, h, 12 + dx_lean, y, col("navy", 2))
        put(px, w, h, 13, y, col("navy", 0))
    hline(px, w, h, 11, 13, 31, col("navy", 0))

    # Shelf 2 Right Item: Small terracotta pot with moss tuft (x=18..23, y=25..31)
    # Moss / plant top
    put(px, w, h, 20, 25, col("foliage", 0))
    put(px, w, h, 21, 25, col("foliage", 0))
    put(px, w, h, 19, 26, col("foliage", 0))
    put(px, w, h, 20, 26, col("foliage", 5))
    put(px, w, h, 21, 26, col("foliage", 4))
    put(px, w, h, 22, 26, col("foliage", 0))
    # Terracotta rim & body
    hline(px, w, h, 18, 23, 27, col("brick", 0))
    put(px, w, h, 19, 27, col("brick", 6))
    put(px, w, h, 20, 27, col("brick", 5))
    put(px, w, h, 21, 27, col("brick", 4))
    put(px, w, h, 22, 27, col("brick", 3))
    for y in range(28, 31):
        put(px, w, h, 18, y, col("brick", 0))
        put(px, w, h, 19, y, col("brick", 5) if y == 28 else col("brick", 4))
        put(px, w, h, 20, y, col("brick", 4))
        put(px, w, h, 21, y, col("brick", 3))
        put(px, w, h, 22, y, col("brick", 2))
        put(px, w, h, 23, y, col("brick", 0))
    hline(px, w, h, 19, 22, 31, col("brick", 0))

    # --- SHELF 1 (Top interior triangular shelf, y_base = 21) ---
    draw_triangular_shelf(21)

    # Shelf 1 Left Item: Glazed teal herb pot with sprout (x=8..12, y=14..21)
    # Tiny green sprout leaves
    put(px, w, h, 9, 14, col("foliage", 0))
    put(px, w, h, 11, 14, col("foliage", 0))
    put(px, w, h, 9, 15, col("foliage", 5))
    put(px, w, h, 10, 15, col("foliage", 4))
    put(px, w, h, 11, 15, col("foliage", 3))
    put(px, w, h, 8, 15, col("foliage", 0))
    put(px, w, h, 12, 15, col("foliage", 0))
    # Teal pot rim & belly
    hline(px, w, h, 8, 12, 16, col("teal", 0))
    put(px, w, h, 9, 16, col("teal", 5))
    put(px, w, h, 10, 16, col("teal", 4))
    put(px, w, h, 11, 16, col("teal", 3))
    for y in range(17, 21):
        put(px, w, h, 8, y, col("teal", 0))
        put(px, w, h, 9, y, col("teal", 5) if y <= 18 else col("teal", 4))
        put(px, w, h, 10, y, col("teal", 3))
        put(px, w, h, 11, y, col("teal", 2))
        put(px, w, h, 12, y, col("teal", 0))
    hline(px, w, h, 9, 11, 21, col("teal", 0))

    # Shelf 1 Right Item: Two small upright books (x=19..24, y=15..21)
    # Maple-red book (x=19..21, y=15..21)
    rect(px, w, h, 19, 15, 21, 21, col("maple", 0))
    put(px, w, h, 20, 15, col("cream", 5))
    for y in range(16, 21):
        put(px, w, h, 19, y, col("maple", 0))
        put(px, w, h, 20, y, col("maple", 4) if y != 18 else col("yellow", 4))
        put(px, w, h, 21, y, col("maple", 2))
    # Royal-blue book (x=22..24, y=16..21)
    rect(px, w, h, 22, 16, 24, 21, col("blue", 0))
    put(px, w, h, 23, 16, col("cream", 5))
    for y in range(17, 21):
        put(px, w, h, 22, y, col("blue", 4))
        put(px, w, h, 23, y, col("blue", 3))
        put(px, w, h, 24, y, col("blue", 0))

    # 5. Vertical Front Corner Stiles / Posts (x=4..5 left, x=26..27 right, y=11..45)
    for y in range(11, 45):
        # Left post (lit by top-left light)
        put(px, w, h, 4, y, col("cedar", 0))
        notch = y in (21, 31, 41)
        c_left = col("cedar", 3) if notch else (col("cedar", 5) if y < 28 else col("cedar", 4))
        put(px, w, h, 5, y, c_left)

        # Right post (shaded side)
        c_right = col("cedar", 1) if notch else (col("cedar", 3) if y < 28 else col("cedar", 2))
        put(px, w, h, 26, y, c_right)
        put(px, w, h, 27, y, col("cedar", 0))

    # Post foot bottoms
    hline(px, w, h, 4, 6, 45, col("cedar", 0))
    hline(px, w, h, 25, 27, 45, col("cedar", 0))

    # 6. Top 3/4 Triangular Corner Deck & Carved Row of Flat Sycamore Seed Wings (y=2..14, x=3..28)
    def top_bow(dx):
        if dx <= 2:
            return 3
        if dx <= 6:
            return 2
        if dx <= 9:
            return 1
        return 0

    for x in range(3, 29):
        dx = center_dx(x)
        y_back = 2 + (dx + 1) // 2
        y_rim = 9 + top_bow(dx)

        # Outer left & right cornice overhang outline
        if x in (3, 28):
            for y in range(y_back, y_rim + 3):
                put(px, w, h, x, y, col("cedar", 0))
            continue

        # Back corner 90-degree edges & raised wooden molding
        put(px, w, h, x, y_back, col("cedar", 0))
        put(px, w, h, x, y_back + 1, col("cedar", 6) if x <= 15 else col("cedar", 4))

        # Flat triangular top wooden surface
        for y in range(y_back + 2, y_rim):
            grain = (x + y * 2) % 7 == 0
            if x <= 13:
                put(px, w, h, x, y, col("cedar", 4) if grain else col("cedar", 5))
            elif x <= 20:
                put(px, w, h, x, y, col("cedar", 3) if grain else col("cedar", 4))
            else:
                put(px, w, h, x, y, col("cedar", 3))

        # Front cornice recess & bottom molding lip (carved seed-wing channel)
        put(px, w, h, x, y_rim, col("cedar", 3) if x <= 15 else col("cedar", 2))
        put(px, w, h, x, y_rim + 1, col("cedar", 2) if x <= 15 else col("cedar", 1))
        put(px, w, h, x, y_rim + 2, col("cedar", 0))

    # Subtle inlaid flat double-seed relief on upper triangular top plane (x=12..19, y=5..7)
    hline(px, w, h, 12, 19, 7, col("cedar", 3))
    put(px, w, h, 12, 6, col("cedar", 6))
    put(px, w, h, 13, 6, col("cedar", 6))
    put(px, w, h, 14, 6, col("cream", 4))
    put(px, w, h, 15, 6, col("cream", 5))
    put(px, w, h, 16, 6, col("cream", 4))
    put(px, w, h, 17, 6, col("cream", 4))
    put(px, w, h, 18, 6, col("cedar", 6))
    put(px, w, h, 19, 6, col("cedar", 5))

    # Carved row of 4 sycamore seed wings (two paired V-samaras) lying flat along the top edge
    # Left pair (x=5..14): left wing blade (5..7), twin seed bulges (8..11), inner wing blade (12..14)
    for x, y in ((5, 9), (6, 9), (7, 9)):
        put(px, w, h, x, y, col("cream", 5))
    for x, y in ((5, 10), (6, 10), (7, 10)):
        put(px, w, h, x, y, col("cedar", 6))
    # Left twin rounded seed bulges
    put(px, w, h, 8, 10, col("cream", 6))
    put(px, w, h, 9, 10, col("cream", 5))
    put(px, w, h, 8, 11, col("cedar", 5))
    put(px, w, h, 9, 11, col("cedar", 2))  # cleft between paired seeds
    put(px, w, h, 10, 10, col("cream", 6))
    put(px, w, h, 11, 10, col("cream", 5))
    put(px, w, h, 10, 11, col("cedar", 5))
    put(px, w, h, 11, 11, col("cedar", 5))
    # Inner-left flat wing blade
    for x, y in ((12, 11), (13, 11), (14, 11)):
        put(px, w, h, x, y, col("cream", 5) if x < 14 else col("cedar", 6))
    for x, y in ((12, 12), (13, 12), (14, 12)):
        put(px, w, h, x, y, col("cedar", 5))

    # Center carved knot between the flat seed-wing pairs (x=15..16)
    put(px, w, h, 15, 11, col("cedar", 2))
    put(px, w, h, 16, 11, col("cedar", 2))
    put(px, w, h, 15, 12, col("cedar", 6))
    put(px, w, h, 16, 12, col("cedar", 5))
    put(px, w, h, 15, 13, col("cedar", 3))
    put(px, w, h, 16, 13, col("cedar", 2))

    # Right pair (x=17..26): inner wing blade (17..19), twin seed bulges (20..23), outer wing blade (24..26)
    for x, y in ((17, 11), (18, 11), (19, 11)):
        put(px, w, h, x, y, col("cedar", 6) if x == 17 else col("cream", 4))
    for x, y in ((17, 12), (18, 12), (19, 12)):
        put(px, w, h, x, y, col("cedar", 4))
    # Right twin rounded seed bulges
    put(px, w, h, 20, 10, col("cream", 5))
    put(px, w, h, 21, 10, col("cream", 4))
    put(px, w, h, 20, 11, col("cedar", 4))
    put(px, w, h, 21, 11, col("cedar", 4))
    put(px, w, h, 22, 11, col("cedar", 2))  # cleft between paired seeds
    put(px, w, h, 22, 10, col("cream", 5))
    put(px, w, h, 23, 10, col("cream", 4))
    put(px, w, h, 23, 11, col("cedar", 4))
    # Outer-right flat wing blade
    for x, y in ((24, 9), (25, 9), (26, 9)):
        put(px, w, h, x, y, col("cream", 4) if x < 26 else col("cedar", 6))
    for x, y in ((24, 10), (25, 10), (26, 10)):
        put(px, w, h, x, y, col("cedar", 4))

    return img


def draw_lily_cup_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque ground contact shadow under the round leaf base
    for y in range(25, 31):
        for x in range(5, 28):
            nx = (x - 16.0) / 10.8
            ny = (y - 26.8) / 3.4
            if nx * nx + ny * ny <= 1.0:
                put(px, w, h, x, y, col("ink", 0))

    # 2. Round lily-leaf pedestal base lying flat on the ground (x=5..26, y=21..29)
    leaf_top = set()
    for y in range(21, 29):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 24.6) / 3.45
            if nx * nx + ny * ny <= 1.0:
                # Small botanical lily-pad V-notch on the front-right edge
                if x >= 23 and abs((y - 25.6) - 0.25 * (x - 22)) < 0.95:
                    continue
                leaf_top.add((x, y))

    # Add 1px vertical front thickness to give the leaf base solid furniture weight
    leaf_all = set(leaf_top)
    for x, y in list(leaf_top):
        leaf_all.add((x, y + 1))

    for x, y in sorted(leaf_all, key=lambda p: (p[1], p[0])):
        is_outline = any(
            (x + dx, y + dy) not in leaf_all
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(px, w, h, x, y, col("foliage", 0))
        elif (x, y) not in leaf_top or (x, y + 1) not in leaf_top:
            # Thick front rim above bottom outline
            put(px, w, h, x, y, col("foliage", 2) if x <= 14 else col("foliage", 1))
        else:
            # Top 3/4 surface of the round leaf base
            if 11 <= x <= 20 and y <= 25:
                put(px, w, h, x, y, col("foliage", 2) if x >= 16 else col("foliage", 3))
            elif x <= 13 and y <= 25:
                put(px, w, h, x, y, col("foliage", 5))
            elif x <= 18:
                put(px, w, h, x, y, col("foliage", 4))
            else:
                put(px, w, h, x, y, col("foliage", 3))

    # Highlight glints & subtle radiating leaf veins on the round leaf base
    for x, y in ((7, 24), (8, 23), (9, 23)):
        if (x, y) in leaf_top:
            put(px, w, h, x, y, col("foliage", 6))
    for x, y in ((9, 25), (10, 25), (12, 26), (11, 27)):
        if (x, y) in leaf_top:
            put(px, w, h, x, y, col("foliage", 5))
    for x, y in ((19, 26), (20, 27), (21, 24), (22, 24)):
        if (x, y) in leaf_top:
            put(px, w, h, x, y, col("foliage", 4))

    # 3. Single thick green cylindrical stem rising from the center of the leaf base (no legs)
    for y in range(18, 26):
        x1, x2 = (11, 20) if y == 24 else (12, 19)
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                put(px, w, h, x, y, col("foliage", 0))
            else:
                # Cylindrical stem shading lit from top-left, shaded beneath cup overhang
                if y <= 19:
                    c_stem = col("foliage", 2) if x <= 15 else col("foliage", 1)
                elif x == x1 + 1:
                    c_stem = col("foliage", 3)
                elif x in (14, 15):
                    c_stem = col("foliage", 6) if (x == 14 and y in (21, 22)) else col("foliage", 5)
                elif x == 16:
                    c_stem = col("foliage", 4)
                elif x == 17:
                    c_stem = col("foliage", 3)
                else:
                    c_stem = col("foliage", 1)
                put(px, w, h, x, y, c_stem)

    # Root collar crease where single stem joins the round leaf pad
    hline(px, w, h, 13, 18, 26, col("foliage", 1))
    put(px, w, h, 14, 26, col("foliage", 2))

    # 4. Big white lily flower cup seat facing up (x=2..29, y=2..17)
    cup_rows = {
        2: [(15, 16)],
        3: [(6, 7), (13, 18), (24, 25)],
        4: [(5, 9), (11, 20), (22, 26)],
        5: [(4, 27)],
        6: [(3, 28)],
        7: [(2, 29)],
        8: [(3, 28)],
        9: [(3, 28)],
        10: [(4, 27)],
        11: [(4, 27)],
        12: [(5, 26)],
        13: [(6, 25)],
        14: [(7, 24)],
        15: [(8, 23)],
        16: [(9, 22)],
        17: [(11, 20)],
    }

    cup_mask = set()
    for y, spans in cup_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                cup_mask.add((x, y))

    # Front rim curve separating concave seat interior (above) from convex petal exterior (below)
    def front_rim_y(x):
        if x <= 4 or x >= 27:
            return 8
        if x in (5, 6, 25, 26):
            return 9
        if x in (7, 8, 9, 22, 23, 24):
            return 10
        if x in (14, 15, 16, 17):
            return 12
        return 11

    for x, y in sorted(cup_mask, key=lambda p: (p[1], p[0])):
        is_outline = any(
            (x + dx, y + dy) not in cup_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(px, w, h, x, y, col("white", 0))
            continue

        yr = front_rim_y(x)

        if y < yr:
            # Concave upward-facing lily cup interior:
            # Left inner wall faces away from top-left light (softly shaded),
            # right/back-right inner bowl faces directly toward top-left light (luminous).
            if x <= 7:
                c_in = col("white", 2)
            elif x <= 10:
                c_in = col("white", 3)
            elif x <= 14:
                c_in = col("white", 4) if y >= 6 else col("white", 5)
            elif x <= 18:
                c_in = col("white", 5)
            elif x <= 24:
                c_in = col("white", 6)
            else:
                c_in = col("white", 5)
            put(px, w, h, x, y, c_in)
        elif y == yr:
            # Upturned petal lip catching top-left light
            put(px, w, h, x, y, col("white", 6) if x <= 21 else col("white", 5))
        else:
            # Convex outer lily petals curving down to the stem
            if (x == 10 and 12 <= y <= 14) or (x == 11 and 15 <= y <= 16):
                # Left petal overlap seam
                put(px, w, h, x, y, col("white", 2))
            elif (x == 21 and 12 <= y <= 14) or (x == 20 and 15 <= y <= 16):
                # Right petal overlap seam
                put(px, w, h, x, y, col("white", 1))
            elif x < 10:
                # Left outer petal (lit from top-left)
                put(px, w, h, x, y, col("white", 6) if (x <= 7 and y <= 12) else col("white", 5))
            elif x <= 20:
                # Broad front-center lily petal with subtle central midrib highlight
                if x in (13, 14) and y <= 15:
                    put(px, w, h, x, y, col("white", 6))
                elif x <= 15:
                    put(px, w, h, x, y, col("white", 5) if y <= 15 else col("white", 4))
                elif x <= 17:
                    put(px, w, h, x, y, col("white", 4) if y <= 15 else col("white", 3))
                else:
                    put(px, w, h, x, y, col("white", 3) if y <= 14 else col("white", 2))
            else:
                # Right outer petal (shaded side)
                if y <= 11 and x <= 23:
                    put(px, w, h, x, y, col("white", 3))
                elif x >= 24 or y >= 14:
                    put(px, w, h, x, y, col("white", 1))
                else:
                    put(px, w, h, x, y, col("white", 2))

    # Crisp petal tip highlights & inner petal overlap creases inside the lily cup
    for x, y in ((6, 4), (7, 4), (15, 3), (16, 3), (24, 4), (3, 7)):
        if (x, y) in cup_mask:
            put(px, w, h, x, y, col("white", 6))
    for x, y in ((10, 5), (11, 6), (12, 7)):
        put(px, w, h, x, y, col("white", 2))
    for x, y in ((21, 5), (20, 6), (19, 7)):
        put(px, w, h, x, y, col("white", 3))

    # Outward-curled front-center petal tip accent
    put(px, w, h, 15, 13, col("white", 6))
    put(px, w, h, 16, 13, col("white", 5))
    put(px, w, h, 15, 14, col("white", 3))
    put(px, w, h, 16, 14, col("white", 3))

    # Subtle flat golden-ivory lily throat & stamen pollen dots inside the cup center
    for x in range(13, 19):
        put(px, w, h, x, 8, col("cream", 5) if x >= 16 else col("cream", 4))
    for x in range(14, 18):
        put(px, w, h, x, 9, col("cream", 4))
    put(px, w, h, 15, 9, col("moss", 5))
    put(px, w, h, 16, 9, col("moss", 4))
    # Tiny golden pollen dots (flat inside the seat throat)
    put(px, w, h, 14, 8, col("yellow", 4))
    put(px, w, h, 16, 7, col("yellow", 4))
    put(px, w, h, 17, 8, col("yellow", 4))
    put(px, w, h, 15, 8, col("cream", 3))

    # 5. Small upward-hugging green calyx clasps cradling the base of the white lily cup
    # Left upward clasp
    put(px, w, h, 10, 17, col("foliage", 0))
    put(px, w, h, 11, 16, col("foliage", 0))
    put(px, w, h, 11, 17, col("foliage", 5))
    put(px, w, h, 11, 18, col("foliage", 0))
    put(px, w, h, 12, 17, col("foliage", 4))
    put(px, w, h, 12, 18, col("foliage", 3))
    # Center upward clasp
    put(px, w, h, 15, 16, col("foliage", 4))
    put(px, w, h, 16, 16, col("foliage", 2))
    put(px, w, h, 14, 17, col("foliage", 4))
    put(px, w, h, 15, 17, col("foliage", 5))
    put(px, w, h, 16, 17, col("foliage", 3))
    put(px, w, h, 17, 17, col("foliage", 2))
    hline(px, w, h, 13, 18, 18, col("foliage", 3))
    put(px, w, h, 17, 18, col("foliage", 2))
    put(px, w, h, 18, 18, col("foliage", 1))
    # Right upward clasp
    put(px, w, h, 19, 17, col("foliage", 2))
    put(px, w, h, 19, 18, col("foliage", 1))
    put(px, w, h, 20, 16, col("foliage", 0))
    put(px, w, h, 20, 17, col("foliage", 2))
    put(px, w, h, 20, 18, col("foliage", 0))
    put(px, w, h, 21, 17, col("foliage", 0))

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-sycamore-corner-shelf", (32, 48), draw_sycamore_corner_shelf()),
        ("fa-elven-lily-cup-stool", (32, 32), draw_lily_cup_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()