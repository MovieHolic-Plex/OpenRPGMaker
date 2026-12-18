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


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def stamp_with_outline(
    dest: Image.Image,
    core_pixels: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_col: tuple[int, int, int, int],
) -> None:
    w, h = dest.size
    for (x, y) in core_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in core_pixels:
                dest.putpixel((nx, ny), outline_col)
    for (x, y), col in core_pixels.items():
        if 0 <= x < w and 0 <= y < h:
            dest.putpixel((x, y), col)


def draw_ash_pole(
    dest: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    core_r: float = 1.05,
    seed_offset: int = 0,
) -> None:
    w, h = dest.size
    ash = PAL["cedar"]
    vx = x1 - x0
    vy = y1 - y0
    seg_len_sq = vx * vx + vy * vy
    seg_len = math.sqrt(seg_len_sq)

    core: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(h):
        for x in range(w):
            px, py = float(x), float(y)
            t = ((px - x0) * vx + (py - y0) * vy) / seg_len_sq
            t_clamped = max(0.0, min(1.0, t))
            cx = x0 + t_clamped * vx
            cy = y0 + t_clamped * vy
            ox = px - cx
            oy = py - cy
            dist = math.hypot(ox, oy)
            if dist <= core_r:
                # Top-left light dot product across cylindrical shaft
                lit = -(ox * 0.78 + oy * 0.62)
                along_px = int(round(t_clamped * seg_len)) + seed_offset
                if t_clamped < 0.045 and y < 9:
                    # Cut top end-grain face catching overhead light
                    col = ash[6] if lit >= -0.2 else ash[5]
                elif lit > 0.28:
                    col = ash[6] if y < 20 else ash[5]
                elif lit > -0.22:
                    if along_px % 7 == 3:
                        col = ash[3]
                    else:
                        col = ash[5] if y < 14 else ash[4]
                elif lit > -0.68:
                    col = ash[2]
                else:
                    col = ash[1]
                core[(x, y)] = col

    stamp_with_outline(dest, core, ash[0])


