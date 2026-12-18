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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def draw_quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 24,
) -> list[tuple[int, int]]:
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pt = (int(round(x)), int(round(y)))
        if not pts or pts[-1] != pt:
            pts.append(pt)
    return pts


# ---------------------------------------------------------------------------
# Sprite 1: fa-pineapple-provision-sling
# ---------------------------------------------------------------------------
def draw_pineapple_body(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    yel = PAL["yellow"]
    org = PAL["orange"]
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))

    inside = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                inside.add((x, y))

    for x, y in inside:
        is_border = any((x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        if is_border:
            put(img, x, y, yel[0] if (nx + ny) < 0.15 else org[0])
            continue

        light = -0.65 * nx - 0.55 * ny
        cell = (x + y) % 2 == 0
        eye = ((x - y) % 4 == 0) and not cell

        if light > 0.35:
            col = yel[5] if cell else yel[3]
        elif light > 0.05:
            col = yel[4] if cell else (org[2] if eye else org[3])
        elif light > -0.30:
            col = yel[3] if cell else (org[1] if eye else org[2])
        else:
            col = org[3] if cell else org[1]
        put(img, x, y, col)


def draw_pineapple_crown(
    img: Image.Image,
    cx: int,
    base_y: int,
    leaves: list[tuple[tuple[float, float], tuple[float, float], tuple[float, float], int]],
) -> None:
    fol = PAL["foliage"]
    # First pass: dark outline & leaf under-shadow for broad leaf silhouettes
    leaf_paths = []
    for p0, p1, p2, tone in leaves:
        pts = draw_quad_bezier(p0, p1, p2, 24)
        leaf_paths.append((pts, tone))
        n = len(pts)
        for idx, (lx, ly) in enumerate(pts):
            put(img, lx, ly + 1, fol[0])
            if idx < n - 1:
                put(img, lx - 1, ly, fol[0])
                put(img, lx + 1, ly, fol[0])
                put(img, lx, ly - 1, fol[0])

    # Second pass: broad green leaf blades shaded by top-left lighting
    for pts, tone in leaf_paths:
        n = len(pts)
        for idx, (lx, ly) in enumerate(pts):
            t = idx / max(1, n - 1)
            if t < 0.22:
                c_main = fol[2]
                c_sub = fol[1]
            elif t < 0.72:
                c_main = fol[min(6, tone + 1)]
                c_sub = fol[max(2, tone - 1)]
            else:
                c_main = fol[tone]
                c_sub = fol[max(1, tone - 1)]

            put(img, lx, ly, c_main)
            if 0.12 < t < 0.78:
                # Broaden mid-blade to 2px thickness
                put(img, lx, ly + 1, c_sub)

    # Rosette base core
    for dx in (-1, 0, 1):
        put(img, cx + dx, base_y, fol[2] if dx >= 0 else fol[3])
        put(img, cx + dx, base_y + 1, fol[0])


def make_pineapple_provision_sling() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    asp = PAL["asphalt"]
    soil = PAL["soil"]
    straw = PAL["straw"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    for y in range(18, 31):
        for x in range(1, 31):
            nx = (x - 16.2) / 13.8
            ny = (y - 24.4) / 5.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                put(img, x, y, ink[0] if d < 0.76 else asp[1])

    # 2. Slack canvas cargo sling spread across the ground
    lobes = [
        (15.5, 22.6, 12.6, 5.8),  # main spread sheet
        (5.0, 19.2, 3.6, 2.5),    # back-left slack corner fold
        (26.2, 19.4, 3.6, 2.5),   # back-right slack corner fold
        (6.4, 26.4, 4.6, 2.6),    # front-left corner apron
        (24.8, 26.6, 4.6, 2.6),   # front-right corner apron
        (15.5, 27.2, 6.8, 2.3),   # front slack drape
    ]
    sling_mask = set()
    for y in range(14, 30):
        for x in range(1, 31):
            for lcx, lcy, lrx, lry in lobes:
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    sling_mask.add((x, y))
                    break

    for x, y in sling_mask:
        is_edge = any((x + dx, y + dy) not in sling_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, soil[0])
            continue

        # Top-left lighting + radial cloth folds + recessed center hollow
        dx = x - 15.5
        dy = y - 21.5
        dist_center = math.hypot(dx / 9.5, (y - 19.5) / 4.2)
        fold_wave = math.sin(dx * 0.65 + dy * 0.45)
        light = -0.045 * dx - 0.055 * (y - 22.0) + 0.16 * fold_wave

        if dist_center < 0.92:
            col = soil[0] if dist_center < 0.65 else soil[1]
        else:
            if light > 0.22:
                col = soil[5]
            elif light > 0.06:
                col = soil[4]
            elif light > -0.14:
                col = soil[3]
            elif light > -0.32:
                col = soil[2]
            else:
                col = soil[1]
        put(img, x, y, col)

        # Slack woven rope net lines across the outer cargo sling apron
        if dist_center >= 0.95 and ((x + 2 * y) % 5 == 0 or (x - 2 * y) % 5 == 0):
            if light > 0.08:
                put(img, x, y, straw[3])
            elif light > -0.20:
                put(img, x, y, straw[2])
            else:
                put(img, x, y, straw[1])

    # Slack corner rope bridles / grommet loops lying on ground
    rope_loops = [
        [(3, 19), (2, 19), (1, 20), (1, 21), (2, 22), (3, 21)],
        [(28, 19), (29, 19), (30, 20), (30, 21), (29, 22), (28, 21)],
        [(4, 27), (3, 28), (4, 29), (6, 29), (7, 28)],
        [(27, 27), (28, 28), (27, 29), (25, 29), (24, 28)],
    ]
    for loop in rope_loops:
        for lx, ly in loop:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (lx + ox, ly + oy) not in sling_mask:
                    put(img, lx + ox, ly + oy, straw[0])
        for idx, (lx, ly) in enumerate(loop):
            put(img, lx, ly, straw[4] if (lx < 16 and idx < 3) else straw[2])

    # Back rope rim peeks flanking the pineapples
    for rx, ry in [(5, 16), (6, 15), (7, 15), (24, 15), (25, 15), (26, 16)]:
        put(img, rx, ry - 1, straw[0])
        put(img, rx, ry, straw[3] if rx < 16 else straw[2])
        put(img, rx, ry + 1, straw[0])

    # 3. Three golden pineapples + three broad green crowns
    # Back-left pineapple
    draw_pineapple_body(img, 9.5, 15.0, 4.3, 5.0)
    # Back-right pineapple
    draw_pineapple_body(img, 21.5, 15.0, 4.3, 5.0)

    # Back-left crown (rises to y=2)
    draw_pineapple_crown(
        img,
        9,
        10,
        [
            ((9, 10), (5, 8), (2, 10), 4),
            ((9, 10), (5, 6), (3, 6), 5),
            ((9, 9), (6, 4), (5, 2), 5),
            ((9, 9), (9, 4), (9, 2), 5),
            ((10, 9), (12, 4), (13, 3), 4),
            ((10, 10), (13, 6), (15, 7), 3),
        ],
    )

    # Back-right crown (rises to y=2)
    draw_pineapple_crown(
        img,
        22,
        10,
        [
            ((21, 10), (18, 6), (16, 7), 4),
            ((21, 9), (19, 4), (18, 3), 5),
            ((22, 9), (22, 4), (22, 2), 5),
            ((22, 9), (25, 4), (26, 2), 4),
            ((23, 10), (26, 6), (28, 6), 4),
            ((23, 10), (26, 8), (29, 10), 3),
        ],
    )

    # Front-center pineapple nestled slightly lower in 3/4 view
    draw_pineapple_body(img, 15.5, 18.2, 4.6, 5.0)

    # Front-center broad green crown rising between and in front of the back two
    draw_pineapple_crown(
        img,
        15,
        13,
        [
            ((15, 13), (11, 11), (8, 12), 4),
            ((15, 13), (11, 8), (9, 8), 5),
            ((15, 12), (13, 7), (12, 5), 5),
            ((15, 12), (15, 7), (16, 5), 5),
            ((16, 12), (18, 7), (19, 5), 4),
            ((16, 13), (20, 8), (22, 8), 4),
            ((16, 13), (20, 11), (23, 12), 3),
        ],
    )

    # 4. Knotted cargo sling rim wrapping across the front of the pineapples
    rim_pts = (
        draw_quad_bezier((4, 17), (9, 23), (15, 23), 18)
        + draw_quad_bezier((15, 23), (22, 23), (27, 17), 18)[1:]
    )
    for rx, ry in rim_pts:
        put(img, rx, ry - 1, straw[0])
        put(img, rx, ry + 2, straw[0])
        put(img, rx - 1, ry, straw[0])
        put(img, rx + 1, ry, straw[0])

    for idx, (rx, ry) in enumerate(rim_pts):
        twist = (idx % 3 == 0)
        if rx < 16:
            top_c = straw[5] if twist else straw[4]
            bot_c = straw[3] if twist else straw[2]
        else:
            top_c = straw[4] if twist else straw[3]
            bot_c = straw[2] if twist else straw[1]
        put(img, rx, ry, top_c)
        put(img, rx, ry + 1, bot_c)

    # Chunky knots spaced along the cargo rim + net cords tying down to apron
    knots = [(5, 18), (10, 21), (15, 23), (21, 21), (26, 18)]
    for kx, ky in knots:
        # Tie-down cord from knot into spread canvas apron
        cord_end_x = kx - 1 if kx < 15 else (kx + 1 if kx > 15 else kx)
        draw.line([(kx, ky + 1), (cord_end_x, min(28, ky + 5))], fill=straw[1])
        put(img, cord_end_x + (1 if kx <= 15 else -1), min(28, ky + 4), straw[3])

        # 3x3 overhand rope knot
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) == 1 and abs(dy) == 1:
                    put(img, kx + dx, ky + dy, straw[0])
                else:
                    put(img, kx + dx, ky + dy, straw[3])
        put(img, kx - 1, ky - 1, straw[0])
        put(img, kx, ky - 1, straw[5] if kx < 18 else straw[4])
        put(img, kx - 1, ky, straw[4] if kx < 18 else straw[3])
        put(img, kx, ky, straw[3])
        put(img, kx + 1, ky, straw[2])
        put(img, kx, ky + 1, straw[1])
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            if abs(ox) + abs(oy) == 2:
                put(img, kx + ox, ky + oy, straw[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-shipboard-fiddle-case
# ---------------------------------------------------------------------------
def interp_profile(u: float, knots: list[tuple[float, float]]) -> float:
    if u <= knots[0][0] or u >= knots[-1][0]:
        return 0.0
    for i in range(len(knots) - 1):
        u0, w0 = knots[i]
        u1, w1 = knots[i + 1]
        if u0 <= u <= u1:
            t = smoothstep((u - u0) / (u1 - u0))
            return w0 + (w1 - w0) * t
    return 0.0


def case_half_width(u: float) -> float:
    if u < -11.8 or u > 12.2:
        return 0.0
    if u < -10.0:
        t = (u - (-10.0)) / 1.8
        return 3.75 * math.sqrt(max(0.0, 1.0 - t * t))
    if u > 10.5:
        t = (u - 10.5) / 1.7
        return 2.15 * math.sqrt(max(0.0, 1.0 - t * t))
    knots = [
        (-10.0, 3.75),
        (-8.0, 4.55),   # lower bout
        (-5.6, 3.75),
        (-3.3, 2.65),   # C-bout waist
        (-1.0, 3.45),
        (1.2, 3.85),    # upper bout
        (3.6, 3.05),
        (5.4, 2.05),    # neck channel
        (9.2, 1.95),
        (10.5, 2.15),   # scroll pocket
    ]
    return interp_profile(u, knots)


def violin_body_half_width(u: float) -> float:
    if u < -10.5 or u > 3.3:
        return 0.0
    if u < -9.1:
        t = (u - (-9.1)) / 1.4
        return 2.95 * math.sqrt(max(0.0, 1.0 - t * t))
    if u > 2.1:
        t = (u - 2.1) / 1.2
        return 2.50 * math.sqrt(max(0.0, 1.0 - t * t))
    knots = [
        (-9.1, 2.95),
        (-7.6, 3.45),   # lower bout
        (-5.4, 2.80),
        (-3.3, 1.75),   # sharp violin C-waist
        (-1.2, 2.55),
        (0.9, 2.90),    # upper bout
        (2.1, 2.50),
    ]
    return interp_profile(u, knots)


def make_shipboard_fiddle_case() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    asp = PAL["asphalt"]
    dwood = PAL["darkwood"]
    wood = PAL["wood"]
    tile = PAL["tile"]
    fwood = PAL["floorwood"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    kuro = PAL["kuro"]
    cream = PAL["cream"]
    cwhite = PAL["coolwhite"]

    # Diagonal deck orientation (-42 deg) with 3/4 vertical foreshortening
    cx0, cy0 = 15.4, 14.3
    y_scale = 0.84
    theta = math.radians(42.0)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    def xy_to_uv(px: float, py: float) -> tuple[float, float]:
        dx = px - cx0
        dy = (py - cy0) / y_scale
        u = dx * cos_t - dy * sin_t
        v = dx * sin_t + dy * cos_t
        return u, v

    v_lid = -4.55
    v_base = 4.55

    lid_top = set()
    base_top = set()
    hinge_top = set()

    for y in range(32):
        for x in range(32):
            u, v = xy_to_uv(x, y)
            w = case_half_width(u)
            if w > 0.0:
                if abs(v - v_lid) <= w:
                    lid_top.add((x, y))
                if abs(v - v_base) <= w:
                    base_top.add((x, y))
            # Two brass hinges bridging the central seam between the two halves
            if (-8.5 <= u <= -7.0 or 0.5 <= u <= 2.0) and abs(v) <= 0.95:
                hinge_top.add((x, y))

    all_top = lid_top | base_top | hinge_top

    # 1. Contact shadow beneath the 3/4 case walls on the deck
    for y in range(32):
        for x in range(32):
            if (x, y) in all_top:
                continue
            # Check extruded case footprint above
            hit_base = any((x, y - dy) in base_top or (x - 1, y - dy) in base_top for dy in (3, 4))
            hit_lid = any((x, y - dy) in lid_top or (x - 1, y - dy) in lid_top for dy in (2, 3))
            if hit_base or hit_lid:
                core = any((x, y - dy) in base_top for dy in (3,)) or any((x, y - dy) in lid_top for dy in (2,))
                put(img, x, y, ink[0] if core else asp[1])

    # 2. 3/4 vertical exterior front/side walls of both halves
    # Open lid exterior thickness (2px tall)
    for y in range(32):
        for x in range(32):
            if (x, y) in all_top:
                continue
            for dy in (1, 2):
                if (x, y - dy) in lid_top:
                    is_bot = (y + 1 >= 32) or ((x, y + 1 - 1) not in lid_top and (x, y + 1 - 2) not in lid_top)
                    if is_bot or dy == 2:
                        put(img, x, y, dwood[0])
                    else:
                        put(img, x, y, dwood[3] if x < 12 else dwood[2])
                    break

    # Lower violin-holding half exterior thickness (3px tall front wall)
    for y in range(32):
        for x in range(32):
            if (x, y) in base_top or (x, y) in hinge_top:
                continue
            for dy in (1, 2, 3):
                if (x, y - dy) in base_top:
                    has_below = any((x, y + 1 - k) in base_top for k in (1, 2, 3))
                    u, _ = xy_to_uv(x, y - dy)
                    if not has_below or dy == 3:
                        put(img, x, y, dwood[0])
                    elif dy == 1:
                        put(img, x, y, wood[3] if u < -2.0 else dwood[4])
                    else:
                        put(img, x, y, dwood[2] if u < 0.0 else dwood[1])

                    # Brass latch clasps mounted on front wall of base shell
                    if dy in (1, 2) and (-6.2 <= u <= -5.2 or 2.5 <= u <= 3.5):
                        put(img, x, y, yel[4] if dy == 1 else yel[2])
                    break

    # 3. Upper-left half: Open lid exposing faded blue plush lining
    for x, y in lid_top:
        u, v = xy_to_uv(x, y)
        w = case_half_width(u)
        dv = v - v_lid
        dist_rim = w - abs(dv)

        is_outer = any((x + dx, y + dy) not in lid_top for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            # Dark wood outline around lid rim
            put(img, x, y, dwood[0])
            continue

        if dist_rim < 0.95:
            # Wooden case rim surrounding the blue lining
            put(img, x, y, wood[4] if (dv < 0 and u < 4) else dwood[3])
            # Small open lid latch catch on outer top-left edge
            if dv < -1.0 and (-6.0 <= u <= -5.1 or 2.4 <= u <= 3.3):
                put(img, x, y, yel[3])
            continue

        # Exposed faded blue lining inside the lid
        # Recessed shadow cast by upper-left inner rim (dv < 0 is top-left side)
        if dv < -w + 1.85 or u > 9.8:
            col = tile[1] if dv > -w + 1.35 else tile[0]
        else:
            # Soft plush cushion contour + faded wear highlight + bow ribbon strap
            cushion = math.cos((dv / max(1.0, w - 1.0)) * 1.3)
            bow_ribbon = abs(u + 1.5 - 0.35 * dv) < 0.55
            neck_pad = 3.6 <= u <= 5.2
            if bow_ribbon:
                col = tile[5] if dv < 0.5 else tile[4]
            elif neck_pad:
                col = tile[4] if dv < 0.5 else tile[3]
            elif cushion > 0.78 and -9.2 < u < 2.8:
                col = tile[5] if ((x + y) % 3 != 0 and dv > -0.8) else tile[4]
            elif cushion > 0.42:
                col = tile[3]
            else:
                col = tile[2]
        put(img, x, y, col)

    # 4. Lower-right half: Case interior rim + faded blue cavity bed
    for x, y in base_top:
        u, v = xy_to_uv(x, y)
        w = case_half_width(u)
        dv = v - v_base
        dist_rim = w - abs(dv)

        is_outer = any((x + dx, y + dy) not in base_top for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put(img, x, y, dwood[0])
            continue

        if dist_rim < 0.95:
            put(img, x, y, wood[3] if dv < 0 else dwood[3])
            continue

        # Faded blue lining peeking around the amber violin
        if dv < -w + 1.9:
            put(img, x, y, tile[1])
        elif dv < 0:
            put(img, x, y, tile[2])
        else:
            put(img, x, y, tile[3])

    # Brass hinges joining the two open case halves
    for x, y in hinge_top:
        u, v = xy_to_uv(x, y)
        is_h_edge = any((x + dx, y + dy) not in hinge_top for dx, dy in ((-1, 0), (1, 0)))
        if is_h_edge and abs(v) > 0.65:
            put(img, x, y, yel[0])
        elif v < 0:
            put(img, x, y, yel[4])
        else:
            put(img, x, y, yel[2])

    # 5. Amber violin nestled in the lower-right half
    violin_pts = set()
    for x, y in base_top:
        u, v = xy_to_uv(x, y)
        dv = v - v_base
        vw = violin_body_half_width(u)
        if vw > 0.0 and abs(dv) <= vw:
            violin_pts.add((x, y))

    # 1px 3/4 violin body rib shadow inside blue lining
    for x, y in list(violin_pts):
        if (x, y + 1) in base_top and (x, y + 1) not in violin_pts:
            put(img, x, y + 1, fwood[0])

    # Arched amber spruce top plate of violin
    for x, y in violin_pts:
        u, v = xy_to_uv(x, y)
        dv = v - v_base
        vw = violin_body_half_width(u)
        is_v_edge = any((x + dx, y + dy) not in violin_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_v_edge:
            put(img, x, y, fwood[0] if dv > 0.3 else fwood[1])
            continue

        # Top-left arch gleam & rich amber wood warmth
        arch = 1.0 - (abs(dv) / max(0.8, vw))
        light = -0.35 * (dv / max(0.8, vw)) + 0.45 * arch
        if light > 0.52 and (-8.5 < u < -5.8 or -0.5 < u < 1.6):
            col = org[5]
        elif light > 0.34:
            col = org[4]
        elif light > 0.16:
            col = org[3]
        elif light > 0.0:
            col = fwood[4]
        else:
            col = org[2]
        put(img, x, y, col)

        # Dark f-hole slits flanking the waist
        if -4.4 <= u <= -2.4 and 1.05 <= abs(dv) <= 1.65:
            put(img, x, y, fwood[0])

    # Violin neck, ebony fingerboard, pegbox, carved amber scroll, tailpiece, bridge & strings
    for x, y in base_top:
        u, v = xy_to_uv(x, y)
        dv = v - v_base

        # Tuning pegs sticking out from pegbox
        if 8.7 <= u <= 10.1 and 0.85 < abs(dv) <= 1.65:
            put(img, x, y, dwood[1] if dv > 0 else wood[4])

        # Carved amber scroll & pegbox at head end
        if 8.6 <= u <= 11.4 and abs(dv) <= 0.95:
            if u > 10.0:
                put(img, x, y, org[4] if dv <= 0.1 else org[3])
            else:
                put(img, x, y, fwood[1] if abs(dv) > 0.45 else org[2])
            if 10.4 <= u <= 11.0 and abs(dv) <= 0.35:
                put(img, x, y, fwood[0])  # scroll volute eye

        # Ebony fingerboard extending over upper bout & neck
        if -1.3 <= u < 8.6 and abs(dv) <= 0.72:
            put(img, x, y, kuro[2] if dv < -0.15 else kuro[0])

        # Ebony tailpiece at lower bout
        tail_w = 0.35 + 0.45 * max(0.0, (-6.2 - u) / 3.5)
        if -9.8 <= u <= -6.2 and abs(dv) <= tail_w:
            put(img, x, y, kuro[2] if dv < 0 else kuro[0])

        # Pale maple bridge at waist
        if -3.85 <= u <= -3.10 and abs(dv) <= 1.15:
            put(img, x, y, cream[5] if dv < 0.2 else cream[3])

        # Fine silvery strings running from tailpiece across bridge & fingerboard
        if -6.2 < u < 8.4 and abs(dv) <= 0.28:
            if -3.85 <= u <= -3.10:
                put(img, x, y, cream[6])
            elif (x + y) % 2 == 0:
                put(img, x, y, cwhite[3])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-barnacled-strongbox
# ---------------------------------------------------------------------------
def stamp_barnacle(img: Image.Image, cx: int, cy: int, size: int) -> None:
    wht = PAL["white"]
    stn = PAL["stone"]

    if size == 4:
        # 4x4 volcano-cone barnacle centered around (cx, cy)
        coords = [
            (-1, -2, wht[0]), (0, -2, wht[0]), (1, -2, wht[0]),
            (-2, -1, wht[0]), (-1, -1, wht[6]), (0, -1, wht[5]), (1, -1, wht[3]), (2, -1, wht[0]),
            (-2, 0, wht[0]),  (-1, 0, wht[5]),  (0, 0, stn[0]),  (1, 0, wht[2]),  (2, 0, wht[0]),
            (-2, 1, wht[0]),  (-1, 1, wht[3]),  (0, 1, wht[2]),  (1, 1, wht[1]),  (2, 1, wht[0]),
            (-1, 2, wht[0]),  (0, 2, wht[0]),   (1, 2, wht[0]),
        ]
        for dx, dy, col in coords:
            put(img, cx + dx, cy + dy, col)
    elif size == 3:
        # 3x3 volcano-cone barnacle
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    put(img, cx, cy, stn[0])
                elif dx + dy < 0:
                    put(img, cx + dx, cy + dy, wht[6] if (dx == -1 and dy == -1) else wht[5])
                elif dx + dy == 0:
                    put(img, cx + dx, cy + dy, wht[4])
                else:
                    put(img, cx + dx, cy + dy, wht[1] if (dx == 1 and dy == 1) else wht[2])
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            if 0 <= cx + ox < 32 and 0 <= cy + oy < 32:
                r, g, b, a = img.getpixel((cx + ox, cy + oy))
                if a == 0:
                    put(img, cx + ox, cy + oy, wht[0])
    else:
        # 2x2 small barnacle bud
        put(img, cx, cy, wht[6])
        put(img, cx + 1, cy, wht[3])
        put(img, cx, cy + 1, wht[3])
        put(img, cx + 1, cy + 1, stn[1])


def make_barnacled_strongbox() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    asp = PAL["asphalt"]
    mid = PAL["midori"]
    yel = PAL["yellow"]
    wht = PAL["white"]
    moss = PAL["moss"]

    # 1. Opaque contact shadow beneath squat strongbox (shifted slightly right for top-left light)
    draw.rectangle([4, 27, 28, 29], fill=ink[0])
    draw.rectangle([3, 28, 29, 29], fill=asp[1])
    draw.rectangle([5, 28, 28, 28], fill=ink[0])
    put(img, 3, 27, asp[1])
    put(img, 29, 27, asp[1])
    for x in range(6, 28):
        put(img, x, 30, asp[1])

    # 2. Shut Sloping Lid (y=6..14, ~41% of chest height, tapering wider toward front lip)
    # Row-by-row horizontal bounds showing the forward-sloping lid geometry
    lid_spans = {
        6: (6, 24),   # back hinge outline
        7: (5, 25),   # narrow rear flat crown
        8: (5, 25),   # crown break ridge
        9: (5, 25),   # upper slope
        10: (4, 26),  # mid-upper slope
        11: (4, 26),  # mid-lower slope
        12: (3, 27),  # lower slope flare
        13: (3, 27),  # lid front bevel ridge
        14: (3, 27),  # vertical shut lid lip above seam
    }

    for y, (lx, rx) in lid_spans.items():
        for x in range(lx, rx + 1):
            if y == 6 or x == lx or x == rx:
                put(img, x, y, mid[0])
                continue

            # Left-to-right top-left lighting factor
            t_lr = (x - lx) / max(1, rx - lx)
            is_strap = (x <= lx + 2) or (x >= rx - 2)

            if y == 7:
                base_idx = 5 if t_lr < 0.55 else 4
            elif y == 8:
                # Bright ridge catching top-left light where flat top meets forward slope
                base_idx = 6 if t_lr < 0.52 else (5 if t_lr < 0.80 else 4)
            elif y in (9, 10, 11, 12):
                # Forward-sloping lid plane
                if t_lr < 0.28:
                    base_idx = 5 if y <= 10 else 4
                elif t_lr < 0.65:
                    base_idx = 4 if y <= 11 else 3
                else:
                    base_idx = 3 if y <= 10 else 2
            elif y == 13:
                # Crisp front lip bevel highlight
                base_idx = 5 if t_lr < 0.45 else (4 if t_lr < 0.75 else 3)
            else:
                # y == 14: vertical lid overhang rim
                base_idx = 3 if t_lr < 0.45 else (2 if t_lr < 0.78 else 1)

            if is_strap and y not in (8, 13):
                base_idx = min(6, base_idx + 1) if x == lx + 1 else max(1, base_idx - 1)

            put(img, x, y, mid[base_idx])

    # Rear iron hinge knuckles on back of lid
    for hx in (8, 9, 20, 21):
        put(img, hx, 6, mid[0])
        put(img, hx, 7, mid[3] if hx > 15 else mid[4])

    # Lid strap rivets
    for rx, ry in [(5, 10), (5, 12), (25, 10), (25, 12)]:
        put(img, rx, ry, mid[6] if rx < 15 else mid[4])

    # Shut lid seam at y=15
    for x in range(3, 28):
        put(img, x, 15, mid[0])

    # 3. Squat Green Iron Front Face (y=16..27, x=3..27)
    for y in range(16, 28):
        for x in range(3, 28):
            if y == 27 or x == 3 or x == 27:
                put(img, x, y, mid[0])
                continue

            # Heavy base plinth molding (y=25..26)
            if y == 25:
                col = mid[4] if x < 13 else (mid[3] if x < 21 else mid[2])
                put(img, x, y, col)
                continue
            if y == 26:
                col = mid[2] if x < 15 else mid[1]
                put(img, x, y, col)
                continue

            # Thick corner iron posts (x=4..6 and x=24..26)
            if x <= 6:
                col = mid[4] if x == 4 else mid[3]
                if y == 16:
                    col = mid[1]
                put(img, x, y, col)
                continue
            if x >= 24:
                col = mid[2] if x == 24 else mid[1]
                put(img, x, y, col)
                continue

            # Recessed front iron panel (x=7..23, y=16..24)
            if x == 7 or y == 16:
                put(img, x, y, mid[1])  # inset top-left shadow
            elif x == 23:
                put(img, x, y, mid[2])
            elif y == 24:
                put(img, x, y, mid[3] if x < 16 else mid[2])  # bottom inner catchlight
            else:
                # Weathered green iron gradient across front face
                if x < 11 and y < 21:
                    put(img, x, y, mid[3])
                elif x < 17 and (x + y) % 2 == 0 and y < 22:
                    put(img, x, y, mid[3])
                elif x > 19 or y > 22:
                    put(img, x, y, mid[1] if (x > 20 and y > 20) else mid[2])
                else:
                    put(img, x, y, mid[2])

    # Heavy iron rivets on left corner post & front panel
    for rx, ry in [(5, 18), (5, 21), (5, 24), (8, 18), (8, 23)]:
        put(img, rx, ry, mid[5])
        put(img, rx, ry + 1, mid[1])

    # 4. Broad Brass Hasp (x=12..18, crossing from sloping lid y=10 down to front face y=22)
    # Drop shadow cast by broad hasp onto green iron
    for y in range(16, 23):
        put(img, 19, y, mid[0])
    for x in range(13, 19):
        put(img, x, 23, mid[0])

    # Upper brass anchor plate on sloping lid (y=10..13, x=12..18)
    for y in range(10, 14):
        for x in range(12, 19):
            if y == 10 or x == 12 or x == 18:
                put(img, x, y, yel[0])
            elif y == 13:
                put(img, x, y, yel[5] if x < 16 else yel[4])  # bright bend over lid lip
            else:
                put(img, x, y, yel[4] if x <= 15 else yel[3])
    put(img, 13, 11, yel[5])
    put(img, 17, 11, yel[2])

    # Lid seam fold of brass hasp (y=14..15)
    for x in range(12, 19):
        if x in (12, 18):
            put(img, x, 14, yel[0])
            put(img, x, 15, yel[0])
        else:
            put(img, x, 14, yel[3] if x < 16 else yel[2])
            put(img, x, 15, yel[1])

    # Broad hanging brass clasp plate on front face (y=16..22)
    for y in range(16, 23):
        lx, rx = (13, 17) if y == 22 else (12, 18)
        for x in range(lx, rx + 1):
            if y == 22 or x == lx or x == rx:
                put(img, x, y, yel[0])
            elif x == 13:
                put(img, x, y, yel[4] if y < 20 else yel[3])
            elif x == 17:
                put(img, x, y, yel[1])
            elif y == 16:
                put(img, x, y, yel[4] if x < 16 else yel[3])
            else:
                put(img, x, y, yel[3] if x <= 15 else yel[2])

    # Raised central lock staple & keyhole on broad brass hasp
    put(img, 14, 17, yel[5])
    put(img, 15, 17, yel[4])
    put(img, 15, 18, yel[0])  # keyhole top
    put(img, 15, 19, yel[0])  # keyhole slot
    put(img, 14, 18, yel[4])
    put(img, 16, 18, yel[1])
    put(img, 16, 19, yel[1])

    # 5. Crust of white barnacles climbing the front-right corner (x=18..29, y=12..28)
    # Sea-moss damp biofilm fringe where barnacle crust grips the green iron
    moss_pixels = [
        (18, 26, 0), (19, 25, 1), (19, 26, 2), (20, 24, 1), (20, 23, 0),
        (21, 21, 1), (21, 19, 0), (22, 17, 1), (22, 15, 0), (23, 13, 1),
    ]
    for mx, my, mi in moss_pixels:
        put(img, mx, my, moss[mi])

    # Calcareous white basal crust spreading up the front-right corner & onto lid lip
    crust_blobs = [
        (24.5, 25.5, 5.2, 2.8),  # bottom corner foot spread
        (25.5, 21.0, 4.0, 3.8),  # mid corner column
        (25.8, 16.5, 3.4, 3.2),  # upper corner crossing shut lid seam
        (25.2, 13.8, 2.5, 1.9),  # creeping onto right edge of sloping lid
    ]
    crust_mask = set()
    for y in range(11, 29):
        for x in range(19, 30):
            for bcx, bcy, brx, bry in crust_blobs:
                if ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2 <= 1.0:
                    crust_mask.add((x, y))
                    break

    for x, y in crust_mask:
        is_c_edge = any((x + dx, y + dy) not in crust_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_c_edge:
            put(img, x, y, wht[0])
        else:
            put(img, x, y, wht[4] if (x + y) % 2 == 0 else wht[2])

    # Overlapping volcano-cone white barnacles of varied sizes climbing the corner
    stamp_barnacle(img, 25, 24, 4)  # large barnacle on lower corner
    stamp_barnacle(img, 26, 19, 4)  # large barnacle jutting off mid-right corner
    stamp_barnacle(img, 22, 26, 3)  # medium barnacle spreading left along base
    stamp_barnacle(img, 23, 21, 3)  # medium barnacle on front-right pillar
    stamp_barnacle(img, 25, 15, 3)  # medium barnacle crusted across lid seam
    stamp_barnacle(img, 24, 13, 2)  # small barnacle bud climbing sloping lid
    stamp_barnacle(img, 27, 26, 2)  # small barnacle bud at outer corner base
    stamp_barnacle(img, 20, 26, 2)  # small pioneer bud on bottom front rail

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-pineapple-provision-sling": make_pineapple_provision_sling(),
        "fa-shipboard-fiddle-case": make_shipboard_fiddle_case(),
        "fa-barnacled-strongbox": make_barnacled_strongbox(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()