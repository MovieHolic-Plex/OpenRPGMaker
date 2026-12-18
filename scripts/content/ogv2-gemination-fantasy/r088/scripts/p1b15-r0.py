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
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def draw_shadow_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> None:
    asphalt = PAL["asphalt"]
    for y in range(img.height):
        for x in range(img.width):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.72:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, asphalt[1])


# ---------------------------------------------------------------------------
# Sprite 1: fa-harbor-cargo-lamp-shades (32x32)
# Three broad copper lamp shades nest on their sides in a low shipping cradle,
# with a bright silver bowl facing forward and three stepped rims behind it.
# ---------------------------------------------------------------------------
def build_cargo_lamp_shades() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    copper = PAL["orange"]
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadow beneath low shipping cradle
    for x in range(4, 28):
        put_px(img, x, 30, asphalt[1])
    for x in range(3, 29):
        put_px(img, x, 29, asphalt[1] if x in (3, 28) else asphalt[0])
    for x in range(2, 30):
        put_px(img, x, 28, asphalt[1] if x in (2, 29) else asphalt[0])

    # 2. Rear & side timber rails of the low shipping cradle (3/4 top-down)
    # Rear cross-beam corners visible behind the nested shades
    draw.rectangle([3, 11, 28, 15], fill=(*wood[2], 255))
    for x in range(3, 29):
        put_px(img, x, 11, wood[0])
        if 4 <= x <= 27:
            put_px(img, x, 12, wood[4] if x < 16 else wood[3])

    # Left side rail (top plane y=12..23, x=2..5)
    for y in range(12, 25):
        put_px(img, 2, y, wood[0])
        put_px(img, 5, y, wood[1])
        for x in (3, 4):
            c = wood[5] if (x == 3 and y % 5 != 0) else wood[4]
            if x == 3 and y in (14, 15, 19):
                c = wood[6]
            put_px(img, x, y, c)
    for x in range(2, 6):
        put_px(img, x, 12, wood[0])

    # Right side rail (top plane y=12..23, x=26..29)
    for y in range(12, 25):
        put_px(img, 26, y, wood[1])
        put_px(img, 29, y, wood[0])
        for x in (27, 28):
            c = wood[4] if x == 27 else wood[3]
            if x == 27 and y in (14, 18):
                c = wood[5]
            put_px(img, x, y, c)
    for x in range(26, 30):
        put_px(img, x, 12, wood[0])

    # 3. Rear fitter collar / neck of backmost copper lamp shade (Shade 3)
    cx = 15.5
    for x in range(13, 19):
        put_px(img, x, 2, copper[0])
    collar_row3 = [copper[0], copper[4], copper[5], copper[4], copper[3], copper[2], copper[1], copper[0]]
    collar_row4 = [copper[0], copper[3], copper[5], copper[4], copper[3], copper[2], copper[1], copper[0]]
    for idx, x in enumerate(range(12, 20)):
        put_px(img, x, 3, collar_row3[idx])
        put_px(img, x, 4, collar_row4[idx])

    # Helper to draw one nested flared copper shade lying on its side facing forward
    def draw_nested_shade(
        cy_b: float,
        rx_b: float,
        ry_b: float,
        cy_f: float,
        rx_f: float,
        ry_f: float,
        is_front: bool,
    ) -> None:
        mask = [[False] * 32 for _ in range(32)]
        steps = 36
        for s in range(steps + 1):
            t = s / steps
            cy_t = cy_b + t * (cy_f - cy_b)
            rx_t = rx_b + t * (rx_f - rx_b)
            ry_t = ry_b + t * (ry_f - ry_b)
            for y in range(32):
                dy = (y - cy_t) / ry_t
                if abs(dy) > 1.05:
                    continue
                for x in range(32):
                    dx = (x - cx) / rx_t
                    if dx * dx + dy * dy <= 1.0:
                        mask[y][x] = True

        for y in range(32):
            for x in range(32):
                if not mask[y][x]:
                    continue
                is_edge = (
                    x == 0
                    or x == 31
                    or y == 0
                    or y == 31
                    or not mask[y - 1][x]
                    or not mask[y + 1][x]
                    or not mask[y][x - 1]
                    or not mask[y][x + 1]
                )
                if is_edge:
                    put_px(img, x, y, copper[0])
                    continue

                nx_f = (x - cx) / rx_f
                ny_f = (y - cy_f) / ry_f
                d_front = math.hypot(nx_f, ny_f)

                if d_front <= 1.0:
                    if d_front >= 0.80:
                        # Stepped rolled copper rim
                        rim_lit = -0.62 * nx_f - 0.78 * ny_f
                        if rim_lit > 0.32:
                            put_px(img, x, y, copper[5])
                        elif rim_lit > -0.05:
                            put_px(img, x, y, copper[4])
                        elif rim_lit > -0.42:
                            put_px(img, x, y, copper[3])
                        elif rim_lit > -0.72:
                            put_px(img, x, y, copper[2])
                        else:
                            put_px(img, x, y, copper[1])
                    else:
                        if not is_front:
                            # Dark nested shadow pocket inside rear/mid shade rim
                            if d_front >= 0.64 or ny_f < -0.15:
                                put_px(img, x, y, copper[0])
                            else:
                                put_px(img, x, y, copper[1])
                        else:
                            # Frontmost shade: bright silver concave reflector bowl
                            if d_front >= 0.71:
                                put_px(img, x, y, steel[0] if (nx_f + ny_f < 0.2) else steel[1])
                            else:
                                # Concave bowl shading (overhung top-left, gleaming bottom-right)
                                bx = nx_f / 0.71
                                by = ny_f / 0.71
                                br = math.hypot(bx, by)
                                concave_lit = 0.48 * bx + 0.58 * by + 0.42 * (1.0 - br * br)
                                # Diagonal metallic sheen band
                                sheen = abs(bx * 0.65 - by * 0.75 + 0.15)
                                if concave_lit < -0.22:
                                    put_px(img, x, y, steel[2])
                                elif concave_lit < 0.0:
                                    put_px(img, x, y, steel[3])
                                elif concave_lit < 0.20:
                                    put_px(img, x, y, steel[5] if sheen < 0.18 else steel[4])
                                elif concave_lit < 0.42:
                                    put_px(img, x, y, cwhite[5] if sheen < 0.16 else steel[5])
                                elif concave_lit < 0.58:
                                    put_px(img, x, y, steel[6])
                                else:
                                    put_px(img, x, y, white[6] if br > 0.35 else cwhite[5])
                else:
                    # Curved cylindrical copper bell behind the rolled rim
                    t_est = max(0.0, min(1.0, (y - (cy_b - ry_b)) / max(1.0, (cy_f - ry_f) - (cy_b - ry_b))))
                    rx_loc = rx_b + t_est * (rx_f - rx_b)
                    nx = (x - cx) / max(1.0, rx_loc)
                    if nx < -0.74:
                        put_px(img, x, y, copper[2])
                    elif nx < -0.52:
                        put_px(img, x, y, copper[4])
                    elif nx < -0.18:
                        put_px(img, x, y, copper[5])
                    elif nx < 0.16:
                        put_px(img, x, y, copper[4])
                    elif nx < 0.46:
                        put_px(img, x, y, copper[3])
                    elif nx < 0.74:
                        put_px(img, x, y, copper[2])
                    else:
                        put_px(img, x, y, copper[1])

    # Shade 3 (backmost), Shade 2 (middle), Shade 1 (frontmost) -> 3 stepped copper rims!
    draw_nested_shade(cy_b=5.4, rx_b=4.6, ry_b=2.1, cy_f=11.4, rx_f=9.4, ry_f=5.6, is_front=False)
    draw_nested_shade(cy_b=11.3, rx_b=7.6, ry_b=4.1, cy_f=15.5, rx_f=9.8, ry_f=5.9, is_front=False)
    draw_nested_shade(cy_b=15.4, rx_b=7.9, ry_b=4.3, cy_f=19.8, rx_f=10.2, ry_f=6.2, is_front=True)

    # Central recessed lamp socket inside the silver bowl (shifted slightly up in 3/4 view)
    for sx in range(14, 18):
        for sy in range(17, 20):
            put_px(img, sx, sy, steel[1])
    put_px(img, 14, 17, steel[3])
    put_px(img, 17, 19, steel[4])
    put_px(img, 15, 18, steel[0])
    put_px(img, 16, 18, steel[0])
    put_px(img, 15, 19, copper[4])  # small brass socket contact
    put_px(img, 16, 19, steel[2])

    # Extra crisp specular gleam arc inside lower-right silver bowl
    for gx, gy in [(18, 22), (19, 22), (20, 21), (21, 20), (11, 21), (12, 22)]:
        put_px(img, gx, gy, white[6])

    # 4. Front curved chock beam of the low wooden shipping cradle
    for y in range(22, 30):
        for x in range(2, 30):
            # Semicircular chock cutout hugging Shade 1's bottom rim (cy=19.8, rx=10.2, ry=6.2)
            dc = math.hypot((x - cx) / 10.5, (y - 19.8) / 6.55)
            if dc < 1.0:
                continue
            is_cut_border = dc < 1.11 and y <= 27
            if x in (2, 29) or y == 29 or (y == 22 and (x <= 6 or x >= 25)) or is_cut_border:
                put_px(img, x, y, wood[0])
            elif y in (23, 24) and (x <= 6 or x >= 25):
                # Top surface of front cradle chock shoulders
                if x < 16:
                    put_px(img, x, y, wood[6] if y == 23 and x in (3, 4) else wood[5])
                else:
                    put_px(img, x, y, wood[5] if y == 23 and x in (26, 27) else wood[4])
            elif y == 25 and (x <= 5 or x >= 26):
                put_px(img, x, y, wood[1])  # bevel seam between top and front face
            else:
                # Front vertical timber face of cradle
                if x < 11:
                    c = wood[4] if (y in (26, 27) and x % 3 != 0) else wood[3]
                elif x < 21:
                    c = wood[3] if y == 27 else wood[2]
                else:
                    c = wood[2] if y == 26 else wood[1]
                put_px(img, x, y, c)

    # Small steel corner brackets / rivets on front cradle blocks
    for bx, light_r in [(4, True), (26, False)]:
        put_px(img, bx, 26, steel[5] if light_r else steel[4])
        put_px(img, bx + 1, 26, steel[2])
        put_px(img, bx, 27, steel[2])
        put_px(img, bx + 1, 27, steel[1])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-harbor-cork-bath-stool (32x32)
