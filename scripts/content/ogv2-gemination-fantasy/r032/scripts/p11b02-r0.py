import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(px, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 16:
        px[x, y] = col


def draw_pasta_nests() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    yel = PAL["yellow"]

    # Contact shadow below board (shifted slightly bottom-right for top-left light)
    for x in range(3, 30):
        put(px, x, 15, wood[0] if x in (3, 29) else dwood[0])

    # Wooden board in 3/4 top-down perspective (top plane y=2..12, front face y=13..14)
    board_top_coords = set()
    for x in range(3, 29):
        put(px, x, 1, wood[0])

    for y in range(2, 13):
        x_left = 2 if y <= 4 else 1
        x_right = 29 if y <= 4 else 30
        put(px, x_left, y, wood[0])
        put(px, x_right, y, wood[0])
        for x in range(x_left + 1, x_right):
            board_top_coords.add((x, y))
            # Base walnut wood shading (lighter top-left, warmer dark bottom-right)
            if x + y < 15:
                c = wood[3]
            elif x + y < 28:
                c = wood[3] if (y % 4 != 1) else wood[2]
            else:
                c = wood[2]
            put(px, x, y, c)

    # Top-left bevel highlight & subtle horizontal wood plank grain
    for x in range(3, 16):
        put(px, x, 2, wood[5] if x < 9 else wood[4])
    for y in (3, 4):
        put(px, 3, y, wood[4])
    for x in range(2, 29):
        if (x, 5) in board_top_coords:
            put(px, x, 5, wood[2] if x % 7 != 0 else wood[1])
        if (x, 9) in board_top_coords:
            put(px, x, 9, wood[2] if (x + 3) % 8 != 0 else wood[1])
    for gx, gy in [(5, 6), (6, 6), (7, 6), (14, 3), (15, 3), (19, 10), (20, 10), (11, 11), (12, 11)]:
        if (gx, gy) in board_top_coords:
            put(px, gx, gy, wood[4])

    # Front thickness face of the wooden board (y=13..14)
    put(px, 1, 13, wood[0])
    put(px, 30, 13, wood[0])
    for x in range(2, 30):
        if x < 10:
            fg = wood[3] if x % 4 != 0 else wood[4]
        elif x < 21:
            fg = wood[2] if x % 5 != 0 else wood[3]
        else:
            fg = wood[1] if x % 4 != 0 else wood[2]
        put(px, x, 13, fg)
        put(px, x, 14, wood[0])

    # Five loose round tangles of thin curly yellow noodles, unevenly placed, NO dark centers.
    # Interior pixels strictly use yel[2..5] (wavy overlapping bright & golden strands).
    nests = [
        # Nest 1: upper-left (8x5) at (2, 1)
        (
            2,
            1,
            [
                "..11.1..",
                ".154251.",
                "14254340",
                ".0342320",
                "..00.00.",
            ],
        ),
        # Nest 2: front-left (8x6) at (4, 7)
        (
            4,
            7,
            [
                ".11.11..",
                "1542451.",
                "13543240",
                "14254320",
                ".034230.",
                "..00.0..",
            ],
        ),
        # Nest 3: mid-center (8x6) at (12, 3)
        (
            12,
            3,
            [
                "..111.1.",
                ".1453241",
                "15245340",
                "13534520",
                ".0242320",
                "..000.0.",
            ],
        ),
        # Nest 4: back-right (8x6) at (21, 0), cresting slightly above board back edge
        (
            21,
            0,
            [
                ".1.111..",
                "1543541.",
                "12543530",
                ".1435240",
                ".0324230",
                "..00.0..",
            ],
        ),
        # Nest 5: front-right (8x5) at (22, 7)
        (
            22,
            7,
            [
                ".11..11.",
                "14534520",
                "15345340",
                ".0242320",
                "..000.0.",
            ],
        ),
    ]

    # First pass: soft cast shadows onto the wooden board to the bottom-right of each nest
    for ox, oy, rows in nests:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    sx, sy = ox + dx + 1, oy + dy + 1
                    if (sx, sy) in board_top_coords:
                        put(px, sx, sy, wood[1])

    # Second pass: draw the curly noodle strands
    for ox, oy, rows in nests:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put(px, ox + dx, oy + dy, yel[int(ch)])

    return img


def curve_offset(x: int) -> int:
    if 12 <= x <= 19:
        return 0
    if x in (10, 11, 20, 21):
        return 1
    return 2


def draw_wrapped_cake(
    px,
    base_y: int,
    stamp_x: int,
    fold_xs: tuple[int, ...],
    is_bottom: bool = False,
) -> None:
    wht = PAL["white"]
    red = PAL["red"]

    # Fill upper overlap buffer so curved upper seams never expose background
    for x in range(9, 23):
        yb = base_y - curve_offset(x)
        put(px, x, yb - 3, wht[5] if x < 16 else wht[3])

    # Curved 2px paper front face + 1px bottom outline/crease across x=8..23
    for x in range(8, 24):
        c = curve_offset(x)
        yb = base_y - c
        y_mid = yb - 1
        y_hi = yb - 2

        if x < 10:
            c_hi, c_mid = wht[5], wht[4]
        elif x < 15:
            c_hi, c_mid = wht[6], wht[5]
        elif x < 19:
            c_hi, c_mid = wht[5], wht[4]
        elif x < 22:
            c_hi, c_mid = wht[4], wht[3]
        else:
            c_hi, c_mid = wht[3], wht[2]

        if x in fold_xs:
            c_mid = wht[3] if x < 17 else wht[2]

        put(px, x, y_hi, c_hi)
        put(px, x, y_mid, c_mid)

        if is_bottom or x in (8, 23) or x >= 15:
            put(px, x, yb, wht[0])
        else:
            put(px, x, yb, wht[1])

    # Scalloped rounded outer rims at x=7 and x=24 (2px high bulge per disc)
    for dy in (4, 3):
        put(px, 7, base_y - dy, wht[0])
        put(px, 24, base_y - dy, wht[0])

    # Red vermilion stamp on the white paper wrapper (2x2)
    sy_hi = base_y - 2
    sy_mid = base_y - 1
    put(px, stamp_x, sy_hi, red[4])
    put(px, stamp_x + 1, sy_hi, red[3])
    put(px, stamp_x, sy_mid, red[3])
    put(px, stamp_x + 1, sy_mid, red[2])


def draw_block_tea_cakes() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    straw = PAL["straw"]
    moss = PAL["moss"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cha = PAL["cha"]

    # Soft opaque contact shadow under the bamboo mat (y=15)
    for x in range(3, 30):
        put(px, x, 15, straw[0] if x in (3, 29) else dwood[0])

    # Bamboo mat in 3/4 perspective: 4 horizontal 2px split-bamboo slats (y=6..13)
    # Back outline at y=5, front outline at y=14, scalloped stick ends & vertical twine bindings
    for x in range(3, 29):
        put(px, x, 5, straw[0])

    slats = [
        (6, 7, 2, 29, 3, 28, 6),
        (8, 9, 1, 30, 2, 29, 25),
        (10, 11, 1, 30, 2, 29, 5),
        (12, 13, 1, 30, 1, 30, 26),
    ]
    for y_top, y_bot, xl1, xr1, xl2, xr2, node_x in slats:
        put(px, xl1, y_top, straw[0])
        put(px, xr1, y_top, straw[0])
        for x in range(xl1 + 1, xr1):
            if x < 8:
                c_top = straw[5] if y_top in (6, 8) and x < 6 else straw[4]
            elif x < 22:
                c_top = straw[4]
            else:
                c_top = moss[4] if (y_top == 8 and x in (25, 26)) else straw[3]
            if x == node_x:
                c_top = straw[2]
            elif x == node_x + 1 and x < xr1 - 1:
                c_top = straw[5] if x < 16 else straw[4]
            put(px, x, y_top, c_top)

        put(px, xl2, y_bot, straw[0])
        put(px, xr2, y_bot, straw[0])
        for x in range(xl2 + 1, xr2):
            c_bot = straw[2] if x < 16 else straw[1]
            if x == node_x:
                c_bot = straw[1]
            put(px, x, y_bot, c_bot)

        # Vertical woven binding cords at x=4 and x=27
        put(px, 4, y_top, cream[4])
        put(px, 4, y_bot, wood[2])
        put(px, 27, y_top, cream[3])
        put(px, 27, y_bot, straw[0])

    # Bottom front outline of bamboo mat (y=14)
    for x in range(2, 30):
        put(px, x, 14, straw[0])

    # Cast shadow from the 4-cake stack onto the right side of the bamboo mat
    for y in range(8, 14):
        max_sx = 26 if y >= 10 else 25
        for x in range(23, max_sx + 1):
            put(px, x, y, straw[1] if y % 2 == 0 else straw[0])

    # Draw bottom 3 white-paper-wrapped round tea cakes (each with its own red stamp)
    draw_wrapped_cake(px, base_y=14, stamp_x=16, fold_xs=(11, 20), is_bottom=True)
    draw_wrapped_cake(px, base_y=11, stamp_x=13, fold_xs=(10, 18), is_bottom=False)
    draw_wrapped_cake(px, base_y=8, stamp_x=17, fold_xs=(12, 21), is_bottom=False)

    # Draw top cake (#4): unwrapped, showing dark compressed tea leaves
    # Top outline & elliptical top plane
    for x in range(11, 21):
        put(px, x, 0, dwood[0])
    for x in (8, 9, 10, 21, 22, 23):
        put(px, x, 1, dwood[0])
    put(px, 7, 2, dwood[0])
    put(px, 24, 2, dwood[0])

    # Front vertical thickness & bottom outline of top unwrapped tea cake
    for x in range(8, 24):
        c = curve_offset(x)
        yb = 5 - c
        put(px, x, yb, dwood[0])
        if c <= 1:
            yf = yb - 1
            if x < 13:
                fc = cha[2] if x % 2 == 0 else dwood[3]
            elif x < 18:
                fc = dwood[2] if x != 15 else dwood[3]
            else:
                fc = dwood[1]
            put(px, x, yf, fc)

    # Rich textured compressed dark tea leaves across the visible top plane
    leaf_rows = {
        1: (11, 20, [dwood[4], moss[1], moss[2], dwood[3], moss[0], dwood[2], moss[1], dwood[3], dwood[2], dwood[1]]),
        2: (
            8,
            23,
            [
                dwood[3],
                dwood[4],
                moss[1],
                moss[2],
                dwood[3],
                moss[0],
                dwood[3],
                dwood[1],  # central pressed dimple (x=15)
                dwood[1],  # central pressed dimple (x=16)
                dwood[3],
                moss[1],
                dwood[2],
                moss[0],
                dwood[2],
                dwood[1],
                dwood[1],
            ],
        ),
        3: (12, 19, [dwood[4], moss[1], dwood[3], dwood[2], dwood[4], moss[0], dwood[2], dwood[1]]),
    }
    for y, (x0, x1, cols) in leaf_rows.items():
        for i, x in enumerate(range(x0, x1 + 1)):
            put(px, x, y, cols[i])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-pasta-nests": draw_pasta_nests(),
        "fa-market-block-tea-cakes": draw_block_tea_cakes(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 16))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()