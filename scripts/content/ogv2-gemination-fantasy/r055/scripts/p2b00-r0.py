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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, color)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_lantern_shutter_hood() -> Image.Image:
    """32x32: Squat cylindrical lantern on a flared iron foot, deep sliding hood
    covering half its amber glass, heavy loop folded flat across the top."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    orng = PAL["orange"]
    yel = PAL["yellow"]
    ash = PAL["asphalt"]
    kur = PAL["kuro"]

    # 1. Soft opaque contact shadow under the flared foot
    shadow_spans = {
        26: (5, 27),
        27: (4, 28),
        28: (4, 28),
        29: (6, 27),
        30: (10, 23),
    }
    for y, (xl, xr) in shadow_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (x <= xl + 1) or (x >= xr - 1) or (y == 30) or (y == 26)
            put_px(img, x, y, ash[0] if is_edge else kur[0])

    # 2. Flared iron foot (y=22..29)
    foot_spans = {
        22: (8, 23),
        23: (7, 24),
        24: (6, 25),
        25: (5, 26),
        26: (4, 27),
        27: (5, 26),
        28: (8, 23),
        29: (12, 19),
    }
    for y, (xl, xr) in foot_spans.items():
        next_span = foot_spans.get(y + 1, None)
        for x in range(xl, xr + 1):
            is_bottom = (next_span is None) or (x < next_span[0]) or (x > next_span[1])
            is_side = (x == xl) or (x == xr)
            if is_bottom or is_side:
                put_px(img, x, y, st[0])
                continue

            t = (x - xl) / max(1, (xr - xl))
            if y == 23:
                col = st[2] if t < 0.5 else st[1]
            else:
                if t < 0.14:
                    col = st[2]
                elif t < 0.34:
                    col = st[5] if (y in (25, 26) and 0.18 <= t <= 0.28) else st[4]
                elif t < 0.58:
                    col = st[3]
                elif t < 0.80:
                    col = st[2]
                else:
                    col = st[1]

            # Rolled bottom lip highlight just above the bottom outline
            if next_span is not None:
                nn_span = foot_spans.get(y + 2, None)
                near_lip = (nn_span is None) or (x < nn_span[0]) or (x > nn_span[1])
                if near_lip and 0.15 <= t <= 0.55:
                    col = st[4] if t < 0.36 else st[3]
            put_px(img, x, y, col)

    # Small iron rivets on flared foot skirt
    put_px(img, 8, 26, st[5])
    put_px(img, 9, 26, st[1])
    put_px(img, 15, 27, st[4])
    put_px(img, 16, 27, st[1])
    put_px(img, 22, 26, st[2])
    put_px(img, 23, 26, st[0])

    # 3. Lower exposed half of squat amber glass cylinder (x=8..23, y=15..24)
    glass_bottom_y = {}
    for x in range(8, 24):
        if x in (8, 23):
            glass_bottom_y[x] = 22
        elif x in (9, 10, 11, 20, 21, 22):
            glass_bottom_y[x] = 23
        else:
            glass_bottom_y[x] = 24

    for x in range(8, 24):
        yb = glass_bottom_y[x]
        for y in range(15, yb + 1):
            if y == yb:
                # Iron collar seating rim under glass
                put_px(img, x, y, st[0])
                continue
            if x in (8, 23):
                put_px(img, x, y, orng[0])
                continue

            # Cylindrical amber glass shading + glowing inner flame core
            dx_flame = abs(x - 14.3)
            dy_flame = abs(y - 20.3)
            dist_flame = math.hypot(dx_flame * 0.85, dy_flame * 1.15)

            if x == 10 and 18 <= y <= 21:
                col = yel[5]
            elif dist_flame < 1.5:
                col = yel[5]
            elif dist_flame < 2.7:
                col = yel[4]
            elif dist_flame < 4.0:
                col = orng[4]
            elif x <= 12:
                col = orng[4] if x >= 10 else orng[3]
            elif x <= 18:
                col = orng[3]
            elif x <= 20:
                col = orng[2]
            else:
                col = orng[1]
            put_px(img, x, y, col)

    # Warm amber bounce glint on iron collar directly below flame
    put_px(img, 13, 24, orng[2])
    put_px(img, 14, 24, yel[2])
    put_px(img, 15, 24, orng[2])

    # 4. External vertical slide-guide rails flanking the exposed glass (x=6..7 and x=24..25)
    for y in range(14, 23):
        put_px(img, 6, y, st[0])
        put_px(img, 7, y, st[4] if y < 19 else st[3])
        put_px(img, 24, y, st[2] if y < 19 else st[1])
        put_px(img, 25, y, st[0])

    # 5. Deep sliding shutter hood covering the upper half of the amber glass
    # Cylindrical hood front wall spans x=6..25 down to curved shutter lip y=15..18
    hood_bottom_y = {}
    for x in range(6, 26):
        if x in (6, 25):
            hood_bottom_y[x] = 15
        elif x in (7, 8, 23, 24):
            hood_bottom_y[x] = 16
        elif x in (9, 10, 11, 20, 21, 22):
            hood_bottom_y[x] = 17
        else:
            hood_bottom_y[x] = 18

    # Cast shadow on the amber glass immediately beneath the overhanging hood rim
    for x in range(9, 23):
        hy = hood_bottom_y[x]
        if hy + 1 < glass_bottom_y[x]:
            put_px(img, x, hy + 1, orng[1] if 13 <= x <= 16 else orng[0])

    # Draw hood cylindrical body (from y=7 down to hood_bottom_y[x])
    for x in range(6, 26):
        yb = hood_bottom_y[x]
        t = (x - 6) / 19.0
        for y in range(7, yb + 1):
            if x in (6, 25) or y == yb:
                put_px(img, x, y, st[0])
            elif y == yb - 1:
                # Rolled lower lip of the sliding shutter hood
                if t < 0.18:
                    put_px(img, x, y, st[3])
                elif t < 0.45:
                    put_px(img, x, y, st[5])
                elif t < 0.72:
                    put_px(img, x, y, st[3])
                else:
                    put_px(img, x, y, st[2])
            else:
                if t < 0.12:
                    col = st[2]
                elif t < 0.24:
                    col = st[5] if 0.16 <= t <= 0.21 else st[4]
                elif t < 0.44:
                    col = st[4]
                elif t < 0.66:
                    col = st[3]
                elif t < 0.84:
                    col = st[2]
                else:
                    col = st[1]
                put_px(img, x, y, col)

    # Small shutter thumb-pull tab on lower-front of the sliding hood
    hline(img, 13, 16, 15, st[5])
    hline(img, 13, 16, 16, st[2])
    put_px(img, 12, 16, st[0])
    put_px(img, 17, 16, st[0])

    # 6. Top elliptical plane of the deep hood (3/4 top-down view: y=3..11, ~33% of height)
    top_spans = {
        3: (12, 19),
        4: (9, 22),
        5: (7, 24),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (7, 24),
        10: (9, 22),
        11: (12, 19),
    }
    for y, (xl, xr) in top_spans.items():
        prev_s = top_spans.get(y - 1, None)
        next_s = top_spans.get(y + 1, None)
        for x in range(xl, xr + 1):
            is_back_outline = (prev_s is None) or (x < prev_s[0]) or (x > prev_s[1])
            is_side_outline = (x == xl or x == xr) and y <= 8
            is_front_bevel = (next_s is None) or (x < next_s[0]) or (x > next_s[1])

            if (is_back_outline and y <= 6) or is_side_outline:
                put_px(img, x, y, st[0])
            elif is_front_bevel and y >= 8:
                # Crisp lit front bevel separating top plane from cylindrical front face
                if x <= 14:
                    put_px(img, x, y, st[5])
                elif x <= 19:
                    put_px(img, x, y, st[4])
                else:
                    put_px(img, x, y, st[2])
            else:
                # Smooth top-left to bottom-right plane lighting
                lum = (16 - x) * 0.6 + (7 - y) * 0.9
                if lum > 4.5:
                    col = st[5]
                elif lum > 1.2:
                    col = st[4]
                elif lum > -2.5:
                    col = st[3]
                else:
                    col = st[2]
                put_px(img, x, y, col)

    # Central raised vent boss on hood top
    hline(img, 14, 17, 5, st[5])
    put_px(img, 17, 5, st[3])
    hline(img, 14, 17, 6, st[2])
    put_px(img, 14, 6, st[4])
    hline(img, 14, 17, 7, st[1])

    # Side hinge ears for the heavy top bail loop
    for y in (6, 7, 8):
        put_px(img, 5, y, st[0])
        put_px(img, 26, y, st[0])
    put_px(img, 6, 7, st[4])
    put_px(img, 25, 7, st[2])

    # 7. Heavy iron loop folded flat across the top plane
    loop_y_by_x = {
        7: 7,
        8: 7,
        9: 8,
        10: 8,
        11: 8,
        12: 9,
        13: 9,
        14: 9,
        15: 9,
        16: 9,
        17: 9,
        18: 9,
        19: 9,
        20: 8,
        21: 8,
        22: 8,
        23: 7,
        24: 7,
    }
    for x, ly in loop_y_by_x.items():
        # Dark separation / drop shadow onto hood top plane
        put_px(img, x, ly + 1, st[0] if 10 <= x <= 21 else st[1])
    for x, ly in loop_y_by_x.items():
        # 2px thick heavy folded loop bar
        upper_col = st[6] if x <= 15 else (st[5] if x <= 21 else st[4])
        lower_col = st[4] if x <= 14 else (st[3] if x <= 20 else st[2])
        put_px(img, x, ly - 1, upper_col)
        put_px(img, x, ly, lower_col)
    # Outline back edge of folded loop cleanly against the inner top cap
    for x in range(9, 23):
        ly = loop_y_by_x[x]
        put_px(img, x, ly - 2, st[1] if x <= 14 else st[0])

    return img


def draw_slate_sand_timer_bench() -> Image.Image:
    """48x32: Narrow oak watch desk grips a thick upright slate in a rear slot,
    with a pale chalk stripe across the slate and a single wide drawer pulled forward."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    kw = PAL["kawara"]
    wh = PAL["white"]
    cr = PAL["cream"]
    st = PAL["steel"]
    ash = PAL["asphalt"]
    kur = PAL["kuro"]

    # 1. Opaque contact shadow on floor under legs & pulled-out drawer
    fill_rect(img, 3, 28, 10, 30, ash[0])
    fill_rect(img, 4, 28, 9, 29, kur[0])
    fill_rect(img, 37, 28, 44, 30, ash[0])
    fill_rect(img, 38, 28, 43, 29, kur[0])
    hline(img, 9, 38, 29, kur[0])
    hline(img, 10, 37, 30, ash[0])

    # 2. Rear oak legs peeking beneath bench apron
    fill_rect(img, 8, 24, 10, 27, wd[0])
    vline(img, 9, 24, 26, wd[2])
    fill_rect(img, 37, 24, 39, 27, wd[0])
    vline(img, 38, 24, 26, wd[1])

    # 3. Front oak legs & side aprons
    # Left front leg (x=4..7, y=19..29)
    fill_rect(img, 4, 19, 7, 29, wd[0])
    vline(img, 5, 20, 28, wd[5])
    put_px(img, 5, 20, wd[6])
    vline(img, 6, 20, 28, wd[4])
    # Right front leg (x=40..43, y=19..29)
    fill_rect(img, 40, 19, 43, 29, wd[0])
    vline(img, 41, 20, 28, wd[3])
    vline(img, 42, 20, 28, wd[2])

    # Narrow front apron flanking the wide drawer bay
    fill_rect(img, 7, 19, 9, 24, wd[3])
    hline(img, 7, 9, 24, wd[0])
    hline(img, 7, 9, 19, wd[1])
    fill_rect(img, 38, 19, 40, 24, wd[2])
    hline(img, 38, 40, 24, wd[0])
    hline(img, 38, 40, 19, wd[1])

    # 4. Narrow oak watch desk top plane (3/4 perspective: y=10..19, x=3..44)
    desk_spans = {
        10: (5, 42),
        11: (5, 42),
        12: (4, 43),
        13: (4, 43),
        14: (4, 43),
        15: (3, 44),
        16: (3, 44),
        17: (3, 44),
        18: (3, 44),
        19: (3, 44),
    }
    for y, (xl, xr) in desk_spans.items():
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (10, 19):
                put_px(img, x, y, wd[0])
            elif y == 18:
                # Front tabletop thickness bevel
                if x < 20:
                    put_px(img, x, y, cd[5])
                elif x < 34:
                    put_px(img, x, y, wd[6])
                else:
                    put_px(img, x, y, wd[4])
            else:
                # Grained oak top surface
                if x < 16:
                    col = wd[6] if (y == 15 and x % 5 != 0) else wd[5]
                elif x < 33:
                    col = wd[5] if (y != 16 or x % 4 != 0) else wd[4]
                else:
                    col = wd[4] if y != 17 else wd[3]
                put_px(img, x, y, col)

    # Subtle oak plank grain lines on desktop
    hline(img, 6, 14, 16, wd[4])
    hline(img, 18, 27, 15, wd[4])
    hline(img, 24, 33, 17, wd[4])
    hline(img, 5, 12, 17, wd[6])

    # Rear slot back rail (visible flanking the slate ends at y=11..12)
    hline(img, 6, 41, 11, wd[5])
    hline(img, 34, 41, 11, wd[4])
    hline(img, 6, 41, 12, wd[0])  # Deep rear slot channel

    # 5. Thick upright slate gripped in the rear slot (x=7..40, y=1..12)
    fill_rect(img, 7, 1, 40, 12, kw[0])

    # Top thickness plane of the thick slate (y=2..3)
    for x in range(8, 39):
        top_col = kw[6] if x < 22 else (kw[5] if x < 33 else kw[4])
        bevel_col = kw[5] if x < 20 else (kw[4] if x < 33 else kw[3])
        put_px(img, x, 2, top_col)
        put_px(img, x, 3, bevel_col)
    # Subtle cleaved-stone chip on top edge
    put_px(img, 30, 1, (0, 0, 0, 0))
    put_px(img, 30, 2, kw[0])
    put_px(img, 30, 3, kw[3])

    # Right side thickness plane of the thick upright slate (x=39, y=2..11)
    vline(img, 39, 2, 11, kw[1])
    put_px(img, 39, 2, kw[3])

    # Broad front face of the upright slate (x=8..38, y=4..11)
    for y in range(4, 12):
        for x in range(8, 39):
            if y == 11 or x >= 37:
                col = kw[1]
            elif x <= 19 and y <= 6 and (x + y) < 23:
                col = kw[3]
            else:
                col = kw[2]
            put_px(img, x, y, col)

    # Subtle slate surface texture flecks
    put_px(img, 13, 5, kw[4])
    put_px(img, 14, 5, kw[3])
    put_px(img, 33, 9, kw[1])
    put_px(img, 34, 9, kw[1])

    # Pale chalk stripe horizontally across the slate (y=7..8, x=10..36)
    put_px(img, 10, 7, wh[3])
    hline(img, 11, 27, 7, wh[6])
    hline(img, 28, 35, 7, wh[5])
    put_px(img, 36, 7, wh[3])

    put_px(img, 10, 8, wh[2])
    put_px(img, 11, 8, wh[4])
    hline(img, 12, 23, 8, wh[5])
    put_px(img, 24, 8, wh[4])
    hline(img, 25, 33, 8, wh[5])
    put_px(img, 34, 8, wh[4])
    put_px(img, 35, 8, wh[2])

    # Dry chalk dust specks around stripe
    put_px(img, 15, 9, wh[2])
    put_px(img, 29, 6, wh[3])

    # 6. Front oak clamping rail of the rear slot gripping the slate base (y=12..14, x=5..42)
    hline(img, 6, 41, 12, wd[0])
    put_px(img, 5, 13, wd[0])
    put_px(img, 42, 13, wd[0])
    for x in range(6, 42):
        if x < 22:
            c_top = cd[5]
            c_face = wd[5]
        elif x < 34:
            c_top = wd[6]
            c_face = wd[4]
        else:
            c_top = wd[5]
            c_face = wd[3]
        put_px(img, x, 13, c_top)
        put_px(img, x, 14, c_face)
    put_px(img, 5, 14, wd[0])
    put_px(img, 42, 14, wd[0])

    # Iron slot clamping bolts at rail ends
    put_px(img, 7, 13, st[5])
    put_px(img, 7, 14, st[1])
    put_px(img, 40, 13, st[4])
    put_px(img, 40, 14, st[1])

    # Small piece of pale chalk resting on right corner of desktop
    put_px(img, 36, 16, wh[6])
    put_px(img, 37, 16, wh[5])
    put_px(img, 38, 16, wh[3])
    put_px(img, 39, 16, wd[2])

    # 7. Single wide drawer pulled forward out of the front apron (x=9..38, y=19..28)
    # Drawer side rails & open recessed interior visible from 3/4 top-down (y=19..22)
    for y in range(19, 23):
        # Left drawer side wall
        put_px(img, 10, y, wd[0])
        put_px(img, 11, y, wd[3] if y == 19 else wd[5])
        # Right drawer side wall
        put_px(img, 36, y, wd[2] if y == 19 else wd[4])
        put_px(img, 37, y, wd[0])

    # Open drawer interior cavity (x=12..35, y=19..22)
    hline(img, 12, 35, 19, wd[0])  # Overhang cast shadow from desktop
    hline(img, 12, 35, 20, wd[1])
    fill_rect(img, 12, 21, 35, 22, wd[2])
    vline(img, 12, 20, 22, wd[0])  # Inner shadow from left drawer side wall
    # Small cream tally slip resting inside the open drawer
    fill_rect(img, 15, 21, 20, 22, cr[4])
    hline(img, 16, 20, 22, cr[3])

    # Wide pulled-forward drawer front panel (x=9..38, y=23..28)
    fill_rect(img, 9, 23, 38, 28, wd[0])
    # Lit top thickness edge of pulled-out drawer front (y=23)
    for x in range(10, 38):
        if x < 23:
            put_px(img, x, 23, cd[5])
        elif x < 33:
            put_px(img, x, 23, wd[6])
        else:
            put_px(img, x, 23, wd[5])

    # Drawer front oak face & recessed inner panel (y=24..27)
    for y in range(24, 28):
        for x in range(10, 38):
            if y == 24 or x == 10:
                col = wd[5] if x < 30 else wd[4]
            elif y == 27 or x == 37:
                col = wd[2] if x > 24 else wd[3]
            else:
                col = wd[4] if x < 25 else wd[3]
                if y == 25 and 12 <= x <= 35:
                    col = wd[2] if x >= 25 else wd[3]
            put_px(img, x, y, col)

    # Wide forged-iron drawer pull handle centered on drawer front
    put_px(img, 20, 25, st[2])
    put_px(img, 27, 25, st[1])
    hline(img, 21, 25, 25, st[5])
    put_px(img, 26, 25, st[4])
    hline(img, 20, 27, 26, wd[1])
    hline(img, 21, 26, 26, st[0])

    return img


