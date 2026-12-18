import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for cols in RAMP_RGBA.values() for rgba in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMP_RGBA[ramp][idx]


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_berry_ball(
    img: Image.Image,
    cx: float,
    cy: float,
    r: float,
    ramp_cols: list[tuple[int, int, int, int]],
    dimple_offset: tuple[int, int] = (1, -1),
) -> None:
    """Draws a shaded spherical berry ball with its own dark ramp outline and berry crown dimple."""
    w, h = img.size
    inside: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - r - 2)), min(h, int(cy + r + 3))):
        for x in range(max(0, int(cx - r - 2)), min(w, int(cx + r + 3))):
            if math.hypot(x - cx, y - cy) <= r:
                inside.add((x, y))

    for x, y in inside:
        is_edge = (
            (x - 1, y) not in inside
            or (x + 1, y) not in inside
            or (x, y - 1) not in inside
            or (x, y + 1) not in inside
        )
        if is_edge:
            put(img, x, y, ramp_cols[0])
            continue

        nx = (x - cx) / r
        ny = (y - cy) / r
        d_hi = math.hypot(nx + 0.36, ny + 0.38)

        if d_hi < 0.27:
            c = ramp_cols[5]
        elif d_hi < 0.62:
            c = ramp_cols[4]
        elif d_hi < 1.00:
            c = ramp_cols[3]
        elif d_hi < 1.30:
            c = ramp_cols[2]
        else:
            # Subtle bottom-right bounce light next to outline, deep shadow just above it
            if math.hypot(nx, ny) > 0.72:
                c = ramp_cols[2]
            else:
                c = ramp_cols[1]
        put(img, x, y, c)

    # Small berry calyx dimple & drupelet glint for unmistakable berry texture
    dx = int(round(cx + dimple_offset[0]))
    dy = int(round(cy + dimple_offset[1]))
    if (dx, dy) in inside and (dx + 1, dy) in inside and (dx - 1, dy) in inside:
        put(img, dx, dy, ramp_cols[1])
        put(img, dx - 1, dy, ramp_cols[4])
    bx = int(round(cx - 1))
    by = int(round(cy + 1))
    if (bx, by) in inside:
        put(img, bx, by, ramp_cols[4])


