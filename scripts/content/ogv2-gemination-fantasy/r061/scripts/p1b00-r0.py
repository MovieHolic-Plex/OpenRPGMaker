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


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_boundary_4(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_wheelbarrow_pan() -> Image.Image:
    """32x16 detached copper wheelbarrow pan on flat bottom, open mouth, tapered nose, near-side dent."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cop = PAL["aka"]
    shd = PAL["asphalt"]

    # Soft opaque contact shadow under the flat base and sloped overhangs
    draw.rectangle([4, 14, 24, 14], fill=shd[2])
    draw.rectangle([6, 14, 21, 14], fill=shd[1])
    draw.rectangle([6, 15, 22, 15], fill=shd[2])
    draw.rectangle([8, 15, 19, 15], fill=shd[1])

    # Column-wise contours for x = 2..29 (broad rear on left, tapered nose on right, dent at x=14..16)
    xs = list(range(2, 30))
    y_far_vals = [
        3, 2,
        1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
        2, 2, 2, 2, 2, 2,
        3, 3, 3, 3,
        4, 4, 4, 4,
        5,
    ]
    y_near_vals = [
        4, 5,
        6, 6,
        7, 7, 7, 7, 7, 7, 7, 7,
        6, 6, 6,  # inward-bowed rim dent at x=14..16
        7, 7, 7,
        6, 6, 6, 6, 6,
        5, 5, 5, 5, 5,
    ]
    y_bot_vals = [
        5, 8, 11, 13,
        14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14,  # flat resting base
        13, 12, 11, 10, 9, 8, 7, 6,
        6,
    ]

    y_far = dict(zip(xs, y_far_vals))
    y_near = dict(zip(xs, y_near_vals))
    y_bot = dict(zip(xs, y_bot_vals))

    pan_mask: set[tuple[int, int]] = set()
    for x in xs:
        for y in range(y_far[x], y_bot[x] + 1):
            pan_mask.add((x, y))

    outer_outline = {(x, y) for (x, y) in pan_mask if is_boundary_4(pan_mask, x, y)}

    # Base fill andshading of interior open mouth, rolled rim, and side/nose walls
    for x in xs:
        yf = y_far[x]
        yn = y_near[x]
        yb = y_bot[x]
        for y in range(yf, yb + 1):
            if (x, y) in outer_outline:
                set_px(img, x, y, cop[0])
                continue

            # Far rolled rim top plane
            if y == yf + 1 and y < yn:
                if x <= 12:
                    c = cop[6]
                elif x <= 21:
                    c = cop[5]
                else:
                    c = cop[4]
                set_px(img, x, y, c)

            # Open mouth interior cavity
            elif y < yn:
                if x <= 10:
                    c = cop[1] if y <= yf + 2 else cop[2]
                elif x <= 19:
                    if y == yf + 2 and x <= 15:
                        c = cop[1]
                    elif y >= 5:
                        c = cop[2]
                    else:
                        c = cop[3] if (x + y) % 3 == 0 else cop[2]
                else:
                    # Interior sloped front nose catches angled top-left light
                    c = cop[4] if x >= 23 else cop[3]
                set_px(img, x, y, c)

            # Near rolled copper rim
            elif y == yn:
                if x <= 5:
                    c = cop[6]
                elif x <= 11:
                    c = cop[7] if 7 <= x <= 10 else cop[6]
                elif x <= 13:
                    c = cop[6] if x == 12 else cop[4]
                elif x <= 16:
                    # Dented rim segment
                    c = cop[3] if x == 14 else cop[5]
                elif x == 17:
                    c = cop[3]
                elif x <= 22:
                    c = cop[6]
                elif x <= 26:
                    c = cop[5]
                else:
                    c = cop[4]
                set_px(img, x, y, c)

            # Rolled lip overhang shadow on near side
            elif y == yn + 1:
                c = cop[2] if x <= 24 else cop[3]
                set_px(img, x, y, c)

            # Front/near copper side wall and tapered nose bevel
            else:
                if x <= 5:
                    # Rear angled bevel faces top-left
                    c = cop[6] if y <= 7 else cop[5]
                elif x <= 20:
                    # Main side wall resting on flat bottom
                    if y <= 9:
                        c = cop[5] if x <= 11 else cop[4]
                    elif y <= 11:
                        c = cop[4] if x <= 13 else cop[3]
                    elif y == 12:
                        c = cop[3] if x <= 12 else cop[2]
                    else:
                        c = cop[2] if x <= 19 else cop[1]
                else:
                    # Tapered nose underside bevel tilts away from top-left light
                    dist_bot = yb - y
                    if dist_bot <= 1:
                        c = cop[1]
                    elif dist_bot == 2:
                        c = cop[2]
                    else:
                        c = cop[3]
                set_px(img, x, y, c)

    # Rear-left rim corner gleam & nose cone plane-break crease
    set_px(img, 3, 3, cop[6])
    set_px(img, 3, 4, cop[7])
    for px_x, px_y, col in [
        (20, 12, cop[2]),
        (21, 11, cop[2]),
        (21, 10, cop[2]),
        (22, 9, cop[2]),
        (22, 8, cop[3]),
    ]:
        if (px_x, px_y) not in outer_outline:
            set_px(img, px_x, px_y, col)

    # Explicit concave dent on the near side wall beneath the inward-bent rim (x=13..17, y=5..11)
    dent_pixels = [
        # Deep shadow behind inward-pushed rim lip
        (14, 5, cop[1]), (15, 5, cop[1]), (16, 5, cop[1]),
        # Upper-left dark pocket tucked under dented rim
        (14, 7, cop[1]), (15, 7, cop[1]), (16, 7, cop[2]),
        (13, 8, cop[2]), (14, 8, cop[1]), (15, 8, cop[2]), (16, 8, cop[3]), (17, 8, cop[2]),
        # Lower-right upward-facing dent facet catching specular top-left light
        (13, 9, cop[2]), (14, 9, cop[2]), (15, 9, cop[5]), (16, 9, cop[6]), (17, 9, cop[5]),
        (14, 10, cop[3]), (15, 10, cop[6]), (16, 10, cop[7]), (17, 10, cop[6]),
        # Crisp lower crease ridge beneath the dent
        (14, 11, cop[2]), (15, 11, cop[2]), (16, 11, cop[2]), (17, 11, cop[3]),
    ]
    for px_x, px_y, col in dent_pixels:
        if (px_x, px_y) not in outer_outline:
            set_px(img, px_x, px_y, col)

    return img


def draw_giants_buckle_shoe() -> Image.Image:
    """32x32 iron shoe pointing sideways (left), blunt upturned toe, square brass buckle, block heel."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    irn = PAL["kuro"]
    brs = PAL["yellow"]
    shd = PAL["asphalt"]

    # Contact shadow under forefoot, arch bridge, and block heel
    draw.rectangle([5, 27, 16, 27], fill=shd[2])
    draw.rectangle([7, 27, 14, 27], fill=shd[1])
    draw.rectangle([6, 28, 15, 28], fill=shd[2])
    draw.rectangle([8, 28, 13, 28], fill=shd[1])
    draw.rectangle([16, 28, 19, 28], fill=shd[2])
    draw.rectangle([19, 28, 30, 28], fill=shd[2])
    draw.rectangle([21, 28, 28, 28], fill=shd[1])
    draw.rectangle([20, 29, 29, 29], fill=shd[2])
    draw.rectangle([22, 29, 27, 29], fill=shd[1])

    # Column-wise iron shoe bounds for x = 2..29
    xs = list(range(2, 30))
    y_top_vals = [
        12, 11,
        10, 10, 10,  # upturned blunt toe peak
        11,
        12, 12, 12,  # saddle behind upturned toe
        11, 10, 7, 5,
        4, 4,        # flared iron tongue peak
        5, 6,        # notch between tongue and open collar
        5, 5, 5, 5, 5, 5, 5,  # open ankle collar far rim
        6, 6, 7, 9,
    ]
    y_bot_vals = [
        18, 20, 22, 24, 25, 26,  # upturned toe sweep
        27, 27, 27, 27, 27, 27, 27,  # ball of foot resting on ground
        26, 25, 24,
        23, 23,      # arch clearance
        27,          # block heel front breast
        28, 28, 28, 28, 28, 28, 28, 28,  # block heel flat base
        27,
    ]

    y_top = dict(zip(xs, y_top_vals))
    y_bot = dict(zip(xs, y_bot_vals))

    shoe_mask: set[tuple[int, int]] = set()
    for x in xs:
        for y in range(y_top[x], y_bot[x] + 1):
            shoe_mask.add((x, y))

    outer_outline = {(x, y) for (x, y) in shoe_mask if is_boundary_4(shoe_mask, x, y)}

    # 3/4 top-plane ridge across the broad blunt upturned toe box
    toe_ridge = {3: 16, 4: 16, 5: 17, 6: 17, 7: 18, 8: 18, 9: 18, 10: 17, 11: 17}

    for x in xs:
        yt = y_top[x]
        yb = y_bot[x]
        for y in range(yt, yb + 1):
            if (x, y) in outer_outline:
                set_px(img, x, y, irn[0])
                continue

            # 1. Blunt upturned toe & forefoot vamp (x <= 12)
            if x <= 12:
                ridge_y = toe_ridge.get(x, 16)
                if y >= yb - 2 and x >= 7:
                    # Heavy forefoot sole welt
                    c = irn[5] if y == yb - 2 else irn[2]
                elif y <= ridge_y:
                    # Broad 3/4 top plane of the blunt upturned toe
                    if x <= 6 and y <= 14:
                        c = irn[7] if (x in (4, 5) and y in (11, 12)) else irn[6]
                    elif y == ridge_y:
                        c = irn[6] if x <= 8 else irn[5]
                    else:
                        c = irn[5]
                else:
                    # Front-underside bevel (x<=6) vs curved near toe wall (x>=7)
                    if x <= 6:
                        c = irn[1] if y >= yb - 2 else irn[2]
                    else:
                        if y <= ridge_y + 2:
                            c = irn[4]
                        elif y <= ridge_y + 4:
                            c = irn[3]
                        else:
                            c = irn[2]
                set_px(img, x, y, c)

            # 2. Instep, flared tongue & arch (13 <= x <= 19)
            elif x <= 19:
                if y >= yb - 2:
                    # Arch sole welt
                    c = irn[4] if y == yb - 2 else irn[2]
                elif x <= 17 and y <= 10:
                    # Flared iron shoe tongue facing top-left
                    if (x in (15, 16) and y == 5) or (x == 14 and y == 6):
                        c = irn[7]
                    elif x == 17 and y >= 6:
                        c = irn[2]
                    else:
                        c = irn[6] if x <= 15 else irn[5]
                elif x >= 18 and y <= 11:
                    # Front corner of open ankle collar
                    if y == 6:
                        c = irn[5]
                    elif y <= 10:
                        c = irn[0] if x == 19 else irn[1]
                    else:
                        c = irn[6]
                else:
                    # Mid instep & quarter side transition
                    if y <= 15:
                        c = irn[5]
                    elif y <= 19:
                        c = irn[4]
                    else:
                        c = irn[3]
                set_px(img, x, y, c)

            # 3. Rear quarter, open ankle collar & 3D block heel (x >= 20)
            else:
                # Open ankle collar top plane (y <= 12)
                if y <= 12 and x <= 28:
                    near_col_y = 12 if 21 <= x <= 25 else (11 if x in (20, 26, 27) else 10)
                    if y == yt + 1:
                        # Far collar rolled rim
                        c = irn[6] if x <= 22 else (irn[5] if x <= 25 else irn[4])
                    elif y < near_col_y:
                        # Open shoe interior cavity (dark left, lit far-right inner wall)
                        if x <= 22:
                            c = irn[0]
                        elif x <= 24:
                            c = irn[1]
                        elif x <= 26:
                            c = irn[2]
                        else:
                            c = irn[3]
                    elif y == near_col_y:
                        # Near top-lit iron collar rim
                        c = irn[6] if x <= 23 else (irn[5] if x <= 26 else irn[4])
                    else:
                        c = irn[2]
                    set_px(img, x, y, c)

                # Quarter side wall above heel welt (13 <= y <= 20)
                elif y <= 20:
                    if y == 13 and 21 <= x <= 26:
                        c = irn[2]  # collar underside shadow crease
                    elif x <= 22:
                        c = irn[4]
                    elif x <= 25:
                        c = irn[3]
                    elif x <= 27:
                        c = irn[2]
                    else:
                        c = irn[1]
                    set_px(img, x, y, c)

                # Heel welt seam & ledge (y in 21..22)
                elif y == 21:
                    c = irn[1]
                    set_px(img, x, y, c)
                elif y == 22:
                    c = irn[5] if x <= 24 else (irn[4] if x <= 26 else irn[3])
                    set_px(img, x, y, c)

                # 3D Block Heel (y >= 23): front-left breast face + vertical corner + curved side
                else:
                    if x in (21, 22):
                        # Heel breast facing down-left under arch
                        c = irn[1] if y == 23 else irn[2]
                    elif x == 23:
                        # Crisp 3D vertical corner edge of block heel
                        c = irn[5] if y <= 24 else irn[4]
                    elif x in (24, 25):
                        c = irn[3]
                    elif x in (26, 27):
                        c = irn[2]
                    else:
                        c = irn[1]
                    set_px(img, x, y, c)

    # Forged plate seams, rivets, and iron instep strap below buckle
    seam_and_rivets = [
        # Toe-cap cross-contour seam & rivets
        (9, 13, irn[2]), (9, 14, irn[2]), (9, 15, irn[2]),
        (10, 16, irn[2]), (10, 17, irn[2]), (10, 18, irn[2]),
        (10, 19, irn[2]), (10, 20, irn[2]), (10, 21, irn[2]), (10, 22, irn[2]), (10, 23, irn[2]),
        (8, 14, irn[6]), (9, 21, irn[6]),
        # Quarter plate seam & rivets
        (21, 14, irn[2]), (20, 15, irn[2]), (20, 16, irn[2]),
        (20, 17, irn[2]), (19, 18, irn[2]), (19, 19, irn[2]), (19, 20, irn[2]),
        (22, 15, irn[6]), (21, 18, irn[6]), (25, 19, irn[5]),
    ]
    for px_x, px_y, col in seam_and_rivets:
        if (px_x, px_y) not in outer_outline:
            set_px(img, px_x, px_y, col)

    # Iron strap tail extending from under the buckle down to the arch welt
    for sy in range(18, 23):
        if (13, sy) not in outer_outline:
            set_px(img, 13, sy, irn[1])
        for sx in (14, 15, 16):
            if (sx, sy) not in outer_outline:
                set_px(img, sx, sy, irn[4] if sx == 14 else irn[3])
        if (17, sy) not in outer_outline:
            set_px(img, 17, sy, irn[1])
    set_px(img, 15, 20, irn[6])  # strap rivet

    # Square Brass Buckle across the 3/4 instep (8x8 square frame sheared 1px with hollow center & prong)
    for dx in range(8):
        shear = 1 if dx >= 4 else 0
        bx = 11 + dx
        # 1px cast shadow directly below buckle
        if (bx, 10 + 8 + shear) in shoe_mask and (bx, 10 + 8 + shear) not in outer_outline:
            set_px(img, bx, 10 + 8 + shear, irn[1])

        for dy in range(8):
            by = 10 + dy + shear
            # Outer square outline in darkest brass shade (yellow[0])
            if dx in (0, 7) or dy in (0, 7):
                set_px(img, bx, by, brs[0])
            # Brass buckle prong crossing horizontally across dy == 3
            elif dy == 3 and 1 <= dx <= 4:
                if dx == 1:
                    set_px(img, bx, by, brs[5])
                elif dx in (2, 3):
                    set_px(img, bx, by, brs[4])
                else:
                    set_px(img, bx, by, brs[3])
            # Square brass frame bars (1px thick inside outline -> 2px visual frame with outline)
            elif dx in (1, 6) or dy in (1, 6):
                if dy == 1:
                    c = brs[5] if dx <= 2 else (brs[4] if dx <= 5 else brs[3])
                elif dx == 1:
                    c = brs[4] if dy <= 4 else brs[3]
                elif dx == 6:
                    c = brs[3] if dy <= 3 else (brs[2] if dy <= 5 else brs[1])
                else:
                    c = brs[2] if dx <= 3 else brs[1]
                set_px(img, bx, by, c)
            # Hollow 4x4 interior window showing iron strap & frame inner shadow
            else:
                if (dx == 2 and dy == 2) or (dx == 3 and dy == 2):
                    set_px(img, bx, by, brs[0])
                elif dy == 4 and 2 <= dx <= 4:
                    set_px(img, bx, by, irn[1])  # shadow under prong
                else:
                    set_px(img, bx, by, irn[3] if dx <= 3 else irn[2])

    return img


def render_copper_shade_layer(
    img: Image.Image,
    profile_fn,
    cop: list[tuple[int, int, int, int]],
    has_upper_overhang: bool,
) -> set[tuple[int, int]]:
    """Renders one 3/4 rim-down flared copper lampshade using back-to-front 3D horizontal disc slices."""
    cx = 15.5
    pixel_data: dict[tuple[int, int], tuple[float, float]] = {}
    steps = 120

    # Paint from bottom lip (t=1.0) up to top (t=0.0) for exact 3D top-down surface occlusion
    for i in range(steps, -1, -1):
        t = i / steps
        cy, rx, ry = profile_fn(t)
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            dy_n = (y - cy) / ry
            dy_sq = dy_n * dy_n
            if dy_sq > 1.0:
                continue
            for x in range(x_min, x_max + 1):
                dx_n = (x - cx) / rx
                if dx_n * dx_n + dy_sq <= 1.0:
                    pixel_data[(x, y)] = (dx_n, t)

    mask = set(pixel_data.keys())
    for (x, y), (u, t) in pixel_data.items():
        if is_boundary_4(mask, x, y):
            set_px(img, x, y, cop[0])
            continue

        # Cylindrical/conical top-left copper lighting along horizontal normal u in [-1, 1]
        if u < -0.72:
            base_idx = 5
        elif u < -0.35:
            base_idx = 6
        elif u < 0.02:
            base_idx = 5
        elif u < 0.34:
            base_idx = 4
        elif u < 0.64:
            base_idx = 3
        elif u < 0.86:
            base_idx = 2
        else:
            # Subtle reflected bounce light just inside right dark edge on wider sections
            base_idx = 3 if (t > 0.55 and u < 0.94) else 1

        # Specular metallic highlight streak along top-left cone generator
        if -0.58 <= u <= -0.40:
            base_idx = min(7, base_idx + 1)

        # Vertical flare modulation: cast shadow at top under overhang, waist dip, bright flared lip
        if has_upper_overhang:
            if t < 0.34:
                idx = 2 if u < -0.25 else 1
            elif t < 0.64:
                idx = max(1, base_idx - 1)
            else:
                # Outward-kicked flared lip faces upward into the light
                idx = min(7, base_idx + (1 if u < 0.45 else 0))
        else:
            # Top shade: broad upper dome crown, subtle waist inflection, bright flared lip
            if t < 0.25 and u < 0.25:
                idx = min(7, base_idx + 1)
            elif 0.66 <= t <= 0.80:
                idx = max(1, base_idx - 1)
            elif t > 0.80:
                idx = min(7, base_idx + (1 if u < 0.45 else 0))
            else:
                idx = base_idx

        set_px(img, x, y, cop[idx])

    return mask


def draw_copper_lampshades() -> Image.Image:
    """32x32 three copper lampshades nested rim-down, short open neck at peak, 3 stepped flared lips."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PAL["aka"]
    shd = PAL["asphalt"]
    cx = 15.5

    # Opaque elliptical contact shadow hugging the rim-down base of Shade #3
    for y in range(20, 31):
        for x in range(1, 31):
            d_outer = ((x - cx) / 13.9) ** 2 + ((y - 23.6) / 5.8) ** 2
            d_inner = ((x - cx) / 13.1) ** 2 + ((y - 23.2) / 5.4) ** 2
            if d_inner <= 1.0:
                set_px(img, x, y, shd[1])
            elif d_outer <= 1.0:
                set_px(img, x, y, shd[2])

    # Shade #3 (bottom nested shade): flares out to rx=13.5 (x=2..29), front lip at y=28
    def profile_shade_3(t: float) -> tuple[float, float, float]:
        rx = 11.2 + 1.0 * t + 1.3 * (t ** 3)
        cy = 18.0 + 4.5 * t
        return (cy, rx, rx * 0.41)

    render_copper_shade_layer(img, profile_shade_3, cop, has_upper_overhang=True)

    # Shade #2 (middle nested shade): steps above Shade #3, rx=12.5 (x=3..28), front lip at y=23
    def profile_shade_2(t: float) -> tuple[float, float, float]:
        rx = 10.0 + 1.1 * t + 1.4 * (t ** 3)
        cy = 13.2 + 4.4 * t
        return (cy, rx, rx * 0.41)

    render_copper_shade_layer(img, profile_shade_2, cop, has_upper_overhang=True)

    # Shade #1 (top nested shade): broad 3/4 upper dome + outward-kicked Flared Lip #1 at y=18
    def profile_shade_1(t: float) -> tuple[float, float, float]:
        rx = 4.6 + 5.3 * (t ** 0.58) + 1.6 * (t ** 4)
        cy = 6.2 + 6.6 * t
        return (cy, rx, rx * 0.41)

    render_copper_shade_layer(img, profile_shade_1, cop, has_upper_overhang=False)

    # Short open cylindrical copper neck at the peak (x=11..20, y=1..8)
    neck_pixels: dict[tuple[int, int], tuple[float, float]] = {}
    neck_rx = 4.55
    neck_ry = 1.85
    for i in range(40, -1, -1):
        t = i / 40.0
        cy = 3.1 + 3.2 * t
        for y in range(1, 10):
            dy_n = (y - cy) / neck_ry
            if dy_n * dy_n > 1.0:
                continue
            for x in range(10, 22):
                dx_n = (x - cx) / neck_rx
                if dx_n * dx_n + dy_n * dy_n <= 1.0:
                    neck_pixels[(x, y)] = (dx_n, t)

    neck_mask = set(neck_pixels.keys())
    for (x, y), (u, t) in neck_pixels.items():
        top_or_side_out = (
            (x - 1, y) not in neck_mask
            or (x + 1, y) not in neck_mask
            or (y - 1 >= 0 and (x, y - 1) not in neck_mask)
            or y == 0
        )
        bot_out = (x, y + 1) not in neck_mask

        if top_or_side_out:
            set_px(img, x, y, cop[0])
            continue
        if bot_out:
            # Spun collar crease where short neck joins the top dome
            set_px(img, x, y, cop[2] if x <= 15 else cop[1])
            continue

        # Check 3/4 top rim plane vs hollow open throat vs short cylindrical neck wall
        d_top_rim = ((x - cx) / neck_rx) ** 2 + ((y - 3.1) / neck_ry) ** 2
        d_hole = ((x - cx) / 2.85) ** 2 + ((y - 3.25) / 1.15) ** 2

        if d_hole <= 1.0:
            # Dark hollow interior opening at the peak (shaded left, warm inner copper wall right)
            if x <= 14:
                c = cop[0]
            elif x <= 16:
                c = cop[1] if y == 3 else cop[0]
            elif x == 17:
                c = cop[2] if y == 3 else cop[1]
            else:
                c = cop[3]
            set_px(img, x, y, c)
        elif d_top_rim <= 1.0:
            # Rolled copper lip around the open neck mouth
            if y <= 2:
                c = cop[6] if x <= 15 else cop[5]
            else:
                c = cop[7] if x <= 14 else (cop[6] if x <= 16 else (cop[5] if x <= 18 else cop[4]))
            set_px(img, x, y, c)
        else:
            # Short cylindrical neck wall
            if u < -0.55:
                c = cop[6]
            elif u < -0.25:
                c = cop[7] if y == 5 else cop[6]
            elif u < 0.05:
                c = cop[5]
            elif u < 0.35:
                c = cop[4]
            elif u < 0.65:
                c = cop[3]
            else:
                c = cop[2] if u < 0.82 else cop[1]
            set_px(img, x, y, c)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wheelbarrow-pan", (32, 16), draw_wheelbarrow_pan()),
        ("fa-giants-buckle-shoe", (32, 32), draw_giants_buckle_shoe()),
        ("fa-copper-lampshades", (32, 32), draw_copper_lampshades()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()