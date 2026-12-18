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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put_px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img: Image.Image, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgb)


def draw_folded_canvas_tub() -> Image.Image:
    """32x16: Open deep oval blue canvas bath on left, broad flat pleats between two oak grips on right."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    wood = PAL["wood"]
    oak = PAL["floorwood"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Contact shadow under standing basin and folded pleated end
    hline(img, 3, 16, 14, pave[0])
    hline(img, 5, 14, 14, ink[0])
    hline(img, 5, 14, 15, ink[0])
    hline(img, 17, 29, 14, ink[0])
    hline(img, 19, 27, 15, ink[0])
    put_px(img, 29, 13, pave[0])
    put_px(img, 30, 10, pave[0])

    # 2. Back/upper oak grip framing top edge of folded pleats (x=18..28, y=2..5)
    hline(img, 19, 27, 2, wood[0])
    put_px(img, 18, 3, wood[0])
    put_px(img, 28, 3, wood[0])
    hline(img, 19, 22, 3, oak[5])
    hline(img, 23, 25, 3, oak[4])
    hline(img, 26, 27, 3, oak[3])
    put_px(img, 20, 3, steel[6])  # rivet
    put_px(img, 26, 3, steel[5])  # rivet

    put_px(img, 18, 4, wood[0])
    put_px(img, 28, 4, wood[0])
    hline(img, 19, 21, 4, oak[3])
    hline(img, 22, 24, 4, oak[1])  # carved grip recess
    hline(img, 25, 27, 4, oak[2])
    hline(img, 18, 28, 5, wood[0])

    # 3. Three broad flat accordion pleats of blue canvas (x=16..30, y=5..10)
    # Pleat 1 (upper)
    put_px(img, 29, 4, blue[0])
    hline(img, 16, 21, 5, blue[5])
    hline(img, 22, 26, 5, blue[4])
    hline(img, 27, 29, 5, blue[3])
    put_px(img, 30, 5, blue[0])

    hline(img, 16, 19, 6, blue[3])
    hline(img, 20, 24, 6, blue[2])
    hline(img, 25, 28, 6, blue[1])
    put_px(img, 26, 6, blue[0])
    put_px(img, 29, 6, blue[0])  # inward accordion notch at x=29 (x=30 left transparent)

    # Pleat 2 (middle)
    hline(img, 16, 22, 7, blue[5])
    hline(img, 23, 27, 7, blue[4])
    hline(img, 28, 29, 7, blue[3])
    put_px(img, 30, 7, blue[0])

    hline(img, 16, 18, 8, blue[3])
    hline(img, 19, 23, 8, blue[2])
    hline(img, 24, 28, 8, blue[1])
    put_px(img, 26, 8, blue[0])
    put_px(img, 29, 8, blue[0])  # inward accordion notch

    # Pleat 3 (lower/front)
    hline(img, 16, 20, 9, blue[5])
    hline(img, 21, 26, 9, blue[4])
    hline(img, 27, 29, 9, blue[3])
    put_px(img, 30, 9, blue[0])

    hline(img, 16, 19, 10, blue[2])
    hline(img, 20, 28, 10, blue[1])
    put_px(img, 29, 10, blue[0])

    # Pinch bridge outlines between open tub and oak grips
    put_px(img, 17, 4, blue[0])
    put_px(img, 17, 11, blue[0])

    # 4. Front/lower oak grip clamping bottom edge of folded pleats (x=18..28, y=10..14)
    hline(img, 19, 27, 10, wood[0])
    put_px(img, 18, 11, wood[0])
    put_px(img, 28, 11, wood[0])
    hline(img, 19, 22, 11, oak[5])
    hline(img, 23, 25, 11, oak[4])
    hline(img, 26, 27, 11, oak[3])
    put_px(img, 20, 11, steel[6])  # rivet
    put_px(img, 26, 11, steel[5])  # rivet

    put_px(img, 18, 12, wood[0])
    put_px(img, 28, 12, wood[0])
    hline(img, 19, 21, 12, oak[3])
    hline(img, 22, 24, 12, oak[0])  # sculpted handle slot
    hline(img, 25, 27, 12, oak[2])

    put_px(img, 18, 13, wood[0])
    put_px(img, 28, 13, wood[0])
    hline(img, 19, 22, 13, oak[2])
    hline(img, 23, 27, 13, oak[1])
    hline(img, 19, 27, 14, wood[0])

    # 5. Open standing deep oval blue canvas bath on left (x=1..17, y=1..14)
    def in_tub(px: int, py: int) -> bool:
        if px < 1 or px > 17 or py < 1 or py > 14:
            return False
        pinch_t = max(0.0, (px - 13.0))
        ry_top = max(2.2, 4.2 - 0.35 * pinch_t)
        ry_bot = max(2.2, 4.35 - 0.45 * pinch_t)
        dx = (px - 9.0) / 8.0
        if dx * dx > 1.0:
            return False
        y_top = 5.0 - ry_top * math.sqrt(max(0.0, 1.0 - dx * dx))
        y_bot = 9.8 + ry_bot * math.sqrt(max(0.0, 1.0 - dx * dx))
        return y_top <= py <= y_bot

    def in_opening(px: int, py: int) -> bool:
        pinch_t = max(0.0, (px - 12.0))
        ry_in = max(1.3, 2.75 - 0.32 * pinch_t)
        dx = (px - 8.8) / 6.2
        dy = (py - 5.1) / ry_in
        return (dx * dx + dy * dy) <= 1.0

    for y in range(1, 15):
        for x in range(1, 18):
            if not in_tub(x, y):
                continue
            # Check outer boundary
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not in_tub(nx, ny):
                    # Right fold transition merges into pleats at x=16..17, y=5..10
                    if nx > 17 and 5 <= y <= 10:
                        continue
                    is_border = True
                    break
            if is_border:
                put_px(img, x, y, blue[0])
                continue

            if in_opening(x, y):
                # Check inner lip edge
                inner_lip = any(not in_opening(nx, ny) for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
                if inner_lip and y <= 4:
                    put_px(img, x, y, navy[0])
                elif inner_lip and y >= 7:
                    put_px(img, x, y, blue[0])
                else:
                    # Deep interior basin: dark overhang on left & deep floor, lit opposite right wall
                    if y >= 7:
                        put_px(img, x, y, navy[0])
                    elif x <= 6:
                        put_px(img, x, y, navy[0] if y <= 5 else blue[0])
                    elif x <= 9:
                        put_px(img, x, y, blue[1] if y <= 5 else navy[0])
                    elif x <= 12:
                        put_px(img, x, y, blue[2] if y <= 5 else blue[1])
                    else:
                        put_px(img, x, y, blue[3] if y == 4 else blue[2])
                continue

            # Determine front rim bottom curve to separate rolled top rim from vertical front wall
            pinch_t = max(0.0, (x - 13.0))
            ry_top = max(2.2, 4.2 - 0.35 * pinch_t)
            dx = (x - 9.0) / 8.0
            rim_front_y = 5.0 + ry_top * math.sqrt(max(0.0, 1.0 - dx * dx))

            if y <= rim_front_y:
                # Rolled oval rim
                if x <= 10:
                    put_px(img, x, y, blue[5] if y <= rim_front_y - 0.7 else blue[4])
                elif x <= 14:
                    put_px(img, x, y, blue[4] if y <= rim_front_y - 0.6 else blue[3])
                else:
                    put_px(img, x, y, blue[3])
            else:
                # Front standing canvas wall
                under_rim = (y - rim_front_y) < 1.05
                near_bottom = not in_tub(x, y + 2)
                if under_rim:
                    put_px(img, x, y, blue[2] if 4 <= x <= 9 else blue[1])
                elif near_bottom:
                    put_px(img, x, y, blue[1])
                else:
                    if x == 2:
                        c = blue[2]
                    elif x in (3, 4):
                        c = blue[3]
                    elif x in (5, 6, 7):
                        c = blue[5] if (x in (5, 6) and y == 10) else blue[4]
                    elif x in (8, 9, 11):
                        c = blue[3]
                    elif x == 10:
                        c = blue[2]  # vertical stitched canvas seam
                    elif x in (12, 13, 14):
                        c = blue[2]
                    else:
                        c = blue[1]
                    put_px(img, x, y, c)

    # Diagonal tension creases pulling standing right wall into flat pleats
    put_px(img, 15, 6, blue[2])
    put_px(img, 16, 6, blue[1])
    put_px(img, 15, 8, blue[1])
    put_px(img, 16, 8, blue[1])
    put_px(img, 15, 10, blue[1])
    put_px(img, 16, 10, blue[2])

    return img


def draw_crosscut_log_seat() -> Image.Image:
    """32x32: Two short logs interlocking at right angles beneath a square hide seat, four round sawn ends visible."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    def draw_shadow_ellipse(cx: float, cy: float, rx: float, ry: float) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    put_px(img, x, y, ink[0] if d < 0.68 else pave[0])

    # 1. Ground contact shadows
    draw_shadow_ellipse(4.2, 15.0, 3.2, 1.3)
    draw_shadow_ellipse(26.8, 15.0, 3.2, 1.3)
    draw_shadow_ellipse(15.5, 23.8, 5.5, 1.8)
    draw_shadow_ellipse(6.0, 28.0, 4.4, 1.6)
    draw_shadow_ellipse(25.0, 28.0, 4.4, 1.6)

    def draw_bark_cylinder(x0: float, y0: float, x1: float, y1: float, radius: float) -> None:
        vx, vy = x1 - x0, y1 - y0
        seg_len_sq = vx * vx + vy * vy
        seg_len = math.sqrt(seg_len_sq)
        # Unit normal pointing toward bottom-left/bottom-right (positive = shaded underside)
        nx, ny = -vy / seg_len, vx / seg_len
        if ny < 0:
            nx, ny = -nx, -ny

        min_x = max(0, int(min(x0, x1) - radius - 2))
        max_x = min(31, int(max(x0, x1) + radius + 2))
        min_y = max(0, int(min(y0, y1) - radius - 2))
        max_y = min(31, int(max(y0, y1) + radius + 2))

        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                t = ((x - x0) * vx + (y - y0) * vy) / seg_len_sq
                t_clamped = max(0.0, min(1.0, t))
                px_c = x0 + t_clamped * vx
                py_c = y0 + t_clamped * vy
                dist = math.hypot(x - px_c, y - py_c)
                if dist > radius:
                    continue
                if dist >= radius - 0.95:
                    put_px(img, x, y, dwood[0])
                    continue
                perp = ((x - px_c) * nx + (y - py_c) * ny) / radius
                bark_ridge = math.sin(t_clamped * 15.0 + perp * 4.0)
                if perp < -0.35:
                    col = dwood[5] if bark_ridge > 0.1 else dwood[4]
                elif perp < 0.2:
                    col = dwood[3] if bark_ridge > -0.15 else dwood[2]
                else:
                    col = dwood[2] if bark_ridge > 0.35 else dwood[1]
                put_px(img, x, y, col)

    def draw_sawn_end(cx: float, cy: float, rx: float, ry: float, right_side: bool) -> None:
        for y in range(max(0, int(cy - ry - 1)), min(32, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(32, int(cx + rx + 2))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d = math.hypot(dx, dy)
                if d > 1.0:
                    continue
                if d >= 0.77:
                    put_px(img, x, y, dwood[0])
                    continue
                lit = (-dx * 0.55 - dy * 0.65) - (0.12 if right_side else 0.0)
                if d < 0.20:
                    col = cedar[1]  # heartwood pith
                elif 0.42 <= d <= 0.55:
                    col = cedar[3] if lit > 0.0 else cream[2]  # growth ring
                else:
                    if lit > 0.28:
                        col = cream[6]
                    elif lit > 0.02:
                        col = cream[5]
                    elif lit > -0.25:
                        col = cream[4]
                    else:
                        col = cream[3]
                put_px(img, x, y, col)

    # 2. Back log collars and upper-left / upper-right round sawn ends
    draw_bark_cylinder(4.0, 11.5, 11.5, 16.0, 3.6)
    draw_sawn_end(4.0, 11.5, 3.35, 3.65, right_side=False)

    draw_bark_cylinder(27.0, 11.5, 19.5, 16.0, 3.6)
    draw_sawn_end(27.0, 11.5, 3.35, 3.65, right_side=True)

    # 3. Interlocking front log barrels crossing at right angles under the seat
    # Lower log in notch (upper-right -> lower-left)
    draw_bark_cylinder(19.5, 16.0, 6.0, 24.0, 4.0)
    # Upper saddle-notched log (upper-left -> lower-right)
    draw_bark_cylinder(11.5, 16.0, 25.0, 24.0, 4.0)

    # Accentuate carved saddle-notch interlock at center front (x=13..18, y=18..23)
    for ny, nx in ((19, 13), (20, 13), (21, 14), (22, 15), (22, 16)):
        put_px(img, nx, ny, dwood[0])
    put_px(img, 14, 19, cedar[3])
    put_px(img, 14, 20, cedar[2])
    put_px(img, 15, 21, cedar[2])

    # Front two round sawn ends + seasoning checks
    draw_sawn_end(6.0, 24.0, 4.35, 4.35, right_side=False)
    put_px(img, 7, 25, cedar[1])
    put_px(img, 8, 26, cedar[2])

    draw_sawn_end(25.0, 24.0, 4.35, 4.35, right_side=True)
    put_px(img, 26, 23, cedar[1])
    put_px(img, 27, 22, cedar[2])

    # Cast shadow of hide seat onto the crossed logs directly underneath
    for sx in range(10, 22):
        if img.getpixel((sx, 18))[3] == 255:
            put_px(img, sx, 18, dwood[0])

    # 4. Square stretched hide seat on top (x=8..23, y=3..17)
    for y in range(3, 18):
        x_left = 9 if y == 3 else 8
        x_right = 22 if y == 3 else 23
        for x in range(x_left, x_right + 1):
            # Scalloped natural hide lower skirt outline
            bot_edge = 16 if x in (12, 13, 18, 19) else 17
            if y > bot_edge:
                continue
            if y == 3 or y == bot_edge or x == x_left or x == x_right:
                put_px(img, x, y, cha[0])
                continue

            # Top plane of square hide seat (y=4..13)
            if y <= 13:
                # Outer taut stretched hide rim over log frame
                if y == 4 or x == 9:
                    col = cha[7] if (x + y) < 23 else cha[6]
                elif y == 5 or x == 10:
                    col = cha[6] if x <= 18 else cha[5]
                elif y == 13:
                    col = cha[6] if x <= 16 else cha[5]
                elif x in (21, 22) or y == 12:
                    col = cha[5] if (x <= 19 and y == 12) else cha[4]
                else:
                    # Gently sunken supple center sling (concave lighting)
                    bowl_lit = (x - 14.5) * 0.25 + (y - 8.0) * 0.35
                    if bowl_lit < -0.4:
                        col = cha[4]
                    elif bowl_lit < 0.6:
                        col = cha[5]
                    else:
                        col = cha[6]
                put_px(img, x, y, col)
            else:
                # Thick front draped hide apron (y=14..16)
                if y == 14:
                    col = cha[4] if x <= 15 else cha[3]
                elif y == 15:
                    col = cha[3] if x <= 14 else cha[2]
                else:
                    col = cha[2] if x <= 12 else cha[1]
                put_px(img, x, y, col)

    # Subtle highlight glint in seat bowl & corner rawhide lashings + front lacing stitches
    put_px(img, 17, 10, cha[7])
    put_px(img, 18, 10, cha[6])
    for lx, ly in ((10, 5), (10, 12), (21, 5), (21, 12)):
        put_px(img, lx, ly, cream[5])
        put_px(img, lx + (1 if lx < 15 else -1), ly, cream[3])

    for sx in (10, 13, 16, 19, 21):
        put_px(img, sx, 14, cream[5] if sx <= 16 else cream[4])
        put_px(img, sx, 15, cha[1])

    return img


def draw_corn_husk_pillow() -> Image.Image:
    """32x16: Plump cream ticking pillow on the ground with open end showing a fan of broad golden corn husks."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    conc = PAL["concrete"]

    # 1. Soft ground contact shadow under pillow and lower husks
    put_px(img, 1, 13, conc[0])
    hline(img, 2, 28, 14, ink[0])
    put_px(img, 29, 13, conc[0])
    put_px(img, 4, 15, conc[0])
    hline(img, 5, 20, 15, ink[0])
    put_px(img, 21, 15, conc[0])

    # 2. Plump cream ticking pillow silhouette (x=1..21, y=1..13)
    col_spans: dict[int, tuple[int, int]] = {
        1: (9, 11),
        2: (2, 12),
        3: (2, 12),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (1, 13),
        8: (1, 13),
        9: (1, 13),
        10: (1, 13),
        11: (1, 13),
        12: (1, 13),
        13: (1, 13),
        14: (1, 13),
        15: (1, 13),
        16: (2, 13),
        17: (2, 13),
        18: (2, 13),
        19: (2, 12),
        20: (2, 12),
        21: (3, 11),
    }

    def in_pillow(px: int, py: int) -> bool:
        if px not in col_spans:
            return False
        y0, y1 = col_spans[px]
        return y0 <= py <= y1

    for x, (y0, y1) in col_spans.items():
        for y in range(y0, y1 + 1):
            is_edge = any(not in_pillow(nx, ny) for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_edge and not (x >= 20 and 4 <= y <= 10):
                put_px(img, x, y, cream[0])
                continue

            # Base 3D volume shading (top plane y=2..7, side seam y=8..9, front belly y=10..12)
            if y <= 4:
                s = 6 if 5 <= x <= 14 else 5
            elif y <= 6:
                s = 6 if 4 <= x <= 12 else 5
            elif y == 7:
                s = 5 if x <= 13 else 4
            elif y == 8:
                # Upper edge of side welt seam
                s = 5 if x <= 10 else 4
            elif y == 9:
                # Side piping welt crease
                s = 3 if x <= 11 else 2
            elif y == 10:
                s = 4 if x <= 8 else (3 if x <= 15 else 2)
            elif y == 11:
                s = 3 if x <= 9 else 2
            else:
                s = 2 if x <= 8 else 1

            # Curved woven ticking stripes following 3D pillow contour
            if x <= 18:
                contour_u = x + (1 if 4 <= y <= 7 else 0) - (1 if y >= 11 else 0)
                if contour_u in (5, 9, 13, 17):
                    s = max(1, s - 2)

            put_px(img, x, y, cream[s])

    # Rolled open cuff hem & dark open pillowcase mouth on right (x=18..22, y=2..12)
    for y in range(3, 12):
        put_px(img, 18, y, cream[3] if y <= 6 else cream[2])
        if y <= 5:
            cuff_c = cream[6]
        elif y <= 8:
            cuff_c = cream[5]
        elif y <= 10:
            cuff_c = cream[3]
        else:
            cuff_c = cream[2]
        put_px(img, 19, y, cuff_c)

    put_px(img, 20, 3, cream[5])
    put_px(img, 20, 11, cream[2])
    for y in range(4, 11):
        put_px(img, 20, y, cream[0])
        put_px(img, 21, y, yellow[0])

    # 3. Base fan fill inside mouth to prevent pinholes, then 4 sculpted broad golden corn husks
    draw.polygon([(20, 4), (27, 2), (28, 9), (26, 12), (20, 10)], fill=(*yellow[2], 255), outline=(*yellow[0], 255))

    # Husk 1: Upper broad fan blade (sweeping up-right to x=29, y=1..2)
    for px, py, col in (
        (21, 3, yellow[0]), (22, 2, yellow[0]), (23, 2, yellow[0]), (24, 1, yellow[0]),
        (25, 1, yellow[0]), (26, 1, yellow[0]), (27, 1, yellow[0]), (28, 1, yellow[0]),
        (29, 2, yellow[0]), (28, 3, yellow[0]),
        (21, 4, yellow[4]), (22, 3, yellow[5]), (23, 3, yellow[5]), (24, 2, yellow[5]),
        (25, 2, yellow[5]), (26, 2, yellow[4]), (27, 2, yellow[4]), (28, 2, yellow[3]),
        (20, 5, yellow[2]), (21, 5, yellow[3]), (22, 4, yellow[4]), (23, 4, yellow[4]),
        (24, 3, yellow[4]), (25, 3, yellow[3]), (26, 3, yellow[3]), (27, 3, yellow[2]),
    ):
        put_px(img, px, py, col)

    # Husk 4: Lower ground-draped broad blade (sweeping down-right to x=29, y=12..13)
    for px, py, col in (
        (21, 12, yellow[0]), (22, 12, yellow[0]), (23, 13, yellow[0]), (24, 13, yellow[0]),
        (25, 13, yellow[0]), (26, 13, yellow[0]), (27, 13, yellow[0]), (28, 13, yellow[0]),
        (29, 12, yellow[0]), (28, 11, yellow[0]),
        (20, 10, yellow[1]), (21, 10, yellow[2]), (22, 10, yellow[3]), (23, 10, yellow[3]),
        (21, 11, yellow[2]), (22, 11, yellow[3]), (23, 11, yellow[4]), (24, 11, yellow[3]),
        (25, 11, orange[4]), (26, 11, yellow[3]), (27, 11, yellow[2]),
        (23, 12, yellow[2]), (24, 12, orange[3]), (25, 12, yellow[2]), (26, 12, yellow[2]),
        (27, 12, yellow[1]), (28, 12, yellow[2]),
    ):
        put_px(img, px, py, col)

    # Husk 2: Upper-middle broad hero blade (sweeping out to x=30, y=4..5)
    for px, py, col in (
        (21, 5, yellow[1]), (22, 4, yellow[1]), (23, 4, yellow[2]), (24, 4, yellow[2]),
        (25, 3, yellow[1]), (26, 3, yellow[1]), (27, 3, yellow[0]), (28, 3, yellow[0]),
        (29, 4, yellow[0]), (30, 4, yellow[0]), (30, 5, yellow[0]), (29, 6, yellow[0]),
        (28, 6, yellow[0]),
        (20, 6, yellow[3]), (21, 6, yellow[4]), (22, 5, yellow[5]), (23, 5, yellow[5]),
        (24, 5, yellow[5]), (25, 4, yellow[5]), (26, 4, yellow[5]), (27, 4, yellow[4]),
        (28, 4, yellow[4]), (29, 5, yellow[3]),
        (22, 6, yellow[4]), (23, 6, orange[4]), (24, 6, yellow[4]), (25, 5, yellow[4]),
        (26, 5, orange[4]), (27, 5, yellow[3]), (28, 5, yellow[3]),
        (25, 6, yellow[3]), (26, 6, yellow[2]), (27, 6, yellow[2]),
    ):
        put_px(img, px, py, col)

    # Husk 3: Lower-middle broad hero blade (sweeping out to x=30, y=8..9)
    for px, py, col in (
        (20, 7, yellow[1]), (21, 7, yellow[1]), (22, 7, yellow[1]), (23, 7, yellow[2]),
        (24, 7, yellow[2]), (25, 7, yellow[1]), (26, 7, yellow[1]), (27, 7, yellow[0]),
        (28, 7, yellow[0]), (29, 8, yellow[0]), (30, 8, yellow[0]), (30, 9, yellow[0]),
        (29, 10, yellow[0]), (28, 10, yellow[0]), (27, 10, yellow[1]), (26, 10, yellow[1]),
        (25, 10, yellow[1]), (24, 10, yellow[2]),
        (20, 8, yellow[2]), (21, 8, yellow[4]), (22, 8, yellow[5]), (23, 8, yellow[5]),
        (24, 8, yellow[4]), (25, 8, yellow[4]), (26, 8, yellow[4]), (27, 8, yellow[3]),
        (28, 8, yellow[3]),
        (20, 9, yellow[2]), (21, 9, yellow[3]), (22, 9, orange[4]), (23, 9, yellow[4]),
        (24, 9, orange[4]), (25, 9, yellow[3]), (26, 9, yellow[3]), (27, 9, yellow[3]),
        (28, 9, yellow[2]), (29, 9, yellow[2]),
    ):
        put_px(img, px, py, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-camp-folded-canvas-tub", (32, 16), draw_folded_canvas_tub()),
        ("fa-camp-crosscut-log-seat", (32, 32), draw_crosscut_log_seat()),
        ("fa-camp-corn-husk-pillow", (32, 16), draw_corn_husk_pillow()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()