# Four upright cork blocks support a scooped blue seat, with a deep notch at
# the front for a round white washbowl resting on the floor.
# ---------------------------------------------------------------------------
def build_cork_bath_stool() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(102)
    cork = PAL["cedar"]
    blue = PAL["blue"]
    white = PAL["white"]
    cwhite = PAL["coolwhite"]

    # 1. Opaque soft contact shadows under all 4 cork blocks and the floor washbowl
    draw_shadow_ellipse(img, 9.0, 20.3, 3.0, 1.3)
    draw_shadow_ellipse(img, 22.0, 20.3, 3.0, 1.3)
    draw_shadow_ellipse(img, 5.0, 27.4, 3.6, 1.4)
    draw_shadow_ellipse(img, 26.0, 27.4, 3.6, 1.4)
    draw_shadow_ellipse(img, 15.5, 28.6, 6.2, 1.9)

    def draw_cork_block(
        x0: int,
        x1: int,
        y0: int,
        y1: int,
        inner_side: str,
        base_idx: int,
        under_y: int,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    put_px(img, x, y, cork[0])
                    continue
                is_inner_bevel = (inner_side == "right" and x == x1 - 1) or (
                    inner_side == "left" and x == x0 + 1
                )
                if is_inner_bevel:
                    idx = base_idx - 1 if inner_side == "right" else min(6, base_idx + 1)
                else:
                    idx = base_idx
                    if x == x0 + 1 and inner_side == "right":
                        idx = min(6, idx + 1)
                    elif x == x1 - 1 and inner_side == "left":
                        idx = max(1, idx - 1)

                if y <= under_y:
                    idx = max(1, idx - 2)
                else:
                    # Deterministic porous cork speckles
                    n = rng.randint(0, 9)
                    if n == 0:
                        idx = max(1, idx - 1)
                    elif n == 1 and not is_inner_bevel:
                        idx = min(6, idx + 1)
                put_px(img, x, y, cork[idx])

    # 2. Rear pair of upright cork blocks (clearly visible beneath the notched seat arch)
    draw_cork_block(7, 11, 9, 20, inner_side="right", base_idx=3, under_y=11)
    draw_cork_block(20, 24, 9, 20, inner_side="left", base_idx=2, under_y=11)

    # 3. Front pair of upright cork blocks flanking the front notch
    draw_cork_block(2, 7, 13, 27, inner_side="right", base_idx=4, under_y=15)
    draw_cork_block(24, 29, 13, 27, inner_side="left", base_idx=3, under_y=15)

    # Extra crisp hand-placed cork pores on front blocks
    for px, py, ci in [
        (3, 17, 6), (4, 18, 2), (5, 21, 3), (3, 22, 6), (4, 24, 2), (5, 25, 4),
        (26, 17, 2), (27, 19, 4), (28, 21, 1), (26, 23, 4), (27, 25, 2),
        (8, 14, 2), (9, 17, 4), (22, 15, 1), (23, 18, 3),
    ]:
        put_px(img, px, py, cork[ci])

    # 4. Scooped blue seat with a deep U-shaped front notch
    for x in range(2, 30):
        # Scooped saddle back edge (higher bolsters on left/right, 2px scoop dip in middle)
        if x in (2, 29):
            y_top = 5
        elif x in (3, 28):
            y_top = 3
        elif x <= 7 or x >= 24:
            y_top = 2
        elif x <= 9 or x >= 22:
            y_top = 3
        else:
            y_top = 4

        # Deep front notch cut back into center x=8..23
        if x in (2, 29):
            y_front_top = 11
        elif x <= 7 or x >= 24:
            y_front_top = 12
        elif x in (8, 23):
            y_front_top = 11
        elif x in (9, 22):
            y_front_top = 9
        elif x in (10, 11, 20, 21):
            y_front_top = 8
        else:
            y_front_top = 7

        y_bot = y_front_top + 3

        for y in range(y_top, y_bot + 1):
            if x in (2, 29) or y in (y_top, y_bot):
                put_px(img, x, y, blue[0])
            elif y <= y_front_top:
                # Top plane of scooped saddle seat (concave shading lit from top-left)
                if x <= 6:
                    c = blue[5] if (y == y_top + 1 or y == y_front_top) else blue[4]
                elif x <= 9:
                    c = blue[4] if y == y_front_top else blue[3]
                elif x <= 14:
                    # Downward slope into center trough (tilted away from top-left light)
                    c = blue[3] if y == y_front_top else blue[2]
                elif x <= 16:
                    c = blue[4] if y == y_front_top else blue[3]
                elif x <= 19:
                    # Upward inner slope facing top-left light
                    c = blue[5] if y == y_front_top else blue[4]
                elif x <= 23:
                    c = blue[5] if y <= y_front_top - 1 else blue[4]
                elif x <= 26:
                    c = blue[4]
                else:
                    c = blue[3]
                put_px(img, x, y, c)
            else:
                # Vertical front thickness of seat & interior wall of deep front notch
                if 8 <= x <= 23:
                    if x >= 21:
                        c = blue[3] if y == y_front_top + 1 else blue[2]
                    elif x <= 10:
                        c = blue[1]
                    else:
                        c = blue[2] if y == y_front_top + 1 else blue[1]
                else:
                    if x < 16:
                        c = blue[3] if y == y_front_top + 1 else blue[2]
                    else:
                        c = blue[2] if y == y_front_top + 1 else blue[1]
                put_px(img, x, y, c)

    # Clean dark outline along vertical step walls of the deep front notch
    for x in (8, 9, 22, 23):
        for y in range(8, 15):
            if img.getpixel((x, y))[3] == 255:
                for nx in (x - 1, x + 1):
                    if 8 <= nx <= 23 and img.getpixel((nx, y))[3] == 0:
                        put_px(img, x, y, blue[0])

    # 5. Round white washbowl resting on the floor inside the front notch
    bcx = 15.5
    bcy_rim = 21.3
    rx_rim = 5.7
    ry_rim = 2.9

    bowl_mask = [[False] * 32 for _ in range(32)]
    for y in range(18, 30):
        for x in range(9, 23):
            d_top = math.hypot((x - bcx) / rx_rim, (y - bcy_rim) / ry_rim)
            if d_top <= 1.0:
                bowl_mask[y][x] = True
            elif 21 <= y <= 28:
                # Rounded lower basin tapering smoothly to floor base at y=28
                t = (y - bcy_rim) / (28.3 - bcy_rim)
                if 0.0 <= t <= 1.0:
                    w_t = rx_rim * math.sqrt(max(0.0, 1.0 - 0.58 * t * t))
                    if abs(x - bcx) <= w_t:
                        bowl_mask[y][x] = True

    for y in range(18, 30):
        for x in range(9, 23):
            if not bowl_mask[y][x]:
                continue
            is_edge = (
                not bowl_mask[y - 1][x]
                or not bowl_mask[y + 1][x]
                or not bowl_mask[y][x - 1]
                or not bowl_mask[y][x + 1]
            )
            if is_edge:
                put_px(img, x, y, white[0])
                continue

            nx = (x - bcx) / rx_rim
            ny = (y - bcy_rim) / ry_rim
            d_top = math.hypot(nx, ny)

            if d_top <= 0.98 and y <= 24:
                if d_top >= 0.72:
                    # Rolled porcelain rim of washbowl
                    put_px(img, x, y, white[6] if (nx + ny < 0.35) else white[5])
                else:
                    # Concave bowl interior (shadowed under top-left lip, lit on bottom-right wall)
                    in_lit = 0.52 * nx + 0.62 * ny
                    if in_lit < -0.20:
                        put_px(img, x, y, cwhite[1])
                    elif in_lit < 0.02:
                        put_px(img, x, y, cwhite[2])
                    elif in_lit < 0.22:
                        put_px(img, x, y, cwhite[4])
                    else:
                        put_px(img, x, y, cwhite[5] if in_lit < 0.42 else white[6])
            else:
                # Convex rounded white exterior belly of washbowl
                vy = (y - 22.0) / 6.0
                ext_lit = -0.65 * nx - 0.35 * vy
                if ext_lit > 0.28:
                    put_px(img, x, y, white[6])
                elif ext_lit > 0.05:
                    put_px(img, x, y, white[5])
                elif ext_lit > -0.20:
                    put_px(img, x, y, white[4])
                elif ext_lit > -0.45:
                    put_px(img, x, y, white[3])
                else:
                    put_px(img, x, y, white[2] if y < 27 else cwhite[1])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-harbor-orange-crate-sack (32x32)
# A coarse tan cargo net cinches three pale ribbed melons into a triangular
# load, with the tied neck folded over the top and the two lower fruits
# bulging outward.
# ---------------------------------------------------------------------------
def build_orange_crate_sack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    melon = PAL["midori"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    tan = PAL["cedar"]
    cord = PAL["wood"]

    # 1. Opaque soft contact shadow beneath the two bulging lower fruits
    draw_shadow_ellipse(img, 9.4, 28.4, 5.8, 1.8)
    draw_shadow_ellipse(img, 21.8, 28.4, 5.8, 1.8)
    draw_shadow_ellipse(img, 15.6, 28.0, 4.2, 1.5)

    melon_owner = [[0] * 32 for _ in range(32)]
    melon_shade = [[-1] * 32 for _ in range(32)]
    melon_outline = [[False] * 32 for _ in range(32)]

    # Palette ramp for pale ribbed melons (dark outline -> sage ribs -> pale celadon/cream lobes)
    melon_ramp = [
        melon[0],  # 0: darkest outline
        melon[1],  # 1: deep crevice
        melon[2],  # 2: dark rib shadow
        melon[3],  # 3: mid rib groove
        melon[4],  # 4: shaded rind
        melon[5],  # 5: mid-pale rind
        melon[6],  # 6: pale rind
        melon[7],  # 7: bright pale celadon rind
        cream[5],  # 8: warm pale cream highlight
        cream[6],  # 9: specular cream gleam
    ]

    def draw_ribbed_melon(
        melon_id: int,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        pole_dx: float,
        pole_dy: float,
        num_ribs: int,
    ) -> None:
        mask = [[False] * 32 for _ in range(32)]
        for y in range(32):
            for x in range(32):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                theta = math.atan2(dy - pole_dy, dx - pole_dx)
                lobe = 0.5 + 0.5 * math.cos(num_ribs * theta)
                r_lim = 0.97 + 0.05 * lobe
                if math.hypot(dx, dy) <= r_lim:
                    mask[y][x] = True

        for y in range(32):
            for x in range(32):
                if not mask[y][x]:
                    continue
                is_edge = (
                    x == 0
                    or x == 31
                    or y == 0
                    or y == 31
                    or not mask[y - 1][x]
                    or not mask[y + 1][x]
                    or not mask[y][x - 1]
                    or not mask[y][x + 1]
                )
                melon_owner[y][x] = melon_id
                if is_edge:
                    melon_outline[y][x] = True
                    melon_shade[y][x] = 0
                    put_px(img, x, y, melon_ramp[0])
                    continue

                melon_outline[y][x] = False
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                r = min(1.0, math.hypot(dx, dy))
                nz = math.sqrt(max(0.0, 1.0 - r * r))

                theta = math.atan2(dy - pole_dy, dx - pole_dx)
                rib_cos = math.cos(num_ribs * theta)
                pole_dist = math.hypot(dx - pole_dx, dy - pole_dy)

                # Top-left 3D spherical lighting
                lit = -0.52 * dx - 0.56 * dy + 0.64 * nz
                if lit < -0.15:
                    s_idx = 3
                elif lit < 0.05:
                    s_idx = 4
                elif lit < 0.24:
                    s_idx = 5
                elif lit < 0.44:
                    s_idx = 6
                elif lit < 0.64:
                    s_idx = 7
                elif lit < 0.79:
                    s_idx = 8
                else:
                    s_idx = 9

                # Crisp meridian rib grooves and plump segment crests
                if pole_dist > 0.16:
                    if rib_cos < -0.68:
                        s_idx = max(2, s_idx - 2)
                    elif rib_cos > 0.75 and s_idx >= 5:
                        s_idx = min(9, s_idx + 1)

                melon_shade[y][x] = s_idx
                put_px(img, x, y, melon_ramp[s_idx])

        # Small dry stem/blossom crown scar at the pole
        px = int(round(cx + pole_dx * rx))
        py = int(round(cy + pole_dy * ry))
        put_px(img, px, py, straw[3])
        put_px(img, px + 1, py, straw[1])

    # 2. Two lower pale ribbed melons bulging outward to left (x=2) and right (x=29)
    draw_ribbed_melon(1, cx=9.0, cy=21.2, rx=7.1, ry=6.5, pole_dx=-0.28, pole_dy=-0.26, num_ribs=8)
    draw_ribbed_melon(2, cx=22.2, cy=21.2, rx=7.1, ry=6.5, pole_dx=0.28, pole_dy=-0.26, num_ribs=8)

    # Ambient occlusion shadow where the top melon nests onto the lower pair
    for y in range(14, 21):
        for x in range(8, 24):
            if melon_owner[y][x] in (1, 2) and not melon_outline[y][x]:
                d_occ = math.hypot((x - 15.6) / 7.2, (y - 13.4) / 6.3)
                if d_occ <= 1.0:
                    s_new = max(2, melon_shade[y][x] - 2)
                    melon_shade[y][x] = s_new
                    put_px(img, x, y, melon_ramp[s_new])

    # 3. Third pale ribbed melon nested on top to form the triangular load
    draw_ribbed_melon(3, cx=15.6, cy=12.5, rx=6.3, ry=5.6, pole_dx=-0.08, pole_dy=-0.38, num_ribs=8)

    # 4. Coarse tan cargo net cinching the three melons into a triangular load
    def sample_thin_bezier(
        p0: tuple[float, float],
        p1: tuple[float, float],
        p2: tuple[float, float],
    ) -> list[tuple[int, int]]:
        pts: list[tuple[int, int]] = []
        steps = 80
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            pt = (int(round(bx)), int(round(by)))
            if not pts or pts[-1] != pt:
                if (
                    len(pts) >= 2
                    and abs(pt[0] - pts[-2][0]) == 1
                    and abs(pt[1] - pts[-2][1]) == 1
                ):
                    pts.pop()
                pts.append(pt)
        return pts

    # Family A (sweeping top-right to bottom-left) & Family B (top-left to bottom-right)
    # Note how outer taut cords bridge y=6..17 into a triangle while lower melons bulge past x=3 & x=28!
    curves_a = [
        ((13.2, 5.8), (7.5, 11.2), (3.8, 21.5)),   # Taut left triangular side cinch cord
        ((14.4, 5.8), (11.2, 12.2), (5.2, 24.8)),
        ((15.8, 6.0), (15.5, 15.5), (9.8, 27.0)),
        ((17.4, 6.4), (20.2, 16.5), (16.8, 26.5)),
        ((21.2, 11.2), (24.5, 18.8), (21.5, 27.0)),
    ]
    curves_b = [
        ((17.6, 5.8), (23.5, 11.2), (27.4, 21.5)), # Taut right triangular side cinch cord
        ((16.4, 5.8), (19.8, 12.2), (26.0, 24.8)),
        ((15.0, 6.0), (15.7, 15.5), (21.4, 27.0)),
        ((13.6, 6.4), (11.0, 16.5), (14.4, 26.5)),
        ((10.0, 11.2), (6.8, 18.8), (9.8, 27.0)),
    ]
    # Bottom cradle loops under the two bulging lower fruits
    curves_extra = [
        ((3.8, 21.5), (7.5, 27.0), (14.5, 26.2)),
        ((27.4, 21.5), (23.5, 27.0), (16.7, 26.2)),
    ]

    set_a: set[tuple[int, int]] = set()
    set_b: set[tuple[int, int]] = set()
    taut_bridge: set[tuple[int, int]] = set()

    for idx, (p0, p1, p2) in enumerate(curves_a):
        pts = sample_thin_bezier(p0, p1, p2)
        for pt in pts:
            set_a.add(pt)
            if idx == 0:
                taut_bridge.add(pt)

    for idx, (p0, p1, p2) in enumerate(curves_b):
        pts = sample_thin_bezier(p0, p1, p2)
        for pt in pts:
            set_b.add(pt)
            if idx == 0:
                taut_bridge.add(pt)

    for p0, p1, p2 in curves_extra:
        for pt in sample_thin_bezier(p0, p1, p2):
            set_a.add(pt)

    all_net = set_a | set_b

    # Filter net pixels to valid load surface + taut triangular side bridge cords
    valid_net: set[tuple[int, int]] = set()
    for x, y in all_net:
        if 0 <= x < 32 and 6 <= y <= 28:
            if melon_owner[y][x] > 0 or (x, y) in taut_bridge:
                valid_net.add((x, y))

    # Outline taut side bridge cords where they cross open air between top & lower melons
    for x, y in sorted(valid_net):
        if melon_owner[y][x] == 0:
            out_x = x - 1 if x < 16 else x + 1
            if 0 <= out_x < 32 and melon_owner[y][out_x] == 0 and (out_x, y) not in valid_net:
                put_px(img, out_x, y, tan[0])

    # Pinch indentation shadow on melon rind directly beneath rope strands
    for x, y in valid_net:
        for px, py in [(x, y + 1), (x + 1, y + 1)]:
            if (
                0 <= px < 32
                and 0 <= py < 32
                and (px, py) not in valid_net
                and melon_owner[py][px] > 0
                and not melon_outline[py][px]
            ):
                s_pinch = max(2, melon_shade[py][px] - 1)
                put_px(img, px, py, melon_ramp[s_pinch])

    # Render coarse tan rope strands and diamond-crossing knots
    for x, y in sorted(valid_net):
        is_knot = (x, y) in set_a and (
            (x, y) in set_b
            or (x + 1, y) in set_b
            or (x - 1, y) in set_b
            or (x, y + 1) in set_b
        )
        # Top-left lighting across the triangular load
        rope_lit = -0.55 * ((x - 15.6) / 12.0) - 0.55 * ((y - 17.0) / 11.0)
        if rope_lit > 0.30:
            r_idx = 5
        elif rope_lit > 0.02:
            r_idx = 4
        elif rope_lit > -0.26:
            r_idx = 3
        else:
            r_idx = 2

        if is_knot:
            r_idx = min(6, r_idx + 1)
        if melon_outline[y][x] and ((x <= 3) or (x >= 28) or (y >= 27)):
            r_idx = 0
        put_px(img, x, y, tan[r_idx])

    # Bright bulge highlights inside open mesh diamonds on the three melons
    for bx, by in [
        (13, 10), (14, 10), (12, 13), (16, 11),
        (5, 18), (6, 18), (5, 19), (8, 20), (7, 21), (3, 20), (4, 21),
        (19, 19), (20, 19), (23, 18), (28, 20),
    ]:
        if (bx, by) not in valid_net and melon_owner[by][bx] > 0 and not melon_outline[by][bx]:
            put_px(img, bx, by, cream[6] if bx < 18 else melon[7])

    # 5. Tied neck cinched tight and folded over the top toward the right
    # Cast shadow from folded neck onto upper-right shoulder of top melon
    for sx, sy in [(18, 7), (19, 7), (20, 7), (19, 8), (20, 8), (21, 8)]:
        if melon_owner[sy][sx] == 3 and not melon_outline[sy][sx]:
            put_px(img, sx, sy, melon[2])

    # Gathered tan net collar rising off the top melon into the tie (y=6..7)
    collar_pixels = [
        (12, 7, tan[0]), (13, 7, tan[5]), (14, 7, tan[4]), (15, 7, tan[2]),
        (16, 7, tan[4]), (17, 7, tan[3]), (18, 7, tan[0]),
    ]
    for px, py, col in collar_pixels:
        put_px(img, px, py, col)

    # Folded-over coarse tan net crest arching over the top and drooping right (y=1..7)
    neck_rows = {
        1: [
            (14, tan[0]), (15, tan[0]), (16, tan[0]), (17, tan[0]),
            (18, tan[0]), (19, tan[0]), (20, tan[0]),
        ],
        2: [
            (13, tan[0]), (14, tan[6]), (15, tan[6]), (16, tan[5]),
            (17, tan[3]), (18, tan[5]), (19, tan[5]), (20, tan[4]),
            (21, tan[0]), (22, tan[0]),
        ],
        3: [
            (12, tan[0]), (13, tan[5]), (14, tan[5]), (15, tan[3]),
            (16, tan[5]), (17, tan[4]), (18, tan[2]), (19, tan[4]),
            (20, tan[4]), (21, tan[3]), (22, tan[2]), (23, tan[0]),
        ],
        4: [
            (12, tan[0]), (13, tan[4]), (14, tan[4]), (15, tan[2]),
            (16, tan[4]), (17, tan[0]), (18, tan[0]), (19, tan[4]),
            (20, tan[1]), (21, tan[4]), (22, tan[3]), (23, tan[2]), (24, tan[0]),
        ],
        5: [
            (19, tan[0]), (20, tan[3]), (21, tan[1]), (22, tan[4]),
            (23, tan[2]), (24, tan[0]),
        ],
        6: [
            (20, tan[0]), (21, tan[3]), (22, tan[0]), (23, tan[3]), (24, tan[0]),
        ],
        7: [
            (21, tan[0]), (23, tan[0]),
        ],
    }
    for py, entries in neck_rows.items():
        for px, col in entries:
            put_px(img, px, py, col)

    # Tight dark-brown binding rope & knot cinching the neck at y=5..6
    cinch_pixels = [
        (11, 5, cord[0]), (12, 5, cord[5]), (13, 5, cord[6]), (14, 5, cord[5]),
        (15, 5, cord[4]), (16, 5, cord[3]), (17, 5, cord[2]), (18, 5, cord[0]),
        (10, 6, cord[0]), (11, 6, cord[4]), (12, 6, cord[3]), (13, 6, cord[5]),
        (14, 6, cord[4]), (15, 6, cord[3]), (16, 6, cord[2]), (17, 6, cord[1]), (18, 6, cord[0]),
        (10, 7, cord[0]), (11, 7, cord[2]), (11, 8, cord[0]),
    ]
    for px, py, col in cinch_pixels:
        put_px(img, px, py, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 size, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is outside locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-cargo-lamp-shades": build_cargo_lamp_shades(),
        "fa-harbor-cork-bath-stool": build_cork_bath_stool(),
        "fa-harbor-orange-crate-sack": build_orange_crate_sack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()