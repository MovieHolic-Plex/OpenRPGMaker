import math
import os
from pathlib import Path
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put_px(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_tilted_flat_canteen(px, w: int, h: int, side: str) -> None:
    blue = PAL["blue"]
    wood = PAL["wood"]

    if side == "left":
        cx_f, cy_f = 6.2, 15.8
        cx_b, cy_b = 7.7, 14.4
        ang = -0.52  # tilts top outward to the left
    else:
        cx_f, cy_f = 24.8, 15.8
        cx_b, cy_b = 23.3, 14.4
        ang = 0.52  # tilts top outward to the right

    ca, sa = math.cos(ang), math.sin(ang)
    rx, ry = 3.9, 5.6

    def oval_dist(x: float, y: float, cx: float, cy: float) -> float:
        dx, dy = x - cx, y - cy
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        return math.hypot(u / rx, v / ry)

    body_pts: set[tuple[int, int]] = set()
    front_pts: dict[tuple[int, int], float] = {}

    for y in range(7, 24):
        for x in range(1, 31):
            if (side == "left" and x > 11) or (side == "right" and x < 20):
                continue
            df = oval_dist(x, y, cx_f, cy_f)
            db = oval_dist(x, y, cx_b, cy_b)
            # Bridge between front face and shifted 3/4 thickness plane
            dm = oval_dist(x, y, 0.5 * (cx_f + cx_b), 0.5 * (cy_f + cy_b))
            if df <= 1.0 or db <= 1.0 or dm <= 1.0:
                body_pts.add((x, y))
                if df <= 0.96:
                    front_pts[(x, y)] = df

    # Add neck throat connecting flask shoulder to flared rim
    if side == "left":
        throat = [(3, 9), (4, 9), (5, 9), (3, 10), (4, 10), (5, 10), (6, 10)]
    else:
        throat = [(26, 9), (27, 9), (28, 9), (25, 10), (26, 10), (27, 10), (28, 10)]
    for pt in throat:
        body_pts.add(pt)

    for (x, y) in body_pts:
        is_edge = any((x + dx, y + dy) not in body_pts for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_edge:
            put_px(px, w, h, x, y, blue[0])
            continue

        if (x, y) not in front_pts:
            # 3/4 top and side thickness plane of the flat canteen
            light_score = (cx_b - x) * 0.35 + (cy_b - y) * 0.85
            if light_score > 1.8:
                col = blue[5]
            elif light_score > -0.6:
                col = blue[4]
            else:
                col = blue[3]
            put_px(px, w, h, x, y, col)
        else:
            # Flattened oval front face with stamped concentric canteen medallion
            df = front_pts[(x, y)]
            dx, dy = x - cx_f, y - cy_f
            light = -dx * 0.55 - dy * 0.65

            if df > 0.80 and light > 0.2:
                col = blue[4]
            elif 0.42 <= df <= 0.60:
                # Stamped circular canteen ring detail
                col = blue[4] if light > 0.8 else (blue[3] if light > -0.8 else blue[1])
            else:
                if light > 1.4:
                    col = blue[4]
                elif light > -0.4:
                    col = blue[3]
                elif light > -2.3:
                    col = blue[2]
                else:
                    col = blue[1]
            put_px(px, w, h, x, y, col)

    # Crisp neck collar and cork stopper pointing neck-out at opposite ends
    if side == "left":
        neck_pixels = {
            (3, 6): blue[0], (4, 6): blue[0],
            (2, 7): blue[0], (3, 7): blue[5], (4, 7): blue[4], (5, 7): blue[0],
            (1, 8): blue[0], (2, 8): blue[4], (3, 8): blue[3], (4, 8): blue[4], (5, 8): blue[0],
            (2, 9): blue[0], (3, 9): blue[2], (4, 9): blue[3], (5, 9): blue[4], (6, 9): blue[0],
        }
        cork_pixels = {
            (1, 5): wood[0], (2, 5): wood[0],
            (0, 6): wood[0], (1, 6): wood[6], (2, 6): wood[5],
            (0, 7): wood[0], (1, 7): wood[4], (2, 7): wood[2],
        }
    else:
        neck_pixels = {
            (27, 6): blue[0], (28, 6): blue[0],
            (26, 7): blue[0], (27, 7): blue[5], (28, 7): blue[3], (29, 7): blue[0],
            (26, 8): blue[0], (27, 8): blue[4], (28, 8): blue[3], (29, 8): blue[2], (30, 8): blue[0],
            (25, 9): blue[0], (26, 9): blue[4], (27, 9): blue[3], (28, 9): blue[2], (29, 9): blue[0],
        }
        cork_pixels = {
            (29, 5): wood[0], (30, 5): wood[0],
            (29, 6): wood[6], (30, 6): wood[4], (31, 6): wood[0],
            (29, 7): wood[4], (30, 7): wood[2], (31, 7): wood[0],
        }

    for (x, y), col in neck_pixels.items():
        put_px(px, w, h, x, y, col)
    for (x, y), col in cork_pixels.items():
        put_px(px, w, h, x, y, col)


def make_twin_flask_rocker() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    ash = PAL["cedar"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    def lift_at(x: int) -> int:
        dx = x - 15.5
        return int(round(0.036 * dx * dx))

    # 1. Soft opaque contact shadow under the lowest central belly of the curved rocker
    for x in range(8, 24):
        col = asphalt[0] if 10 <= x <= 21 else asphalt[1]
        put_px(px, w, h, x, 29, col)
    for x in range(11, 21):
        col = asphalt[0] if 13 <= x <= 18 else asphalt[1]
        put_px(px, w, h, x, 30, col)

    # 2. Back ash cradle rail & 3/4 inner trough bed
    for x in range(3, 29):
        lf = lift_at(x)
        yb = 17 - lf
        yf = 22 - lf
        put_px(px, w, h, x, yb, ash[0])
        put_px(px, w, h, x, yb + 1, ash[2])
        for y in range(yb + 2, yf + 1):
            if 13 <= x <= 16:
                col = ash[5] if y == yb + 2 else ash[4]
            elif 17 <= x <= 18:
                col = ash[4] if y == yb + 2 else ash[3]
            else:
                col = ash[3]
            put_px(px, w, h, x, y, col)

    # 3. Two flat blue canteens standing neck-out in opposite ends of the cradle
    draw_tilted_flat_canteen(px, w, h, "left")
    draw_tilted_flat_canteen(px, w, h, "right")

    # 4. Front retaining cradle pocket straps holding each canteen in opposite ends
    for x in range(2, 10):
        ys = 18 - int(round(0.052 * (10.5 - x) ** 2))
        put_px(px, w, h, x, ys - 1, ash[0])
        put_px(px, w, h, x, ys, ash[6] if x < 7 else ash[5])
        put_px(px, w, h, x, ys + 1, ash[4] if x < 7 else ash[3])
        put_px(px, w, h, x, ys + 2, ash[0])

    for x in range(22, 30):
        ys = 18 - int(round(0.052 * (x - 20.5) ** 2))
        put_px(px, w, h, x, ys - 1, ash[0])
        put_px(px, w, h, x, ys, ash[5] if x < 26 else ash[4])
        put_px(px, w, h, x, ys + 1, ash[3] if x < 26 else ash[2])
        put_px(px, w, h, x, ys + 2, ash[0])

    # 5. Raised middle handle uprights and arched top ash grip bar
    for y in range(5, 23):
        # Left handle post (x=9..12)
        put_px(px, w, h, 9, y, ash[0])
        put_px(px, w, h, 10, y, ash[5] if y < 14 else ash[4])
        put_px(px, w, h, 11, y, ash[3] if y < 16 else ash[2])
        if y <= 17:
            put_px(px, w, h, 12, y, ash[0])

        # Right handle post (x=19..22)
        if y <= 17:
            put_px(px, w, h, 19, y, ash[0])
        put_px(px, w, h, 20, y, ash[4] if y < 14 else ash[3])
        put_px(px, w, h, 21, y, ash[2] if y < 16 else ash[1])
        put_px(px, w, h, 22, y, ash[0])

    # Arched top handle bar (x=9..22, y=2..6) with 3/4 top plane & front face
    for x in range(9, 23):
        if x in (9, 22):
            for y in range(4, 7):
                put_px(px, w, h, x, y, ash[0])
            continue
        yh = 3 if x in (10, 11, 20, 21) else 2
        put_px(px, w, h, x, yh, ash[0])
        put_px(px, w, h, x, yh + 1, ash[6] if x <= 16 else ash[5])
        put_px(px, w, h, x, yh + 2, ash[5] if x <= 15 else ash[4])
        put_px(px, w, h, x, yh + 3, ash[3] if x <= 16 else ash[2])
        if 12 <= x <= 19:
            put_px(px, w, h, x, yh + 4, ash[0])

    # 6. Continuous curved front ash rocker runner sweeping across x=2..29
    for x in range(2, 30):
        lf = lift_at(x)
        yt = 22 - lf
        yb = 28 - lf
        if x in (2, 29):
            for y in range(yt - 2, yb - 1):
                put_px(px, w, h, x, y, ash[0])
            continue
        if x in (3, 28):
            yb -= 1

        # Top edge / inner mortise line of front rocker
        put_px(px, w, h, x, yt, ash[2] if 11 <= x <= 20 else ash[0])
        # 3/4 top bevel plane of front rocker
        bevel_col = ash[6] if x <= 14 else (ash[5] if x <= 23 else ash[4])
        put_px(px, w, h, x, yt + 1, bevel_col)

        # Curved vertical front face with ash grain and bottom-right shading
        for y in range(yt + 2, yb):
            rel = y - (yt + 2)
            if rel == 0:
                col = ash[5] if x < 11 else (ash[4] if x < 22 else ash[3])
            elif rel == 1:
                col = ash[4] if x < 14 else (ash[3] if x < 23 else ash[2])
            elif rel == 2:
                col = ash[3] if x < 16 else (ash[2] if x < 24 else ash[1])
            else:
                col = ash[2] if x < 13 else ash[1]

            # Subtle wood grain streak
            if rel == 1 and x in (6, 7, 14, 15, 16):
                col = ash[5] if x < 10 else ash[4]
            if rel == 2 and x in (17, 18, 24, 25):
                col = ash[2] if x < 20 else ash[1]
            put_px(px, w, h, x, y, col)

        put_px(px, w, h, x, yb, ash[0])

    # Small dark wood mortise dowel pins where handle posts join the front rocker
    put_px(px, w, h, 10, 24, wood[2])
    put_px(px, w, h, 21, 24, wood[2])

    # Enforce broad clear open gap beneath the raised middle handle
    for y in range(7, 17):
        for x in range(13, 19):
            px[x, y] = TRANSPARENT

    return img


def make_pine_bark_platter_stack() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    brick = PAL["brick"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    def draw_platter(
        x0: int,
        x1: int,
        cy: float,
        tilt: float,
        ry: float,
        rim_h: int,
        cast_ground_shadow: bool,
        seed_offset: int,
    ) -> None:
        xm = 0.5 * (x0 + x1)
        half_len = 0.5 * (x1 - x0)

        # Ground contact shadow pass first
        if cast_ground_shadow:
            for x in range(x0 + 2, x1):
                u = (x - xm) / half_len
                wf = max(0.0, 1.0 - (abs(u) ** 1.55))
                yc = cy + tilt * u
                yf = int(round(yc + ry * wf))
                r_thick = max(2, int(round(rim_h * (0.55 + 0.45 * wf))))
                yb = min(h - 2, yf + r_thick)
                sy = min(h - 1, yb + 1)
                if px[x, sy] == TRANSPARENT:
                    col = ink[0] if abs(u) < 0.65 else asphalt[0]
                    put_px(px, w, h, x, sy, col)

        for x in range(x0, x1 + 1):
            u = (x - xm) / half_len
            wf = max(0.0, 1.0 - (abs(u) ** 1.55))
            yc = cy + tilt * u

            if x == x0 or x == x1:
                # Sharp pointed platter end exposing thick russet bark tip
                ytip = int(round(yc))
                put_px(px, w, h, x, ytip - 1, brick[0])
                put_px(px, w, h, x, ytip, brick[5] if x == x0 else brick[3])
                put_px(px, w, h, x, ytip + 1, brick[3] if x == x0 else brick[1])
                put_px(px, w, h, x, ytip + 2, brick[0])
                continue

            ybk = max(0, int(round(yc - ry * wf)))
            yfr = int(round(yc + ry * wf))
            if yfr <= ybk:
                yfr = ybk + 1
            r_thick = max(2, int(round(rim_h * (0.55 + 0.45 * wf))))
            ybt = min(h - 1, yfr + r_thick)

            # Back bark outline
            put_px(px, w, h, x, ybk, brick[0])

            # Pale scooped top plane (concave lighting: shaded under top-left inner wall, bright across lower-right basin)
            scoop_span = max(1, yfr - ybk - 1)
            for y in range(ybk + 1, yfr):
                v = (y - (ybk + 1)) / max(1, scoop_span)
                if y == ybk + 1 and abs(u) > 0.72:
                    # Bark rim wrapping into pointed corners
                    col = brick[4] if u < 0 else brick[3]
                else:
                    concavity = v * 0.72 + (u + 1.0) * 0.14
                    if concavity < 0.24:
                        col = cedar[3] if u < -0.1 else cedar[4]
                    elif concavity < 0.46:
                        col = cream[3]
                    elif concavity < 0.72:
                        col = cream[4]
                    elif concavity < 0.90:
                        col = cream[5]
                    else:
                        col = cream[6]
                    # Subtle longitudinal wood grain ripple inside the pale scoop
                    if (x + seed_offset) % 5 == 0 and y > ybk + 1 and col in (cream[5], cream[6]):
                        col = cream[4]
                put_px(px, w, h, x, y, col)

            # Front upper bark rim lip
            lip_col = brick[5] if u < -0.15 else (brick[4] if u < 0.45 else brick[3])
            put_px(px, w, h, x, yfr, lip_col)

            # Thick flaky russet pine-bark rim face
            for y in range(yfr + 1, ybt):
                plate = ((x + seed_offset + (y * 2)) // 3) % 3
                if u < -0.2:
                    base_idx = 4 if y == yfr + 1 else 3
                elif u < 0.4:
                    base_idx = 3 if y == yfr + 1 else 2
                else:
                    base_idx = 2 if y == yfr + 1 else 1

                if plate == 0 and base_idx < 5:
                    col = brick[base_idx + 1]
                elif plate == 2 and base_idx > 1:
                    col = brick[base_idx - 1]
                else:
                    col = brick[base_idx]

                # Dark horizontal bark fissure accents
                if (x + y + seed_offset) % 7 == 0 and y < ybt - 1:
                    col = brick[1]
                put_px(px, w, h, x, y, col)

            # Bottom russet bark outline
            put_px(px, w, h, x, ybt, brick[0])

    # Platter 1 (Bottom, jutting left with staggered pointed tip & thick russet base rim)
    draw_platter(x0=1, x1=23, cy=9.0, tilt=0.35, ry=2.6, rim_h=3, cast_ground_shadow=True, seed_offset=1)

    # Nest shadow cast by middle platter onto bottom platter
    for x in range(9, 23):
        if px[x, 12] != TRANSPARENT and px[x, 12] != brick[0]:
            put_px(px, w, h, x, 12, brick[1])

    # Platter 2 (Middle, staggered right exposing pale scoop & thick russet pointed end)
    draw_platter(x0=9, x1=30, cy=7.2, tilt=0.95, ry=2.7, rim_h=3, cast_ground_shadow=True, seed_offset=4)

    # Platter 3 (Top, nested center-left with broad pale scooped top & thick russet rim)
    draw_platter(x0=5, x1=25, cy=3.7, tilt=-0.20, ry=2.8, rim_h=3, cast_ground_shadow=False, seed_offset=2)

    return img


def make_camp_alpine_strawberry() -> Image.Image:
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    white = PAL["white"]
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]
    red = PAL["red"]
    kawara = PAL["kawara"]
    asphalt = PAL["asphalt"]

    cmap = {
        ".": TRANSPARENT,
        # Broad white flower on top + golden stamen center
        "W": white[6],
        "w": white[5],
        "v": white[4],
        "u": white[3],
        "q": white[1],
        "o": white[0],
        "Y": yellow[5],
        "y": yellow[4],
        "d": yellow[2],
        # Compact green strawberry rosette & overhanging front leaf
        "G": foliage[6],
        "L": foliage[5],
        "g": foliage[4],
        "m": foliage[3],
        "f": foliage[2],
        "n": foliage[1],
        "k": foliage[0],
        # Ripe red berry tucked beneath front leaf
        "P": red[5],
        "R": red[4],
        "r": red[3],
        "b": red[2],
        "a": red[1],
        "x": red[0],
        # Dark slate lip in 3/4 view + base contact shadow
        "H": kawara[5],
        "S": kawara[4],
        "s": kawara[3],
        "c": kawara[2],
        "z": kawara[1],
        "K": kawara[0],
        "Z": asphalt[0],
    }

    grid = [
        "....ooooooo.....",
        "..koWWWwwwvok...",
        ".kLoWWwYywvuokLk",
        "kGLoWWwydwvuogfk",
        "kLgfoWwvvvuokmfk",
        ".kfnkooquuokLgfk",
        "kGLgmkGLgLkmLgfk",
        "kLgmfkgLgLfkmfnk",
        "KSSgmkknnnkmgmsK",
        "KHHgmkxaaaxkfnsK",
        "KscfkxPRyrbxkscK",
        "KczKkxRyrrbxKczK",
        "KzczsKxrbrxKzczK",
        ".KzczsKxbxKzczK.",
        ".KKzzzzKxKzzzzK.",
        "..ZZZZZZZZZZZZ..",
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            px[x, y] = cmap[ch]

    return img


def validate_and_save(img: Image.Image, sprite_id: str, expected_size: tuple[int, int], out_dir: Path) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: pixel {idx} has non-binary alpha {a}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: pixel {idx} RGB {(r, g, b)} not in locked palette")

    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-twin-flask-rocker", (32, 32), make_twin_flask_rocker()),
        ("fa-pine-bark-platter-stack", (32, 16), make_pine_bark_platter_stack()),
        ("fa-camp-alpine-strawberry", (16, 16), make_camp_alpine_strawberry()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_and_save(image, sprite_id, expected_size, out_dir)


if __name__ == "__main__":
    main()