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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def ellipse_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2


def is_border_4(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_cookfire_bell(rng: random.Random) -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    kuro = PAL["kuro"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under squat lip-down bell (shifted down-right for top-left light)
    for y in range(10, 16):
        for x in range(2, 31):
            d = ellipse_dist(x, y, 16.3, 12.6, 13.4, 2.75)
            if d <= 1.0:
                # Indent shadow slightly beneath the chipped front scallop so silhouette notch reads
                if 16 <= x <= 18 and y >= 15:
                    continue
                px(img, x, y, ink[0] if d < 0.72 else soil[0])

    # 2. Squat 3/4 dome mask + flared bottom lip resting on earth
    dome_mask: set[tuple[int, int]] = set()
    lip_mask: set[tuple[int, int]] = set()
    cx = 15.5
    for y in range(4, 15):
        for x in range(3, 29):
            # Flared bottom lip ellipse on ground plane
            in_lip = ellipse_dist(x, y, cx, 11.7, 12.6, 2.75) <= 1.0
            # Squat dome shell rising from y~12 up to back horizon y=4
            nx = (x - cx) / 11.4
            in_shell = False
            if abs(nx) <= 1.0:
                y_top = 3.85 + 5.7 * (nx * nx)
                y_bot = 11.3 + 2.55 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y_top <= y <= y_bot:
                    in_shell = True
            if in_lip:
                lip_mask.add((x, y))
            if in_lip or in_shell:
                dome_mask.add((x, y))

    # Shade squat black iron dome (3/4 top crown plane + steeper front wall + rolled base lip)
    for (x, y) in dome_mask:
        if is_border_4(dome_mask, x, y):
            px(img, x, y, kuro[0])
            continue

        nx = (x - cx) / 12.0
        ny = (y - 8.5) / 5.5
        # Top-left directional light on 3D dome surface
        light = -0.55 * nx - 0.50 * ny + 0.30 * (1.0 - 0.65 * (nx * nx + ny * ny))
        # Subtle hammered cast-iron grain
        grain = 0.06 if ((x * 7 + y * 13) % 5 == 0) else (-0.04 if ((x * 11 + y * 5) % 7 == 0) else 0.0)
        val = light + grain

        if val > 0.44:
            col = kuro[5]
        elif val > 0.22:
            col = kuro[4]
        elif val > -0.02:
            col = kuro[3]
        elif val > -0.26:
            col = kuro[2]
        else:
            col = kuro[1]

        # Specular hotspot on upper-left crown plane
        if 7 <= x <= 11 and 6 <= y <= 8 and ellipse_dist(x, y, 9.0, 6.8, 2.3, 1.3) <= 1.0:
            col = kuro[6]

        # Elliptical 3/4 crown collar seam showing upper top plane
        d_crown = ellipse_dist(x, y, cx, 6.4, 7.6, 2.0)
        if 0.82 <= d_crown <= 1.12 and y >= 6:
            col = kuro[4] if x < 16 else kuro[2]

        # Rolled bottom lip crease + highlight ridge
        if abs(nx) <= 0.96:
            y_groove = round(10.3 + 2.4 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 11.7) ** 2)))
            if y == y_groove:
                col = kuro[1] if x >= 13 else kuro[2]
            elif y == y_groove + 1 and y < 14:
                col = kuro[5] if x < 11 else (kuro[4] if x < 16 else kuro[2])

        px(img, x, y, col)

    # 3. Scallop chipped from the front rim (centered around x=17, cutting up into front rim)
    # Clear and redraw an arched bite out of the front lip/wall exposing hollow dark shadow & earth
    arch_top = {15: 12, 16: 11, 17: 11, 18: 11, 19: 12}
    # Dark fracture outline around the scallop arch
    for x, yt in arch_top.items():
        px(img, x, yt - 1, kuro[0])
        # Flaked iron edge glint just above the chipped fracture
        if x in (16, 17, 18):
            px(img, x, yt - 2, kuro[4] if x >= 17 else kuro[5])
    px(img, 14, 12, kuro[0])
    px(img, 14, 13, kuro[0])
    px(img, 14, 14, kuro[0])
    px(img, 20, 12, kuro[0])
    px(img, 20, 13, kuro[0])
    px(img, 20, 14, kuro[0])

    # Hollow interior + scorched earth inside the chipped scallop, plus lit right wall thickness
    for x, yt in arch_top.items():
        for y in range(yt, 15):
            if x == 19 and y in (12, 13):
                # Chipped cast-iron wall cross-section catching top-left light
                px(img, x, y, kuro[5] if y == 12 else kuro[4])
            elif y == yt:
                px(img, x, y, ink[0])
            elif y == 12:
                px(img, x, y, ink[0] if x <= 17 else soil[0])
            elif y == 13:
                px(img, x, y, soil[1] if x in (17, 18) else soil[0])
            elif y == 14:
                if x in (16, 17, 18):
                    # Slight upward rim notch on earth floor
                    px(img, x, y, soil[0] if x == 16 else TRANSPARENT)
                else:
                    px(img, x, y, soil[0])

    # 4. Broad loop handle mounted onto the 3/4 crown plane (with open gap at y=3)
    # Cast shadow of handle across crown surface
    hline(img, 12, 20, 6, kuro[1])
    px(img, 21, 7, kuro[1])

    # Riveted mounting pads on the 3/4 crown plane (y=5..6, inside the dome's y=4 back horizon)
    for lx in (9, 10, 11):
        px(img, lx, 6, kuro[0] if lx == 9 else kuro[2])
    px(img, 9, 5, kuro[0])
    px(img, 10, 5, kuro[6])  # Lit left rivet
    px(img, 11, 5, kuro[3])

    for rx_p in (20, 21, 22):
        px(img, rx_p, 6, kuro[0])
    px(img, 20, 5, kuro[1])
    px(img, 21, 5, kuro[4])  # Shaded right rivet
    px(img, 22, 5, kuro[0])

    # Broad arched handle loop rising above the dome to y=0..2, leaving y=3 (x=12..19) open
    hline(img, 11, 20, 0, kuro[0])
    px(img, 10, 1, kuro[0])
    for x in range(11, 21):
        col = kuro[6] if x <= 14 else (kuro[5] if x <= 17 else kuro[4])
        px(img, x, 1, col)
    px(img, 21, 1, kuro[0])

    # Underside of top bar + outer arch shoulders at y=2
    px(img, 9, 2, kuro[0])
    px(img, 10, 2, kuro[5])
    px(img, 11, 2, kuro[4])
    hline(img, 12, 19, 2, kuro[0])
    px(img, 20, 2, kuro[3])
    px(img, 21, 2, kuro[2])
    px(img, 22, 2, kuro[0])

    # Vertical handle legs at y=3..4 framing the open through-loop at y=3, x=12..19
    for y_leg in (3, 4):
        px(img, 9, y_leg, kuro[0])
        px(img, 10, y_leg, kuro[5] if y_leg == 3 else kuro[4])
        px(img, 11, y_leg, kuro[0])

        px(img, 20, y_leg, kuro[0])
        px(img, 21, y_leg, kuro[3] if y_leg == 3 else kuro[2])
        px(img, 22, y_leg, kuro[0])

    for x in range(12, 20):
        px(img, x, 3, TRANSPARENT)

    return img


