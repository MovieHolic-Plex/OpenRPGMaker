import math
import os
from pathlib import Path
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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def stamp_pixels(px, rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]]) -> None:
    for y, entries in rows.items():
        for x, col in entries:
            put(px, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_glass_stopper_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    straw = PAL["straw"]
    glass = PAL["glass"]
    cw = PAL["coolwhite"]
    white = PAL["white"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the woven basket
    for y in range(26, 31):
        for x in range(4, 28):
            d_outer = ((x - 16.0) / 11.2) ** 2 + ((y - 28.3) / 2.2) ** 2
            d_inner = ((x - 16.3) / 8.5) ** 2 + ((y - 28.4) / 1.4) ** 2
            if d_inner <= 1.0:
                put(px, x, y, ink[0])
            elif d_outer <= 1.0:
                put(px, x, y, pave[0])

    # 2. Basket back rim and dark interior cavity (3/4 top-down oval mouth)
    for y in range(9, 20):
        for x in range(3, 29):
            d_out = ((x - 15.5) / 12.6) ** 2 + ((y - 14.5) / 4.8) ** 2
            d_in = ((x - 15.5) / 10.8) ** 2 + ((y - 15.0) / 3.6) ** 2
            if d_out <= 1.0:
                if y <= 15 and d_in > 1.0:
                    # Back braided straw rim
                    d_edge = ((x - 15.5) / 11.7) ** 2 + ((y - 14.5) / 4.0) ** 2
                    if d_edge > 1.08 or y == 9:
                        put(px, x, y, straw[0])
                    else:
                        twist = (x + y) % 3 == 0
                        if x < 13:
                            put(px, x, y, straw[3] if twist else straw[4])
                        elif x < 20:
                            put(px, x, y, straw[2] if twist else straw[3])
                        else:
                            put(px, x, y, straw[1] if twist else straw[2])
                else:
                    # Deep woven basket interior floor/shadow
                    if x < 9 and y < 16:
                        put(px, x, y, straw[1])
                    else:
                        put(px, x, y, straw[0])

    # Woven side ear-handles on left and right of basket
    left_handle = {
        13: [(2, straw[0]), (3, straw[0])],
        14: [(1, straw[0]), (2, straw[5]), (3, straw[4])],
        15: [(1, straw[0]), (2, straw[4]), (3, straw[1])],
        16: [(1, straw[0]), (2, straw[3]), (3, straw[1])],
        17: [(1, straw[0]), (2, straw[2]), (3, straw[2])],
        18: [(2, straw[0]), (3, straw[0])],
    }
    right_handle = {
        13: [(28, straw[0]), (29, straw[0])],
        14: [(28, straw[3]), (29, straw[2]), (30, straw[0])],
        15: [(28, straw[1]), (29, straw[2]), (30, straw[0])],
        16: [(28, straw[0]), (29, straw[1]), (30, straw[0])],
        17: [(28, straw[1]), (29, straw[1]), (30, straw[0])],
        18: [(28, straw[0]), (29, straw[0])],
    }
    stamp_pixels(px, left_handle)
    stamp_pixels(px, right_handle)

    # 3. Back-center Cork #1 peeking between tall faceted crystal stoppers
    cork_back = {
        5: [(14, cedar[0]), (15, cedar[0])],
        6: [(13, cedar[0]), (14, cedar[6]), (15, cedar[5]), (16, cedar[0])],
        7: [(13, cedar[0]), (14, cedar[5]), (15, cedar[4]), (16, cedar[1])],
        8: [(13, cedar[0]), (14, cedar[4]), (15, cedar[3]), (16, cedar[0])],
        9: [(13, cedar[0]), (14, cedar[3]), (15, cedar[1]), (16, cedar[0])],
        10: [(13, cedar[0]), (14, cedar[4]), (15, cedar[2]), (16, cedar[0])],
        11: [(14, cedar[3]), (15, cedar[2])],
    }
    stamp_pixels(px, cork_back)

    # 4. Back-left Emerald-Cut Rectangular/Octagonal Faceted Crystal Stopper
    stopper_emerald = {
        2: [(7, glass[2]), (8, glass[2]), (9, glass[2]), (10, glass[1]), (11, glass[1])],
        3: [(6, glass[2]), (7, white[6]), (8, cw[5]), (9, glass[6]), (10, glass[5]), (11, glass[4]), (12, glass[1])],
        4: [(5, glass[2]), (6, white[6]), (7, white[6]), (8, white[6]), (9, glass[6]), (10, glass[5]), (11, glass[3]), (12, glass[2]), (13, glass[0])],
        5: [(5, glass[2]), (6, cw[5]), (7, white[6]), (8, glass[6]), (9, glass[5]), (10, glass[4]), (11, glass[4]), (12, glass[2]), (13, glass[0])],
        6: [(5, glass[1]), (6, glass[6]), (7, glass[5]), (8, glass[5]), (9, cw[5]), (10, glass[4]), (11, glass[3]), (12, glass[2]), (13, glass[0])],
        7: [(5, glass[1]), (6, glass[5]), (7, glass[4]), (8, glass[4]), (9, glass[4]), (10, glass[6]), (11, glass[3]), (12, glass[1]), (13, glass[0])],
        8: [(5, glass[1]), (6, glass[4]), (7, glass[3]), (8, glass[3]), (9, glass[3]), (10, glass[4]), (11, glass[5]), (12, glass[1]), (13, glass[0])],
        9: [(6, glass[1]), (7, glass[3]), (8, glass[2]), (9, glass[2]), (10, glass[2]), (11, glass[3]), (12, glass[0])],
        10: [(7, glass[1]), (8, glass[0]), (9, glass[0]), (10, glass[0]), (11, glass[0])],
        11: [(7, glass[1]), (8, cw[5]), (9, glass[5]), (10, glass[3]), (11, glass[0])],
        12: [(7, glass[1]), (8, cw[4]), (9, cw[3]), (10, cw[2]), (11, glass[0])],
        13: [(8, cw[3]), (9, cw[2]), (10, glass[3])],
    }
    stamp_pixels(px, stopper_emerald)

    # 5. Back-right Pointed Diamond-Cut Jewel Faceted Crystal Stopper
    stopper_diamond = {
        2: [(21, glass[2])],
        3: [(20, glass[2]), (21, white[6]), (22, glass[1])],
        4: [(19, glass[2]), (20, white[6]), (21, glass[6]), (22, glass[4]), (23, glass[1])],
        5: [(18, glass[2]), (19, white[6]), (20, white[6]), (21, glass[5]), (22, glass[4]), (23, glass[3]), (24, glass[0])],
        6: [(16, glass[2]), (17, cw[5]), (18, white[6]), (19, white[6]), (20, white[6]), (21, glass[4]), (22, glass[5]), (23, glass[3]), (24, glass[2]), (25, glass[0])],
        7: [(16, glass[1]), (17, glass[6]), (18, glass[5]), (19, white[6]), (20, glass[4]), (21, glass[3]), (22, glass[3]), (23, glass[2]), (24, glass[1]), (25, glass[0])],
        8: [(17, glass[1]), (18, glass[5]), (19, glass[4]), (20, glass[4]), (21, glass[2]), (22, glass[4]), (23, glass[2]), (24, glass[0])],
        9: [(18, glass[1]), (19, glass[4]), (20, glass[3]), (21, glass[2]), (22, glass[3]), (23, glass[0])],
        10: [(19, glass[1]), (20, glass[2]), (21, glass[1]), (22, glass[0])],
        11: [(18, glass[1]), (19, cw[5]), (20, glass[5]), (21, glass[4]), (22, glass[2]), (23, glass[0])],
        12: [(19, cw[4]), (20, cw[3]), (21, cw[2]), (22, glass[1])],
        13: [(19, cw[3]), (20, cw[2]), (21, glass[3])],
    }
    stamp_pixels(px, stopper_diamond)

    # 6. Mid-left Tilted Square Prism Glass Stopper
    stopper_left_cube = {
        10: [(5, glass[2]), (6, glass[2]), (7, glass[1])],
        11: [(4, glass[2]), (5, white[6]), (6, glass[6]), (7, glass[4]), (8, glass[1])],
        12: [(4, glass[2]), (5, white[6]), (6, white[6]), (7, glass[5]), (8, glass[2]), (9, glass[0])],
        13: [(4, glass[1]), (5, glass[5]), (6, glass[4]), (7, glass[3]), (8, glass[2]), (9, glass[0])],
        14: [(5, glass[1]), (6, glass[3]), (7, glass[2]), (8, glass[0])],
        15: [(6, glass[1]), (7, cw[4]), (8, cw[2]), (9, glass[0])],
        16: [(7, cw[3]), (8, cw[2])],
    }
    stamp_pixels(px, stopper_left_cube)

    # 7. Mid-center Tilted Natural Cork #2
    cork_mid = {
        10: [(12, cedar[0]), (13, cedar[0]), (14, cedar[0])],
        11: [(11, cedar[0]), (12, cedar[6]), (13, cedar[6]), (14, cedar[5]), (15, cedar[0])],
        12: [(11, cedar[0]), (12, cedar[6]), (13, cedar[5]), (14, cedar[4]), (15, cedar[3]), (16, cedar[0])],
        13: [(11, cedar[0]), (12, cedar[4]), (13, cedar[4]), (14, cedar[1]), (15, cedar[3]), (16, cedar[0])],
        14: [(12, cedar[0]), (13, cedar[4]), (14, cedar[3]), (15, cedar[2]), (16, cedar[0])],
        15: [(13, cedar[3]), (14, cedar[2]), (15, cedar[1])],
    }
    stamp_pixels(px, cork_mid)

    # 8. Mid-right Flat Rectangular Paddle Glass Stopper
    stopper_paddle = {
        12: [(17, glass[2]), (18, glass[2]), (19, glass[1]), (20, glass[1])],
        13: [(16, glass[2]), (17, white[6]), (18, glass[6]), (19, glass[5]), (20, glass[3]), (21, glass[0])],
        14: [(16, glass[1]), (17, glass[6]), (18, white[6]), (19, glass[4]), (20, glass[2]), (21, glass[0])],
        15: [(16, glass[1]), (17, glass[4]), (18, glass[3]), (19, glass[3]), (20, glass[1]), (21, glass[0])],
        16: [(17, glass[1]), (18, cw[4]), (19, cw[2]), (20, glass[0])],
        17: [(18, cw[3]), (19, glass[3])],
    }
    stamp_pixels(px, stopper_paddle)

    # 9. Right-side Tilted Natural Cork #3
    cork_right = {
        11: [(24, cedar[0]), (25, cedar[0])],
        12: [(23, cedar[0]), (24, cedar[6]), (25, cedar[5]), (26, cedar[0])],
        13: [(22, cedar[0]), (23, cedar[5]), (24, cedar[5]), (25, cedar[4]), (26, cedar[3]), (27, cedar[0])],
        14: [(22, cedar[0]), (23, cedar[4]), (24, cedar[1]), (25, cedar[3]), (26, cedar[2]), (27, cedar[0])],
        15: [(22, cedar[0]), (23, cedar[3]), (24, cedar[3]), (25, cedar[2]), (26, cedar[1]), (27, cedar[0])],
        16: [(23, cedar[2]), (24, cedar[2]), (25, cedar[1])],
    }
    stamp_pixels(px, cork_right)

    # 10. Front Woven Straw Basket Wall and Braided Low Front Lip
    def y_front_rim(x_val: int) -> int:
        term = max(0.0, 1.0 - ((x_val - 15.5) / 12.8) ** 2)
        return int(round(14.5 + 4.5 * math.sqrt(term)))

    front_mask = [[False] * 32 for _ in range(32)]
    for y in range(14, 29):
        for x in range(3, 29):
            if y >= y_front_rim(x):
                d_bowl = ((x - 15.5) / 12.8) ** 2 + ((y - 15.5) / 12.6) ** 2
                if d_bowl <= 1.0:
                    front_mask[y][x] = True

    for y in range(14, 29):
        for x in range(3, 29):
            if not front_mask[y][x]:
                continue
            yr = y_front_rim(x)
            is_side_or_bottom_edge = (
                not front_mask[y][x - 1]
                or not front_mask[y][x + 1]
                or (y + 1 >= 32 or not front_mask[y + 1][x])
            )
            if is_side_or_bottom_edge:
                put(px, x, y, straw[0])
                continue

            # Horizontal cylinder lighting (top-left light -> right/bottom darker)
            if x < 10:
                base_idx = 4
            elif x < 17:
                base_idx = 3
            elif x < 23:
                base_idx = 2
            else:
                base_idx = 1

            if y >= 26:
                base_idx = max(1, base_idx - 1)

            if y == yr or y == yr + 1:
                # Thick braided front rim
                twist = (x + y) % 3 == 0
                rim_idx = min(5, base_idx + (0 if twist else 1))
                put(px, x, y, straw[rim_idx])
            elif y == yr + 2:
                # Crisp under-rim groove shadow
                put(px, x, y, straw[1] if x < 15 else straw[0])
            else:
                # Over-under wicker plaiting bricks
                band = (y - 17) // 2
                in_band_top = ((y - 17) % 2) == 0
                cell = (x + 2 * (band % 2)) % 4
                if cell == 0:
                    idx = max(0, base_idx - 1)
                else:
                    idx = min(5, base_idx + (1 if in_band_top else 0))
                put(px, x, y, straw[idx])

    # 11. Front Centerpiece Faceted Crystal Stopper + Collar + Tapered Frosted Plug
    # resting diagonally across the low front lip of the basket
    stopper_front_lip = {
        14: [(9, glass[2]), (10, glass[2]), (11, glass[1]), (12, glass[1])],
        15: [(8, glass[2]), (9, white[6]), (10, cw[5]), (11, glass[6]), (12, glass[5]), (13, glass[1])],
        16: [(7, glass[2]), (8, white[6]), (9, white[6]), (10, white[6]), (11, glass[6]), (12, glass[4]), (13, glass[2]), (14, glass[0])],
        17: [(7, glass[1]), (8, glass[6]), (9, white[6]), (10, glass[5]), (11, glass[4]), (12, glass[3]), (13, glass[4]), (14, glass[1]), (15, glass[1])],
        18: [(7, glass[1]), (8, glass[4]), (9, glass[4]), (10, glass[3]), (11, glass[2]), (12, glass[3]), (13, glass[2]), (14, cw[5]), (15, glass[5]), (16, glass[1]), (17, glass[1])],
        19: [(8, glass[0]), (9, glass[2]), (10, glass[2]), (11, glass[1]), (12, glass[1]), (13, glass[0]), (14, glass[5]), (15, glass[3]), (16, cw[5]), (17, cw[4]), (18, cw[4]), (19, glass[1]), (20, glass[1])],
        20: [(9, glass[0]), (10, glass[0]), (11, glass[0]), (12, glass[0]), (13, glass[0]), (14, glass[2]), (15, glass[1]), (16, cw[4]), (17, cw[3]), (18, cw[3]), (19, cw[4]), (20, cw[3]), (21, glass[0])],
        21: [(15, glass[0]), (16, glass[3]), (17, cw[2]), (18, cw[2]), (19, cw[2]), (20, glass[3]), (21, glass[0])],
        22: [(16, straw[0]), (17, glass[0]), (18, glass[0]), (19, glass[0]), (20, glass[0]), (21, straw[0])],
        23: [(17, straw[0]), (18, straw[1]), (19, straw[0]), (20, straw[0])],
    }
    stamp_pixels(px, stopper_front_lip)

    return img


def draw_acorn_cap_hopper() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    soil = PAL["soil"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    dwood = PAL["darkwood"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Cohesive 8-shade ramp for the giant nutty-oak acorn cap cupule
    acorn = [
        soil[0],   # 0: #2a1a24 darkest self-outline & deep shadow crevice
        soil[1],   # 1: #44282a dark scale crevice
        soil[2],   # 2: #604034 deep oak-cap brown
        soil[3],   # 3: #7e5c44 medium oak-cap brown
        soil[4],   # 4: #9c7a5a warm taupe-tan
        soil[5],   # 5: #b89a78 lit acorn tan
        cedar[5],  # 6: #d2ac78 bright golden-tan scale tip
        cedar[6],  # 7: #e6c898 top-left rim & scale highlight
    ]

    # 1. Soft opaque contact shadow under the legs and giant acorn-cap vat
    for y in range(26, 31):
        for x in range(3, 29):
            d_main = ((x - 16.0) / 11.8) ** 2 + ((y - 28.4) / 2.1) ** 2
            d_core = ((x - 16.2) / 8.8) ** 2 + ((y - 28.5) / 1.3) ** 2
            d_lfoot = ((x - 6.0) / 2.8) ** 2 + ((y - 28.5) / 1.3) ** 2
            d_rfoot = ((x - 25.2) / 2.8) ** 2 + ((y - 28.5) / 1.3) ** 2
            if d_core <= 1.0 or d_lfoot <= 0.8 or d_rfoot <= 0.8:
                put(px, x, y, ink[0])
            elif d_main <= 1.0 or d_lfoot <= 1.0 or d_rfoot <= 1.0:
                put(px, x, y, pave[0])

    # 2. Rear short wooden legs (3/4 depth pair peeking behind the rounded cap)
    rear_legs = {
        23: [(9, wood[0]), (10, wood[2]), (11, wood[0]), (20, wood[0]), (21, wood[1]), (22, wood[0])],
        24: [(9, wood[0]), (10, wood[3]), (11, wood[0]), (20, wood[0]), (21, wood[1]), (22, wood[0])],
        25: [(9, wood[0]), (10, wood[2]), (11, wood[0]), (20, wood[0]), (21, wood[1]), (22, wood[0])],
        26: [(9, wood[0]), (10, wood[0]), (11, wood[0]), (20, wood[0]), (21, wood[0]), (22, wood[0])],
    }
    stamp_pixels(px, rear_legs)

    # 3. Build silhouette mask for the giant acorn-cap vat + scalloped rim + central stem nub
    cx = 15.5
    cy_rim = 9.5
    mask = [[False] * 32 for _ in range(32)]

    def bowl_half_width(y_val: float) -> float:
        if y_val <= cy_rim:
            return 13.4
        t = (y_val - cy_rim) / 14.8
        if t >= 1.0:
            return 0.0
        return 13.4 * ((1.0 - (t ** 1.85)) ** 0.52)

    for y in range(3, 27):
        for x in range(2, 30):
            # Subtle periodic bract bump along the rim & side contour
            ang = math.atan2((y - cy_rim) * 2.2, x - cx)
            bump = 0.04 * math.cos(ang * 14.0)
            d_rim = ((x - cx) / 13.5) ** 2 + ((y - cy_rim) / 5.3) ** 2
            if d_rim <= 1.0 + bump:
                mask[y][x] = True
                continue

            if cy_rim < y <= 24:
                hw = bowl_half_width(y) + 0.35 * math.cos((y - cy_rim) * 1.9)
                if abs(x - cx) <= hw:
                    mask[y][x] = True

    # Iconic central woody acorn-cap stem nub (peduncle) at the bottom pole
    for x in range(14, 18):
        mask[24][x] = True
        mask[25][x] = True
    mask[26][15] = True
    mask[26][16] = True

    # 4. Render giant acorn-cap vat: outline, scaly rim, glossy deep brown dye, and scaly belly
    for y in range(3, 27):
        for x in range(2, 30):
            if not mask[y][x]:
                continue

            is_outline = (
                x == 0 or x == 31 or y == 0 or y == 31
                or not mask[y - 1][x]
                or not mask[y + 1][x]
                or not mask[y][x - 1]
                or not mask[y][x + 1]
            )
            if is_outline:
                if y <= 8 and x <= 13:
                    put(px, x, y, acorn[1])
                else:
                    put(px, x, y, acorn[0])
                continue

            # Check if inside the vat opening (inner dye cavity)
            d_cavity = ((x - cx) / 10.1) ** 2 + ((y - 9.8) / 3.2) ** 2
            if d_cavity <= 1.0:
                # Top 1px inner rim wall thickness above the dye meniscus
                d_dye = ((x - cx) / 9.9) ** 2 + ((y - 10.3) / 2.85) ** 2
                if d_dye > 1.0 and y <= 9:
                    if x < 14:
                        put(px, x, y, acorn[1])
                    elif x < 21:
                        put(px, x, y, acorn[2])
                    else:
                        put(px, x, y, acorn[3])
                    continue

                # Deep brown liquid dye filling the acorn-cap vat
                d_meniscus = ((x - cx) / 9.1) ** 2 + ((y - 10.3) / 2.3) ** 2
                d_ripple = abs(math.sqrt(((x - cx) / 5.8) ** 2 + ((y - 10.2) / 1.45) ** 2) - 1.0)

                if d_meniscus > 1.0:
                    # Dark liquid meniscus against inner vat wall
                    put(px, x, y, dwood[0] if (x < 16 or y <= 9) else fwood[0])
                elif d_ripple <= 0.22 and y <= 10 and 10 <= x <= 18:
                    # Upper-left glossy wet liquid ripple highlight
                    if x in (12, 13) and y == 9:
                        put(px, x, y, cream[5])
                    elif x <= 15:
                        put(px, x, y, cha[6])
                    else:
                        put(px, x, y, cha[5])
                elif d_ripple <= 0.22 and y >= 11 and 14 <= x <= 21:
                    # Lower-right warm liquid reflection ripple
                    put(px, x, y, cha[4] if x <= 17 else fwood[2])
                elif (x, y) == (15, 10):
                    put(px, x, y, cha[5])
                elif (x, y) == (16, 10):
                    put(px, x, y, fwood[2])
                else:
                    # Deep mahogany / espresso brown liquid dye gradient
                    if x + y * 1.4 < 23.5:
                        put(px, x, y, dwood[1])
                    elif x + y * 1.2 < 28.0:
                        put(px, x, y, fwood[0])
                    else:
                        put(px, x, y, fwood[1])
                continue

            # Central bottom woody stem nub interior
            if y >= 24 and 14 <= x <= 17:
                put(px, x, y, acorn[4] if x <= 15 else acorn[2])
                continue

            # Spherical coordinate angle across front/sides
            hw = max(1.0, bowl_half_width(max(cy_rim, float(y))))
            u = max(-1.0, min(1.0, (x - cx) / hw))
            theta = math.asin(u)
            y_rim_front_edge = cy_rim + 5.1 * math.cos(theta)

            # Thick textured scaly rolled rim around the vat mouth
            if y <= y_rim_front_edge:
                ang = math.atan2((y - cy_rim) * 2.4, x - cx)
                scale_seg = (ang / (2.0 * math.pi)) * 22.0
                in_groove = abs((scale_seg % 1.0) - 0.5) > 0.36

                # Top-left directional rim lighting
                light = -0.65 * ((x - cx) / 13.5) - 0.55 * ((y - cy_rim) / 5.3)
                if y >= cy_rim + 2.0 and x < 17:
                    # Top plane of front-left rolled lip catches strong overhead light
                    light += 0.35

                if light > 0.35:
                    base = 6
                elif light > 0.05:
                    base = 5
                elif light > -0.25:
                    base = 4
                else:
                    base = 3

                idx = max(1, base - 2) if in_groove else min(7, base + (1 if ((x + y) % 2 == 0 and base >= 5) else 0))
                put(px, x, y, acorn[idx])
                continue

            # Curved exterior bowl covered in overlapping diamond acorn-cap scales
            t_lat = (y - cy_rim) / 14.8
            lat_curve = cy_rim + (5.0 - 3.3 * t_lat) * math.cos(theta)
            depth = max(0.0, y - lat_curve)

            row = int(math.floor(depth / 2.25))
            fy = (depth / 2.25) - row
            col_pos = (theta / (math.pi / 10.5)) + 0.5 * (row % 2)
            fx = (col_pos % 1.0) - 0.5

            # 3D hemisphere top-left lighting
            light_3d = -0.62 * u + 0.38 * (1.0 - t_lat)
            if light_3d > 0.48:
                lvl = 6
            elif light_3d > 0.22:
                lvl = 5
            elif light_3d > -0.05:
                lvl = 4
            elif light_3d > -0.32:
                lvl = 3
            else:
                lvl = 2

            # Diamond imbricated scale shading (dark V-crevice, bright upper-left bract tip)
            if abs(fx) * 1.2 + fy > 0.86:
                shade_idx = max(0, lvl - 2)
            elif fx < 0.06 and fy < 0.52:
                shade_idx = min(7, lvl + 1)
            elif fy > 0.64 or fx > 0.22:
                shade_idx = max(1, lvl - 1)
            else:
                shade_idx = lvl

            put(px, x, y, acorn[shade_idx])

    # 5. Front short stout wooden legs cradling the giant acorn-cap vat
    front_left_leg = {
        20: [(5, wood[0]), (6, wood[0])],
        21: [(4, wood[0]), (5, fwood[5]), (6, fwood[4]), (7, wood[0])],
        22: [(4, wood[0]), (5, fwood[5]), (6, fwood[4]), (7, fwood[2]), (8, wood[0])],
        23: [(4, wood[0]), (5, fwood[4]), (6, fwood[3]), (7, fwood[2]), (8, wood[0])],
        24: [(4, wood[0]), (5, fwood[4]), (6, fwood[4]), (7, fwood[1]), (8, wood[0])],
        25: [(4, wood[0]), (5, fwood[4]), (6, fwood[3]), (7, wood[2]), (8, wood[0])],
        26: [(4, wood[0]), (5, fwood[3]), (6, fwood[2]), (7, wood[2]), (8, wood[0])],
        27: [(4, wood[0]), (5, fwood[2]), (6, wood[2]), (7, wood[1]), (8, wood[0])],
        28: [(5, wood[0]), (6, wood[0]), (7, wood[0])],
    }
    front_right_leg = {
        20: [(25, wood[0]), (26, wood[0])],
        21: [(24, wood[0]), (25, fwood[3]), (26, fwood[1]), (27, wood[0])],
        22: [(23, wood[0]), (24, fwood[3]), (25, fwood[2]), (26, wood[2]), (27, wood[0])],
        23: [(23, wood[0]), (24, fwood[2]), (25, fwood[1]), (26, wood[2]), (27, wood[0])],
        24: [(23, wood[0]), (24, fwood[2]), (25, wood[2]), (26, wood[1]), (27, wood[0])],
        25: [(23, wood[0]), (24, fwood[1]), (25, wood[2]), (26, wood[1]), (27, wood[0])],
        26: [(23, wood[0]), (24, wood[2]), (25, wood[1]), (26, wood[1]), (27, wood[0])],
        27: [(23, wood[0]), (24, wood[1]), (25, wood[1]), (26, wood[1]), (27, wood[0])],
        28: [(24, wood[0]), (25, wood[0]), (26, wood[0])],
    }
    stamp_pixels(px, front_left_leg)
    stamp_pixels(px, front_right_leg)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-glass-stopper-basket": draw_glass_stopper_basket(),
        "fa-acorn-cap-hopper": draw_acorn_cap_hopper(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()