def build_tripod_sling_chair() -> Image.Image:
    random.seed(101)
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    shadow = PAL["asphalt"]
    ash = PAL["cedar"]
    leather = PAL["aka"]
    cord = PAL["darkwood"]
    brass = PAL["yellow"]

    # Layer 0: Small soft opaque contact shadow pads under each of the 3 spread feet
    # leaving wide transparent gaps between the feet.
    foot_shadows = [
        # Back-left foot shadow around (3, 35)
        (1, 35, shadow[1]), (2, 35, shadow[0]), (3, 35, shadow[0]), (4, 35, shadow[0]), (5, 35, shadow[1]),
        (2, 36, shadow[1]), (3, 36, shadow[0]), (4, 36, shadow[1]),
        # Far-right foot shadow around (28, 37)
        (26, 37, shadow[1]), (27, 37, shadow[0]), (28, 37, shadow[0]), (29, 37, shadow[0]), (30, 37, shadow[1]),
        (27, 38, shadow[1]), (28, 38, shadow[0]), (29, 38, shadow[1]),
        # Near-front foot shadow around (11, 45)
        (9, 45, shadow[1]), (10, 45, shadow[0]), (11, 45, shadow[0]), (12, 45, shadow[0]), (13, 45, shadow[1]),
        (10, 46, shadow[1]), (11, 46, shadow[0]), (12, 46, shadow[1]),
    ]
    for sx, sy, scol in foot_shadows:
        put_px(img, sx, sy, scol)

    # Layer 1: Rear-right (Pole C) and Rear-left (Pole A) stout ash poles
    # All 3 poles cross cleanly at (12.0, 12.0) above the seat with 3 splayed wooden tips.
    draw_ash_pole(img, 7.0, 4.5, 28.0, 36.0, core_r=1.05, seed_offset=2)   # Pole C: far-right leg
    draw_ash_pole(img, 15.4, 4.0, 2.8, 34.5, core_r=1.05, seed_offset=5)   # Pole A: back-left leg

    # Layer 2: Deep chestnut leather sling seat hanging low between the 3 legs,
    # angled toward front-right so you clearly see INTO the scooped concave seat bowl.
    sling_core: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    def y_top_curve(x: int) -> float:
        if x == 7:
            return 24.5
        if x == 8:
            return 20.5
        if x == 9:
            return 17.6
        if x <= 10:
            return 17.0
        u = min(1.0, (x - 10.0) / 14.0)
        return 17.0 + 11.0 * (1.0 - math.pow(1.0 - u, 1.55))

    def y_bot_curve(x: int) -> float:
        table = {
            7: 28.5,
            8: 30.4,
            9: 31.7,
            10: 32.6,
            11: 33.3,
            12: 33.9,
            13: 34.3,
            14: 34.6,
            15: 34.8,
            16: 34.9,
            17: 34.8,
            18: 34.5,
            19: 34.1,
            20: 33.6,
            21: 32.9,
            22: 32.1,
            23: 31.2,
            24: 30.3,
            25: 29.6,
        }
        return table.get(x, 32.0)

    def y_lip_curve(x: int) -> float:
        v = max(0.0, min(1.0, (x - 11.0) / 13.5))
        chord = 30.8 + (28.8 - 30.8) * v
        bow = 1.35 * 4.0 * v * (1.0 - v)
        return chord + bow

    for x in range(7, 26):
        yt = y_top_curve(x)
        yb = y_bot_curve(x)
        yl = y_lip_curve(x)
        for y in range(16, 37):
            py = float(y)
            if yt <= py <= yb:
                if x <= 10:
                    # Left/outer folded edge of the high triangular backrest
                    if py < yt + 1.3:
                        col = leather[4]
                    elif py > yb - 1.3:
                        col = leather[1]
                    elif x <= 8:
                        col = leather[3] if y < 26 else leather[2]
                    else:
                        col = leather[3] if y < 25 else leather[2]
                else:
                    # Open front-right scooped chair bowl + plump rolled front lip + hanging belly
                    if yl - 0.6 <= py < yl + 0.55:
                        # Rolled front lip top highlight
                        col = leather[6] if x <= 20 else leather[5]
                    elif yl + 0.55 <= py < yl + 1.55:
                        # Rolled front lip rounded front face
                        col = leather[4] if x <= 19 else leather[3]
                    elif py >= yl + 1.55:
                        # Hanging leather belly underside beneath the rolled front lip
                        if py < yl + 2.35 or py > yb - 0.85:
                            col = leather[1]
                        else:
                            col = leather[2]
                    else:
                        # Visible interior of the leather seat bowl & concave inner backrest
                        depth_above_lip = (yl - 0.6) - py
                        if py < yt + 1.05:
                            # Far upper leather backrest rim catching top-left light
                            col = leather[5] if x <= 18 else leather[4]
                        elif depth_above_lip < 1.05:
                            # Subtle tuck crease directly behind the rolled front lip
                            col = leather[2]
                        elif depth_above_lip < 3.4:
                            # Upward-facing horizontal seat pan interior catching light
                            if 15 <= x <= 19 and 1.3 <= depth_above_lip <= 2.5:
                                col = leather[5]
                            else:
                                col = leather[4] if x <= 20 else leather[3]
                        elif depth_above_lip < 5.1:
                            # Deep shadowed hip/seat pocket crease where backrest meets seat pan
                            col = leather[1] if 12 <= x <= 18 else leather[2]
                        else:
                            # Rising concave inner face of the high triangular backrest
                            col = leather[4] if (x <= 15 and y <= 23) else leather[3]
                sling_core[(x, y)] = col

    stamp_with_outline(img, sling_core, leather[0])

    # Layer 3: Near-front stout ash pole (Pole B) passing continuously down the near-left side
    draw_ash_pole(img, 11.6, 3.5, 11.2, 44.5, core_r=1.05, seed_offset=0)

    # Layer 4: Three stout chestnut leather corner attachment straps + brass rivets on the poles
    # 1) Backrest top hanger loop wrapped around Pole A at (8..10, 16..18)
    top_strap = {
        (8, 16): leather[4], (9, 16): leather[5],
        (8, 17): leather[3], (9, 17): brass[4], (10, 17): leather[3],
        (9, 18): leather[2], (10, 18): leather[2],
    }
    stamp_with_outline(img, top_strap, leather[0])

    # 2) Near-left rolled front lip loop strapped around Pole B at (10..12, 30..32)
    left_strap = {
        (10, 30): leather[5], (11, 30): leather[6], (12, 30): leather[5],
        (10, 31): leather[3], (11, 31): brass[4], (12, 31): leather[4],
        (11, 32): leather[2], (12, 32): leather[2],
    }
    stamp_with_outline(img, left_strap, leather[0])
    # Smoothly bridge left strap into the rolled front lip at x=13 without internal outline break
    put_px(img, 13, 30, leather[5])
    put_px(img, 13, 31, leather[6])
    put_px(img, 13, 32, leather[4])

    # 3) Far-right rolled front lip loop strapped around Pole C at (23..25, 28..30)
    right_strap = {
        (23, 28): leather[5], (24, 28): leather[5], (25, 28): leather[4],
        (23, 29): leather[4], (24, 29): brass[4], (25, 29): leather[3],
        (24, 30): leather[2], (25, 30): leather[1],
    }
    stamp_with_outline(img, right_strap, leather[0])
    put_px(img, 22, 29, leather[5])
    put_px(img, 22, 30, leather[3])

    # Layer 5: Coiled dark cord/rawhide lashing binding the 3 crossed ash poles at (9..14, 10..13)
    lashing_core = {
        (10, 10): cord[5], (11, 10): cord[5], (12, 10): cord[4], (13, 10): cord[3],
        (9, 11): cord[5], (10, 11): cord[4], (11, 11): cord[3], (12, 11): cord[4], (13, 11): cord[2], (14, 11): cord[2],
        (10, 12): cord[4], (11, 12): cord[5], (12, 12): cord[4], (13, 12): cord[3], (14, 12): cord[1],
        (10, 13): cord[2], (11, 13): cord[3], (12, 13): cord[2], (13, 13): cord[1],
    }
    stamp_with_outline(img, lashing_core, cord[0])

    # Subtle end-grain highlight touch-up on the 3 crossed ash pole tips above the lashing
    draw.point([(7, 4), (11, 3), (15, 4)], fill=ash[6])

    return img