def draw_wicker_pannier(
    img: Image.Image,
    bx: float,
    is_left: bool,
    straw: list[tuple[int, int, int, int]],
    wood: list[tuple[int, int, int, int]],
    yellow: list[tuple[int, int, int, int]],
) -> set[tuple[int, int]]:
    mask: set[tuple[int, int]] = set()
    for y in range(11, 29):
        # Barrel-like bulging pannier width profile
        if y <= 13:
            hw = 6.6
        elif y <= 15:
            hw = 7.1
        elif y <= 17:
            hw = 7.5
        elif y <= 23:
            hw = 7.8
        elif y <= 25:
            hw = 7.3
        else:
            # Rounded 3/4 woven base
            dy = (y - 25.2) / 3.3
            hw = 7.2 * math.sqrt(max(0.0, 1.0 - dy * dy))

        for x in range(int(math.floor(bx - hw)), int(math.ceil(bx + hw)) + 1):
            if abs(x - bx) <= hw:
                mask.add((x, y))

    # Draw wicker silhouette outline & bulging woven reed texture
    for (x, y) in mask:
        if is_border_4(mask, x, y):
            px(img, x, y, straw[0])
            continue

        nx = (x - bx) / 7.8
        ny = (y - 20.0) / 8.5
        # Spherical/barrel bulge lighting from top-left
        light = -0.50 * nx - 0.35 * ny + 0.32 * (1.0 - 0.65 * (nx * nx + ny * ny))
        if not is_left:
            light -= 0.06  # Right pannier slightly further from top-left key light

        # Perspective-curved horizontal wicker courses + 2px alternating over-under reed weave
        wy = int(round(y - 0.8 * (1.0 - nx * nx)))
        weave_phase = ((x + (wy % 2) * 2) // 2) % 2
        weave_delta = 0.20 if weave_phase == 0 else -0.18
        # Subtle vertical reed stake furrow every 2px
        if (x % 2 == 0) and (wy % 2 == 1):
            weave_delta -= 0.08

        # Braided bottom foot roll & upper rim collar
        if y == 26:
            weave_delta -= 0.20
        elif y == 27:
            weave_delta += 0.14

        val = light + weave_delta
        if val > 0.42:
            col = straw[5]
        elif val > 0.18:
            col = straw[4]
        elif val > -0.05:
            col = straw[3]
        elif val > -0.28:
            col = straw[2]
        else:
            col = straw[1]

        px(img, x, y, col)

    # Vertical leather pannier straps + brass buckles on front of each basket
    strap_offsets = (-3, 3)
    for dx in strap_offsets:
        sx = int(round(bx + dx - (0.5 if dx < 0 else -0.5)))
        for y in range(13, 28):
            if (sx, y) in mask and not is_border_4(mask, sx, y):
                if y == 20:
                    px(img, sx, y, yellow[4] if dx < 0 else yellow[3])
                elif y == 21:
                    px(img, sx, y, wood[0])
                else:
                    px(img, sx, y, wood[3] if (dx < 0 and y < 23) else (wood[2] if y < 25 else wood[1]))
                # Crisp dark edge on right side of strap
                if (sx + 1, y) in mask and not is_border_4(mask, sx + 1, y) and y in (16, 20, 24):
                    px(img, sx + 1, y, straw[1])

    # Small side leather carrying loop on outer bulge under the overhanging tabletop end
    ear_x = int(round(bx - 8)) if is_left else int(round(bx + 8))
    for ey in (17, 18, 19):
        px(img, ear_x, ey, wood[0] if ey in (17, 19) else (wood[4] if is_left else wood[2]))

    return mask


def draw_pannier_table(rng: random.Random) -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    straw = PAL["straw"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground contact shadows beneath both upright panniers
    for bx in (13.5, 33.5):
        for y in range(26, 31):
            for x in range(int(bx - 10), int(bx + 11)):
                d = ellipse_dist(x, y, bx + 0.7, 28.2, 8.6, 2.2)
                if d <= 1.0:
                    px(img, x, y, ink[0] if d < 0.68 else soil[0])

    # 2. Two upright bulging wicker panniers (left: x~6..21, right: x~26..41, 4px center gap x=22..25)
    left_mask = draw_wicker_pannier(img, 13.5, True, straw, wood, yellow)
    right_mask = draw_wicker_pannier(img, 33.5, False, straw, wood, yellow)
    both_baskets = left_mask | right_mask

    # 3. Compute honey-colored oval tabletop masks (spans x=2..45, overhanging ends past x=6 and x=41)
    cx, cy_top = 23.5, 7.9
    rx, ry = 21.6, 5.4
    top_mask: set[tuple[int, int]] = set()
    rim_mask: set[tuple[int, int]] = set()

    for y in range(2, 17):
        for x in range(2, 46):
            if ellipse_dist(x, y, cx, cy_top, rx, ry) <= 1.0:
                top_mask.add((x, y))
            # 2px thick front vertical tabletop edge
            if (
                ellipse_dist(x, y, cx, cy_top + 2.0, rx, ry) <= 1.0
                or (ellipse_dist(x, y, cx, cy_top + 1.0, rx, ry) <= 1.0)
            ):
                rim_mask.add((x, y))

    table_full = top_mask | rim_mask

    # Find lowest tabletop pixel per column so tabletop casts a crisp overhang shadow onto both panniers
    table_bot_by_x: dict[int, int] = {}
    for (x, y) in table_full:
        if x not in table_bot_by_x or y > table_bot_by_x[x]:
            table_bot_by_x[x] = y

    pix = img.load()
    for (x, y) in both_baskets:
        if x in table_bot_by_x and (x, y) not in table_full:
            dy = y - table_bot_by_x[x]
            if 1 <= dy <= 2 and not is_border_4(both_baskets, x, y):
                cur = pix[x, y]
                if cur in wood:
                    px(img, x, y, wood[0] if dy == 1 else wood[1])
                else:
                    px(img, x, y, straw[0] if dy == 1 else straw[1])

    # 4. Draw oval tabletop vertical front rim thickness
    for (x, y) in table_full:
        if is_border_4(table_full, x, y):
            px(img, x, y, floorwood[0])
        elif (x, y) not in top_mask:
            nx = (x - cx) / rx
            if nx < -0.35:
                col = floorwood[4]
            elif nx < 0.15:
                col = floorwood[3]
            elif nx < 0.58:
                col = floorwood[2]
            else:
                col = floorwood[1]
            px(img, x, y, col)

    # 5. Draw honey-colored oval tabletop top plane (y=2..13, ~41% of 28px sprite height)
    plank_seams = {6, 9, 11}
    board_joints = {(6, 16), (6, 34), (9, 11), (9, 28), (11, 20), (11, 37)}

    for (x, y) in top_mask:
        if is_border_4(table_full, x, y):
            px(img, x, y, floorwood[0])
            continue

        # Front step bevel between flat top plane and 2px front vertical rim
        if (x, y + 1) not in top_mask and (x, y + 1) in table_full:
            nx = (x - cx) / rx
            px(img, x, y, floorwood[3] if nx < -0.2 else (floorwood[2] if nx < 0.4 else floorwood[1]))
            continue

        nx = (x - cx) / rx
        ny = (y - cy_top) / ry
        light = -0.45 * nx - 0.40 * ny

        # Warm honey base gradient
        if light > 0.34:
            col = orange[5]
        elif light > 0.06:
            col = orange[4]
        elif light > -0.20:
            col = floorwood[5]
        else:
            col = floorwood[4]

        # Subtle wood grain streaks along planks
        grain_hash = (x // 4 + y * 7) % 9
        if grain_hash == 0 and y not in plank_seams:
            col = floorwood[4] if light > 0.05 else floorwood[3]
        elif grain_hash == 4 and light > -0.10 and y not in plank_seams:
            col = orange[5] if light > 0.15 else orange[4]

        # Lengthwise plank grooves + highlight bevel right below groove
        if y in plank_seams:
            col = floorwood[3] if light > 0.0 else floorwood[2]
        elif (y - 1) in plank_seams and light > -0.15:
            col = orange[5] if light > 0.12 else orange[4]

        # Short vertical board-end joints between planks
        for (sy, jx) in board_joints:
            if x == jx and sy - 2 <= y <= sy:
                col = floorwood[2]

        # Bright honey specular highlight along upper-left rim bevel & front-left lip bevel
        if (x, y - 1) not in top_mask and nx < 0.35:
            col = orange[5]
        if (x, y + 2) not in top_mask and (x, y + 2) in table_full and -0.65 < nx < 0.20 and y not in plank_seams:
            col = orange[5]

        px(img, x, y, col)

    return img


def draw_hooded_pack(rng: random.Random) -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    brick = PAL["brick"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    soil = PAL["soil"]

    # 1. Ground contact shadow
    for y in range(27, 31):
        for x in range(4, 29):
            d = ellipse_dist(x, y, 16.2, 28.7, 11.8, 2.1)
            if d <= 1.0:
                px(img, x, y, ink[0] if d < 0.70 else soil[0])

    # 2. Side leather/webbing shoulder strap wings peeking on left & right edges
    for y in range(15, 25):
        # Left lit strap loop
        px(img, 4, y, wood[0])
        if 16 <= y <= 23:
            px(img, 5, y, wood[4] if y < 20 else wood[3])
        # Right shaded strap loop
        px(img, 27, y, wood[0])
        if 16 <= y <= 23:
            px(img, 26, y, wood[2] if y < 20 else wood[1])

    # 3. Deep brick-red rain hood thrown back behind the open mouth (y=1..10, x=6..25)
    hood_mask: set[tuple[int, int]] = set()
    for y in range(1, 11):
        for x in range(6, 26):
            # Plump folded-back hood dome wrapping slightly around upper rear shoulders
            d_top = ellipse_dist(x, y, 15.5, 5.8, 9.8, 4.9)
            if d_top <= 1.0:
                hood_mask.add((x, y))

    for (x, y) in hood_mask:
        if is_border_4(hood_mask, x, y):
            px(img, x, y, brick[0])
            continue

        nx = (x - 15.5) / 9.5
        # Upper rolled canvas fold of thrown-back hood (y=2..4)
        y_fold = round(4.4 + 0.9 * (nx * nx))
        if y < y_fold:
            light = -0.55 * nx + 0.25 * (4.5 - y)
            if light > 0.55:
                col = brick[6]
            elif light > 0.20:
                col = brick[5]
            elif light > -0.15:
                col = brick[4]
            else:
                col = brick[3]
        elif y == y_fold:
            # Deep fold crease showing volume of the thrown-back rain hood
            col = brick[2] if nx < 0.2 else brick[1]
        else:
            # Exposed inner tan-canvas hood lining flipped back just behind the collar
            if abs(nx) < 0.76 and y <= 7:
                col = cha[6] if nx < -0.25 else (cha[5] if nx < 0.25 else cha[4])
            else:
                # Outer brick-red hood sides draping down behind shoulders
                col = brick[4] if nx < -0.3 else (brick[3] if nx < 0.2 else brick[2])

        px(img, x, y, col)

    # Two flipped-back leather hood latch tabs at top corners of thrown-back hood
    for (tx, is_l) in ((8, True), (23, False)):
        px(img, tx, 1, wood[0])
        px(img, tx + (1 if is_l else -1), 1, wood[0])
        px(img, tx, 2, yellow[4] if is_l else yellow[3])
        px(img, tx + (1 if is_l else -1), 2, wood[4] if is_l else wood[2])
        px(img, tx, 3, wood[2] if is_l else wood[1])

    # 4. Upright main brick-red canvas rucksack body (y=10..29, x=5..26)
    body_mask: set[tuple[int, int]] = set()
    for y in range(10, 30):
        if y <= 13:
            hw = 8.6 + (y - 10) * 0.45
        elif y <= 26:
            hw = 10.5
        elif y == 27:
            hw = 10.1
        elif y == 28:
            hw = 9.3
        else:
            hw = 7.8
        for x in range(5, 27):
            if abs(x - 15.5) <= hw:
                body_mask.add((x, y))

    for (x, y) in body_mask:
        if is_border_4(body_mask, x, y):
            px(img, x, y, brick[0])
            continue

        nx = (x - 15.5) / 10.5
        ny = (y - 19.0) / 10.0
        light = -0.58 * nx - 0.22 * ny + 0.15 * (1.0 - nx * nx)
        # Subtle canvas weave grain
        weave = 0.06 if ((x + y) % 4 == 0) else (-0.05 if ((x - y) % 5 == 0) else 0.0)
        val = light + weave

        if y >= 28:
            # Reinforced bottom canvas welt
            col = brick[2] if nx < -0.2 else brick[1]
        elif val > 0.36:
            col = brick[5]
        elif val > 0.08:
            col = brick[4]
        elif val > -0.20:
            col = brick[3]
        elif val > -0.45:
            col = brick[2]
        else:
            col = brick[1]

        # Recessed vertical valley between the two front pockets
        if x in (15, 16) and 17 <= y <= 27:
            col = brick[1] if x == 15 else brick[2]

        px(img, x, y, col)

    # 5. Gathered canvas collar & exposed dark oval mouth (y=7..14, x=7..24)
    collar_mask: set[tuple[int, int]] = set()
    mouth_mask: set[tuple[int, int]] = set()
    for y in range(7, 15):
        for x in range(7, 25):
            if ellipse_dist(x, y, 15.5, 10.6, 8.6, 3.6) <= 1.0:
                collar_mask.add((x, y))
            if ellipse_dist(x, y, 15.5, 10.6, 6.5, 2.25) <= 1.0:
                mouth_mask.add((x, y))

    for (x, y) in collar_mask:
        if (x, y) in mouth_mask:
            continue
        # Crisp dark seam separating collar back edge from thrown-back hood lining
        if (x, y - 1) not in collar_mask and y <= 8:
            px(img, x, y, brick[0])
            continue
        if (x, y + 1) not in collar_mask and y >= 13:
            px(img, x, y, brick[1] if x < 16 else brick[0])
            continue
        if (x - 1, y) not in collar_mask or (x + 1, y) not in collar_mask:
            px(img, x, y, brick[0])
            continue

        nx = (x - 15.5) / 8.5
        ny = (y - 10.6) / 3.6
        if nx + 0.4 * ny < -0.25:
            col = brick[6]
        elif nx + 0.4 * ny < 0.25:
            col = brick[5]
        elif nx < 0.55:
            col = brick[4]
        else:
            col = brick[3]

        # Gathered drawstring stitches around collar rim
        if y in (13, 14) and x in (10, 13, 18, 21):
            col = cream[4] if x < 16 else cream[2]
        px(img, x, y, col)

    # Dark oval mouth interior (deep shadow inside open sack)
    for (x, y) in mouth_mask:
        if is_border_4(mouth_mask, x, y):
            px(img, x, y, brick[0])
        else:
            nx = (x - 15.5) / 6.5
            ny = (y - 10.6) / 2.25
            # Deep dark cavity with slight inner-wall gradient on lower-right
            if nx > 0.25 and ny > 0.15:
                px(img, x, y, ink[1])
            else:
                px(img, x, y, ink[0])

    # Small drawstring cinch toggle hanging at front-center below collar
    px(img, 15, 14, cream[4])
    px(img, 16, 14, cream[2])
    px(img, 15, 15, wood[2])

    # 6. Two bulging front pockets side-by-side (Left: x=6..14, Right: x=17..25, y=16..28)
    pockets = [
        (6, 14, True),   # Left pocket
        (17, 25, False), # Right pocket
    ]

    for (x0, x1, is_left_p) in pockets:
        pcx = 0.5 * (x0 + x1)
        # Drop shadow cast onto main pack body to the right and bottom of each bulging pocket
        for sy in range(18, 28):
            if (x1 + 1, sy) in body_mask and not is_border_4(body_mask, x1 + 1, sy):
                px(img, x1 + 1, sy, brick[0] if sy >= 22 else brick[1])

        p_mask: set[tuple[int, int]] = set()
        for y in range(16, 29):
            for x in range(x0, x1 + 1):
                # Rounded corners on top & bottom of bulging pouch
                if y == 16 and x in (x0, x1):
                    continue
                if y == 28 and x in (x0, x1):
                    continue
                p_mask.add((x, y))

        for (x, y) in p_mask:
            if is_border_4(p_mask, x, y):
                # Soften top-left pocket seam slightly so top plane reads angled upward
                if y == 16 and x < pcx + 1:
                    px(img, x, y, brick[1])
                else:
                    px(img, x, y, brick[0])
                continue

            nx = (x - pcx) / 4.2
            # Upward-facing 3/4 pocket top plane & curved pocket flap (y=17..20)
            y_flap_edge = 20 if x not in (x0 + 1, x1 - 1) else 19
            if y <= 18:
                # 3/4 top plane of pocket catching strong top-left light
                if nx < 0.0:
                    col = brick[6] if is_left_p else brick[5]
                elif nx < 0.45:
                    col = brick[5] if is_left_p else brick[4]
                else:
                    col = brick[4] if is_left_p else brick[3]
            elif y < y_flap_edge:
                col = brick[5] if nx < -0.2 else (brick[4] if nx < 0.35 else brick[3])
            elif y == y_flap_edge:
                # Pocket flap bottom edge outline
                col = brick[1] if nx < 0.2 else brick[0]
            else:
                # Plump spherical bulging pouch belly below flap (y=21..27)
                ny = (y - 23.5) / 3.8
                light = -0.52 * nx - 0.38 * ny + 0.32 * (1.0 - 0.65 * (nx * nx + ny * ny))
                if not is_left_p:
                    light -= 0.08
                if y == y_flap_edge + 1:
                    light -= 0.22  # Cast shadow immediately beneath pocket flap

                if light > 0.40:
                    col = brick[6]
                elif light > 0.16:
                    col = brick[5]
                elif light > -0.08:
                    col = brick[4]
                elif light > -0.32:
                    col = brick[3]
                else:
                    col = brick[2] if y < 27 else brick[1]

            px(img, x, y, col)

        # Vertical leather strap + brass buckle stud closing each pocket flap
        sx = int(round(pcx))
        px(img, sx, 18, wood[4] if is_left_p else wood[3])
        px(img, sx, 19, wood[3] if is_left_p else wood[2])
        px(img, sx, 20, wood[1])
        px(img, sx, 21, yellow[4] if is_left_p else yellow[3])
        px(img, sx, 22, wood[2] if is_left_p else wood[1])
        px(img, sx, 23, wood[0])

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20261212)

    # Keep ImageDraw referenced cleanly per contract
    _ = ImageDraw

    sprites = [
        ("fa-camp-cookfire-bell", (32, 16), draw_cookfire_bell(rng)),
        ("fa-camp-pannier-table", (48, 32), draw_pannier_table(rng)),
        ("fa-camp-hooded-pack", (32, 32), draw_hooded_pack(rng)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, ALLOWED_RGB, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()