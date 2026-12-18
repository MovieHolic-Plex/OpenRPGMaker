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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def C(ramp, idx):
    return PAL[ramp][idx]


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_shadow_ellipse(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.72:
                px(img, x, y, inner_col)
            elif d <= 1.0:
                px(img, x, y, outer_col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_egg_cup_armoire():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the flared pink egg cup
    draw_shadow_ellipse(img, 13.0, 44.0, 9.6, 2.3, C("ink", 0), C("ink", 1))

    # 2. Tall speckled blue eggshell cabinet body (x ~ 3..23, y = 2..34)
    egg_cx = 13.0
    egg_mask = set()
    for y in range(2, 35):
        t = (y - 1.5) / 33.8
        hw = 10.2 * math.sin(math.pi * (t ** 0.80))
        x0 = int(math.ceil(egg_cx - hw))
        x1 = int(math.floor(egg_cx + hw))
        for x in range(x0, x1 + 1):
            egg_mask.add((x, y))

    for (x, y) in egg_mask:
        is_border = any(
            (x + dx, y + dy) not in egg_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, C("blue", 0))
        else:
            ld = math.hypot((x - 8.8) / 11.2, (y - 7.2) / 15.8)
            if ld < 0.24:
                px(img, x, y, C("coolwhite", 5))
            elif ld < 0.50:
                px(img, x, y, C("blue", 5))
            elif ld < 0.86:
                px(img, x, y, C("blue", 4))
            elif ld < 1.24:
                px(img, x, y, C("blue", 3))
            elif ld < 1.60:
                px(img, x, y, C("blue", 2))
            else:
                px(img, x, y, C("blue", 1))

    # Eggshell speckles across the visible upper dome & left shell face
    speckles = [
        (7, 5, C("cha", 3)), (11, 4, C("cha", 3)), (12, 4, C("cha", 2)),
        (15, 6, C("cha", 3)), (16, 6, C("blue", 2)), (6, 9, C("cha", 3)),
        (10, 8, C("cha", 3)), (14, 9, C("cha", 2)), (18, 8, C("cha", 2)),
        (19, 9, C("blue", 1)), (5, 13, C("cha", 2)), (6, 13, C("cha", 3)),
        (12, 11, C("cha", 2)), (17, 11, C("cha", 2)), (21, 11, C("blue", 1)),
        (4, 18, C("cha", 2)), (5, 22, C("cha", 2)), (6, 23, C("blue", 1)),
        (4, 26, C("blue", 1)), (21, 7, C("cha", 2)),
    ]
    for sx, sy, scol in speckles:
        if (sx, sy) in egg_mask:
            px(img, sx, sy, scol)

    # 3. Broad doorway opening cut into front-right of eggshell (x = 7..20, y = 12..30)
    cavity = set()
    for x in range(8, 21):
        y_top = 13 + int(0.08 * ((x - 14.0) ** 2))
        y_bot = 29 - (1 if x in (8, 9, 19, 20) else 0)
        for y in range(y_top, y_bot + 1):
            cavity.add((x, y))

    # Outer carved shell rim outline around doorway
    for (x, y) in cavity:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in cavity and (nx, ny) in egg_mask:
                px(img, nx, ny, C("blue", 0))

    # Dark wood armoire interior back wall
    for (x, y) in cavity:
        if y <= 15:
            px(img, x, y, C("wood", 0))
        elif (x - 8) % 4 == 0:
            px(img, x, y, C("wood", 1))
        elif x < 15:
            px(img, x, y, C("wood", 2))
        else:
            px(img, x, y, C("wood", 1))

    # Visible cream eggshell wall thickness on left jamb & 3/4 bottom threshold
    for y in range(14, 29):
        if (8, y) in cavity:
            px(img, 8, y, C("cream", 5) if y < 22 else C("cream", 4))
        if y in (18, 24):
            px(img, 7, y, C("blue", 0))
            px(img, 8, y, C("cream", 3))
            px(img, 9, y, C("cream", 4))
    for x in range(9, 20):
        yb = 29 - (1 if x in (9, 19) else 0)
        px(img, x, yb, C("cream", 4) if x < 15 else C("cream", 3))

    # 3/4 top-down interior wooden shelf (y = 24..28)
    for x in range(9, 20):
        px(img, x, 24, C("wood", 3))
        px(img, x, 25, C("wood", 4) if x < 16 else C("wood", 3))
        px(img, x, 26, C("wood", 5) if x < 14 else C("wood", 4))
        px(img, x, 27, C("wood", 2) if x < 15 else C("wood", 1))
        if (x, 28) in cavity and x not in (9, 19):
            px(img, x, 28, C("wood", 0))

    # 4. Folded leaf cloak resting on the 3/4 interior shelf (x = 9..18, y = 17..28)
    # Outline of folded leaf bundle
    for x in range(10, 18):
        px(img, x, 17, C("foliage", 0))
        px(img, x, 25, C("foliage", 0))
    for y in range(18, 25):
        px(img, 9, y, C("foliage", 0))
        px(img, 18, y, C("foliage", 0))

    # Top plane of folded leaf cloak (y = 18..21)
    for y in range(18, 22):
        for x in range(10, 18):
            col = C("foliage", 5) if (x + y < 32) else C("foliage", 4)
            px(img, x, y, col)

    # Stacked front folds of the leaf cloak (y = 22..24)
    for x in range(10, 18):
        px(img, x, 22, C("foliage", 2) if x > 14 else C("foliage", 3))
        px(img, x, 23, C("foliage", 4) if x < 15 else C("foliage", 3))
        px(img, x, 24, C("foliage", 2) if x < 14 else C("foliage", 1))

    # Pointed serrated leaf tip draping over the front edge of the shelf
    tip_rows = {
        25: (11, 16),
        26: (12, 16),
        27: (13, 15),
        28: (14, 14),
    }
    for ty, (tx0, tx1) in tip_rows.items():
        px(img, tx0 - 1, ty, C("foliage", 0))
        px(img, tx1 + 1, ty, C("foliage", 0))
        for tx in range(tx0, tx1 + 1):
            px(img, tx, ty, C("foliage", 4) if tx <= 14 else C("foliage", 3))
    px(img, 14, 28, C("foliage", 0))

    # Bright leaf midrib, veins, and tiny golden cloak clasp on top fold
    for vx, vy in ((11, 18), (12, 19), (13, 20), (14, 21), (14, 23), (14, 25), (14, 26)):
        px(img, vx, vy, C("foliage", 6))
    px(img, 15, 19, C("foliage", 6))
    px(img, 16, 20, C("foliage", 6))
    px(img, 11, 20, C("foliage", 6))
    # Golden collar clasp
    px(img, 11, 18, C("yellow", 5))
    px(img, 12, 18, C("yellow", 3))

    # 5. Broad hinged shell panel swung aside to the right (x = 21..30, y = 12..30)
    door_mask = set()
    for y in range(12, 31):
        ny = (y - 21.0) / 9.3
        xr = int(round(27.2 + 2.8 * math.sqrt(max(0.0, 1.0 - ny * ny))))
        xl = 21 if 14 <= y <= 28 else (22 if y in (13, 29) else 23)
        for x in range(xl, xr + 1):
            door_mask.add((x, y))

    for (x, y) in door_mask:
        is_border = any(
            (x + dx, y + dy) not in door_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        ny = (y - 21.0) / 9.3
        xr = int(round(27.2 + 2.8 * math.sqrt(max(0.0, 1.0 - ny * ny))))
        if is_border:
            if x == 21 and 15 <= y <= 27:
                px(img, x, y, C("cream", 0))
            else:
                px(img, x, y, C("blue", 0))
        elif y == 13 or (y == 14 and x >= 25):
            # 3/4 top shell thickness rim of swung-open door
            px(img, x, y, C("cream", 5))
        elif x >= xr - 2:
            # Curved speckled blue outer shell visible on far right
            px(img, x, y, C("blue", 3) if y < 19 else (C("blue", 2) if y < 25 else C("blue", 1)))
        else:
            # Concave cream inner eggshell surface
            if x <= 22:
                px(img, x, y, C("cream", 2))
            elif x <= 24:
                px(img, x, y, C("cream", 3))
            elif x == 25:
                px(img, x, y, C("cream", 4))
            else:
                px(img, x, y, C("cream", 5))

    # Speckles on outer blue rim of swung door + small brass latch knob
    px(img, 28, 17, C("cha", 2))
    px(img, 28, 24, C("cha", 2))
    px(img, 30, 20, C("yellow", 0))
    px(img, 30, 21, C("yellow", 4))
    px(img, 31, 21, C("yellow", 0))
    px(img, 30, 22, C("yellow", 0))

    # Two brass hinges joining cabinet and open shell door
    for hy in (16, 25):
        px(img, 20, hy - 1, C("yellow", 0))
        px(img, 21, hy - 1, C("yellow", 0))
        px(img, 19, hy, C("yellow", 3))
        px(img, 20, hy, C("yellow", 5))
        px(img, 21, hy, C("yellow", 3))
        px(img, 22, hy, C("yellow", 2))
        px(img, 20, hy + 1, C("yellow", 0))
        px(img, 21, hy + 1, C("yellow", 0))

    # 6. Flared pink egg cup (y = 28..45, centered at cx = 13.0)
    cup_widths = {
        28: 10.2, 29: 10.2, 30: 10.2, 31: 10.1, 32: 9.8,
        33: 9.2, 34: 8.2, 35: 6.8, 36: 5.1, 37: 3.7,
        38: 3.3, 39: 4.6, 40: 6.8, 41: 8.2, 42: 8.6,
        43: 8.0, 44: 6.2, 45: 3.4,
    }
    cup_mask = set()
    rim_y_for_x = {}
    for x in range(2, 25):
        nx = (x - egg_cx) / 10.3
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            scallop = -0.75 * math.cos((x - egg_cx) * math.pi / 3.4)
            ry = int(round(28.2 + 2.8 * arc + scallop * arc))
            rim_y_for_x[x] = ry

    for y, hw in cup_widths.items():
        x0 = int(math.ceil(egg_cx - hw))
        x1 = int(math.floor(egg_cx + hw))
        for x in range(x0, x1 + 1):
            ry = rim_y_for_x.get(x, 28)
            if y >= ry:
                cup_mask.add((x, y))

    for (x, y) in cup_mask:
        is_border = any(
            (x + dx, y + dy) not in cup_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        ry = rim_y_for_x.get(x, 28)
        if is_border:
            px(img, x, y, C("pink", 0))
        elif y == ry + 1:
            # 3/4 top porcelain lip thickness of the pink cup
            px(img, x, y, C("pink", 5) if x <= 15 else C("pink", 4))
        elif y == 38:
            # Decorative stem waist collar rib
            px(img, x, y, C("pink", 5) if x <= 13 else (C("pink", 3) if x <= 15 else C("pink", 2)))
        elif y >= 39:
            # Broad 3/4 flared oval foot top surface
            ld = math.hypot((x - 9.5) / 7.5, (y - 40.5) / 3.5)
            if ld < 0.48:
                px(img, x, y, C("pink", 5))
            elif ld < 0.92:
                px(img, x, y, C("pink", 4))
            elif ld < 1.35:
                px(img, x, y, C("pink", 3))
            else:
                px(img, x, y, C("pink", 2) if x < 17 else C("pink", 1))
        else:
            # Curved pink cup bowl shading from top-left
            nx = (x - egg_cx) / 10.0
            if nx < -0.35:
                px(img, x, y, C("pink", 5) if -0.68 < nx < -0.42 else C("pink", 4))
            elif nx < 0.15:
                px(img, x, y, C("pink", 4) if y < 34 else C("pink", 3))
            elif nx < 0.55:
                px(img, x, y, C("pink", 3) if y < 33 else C("pink", 2))
            else:
                px(img, x, y, C("pink", 1))

    return img


def draw_poppy_seed_gumball():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cx = 15.5

    # 1. Soft opaque contact shadow under the flared poppy-petal foot
    draw_shadow_ellipse(img, cx, 44.0, 12.6, 2.5, C("ink", 0), C("ink", 1))

    # 2. Flared 3/4 top-down red poppy-petal foot (5 overlapping broad petals, y = 33..45)
    petals = [
        (7.6, 36.6, 5.4, 3.0, 0),
        (23.4, 36.6, 5.4, 3.0, 2),
        (8.6, 40.0, 6.0, 3.5, 0),
        (22.4, 40.0, 6.0, 3.5, 2),
        (15.5, 41.2, 6.6, 3.6, 1),
    ]
    for pcx, pcy, prx, pry, bias in petals:
        pmask = set()
        for y in range(int(pcy - pry - 1), int(pcy + pry + 2)):
            for x in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                if math.hypot((x - pcx) / prx, (y - pcy) / pry) <= 1.0:
                    pmask.add((x, y))
        for (x, y) in pmask:
            is_border = any(
                (x + dx, y + dy) not in pmask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                px(img, x, y, C("red", 0))
            else:
                # Dark poppy petal basal blotch near center collar
                dc = math.hypot((x - cx) / 5.5, (y - 37.0) / 3.0)
                if dc < 0.85:
                    px(img, x, y, C("ink", 0) if dc < 0.55 else C("red", 1))
                else:
                    ld = math.hypot((x - (pcx - 1.8)) / prx, (y - (pcy - 1.2)) / pry) + 0.25 * bias
                    if ld < 0.65:
                        px(img, x, y, C("red", 5))
                    elif ld < 1.05:
                        px(img, x, y, C("red", 4))
                    elif ld < 1.48:
                        px(img, x, y, C("red", 3))
                    elif ld < 1.85:
                        px(img, x, y, C("red", 2))
                    else:
                        px(img, x, y, C("red", 1))

    # 3. Red poppy pedestal trunk (y = 26..39, x = 8..23)
    trunk_mask = set()
    for y in range(26, 40):
        hw = 7.4 - 0.14 * (y - 26)
        x0 = int(math.ceil(cx - hw))
        x1 = int(math.floor(cx + hw))
        for x in range(x0, x1 + 1):
            trunk_mask.add((x, y))

    for (x, y) in trunk_mask:
        if (x - 1, y) not in trunk_mask or (x + 1, y) not in trunk_mask or y == 39:
            px(img, x, y, C("red", 0))
        else:
            nx = (x - cx) / 7.2
            if nx < -0.42:
                px(img, x, y, C("red", 5) if nx > -0.68 and y < 34 else C("red", 4))
            elif nx < 0.12:
                px(img, x, y, C("red", 3))
            elif nx < 0.56:
                px(img, x, y, C("red", 2))
            else:
                px(img, x, y, C("red", 1))

    # 4. Clear round glass hopper full of pea-sized pink gumballs (y = 4..27, x = 4..27)
    gcx, gcy, gr = 15.5, 15.5, 11.6
    globe_inner = set()
    globe_mask = set()
    for y in range(3, 29):
        for x in range(3, 29):
            d = math.hypot(x - gcx, y - gcy)
            if d <= gr:
                globe_mask.add((x, y))
                if d <= gr - 1.05:
                    globe_inner.add((x, y))

    # Translucent glass interior backdrop (visible especially in top 3/4 dome crescent)
    for (x, y) in globe_inner:
        ld = math.hypot((x - 11.5) / 11.0, (y - 9.5) / 11.0)
        if ld < 0.7:
            px(img, x, y, C("glass", 3))
        elif ld < 1.25:
            px(img, x, y, C("glass", 2))
        else:
            px(img, x, y, C("glass", 1))

    # Pea-sized pink gumballs packed inside hopper (ordered back/top to front/bottom)
    # Top layer forms a 3/4 oval around y = 8.5..10.5 below the clear upper dome
    gumballs = [
        (11.5, 8.6), (15.5, 8.3), (19.5, 8.7),
        (8.3, 10.2), (13.3, 10.2), (17.7, 10.3), (22.4, 10.4),
        (6.8, 13.4), (10.6, 13.0), (15.2, 12.9), (19.8, 13.1), (24.0, 13.6),
        (6.5, 17.0), (9.8, 16.5), (13.6, 16.3), (17.8, 16.4), (21.6, 16.7), (24.4, 17.2),
        (7.8, 20.4), (11.5, 19.9), (15.6, 19.8), (19.7, 20.0), (23.0, 20.5),
        (10.2, 23.2), (14.0, 23.2), (17.8, 23.3), (21.0, 23.1),
        (15.6, 25.0),
    ]
    ball_r = 2.25
    for bx, by in gumballs:
        dark_shift = 1 if (bx + by > 36.5) else 0
        for y in range(int(by - 3), int(by + 4)):
            for x in range(int(bx - 3), int(bx + 4)):
                if (x, y) not in globe_inner:
                    continue
                if math.hypot(x - gcx, y - gcy) > gr - 1.25:
                    continue
                bd = math.hypot(x - bx, y - by)
                if bd <= ball_r:
                    if bd > 1.58:
                        px(img, x, y, C("pink", 0 if dark_shift else 1))
                    else:
                        bld = math.hypot(x - (bx - 0.75), y - (by - 0.75))
                        if bld < 0.85:
                            px(img, x, y, C("pink", max(2, 5 - dark_shift)))
                        elif bld < 1.55:
                            px(img, x, y, C("pink", max(1, 4 - dark_shift)))
                        elif bld < 2.25:
                            px(img, x, y, C("pink", max(1, 3 - dark_shift)))
                        else:
                            px(img, x, y, C("pink", max(0, 2 - dark_shift)))

    # Clear glass rim outline, inner wall refraction, and curved specular highlights
    for (x, y) in globe_mask:
        is_border = any(
            (x + dx, y + dy) not in globe_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        d = math.hypot(x - gcx, y - gcy)
        if is_border:
            px(img, x, y, C("glass", 1) if (x + y < 31) else C("glass", 0))
        elif gr - 1.85 <= d <= gr - 0.95:
            if x + y < 25:
                px(img, x, y, C("glass", 5))
            elif x > 20 and y > 19:
                px(img, x, y, C("glass", 4))

    # Crisp glass reflection glare on upper-left dome & lower-right bounce
    for gx, gy, gcol in [
        (8, 8, C("glass", 6)), (9, 7, C("coolwhite", 5)), (10, 7, C("glass", 6)),
        (7, 9, C("coolwhite", 5)), (8, 9, C("coolwhite", 5)), (7, 10, C("coolwhite", 5)),
        (6, 11, C("coolwhite", 5)), (7, 11, C("glass", 6)), (6, 12, C("glass", 6)),
        (6, 14, C("glass", 6)), (6, 15, C("glass", 5)),
        (23, 21, C("glass", 5)), (24, 20, C("glass", 5)), (22, 22, C("glass", 5)),
    ]:
        if (gx, gy) in globe_inner:
            px(img, gx, gy, gcol)

    # Dark poppy-stamen collar ring cradling the base of the glass hopper
    for x in range(8, 24):
        nx = (x - cx) / 7.8
        cy_ring = int(round(25.8 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        px(img, x, cy_ring, C("ink", 0))
        px(img, x, cy_ring + 1, C("ink", 1) if x < 16 else C("ink", 0))
    for ax in (9, 12, 19, 22):
        nx = (ax - cx) / 7.8
        cy_ring = int(round(25.8 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        px(img, ax, cy_ring, C("yellow", 4))

    # 5. 3/4 top-down brass hopper cap & finial on north pole of globe (y = 1..6)
    cap_mask = set()
    for y in range(2, 7):
        for x in range(10, 22):
            if math.hypot((x - cx) / 5.6, (y - 4.3) / 2.1) <= 1.0:
                cap_mask.add((x, y))
    for (x, y) in cap_mask:
        is_border = any(
            (x + dx, y + dy) not in cap_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, C("yellow", 0))
        elif y <= 4:
            px(img, x, y, C("yellow", 5) if x <= 15 else C("yellow", 4))
        else:
            px(img, x, y, C("yellow", 3) if x <= 16 else C("yellow", 2))
    # Brass finial knob
    for fx in (14, 15, 16, 17):
        px(img, fx, 1, C("yellow", 0))
    px(img, 14, 2, C("yellow", 0))
    px(img, 15, 2, C("yellow", 5))
    px(img, 16, 2, C("yellow", 3))
    px(img, 17, 2, C("yellow", 0))

    # 6. Large brass turn knob mounted on front above dispensing lip (y = 28..35, x = 10..21)
    # Round brass escutcheon backplate
    plate_mask = set()
    for y in range(28, 36):
        for x in range(12, 20):
            if math.hypot((x - cx) / 3.9, (y - 31.5) / 3.6) <= 1.0:
                plate_mask.add((x, y))
    for (x, y) in plate_mask:
        is_border = any(
            (x + dx, y + dy) not in plate_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, C("yellow", 0))
        else:
            px(img, x, y, C("yellow", 3) if (x + y < 47) else C("yellow", 2))

    # Protruding wide winged brass turn-handle (x = 10..21, y = 30..34)
    knob_mask = set()
    for y in range(30, 35):
        for x in range(10, 22):
            if (x in (10, 21) and y in (30, 34)):
                continue
            knob_mask.add((x, y))
    for x in range(14, 18):
        knob_mask.add((x, 29))

    for (x, y) in knob_mask:
        is_border = any(
            (x + dx, y + dy) not in knob_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, C("yellow", 0))
        elif y <= 31:
            # 3/4 top bevel of brass turn bar
            px(img, x, y, C("yellow", 5) if x <= 16 else C("yellow", 4))
        elif y == 32:
            px(img, x, y, C("yellow", 4) if x <= 15 else C("yellow", 3))
        else:
            px(img, x, y, C("yellow", 2) if x <= 16 else C("yellow", 1))
    # Subtle drop shadow under large knob
    for x in range(12, 20):
        px(img, x, 35, C("red", 0))

    # 7. Recessed chute & 3/4 protruding scooped dispensing lip (y = 36..43, x = 11..20)
    # Chute opening
    for y in range(36, 40):
        for x in range(12, 20):
            if x in (12, 19) or y == 36:
                px(img, x, y, C("steel", 0))
            else:
                px(img, x, y, C("ink", 0) if y <= 38 else C("steel", 1))

    # Protruding 3/4 curved steel scooped dispensing lip
    scoop_mask = set()
    for y in range(38, 44):
        for x in range(11, 21):
            if y == 38 and (x in (11, 12, 19, 20)):
                scoop_mask.add((x, y))
            elif y in (39, 40, 41):
                if not (y == 41 and x in (11, 20)):
                    scoop_mask.add((x, y))
            elif y == 42 and 12 <= x <= 19:
                scoop_mask.add((x, y))
            elif y == 43 and 13 <= x <= 18:
                scoop_mask.add((x, y))

    for (x, y) in sorted(scoop_mask, key=lambda p: p[1]):
        if y == 43 or (y == 42 and x in (12, 19)) or (x in (11, 20) and y <= 40):
            px(img, x, y, C("steel", 0))
        elif 13 <= x <= 18 and y in (39, 40):
            # Concave dark-shaded scoop bowl interior seen from 3/4 top-down
            px(img, x, y, C("steel", 1) if x <= 15 else C("steel", 2))
        elif (y == 41 and 13 <= x <= 18) or (y in (39, 40) and x in (12, 19)):
            # Bright 3/4 upper rim of the scooped lip
            px(img, x, y, C("steel", 6) if x <= 15 else (C("steel", 5) if x <= 17 else C("steel", 4)))
        else:
            # Curved outer front wall of the scooped lip
            px(img, x, y, C("steel", 4) if x <= 15 else C("steel", 2))

    return img


def draw_macaroon_footstool():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cx = 15.5

    # 1. Soft opaque contact shadow on floor (y = 12..15)
    draw_shadow_ellipse(img, cx, 13.7, 11.8, 1.7, C("ink", 0), C("ink", 1))

    # 2. Three short hazelnut feet visible beneath lower shell
    # Left foot (x = 4..8, y = 10..14), Front-center foot (x = 13..18, y = 11..15), Right foot (x = 23..27, y = 10..14)
    def draw_hazelnut_foot(x0, x1, y_top, y_bot, right_dark=False):
        fmask = set()
        for y in range(y_top, y_bot + 1):
            for x in range(x0, x1 + 1):
                if y == y_bot and x in (x0, x1):
                    continue
                fmask.add((x, y))
        for (x, y) in fmask:
            is_border = (
                x == x0 or x == x1 or y == y_bot
                or (y == y_bot - 1 and x in (x0, x1))
            )
            if is_border:
                px(img, x, y, C("cha", 0))
            else:
                rel = (x - x0) / float(x1 - x0)
                if rel < 0.36:
                    px(img, x, y, C("cha", 5 if right_dark else 6))
                elif rel < 0.62:
                    px(img, x, y, C("cha", 3 if right_dark else 4))
                else:
                    px(img, x, y, C("cha", 2 if right_dark else 3))

    draw_hazelnut_foot(4, 8, 10, 14, right_dark=False)
    draw_hazelnut_foot(23, 27, 10, 14, right_dark=True)
    draw_hazelnut_foot(13, 18, 11, 15, right_dark=False)

    # Helper for 3/4 elliptical curvature across x = 2..29
    def arc_at(x, half_w=13.8):
        nx = (x - cx) / half_w
        if abs(nx) >= 1.0:
            return 0.0
        return math.sqrt(1.0 - nx * nx)

    # 3. Lower broad pink macaron shell (x = 3..28)
    for x in range(3, 29):
        a = arc_at(x)
        y_low_bot = int(round(9.2 + 2.8 * a))
        y_fill_bot = int(round(6.5 + 2.5 * a))
        if x in (3, 28):
            for y in range(y_fill_bot + 1, y_low_bot + 1):
                px(img, x, y, C("pink", 0))
        else:
            for y in range(y_fill_bot + 1, y_low_bot):
                if x <= 11:
                    col = C("pink", 4) if y == y_fill_bot + 1 else C("pink", 3)
                elif x <= 20:
                    col = C("pink", 3) if y == y_fill_bot + 1 else C("pink", 2)
                else:
                    col = C("pink", 2) if y == y_fill_bot + 1 else C("pink", 1)
                px(img, x, y, col)
            px(img, x, y_low_bot, C("pink", 0))

    # 4. Thick raspberry filling sandwiched between shells (x = 3..28, 3px thick)
    for x in range(3, 29):
        a = arc_at(x)
        y_up_bot = int(round(3.8 + 2.2 * a))
        y_fill_bot = int(round(6.5 + 2.5 * a))
        for y in range(y_up_bot + 1, y_fill_bot + 1):
            if x in (3, 28):
                px(img, x, y, C("red", 0))
            elif y == y_fill_bot:
                # Bottom berry jam contour with subtle glossy lobes
                if x <= 15 and x % 3 != 0:
                    px(img, x, y, C("red", 2))
                elif x <= 22:
                    px(img, x, y, C("red", 1))
                else:
                    px(img, x, y, C("red", 0))
            elif y == y_up_bot + 1:
                # Upper crease under the ruffled macaron pied
                px(img, x, y, C("red", 3) if (6 <= x <= 14 and x % 2 == 0) else (C("red", 2) if x <= 19 else C("red", 1)))
            else:
                # Plump middle body of thick raspberry filling
                if x <= 13:
                    px(img, x, y, C("red", 4) if x % 3 != 0 else C("red", 3))
                elif x <= 21:
                    px(img, x, y, C("red", 3) if x <= 17 else C("red", 2))
                else:
                    px(img, x, y, C("red", 1))

    # Tiny pale raspberry seeds embedded in the thick jam
    for sx, sy in ((7, 7), (11, 8), (15, 8), (19, 8), (23, 8)):
        px(img, sx, sy, C("cream", 5))

    # 5. Upper broad pink macaron shell with clear 3/4 oval top plane & ruffled pied (x = 2..29)
    up_mask = set()
    up_bot_map = {}
    up_top_map = {}
    for x in range(2, 30):
        a = arc_at(x, 14.1)
        yt = int(round(3.0 - 3.0 * a))
        yb = int(round(3.8 + 2.2 * a))
        if x in (2, 29):
            yt, yb = 3, 4
        up_top_map[x] = yt
        up_bot_map[x] = yb
        for y in range(yt, yb + 1):
            up_mask.add((x, y))

    for (x, y) in up_mask:
        yt = up_top_map[x]
        yb = up_bot_map[x]
        is_outer_side = (x - 1, y) not in up_mask or (x + 1, y) not in up_mask
        if y == yt or (is_outer_side and y < yb):
            px(img, x, y, C("pink", 0))
        elif x in (2, 29):
            px(img, x, y, C("pink", 0))
        elif y == yb:
            # Iconic textured bubbly macaron ruffled "pied" skirt along bottom of upper shell
            if x in (3, 28):
                px(img, x, y, C("pink", 0))
            elif x <= 13:
                px(img, x, y, C("pink", 5) if x % 2 == 0 else C("pink", 2))
            elif x <= 21:
                px(img, x, y, C("pink", 4) if x % 2 == 0 else C("pink", 1))
            else:
                px(img, x, y, C("pink", 2) if x % 2 == 0 else C("pink", 0))
        else:
            # Smooth domed 3/4 top plane of upper pink macaron cushion
            ld = math.hypot((x - 10.5) / 11.5, (y - 2.0) / 3.2)
            if ld < 0.28:
                px(img, x, y, C("white", 5))
            elif ld < 0.68:
                px(img, x, y, C("pink", 5))
            elif ld < 1.25:
                px(img, x, y, C("pink", 4))
            elif ld < 1.72:
                px(img, x, y, C("pink", 3))
            else:
                px(img, x, y, C("pink", 2))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-egg-cup-armoire", (32, 48), draw_egg_cup_armoire()),
        ("fa-fairy-poppy-seed-gumball", (32, 48), draw_poppy_seed_gumball()),
        ("fa-fairy-macaroon-footstool", (32, 16), draw_macaroon_footstool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()