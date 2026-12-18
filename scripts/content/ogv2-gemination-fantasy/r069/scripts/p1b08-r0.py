import math
import os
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_ballast_sandglass_bench() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    teak = PAL["floorwood"]
    cedar = PAL["cedar"]
    brass = PAL["yellow"]
    glass = PAL["glass"]
    sand = PAL["orange"]
    shadow = PAL["asphalt"]

    # Ground contact shadows beneath both squat sandglasses
    for cx in (13, 34):
        hline(img, cx - 7, cx + 7, 29, shadow[1])
        hline(img, cx - 6, cx + 6, 30, shadow[1])
        hline(img, cx - 4, cx + 4, 30, shadow[0])
    hline(img, 19, 28, 29, shadow[1])

    def draw_squat_sandglass(cx: int, right_unit: bool) -> None:
        # Upper brass mounting plate tucked beneath tabletop
        for y in (12, 13, 14):
            hline(img, cx - 7, cx + 7, y, brass[1])
            put_px(img, cx - 7, y, brass[0])
            put_px(img, cx + 7, y, brass[0])
            put_px(img, cx - 6, y, brass[3] if not right_unit else brass[2])
            put_px(img, cx - 5, y, brass[2])

        # Bulb half-widths per row (squat double-bulb hourglass y=14..26)
        bulb_hw = {
            14: 5,
            15: 5,
            16: 5,
            17: 5,
            18: 4,
            19: 3,
            20: 1,
            21: 3,
            22: 4,
            23: 5,
            24: 5,
            25: 5,
            26: 4,
        }

        for y, hw in bulb_hw.items():
            x0, x1 = cx - hw, cx + hw
            for x in range(x0, x1 + 1):
                dx = x - cx
                if x == x0:
                    put_px(img, x, y, glass[1])
                elif x == x1:
                    put_px(img, x, y, glass[0])
                else:
                    # Glass interior background before sand fill
                    if dx < 0:
                        put_px(img, x, y, glass[3] if y > 15 else glass[2])
                    else:
                        put_px(img, x, y, glass[2] if dx <= 1 else glass[1])

            # Amber sand in upper bulb (visible directly under bare front edge y=16..19)
            if y in (16, 17, 18, 19):
                for x in range(x0 + 1, x1):
                    dx = x - cx
                    if y == 16 and abs(dx) <= 1:
                        # Subtle central funnel depression at top of upper amber sand
                        put_px(img, x, y, sand[2])
                    elif y == 16:
                        put_px(img, x, y, sand[4] if dx < 0 else sand[3])
                    else:
                        if dx <= -2:
                            put_px(img, x, y, sand[5] if y == 17 else sand[4])
                        elif dx <= 0:
                            put_px(img, x, y, sand[4])
                        elif dx <= 2:
                            put_px(img, x, y, sand[3])
                        else:
                            put_px(img, x, y, sand[2])

            # Falling amber sand stream through waist and upper cone peak
            if y == 20:
                put_px(img, cx, y, sand[5])
            elif y == 21:
                put_px(img, cx, y, sand[5])
                put_px(img, cx - 1, y, glass[5])
            elif y == 22:
                put_px(img, cx - 1, y, sand[5])
                put_px(img, cx, y, sand[4])
                put_px(img, cx + 1, y, sand[3])
                put_px(img, cx - 3, y, glass[6])
            elif y in (23, 24, 25, 26):
                # Conical mound of amber sand filling lower bulb
                sand_hw = 2 if y == 23 else (hw - 1)
                for x in range(cx - sand_hw, cx + sand_hw + 1):
                    dx = x - cx
                    if dx <= -2:
                        put_px(img, x, y, sand[5] if y <= 24 else sand[4])
                    elif dx <= 0:
                        put_px(img, x, y, sand[4])
                    elif dx <= 2:
                        put_px(img, x, y, sand[3])
                    else:
                        put_px(img, x, y, sand[2] if y <= 25 else sand[1])

            # Crisp glass specular highlights on left bulb wall
            if y in (15, 16) and hw >= 5:
                put_px(img, cx - 4, y, glass[5])
            if y in (23, 24) and hw >= 5:
                put_px(img, cx - 4, y, glass[5])

        # Squat outer brass tie-pillars flanking each sandglass
        for y in range(14, 27):
            # Left pillar
            put_px(img, cx - 7, y, brass[0])
            put_px(img, cx - 6, y, brass[4] if y > 15 else brass[2])
            # Right pillar
            put_px(img, cx + 6, y, brass[2] if y > 15 else brass[1])
            put_px(img, cx + 7, y, brass[0])
            # Center brass knop turnings at waist row y=20
            if y == 20:
                put_px(img, cx - 6, y, brass[5])
                put_px(img, cx - 5, y, brass[3])
                put_px(img, cx + 5, y, brass[2])
                put_px(img, cx + 6, y, brass[3])

        # Broad squat brass base plate (y=26..29)
        hline(img, cx - 6, cx + 6, 26, brass[0])
        hline(img, cx - 5, cx - 1, 26, brass[3])
        hline(img, cx, cx + 5, 26, brass[2])

        hline(img, cx - 7, cx + 7, 27, brass[3])
        put_px(img, cx - 7, 27, brass[0])
        put_px(img, cx - 6, 27, brass[5])
        put_px(img, cx - 5, 27, brass[4])
        put_px(img, cx - 4, 27, brass[4])
        put_px(img, cx + 5, 27, brass[2])
        put_px(img, cx + 6, 27, brass[1])
        put_px(img, cx + 7, 27, brass[0])

        hline(img, cx - 7, cx + 7, 28, brass[2])
        put_px(img, cx - 7, 28, brass[0])
        put_px(img, cx - 6, 28, brass[4])
        put_px(img, cx - 5, 28, brass[3])
        put_px(img, cx + 5, 28, brass[1])
        put_px(img, cx + 6, 28, brass[1])
        put_px(img, cx + 7, 28, brass[0])

        hline(img, cx - 5, cx + 5, 29, brass[0])

    draw_squat_sandglass(13, right_unit=False)
    draw_squat_sandglass(34, right_unit=True)

    # Broad oval teak tabletop (top surface y=1..12 + 3px bare front edge y..15)
    def in_top(x: int, y: int) -> bool:
        if x < 2 or x > 45 or y < 1 or y > 12:
            return False
        dx = (x - 23.5) / 21.6
        dy = (y - 6.5) / 5.6
        return (dx * dx + dy * dy) <= 1.0

    def in_edge(x: int, y: int) -> bool:
        if in_top(x, y):
            return False
        return in_top(x, y - 1) or in_top(x, y - 2) or in_top(x, y - 3)

    def in_table(x: int, y: int) -> bool:
        return in_top(x, y) or in_edge(x, y)

    # Subtle 1px cast shadow right beneath bare front edge onto sandglasses
    for y in range(1, h - 1):
        for x in range(w):
            if in_table(x, y) and not in_table(x, y + 1):
                r, g, b, a = img.getpixel((x, y + 1))
                if a == 255:
                    if (r, g, b) in {(c[0], c[1], c[2]) for c in sand}:
                        put_px(img, x, y + 1, sand[2])
                    elif (r, g, b) in {(c[0], c[1], c[2]) for c in glass}:
                        put_px(img, x, y + 1, glass[1])
                    elif (r, g, b) in {(c[0], c[1], c[2]) for c in brass}:
                        put_px(img, x, y + 1, brass[1])

    # Render top oval teak surface
    for y in range(1, 16):
        for x in range(2, 46):
            if in_top(x, y):
                is_outer = (
                    not in_top(x - 1, y)
                    or not in_top(x + 1, y)
                    or not in_top(x, y - 1)
                )
                is_front_lip = not in_top(x, y + 1)
                if is_outer and not is_front_lip:
                    put_px(img, x, y, teak[0])
                elif is_outer and is_front_lip:
                    put_px(img, x, y, teak[0])
                elif is_front_lip:
                    # Crisp lit front bevel of bare teak top plane
                    if x < 18:
                        put_px(img, x, y, cedar[6])
                    elif x < 33:
                        put_px(img, x, y, teak[5])
                    else:
                        put_px(img, x, y, teak[4])
                else:
                    # Directional top-left lit teak planks
                    light_val = (x - 2) * 0.55 + (y - 1) * 1.4
                    if light_val < 11:
                        col = teak[5]
                    elif light_val < 24:
                        col = teak[4]
                    else:
                        col = teak[3]

                    # Teak plank seams & grain streaks
                    if y in (5, 9):
                        col = teak[3] if x < 28 else teak[2]
                    elif y in (6, 10) and 6 <= x <= 32:
                        col = teak[5] if x < 20 else teak[4]
                    elif (y == 3 and 12 <= x <= 18) or (y == 7 and 27 <= x <= 34):
                        col = teak[3]
                    put_px(img, x, y, col)

            elif in_edge(x, y):
                is_bottom_or_side = (
                    not in_table(x - 1, y)
                    or not in_table(x + 1, y)
                    or not in_table(x, y + 1)
                )
                if is_bottom_or_side:
                    put_px(img, x, y, teak[0])
                else:
                    # Bare carved teak front thickness shading
                    if x < 11:
                        col = teak[4]
                    elif x < 27:
                        col = teak[3]
                    elif x < 38:
                        col = teak[2]
                    else:
                        col = teak[1]
                    # Subtle end-grain vertical variations on bare edge
                    if x in (9, 17, 25, 33) and in_edge(x, y - 1):
                        col = teak[2] if x >= 25 else teak[4]
                    put_px(img, x, y, col)

    # Flush brass dowel pins over both sandglass pillars on tabletop
    for px, py in ((11, 7), (15, 7), (32, 7), (36, 7)):
        put_px(img, px, py, brass[4] if px < 24 else brass[3])

    # Small draw call usage verification (keeps draw referenced cleanly)
    draw.point((11, 7), fill=brass[5])

    return img


