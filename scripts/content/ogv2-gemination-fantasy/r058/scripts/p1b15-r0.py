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


def hex_to_rgba(h: str) -> tuple:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img: Image.Image, x: int, y: int, col: tuple) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def draw_porcelain_basin(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    is_hero: bool,
) -> None:
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    bl = PAL["blue"]

    # 1. Rounded porcelain exterior bowl belly extending behind/right of the tilted rim
    ext_cx = cx + 2.5
    ext_cy = cy + 0.7
    ext_rx = rx - 0.2
    ext_ry = ry - 0.5

    x_min = int(math.floor(cx - rx - 3))
    x_max = int(math.ceil(ext_cx + ext_rx + 2))
    y_min = int(math.floor(cy - ry - 3))
    y_max = int(math.ceil(cy + ry + 3))

    ext_mask = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - ext_cx) + 0.16 * (y - ext_cy)
            dy = (y - ext_cy) - 0.06 * (x - ext_cx)
            dist = math.hypot(dx / ext_rx, dy / ext_ry)
            if dist <= 1.0:
                ext_mask.add((x, y))

    for (x, y) in ext_mask:
        is_edge = any(
            (x + ox, y + oy) not in ext_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, cw[0])
        else:
            ny = (y - ext_cy) / ext_ry
            nx = (x - ext_cx) / ext_rx
            # Decorative blue exterior stripe curving around the bowl side
            if 0.42 <= nx <= 0.62 and -0.55 <= ny <= 0.45:
                put_px(img, x, y, bl[3] if ny < -0.1 else bl[2])
            elif ny < -0.45:
                put_px(img, x, y, wh[6])
            elif ny < -0.10:
                put_px(img, x, y, cw[5])
            elif ny < 0.28:
                put_px(img, x, y, cw[3])
            elif ny < 0.62:
                put_px(img, x, y, cw[2])
            else:
                put_px(img, x, y, cw[1])

    # 2. Broad scalloped blue rim and concave hollow interior face tilted toward viewer
    rim_info = {}
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) + 0.18 * (y - cy)
            dy = (y - cy) - 0.07 * (x - cx)
            theta = math.atan2(dy, dx)
            scallop = 0.58 * math.cos(10.0 * theta)
            r_max = rx + scallop
            r_ell = math.hypot(dx, dy * (rx / ry))
            if r_ell <= r_max:
                rim_info[(x, y)] = (dx, dy, theta, r_ell, r_max, scallop)

    for (x, y), (dx, dy, theta, r_ell, r_max, scallop) in rim_info.items():
        is_outer = any(
            (x + ox, y + oy) not in rim_info
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            # Scalloped cobalt-blue rim outline
            put_px(img, x, y, bl[0])
            continue

        depth_from_edge = r_max - r_ell
        if depth_from_edge <= 1.55:
            # Blue scalloped border band
            light_val = -0.65 * (dx / rx) - 0.75 * (dy / ry)
            if light_val > 0.45 and scallop > 0.15:
                put_px(img, x, y, bl[5])
            elif light_val > 0.05:
                put_px(img, x, y, bl[4])
            elif light_val > -0.45:
                put_px(img, x, y, bl[3])
            else:
                put_px(img, x, y, bl[2])
        else:
            # Concave hollow porcelain bowl face: recessed center shifted right-down into bowl belly
            bx = dx - 1.35
            by = dy - 0.35
            b_rad = math.hypot(bx, by * (rx / ry))

            # Concave lighting: upper-left inner wall is self-shaded by overhanging rim;
            # lower-right inner bowl curvature catches top-left sunlight directly
            concave_light = 0.62 * (dx / rx) + 0.52 * (dy / ry)
            if concave_light < -0.48:
                base_col = cw[1]
            elif concave_light < -0.18:
                base_col = cw[2]
            elif concave_light < 0.12:
                base_col = cw[3]
            elif concave_light < 0.38:
                base_col = cw[4]
            elif concave_light < 0.62:
                base_col = cw[5]
            else:
                base_col = wh[6]

            # Subtle glaze catchlight near lower-right inner curve
            if is_hero and 0.25 < (dx / rx) < 0.68 and 0.15 < (dy / ry) < 0.58 and depth_from_edge > 2.2:
                base_col = wh[6]

            # Underglaze cobalt blue inner ring & central floral/wave motif inside hollow face
            if 3.35 <= b_rad <= 4.25:
                base_col = bl[4] if concave_light > 0.05 else bl[3]
            elif is_hero and b_rad <= 2.05:
                petal = abs(math.cos(2.0 * math.atan2(by, bx)))
                if b_rad <= 0.85:
                    base_col = bl[2]
                elif petal > 0.45:
                    base_col = bl[4] if concave_light > 0.0 else bl[3]

            put_px(img, x, y, base_col)


def build_porcelain_basin_cargo() -> Image.Image:
    # 48x32 px: Three broad porcelain basins stand on edge in a straw-lined timber cradle
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    st = PAL["straw"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the timber cradle & skids
    fill_rect(img, 3, 29, 44, 29, asph[0])
    fill_rect(img, 2, 29, 2, 29, asph[1])
    fill_rect(img, 45, 29, 45, 29, asph[1])
    fill_rect(img, 4, 30, 12, 30, asph[1])
    fill_rect(img, 16, 30, 32, 30, asph[1])
    fill_rect(img, 35, 30, 43, 30, asph[1])
    fill_rect(img, 5, 28, 42, 28, asph[0])

    # 2. Rear timber cradle rail & receding 3/4 side walls
    # Rear corner posts
    fill_rect(img, 4, 8, 7, 13, wd[0])
    fill_rect(img, 5, 9, 6, 9, cd[5])
    fill_rect(img, 5, 10, 6, 12, wd[4])

    fill_rect(img, 40, 8, 43, 13, wd[0])
    fill_rect(img, 41, 9, 42, 9, wd[5])
    fill_rect(img, 41, 10, 42, 12, wd[3])

    # Rear horizontal rail
    fill_rect(img, 7, 9, 40, 9, wd[0])
    fill_rect(img, 7, 10, 24, 10, wd[5])
    fill_rect(img, 25, 10, 40, 10, wd[4])
    fill_rect(img, 7, 11, 40, 11, wd[2])
    fill_rect(img, 6, 12, 41, 21, dw[1])

    # Receding left & right side frames (3/4 perspective widening from rear x=4..43 to front x=2..45)
    for y in range(10, 20):
        lx = 4 - ((y - 10) * 2) // 9
        rx = 40 + ((y - 10) * 2) // 9
        # Left side rail top + outer side face
        put_px(img, lx, y, wd[0])
        put_px(img, lx + 1, y, cd[5])
        put_px(img, lx + 2, y, wd[5])
        put_px(img, lx + 3, y, wd[1])
        for sy in range(y + 1, 28):
            put_px(img, lx, sy, wd[0])
            if lx + 1 <= 4:
                put_px(img, lx + 1, sy, wd[3])

        # Right side rail top + shaded outer side face
        put_px(img, rx, y, wd[1])
        put_px(img, rx + 1, y, wd[4])
        put_px(img, rx + 2, y, wd[3])
        put_px(img, rx + 3, y, wd[0])
        for sy in range(y + 1, 28):
            put_px(img, rx + 3, sy, wd[0])
            if rx + 2 >= 43:
                put_px(img, rx + 2, sy, wd[1])

    # 3. Straw-lined interior bed (top plane of cradle)
    rng = random.Random(101)
    for y in range(11, 22):
        for x in range(5, 43):
            v = (x * 3 + y * 5 + rng.randint(0, 3)) % 6
            if y <= 12:
                col = st[1] if v < 3 else st[2]
            elif v == 0:
                col = st[1]
            elif v in (1, 2):
                col = st[2]
            elif v in (3, 4):
                col = st[3]
            else:
                col = st[4]
            put_px(img, x, y, col)

    # Wisps of straw peeking along rear/right rim of cradle
    straw_back_wisps = [
        (41, 12, st[4]), (42, 11, st[5]), (43, 11, st[0]),
        (42, 14, st[4]), (43, 14, st[3]), (44, 14, st[0]),
        (6, 11, st[4]), (7, 10, st[5]),
    ]
    for sx, sy, sc in straw_back_wisps:
        put_px(img, sx, sy, sc)

    # 4. Basin 3 (right-back) + cushioning straw tuft
    draw_porcelain_basin(img, cx=32.2, cy=11.3, rx=8.2, ry=8.0, is_hero=False)

    straw_mid_right = [
        (25, 19, st[2]), (26, 18, st[4]), (27, 17, st[5]), (28, 18, st[3]),
        (29, 19, st[4]), (30, 18, st[5]), (31, 17, st[4]), (31, 16, st[3]),
        (32, 19, st[3]), (33, 19, st[4]), (34, 20, st[5]), (35, 19, st[3]),
        (36, 20, st[4]), (37, 19, st[5]), (38, 18, st[4]), (39, 19, st[3]),
        (40, 18, st[4]), (41, 19, st[2]),
    ]
    for sx, sy, sc in straw_mid_right:
        put_px(img, sx, sy, sc)

    # 5. Basin 2 (middle) + cushioning straw tuft
    draw_porcelain_basin(img, cx=23.0, cy=12.1, rx=8.2, ry=8.0, is_hero=False)

    straw_mid_left = [
        (16, 19, st[2]), (17, 18, st[4]), (18, 17, st[5]), (19, 18, st[3]),
        (20, 19, st[4]), (21, 18, st[5]), (22, 17, st[5]), (22, 16, st[3]),
        (23, 15, st[4]), (23, 19, st[3]), (24, 20, st[4]), (25, 19, st[5]),
        (26, 20, st[3]), (27, 20, st[4]), (28, 19, st[2]),
    ]
    for sx, sy, sc in straw_mid_left:
        put_px(img, sx, sy, sc)

    # 6. Basin 1 (first/left-front, full hollow face tilted toward the viewer)
    draw_porcelain_basin(img, cx=13.8, cy=12.8, rx=8.3, ry=8.1, is_hero=True)

    # Front bed of straw packed around all three basins inside front timber rail
    for x in range(5, 43):
        put_px(img, x, 20, st[3] if (x % 2 == 0) else st[4])
        if x % 3 == 0:
            put_px(img, x, 19, st[5])
        elif x % 4 == 1:
            put_px(img, x, 19, st[2])
    # Extra straw tufts nestling left & bottom of first basin
    front_tufts = [
        (5, 18, st[4]), (6, 17, st[5]), (6, 19, st[3]), (7, 19, st[5]),
        (13, 19, st[4]), (14, 20, st[5]), (15, 19, st[5]),
        (23, 19, st[5]), (24, 18, st[4]), (33, 19, st[5]), (34, 18, st[4]),
    ]
    for sx, sy, sc in front_tufts:
        put_px(img, sx, sy, sc)

    # 7. Front timber cradle structure (posts, slatted rails, peeking straw, pegs, skids)
    # Upper front rail (y=20..23) and lower front rail (y=25..27) with straw peeking at y=24
    fill_rect(img, 5, 20, 42, 20, wd[0])
    fill_rect(img, 5, 21, 26, 21, cd[5])
    fill_rect(img, 27, 21, 42, 21, wd[6])
    fill_rect(img, 5, 22, 25, 22, wd[5])
    fill_rect(img, 26, 22, 42, 22, wd[4])
    fill_rect(img, 5, 23, 42, 23, wd[1])

    # Slatted gap at y=24 showing compressed golden straw lining inside
    for x in range(5, 43):
        sc = st[4] if (x % 3 == 0) else (st[3] if (x % 2 == 0) else st[1])
        put_px(img, x, 24, sc)

    # Lower horizontal timber rail (y=25..27)
    fill_rect(img, 5, 25, 25, 25, wd[5])
    fill_rect(img, 26, 25, 42, 25, wd[4])
    fill_rect(img, 5, 26, 25, 26, wd[3])
    fill_rect(img, 26, 26, 42, 26, wd[2])
    fill_rect(img, 5, 27, 42, 27, wd[0])

    # Front corner posts (left x=2..5, right x=42..45) & middle divider battens (x=17..19, x=30..32)
    # Left front post + foot skid
    fill_rect(img, 2, 18, 5, 28, wd[0])
    fill_rect(img, 3, 19, 4, 19, cd[6])
    fill_rect(img, 3, 20, 3, 27, wd[5])
    fill_rect(img, 4, 20, 4, 27, wd[4])
    put_px(img, 3, 22, cd[6])
    put_px(img, 3, 26, cd[5])
    fill_rect(img, 2, 28, 6, 28, wd[0])
    fill_rect(img, 3, 28, 5, 28, wd[2])
    fill_rect(img, 2, 29, 6, 29, wd[0])

    # Right front post + foot skid
    fill_rect(img, 42, 18, 45, 28, wd[0])
    fill_rect(img, 43, 19, 44, 19, wd[5])
    fill_rect(img, 43, 20, 43, 27, wd[4])
    fill_rect(img, 44, 20, 44, 27, wd[2])
    put_px(img, 43, 22, cd[5])
    put_px(img, 43, 26, wd[5])
    fill_rect(img, 41, 28, 45, 28, wd[2])
    put_px(img, 41, 28, wd[0])
    put_px(img, 45, 28, wd[0])
    fill_rect(img, 41, 29, 45, 29, wd[0])

    # Two intermediate vertical timber battens dividing the 3 basin bays
    for bx in (17, 30):
        fill_rect(img, bx, 20, bx + 2, 28, wd[0])
        put_px(img, bx + 1, 20, cd[5] if bx < 25 else wd[5])
        for by in range(21, 28):
            put_px(img, bx + 1, by, wd[5] if bx < 25 else wd[4])
        put_px(img, bx + 1, 22, cd[6])
        put_px(img, bx + 1, 26, cd[5])

    # Small straw wisps spilling over the front top timber rail
    overhang_straw = [
        (9, 20, st[4]), (9, 21, st[5]), (10, 22, st[3]),
        (22, 20, st[5]), (23, 21, st[4]),
        (36, 20, st[4]), (35, 21, st[5]),
    ]
    for sx, sy, sc in overhang_straw:
        put_px(img, sx, sy, sc)

    return img


def build_netmakers_seat() -> Image.Image:
    # 32x32 px: Saddle-shaped oak seat straddles a splayed frame,
    # with a short panel of cream diamond mesh stretched between its two raised front prongs.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadows under all 4 splayed feet
    fill_rect(img, 2, 23, 6, 23, asph[0])
    fill_rect(img, 1, 24, 5, 24, asph[1])
    fill_rect(img, 25, 23, 29, 23, asph[0])
    fill_rect(img, 26, 24, 30, 24, asph[1])

    fill_rect(img, 2, 29, 6, 29, asph[0])
    fill_rect(img, 1, 30, 6, 30, asph[1])
    fill_rect(img, 3, 30, 5, 30, asph[0])

    fill_rect(img, 25, 29, 29, 29, asph[0])
    fill_rect(img, 25, 30, 30, 30, asph[1])
    fill_rect(img, 26, 30, 28, 30, asph[0])

    # Subtle soft drop shadow on ground beneath center stretcher
    fill_rect(img, 10, 29, 21, 29, asph[1])

    # 2. Rear splayed oak legs & receding side stretchers
    for step in range(13):
        ty = 11 + step
        lx = int(round(9.0 - step * 0.5))
        rx = int(round(22.0 + step * 0.5))
        # Rear-left leg
        put_px(img, lx - 1, ty, wd[0])
        put_px(img, lx, ty, wd[4])
        put_px(img, lx + 1, ty, wd[2])
        put_px(img, lx + 2, ty, wd[0])
        # Rear-right leg
        put_px(img, rx - 2, ty, wd[0])
        put_px(img, rx - 1, ty, wd[3])
        put_px(img, rx, ty, wd[1])
        put_px(img, rx + 1, ty, wd[0])
    fill_rect(img, 2, 23, 5, 23, wd[0])
    fill_rect(img, 26, 23, 29, 23, wd[0])

    # Receding side stretcher bars connecting rear legs (y=19) to front legs (y=24)
    for step in range(6):
        sy = 19 + step
        put_px(img, 4 + (step // 3), sy, wd[0])
        put_px(img, 5 + (step // 3), sy, wd[4])
        put_px(img, 6 + (step // 3), sy, wd[0])

        put_px(img, 25 - (step // 3), sy, wd[0])
        put_px(img, 26 - (step // 3), sy, wd[2])
        put_px(img, 27 - (step // 3), sy, wd[0])

    # 3. Central trestle frame spine (straddled by the saddle seat, dark recessed face behind mesh)
    fill_rect(img, 10, 10, 21, 18, wd[0])
    fill_rect(img, 11, 10, 20, 14, dw[2])
    fill_rect(img, 12, 11, 19, 13, dw[1])
    # Lit 3/4 top plane of frame plank emerging forward toward the front crossbeam (y=15..18)
    fill_rect(img, 11, 15, 20, 15, wd[2])
    fill_rect(img, 10, 16, 21, 17, wd[3])
    fill_rect(img, 9, 17, 22, 18, wd[4])
    put_px(img, 10, 17, wd[0])
    put_px(img, 21, 17, wd[0])

    # 4. Saddle-shaped oak seat straddling the frame (y=1..14)
    # Contoured hourglass saddle silhouette: broad flared rear cantle (y=2..6, x=7..24),
    # scooped seat pan, narrowed thigh cutouts (y=7..9, x=10..21), front pommel swell,
    # and straddling side skirts gripping down over the frame (x=8..10 & x=21..23, y=8..14).
    saddle_rows = {
        1: (10, 21),
        2: (8, 23),
        3: (7, 24),
        4: (7, 24),
        5: (7, 24),
        6: (8, 23),
        7: (9, 22),
        8: (10, 21),
        9: (12, 19),
    }
    saddle_mask = set()
    for sy, (sx0, sx1) in saddle_rows.items():
        for sx in range(sx0, sx1 + 1):
            saddle_mask.add((sx, sy))

    # Straddling saddle skirts/flaps wrapping down both sides of the central trestle
    for sy in range(7, 14):
        for sx in range(8, 11):
            if sy <= 12 or sx == 9:
                saddle_mask.add((sx, sy))
        for sx in range(21, 24):
            if sy <= 12 or sx == 22:
                saddle_mask.add((sx, sy))

    for (sx, sy) in saddle_mask:
        is_edge = any(
            (sx + ox, sy + oy) not in saddle_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, sx, sy, cd[0])
            continue

        # Straddling side skirts
        if sy >= 8 and sx <= 10:
            put_px(img, sx, sy, cd[4] if sx == 9 and sy <= 10 else cd[3])
        elif sy >= 8 and sx >= 21:
            put_px(img, sx, sy, cd[2] if sy <= 10 else cd[1])
        # Upturned rear cantle bolster (y=2..3)
        elif sy == 2:
            put_px(img, sx, sy, cd[6] if sx < 18 else cd[5])
        elif sy == 3:
            if sx <= 10:
                put_px(img, sx, sy, cd[6])
            elif sx >= 21:
                put_px(img, sx, sy, cd[4])
            else:
                put_px(img, sx, sy, cd[5])
        # Concave scooped saddle seat hollow (y=4..7) + raised center-front pommel (y=7..8)
        elif sy in (4, 5, 6):
            dist_center = abs(sx - 15.5)
            if dist_center < 4.5:
                # Scooped hollow: upper-left dip shaded, lower-right inner curve lit
                if sx < 15 and sy <= 5:
                    put_px(img, sx, sy, cd[2])
                elif sx < 17 and sy == 4:
                    put_px(img, sx, sy, cd[3])
                elif sx >= 16 and sy == 6:
                    put_px(img, sx, sy, cd[5])
                else:
                    put_px(img, sx, sy, cd[3] if sx < 15 else cd[4])
            else:
                put_px(img, sx, sy, cd[5] if sx < 15 else cd[4])
        else:
            # Front saddle waist & pommel ridge straddling the spine (y=7..8)
            if 13 <= sx <= 18:
                put_px(img, sx, sy, cd[6] if sx <= 15 else cd[5])
            else:
                put_px(img, sx, sy, cd[4] if sx < 15 else cd[3])

    # Crisp dark front under-lip of the saddle pommel at y=9 so cream mesh pops below it
    for sx in range(12, 20):
        put_px(img, sx, 9, cd[0])

    # 5. Front crossbeam & splayed front legs (y=18..29)
    # Front horizontal crossbeam (x=4..27, y=18..20)
    fill_rect(img, 4, 18, 27, 20, wd[0])
    fill_rect(img, 5, 18, 18, 18, wd[6])
    fill_rect(img, 19, 18, 26, 18, wd[5])
    fill_rect(img, 5, 19, 17, 19, wd[4])
    fill_rect(img, 18, 19, 26, 19, wd[3])

    # Splayed front-left & front-right oak legs (y=20..29)
    for step in range(9):
        ly = 21 + step
        lx = 6 - (step * 3) // 8
        rx = 25 + (step * 3) // 8

        # Front-left splayed leg
        put_px(img, lx - 1, ly, wd[0])
        put_px(img, lx, ly, wd[5])
        put_px(img, lx + 1, ly, wd[4])
        put_px(img, lx + 2, ly, wd[2])
        put_px(img, lx + 3, ly, wd[0])

        # Front-right splayed leg
        put_px(img, rx - 3, ly, wd[0])
        put_px(img, rx - 2, ly, wd[4])
        put_px(img, rx - 1, ly, wd[3])
        put_px(img, rx, ly, wd[1])
        put_px(img, rx + 1, ly, wd[0])

    fill_rect(img, 2, 29, 6, 29, wd[0])
    fill_rect(img, 25, 29, 29, 29, wd[0])

    # Front horizontal stretcher rung connecting splayed front legs (y=24..25)
    fill_rect(img, 7, 24, 24, 24, wd[5])
    fill_rect(img, 7, 25, 24, 25, wd[2])
    fill_rect(img, 7, 23, 24, 23, wd[0])
    fill_rect(img, 7, 26, 24, 26, wd[0])

    # Oak joinery pegs on front frame joints
    put_px(img, 6, 19, cd[6])
    put_px(img, 25, 19, cd[5])

    # 6. Two raised front oak prongs (left x=4..7, right x=24..27, rising y=7..18)
    # Left prong
    fill_rect(img, 4, 8, 7, 18, wd[0])
    fill_rect(img, 5, 7, 6, 7, wd[0])
    put_px(img, 5, 8, cd[6])
    put_px(img, 6, 8, cd[5])
    for py in range(9, 18):
        put_px(img, 5, py, cd[6] if py < 13 else cd[5])
        put_px(img, 6, py, cd[4])

    # Right prong
    fill_rect(img, 24, 8, 27, 18, wd[0])
    fill_rect(img, 25, 7, 26, 7, wd[0])
    put_px(img, 25, 8, cd[5])
    put_px(img, 26, 8, cd[4])
    for py in range(9, 18):
        put_px(img, 25, py, cd[5] if py < 13 else cd[4])
        put_px(img, 26, py, cd[3])

    # Cream twine lashings tying mesh onto the two raised prongs
    for ly in (10, 11, 15, 16):
        put_px(img, 4, ly, cr[0])
        put_px(img, 5, ly, cr[6] if ly in (10, 15) else cr[4])
        put_px(img, 6, ly, cr[5] if ly in (10, 15) else cr[3])
        put_px(img, 7, ly, cr[2])

        put_px(img, 24, ly, cr[2])
        put_px(img, 25, ly, cr[5] if ly in (10, 15) else cr[3])
        put_px(img, 26, ly, cr[4] if ly in (10, 15) else cr[2])
        put_px(img, 27, ly, cr[0])

    # 7. Short panel of cream diamond mesh stretched taut between the two prongs (x=8..23, y=10..16)
    # Crisp 45-degree diamond lattice with open 5-pixel '+' diamond holes
    mesh_coords = set()
    for my in range(10, 17):
        for mx in range(8, 24):
            d1 = (mx + my - 19) % 4 == 0
            d2 = (mx - my + 1) % 4 == 0
            if d1 or d2:
                mesh_coords.add((mx, my))

    # Anchor selvedge ties at prong inner edges
    for my in (10, 12, 14, 16):
        mesh_coords.add((8, my))
        mesh_coords.add((23, my))

    # Dark cream[0] top/bottom outer edge outline only where bordering open air/frame
    for (mx, my) in mesh_coords:
        if my == 10 and img.getpixel((mx, 9))[3] == 0:
            put_px(img, mx, 9, cr[0])
        if my == 16:
            put_px(img, mx, 17, cr[0])

    for (mx, my) in sorted(mesh_coords):
        d1 = (mx + my - 19) % 4 == 0
        d2 = (mx - my + 1) % 4 == 0
        is_knot = d1 and d2
        if is_knot:
            col = cr[6] if (mx + my < 30) else cr[5]
        else:
            if my <= 12:
                col = cr[5] if mx < 18 else cr[4]
            elif my <= 14:
                col = cr[4] if mx < 18 else cr[3]
            else:
                col = cr[4] if mx < 14 else cr[3]
        put_px(img, mx, my, col)

    return img


def build_sea_chest_drum_kit() -> Image.Image:
    # 32x32 px: Square teal sea chest stands on short feet with a round hide drumhead
    # across the front and a broad wooden foot pedal projecting onto the ground.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tl = PAL["teal"]
    yl = PAL["yellow"]
    st = PAL["steel"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    kn = PAL["kinari"]
    wh = PAL["white"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadows under chest feet & projecting foot pedal
    fill_rect(img, 5, 26, 26, 26, asph[0])
    fill_rect(img, 4, 26, 4, 26, asph[1])
    fill_rect(img, 27, 26, 27, 26, asph[1])
    fill_rect(img, 5, 27, 9, 27, asph[1])
    fill_rect(img, 22, 27, 26, 27, asph[1])
    # Under-chest clearance shadow between the short feet
    fill_rect(img, 9, 25, 22, 25, asph[0])

    # Shadow under projecting wooden pedal
    fill_rect(img, 11, 30, 20, 30, asph[0])
    put_px(img, 10, 29, asph[1])
    put_px(img, 21, 29, asph[1])
    put_px(img, 10, 30, asph[1])
    put_px(img, 21, 30, asph[1])

    # 2. Short wooden feet under the square sea chest (y=24..26)
    # Left short foot
    fill_rect(img, 5, 24, 8, 26, wd[0])
    put_px(img, 6, 25, wd[5])
    put_px(img, 7, 25, wd[3])
    # Right short foot
    fill_rect(img, 23, 24, 26, 26, wd[0])
    put_px(img, 24, 25, wd[3])
    put_px(img, 25, 25, wd[2])

    # 3. Square teal sea chest (3/4 top lid plane y=2..9, lid split y=10, front face y=11..24)
    # Top lid plane (slight 1px 3/4 taper at rear y=2..4: x=6..25, front y=5..9: x=5..26)
    for y in range(2, 10):
        x0, x1 = (6, 25) if y <= 4 else (5, 26)
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0 or x == x1:
                put_px(img, x, y, tl[0])
            elif y == 9:
                # Front overhang rim highlight of lid
                put_px(img, x, y, tl[5] if x < 20 else tl[4])
            elif y in (5, 7):
                # Painted lid plank seam grooves
                put_px(img, x, y, tl[3])
            else:
                if x + y < 14:
                    put_px(img, x, y, tl[5])
                elif x > 22:
                    put_px(img, x, y, tl[3])
                else:
                    put_px(img, x, y, tl[4])

    # Brass lid corner brackets
    brass_top = [
        (7, 3, yl[5]), (8, 3, yl[4]), (7, 4, yl[4]),
        (23, 3, yl[4]), (24, 3, yl[3]), (24, 4, yl[2]),
        (6, 8, yl[5]), (7, 8, yl[4]), (6, 9, yl[4]), (7, 9, yl[3]),
        (24, 8, yl[4]), (25, 8, yl[3]), (24, 9, yl[3]), (25, 9, yl[2]),
    ]
    for bx, by, bc in brass_top:
        put_px(img, bx, by, bc)

    # Lid split seam at y=10
    fill_rect(img, 5, 10, 26, 10, tl[0])

    # Front vertical face of teal sea chest (y=11..24, x=5..26)
    for y in range(11, 25):
        for x in range(5, 27):
            if y == 24 or x == 5 or x == 26:
                put_px(img, x, y, tl[0])
            elif y in (15, 19):
                put_px(img, x, y, tl[1])
            elif y == 11:
                put_px(img, x, y, tl[1])
            else:
                if x < 12 and y < 19:
                    put_px(img, x, y, tl[3])
                elif x > 21 or y >= 20:
                    put_px(img, x, y, tl[1] if (x > 22 and y >= 20) else tl[2])
                else:
                    put_px(img, x, y, tl[2])

    # Brass front corner bindings & twin lid clasps flanking the drumhead
    for cx_b, c_hi, c_lo in ((6, yl[4], yl[2]), (24, yl[3], yl[1])):
        put_px(img, cx_b, 22, c_hi)
        put_px(img, cx_b + 1, 22, c_lo)
        put_px(img, cx_b, 23, c_lo)
        put_px(img, cx_b + 1, 23, yl[1])

    # Left and right brass chest clasps at x=7..8 and x=23..24 (y=9..11)
    fill_rect(img, 7, 10, 8, 11, yl[0])
    put_px(img, 7, 9, yl[5])
    put_px(img, 7, 10, yl[4])
    put_px(img, 8, 10, yl[3])

    fill_rect(img, 23, 10, 24, 11, yl[0])
    put_px(img, 24, 9, yl[4])
    put_px(img, 23, 10, yl[3])
    put_px(img, 24, 10, yl[2])

    # Wrought-iron sea-chest side handles (x=3..4 and x=27..28, y=14..18)
    fill_rect(img, 3, 14, 4, 18, st[0])
    put_px(img, 4, 15, st[4])
    put_px(img, 3, 15, st[5])
    put_px(img, 3, 16, st[4])
    put_px(img, 3, 17, st[2])

    fill_rect(img, 27, 14, 28, 18, st[0])
    put_px(img, 27, 15, st[3])
    put_px(img, 28, 15, st[4])
    put_px(img, 28, 16, st[2])
    put_px(img, 28, 17, st[1])

    # 4. Round hide drumhead mounted across the front (14x14 circle: x=9..22, y=10..23)
    dcx, dcy = 15.5, 16.5
    drum_mask = set()
    for y in range(10, 24):
        for x in range(9, 23):
            if (x - dcx) ** 2 + (y - dcy) ** 2 <= 50.5:
                drum_mask.add((x, y))

    # Subtle cast shadow of the drum hoop onto the lower-right teal chest wall
    for (x, y) in drum_mask:
        if x >= 15 and y >= 16 and (x + 1, y + 1) not in drum_mask:
            if 6 <= x + 1 <= 25 and 11 <= y + 1 <= 23:
                put_px(img, x + 1, y + 1, tl[0])

    for (x, y) in drum_mask:
        is_outer = any(
            (x + ox, y + oy) not in drum_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx = x - dcx
        dy = y - dcy
        d2 = dx * dx + dy * dy
        if is_outer:
            put_px(img, x, y, wd[0])
        elif d2 > 29.5:
            # Wooden drum hoop ring
            if dx + dy < -2.0:
                put_px(img, x, y, wd[6])
            elif dx + dy < 2.5:
                put_px(img, x, y, wd[5])
            else:
                put_px(img, x, y, wd[3])
        else:
            # Taut round rawhide drumhead skin
            light = -0.65 * dx - 0.75 * dy
            if d2 <= 3.5:
                # Subtle played calfskin center patch
                put_px(img, x, y, kn[3] if (x + y) % 2 == 0 else cr[4])
            elif light > 2.6:
                put_px(img, x, y, cr[6])
            elif light > 0.6:
                put_px(img, x, y, cr[5])
            elif light > -1.8:
                put_px(img, x, y, cr[4])
            elif light > -3.8:
                put_px(img, x, y, cr[3])
            else:
                put_px(img, x, y, cr[2])

    # Brass tension lugs/tacks around the wooden drum hoop
    drum_tacks = [
        (15, 11, yl[5]), (16, 11, yl[4]),
        (11, 13, yl[5]), (20, 13, yl[4]),
        (10, 16, yl[5]), (21, 17, yl[3]),
        (11, 20, yl[4]), (20, 20, yl[3]),
    ]
    for tx, ty, tc in drum_tacks:
        put_px(img, tx, ty, tc)

    # 5. Kick-drum beater mallet & linkage + broad wooden foot pedal projecting onto ground
    # Felt beater head poised against drumhead center + vertical steel rod
    put_px(img, 16, 18, cr[1])  # subtle shadow on hide behind beater
    fill_rect(img, 14, 16, 16, 17, kn[0])
    put_px(img, 14, 16, wh[6])
    put_px(img, 15, 16, kn[5])
    put_px(img, 14, 17, kn[4])
    put_px(img, 15, 17, kn[2])

    for ry in range(18, 23):
        put_px(img, 15, ry, st[5])
        put_px(img, 16, ry, st[1])

    # Pedal cam hinge & return spring at base of drum (y=21..23)
    put_px(img, 19, 20, st[4])
    put_px(img, 19, 21, st[2])
    put_px(img, 19, 22, st[5])
    fill_rect(img, 13, 22, 18, 22, st[0])
    put_px(img, 14, 22, st[4])
    put_px(img, 15, 22, st[5])
    put_px(img, 17, 22, st[3])

    # Broad wooden foot pedal projecting forward onto the ground (x=11..20, y=23..29)
    # Row 23: slightly narrower rear toe edge (x=12..19)
    fill_rect(img, 12, 23, 19, 23, wd[0])
    fill_rect(img, 13, 23, 16, 23, cd[6])
    fill_rect(img, 17, 23, 18, 23, cd[5])

    # Rows 24..27: broad 10px wooden footboard (x=11..20) with carved grip grooves
    for py in range(24, 28):
        put_px(img, 11, py, wd[0])
        put_px(img, 20, py, wd[0])
        for px in range(12, 20):
            if py == 25:
                # Carved transverse grip groove
                put_px(img, px, py, cd[2] if px > 15 else cd[3])
            elif py == 26:
                # Lit bevel ridge below groove
                put_px(img, px, py, cd[6] if px <= 16 else cd[5])
            elif py == 24:
                put_px(img, px, py, cd[5] if px <= 16 else cd[4])
            else:
                # Heel area with steel hinge pins
                put_px(img, px, py, cd[4] if px <= 15 else cd[3])

    put_px(img, 13, 27, st[5])
    put_px(img, 18, 27, st[4])

    # Row 28: thick front wooden toe/heel thickness resting on ground
    put_px(img, 11, 28, wd[0])
    fill_rect(img, 12, 28, 15, 28, cd[2])
    fill_rect(img, 16, 28, 19, 28, cd[1])
    put_px(img, 20, 28, wd[0])

    # Row 29: crisp dark wood bottom outline
    fill_rect(img, 11, 29, 20, 29, wd[0])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(2026)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-porcelain-basin-cargo", (48, 32), build_porcelain_basin_cargo()),
        ("fa-harbor-netmakers-seat", (32, 32), build_netmakers_seat()),
        ("fa-harbor-sea-chest-drum-kit", (32, 32), build_sea_chest_drum_kit()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()