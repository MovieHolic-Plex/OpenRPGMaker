import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


VALID_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        r, g, b = hex_to_rgb(hex_color)
        img.putpixel((x, y), (r, g, b, 255))


def clear_px(img: Image.Image, x: int, y: int) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (0, 0, 0, 0))


def hline(img: Image.Image, x1: int, x2: int, y: int, hex_color: str) -> None:
    for x in range(x1, x2 + 1):
        put_px(img, x, y, hex_color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: invalid palette RGB {(r, g, b)} at pixel index {idx}")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_chamomile_salve_wheelbarrow() -> Image.Image:
    """48x32 wooden wheelbarrow in 3/4 side view carrying a clay pot of yellow chamomile salve."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    W = PALETTE["wood"]
    B = PALETTE["brick"]
    Y = PALETTE["yellow"]
    O = PALETTE["orange"]
    WH = PALETTE["white"]
    F = PALETTE["foliage"]
    ST = PALETTE["steel"]
    PV = PALETTE["pavement"]

    # 1. Ground contact shadows under rear legs and front wheel
    hline(img, 13, 20, 29, PV[1])
    hline(img, 14, 19, 29, PV[0])
    hline(img, 14, 18, 30, PV[1])

    hline(img, 35, 45, 29, PV[1])
    hline(img, 37, 43, 29, PV[0])
    hline(img, 37, 43, 30, PV[1])
    hline(img, 38, 42, 30, PV[0])

    # 2. Far (background) wooden leg
    for y in range(20, 29):
        put_px(img, 17, y, W[0])
        put_px(img, 18, y, W[2] if y < 26 else (W[1] if y < 28 else W[0]))
        put_px(img, 19, y, W[0])

    # 3. Far (background) handle on left & far axle arm on right
    hline(img, 5, 12, 12, W[0])
    put_px(img, 4, 13, W[0])
    hline(img, 5, 7, 13, W[4])
    hline(img, 8, 12, 13, W[3])
    hline(img, 5, 11, 14, W[0])

    hline(img, 34, 38, 19, W[0])
    hline(img, 34, 38, 20, W[2])
    put_px(img, 39, 20, W[0])
    hline(img, 34, 38, 21, W[0])

    # 4. Spoked wooden wheel on right (center cx=40, cy=23, radius=6)
    cx, cy = 40, 23
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            x, y = cx + dx, cy + dy
            if d2 > 38:
                continue
            if d2 >= 27:
                put_px(img, x, y, W[0])
            elif d2 >= 15:
                if dx + dy <= -2:
                    put_px(img, x, y, W[6])
                elif dx + dy <= 1:
                    put_px(img, x, y, W[5])
                elif dx + dy <= 4:
                    put_px(img, x, y, W[3])
                else:
                    put_px(img, x, y, W[2])
            elif d2 >= 11:
                put_px(img, x, y, W[0])
            else:
                if abs(dx) <= 1 and abs(dy) <= 1:
                    if dx == 0 and dy == 0:
                        put_px(img, x, y, ST[5])
                    elif abs(dx) == 1 and abs(dy) == 1:
                        put_px(img, x, y, W[0])
                    elif dx + dy < 0:
                        put_px(img, x, y, W[5])
                    else:
                        put_px(img, x, y, W[3])
                elif dx == 0 or dy == 0:
                    put_px(img, x, y, W[5] if (dx + dy < 0) else W[3])
                elif (abs(dx) == 1 and abs(dy) >= 2) or (abs(dy) == 1 and abs(dx) >= 2):
                    put_px(img, x, y, W[0])
                else:
                    clear_px(img, x, y)

    # 5. Wheelbarrow open wooden tray back rim and dark interior (3/4 top plane)
    hline(img, 12, 33, 11, W[0])
    put_px(img, 11, 12, W[0])
    hline(img, 12, 23, 12, W[5])
    hline(img, 24, 33, 12, W[4])
    put_px(img, 34, 12, W[0])

    put_px(img, 11, 13, W[0])
    hline(img, 12, 34, 13, W[1])
    put_px(img, 35, 13, W[0])

    put_px(img, 11, 14, W[0])
    hline(img, 12, 35, 14, W[1])
    put_px(img, 36, 14, W[0])

    # 6. Big terracotta clay pot nestled inside the wooden tray (cx=23)
    for y in range(10, 16):
        put_px(img, 15, y, B[0])
        put_px(img, 31, y, B[0])
        for x in range(16, 31):
            if x <= 17:
                c = B[5]
            elif x <= 20:
                c = B[6] if y <= 13 else B[5]
            elif x <= 24:
                c = B[4]
            elif x <= 27:
                c = B[3]
            elif x <= 29:
                c = B[2]
            else:
                c = B[1]
            put_px(img, x, y, c)

    # Pot 3/4 rolled rim (back arc, wide side lips, and overhanging front collar)
    hline(img, 16, 30, 6, B[0])
    put_px(img, 15, 7, B[0])
    hline(img, 16, 30, 7, B[3])
    put_px(img, 31, 7, B[0])

    for y in (8, 9):
        put_px(img, 14, y, B[0])
        put_px(img, 15, y, B[6])
        put_px(img, 16, y, B[5])
        put_px(img, 30, y, B[3])
        put_px(img, 31, y, B[2])
        put_px(img, 32, y, B[0])

    # Yellow chamomile salve mound filling the 3/4 elliptical pot mouth
    hline(img, 17, 21, 7, Y[4])
    hline(img, 22, 26, 7, Y[3])
    hline(img, 27, 29, 7, Y[2])

    hline(img, 17, 21, 8, Y[4])
    hline(img, 22, 26, 8, Y[3])
    hline(img, 27, 29, 8, Y[2])

    hline(img, 17, 18, 9, Y[2])
    hline(img, 19, 23, 9, Y[3])
    hline(img, 24, 27, 9, Y[2])
    hline(img, 28, 29, 9, Y[1])

    # Cream-yellow salve dome and glossy top-left curl rising above the rim
    put_px(img, 17, 6, Y[1])
    hline(img, 18, 22, 6, Y[5])
    hline(img, 23, 26, 6, Y[4])
    hline(img, 27, 28, 6, Y[3])
    put_px(img, 29, 6, Y[1])

    hline(img, 19, 23, 5, Y[5])
    hline(img, 24, 26, 5, Y[4])
    hline(img, 20, 23, 4, Y[5])
    put_px(img, 21, 3, Y[0])
    put_px(img, 22, 3, Y[5])

    # Front arc of the rolled terracotta rim wrapping in front of the salve
    put_px(img, 15, 10, B[0])
    hline(img, 16, 20, 10, B[6])
    hline(img, 21, 25, 10, B[5])
    hline(img, 26, 29, 10, B[3])
    put_px(img, 30, 10, B[2])
    put_px(img, 31, 10, B[0])

    # Under-lip shadow crease on front of clay pot
    hline(img, 17, 21, 11, B[2])
    hline(img, 22, 29, 11, B[1])

    # Fresh green chamomile leaves tucked around the flowers on the salve
    leaf_pixels = [
        (15, 7, F[0]), (16, 6, F[0]), (16, 7, F[5]), (17, 7, F[4]), (16, 8, F[2]), (17, 8, F[3]),
        (29, 5, F[0]), (30, 6, F[0]), (31, 7, F[0]), (29, 6, F[5]), (30, 7, F[4]), (29, 7, F[3]), (28, 7, F[2]),
        (22, 8, F[4]), (23, 8, F[5]), (23, 9, F[2]), (24, 8, F[3]),
    ]
    for lx, ly, lc in leaf_pixels:
        put_px(img, lx, ly, lc)

    # Top-back chamomile blossom (center 23, 3)
    back_flower = [
        (22, 1, WH[0]), (23, 1, WH[0]), (24, 1, WH[0]), (21, 2, WH[0]), (25, 2, WH[0]),
        (22, 2, WH[6]), (23, 2, WH[6]), (24, 2, WH[5]),
        (21, 3, WH[5]), (22, 3, WH[6]), (24, 3, WH[5]), (25, 3, WH[4]),
        (22, 4, WH[5]), (23, 4, WH[4]), (24, 4, WH[4]),
        (23, 3, O[4]),
    ]
    for fx, fy, fc in back_flower:
        put_px(img, fx, fy, fc)

    # Left hero chamomile blossom (center 19, 5)
    left_flower = [
        (18, 2, WH[0]), (19, 2, WH[0]), (20, 2, WH[0]), (17, 3, WH[0]), (16, 4, WH[0]), (16, 5, WH[0]),
        (18, 3, WH[6]), (19, 3, WH[6]), (20, 3, WH[5]),
        (17, 4, WH[6]), (18, 4, WH[6]), (20, 4, WH[5]), (21, 4, WH[6]),
        (17, 5, WH[6]), (18, 5, WH[6]), (21, 5, WH[5]),
        (17, 6, WH[5]), (18, 6, WH[5]), (20, 6, WH[4]), (21, 6, WH[4]),
        (18, 7, WH[3]), (19, 7, WH[5]), (20, 7, WH[4]),
        (19, 4, O[4]), (19, 5, Y[4]), (20, 5, O[3]), (19, 6, O[2]),
    ]
    for fx, fy, fc in left_flower:
        put_px(img, fx, fy, fc)

    # Right chamomile blossom (center 26, 6)
    right_flower = [
        (25, 3, WH[0]), (26, 3, WH[0]), (27, 3, WH[0]), (28, 4, WH[0]), (29, 5, WH[0]),
        (25, 4, WH[6]), (26, 4, WH[6]), (27, 4, WH[5]),
        (24, 5, WH[6]), (25, 5, WH[6]), (27, 5, WH[5]), (28, 5, WH[5]),
        (24, 6, WH[5]), (25, 6, WH[6]), (27, 6, WH[4]), (28, 6, WH[4]),
        (24, 7, WH[4]), (25, 7, WH[5]), (27, 7, WH[3]), (28, 7, WH[3]),
        (25, 8, WH[3]), (26, 8, WH[4]),
        (26, 5, O[4]), (26, 6, O[3]), (26, 7, O[2]),
    ]
    for fx, fy, fc in right_flower:
        put_px(img, fx, fy, fc)

    # 7. Wheelbarrow front wooden tray wall and angled front nose (occluding bottom of pot)
    # Top front rim rail (y=15)
    put_px(img, 11, 15, W[0])
    hline(img, 12, 24, 15, W[6])
    hline(img, 25, 30, 15, W[5])
    put_px(img, 31, 15, W[6])
    hline(img, 32, 35, 15, W[4])
    put_px(img, 36, 15, W[0])

    # Upper wooden side plank (y=16..17) + angled nose plane on right (x=31..35)
    put_px(img, 11, 16, W[0])
    hline(img, 12, 22, 16, W[5])
    hline(img, 23, 29, 16, W[4])
    put_px(img, 30, 16, W[2])
    put_px(img, 31, 16, W[4])
    hline(img, 32, 35, 16, W[3])
    put_px(img, 36, 16, W[0])

    put_px(img, 12, 17, W[0])
    hline(img, 13, 21, 17, W[4])
    hline(img, 22, 29, 17, W[3])
    put_px(img, 30, 17, W[1])
    hline(img, 31, 34, 17, W[2])
    put_px(img, 35, 17, W[0])

    # Horizontal plank seam (y=18)
    put_px(img, 12, 18, W[0])
    hline(img, 13, 34, 18, W[1])
    put_px(img, 35, 18, W[0])

    # Lower wooden side plank (y=19..20)
    put_px(img, 13, 19, W[0])
    hline(img, 14, 22, 19, W[5])
    hline(img, 23, 29, 19, W[4])
    put_px(img, 30, 19, W[1])
    hline(img, 31, 33, 19, W[2])
    put_px(img, 34, 19, W[0])

    put_px(img, 13, 20, W[0])
    hline(img, 14, 22, 20, W[3])
    hline(img, 23, 29, 20, W[2])
    hline(img, 30, 32, 20, W[1])
    put_px(img, 33, 20, W[0])

    # 8. Foreground left handle, continuous main wooden shaft, and wheel axle bracket
    # Left carved handgrip (x=2..6, y=17..19)
    hline(img, 3, 6, 17, W[0])
    put_px(img, 2, 18, W[0])
    hline(img, 3, 6, 18, W[6])
    hline(img, 3, 6, 19, W[0])

    # Handle shaft neck (x=7..13, y=18..20)
    hline(img, 7, 13, 18, W[0])
    hline(img, 7, 10, 19, W[5])
    hline(img, 11, 13, 19, W[4])
    hline(img, 7, 13, 20, W[0])

    # Main under-tray frame shaft (x=14..27, y=20..22)
    hline(img, 14, 27, 20, W[0])
    hline(img, 14, 21, 21, W[5])
    hline(img, 22, 27, 21, W[4])
    hline(img, 14, 27, 22, W[0])

    # Forward axle arm (x=28..34, y=21..23)
    hline(img, 28, 34, 21, W[0])
    hline(img, 28, 34, 22, W[4])
    hline(img, 28, 34, 23, W[0])

    # Axle bracket reaching onto wheel hub (x=35..41, y=22..24)
    hline(img, 35, 40, 22, W[0])
    hline(img, 35, 38, 23, W[4])
    put_px(img, 39, 23, W[3])
    put_px(img, 40, 23, ST[5])
    put_px(img, 41, 23, W[0])
    hline(img, 35, 40, 24, W[0])

    # 9. Foreground wooden support leg & diagonal V-brace (x=14..23, y=22..29)
    for y in range(22, 29):
        put_px(img, 14, y, W[0])
        put_px(img, 15, y, W[5] if y <= 25 else W[4])
        put_px(img, 16, y, W[0])
    hline(img, 14, 16, 29, W[0])

    for i in range(6):
        bx = 16 + i
        by = 27 - i
        if by - 1 >= 22:
            put_px(img, bx, by - 1, W[0])
        put_px(img, bx, by, W[4])
        put_px(img, bx + 1, by, W[3])
        put_px(img, bx + 1, by + 1, W[0])

    return img


def draw_folded_pigment_papers() -> Image.Image:
    """32x16 row of five white triangular folded paper packets spilling colored pigment powders."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    WH = PALETTE["white"]
    PV = PALETTE["pavement"]

    pigment_ramps = [
        PALETTE["red"],
        PALETTE["yellow"],
        PALETTE["green"],
        PALETTE["blue"],
        PALETTE["pink"],
    ]
    x_bases = [1, 7, 13, 19, 25]

    for idx, (xb, P) in enumerate(zip(x_bases, pigment_ramps)):
        # Contact shadow under spilled pigment mound and right paper edge
        put_px(img, xb + 4, 7, PV[1])
        put_px(img, xb + 1, 14, PV[1])
        put_px(img, xb + 2, 14, PV[0])
        put_px(img, xb + 3, 14, PV[0])

        # White triangular folded paper packet (y=1..8) in 3/4 top-down view
        # y=1: top folded crease outline (5px)
        hline(img, xb, xb + 4, 1, WH[0])

        # y=2: bright top-left lit paper top plane (5px)
        put_px(img, xb + 0, 2, WH[0])
        put_px(img, xb + 1, 2, WH[6])
        put_px(img, xb + 2, 2, WH[6])
        put_px(img, xb + 3, 2, WH[5])
        put_px(img, xb + 4, 2, WH[0])

        # y=3..4: overlapping triangular paper flap fold crease
        if idx % 2 == 0:
            put_px(img, xb + 0, 3, WH[0])
            put_px(img, xb + 1, 3, WH[6])
            put_px(img, xb + 2, 3, WH[5])
            put_px(img, xb + 3, 3, WH[3])
            put_px(img, xb + 4, 3, WH[0])

            put_px(img, xb + 0, 4, WH[0])
            put_px(img, xb + 1, 4, WH[5])
            put_px(img, xb + 2, 4, WH[3])
            put_px(img, xb + 3, 4, WH[4])
            put_px(img, xb + 4, 4, WH[0])
        else:
            put_px(img, xb + 0, 3, WH[0])
            put_px(img, xb + 1, 3, WH[5])
            put_px(img, xb + 2, 3, WH[6])
            put_px(img, xb + 3, 3, WH[4])
            put_px(img, xb + 4, 3, WH[0])

            put_px(img, xb + 0, 4, WH[0])
            put_px(img, xb + 1, 4, WH[6])
            put_px(img, xb + 2, 4, WH[3])
            put_px(img, xb + 3, 4, WH[2])
            put_px(img, xb + 4, 4, WH[0])

        # y=5: tapers inward on left, showing 3/4 shaded right fold thickness (4px)
        put_px(img, xb + 1, 5, WH[0])
        put_px(img, xb + 2, 5, WH[6])
        put_px(img, xb + 3, 5, WH[3])
        put_px(img, xb + 4, 5, WH[0])

        # y=6: lower cone taper with 3/4 right edge shadow (4px)
        put_px(img, xb + 1, 6, WH[0])
        put_px(img, xb + 2, 6, WH[5])
        put_px(img, xb + 3, 6, WH[2])
        put_px(img, xb + 4, 6, WH[0])

        # y=7: white triangle tip centered at xb+2 (3px)
        put_px(img, xb + 1, 7, WH[0])
        put_px(img, xb + 2, 7, WH[6])
        put_px(img, xb + 3, 7, WH[0])

        # y=8: open tip mouth with bright pigment pouring directly out
        put_px(img, xb + 1, 8, WH[1])
        put_px(img, xb + 2, 8, P[5])
        put_px(img, xb + 3, 8, WH[0])

        # y=9..13: vivid 3/4-shaded conical mound of spilling pigment powder
        put_px(img, xb + 1, 9, P[0])
        put_px(img, xb + 2, 9, P[5])
        put_px(img, xb + 3, 9, P[3])
        put_px(img, xb + 4, 9, P[0])

        put_px(img, xb + 0, 10, P[0])
        put_px(img, xb + 1, 10, P[4])
        put_px(img, xb + 2, 10, P[5])
        put_px(img, xb + 3, 10, P[2])
        put_px(img, xb + 4, 10, P[0])

        put_px(img, xb + 0, 11, P[0])
        put_px(img, xb + 1, 11, P[5])
        put_px(img, xb + 2, 11, P[4])
        put_px(img, xb + 3, 11, P[2])
        put_px(img, xb + 4, 11, P[0])

        put_px(img, xb + 0, 12, P[0])
        put_px(img, xb + 1, 12, P[3])
        put_px(img, xb + 2, 12, P[2])
        put_px(img, xb + 3, 12, P[1])
        put_px(img, xb + 4, 12, P[0])

        put_px(img, xb + 1, 13, P[0])
        put_px(img, xb + 2, 13, P[2])
        put_px(img, xb + 3, 13, P[0])

        # Tiny scattered pigment speck near base for natural powder texture
        if idx % 2 == 0:
            put_px(img, xb + 0, 13, P[1])
        else:
            put_px(img, xb + 4, 13, P[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-chamomile-salve-wheelbarrow", (48, 32), draw_chamomile_salve_wheelbarrow()),
        ("fa-folded-pigment-papers", (32, 16), draw_folded_pigment_papers()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()