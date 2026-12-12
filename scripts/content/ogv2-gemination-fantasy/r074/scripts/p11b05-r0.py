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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(hx)[:3]
    for ramp in PALETTE.values()
    for hx in ramp
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_leaf(
    img: Image.Image,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    tilt: float,
    vein_pts: list[tuple[int, int]],
    frost_pts: list[tuple[int, int]],
) -> None:
    inside = set()
    min_x = max(0, int(cx - rx - 2))
    max_x = min(31, int(cx + rx + 2))
    min_y = max(0, int(cy - ry - 2))
    max_y = min(31, int(cy + ry + 2))

    cos_t = math.cos(tilt)
    sin_t = math.sin(tilt)

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            dx = x - cx
            dy = y - cy
            ux = (dx * cos_t + dy * sin_t) / rx
            uy = (-dx * sin_t + dy * cos_t) / ry
            # Ruffled heart/spade rhubarb blade shape
            wave = 0.08 * math.sin(ux * 5.0 + uy * 3.0)
            dist = ux * ux + (uy - 0.12 * abs(ux)) ** 2 + wave
            if dist <= 1.0:
                inside.add((x, y))

    for (x, y) in inside:
        is_edge = any((x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, c("foliage", 0))
        else:
            # Top-left lighting + crinkled leaf folds
            light = (cx - x) * 0.65 + (cy - y) * 0.85
            ripple = ((x * 3 + y * 5) % 4 == 0)
            if light > 2.2:
                shade = 6 if not ripple else 5
            elif light > 0.7:
                shade = 5 if not ripple else 4
            elif light > -0.9:
                shade = 4 if not ripple else 3
            elif light > -2.3:
                shade = 3 if not ripple else 2
            else:
                shade = 2 if not ripple else 1
            put(img, x, y, c("foliage", shade))

    for idx, (vx, vy) in enumerate(vein_pts):
        if (vx, vy) in inside:
            put(img, vx, vy, c("pink", 3) if idx == 0 else c("red", 3))

    for idx, (fx, fy) in enumerate(frost_pts):
        put(img, fx, fy, c("white", 6) if idx == 0 else c("coolwhite", 3))


def draw_stalk(img: Image.Image, pts: list[tuple[int, int]], thick_base: bool = True) -> None:
    for i, (sx, sy) in enumerate(pts):
        put(img, sx - 1, sy, c("maple", 0))
        put(img, sx, sy, c("pink", 4) if i % 3 != 2 else c("pink", 3))
        if thick_base and i < len(pts) - 2:
            put(img, sx + 1, sy, c("red", 3) if i % 2 == 0 else c("maple", 3))
            put(img, sx + 2, sy, c("maple", 0))
        else:
            put(img, sx + 1, sy, c("maple", 2))
            put(img, sx + 2, sy, c("maple", 0))


def build_frosted_rhubarb_bell() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under bell jar (left-center) and rhubarb soil patch (right)
    base_curve = {
        2: 0, 3: 1, 4: 1, 5: 2, 6: 2, 7: 2, 8: 2, 9: 2,
        10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 1, 16: 1, 17: 0,
    }
    for x, dy in base_curve.items():
        y_bot = 26 + dy
        put(img, x, y_bot + 1, c("asphalt", 0))
        if 5 <= x <= 14:
            put(img, x, y_bot + 2, c("pavement", 0))
    put(img, 1, 26, c("pavement", 0))
    put(img, 18, 27, c("pavement", 0))

    # Soil patch & contact shadow for rhubarb growing beside the bell jar (x=18..29, y=26..30)
    hspan(img, 19, 28, 29, c("asphalt", 0))
    hspan(img, 20, 27, 30, c("pavement", 0))
    draw.rectangle([19, 26, 28, 28], fill=c("soil", 1))
    hspan(img, 18, 28, 28, c("soil", 0))
    put(img, 18, 27, c("soil", 0))
    put(img, 29, 27, c("soil", 0))
    put(img, 29, 28, c("asphalt", 0))
    for sx, sy, sh in [(20, 26, 3), (21, 27, 2), (23, 26, 3), (25, 27, 2), (27, 26, 2)]:
        put(img, sx, sy, c("soil", sh))
    # Small frost patches on garden soil
    for fx, fy, col in [
        (18, 27, c("coolwhite", 2)), (19, 27, c("coolwhite", 4)), (20, 27, c("white", 5)),
        (26, 27, c("coolwhite", 4)), (27, 27, c("white", 6)), (28, 27, c("coolwhite", 2)),
    ]:
        put(img, fx, fy, col)

    # 2. Tall Terracotta Forcing Bell Jar (x=2..17, y=2..28) - solid cloche, zero front hole/mouth
    def jar_row_bounds(y: int) -> tuple[int, int]:
        if y >= 19:
            return (3, 16)
        return (4, 15)

    def terracotta_shade(x: int, x0: int, x1: int, y: int) -> tuple[int, int, int, int]:
        if x == x0:
            return c("aka", 1) if y < 20 else c("aka", 0)
        if x == x1:
            return c("aka", 0)
        w = max(1, x1 - x0)
        t = (x - x0) / w
        if t < 0.16:
            idx = 5
        elif t < 0.36:
            idx = 6
        elif t < 0.56:
            idx = 5
        elif t < 0.74:
            idx = 4
        elif t < 0.88:
            idx = 3
        else:
            idx = 2
        # Subtle porous clay speckle texture
        if (x * 7 + y * 11) % 19 == 0 and 2 <= idx <= 5:
            idx -= 1
        elif (x * 5 + y * 13) % 23 == 0 and idx == 6:
            idx = 7
        return c("aka", idx)

    # Bell body (y=11..26)
    for y in range(11, 27):
        x0, x1 = jar_row_bounds(y)
        for x in range(x0, x1 + 1):
            put(img, x, y, terracotta_shade(x, x0, x1, y))

    # Curved 3/4 mid-body decorative terracotta rib (curves downward across front cylinder)
    rib_curve = {3: 17, 4: 18, 5: 18, 6: 19, 7: 19, 8: 19, 9: 19, 10: 19, 11: 19, 12: 19, 13: 19, 14: 18, 15: 18, 16: 17}
    for x, ry in rib_curve.items():
        if x in (3, 16):
            put(img, x, ry, c("aka", 0))
            put(img, x, ry + 1, c("aka", 0))
        else:
            top_idx = 7 if 5 <= x <= 8 else (6 if x < 11 else (4 if x < 14 else 3))
            bot_idx = 3 if x < 9 else (2 if x < 13 else 1)
            put(img, x, ry, c("aka", top_idx))
            put(img, x, ry + 1, c("aka", bot_idx))

    # Flared rolled terracotta base rim (x=2..17, curving down to y=28 in front)
    for x, dy in base_curve.items():
        y_top = 24 + dy
        y_mid = 25 + dy
        y_bot = 26 + dy
        if x in (2, 17):
            put(img, x, y_top, c("aka", 0))
            put(img, x, y_mid, c("aka", 1 if x == 2 else 0))
            put(img, x, y_bot, c("aka", 0))
        else:
            hi = 7 if 4 <= x <= 8 else (6 if x <= 11 else (4 if x <= 14 else 2))
            mid = 5 if 4 <= x <= 9 else (4 if x <= 12 else (3 if x <= 14 else 1))
            put(img, x, y_top - 1, c("aka", 2 if x < 11 else 1))
            put(img, x, y_top, c("aka", hi))
            put(img, x, y_mid, c("aka", mid))
            put(img, x, y_bot, c("aka", 0))

    # Small frost drift tucked against left base foot of cloche
    for fx, fy, col in [
        (3, 25, c("coolwhite", 3)), (4, 25, c("white", 6)), (5, 26, c("white", 5)),
        (6, 26, c("coolwhite", 3)), (4, 26, c("coolwhite", 2)),
    ]:
        put(img, fx, fy, col)

    # 3. 3/4 Top Plane: Elliptical Domed Forcing Lid Collar + Thick Snow Blanket + Small Lid Knob
    # Exposed terracotta lid rim & curved upper collar groove (y=6..14, x=3..16)
    lid_ellipse = []
    for y in range(6, 14):
        for x in range(3, 17):
            nx = (x - 9.5) / 6.8
            ny = (y - 9.5) / 3.9
            if nx * nx + ny * ny <= 1.0:
                lid_ellipse.append((x, y))

    lid_set = set(lid_ellipse)
    for (x, y) in lid_ellipse:
        edge = any((x + ox, y + oy) not in lid_set for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put(img, x, y, c("aka", 0))
        else:
            if x <= 8:
                put(img, x, y, c("aka", 6))
            elif x <= 11:
                put(img, x, y, c("aka", 5))
            elif x <= 13:
                put(img, x, y, c("aka", 4))
            else:
                put(img, x, y, c("aka", 2))

    # Collar shadow crease underneath the flared circular top rim
    collar_crease = {4: 12, 5: 13, 6: 13, 7: 14, 8: 14, 9: 14, 10: 14, 11: 14, 12: 14, 13: 13, 14: 13, 15: 12}
    for x, cy in collar_crease.items():
        put(img, x, cy, c("aka", 1 if x < 10 else 0))

    # Thick sculpted white snow blanket draped across the 3/4 elliptical top plane (y=5..12, x=3..15)
    snow_lid = set()
    for y in range(5, 13):
        for x in range(3, 16):
            nx = (x - 9.0) / 6.3
            ny = (y - 8.5) / 3.4
            if nx * nx + ny * ny <= 1.0:
                # Expose lower-right terracotta rim so the circular 3/4 lid reads unmistakably
                if not (x >= 12 and y >= 10) and not (x >= 14 and y >= 9):
                    snow_lid.add((x, y))
    # Cute scalloped snow overhang drips on front-left rim
    for pt in [(5, 11), (6, 11), (6, 12), (8, 12), (9, 12), (10, 11)]:
        snow_lid.add(pt)

    for (x, y) in snow_lid:
        edge = any((x + ox, y + oy) not in snow_lid for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put(img, x, y, c("coolwhite", 0) if (y >= 10 or x >= 12) else c("coolwhite", 1))
        else:
            val = (9.5 - x) * 0.7 + (9.0 - y) * 1.1
            if val > 1.8:
                put(img, x, y, c("white", 6))
            elif val > 0.3:
                put(img, x, y, c("white", 5))
            elif val > -1.0:
                put(img, x, y, c("coolwhite", 4))
            else:
                put(img, x, y, c("coolwhite", 3))

    # Knob cast shadow on snow top plane
    for kx, ky in [(11, 7), (12, 7), (12, 6), (10, 7)]:
        if (kx, ky) in snow_lid:
            put(img, kx, ky, c("coolwhite", 2))

    # Small terracotta lid knob in center of top plane (x=7..12, y=5..7)
    for kx, col in [(8, c("aka", 1)), (9, c("aka", 6)), (10, c("aka", 5)), (11, c("aka", 2))]:
        put(img, kx, 6, col)
    for kx, col in [(8, c("aka", 0)), (9, c("aka", 4)), (10, c("aka", 3)), (11, c("aka", 0))]:
        put(img, kx, 7, col)

    # White snow cap perched atop the small lid knob (x=7..12, y=2..5)
    knob_snow = {
        (8, 2), (9, 2), (10, 2), (11, 2),
        (7, 3), (8, 3), (9, 3), (10, 3), (11, 3), (12, 3),
        (7, 4), (8, 4), (9, 4), (10, 4), (11, 4), (12, 4),
        (8, 5), (9, 5), (10, 5),
    }
    for (x, y) in knob_snow:
        edge = any((x + ox, y + oy) not in knob_snow for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            put(img, x, y, c("coolwhite", 0) if (y >= 4 or x >= 11) else c("coolwhite", 1))
        else:
            put(img, x, y, c("white", 6) if x <= 9 else c("coolwhite", 4))
    put(img, 9, 3, c("white", 6))
    put(img, 8, 4, c("white", 6))
    put(img, 10, 4, c("white", 5))

    # 4. Red Rhubarb Stalks with Broad Crinkled Green Leaves Growing Beside the Bell Jar (x=16..30)
    # Back-center tall stalk & crown leaf
    stalk_mid = [(23, 27), (23, 26), (23, 25), (23, 24), (23, 23), (23, 22), (23, 21), (24, 20), (24, 19), (24, 18), (24, 17), (24, 16), (24, 15)]
    draw_stalk(img, stalk_mid, thick_base=True)
    draw_leaf(
        img, cx=24, cy=11, rx=4.7, ry=4.2, tilt=-0.2,
        vein_pts=[(24, 14), (24, 13), (24, 12), (24, 11), (23, 12), (25, 12)],
        frost_pts=[(22, 8), (23, 8)],
    )

    # Left stalk & crinkled green leaf growing right beside the jar
    stalk_left = [(20, 27), (20, 26), (20, 25), (20, 24), (20, 23), (19, 22), (19, 21), (19, 20), (19, 19), (19, 18), (19, 17)]
    draw_stalk(img, stalk_left, thick_base=False)
    draw_leaf(
        img, cx=19, cy=14, rx=3.8, ry=3.4, tilt=-0.35,
        vein_pts=[(19, 16), (19, 15), (18, 14), (18, 13)],
        frost_pts=[(17, 12), (18, 12)],
    )

    # Front-right arching red stalk & broad drooping green leaf
    stalk_right = [(25, 27), (25, 26), (25, 25), (26, 24), (26, 23), (26, 22), (27, 21), (27, 20)]
    draw_stalk(img, stalk_right, thick_base=True)
    draw_leaf(
        img, cx=27, cy=18, rx=3.7, ry=3.5, tilt=0.35,
        vein_pts=[(27, 20), (27, 19), (28, 18), (28, 17)],
        frost_pts=[(27, 15), (28, 15)],
    )

    return img


def build_ice_violin_case() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Contoured violin-shaped wooden case column profile:
    # x -> (lid_top, hinge_y, vel_top, vel_bot, front_lip, wall_bot)
    # Left = lower bout (x=3..10), pinched waist (x=11..13), upper bout (x=14..18), narrow neck & scroll (x=19..29)
    profile = {
        3:  (3, 13, 15, 23, 24, 27),
        4:  (2, 13, 14, 24, 25, 28),
        5:  (2, 13, 14, 24, 25, 29),
        6:  (1, 13, 14, 24, 25, 29),
        7:  (1, 13, 14, 24, 25, 29),
        8:  (1, 13, 14, 24, 25, 29),
        9:  (2, 13, 14, 24, 25, 29),
        10: (3, 13, 15, 23, 24, 28),
        11: (4, 14, 16, 22, 23, 27),
        12: (5, 14, 16, 22, 23, 26),
        13: (4, 14, 16, 22, 23, 27),
        14: (3, 13, 15, 23, 24, 28),
        15: (2, 13, 15, 23, 24, 28),
        16: (2, 13, 15, 23, 24, 28),
        17: (2, 13, 15, 23, 24, 28),
        18: (3, 13, 15, 23, 24, 28),
        19: (5, 14, 16, 22, 23, 27),
        20: (6, 15, 17, 21, 22, 25),
        21: (6, 15, 17, 21, 22, 25),
        22: (6, 15, 17, 21, 22, 25),
        23: (6, 15, 17, 21, 22, 25),
        24: (6, 15, 17, 21, 22, 25),
        25: (6, 15, 16, 21, 22, 25),
        26: (5, 15, 16, 21, 22, 25),
        27: (5, 15, 16, 21, 22, 25),
        28: (5, 15, 16, 21, 22, 25),
        29: (6, 15, 17, 20, 21, 24),
    }

    # 1. Opaque soft contact shadow beneath the contoured case
    put(img, 2, 27, c("asphalt", 0))
    for x, (_, _, _, _, _, wbot) in profile.items():
        put(img, x, wbot + 1, c("asphalt", 0))
        if 5 <= x <= 18:
            put(img, x, min(31, wbot + 2), c("pavement", 0))
    put(img, 30, 25, c("asphalt", 0))

    # 2. Left & Right outer wooden side walls of case and open lid
    vspan(img, 2, 4, 12, c("darkwood", 0))
    vspan(img, 2, 15, 26, c("darkwood", 0))
    vspan(img, 3, 4, 12, c("wood", 4))
    vspan(img, 30, 7, 14, c("darkwood", 0))
    vspan(img, 30, 16, 24, c("darkwood", 0))

    # 3. Draw Open Contoured Wooden Lid (tilted up behind hinge_y) & Flat Lower Wooden Case Tray
    for x, (ltop, hy, vtop, vbot, flip, wbot) in profile.items():
        # Open Lid: outer wooden rim + recessed plush dark navy lining
        put(img, x, ltop, c("darkwood", 0))
        rim_light = 5 if x < 10 or (14 <= x <= 17) else 4
        put(img, x, ltop + 1, c("wood", rim_light))
        for y in range(ltop + 2, hy):
            if x in (3, 29):
                put(img, x, y, c("wood", 3 if x == 3 else 2))
            else:
                # Velvet lining inside open lid
                lid_v = 2 if (y <= ltop + 3 and x < 18) else (1 if y < hy - 1 else 0)
                put(img, x, y, c("navy", lid_v))

        # Wooden hinge rail between lid and lower flat tray
        put(img, x, hy, c("darkwood", 1))
        for y in range(hy + 1, vtop):
            put(img, x, y, c("wood", 3 if x < 19 else 2))

        # Lower flat tray: dark plush velvet cavity (top plane)
        for y in range(vtop, vbot + 1):
            if x in (3, 29):
                put(img, x, y, c("wood", 4 if x == 3 else 2))
            else:
                v_idx = 0 if (y == vtop or x >= 20) else (2 if y == vbot else 1)
                put(img, x, y, c("navy", v_idx))

        # Front wooden lip of lower tray (3/4 top rim edge)
        for y in range(vbot + 1, flip + 1):
            lip_sh = 6 if (4 <= x <= 8 or 15 <= x <= 17) else (5 if x < 20 else 4)
            put(img, x, y, c("wood", lip_sh))

        # Front 3D vertical wooden wall showing depth, curvature shading & bottom outline
        for y in range(flip + 1, wbot):
            # Curved bout shading: left sides of bouts catch top-left light, right sides turn into shadow
            if x in (4, 5, 6, 14, 15):
                w_sh = 4 if y == flip + 1 else 3
            elif x in (7, 8, 16, 17, 20, 21, 22, 23):
                w_sh = 3 if y == flip + 1 else 2
            else:
                w_sh = 2 if y == flip + 1 else 1
            put(img, x, y, c("wood", w_sh))
        put(img, x, wbot, c("darkwood", 0))

    # Small brass hinges on interior hinge rail & Violin Bow clipped horizontally inside the open lid
    for hx in (7, 17):
        put(img, hx, 13, c("yellow", 3))
        put(img, hx + 1, 13, c("yellow", 2))

    # Violin bow inside open lid (y=9..10, x=5..27)
    hspan(img, 5, 26, 9, c("cedar", 4))
    hspan(img, 6, 16, 9, c("cedar", 5))
    put(img, 27, 10, c("cedar", 4))
    put(img, 5, 10, c("darkwood", 0))  # Ebony bow frog
    put(img, 6, 10, c("white", 5))     # Pearl eye on frog
    hspan(img, 7, 26, 10, c("cream", 5))  # Bow horsehair

    # 4. Violin Nestled Inside the Open Lower Tray (symmetric around y=19)
    # Violin golden-amber spruce/maple body heights per column:
    # Lower bout (9px tall) -> pinched C-bout waist (3px tall) -> upper bout (7px tall)
    violin_body = {
        4:  (17, 21),
        5:  (16, 22),
        6:  (15, 23),
        7:  (15, 23),
        8:  (15, 23),
        9:  (16, 22),
        10: (16, 22),
        11: (18, 20),
        12: (18, 20),
        13: (18, 20),
        14: (17, 21),
        15: (16, 22),
        16: (16, 22),
        17: (16, 22),
        18: (17, 21),
    }

    for vx, (vy0, vy1) in violin_body.items():
        for vy in range(vy0, vy1 + 1):
            is_border = (vy == vy0 or vy == vy1 or vx in (4, 18))
            if is_border:
                # Warm purfling rim: top-left brighter amber, bottom-right deep burnt violin varnish
                if vy == vy0 and vx in (5, 6, 7, 8, 15, 16):
                    put(img, vx, vy, c("orange", 4))
                elif vy == vy1 or vx == 18:
                    put(img, vx, vy, c("orange", 1))
                else:
                    put(img, vx, vy, c("orange", 2))
            else:
                light = (10 - vx) * 0.25 + (19 - vy) * 0.7
                if light > 1.3:
                    put(img, vx, vy, c("orange", 5))
                elif light > 0.1:
                    put(img, vx, vy, c("orange", 4))
                elif light > -1.0:
                    put(img, vx, vy, c("orange", 3))
                else:
                    put(img, vx, vy, c("orange", 2))

    # Violin endpin, dark ebony chinrest, tailpiece, f-holes, pale maple bridge, fingerboard & scroll
    put(img, 3, 19, c("darkwood", 2))  # Endpin button

    # Ebony chinrest (lower-left of lower bout)
    for cx_p, cy_p, col in [
        (5, 21, c("ink", 2)), (6, 21, c("ink", 1)),
        (5, 22, c("ink", 0)), (6, 22, c("ink", 0)), (7, 22, c("ink", 0)),
    ]:
        put(img, cx_p, cy_p, col)

    # Ebony tailpiece
    hspan(img, 4, 8, 19, c("ink", 0))
    put(img, 5, 18, c("ink", 1))

    # Dark f-holes flanking the waist
    put(img, 9, 17, c("orange", 0))
    put(img, 10, 17, c("orange", 0))
    put(img, 9, 21, c("orange", 0))
    put(img, 10, 21, c("orange", 0))

    # Pale carved maple bridge at pinched waist (x=11)
    vspan(img, 11, 18, 20, c("cream", 5))

    # Neck (warm maple underside at y=20) & dark ebony fingerboard (x=14..24, y=18..19)
    hspan(img, 19, 24, 20, c("orange", 2))
    hspan(img, 14, 24, 18, c("ink", 1))
    hspan(img, 14, 24, 19, c("ink", 0))

    # Fine silver strings gleaming from tailpiece over bridge and along fingerboard
    for sx in (9, 10, 12, 13):
        put(img, sx, 19, c("steel", 6))
    for sx in (15, 18, 21, 23):
        put(img, sx, 18, c("steel", 5))

    # Pegbox, tuning pegs & carved wooden scroll (x=25..28)
    for px_x in (25, 26):
        put(img, px_x, 18, c("orange", 3))
        put(img, px_x, 19, c("ink", 0))
        put(img, px_x, 20, c("orange", 2))
    # 4 tiny tuning pegs
    for peg_x, peg_y in [(25, 17), (26, 17), (25, 21), (26, 21)]:
        put(img, peg_x, peg_y, c("ink", 2))
    # Carved golden scroll curl
    put(img, 27, 17, c("orange", 4))
    put(img, 27, 18, c("orange", 5))
    put(img, 27, 19, c("orange", 3))
    put(img, 27, 20, c("orange", 2))
    put(img, 28, 18, c("orange", 4))
    put(img, 28, 19, c("orange", 3))

    # 5. Case Hardware: Front Brass Latches & Sturdy Dark Handle at Waist
    for lx, ly in [(9, 25), (20, 22)]:
        put(img, lx, ly, c("yellow", 5))
        put(img, lx, ly + 1, c("yellow", 3))

    # Thick dark handle mounted on front waist wall (x=11..14, y=24..27)
    put(img, 11, 25, c("yellow", 4))
    put(img, 14, 25, c("yellow", 3))
    hspan(img, 11, 14, 26, c("darkwood", 2))
    hspan(img, 11, 14, 27, c("darkwood", 0))
    put(img, 12, 25, c("darkwood", 1))
    put(img, 13, 25, c("darkwood", 1))

    # 6. Crystalline Frost & Small Pointed Icicles Along the Case Edges
    # Frost rime along top outer edges of the open wooden lid
    lid_frost = [
        (3, 3, c("coolwhite", 0)), (4, 2, c("coolwhite", 0)), (5, 2, c("white", 6)),
        (6, 1, c("coolwhite", 0)), (7, 1, c("coolwhite", 0)), (8, 1, c("coolwhite", 0)),
        (6, 2, c("white", 6)), (7, 2, c("white", 6)), (8, 2, c("coolwhite", 4)),
        (7, 3, c("glass", 6)), (9, 2, c("coolwhite", 3)),
        (15, 2, c("coolwhite", 0)), (16, 2, c("coolwhite", 0)), (17, 2, c("coolwhite", 0)),
        (15, 3, c("white", 6)), (16, 3, c("glass", 6)), (17, 3, c("coolwhite", 4)),
        (26, 5, c("coolwhite", 0)), (27, 5, c("coolwhite", 0)), (28, 5, c("coolwhite", 0)),
        (26, 6, c("white", 6)), (27, 6, c("glass", 6)), (28, 6, c("coolwhite", 4)),
        (29, 6, c("coolwhite", 3)), (29, 7, c("glass", 5)),
    ]
    for fx, fy, col in lid_frost:
        put(img, fx, fy, col)

    # Frost patches along front wooden case lip
    front_frost = [
        (4, 25, c("coolwhite", 4)), (5, 25, c("white", 6)), (6, 25, c("glass", 6)),
        (7, 25, c("white", 6)), (8, 25, c("coolwhite", 4)),
        (15, 24, c("coolwhite", 4)), (16, 24, c("white", 6)), (17, 24, c("glass", 6)), (18, 24, c("coolwhite", 3)),
        (22, 22, c("white", 6)), (23, 22, c("glass", 6)),
        (27, 22, c("coolwhite", 4)), (28, 22, c("white", 6)), (29, 21, c("glass", 5)),
    ]
    for fx, fy, col in front_frost:
        put(img, fx, fy, col)

    # Helper to draw crisp vertical pointed icicles hanging from case edges
    def draw_icicle(ix: int, y_start: int, length: int) -> None:
        shades = [c("white", 6), c("glass", 6), c("glass", 5), c("glass", 4), c("glass", 2), c("glass", 1)]
        for step in range(length):
            if step == length - 1:
                col = c("glass", 1)
            elif step == length - 2:
                col = c("glass", 3)
            else:
                col = shades[min(step, len(shades) - 1)]
            put(img, ix, y_start + step, col)

    # Small icicles hanging off left/right open lid edges & along front wooden rim
    draw_icicle(2, 7, 4)
    draw_icicle(30, 8, 4)
    draw_icicle(5, 26, 4)
    draw_icicle(7, 26, 5)
    put(img, 8, 26, c("glass", 5))
    put(img, 8, 27, c("glass", 3))
    draw_icicle(16, 25, 5)
    draw_icicle(18, 25, 4)
    draw_icicle(22, 23, 4)
    draw_icicle(28, 23, 4)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-frosted-rhubarb-bell": build_frosted_rhubarb_bell(),
        "fa-ice-violin-case": build_ice_violin_case(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()