def build_fairy_berry_ball_pit() -> Image.Image:
    """32x32 px: Low scalloped tub of folded leaves holding 5 large pink & purple berry balls,
    one nestled in a dip in the front rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = RAMP_RGBA["foliage"]
    pink_ramp = [
        col("pink", 0),
        col("pink", 1),
        col("pink", 2),
        col("pink", 3),
        col("pink", 4),
        col("pink", 5),
    ]
    purple_ramp = [
        col("ink", 0),
        col("ink", 1),
        col("rooftile", 1),
        col("navy", 4),
        col("navy", 5),
        col("white", 3),
    ]

    # 1. Soft opaque contact shadow under the tub base
    for y in range(25, 31):
        for x in range(4, 29):
            dx = (x - 16.2) / 12.2
            dy = (y - 26.8) / 3.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, col("ink", 0) if d > 0.72 else fol[0])

    # 2. Back scalloped folded-leaf rim (5 overlapping leaf lobes forming the rear wall)
    back_lobes = [
        (5.2, 13.5, 4.2, 4.8, -0.45, True),
        (9.8, 9.2, 4.4, 5.0, -0.20, True),
        (15.5, 8.2, 4.6, 4.8, 0.0, True),
        (21.2, 9.2, 4.4, 5.0, 0.20, False),
        (25.8, 13.5, 4.2, 4.8, 0.45, False),
    ]
    for lcx, lcy, rx, ry, tilt, is_left in back_lobes:
        lobe_pts: set[tuple[int, int]] = set()
        for y in range(3, 19):
            for x in range(1, 31):
                ux = x - lcx
                uy = y - lcy
                rx_rot = ux * math.cos(tilt) + uy * math.sin(tilt)
                ry_rot = -ux * math.sin(tilt) + uy * math.cos(tilt)
                # Pointed scalloped leaf tip at top
                tip_narrow = 1.0 + max(0.0, -ry_rot / ry) * 0.35
                val = ((rx_rot * tip_narrow) / rx) ** 2 + (ry_rot / ry) ** 2
                if val <= 1.0:
                    lobe_pts.add((x, y))

        for x, y in lobe_pts:
            is_edge = (
                (x - 1, y) not in lobe_pts
                or (x + 1, y) not in lobe_pts
                or (x, y - 1) not in lobe_pts
                or (x, y + 1) not in lobe_pts
            )
            if is_edge:
                put(img, x, y, fol[0])
            else:
                rel_y = (y - (lcy - ry)) / (2.0 * ry)
                if rel_y < 0.26:
                    put(img, x, y, fol[6] if is_left else fol[5])
                elif rel_y < 0.48:
                    put(img, x, y, fol[5] if is_left else fol[4])
                elif rel_y < 0.70:
                    put(img, x, y, fol[3] if is_left else fol[2])
                else:
                    put(img, x, y, fol[1])
                # Leaf central midrib vein
                if abs(x - int(round(lcx))) == 0 and 0.22 < rel_y < 0.68:
                    put(img, x, y, fol[5] if is_left else fol[4])

    # 3. Recessed dark leafy interior hollow of the pit
    for y in range(9, 23):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 15.5) / 6.2
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, fol[0] if y > 13 else fol[1])

    # 4. Four large berry balls inside the back & sides of the tub
    draw_berry_ball(img, 11.2, 10.4, 4.5, purple_ramp, dimple_offset=(1, -1))
    draw_berry_ball(img, 19.8, 10.4, 4.5, pink_ramp, dimple_offset=(1, -1))
    draw_berry_ball(img, 7.6, 15.0, 4.6, pink_ramp, dimple_offset=(-1, -1))
    draw_berry_ball(img, 23.4, 15.0, 4.6, purple_ramp, dimple_offset=(1, -1))

    # 5. Fifth large berry ball nestled in the dip of the front rim
    # Drawn before the lower folded front rim wraps underneath its bottom edge
    draw_berry_ball(img, 15.5, 18.0, 4.7, pink_ramp, dimple_offset=(1, 0))

    # 6. Front scalloped tub wall made of overlapping folded leaves with a central U-dip
    # 6a. Center-bottom folded saddle leaf cradling the front berry ball (y=21..28, x=9..22)
    center_leaf: set[tuple[int, int]] = set()
    for x in range(9, 23):
        dip_top = int(round(22.2 - 0.12 * ((x - 15.5) ** 2)))
        dip_top = max(20, min(22, dip_top))
        scallop_bot = int(round(28.3 - 0.08 * ((x - 15.5) ** 2)))
        for y in range(dip_top, scallop_bot + 1):
            center_leaf.add((x, y))

    for x, y in center_leaf:
        is_edge = (
            (x - 1, y) not in center_leaf
            or (x + 1, y) not in center_leaf
            or (x, y - 1) not in center_leaf
            or (x, y + 1) not in center_leaf
        )
        if is_edge:
            put(img, x, y, fol[0])
        else:
            if (x, y - 1) not in center_leaf or (x, y - 2) not in center_leaf:
                put(img, x, y, fol[5] if x < 16 else fol[4])
            elif y < 25:
                put(img, x, y, fol[3] if x <= 16 else fol[2])
            else:
                put(img, x, y, fol[2] if x < 15 else fol[1])
            if x == 15 and 23 <= y <= 26:
                put(img, x, y, fol[4])

    # 6b. Left-front folded leaf sweeping down-right to form the left side of the front dip
    left_leaf: set[tuple[int, int]] = set()
    for x in range(2, 14):
        if x <= 4:
            top_y = 14 + (4 - x)
        elif x <= 9:
            top_y = 16
        else:
            # Curves smoothly down into the central rim dip around x=11..13
            top_y = 16 + int(round(1.4 * (x - 9)))
        bot_y = int(round(23.5 + 0.55 * (x - 2) - 0.03 * ((x - 8) ** 2)))
        bot_y = min(27, max(top_y + 3, bot_y))
        if x == 2:
            bot_y = min(bot_y, 20)
        elif x == 3:
            bot_y = min(bot_y, 23)
        for y in range(top_y, bot_y + 1):
            left_leaf.add((x, y))

    for x, y in left_leaf:
        is_edge = (
            (x - 1, y) not in left_leaf
            or (x + 1, y) not in left_leaf
            or (x, y - 1) not in left_leaf
            or (x, y + 1) not in left_leaf
        )
        if is_edge:
            put(img, x, y, fol[0])
        else:
            # Rolled top leaf fold highlight
            if (x, y - 1) not in left_leaf or (
                (x, y - 2) not in left_leaf and x <= 10
            ):
                put(img, x, y, fol[6] if x <= 8 else fol[5])
            elif y <= 20:
                put(img, x, y, fol[4])
            elif y <= 23:
                put(img, x, y, fol[3])
            else:
                put(img, x, y, fol[2])
            # Diagonal folded leaf vein
            if y - x == 13 and 5 <= x <= 10:
                put(img, x, y, fol[5])
            if y - x == 14 and 5 <= x <= 10:
                put(img, x, y, fol[2])

    # 6c. Right-front folded leaf sweeping down-left to form the right side of the front dip
    right_leaf: set[tuple[int, int]] = set()
    for x in range(18, 30):
        mx = 31 - x
        if mx <= 4:
            top_y = 14 + (4 - mx)
        elif mx <= 9:
            top_y = 16
        else:
            top_y = 16 + int(round(1.4 * (mx - 9)))
        bot_y = int(round(23.5 + 0.55 * (mx - 2) - 0.03 * ((mx - 8) ** 2)))
        bot_y = min(27, max(top_y + 3, bot_y))
        if mx == 2:
            bot_y = min(bot_y, 20)
        elif mx == 3:
            bot_y = min(bot_y, 23)
        for y in range(top_y, bot_y + 1):
            right_leaf.add((x, y))

    for x, y in right_leaf:
        is_edge = (
            (x - 1, y) not in right_leaf
            or (x + 1, y) not in right_leaf
            or (x, y - 1) not in right_leaf
            or (x, y + 1) not in right_leaf
        )
        if is_edge:
            put(img, x, y, fol[0])
        else:
            # Shaded slightly cooler/darker on the right side for top-left lighting
            if (x, y - 1) not in right_leaf or (
                (x, y - 2) not in right_leaf and x >= 21
            ):
                put(img, x, y, fol[5] if x <= 23 else fol[4])
            elif y <= 20:
                put(img, x, y, fol[3] if x <= 24 else fol[2])
            elif y <= 23:
                put(img, x, y, fol[2])
            else:
                put(img, x, y, fol[1])
            # Diagonal folded leaf vein
            mx = 31 - x
            if y - mx == 13 and 5 <= mx <= 10:
                put(img, x, y, fol[4])
            if y - mx == 14 and 5 <= mx <= 10:
                put(img, x, y, fol[1])

    return img


def draw_squat_acorn_foot(
    img: Image.Image, x0: int, y_cap: int, dark: bool = False
) -> None:
    """Draws a 7px-wide squat acorn foot (knobby dark cupule cap + plump golden nut base)."""
    dw = RAMP_RGBA["darkwood"]
    fw = RAMP_RGBA["floorwood"]
    wd = RAMP_RGBA["wood"]

    if dark:
        # Recessed back acorn foot peeking behind front bench beam
        for dx in range(1, 5):
            put(img, x0 + dx, y_cap, dw[0])
            put(img, x0 + dx, y_cap + 1, dw[2] if dx % 2 == 1 else dw[1])
            put(img, x0 + dx, y_cap + 2, wd[1] if dx < 3 else wd[0])
        put(img, x0 + 2, y_cap + 3, dw[0])
        put(img, x0 + 3, y_cap + 3, dw[0])
        return

    # Textured knobby acorn cupule cap (2 rows: y_cap, y_cap + 1)
    for dx in range(0, 7):
        if dx in (0, 6):
            put(img, x0 + dx, y_cap, dw[0])
            put(img, x0 + dx, y_cap + 1, dw[0])
        else:
            c_top = dw[4] if (dx % 2 == 1 and dx <= 3) else dw[3] if dx <= 4 else dw[2]
            c_bot = dw[2] if (dx % 2 == 1) else dw[3] if dx <= 3 else dw[1]
            put(img, x0 + dx, y_cap, c_top)
            put(img, x0 + dx, y_cap + 1, c_bot)

    # Squat rounded acorn nut body (2 rows: y_cap + 2, y_cap + 3) + bottom point (y_cap + 4)
    nut_row1 = [wd[0], fw[5], fw[4], fw[3], fw[2], wd[0]]
    nut_row2 = [wd[0], fw[4], fw[3], fw[2], fw[1], wd[0]]
    for i, c_px in enumerate(nut_row1):
        put(img, x0 + 1 if i == 0 else x0 + i, y_cap + 2, c_px)
    # Explicit symmetric 5px nut width (x0+1 .. x0+5)
    put(img, x0 + 1, y_cap + 2, wd[0])
    put(img, x0 + 2, y_cap + 2, fw[5])
    put(img, x0 + 3, y_cap + 2, fw[4])
    put(img, x0 + 4, y_cap + 2, fw[2])
    put(img, x0 + 5, y_cap + 2, wd[0])

    put(img, x0 + 1, y_cap + 3, wd[0])
    put(img, x0 + 2, y_cap + 3, fw[4])
    put(img, x0 + 3, y_cap + 3, fw[3])
    put(img, x0 + 4, y_cap + 3, fw[1])
    put(img, x0 + 5, y_cap + 3, wd[0])

    # Bottom outline & tiny acorn tip
    put(img, x0 + 2, y_cap + 4, wd[0])
    put(img, x0 + 3, y_cap + 4, wd[0])
    put(img, x0 + 4, y_cap + 4, wd[0])


def build_clothespin_park_bench() -> Image.Image:
    """48x16 px: Two oversized wooden clothespins lying parallel on squat acorn feet
    to make a bench, with their forked jaws and dark springs exposed at one end."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    wd = RAMP_RGBA["wood"]
    cd = RAMP_RGBA["cedar"]
    st = RAMP_RGBA["steel"]
    kr = RAMP_RGBA["kuro"]
    dw = RAMP_RGBA["darkwood"]

    # 1. Ground contact shadows under left and right acorn foot pairs & bench span
    for x in range(4, 15):
        put(img, x, 14, col("ink", 0) if x in (4, 14) else dw[0])
    for x in range(6, 14):
        put(img, x, 15, col("ink", 0))
    for x in range(23, 34):
        put(img, x, 14, col("ink", 0) if x in (23, 33) else dw[0])
    for x in range(25, 33):
        put(img, x, 15, col("ink", 0))
    for x in range(15, 23):
        put(img, x, 14, col("ink", 0))

    # 2. Back squat acorn feet peeking behind the bench (3/4 depth)
    draw_squat_acorn_foot(img, 4, 10, dark=True)
    draw_squat_acorn_foot(img, 23, 10, dark=True)

    # 3. BACK CLOTHESPIN (y=0..5, x=1..45)
    # 3a. Main wooden body & sculpted clothespin pinch-waist (x=1..30)
    for x in range(1, 31):
        in_waist = x in (7, 8)
        is_left_cap = x == 1
        if is_left_cap:
            for y in range(1, 5):
                put(img, x, y, wd[0])
            continue

        top_y = 1 if in_waist else 0
        put(img, x, top_y, wd[0])
        if not in_waist:
            # Lit top plane (y=1..3) + front vertical thickness (y=4)
            hi = cd[5] if x < 18 else cd[4]
            mid = cd[4] if x < 22 else cd[3]
            # Subtle wood grain streaks
            if x in (12, 13, 21, 22):
                mid = cd[3]
            put(img, x, 1, hi)
            put(img, x, 2, mid)
            put(img, x, 3, cd[3] if x < 20 else cd[2])
        else:
            # Sculpted waist dip
            put(img, x, 2, cd[4])
            put(img, x, 3, cd[3])
        put(img, x, 4, wd[3] if x < 18 else wd[2])
        put(img, x, 5, wd[0])

    # Subtle lever groove seam on back clothespin body
    for x in range(3, 27):
        if x not in (7, 8, 16, 17):
            put(img, x, 2, cd[3] if x < 15 else cd[2])

    # 3b. Dark metal coil spring & wire clamp arm on back clothespin (x=27..35)
    for x in range(27, 31):
        put(img, x, 2, kr[1])
    put(img, 27, 1, kr[0])
    put(img, 27, 3, kr[0])
    for x in range(31, 36):
        put(img, x, 0, kr[0])
        put(img, x, 5, kr[0])
        if x in (31, 35):
            put(img, x, 1, st[0])
            put(img, x, 2, st[1])
            put(img, x, 3, st[0])
            put(img, x, 4, kr[0])
        else:
            # Coil turns with top-left metallic sheen
            is_rib = x in (32, 34)
            put(img, x, 1, st[3] if is_rib else st[1])
            put(img, x, 2, st[2] if is_rib else st[0])
            put(img, x, 3, st[1] if is_rib else st[0])
            put(img, x, 4, kr[1] if is_rib else kr[0])

    # 3c. Forked wooden jaws on back clothespin (x=36..45) with open transparent mouth
    for x in range(36, 46):
        # Upper prong (y=0..2)
        if x < 45:
            put(img, x, 0, wd[0])
            put(img, x, 1, cd[4] if x < 41 else cd[3])
            if x not in (39, 40) and x < 43:
                put(img, x, 2, wd[0])
        else:
            put(img, x, 1, wd[0])

        # Open mouth at y=3 (and gripper notch at x=39..40, flared mouth at x=43..45)
        # Lower prong (y=4..5)
        if x < 45:
            put(img, x, 4, cd[3] if x < 41 else wd[4])
            put(img, x, 5, wd[0])
            if x in (36, 37):
                put(img, x, 3, wd[0])
        else:
            put(img, x, 4, wd[0])

    # 4. FRONT CLOTHESPIN (y=6..12, x=2..46, shifted +1px right for crisp 3/4 perspective)
    # 4a. Main wooden bench plank & sculpted waist (x=2..31)
    for x in range(2, 32):
        in_waist = x in (8, 9)
        is_left_cap = x == 2
        if is_left_cap:
            for y in range(7, 12):
                put(img, x, y, wd[0])
            continue

        top_y = 7 if in_waist else 6
        put(img, x, top_y, wd[0])
        if not in_waist:
            # Top plane (3px: y=7..9) + front vertical face (2px: y=10..11) + bottom outline (y=12)
            put(img, x, 7, cd[6] if x < 16 else cd[5])
            grain1 = cd[4] if x in (11, 12, 20, 21, 22) else cd[5]
            grain2 = cd[3] if x in (14, 15, 24, 25) else cd[4]
            put(img, x, 8, grain1 if x < 24 else cd[4])
            put(img, x, 9, grain2 if x < 26 else cd[3])
        else:
            put(img, x, 8, cd[5])
            put(img, x, 9, cd[4])

        # Front vertical face showing 3/4 depth and wood grain
        put(img, x, 10, cd[2] if x < 20 else wd[4])
        put(img, x, 11, wd[3] if x < 18 else wd[2])
        put(img, x, 12, wd[0])

    # Subtle clothespin lever seam along front wooden plank
    for x in range(4, 28):
        if x not in (8, 9, 18):
            put(img, x, 9, cd[3])

    # 4b. Dark metal coil spring & wire torsion arm on front clothespin (x=28..36)
    for x in range(28, 32):
        put(img, x, 8, kr[1])
        put(img, x, 9, kr[0])
    put(img, 28, 7, kr[0])
    put(img, 28, 10, kr[0])
    for x in range(32, 37):
        put(img, x, 6, kr[0])
        put(img, x, 12, kr[0])
        if x in (32, 36):
            put(img, x, 7, st[0])
            put(img, x, 8, st[1])
            put(img, x, 9, st[0])
            put(img, x, 10, kr[1])
            put(img, x, 11, kr[0])
        else:
            is_rib = x in (33, 35)
            put(img, x, 7, st[4] if x == 33 else (st[3] if is_rib else st[1]))
            put(img, x, 8, st[2] if is_rib else st[1])
            put(img, x, 9, st[2] if is_rib else st[0])
            put(img, x, 10, st[1] if is_rib else kr[1])
            put(img, x, 11, kr[1] if is_rib else kr[0])

    # 4c. Forked wooden jaws on front clothespin (x=37..46, y=6..12)
    for x in range(37, 47):
        # Upper jaw prong (y=6..8)
        if x < 46:
            put(img, x, 6, wd[0])
            put(img, x, 7, cd[5] if x < 42 else cd[4])
            if x not in (40, 41) and x < 44:
                put(img, x, 8, wd[2] if x in (38, 39) else wd[0])
        else:
            put(img, x, 7, wd[0])

        # Open transparent mouth along y=9 (widened at gripper bite x=40..41 and flared tip x=44..46)
        if x == 37:
            put(img, x, 9, wd[0])

        # Lower jaw prong (y=10..12)
        if x < 46:
            if x not in (40, 41):
                put(img, x, 10, cd[4] if x < 42 else cd[3])
            else:
                put(img, x, 10, wd[0])
            put(img, x, 11, wd[3] if x < 42 else wd[2])
            put(img, x, 12, wd[0])
        else:
            put(img, x, 10, wd[0])
            put(img, x, 11, wd[0])

    # 5. Front squat acorn feet supporting the bench at both ends
    draw_squat_acorn_foot(img, 7, 11, dark=False)
    draw_squat_acorn_foot(img, 26, 11, dark=False)

    return img