def build_camp_birch_bellows() -> Image.Image:
    random.seed(202)
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    shadow = PAL["asphalt"]
    birch = PAL["white"]
    bark_mark = PAL["kuro"]
    leather = PAL["red"]
    metal = PAL["orange"]
    tack = PAL["yellow"]

    # Layer 0: Soft opaque dark contact shadow under the resting lower grip, bottom board, and nozzle collar
    draw.line([(3, 14), (7, 14)], fill=shadow[1])
    draw.line([(4, 14), (6, 14)], fill=shadow[0])

    draw.line([(8, 13), (10, 13)], fill=shadow[0])
    draw.line([(10, 14), (19, 14)], fill=shadow[1])
    draw.line([(11, 14), (17, 14)], fill=shadow[0])
    draw.line([(18, 13), (21, 13)], fill=shadow[0])
    draw.line([(21, 12), (25, 12)], fill=shadow[1])
    put_px(img, 23, 12, shadow[0])
    put_px(img, 24, 12, shadow[0])
    draw.line([(25, 11), (28, 11)], fill=shadow[1])

    # Layer 1: Bottom pear-shaped birch-bark board rim + lower spread birch handle (y=10..13)
    # Lower birch grip (x=1..7, y=10..13), separated from upper grip by clear V-gap y=5..9
    for x in range(2, 6):
        put_px(img, x, 10, birch[0])
    for x in range(6, 8):
        put_px(img, x, 10, birch[0])
    put_px(img, 1, 11, birch[0])
    put_px(img, 1, 12, birch[0])
    lower_grip_top = [birch[5], birch[5], bark_mark[1], birch[4], birch[4], birch[3]]
    lower_grip_bot = [birch[3], birch[3], birch[2], birch[3], birch[2], birch[2]]
    for idx, x in enumerate(range(2, 8)):
        put_px(img, x, 11, lower_grip_top[idx])
        put_px(img, x, 12, lower_grip_bot[idx])
        put_px(img, x, 13, birch[0])

    # Visible front rim of bottom pear-shaped birch board beneath the red pleated leather
    for x, col in ((8, birch[4]), (9, bark_mark[2]), (10, birch[3])):
        put_px(img, x, 11, col)
        put_px(img, x, 12, birch[0])

    belly_bot_cols = [birch[4], birch[3], bark_mark[1], bark_mark[2], birch[3], birch[2], birch[2]]
    for idx, x in enumerate(range(11, 18)):
        put_px(img, x, 12, belly_bot_cols[idx])
        put_px(img, x, 13, birch[0])

    for x, col in ((18, birch[3]), (19, birch[2]), (20, birch[2])):
        put_px(img, x, 11, col)
        put_px(img, x, 12, birch[0])

    for x in (21, 22):
        put_px(img, x, 10, birch[2])
        put_px(img, x, 11, birch[0])

    # Layer 2: Front-facing pleated red leather accordion folds between the two boards (x=7..22)
    # Left zig-zag accordion teeth facing into the open V-gap between the two handles
    put_px(img, 7, 7, leather[0])
    put_px(img, 7, 9, leather[0])

    put_px(img, 8, 6, leather[0])
    put_px(img, 8, 7, leather[5])   # Pleat 1 bright crest
    put_px(img, 8, 8, leather[0])   # Deep accordion fold indent
    put_px(img, 8, 9, leather[5])   # Pleat 2 bright crest
    put_px(img, 8, 10, leather[0])  # Lower fold seam

    for x, c1, cv, c2, cs in (
        (9, leather[5], leather[1], leather[4], leather[1]),
        (10, leather[4], leather[0], leather[4], leather[1]),
    ):
        put_px(img, x, 7, c1)
        put_px(img, x, 8, cv)
        put_px(img, x, 9, c2)
        put_px(img, x, 10, cs)

    # Fullest pear curve (x=11..17): two rounded lit red pleat ribs + crisp dark valley crease
    pleat1_belly = [leather[5], leather[4], leather[4], leather[4], leather[3], leather[3], leather[2]]
    valley_belly = [leather[0], leather[1], leather[0], leather[0], leather[1], leather[1], leather[0]]
    pleat2_belly = [leather[4], leather[4], leather[3], leather[3], leather[3], leather[2], leather[2]]
    seam_belly = [leather[1], leather[1], leather[1], leather[0], leather[0], leather[0], leather[0]]
    for idx, x in enumerate(range(11, 18)):
        put_px(img, x, 8, pleat1_belly[idx])
        put_px(img, x, 9, valley_belly[idx])
        put_px(img, x, 10, pleat2_belly[idx])
        put_px(img, x, 11, seam_belly[idx])

    # Tapering pleats converging toward the hinged nozzle end (x=18..22)
    for x, c1, cv, c2 in (
        (18, leather[3], leather[1], leather[3]),
        (19, leather[3], leather[0], leather[2]),
        (20, leather[2], leather[1], leather[2]),
    ):
        put_px(img, x, 7, c1)
        put_px(img, x, 8, cv)
        put_px(img, x, 9, c2)
        put_px(img, x, 10, leather[0])

    for x, cv in ((21, leather[0]), (22, leather[1])):
        put_px(img, x, 7, leather[2])
        put_px(img, x, 8, cv)
        put_px(img, x, 9, leather[0])

    # Layer 3: Top pear-shaped birch-bark board (3/4 top plane) + upper spread birch handle
    # Upper handle (x=1..7, y=1..5) angled upward away from lower handle
    for x in range(2, 6):
        put_px(img, x, 1, birch[0])
        put_px(img, x, 4, birch[0])
    put_px(img, 1, 2, birch[0])
    put_px(img, 1, 3, birch[0])

    upper_knob_r2 = [birch[6], birch[6], bark_mark[1], birch[5]]
    upper_knob_r3 = [birch[5], birch[5], birch[4], birch[4]]
    for idx, x in enumerate(range(2, 6)):
        put_px(img, x, 2, upper_knob_r2[idx])
        put_px(img, x, 3, upper_knob_r3[idx])

    # Upper handle neck (x=6..7) flaring into the broad pear-shaped board
    for x in (6, 7):
        put_px(img, x, 2, birch[0])
        put_px(img, x, 3, birch[6] if x == 7 else birch[5])
        put_px(img, x, 4, birch[4] if x == 7 else birch[3])
        put_px(img, x, 5, birch[0])

    # Broad pear-shaped white birch-bark top board (x=8..22, y=1..7)
    top_arch = {
        8: (2, 5),
        9: (1, 6),
        10: (1, 6),
        11: (1, 7),
        12: (1, 7),
        13: (1, 7),
        14: (1, 7),
        15: (1, 7),
        16: (1, 7),
        17: (2, 7),
        18: (2, 6),
        19: (2, 6),
        20: (3, 6),
        21: (3, 6),
        22: (4, 6),
    }
    for x, (yt, yb) in top_arch.items():
        put_px(img, x, yt, birch[0])
        put_px(img, x, yb, birch[0])
        for y in range(yt + 1, yb):
            # Top-left to bottom-right light gradient across white paper-birch bark
            if x <= 14 and y <= 3:
                col = birch[6]
            elif x <= 17 and y <= 4:
                col = birch[5]
            elif y == yb - 1 and x >= 13:
                col = birch[3]
            else:
                col = birch[4]
            put_px(img, x, y, col)

    # Characteristic horizontal black birch-bark lenticel dashes on the white top board
    birch_lenticels = [
        (11, 3, bark_mark[0]), (12, 3, bark_mark[0]), (13, 3, bark_mark[2]),
        (15, 2, bark_mark[2]), (16, 2, bark_mark[0]),
        (12, 5, bark_mark[2]), (13, 5, bark_mark[1]),
        (18, 4, bark_mark[0]), (19, 4, bark_mark[2]),
    ]
    for lx, ly, lcol in birch_lenticels:
        put_px(img, lx, ly, lcol)

    # Small brass/copper upholstery tacks along the front rim of the top birch board
    put_px(img, 10, 5, tack[4])
    put_px(img, 14, 6, tack[4])
    put_px(img, 18, 5, metal[4])

    # Layer 4: Short blunt copper/brass nozzle at the narrow right end (x=23..30, y=5..11)
    # Stepped mounting collar / ferrule (x=23..24, y=5..11)
    for x in (23, 24):
        put_px(img, x, 5, metal[0])
        put_px(img, x, 11, metal[0])
    collar_rows = [
        (6, metal[4], metal[5]),
        (7, metal[5], metal[4]),
        (8, metal[3], metal[3]),
        (9, metal[2], metal[2]),
        (10, metal[1], metal[1]),
    ]
    for y, c23, c24 in collar_rows:
        put_px(img, 23, y, c23)
        put_px(img, 24, y, c24)

    # Blunt cylindrical metal spout (x=25..30, y=6..10) with horizontal metallic gleam and flat bore end
    for x in range(25, 30):
        put_px(img, x, 6, metal[0])
        put_px(img, x, 10, metal[0])

    spout_top = [metal[5], metal[5], metal[4], metal[4], metal[5]]
    spout_mid = [metal[3], metal[3], metal[3], metal[2], metal[2]]
    spout_bot = [metal[1], metal[1], metal[1], metal[1], metal[1]]
    for idx, x in enumerate(range(25, 30)):
        put_px(img, x, 7, spout_top[idx])
        put_px(img, x, 8, spout_mid[idx])
        put_px(img, x, 9, spout_bot[idx])

    # Squared-off blunt muzzle face with dark hollow bore at x=30
    put_px(img, 30, 7, metal[0])
    put_px(img, 30, 8, metal[0])
    put_px(img, 30, 9, metal[0])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tripod-sling-chair", (32, 48), build_tripod_sling_chair()),
        ("fa-camp-birch-bellows", (32, 16), build_camp_birch_bellows()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()