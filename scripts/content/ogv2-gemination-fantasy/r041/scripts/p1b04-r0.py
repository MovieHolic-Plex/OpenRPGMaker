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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def is_col_boundary(bounds: dict[int, tuple[int, int]], x: int, y: int) -> bool:
    y0, y1 = bounds[x]
    if y == y0 or y == y1:
        return True
    if (x - 1) not in bounds or y < bounds[x - 1][0] or y > bounds[x - 1][1]:
        return True
    if (x + 1) not in bounds or y < bounds[x + 1][0] or y > bounds[x + 1][1]:
        return True
    return False


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_brass_bellows_table() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    leather = PAL["darkwood"]
    brass = PAL["yellow"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Floor contact shadows beneath the three splayed feet and belly
    hspan(img, 1, 5, 25, sh_soft)
    hspan(img, 2, 4, 24, sh_dark)

    hspan(img, 8, 13, 30, sh_soft)
    hspan(img, 9, 12, 29, sh_dark)

    hspan(img, 22, 26, 28, sh_soft)
    hspan(img, 23, 25, 27, sh_dark)

    # Subtle ambient contact shadow under wide belly
    hspan(img, 8, 19, 27, sh_soft)
    hspan(img, 10, 17, 28, sh_soft)
    hspan(img, 10, 16, 27, sh_dark)

    # 2. Three splayed oak legs
    # Leg A: Back-left leg splaying down-left
    back_left_rows = [
        (17, 4, 6),
        (18, 4, 6),
        (19, 3, 5),
        (20, 3, 5),
        (21, 2, 4),
        (22, 2, 4),
        (23, 2, 4),
        (24, 2, 4),
    ]
    for y, x0, x1 in back_left_rows:
        px(img, x0, y, wood[0])
        px(img, x0 + 1, y, wood[0] if y == 24 else wood[4])
        px(img, x1, y, wood[0])
        if x1 - x0 >= 2 and y < 24:
            px(img, x0 + 1, y, wood[3] if y < 19 else wood[4])

    # Leg B: Narrow-end right leg splaying down-right
    right_leg_rows = [
        (16, 20, 22),
        (17, 20, 22),
        (18, 20, 23),
        (19, 21, 23),
        (20, 21, 23),
        (21, 21, 24),
        (22, 22, 24),
        (23, 22, 24),
        (24, 22, 25),
        (25, 23, 25),
        (26, 23, 25),
        (27, 23, 25),
    ]
    for y, x0, x1 in right_leg_rows:
        for x in range(x0, x1 + 1):
            if y == 27 or x == x0 or x == x1:
                px(img, x, y, wood[0])
            elif x == x0 + 1:
                px(img, x, y, wood[4] if y > 18 else wood[2])
            else:
                px(img, x, y, wood[2])

    # Leg C: Front-belly leg splaying slightly down-left
    front_leg_rows = [
        (22, 10, 13),
        (23, 10, 13),
        (24, 9, 12),
        (25, 9, 12),
        (26, 9, 12),
        (27, 9, 12),
        (28, 9, 11),
        (29, 9, 11),
    ]
    for y, x0, x1 in front_leg_rows:
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or x == x1:
                px(img, x, y, wood[0])
            elif x == x0 + 1:
                px(img, x, y, wood[5] if y >= 24 else wood[3])
            else:
                px(img, x, y, wood[3] if y >= 25 else wood[2])

    # 3. Pear-shaped tabletop geometry
    top_bounds: dict[int, tuple[int, int]] = {
        2: (8, 11),
        3: (6, 13),
        4: (5, 14),
        5: (4, 15),
        6: (4, 15),
        7: (3, 16),
        8: (3, 16),
        9: (3, 16),
        10: (3, 16),
        11: (3, 16),
        12: (3, 16),
        13: (4, 15),
        14: (4, 15),
        15: (5, 14),
        16: (5, 14),
        17: (6, 13),
        18: (6, 13),
        19: (7, 12),
        20: (7, 12),
        21: (8, 11),
        22: (8, 11),
        23: (8, 11),
        24: (8, 11),
    }

    # 4. Dark leather pleats around the apron + lower oak bellows board
    for x in range(3, 24):
        _, y1 = top_bounds[x]
        is_side_end = x in (3, 23)
        # Shade factor left-to-right (top-left lighting)
        lit = 2 if x <= 11 else (1 if x <= 17 else 0)

        # Row +1: Oak tabletop vertical front edge with brass tacks
        if is_side_end:
            px(img, x, y1 + 1, wood[0])
        else:
            rim_col = wood[4] if lit == 2 else (wood[3] if lit == 1 else wood[2])
            if x in (5, 8, 11, 14, 17, 20, 22):
                rim_col = brass[4] if lit >= 1 else brass[3]
            px(img, x, y1 + 1, rim_col)

        # Row +2: Upper crease under oak rim
        px(img, x, y1 + 2, leather[0] if (is_side_end or lit == 0) else leather[1])

        # Row +3: First bulging leather pleat ridge
        if is_side_end:
            px(img, x, y1 + 3, leather[0])
        else:
            pleat1 = leather[4] if lit == 2 else (leather[3] if lit == 1 else leather[2])
            if x in (7, 8, 9, 10):
                pleat1 = leather[5]
            px(img, x, y1 + 3, pleat1)

        # Row +4: Deep middle accordion crease (indented at ends)
        if x in (3, 23):
            pass
        elif x in (4, 22):
            px(img, x, y1 + 4, leather[0])
        else:
            px(img, x, y1 + 4, leather[1] if lit == 2 else leather[0])

        # Row +5: Second bulging leather pleat ridge
        if x < 23:
            if x in (3, 22):
                px(img, x, y1 + 5, leather[0])
            else:
                pleat2 = leather[4] if lit == 2 else (leather[3] if lit == 1 else leather[2])
                px(img, x, y1 + 5, pleat2)

        # Row +6 & +7: Lower crease + lower oak bellows board + bottom outline
        if x <= 21:
            if x in (3, 21):
                px(img, x, y1 + 6, wood[0])
            else:
                px(img, x, y1 + 6, leather[1] if lit == 2 else leather[0])
                low_wood = wood[3] if lit == 2 else (wood[2] if lit == 1 else wood[1])
                px(img, x, y1 + 7, low_wood)
                px(img, x, y1 + 8, wood[0])
        else:
            px(img, x, y1 + 6, wood[0])

    # Extra side pleat teeth on far-left curve so accordion folds show on silhouette
    px(img, 2, 13, leather[0])
    px(img, 2, 15, leather[0])
    px(img, 3, 14, leather[3])
    px(img, 3, 16, leather[3])

    # 5. Blunt brass nozzle at narrow right end (x = 24..30)
    # Brass mounting collar wrapping narrow snout (x = 24..25, y = 8..16)
    for x in (24, 25):
        px(img, x, 8, brass[0])
        px(img, x, 9, brass[5] if x == 24 else brass[4])
        px(img, x, 10, brass[4])
        px(img, x, 11, brass[3])
        px(img, x, 12, brass[3] if x == 24 else brass[2])
        px(img, x, 13, brass[2])
        px(img, x, 14, brass[1])
        px(img, x, 15, brass[1])
        px(img, x, 16, brass[0])
    # Collar rivet highlight
    px(img, 24, 10, brass[5])
    px(img, 24, 14, brass[2])

    # Mid brass barrel (x = 26..27, y = 9..15)
    for x in (26, 27):
        px(img, x, 9, brass[0])
        px(img, x, 10, brass[5])
        px(img, x, 11, brass[4])
        px(img, x, 12, brass[3])
        px(img, x, 13, brass[2])
        px(img, x, 14, brass[1])
        px(img, x, 15, brass[0])

    # Blunt tapered brass tip & ring lip (x = 28..30, y = 10..14)
    for x in (28, 29):
        px(img, x, 10, brass[0])
        px(img, x, 11, brass[4] if x == 28 else brass[5])
        px(img, x, 12, brass[3] if x == 28 else brass[4])
        px(img, x, 13, brass[1] if x == 28 else brass[2])
        px(img, x, 14, brass[0])

    # Blunt vertical end face with dark nozzle bore at x = 30
    px(img, 30, 10, brass[0])
    px(img, 30, 11, brass[3])
    px(img, 30, 12, brass[0])
    px(img, 30, 13, brass[1])
    px(img, 30, 14, brass[0])

    # 6. Pear-shaped oak tabletop top plane
    for x, (y0, y1) in top_bounds.items():
        for y in range(y0, y1 + 1):
            if is_col_boundary(top_bounds, x, y):
                if x == 24 and 9 <= y <= 11:
                    px(img, x, y, wood[1])
                elif y == y1 and 4 <= x <= 23:
                    # Crisp dark oak bevel separating top plane from brass-tacked apron rim
                    px(img, x, y, wood[1] if x <= 14 else wood[0])
                else:
                    px(img, x, y, wood[0])
            else:
                # Top-left lighting across oak surface
                light_score = (16 - x) * 0.45 + (11 - y) * 0.65
                if y == y0 + 1 and 5 <= x <= 16:
                    col = cedar[5]
                elif light_score > 4.5:
                    col = cedar[4]
                elif light_score > 1.0:
                    col = wood[6]
                elif light_score > -2.5:
                    col = wood[5]
                else:
                    col = wood[4]

                # Horizontal oak plank seams and subtle wood grain
                if y in (7, 12):
                    col = wood[3] if x > 14 else wood[4]
                elif y in (8, 13) and 6 <= x <= 15:
                    col = cedar[4]
                elif (x, y) in ((8, 5), (9, 5), (10, 10), (11, 10), (15, 9), (7, 14)):
                    col = wood[4]

                px(img, x, y, col)

    # Small carved rear bellows hinge detail on narrow left lobe
    px(img, 3, 9, wood[2])
    px(img, 3, 10, wood[3])
    px(img, 4, 9, cedar[5])

    return img


def draw_copper_sitz_bath() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    copper = PAL["orange"]
    deep = PAL["brick"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft floor contact shadows under the two broad feet and raised tub bottom
    hspan(img, 4, 12, 30, sh_soft)
    hspan(img, 5, 11, 29, sh_dark)

    hspan(img, 19, 27, 30, sh_soft)
    hspan(img, 20, 26, 29, sh_dark)

    hspan(img, 11, 20, 28, sh_soft)
    hspan(img, 13, 18, 28, sh_dark)
    hspan(img, 12, 19, 29, sh_soft)

    # 2. High curved back rim, low scooped front rim, and tapered copper body bounds
    y_back_rim: dict[int, int] = {}
    y_front_rim: dict[int, int] = {}
    y_bot: dict[int, int] = {}

    back_half = {
        3: 10,
        4: 7,
        5: 5,
        6: 4,
        7: 3,
        8: 3,
        9: 2,
        10: 2,
        11: 2,
        12: 2,
        13: 2,
        14: 2,
        15: 2,
    }
    front_half = {
        3: 11,
        4: 12,
        5: 13,
        6: 14,
        7: 15,
        8: 15,
        9: 16,
        10: 16,
        11: 17,
        12: 17,
        13: 18,
        14: 18,
        15: 18,
    }
    bot_half = {
        3: 15,
        4: 20,
        5: 23,
        6: 25,
        7: 26,
        8: 26,
        9: 26,
        10: 26,
        11: 26,
        12: 26,
        13: 26,
        14: 26,
        15: 26,
    }

    for x in range(3, 16):
        rx = 31 - x
        y_back_rim[x] = y_back_rim[rx] = back_half[x]
        y_front_rim[x] = y_front_rim[rx] = front_half[x]
        y_bot[x] = y_bot[rx] = bot_half[x]

    tub_bounds = {x: (y_back_rim[x], y_bot[x]) for x in range(3, 29)}

    # 3. Draw main hammered copper tub (backrest, deep oval interior, scooped front, exterior)
    for x in range(3, 29):
        yt, yb = tub_bounds[x]
        yf = y_front_rim[x]
        for y in range(yt, yb + 1):
            if is_col_boundary(tub_bounds, x, y):
                px(img, x, y, copper[0])
                continue

            # Back rolled copper rim (2px bead along top of high curved backrest)
            if y == yt + 1 and y < yf:
                if x <= 16:
                    px(img, x, y, copper[5])
                elif x <= 23:
                    px(img, x, y, copper[4])
                else:
                    px(img, x, y, copper[3])
                continue

            if y == yt + 2 and y < yf - 1:
                px(img, x, y, copper[1] if x < 14 else copper[2])
                continue

            # Deep oval opening (concave interior of high backrest + deep bottom well)
            if y < yf:
                if y == yf - 1:
                    # Deep inner shadow directly behind low scooped front rim
                    px(img, x, y, deep[0] if x <= 18 else copper[0])
                elif y >= 14:
                    # Deep oval basin bottom shadow
                    if y == 14 and 11 <= x <= 22:
                        px(img, x, y, deep[1] if x <= 16 else copper[1])
                    else:
                        px(img, x, y, deep[0] if x <= 17 else copper[0])
                else:
                    # Concave inner copper backrest: left inner wall shaded, right inner wall lit
                    dimple = ((x + (y % 2) * 2) % 3 == 0) and (y % 2 == 1)
                    if x <= 8:
                        col = copper[0]
                    elif x <= 11:
                        col = deep[1] if not dimple else deep[2]
                    elif x <= 14:
                        col = copper[1] if not dimple else copper[2]
                    elif x <= 18:
                        col = copper[2] if not dimple else copper[3]
                    elif x <= 23:
                        col = copper[3] if not dimple else copper[4]
                    else:
                        col = copper[2] if not dimple else copper[1]
                    px(img, x, y, col)
                continue

            # Low scooped front rolled copper rim
            if y == yf:
                if x <= 15:
                    px(img, x, y, copper[5])
                elif x <= 22:
                    px(img, x, y, copper[4])
                else:
                    px(img, x, y, copper[3])
                continue

            # Overhanging shadow directly under the rolled front copper rim
            if y == yf + 1:
                px(img, x, y, copper[2] if x <= 10 else (copper[1] if x <= 20 else copper[0]))
                continue

            # Exterior hammered copper belly & winged flanks
            # Convex horizontal cylinder shading (lit from top-left)
            nx = (x - 4) / 23.0
            lower_darken = 1 if y >= 24 else 0

            # Staggered hammered copper facet pattern
            facet_hi = ((x + (y % 2) * 2) % 3 == 0)
            facet_lo = ((x + (y % 2) * 2) % 3 == 2)

            if nx < 0.12:
                base_idx = 3 - lower_darken
            elif nx < 0.36:
                base_idx = 4 - lower_darken
            elif nx < 0.62:
                base_idx = 3 - lower_darken
            elif nx < 0.84:
                base_idx = 2 - lower_darken
            else:
                base_idx = 1

            idx = base_idx
            if facet_hi and y < 25:
                idx = min(5, base_idx + 1)
            elif facet_lo:
                idx = max(1, base_idx - 1)

            # Subtle horizontal forged seam band across lower belly
            if y == 22 and 6 <= x <= 25:
                col = copper[max(1, base_idx - 1)]
            else:
                col = copper[idx]
                if nx >= 0.86 and facet_lo:
                    col = deep[1]

            px(img, x, y, col)

    # Reinforce continuous bright rolled copper lip along side wings where back meets front
    px(img, 4, 9, copper[5])
    px(img, 4, 10, copper[5])
    px(img, 4, 11, copper[5])
    px(img, 27, 9, copper[3])
    px(img, 27, 10, copper[3])
    px(img, 27, 11, copper[3])

    # 4. Two broad sculpted copper feet beneath the tub (left: x=5..11, right: x=20..26)
    # Left broad foot
    hspan(img, 6, 11, 25, copper[0])
    left_foot_rows = [
        (26, 6, 11, [copper[0], copper[4], copper[4], copper[3], copper[2], copper[0]]),
        (27, 5, 11, [copper[0], copper[5], copper[4], copper[4], copper[3], copper[2], copper[0]]),
        (28, 5, 11, [copper[0], copper[4], copper[3], copper[3], copper[2], copper[1], copper[0]]),
        (29, 5, 11, [copper[0]] * 7),
    ]
    for y, x0, _, cols in left_foot_rows:
        for i, c in enumerate(cols):
            px(img, x0 + i, y, c)

    # Right broad foot
    hspan(img, 20, 25, 25, copper[0])
    right_foot_rows = [
        (26, 20, 25, [copper[0], copper[3], copper[2], copper[2], copper[1], copper[0]]),
        (27, 20, 26, [copper[0], copper[4], copper[3], copper[2], copper[2], copper[1], copper[0]]),
        (28, 20, 26, [copper[0], copper[3], copper[2], copper[1], copper[1], deep[1], copper[0]]),
        (29, 20, 26, [copper[0]] * 7),
    ]
    for y, x0, _, cols in right_foot_rows:
        for i, c in enumerate(cols):
            px(img, x0 + i, y, c)

    return img


def draw_iron_horseshoe_chair() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    iron = PAL["kuro"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Contact shadows under the four black legs
    # Back-left foot shadow
    hspan(img, 9, 13, 28, sh_soft)
    hspan(img, 10, 12, 27, sh_dark)
    # Back-right foot shadow
    hspan(img, 18, 22, 28, sh_soft)
    hspan(img, 19, 21, 27, sh_dark)
    # Front-left foot shadow
    hspan(img, 4, 9, 30, sh_soft)
    hspan(img, 5, 8, 29, sh_dark)
    # Front-right foot shadow
    hspan(img, 22, 27, 30, sh_soft)
    hspan(img, 23, 26, 29, sh_dark)
    # Light connecting floor shadow under chair center
    hspan(img, 12, 19, 28, sh_soft)

    # 2. Four black legs below the square oak seat (using kuro dark ramp, never #000000)
    # Back-left leg (x = 10..12, y = 22..27)
    for y in range(22, 28):
        px(img, 10, y, iron[0])
        px(img, 11, y, iron[0] if y == 27 else (iron[1] if y <= 23 else iron[2]))
        px(img, 12, y, iron[0])

    # Back-right leg (x = 19..21, y = 22..27)
    for y in range(22, 28):
        px(img, 19, y, iron[0])
        px(img, 20, y, iron[0] if y == 27 else (iron[1] if y <= 24 else iron[2]))
        px(img, 21, y, iron[0])

    # Front-left leg (x = 5..8, y = 22..29)
    for y in range(22, 30):
        px(img, 5, y, iron[0])
        if y == 29:
            px(img, 6, y, iron[0])
            px(img, 7, y, iron[0])
        elif y == 23:
            # Under-seat contact shadow at top of leg
            px(img, 6, y, iron[1])
            px(img, 7, y, iron[0])
        else:
            px(img, 6, y, iron[3])
            px(img, 7, y, iron[1])
        px(img, 8, y, iron[0])

    # Front-right leg (x = 23..26, y = 22..29)
    for y in range(22, 30):
        px(img, 23, y, iron[0])
        if y == 29:
            px(img, 24, y, iron[0])
            px(img, 25, y, iron[0])
        elif y == 23:
            px(img, 24, y, iron[1])
            px(img, 25, y, iron[0])
        else:
            px(img, 24, y, iron[2])
            px(img, 25, y, iron[1])
        px(img, 26, y, iron[0])

    # 3. Square oak seat in 3/4 top-down perspective (y = 14..22)
    seat_rows = {
        14: (7, 24),
        15: (6, 25),
        16: (6, 25),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
    }
    for y, (x0, x1) in seat_rows.items():
        for x in range(x0, x1 + 1):
            if y == 14 or x == x0 or x == x1:
                px(img, x, y, wood[0])
            elif y == 19:
                # Front bevel edge of square oak seat top plane
                if x <= 14:
                    px(img, x, y, cedar[5])
                elif x <= 21:
                    px(img, x, y, wood[6])
                else:
                    px(img, x, y, wood[5])
            else:
                # Top-left lit oak planks with fore-to-aft plank seams
                if x in (10, 15, 21):
                    col = wood[4] if y >= 16 else wood[3]
                else:
                    score = (16 - x) * 0.35 + (18 - y) * 0.4
                    if score > 2.5:
                        col = cedar[4]
                    elif score > 0.0:
                        col = wood[6]
                    else:
                        col = wood[5]
                    # Subtle carved saddle contour in center of oak seat
                    if 11 <= x <= 20 and y in (16, 17) and x not in (15,):
                        col = wood[5] if x <= 16 else wood[4]
                # Shadow cast onto rear of oak seat by the iron horseshoe
                if y == 15 and 8 <= x <= 23:
                    col = wood[2] if x >= 15 else wood[3]
                px(img, x, y, col)

    # Front vertical apron thickness of square oak seat (y = 20..22, x = 5..26)
    for x in range(5, 27):
        if x in (5, 26):
            px(img, x, 20, wood[0])
            px(img, x, 21, wood[0])
            px(img, x, 22, wood[0])
        else:
            c20 = wood[4] if x <= 12 else (wood[3] if x <= 20 else wood[2])
            c21 = wood[3] if x <= 11 else (wood[2] if x <= 19 else wood[1])
            px(img, x, 20, c20)
            px(img, x, 21, c21)
            px(img, x, 22, wood[0])

    # 4. Oversized iron horseshoe forming an open U above the seat with upright blunt tips
    # Build pixel mask of the open-U horseshoe (y = 1..14)
    u_mask: set[tuple[int, int]] = set()
    arm_spans = {
        1: [(5, 9), (22, 26)],   # Top outline of squared upright blunt calk tips
        2: [(5, 9), (22, 26)],   # 3/4 top plane of upright blunt tips
        3: [(5, 9), (22, 26)],   # Front bevel of squared blunt calk tips
        4: [(5, 9), (22, 26)],   # Neck below blunt heel calks
        5: [(4, 9), (22, 27)],   # Bowed outer horseshoe curve begins
        6: [(4, 8), (23, 27)],
        7: [(4, 8), (23, 27)],
        8: [(4, 8), (23, 27)],
        9: [(4, 8), (23, 27)],
        10: [(4, 9), (22, 27)],
        11: [(5, 11), (20, 26)],
        12: [(6, 25)],           # Inner U arch closes at y = 12
        13: [(7, 24)],
        14: [(8, 23)],
    }
    for y, spans in arm_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                u_mask.add((x, y))

    # Paint horseshoe body with 4-connected iron[0] outline and 3D forged bevels
    for (x, y) in sorted(u_mask):
        is_edge = any(
            (nx, ny) not in u_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            px(img, x, y, iron[0])
            continue

        # Upright blunt tips: visible 3/4 top face at y = 2 and crisp bevel lip at y = 3
        if y == 2:
            px(img, x, y, iron[6] if x < 16 else iron[5])
            continue
        if y == 3:
            if x < 16:
                px(img, x, y, iron[6] if x <= 7 else iron[5])
            else:
                px(img, x, y, iron[5] if x <= 24 else iron[4])
            continue
        if y == 4:
            # Horizontal forged heel-calk step crease
            px(img, x, y, iron[2] if x in (7, 8, 24, 25) else iron[3])
            continue

        # Left bowed arm (x < 16, y = 5..11)
        if y <= 11 and x < 16:
            if x == 5:
                px(img, x, y, iron[6] if y <= 8 else iron[5])
            elif x == 6:
                # Fuller groove + 3 punched horseshoe nail holes
                if y in (6, 8, 10):
                    px(img, x, y, iron[0])
                else:
                    px(img, x, y, iron[2])
            elif x == 7:
                px(img, x, y, iron[4] if y not in (6, 8, 10) else iron[5])
            else:
                px(img, x, y, iron[3])
            continue

        # Right bowed arm (x > 16, y = 5..11) - inner-left edge catches top-left light
        if y <= 11 and x > 16:
            if x in (21, 22, 23, 24) and (x - 1, y) in u_mask and (x - 2, y) not in u_mask:
                px(img, x, y, iron[5])
            elif x == 25:
                # Fuller groove + 3 punched horseshoe nail holes
                if y in (6, 8, 10):
                    px(img, x, y, iron[0])
                else:
                    px(img, x, y, iron[2])
            elif x == 26:
                px(img, x, y, iron[2])
            else:
                px(img, x, y, iron[3])
            continue

        # Bottom curve of the U above the square oak seat (y = 12..13 interior)
        if y == 12:
            if 11 <= x <= 20:
                # Upward-facing 3/4 inner top bevel of the horseshoe arch
                px(img, x, y, iron[6] if x <= 16 else iron[5])
            elif x < 11:
                px(img, x, y, iron[4])
            else:
                px(img, x, y, iron[3])
            continue

        if y == 13:
            # Lower horseshoe fuller groove & forged iron front face
            if x in (11, 13, 18, 20):
                px(img, x, y, iron[2])
            elif x < 16:
                px(img, x, y, iron[4])
            else:
                px(img, x, y, iron[3])

    # Forged iron center toe-clip & side mounting brackets anchoring horseshoe to oak seat
    for x in range(14, 18):
        px(img, x, 13, iron[5] if x <= 15 else iron[4])
        px(img, x, 14, iron[3] if x <= 15 else iron[2])
        px(img, x, 15, iron[0])
    px(img, 13, 14, iron[0])
    px(img, 18, 14, iron[0])

    # Left & right iron seat-anchoring brackets at rear corners of the oak seat
    for bx in (8, 9):
        px(img, bx, 14, iron[3] if bx == 8 else iron[2])
        px(img, bx, 15, iron[0])
    for bx in (22, 23):
        px(img, bx, 14, iron[2] if bx == 22 else iron[1])
        px(img, bx, 15, iron[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-brass-bellows-table": draw_brass_bellows_table(),
        "fa-copper-sitz-bath": draw_copper_sitz_bath(),
        "fa-iron-horseshoe-chair": draw_iron_horseshoe_chair(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()