def draw_skiff_shaped_dough_trough() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    blue = PAL["blue"]
    white = PAL["white"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    shadow = PAL["asphalt"]

    # Ground contact shadows under the two flat feet
    for fx0, fx1 in ((8, 19), (28, 39)):
        hline(img, fx0, fx1, 29, shadow[1])
        hline(img, fx0 + 2, fx1 - 2, 29, shadow[0])

    # Two sturdy flat wooden feet (drawn before hull so curved hull belly nests into them)
    def draw_flat_foot(x0: int, x1: int, shaded_side: bool) -> None:
        # Upper cradle neck (y=22..25)
        for y in range(22, 26):
            for x in range(x0 + 2, x1 - 1):
                if x == x0 + 2 or x == x1 - 2:
                    put_px(img, x, y, wood[0])
                elif x < (x0 + x1) // 2:
                    put_px(img, x, y, wood[4] if not shaded_side else wood[3])
                else:
                    put_px(img, x, y, wood[2])

        # Wide flat foot pad (y=26..28)
        hline(img, x0, x1, 26, wood[0])
        put_px(img, x0 + 1, 26, wood[5] if not shaded_side else wood[4])
        put_px(img, x1 - 1, 26, wood[3] if not shaded_side else wood[2])

        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                put_px(img, x, 27, wood[0])
            elif x <= x0 + 3:
                put_px(img, x, 27, wood[4] if not shaded_side else wood[3])
            elif x <= x1 - 3:
                put_px(img, x, 27, wood[3] if not shaded_side else wood[2])
            else:
                put_px(img, x, 27, wood[2] if not shaded_side else wood[1])

        hline(img, x0, x1, 28, wood[0])

    draw_flat_foot(9, 19, shaded_side=False)
    draw_flat_foot(28, 38, shaded_side=True)

    # Compute skiff trough curves across x = 1..46 (two pointed ends)
    y_back = {}
    y_front = {}
    y_bot = {}

    for x in range(1, 47):
        u = abs(x - 23.5) / 22.5
        if x in (1, 46):
            y_back[x] = 9
            y_front[x] = 9
            y_bot[x] = 10
        else:
            ym = 10.8 - 1.8 * (u * u)
            oh = 5.4 * ((1.0 - u * u) ** 0.72)
            yb = int(round(ym - oh))
            yf = int(round(ym + oh))
            hh = 8.2 * ((1.0 - (u ** 2.6)) ** 0.55)
            ybt = int(round(yf + max(1.0, hh)))
            y_back[x] = yb
            y_front[x] = yf
            y_bot[x] = ybt

    # 1. Open wooden skiff belly interior (visible especially near both pointed ends)
    for x in range(2, 46):
        yb = y_back[x]
        yf = y_front[x]
        put_px(img, x, yb, blue[0])
        if yb + 1 <= yf - 1:
            # Blue back gunwale inner top edge
            put_px(img, x, yb + 1, blue[4] if x < 26 else blue[3])
        for y in range(yb + 2, yf):
            # Unpainted warm wood interior of trough
            if x in (7, 40):
                # Skiff interior ribs near bow and stern
                put_px(img, x, y, wood[1])
            elif y == yb + 2:
                put_px(img, x, y, wood[2])
            else:
                put_px(img, x, y, cedar[3] if x > 24 else cedar[2])

    # 2. Plump mound of pale dough rising in open belly (x=9..38)
    lobes = [
        (23.5, 10.2, 9.6, 7.3),
        (15.2, 10.8, 6.4, 5.4),
        (31.8, 10.8, 6.4, 5.4),
    ]

    def dough_field(px: int, py: int) -> tuple[float, int]:
        best = 99.0
        best_idx = 0
        for idx, (lx, ly, rx, ry) in enumerate(lobes):
            d = ((px - lx) / rx) ** 2 + ((py - ly) / ry) ** 2
            if d < best:
                best = d
                best_idx = idx
        return best, best_idx

    dough_mask = set()
    for x in range(9, 39):
        max_y = y_front[x] - 1
        for y in range(3, max_y + 1):
            d, _ = dough_field(x, y)
            if d <= 1.0:
                dough_mask.add((x, y))

    for (x, y) in sorted(dough_mask):
        above_rim = y <= y_back[x] + 1
        is_top_or_side_edge = (
            (x - 1, y) not in dough_mask
            or (x + 1, y) not in dough_mask
            or (x, y - 1) not in dough_mask
        )
        if is_top_or_side_edge and above_rim:
            # Own ramp dark outline where dough rises above back rim
            put_px(img, x, y, cream[1] if x < 30 else cream[0])
        elif is_top_or_side_edge:
            # Soft contact edge against wooden trough belly
            put_px(img, x, y, cream[2])
        else:
            # Soft billowy 3D shading with top-left light and lobe creases
            d0 = ((x - 23.5) / 9.6) ** 2 + ((y - 10.2) / 7.3) ** 2
            d1 = ((x - 15.2) / 6.4) ** 2 + ((y - 10.8) / 5.4) ** 2
            d2 = ((x - 31.8) / 6.4) ** 2 + ((y - 10.8) / 5.4) ** 2

            # Subtle crease folds where side lobes tuck into central dome
            is_left_crease = 17 <= x <= 18 and y >= 7 and abs(d0 - d1) < 0.22
            is_right_crease = 29 <= x <= 30 and y >= 7 and abs(d0 - d2) < 0.22

            if is_left_crease or is_right_crease:
                col = cream[3]
            elif y >= y_front[x] - 2:
                col = cream[3] if x < 28 else cream[2]
            else:
                shade_score = (x - 10) * 0.45 + (y - 3) * 1.15
                if shade_score < 8.5:
                    col = cream[6]
                elif shade_score < 14.5:
                    col = cream[5]
                elif shade_score < 19.5:
                    col = cream[4]
                else:
                    col = cream[3]
            put_px(img, x, y, col)

    # Extra floury specular puffs on top-left of each dough lobe
    for px, py in ((13, 8), (14, 7), (15, 7), (20, 5), (21, 5), (22, 5), (19, 6), (29, 7), (30, 7)):
        if (px, py) in dough_mask:
            put_px(img, px, py, cream[6])

    # 3. Front painted blue wooden hull, pointed ends, gunwale lip, and white front stripe
    for x in range(1, 47):
        yf = y_front[x]
        ybt = y_bot[x]

        if x in (1, 46):
            # Sharp pointed bow/stern stem caps
            put_px(img, x, 9, blue[0])
            put_px(img, x, 10, blue[0])
            continue

        hull_span = ybt - yf
        stripe_y0 = yf + max(2, int(round(hull_span * 0.38)))
        stripe_h = 2 if 7 <= x <= 40 else (1 if 4 <= x <= 43 else 0)
        stripe_rows = set(range(stripe_y0, stripe_y0 + stripe_h))

        for y in range(yf, ybt + 1):
            # Check if pixel lies on diagonal stem post or bottom hull outline
            left_exposed = (x == 2) or (y > y_bot.get(x - 1, -1))
            right_exposed = (x == 45) or (y > y_bot.get(x + 1, -1))

            if y == ybt or left_exposed or right_exposed:
                if y in stripe_rows and 4 <= x <= 43 and y != ybt:
                    put_px(img, x, y, white[0])
                else:
                    put_px(img, x, y, blue[0])
            elif y == yf:
                # Crisp lit front gunwale rim
                if x < 18:
                    put_px(img, x, y, blue[5])
                elif x < 35:
                    put_px(img, x, y, blue[4])
                else:
                    put_px(img, x, y, blue[3])
            elif y in stripe_rows:
                # Crisp white painted front stripe curving along skiff hull
                if x < 16:
                    wcol = white[6] if y == stripe_y0 else white[5]
                elif x < 31:
                    wcol = white[5] if y == stripe_y0 else white[4]
                elif x < 39:
                    wcol = white[4] if y == stripe_y0 else white[3]
                else:
                    wcol = white[2]
                put_px(img, x, y, wcol)
            else:
                # Blue painted wooden planks with lapstrake plank seam shading
                if y == yf + 1:
                    # Slight shadow directly under projecting gunwale lip
                    col = blue[3] if x < 24 else (blue[2] if x < 38 else blue[1])
                elif stripe_h > 0 and y == stripe_y0 + stripe_h:
                    # Subtle wooden plank lap seam directly under white stripe
                    col = blue[2] if x < 30 else blue[1]
                else:
                    if x < 13:
                        col = blue[4] if y < stripe_y0 else blue[3]
                    elif x < 31:
                        col = blue[3] if y < stripe_y0 else blue[2]
                    elif x < 40:
                        col = blue[2]
                    else:
                        col = blue[1]
                put_px(img, x, y, col)

    return img


def draw_sea_chest_accordion_file() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = PAL["wood"]
    brass = PAL["yellow"]
    blue = PAL["blue"]
    shadow = PAL["asphalt"]

    # Ground contact shadow (y=30)
    hline(img, 3, 28, 30, shadow[1])
    hline(img, 5, 26, 30, shadow[0])

    # 1. Open back chest lid top edge with brass corners (y=1..3, x=5..26)
    hline(img, 8, 23, 1, wood[0])
    hline(img, 5, 7, 1, brass[0])
    hline(img, 24, 26, 1, brass[0])

    # Row y=2: wooden lid rim + upper brass corner mounts
    put_px(img, 5, 2, brass[0])
    put_px(img, 6, 2, brass[5])
    put_px(img, 7, 2, brass[4])
    hline(img, 8, 15, 2, wood[4])
    hline(img, 16, 23, 2, wood[3])
    put_px(img, 24, 2, brass[3])
    put_px(img, 25, 2, brass[2])
    put_px(img, 26, 2, brass[0])

    # Row y=3: dark open lid cavity + brass corner side drops
    put_px(img, 5, 3, brass[0])
    put_px(img, 6, 3, brass[3])
    hline(img, 7, 24, 3, blue[0])
    put_px(img, 25, 3, brass[1])
    put_px(img, 26, 3, brass[0])

    # 2. Fan of FIVE stiff blue chart pockets (y=3..17)
    # Each pocket has: staggered raised tab, bright stiff rim flaring outward
    # in accordion side gussets, shaded pocket wall, and deep navy pocket slot.
    pockets = [
        # (rim_y, x_left, x_right, tab_x0, tab_x1)
        (4, 5, 26, 7, 10),
        (7, 4, 27, 11, 14),
        (10, 4, 27, 15, 18),
        (13, 3, 28, 19, 22),
        (16, 3, 28, 23, 26),
    ]

    for idx, (ry, xl, xr, tx0, tx1) in enumerate(pockets):
        # Dark open pocket slot row above rim (ry - 1), with raised stiff tab
        if idx > 0:
            prev_xl = xl + 1
            prev_xr = xr - 1
            hline(img, prev_xl, prev_xr, ry - 1, blue[0])
            for x in range(prev_xl + 1, prev_xr):
                if x < tx0 - 1 or x > tx1 + 1:
                    put_px(img, x, ry - 1, blue[1])

        # Staggered raised tab for this pocket (framed by dark blue[0])
        for x in range(tx0, tx1 + 1):
            tcol = blue[5] if x < 21 else blue[4]
            put_px(img, x, ry - 1, tcol)
        if idx == 0:
            # Ensure dark crease directly above Tab 1 on lid underside
            hline(img, tx0, tx1, 2, wood[1])

        # Stiff top rim of chart pocket (flaring out to accordion gusset peaks)
        put_px(img, xl, ry, blue[0])
        put_px(img, xr, ry, blue[0])
        for x in range(xl + 1, xr):
            if x <= 17:
                put_px(img, x, ry, blue[5])
            elif x <= 24:
                put_px(img, x, ry, blue[4])
            else:
                put_px(img, x, ry, blue[3])

        # Visible stiff blue pocket face row below rim (ry + 1), indented 1px for accordion pleat
        vxl = xl + 1 if xl == 3 else (5 if xl == 4 else 5)
        vxr = xr - 1 if xr == 28 else (26 if xr == 27 else 26)
        put_px(img, vxl, ry + 1, blue[0])
        put_px(img, vxr, ry + 1, blue[0])
        for x in range(vxl + 1, vxr):
            if x < 14:
                put_px(img, x, ry + 1, blue[3])
            elif x < 22:
                put_px(img, x, ry + 1, blue[2])
            else:
                put_px(img, x, ry + 1, blue[1])

        # Dark separation shadow right above the NEXT pocket's tab
        if idx + 1 < len(pockets):
            next_tx0, next_tx1 = pockets[idx + 1][3], pockets[idx + 1][4]
            hline(img, max(vxl + 1, next_tx0 - 1), min(vxr - 1, next_tx1 + 1), ry + 1, blue[0])

    # 3. Squat wooden sea chest body (y=18..29, x=2..29)
    for y in range(18, 30):
        for x in range(2, 30):
            if x in (2, 29) or y == 29:
                put_px(img, x, y, wood[0])
            elif y == 18:
                # Lit top wooden chest lip
                put_px(img, x, y, wood[5] if x < 16 else wood[4])
            elif y == 23:
                # Horizontal sea-chest plank seam
                put_px(img, x, y, wood[1])
            elif y == 24:
                # Subtle top edge highlight on lower plank
                put_px(img, x, y, wood[4] if x < 15 else wood[3])
            elif y == 28:
                put_px(img, x, y, wood[1])
            else:
                if y < 23:
                    col = wood[4] if x < 13 else (wood[3] if x < 24 else wood[2])
                else:
                    col = wood[3] if x < 14 else (wood[2] if x < 25 else wood[1])
                put_px(img, x, y, col)

    # 4. Four bold front L-shaped brass corners on squat sea chest
    # Upper-left brass corner (x=2..5, y=18..21)
    for y in range(18, 22):
        xmax = 5 if y <= 19 else 4
        for x in range(2, xmax + 1):
            if x == 2:
                put_px(img, x, y, brass[0])
            elif y == 18 and x == 3:
                put_px(img, x, y, brass[5])
            elif x == xmax or y == 21:
                put_px(img, x, y, brass[2])
            else:
                put_px(img, x, y, brass[4] if x == 3 else brass[3])

    # Upper-right brass corner (x=26..29, y=18..21)
    for y in range(18, 22):
        xmin = 26 if y <= 19 else 27
        for x in range(xmin, 30):
            if x == 29:
                put_px(img, x, y, brass[0])
            elif y == 18 and x < 29:
                put_px(img, x, y, brass[4] if x == 26 else brass[3])
            elif x == xmin or y == 21:
                put_px(img, x, y, brass[1])
            else:
                put_px(img, x, y, brass[2])

    # Lower-left brass corner (x=2..6, y=25..29)
    for y in range(25, 30):
        xmax = 4 if y <= 26 else 6
        for x in range(2, xmax + 1):
            if x == 2 or y == 29:
                put_px(img, x, y, brass[0])
            elif x == 3 and y <= 27:
                put_px(img, x, y, brass[5] if y == 25 else brass[4])
            elif x == xmax or y == 28:
                put_px(img, x, y, brass[2])
            else:
                put_px(img, x, y, brass[3])

    # Lower-right brass corner (x=25..29, y=25..29)
    for y in range(25, 30):
        xmin = 27 if y <= 26 else 25
        for x in range(xmin, 30):
            if x == 29 or y == 29:
                put_px(img, x, y, brass[0])
            elif x == xmin:
                put_px(img, x, y, brass[3] if y == 27 else brass[2])
            elif y == 28 or x == 28:
                put_px(img, x, y, brass[1])
            else:
                put_px(img, x, y, brass[2])

    # 5. Single broad front brass clasp centered below pockets (x=11..20, y=18..24)
    for y in range(18, 25):
        for x in range(11, 21):
            if y == 24 and x in (11, 20):
                continue
            if x in (11, 20) or y == 24:
                put_px(img, x, y, brass[0])
            elif y == 18:
                # Broad upper catch lip straddling chest rim
                put_px(img, x, y, brass[5] if x <= 16 else brass[4])
            elif y == 19:
                put_px(img, x, y, brass[4] if x <= 17 else brass[3])
            elif y == 23:
                put_px(img, x, y, brass[2] if x <= 16 else brass[1])
            else:
                if x == 12:
                    put_px(img, x, y, brass[4])
                elif x == 19:
                    put_px(img, x, y, brass[2])
                else:
                    put_px(img, x, y, brass[3])

    # Keyhole and decorative rivets on the broad front clasp
    put_px(img, 15, 20, brass[0])
    put_px(img, 16, 20, brass[0])
    put_px(img, 15, 21, brass[0])
    put_px(img, 16, 21, brass[1])
    put_px(img, 15, 22, brass[0])
    put_px(img, 13, 21, brass[5])
    put_px(img, 18, 21, brass[4])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Confirm math imported cleanly for angle/curve safety
    _ = math.pi

    sprites = [
        ("fa-ballast-sandglass-bench", (48, 32), draw_ballast_sandglass_bench()),
        ("fa-skiff-shaped-dough-trough", (48, 32), draw_skiff_shaped_dough_trough()),
        ("fa-sea-chest-accordion-file", (32, 32), draw_sea_chest_accordion_file()),
    ]

    for sprite_id, size, image in sprites:
        validate_sprite(image, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()