def draw_flooded_cave_cork_clogs() -> Image.Image:
    """32x16: Two broad cork platform clogs rest toe-forward at different angles,
    with dark leather straps crossing their tops and thick pale soles exposed at the front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    ash = PAL["asphalt"]
    kur = PAL["kuro"]

    cmap = {
        ".": None,
        # Contact shadows
        "s": ash[0],
        "S": kur[0],
        # Cork footbed ramp (cedar)
        "c": cd[0],
        "1": cd[2],
        "2": cd[3],
        "3": cd[4],
        "4": cd[5],
        "5": cd[6],
        # Crossed dark leather straps (darkwood)
        "L": dw[0],
        "d": dw[1],
        "e": dw[2],
        "f": dw[3],
        "g": dw[4],
        "h": dw[5],
        # Thick pale front platform soles (cream)
        "p": cr[0],
        "q": cr[2],
        "r": cr[3],
        "u": cr[4],
        "v": cr[5],
        "w": cr[6],
    }

    # Left clog (x=1..13, y=0..14) cants slightly down-left;
    # Right clog (x=15..30, y=1..15) turns noticeably outward down-right.
    grid = [
        ".....ccccccc....................",
        "....c5443321c...ccccccc.........",
        "...c543212321c.c5443221c........",
        "...c432333221c.c43212321c.......",
        "..Lhgf4432Lfed.c43233221dc......",
        "..Lghgf43LhgfL.pv43332Lfedc.....",
        "..c4Lghghhfd1c..pvLhgf4hgfdL....",
        ".c43LghfLgf2qc..pu4Lghghhfd2c...",
        ".Lhgf44313feqc...puLghfLgf321c..",
        ".c544433222rqc...puLfe5443221c..",
        ".pwwwvvvuurrqp....pvwv5443121qc.",
        ".pwwvvvuurrrqp....pwwwvvvuurrqp.",
        "..pvvuurrrqqp.....pwwvvvuurrrqp.",
        "..SpppppppppSs....spvvvuurrrqqp.",
        "...sSSSSSSSss......SpppppppppSs.",
        "....................sSSSSSSSss..",
    ]

    if len(grid) != 16 or any(len(row) != 32 for row in grid):
        raise RuntimeError("Internal clog grid dimension mismatch")

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                put_px(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lantern-shutter-hood", (32, 32), draw_lantern_shutter_hood()),
        ("fa-slate-sand-timer-bench", (48, 32), draw_slate_sand_timer_bench()),
        ("fa-flooded-cave-cork-clogs", (32, 16), draw_flooded_cave_cork_clogs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(pathlib.Path(out_path), format="PNG")


if __name__ == "__main__":
    main()