def point_in_triangle(
    px: float,
    py: float,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    cx: float,
    cy: float,
) -> bool:
    d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
    d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
    d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def build_daisy_sundial() -> Image.Image:
    """32x32 px: A carved white daisy rests flat on a low stump, its yellow center
    supporting a single upright triangular green pointer."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = RAMP_RGBA["wood"]
    dw = RAMP_RGBA["darkwood"]
    cd = RAMP_RGBA["cedar"]
    wh = RAMP_RGBA["white"]
    yl = RAMP_RGBA["yellow"]
    gr = RAMP_RGBA["green"]

    # 1. Soft opaque contact shadow under the flaring stump roots
    for y in range(25, 31):
        for x in range(3, 29):
            dx = (x - 16.0) / 12.6
            dy = (y - 27.2) / 3.4
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, col("ink", 0) if d > 0.70 else dw[0])

    # 2. Low wooden stump (y=13..29, x=3..28) with cylindrical bark & root flares
    stump_pts: set[tuple[int, int]] = set()
    for y in range(13, 30):
        for x in range(3, 29):
            # Top ellipse around cy=16.5, rx=10.8, ry=4.8
            if y <= 17:
                if ((x - 15.5) / 10.8) ** 2 + ((y - 16.5) / 4.8) ** 2 <= 1.0:
                    stump_pts.add((x, y))
            else:
                # Cylindrical trunk flaring gently into roots below y=23
                flare = 0.0 if y < 23 else (y - 22) * 0.42
                half_w = 10.6 + flare
                # Scalloped root toes along the bottom edge
                root_wave = 0.9 * math.cos((x - 15.5) * 0.58)
                bot_curve = 27.5 + 1.2 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / (half_w + 0.5)) ** 2)) + root_wave * 0.55
                if abs(x - 15.5) <= half_w and y <= int(round(bot_curve)):
                    stump_pts.add((x, y))

    for x, y in stump_pts:
        is_edge = (
            (x - 1, y) not in stump_pts
            or (x + 1, y) not in stump_pts
            or (x, y - 1) not in stump_pts
            or (x, y + 1) not in stump_pts
        )
        if is_edge:
            put(img, x, y, wd[0])
            continue

        if y <= 18 and ((x - 15.5) / 9.8) ** 2 + ((y - 16.2) / 3.8) ** 2 <= 1.0:
            # Cut wood top surface visible in clefts between petals
            put(img, x, y, cd[5] if x < 16 else cd[4])
        else:
            # Cylindrical bark shading from top-left light + vertical bark ridges
            nx = (x - 15.5) / 11.5
            if nx < -0.45:
                base_idx = 5
            elif nx < 0.05:
                base_idx = 4
            elif nx < 0.48:
                base_idx = 3
            elif nx < 0.75:
                base_idx = 2
            else:
                base_idx = 1

            # Vertical bark crevices & ridge highlights
            if x in (8, 13, 18, 22) and (y + x) % 5 != 0:
                bark_c = wd[max(1, base_idx - 2)]
            elif x in (6, 9, 14, 19) and y < 26:
                bark_c = wd[min(5, base_idx + 1)]
            else:
                bark_c = wd[base_idx]

            if y >= 27 and base_idx <= 2:
                bark_c = dw[1]
            put(img, x, y, bark_c)

    # Small carved bark knot on front-left of stump
    put(img, 10, 23, wd[1])
    put(img, 11, 23, wd[0])
    put(img, 10, 24, wd[4])
    put(img, 11, 24, wd[2])

    # 3. Carved white daisy resting flat on top of the stump (12 hour-marker petals)
    cx, cy = 15.5, 13.4
    aspect = 12.6 / 8.0

    def daisy_petal_info(px: int, py: int) -> tuple[bool, bool, int]:
        """Returns (inside_flower, is_groove, sector_idx) in foreshortened top-down plane."""
        u = px - cx
        v = (py - cy) * aspect
        r = math.hypot(u, v)
        if r < 3.6:
            return (True, False, 0)
        theta = math.atan2(v, u)
        if theta < 0:
            theta += 2.0 * math.pi
        sector_w = (2.0 * math.pi) / 12.0
        sector_idx = int(((theta + sector_w * 0.5) % (2.0 * math.pi)) // sector_w)
        center_ang = sector_idx * sector_w
        diff = abs(((theta - center_ang + math.pi) % (2.0 * math.pi)) - math.pi)
        t = diff / (sector_w * 0.5)  # 0 at petal centerline, 1 at cleft between petals
        r_max = 5.1 + 7.5 * ((1.0 - (t ** 1.75)) ** 0.62)
        if r > r_max:
            return (False, False, sector_idx)
        is_groove = (t > 0.82 and r > 5.0)
        return (True, is_groove, sector_idx)

    top_petals: set[tuple[int, int]] = set()
    groove_pts: set[tuple[int, int]] = set()
    for y in range(4, 23):
        for x in range(2, 30):
            inside, is_grv, _ = daisy_petal_info(x, y)
            if inside:
                top_petals.add((x, y))
                if is_grv:
                    groove_pts.add((x, y))

    # 3a. Carved 3D thickness rim underneath front & side petals (shifted +1..+2 px in Y)
    carved_rim: set[tuple[int, int]] = set()
    for x, y in top_petals:
        carved_rim.add((x, y + 1))
        if y >= 15:
            carved_rim.add((x, y + 2))

    for x, y in carved_rim:
        if (x, y) in top_petals:
            continue
        is_rim_bot = (
            (x, y + 1) not in carved_rim
            or (x - 1, y) not in carved_rim
            or (x + 1, y) not in carved_rim
        )
        if is_rim_bot:
            put(img, x, y, wh[0])
        else:
            put(img, x, y, wh[2] if x < 16 else wh[1])

    # 3b. Top carved surface of the 12 white daisy petals + cast sundial shadow
    for x, y in top_petals:
        is_edge = (
            (x - 1, y) not in top_petals
            or (x + 1, y) not in top_petals
            or (x, y - 1) not in top_petals
            or (x, y + 1) not in top_petals
        )
        if is_edge:
            put(img, x, y, wh[0])
            continue

        if (x, y) in groove_pts:
            put(img, x, y, wh[1] if y < 14 else wh[0])
            continue

        # Cast shadow from the upright green gnomon pointer falling toward bottom-right (4-5 o'clock)
        in_dial_shadow = point_in_triangle(
            float(x), float(y), 16.0, 12.0, 18.5, 14.0, 26.5, 18.0
        )
        if in_dial_shadow:
            put(img, x, y, wh[1] if x < 22 else wh[2])
            continue

        # Top-left directional illumination across carved petals
        light_val = (x - 15.5) * 0.65 + (y - 13.4) * 1.1
        if light_val < -4.0:
            c = wh[6]
        elif light_val < 1.5:
            c = wh[5]
        elif light_val < 6.0:
            c = wh[4]
        else:
            c = wh[3]
        put(img, x, y, c)

    # 4. Raised yellow daisy center disk (cx=15.5, cy=13.2, rx=4.8, ry=3.3)
    center_pts: set[tuple[int, int]] = set()
    for y in range(9, 18):
        for x in range(10, 22):
            if ((x - 15.5) / 4.8) ** 2 + ((y - 13.2) / 3.3) ** 2 <= 1.0:
                center_pts.add((x, y))

    for x, y in center_pts:
        is_edge = (
            (x - 1, y) not in center_pts
            or (x + 1, y) not in center_pts
            or (x, y - 1) not in center_pts
            or (x, y + 1) not in center_pts
        )
        if is_edge:
            put(img, x, y, yl[1] if (x + y < 28) else yl[0])
            continue

        in_dial_shadow = x >= 17 and y >= 12
        if in_dial_shadow:
            put(img, x, y, yl[1] if x == 18 else yl[2])
            continue

        d_hi = math.hypot((x - 13.8) / 4.5, (y - 11.8) / 3.0)
        if d_hi < 0.45:
            c = yl[5]
        elif d_hi < 0.85:
            c = yl[4]
        elif d_hi < 1.25:
            c = yl[3] if (x + y) % 2 == 0 else yl[4]
        else:
            c = yl[2]
        put(img, x, y, c)

    # 5. Single upright triangular green pointer (gnomon) rising from the yellow center
    # Explicit row-by-row pixel map for razor-sharp triangular edges and 3D thickness
    gnomon_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        2: [(16, gr[0])],
        3: [(15, gr[0]), (16, gr[0])],
        4: [(15, gr[0]), (16, gr[5]), (17, gr[0])],
        5: [(14, gr[0]), (15, gr[5]), (16, gr[4]), (17, gr[0])],
        6: [(14, gr[0]), (15, gr[5]), (16, gr[3]), (17, gr[0])],
        7: [(14, gr[0]), (15, gr[5]), (16, gr[4]), (17, gr[1]), (18, gr[0])],
        8: [(13, gr[0]), (14, gr[5]), (15, gr[4]), (16, gr[3]), (17, gr[1]), (18, gr[0])],
        9: [(13, gr[0]), (14, gr[5]), (15, gr[4]), (16, gr[3]), (17, gr[1]), (18, gr[0])],
        10: [(12, gr[0]), (13, gr[5]), (14, gr[4]), (15, gr[3]), (16, gr[2]), (17, gr[1]), (18, gr[0])],
        11: [(12, gr[0]), (13, gr[4]), (14, gr[4]), (15, gr[3]), (16, gr[2]), (17, gr[1]), (18, gr[1]), (19, gr[0])],
        12: [(11, gr[0]), (12, gr[4]), (13, gr[3]), (14, gr[3]), (15, gr[2]), (16, gr[2]), (17, gr[1]), (18, gr[1]), (19, gr[0])],
        13: [(12, gr[0]), (13, gr[0]), (14, gr[2]), (15, gr[2]), (16, gr[1]), (17, gr[0]), (18, gr[0])],
        14: [(14, gr[0]), (15, gr[0]), (16, gr[0]), (17, gr[0])],
    }
    for y, row_pixels in gnomon_rows.items():
        for x, rgba in row_pixels:
            put(img, x, y, rgba)

    return img


def validate_sprite(
    sprite_id: str, img: Image.Image, expected_size: tuple[int, int]
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: non-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to keep PIL import clean and explicit
    _ = ImageDraw

    sprites = [
        ("fa-fairy-berry-ball-pit", (32, 32), build_fairy_berry_ball_pit()),
        ("fa-clothespin-park-bench", (48, 16), build_clothespin_park_bench()),
        ("fa-daisy-sundial", (32, 32), build_daisy_sundial()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_id, sprite_img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()