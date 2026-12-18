import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def put_px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def ellipse_dist(x: float, y: float, cx: float, cy: float, rx: float, ry: float, deg: float = 0.0) -> float:
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    ux = dx * ca + dy * sa
    uy = -dx * sa + dy * ca
    return math.hypot(ux / rx, uy / ry)


def quad_bezier_dist(
    px: float,
    py: float,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 36,
) -> tuple[float, float]:
    best_d = 1e9
    best_t = 0.0
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        d = math.hypot(px - bx, py - by)
        if d < best_d:
            best_d = d
            best_t = t
    return best_d, best_t


def draw_dune_sand_buried_drum() -> Image.Image:
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]

    # 1. Background part of the dune sand mound around the drum
    def sand_outer_bounds(x: int) -> tuple[int, int]:
        # Organic 3/4 dune drift footprint x=2..29
        if x < 2 or x > 29:
            return (32, -1)
        nx = (x - 15.5) / 14.2
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        # Back edge rises toward right where drum sits deeper in the drift
        y_top_bg = int(round(22.5 - 3.0 * nx - 4.2 * arc))
        y_bot = int(round(24.0 + 5.2 * arc + 0.6 * math.sin(x * 0.45)))
        return (y_top_bg, min(29, y_bot))

    for x in range(2, 30):
        yt, yb = sand_outer_bounds(x)
        for y in range(yt, yb + 1):
            if y == yb:
                col = soil[0] if x >= 8 else cedar[0]
            elif y == yb - 1 and 7 <= x <= 26:
                col = soil[1] if x >= 15 else cedar[1]
            elif x == 2 or x == 29 or y == yt:
                col = cedar[0]
            else:
                lit = (16 - x) * 0.05 + (23 - y) * 0.14
                if lit > 0.55:
                    col = cedar[5]
                elif lit > 0.15:
                    col = cedar[4]
                elif lit > -0.25:
                    col = cedar[3]
                else:
                    col = cedar[2]
            put_px(img, x, y, col)

    # 2. Squat red procession drum cylinder (tilted forward-left to back-right)
    fx, fy = 10.5, 17.5
    bx, by = 20.5, 10.3
    rx0, ry0 = 6.2, 6.8
    tilt = -14.0

    ax_dx, ax_dy = bx - fx, by - fy
    ax_len = math.hypot(ax_dx, ax_dy)
    ux_ax, uy_ax = ax_dx / ax_len, ax_dy / ax_len
    # Top-left perpendicular normal in screen space
    px_n, py_n = uy_ax, -ux_ax  # (-0.58, -0.81) -> points top-left

    drum_mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    samples = 44
    for y in range(2, 27):
        for x in range(3, 29):
            best_d = 1e9
            best_t = 0.0
            for i in range(samples + 1):
                t = i / samples
                cx = fx + ax_dx * t
                cy = fy + ax_dy * t
                bulge = 1.0 + 0.09 * math.sin(math.pi * t)
                hoop_boost = 0.04 if (t < 0.10 or t > 0.87) else 0.0
                scale = (1.0 - 0.04 * t) * bulge + hoop_boost
                d = ellipse_dist(x, y, cx, cy, rx0 * scale, ry0 * scale, tilt)
                if d < best_d:
                    best_d = d
                    best_t = t
            if best_d <= 1.0:
                cx_t = fx + ax_dx * best_t
                cy_t = fy + ax_dy * best_t
                # Signed cylinder coordinate u (-1 at top-left ridge, +1 at bottom-right belly)
                u = ((x - cx_t) * px_n + (y - cy_t) * py_n) / (-6.6)
                u = max(-1.0, min(1.0, u))
                drum_mask[(x, y)] = (best_t, u, best_d)

    # Draw exposed red shell & back hoop
    for (x, y), (t, u, _d) in drum_mask.items():
        # Check if pixel is on the outer boundary of the drum
        is_edge = any((x + dx, y + dy) not in drum_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, red[0])
            continue

        is_back_hoop = t >= 0.86
        if is_back_hoop:
            if t >= 0.96:
                col = red[0]
            elif u < -0.25:
                col = red[5] if u > -0.65 else red[4]
            elif u < 0.25:
                col = red[3]
            else:
                col = red[2] if u < 0.62 else red[1]
        else:
            # Main lacquered red shell with top-left specular band
            if -0.60 <= u <= -0.42 and 0.16 <= t <= 0.80:
                col = red[5]
            elif -0.78 <= u <= -0.24:
                col = red[4]
            elif u < -0.78:
                col = red[3]
            elif u <= 0.18:
                col = red[3] if (x + y) % 5 != 0 else red[2]
            elif u <= 0.58:
                col = red[2]
            else:
                col = red[1]
        put_px(img, x, y, col)

    # 3. Two broad saffron cords crossing the exposed shell
    def is_shell_interior(x: int, y: int) -> bool:
        if (x, y) not in drum_mask:
            return False
        d_front = ellipse_dist(x, y, fx, fy, rx0 * 1.03, ry0 * 1.03, tilt)
        if d_front <= 0.96:
            return False
        # Keep 1px outer drum outline intact
        return all((x + dx, y + dy) in drum_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))

    # Cord B (underneath): front-right hoop to back-top-left hoop
    cb0, cb1, cb2 = (15.5, 15.6), (17.5, 10.2), (17.2, 5.0)
    # Cord A (on top): front-top-left hoop to back-right hoop
    ca0, ca1, ca2 = (8.6, 11.7), (16.6, 9.3), (24.6, 12.2)

    def paint_cord(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], seed_off: int) -> None:
        for (x, y), (_t, u, _d) in drum_mask.items():
            if not is_shell_interior(x, y):
                continue
            dist, ct = quad_bezier_dist(x, y, p0, p1, p2)
            if dist <= 1.68:
                if dist > 1.05:
                    col = yellow[0] if u >= -0.2 else orange[1]
                else:
                    braid = ((int(round(ct * 12)) + seed_off) % 2) == 0
                    if u < -0.28:
                        col = yellow[5] if braid else yellow[4]
                    elif u < 0.18:
                        col = yellow[4] if braid else yellow[3]
                    elif u < 0.52:
                        col = orange[4] if braid else yellow[2]
                    else:
                        col = yellow[2] if braid else yellow[1]
                put_px(img, x, y, col)

    paint_cord(cb0, cb1, cb2, 0)
    paint_cord(ca0, ca1, ca2, 1)

    # 4. Front red hoop and tilted cream hide facing forward
    for y in range(9, 26):
        for x in range(3, 19):
            d_f = ellipse_dist(x, y, fx, fy, rx0 * 1.04, ry0 * 1.04, tilt)
            if d_f <= 1.02:
                # Local normal on front face
                lx = (x - fx) / rx0
                ly = (y - fy) / ry0
                if d_f >= 0.74:
                    # Raised red front hoop
                    is_outer = ellipse_dist(x, y, fx, fy, rx0 * 1.04, ry0 * 1.04, tilt) > 0.89 and (
                        any((x + dx, y + dy) not in drum_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                        or (lx > 0.25 and d_f > 0.90)
                    )
                    if is_outer:
                        col = red[0]
                    elif lx + ly < -0.45:
                        col = red[5] if d_f < 0.88 else red[4]
                    elif lx + ly < 0.25:
                        col = red[3]
                    else:
                        col = red[2] if lx + ly < 0.75 else red[1]
                    put_px(img, x, y, col)
                else:
                    # Stretched cream hide
                    if d_f >= 0.65:
                        # Subtle recessed crease inside hoop
                        col = cream[1] if (lx + ly < -0.1) else cream[2]
                    else:
                        light_val = -(lx * 0.65 + ly * 0.65)
                        center_patina = math.hypot(lx + 0.05, ly - 0.05) < 0.24
                        if center_patina:
                            col = cream[4] if (x + y) % 2 == 0 else cream[3]
                        elif light_val > 0.34:
                            col = cream[6]
                        elif light_val > 0.08:
                            col = cream[5]
                        elif light_val > -0.22:
                            col = cream[4]
                        else:
                            col = cream[3]
                    put_px(img, x, y, col)

    # Saffron cord anchor knots wrapping onto the front & back hoops
    knots = [
        (8, 12, yellow[4]), (9, 12, yellow[5]), (8, 13, yellow[2]),
        (15, 15, yellow[4]), (16, 15, yellow[3]), (15, 16, yellow[1]),
        (17, 5, yellow[5]), (18, 5, yellow[3]),
        (24, 12, yellow[3]), (25, 12, yellow[2]),
    ]
    for kx, ky, kcol in knots:
        if (kx, ky) in drum_mask:
            put_px(img, kx, ky, kcol)

    # 5. Foreground dune sand drift burying the lower half of the drum
    def fg_sand_crest(x: int) -> int:
        if x < 3 or x > 28:
            return 32
        if x <= 14:
            # Sweeps across lower portion of front cream hide
            return int(round(21.2 - 0.35 * math.sin((x - 4) * 0.45)))
        elif x <= 25:
            # Climbs diagonally up-right along the side of the buried red shell
            t_s = (x - 14) / 11.0
            return int(round(21.0 - 5.6 * t_s))
        else:
            return int(round(15.6 + (x - 25) * 1.4))

    for x in range(3, 29):
        yc = fg_sand_crest(x)
        _yt_bg, yb = sand_outer_bounds(x)
        if yc > yb:
            continue
        # 1px ambient occlusion crease on the drum right where it sinks into sand
        if (x, yc - 1) in drum_mask:
            d_f_check = ellipse_dist(x, yc - 1, fx, fy, rx0 * 1.04, ry0 * 1.04, tilt)
            occ_col = cream[1] if d_f_check < 0.74 else red[0]
            put_px(img, x, yc - 1, occ_col)

        for y in range(yc, yb + 1):
            if y == yb:
                col = soil[0] if 6 <= x <= 26 else cedar[0]
            elif y == yb - 1 and 8 <= x <= 25:
                col = soil[1] if x >= 16 else cedar[1]
            elif x == 3 and y == yc:
                col = cedar[0]
            elif x == 28 and y >= yc:
                col = cedar[0] if y == yc or x == 28 and y == yb else cedar[2]
            elif y == yc:
                # Sunlit sand lip pushed up against the buried drum
                if x <= 13:
                    col = cream[5] if x % 3 != 0 else cedar[6]
                elif x <= 21:
                    col = cedar[6] if x % 2 == 0 else cedar[5]
                else:
                    col = cedar[4]
            else:
                depth = y - yc
                ripple = math.sin(x * 0.42 + y * 0.85)
                shade = (15 - x) * 0.045 - depth * 0.16 + ripple * 0.16
                if shade > 0.22:
                    col = cedar[6] if rng.random() < 0.35 else cedar[5]
                elif shade > -0.15:
                    col = cedar[5] if ripple > 0 else cedar[4]
                elif shade > -0.55:
                    col = cedar[3]
                else:
                    col = cedar[2]
            put_px(img, x, y, col)

    # Ensure outer sand silhouette pixels touching transparency use dark sand outline
    snap = img.load()
    to_outline = []
    for y in range(15, 31):
        for x in range(1, 31):
            r, g, b, a = snap[x, y]
            if a == 255 and (x, y) not in drum_mask:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < 32 and 0 <= ny < 32) or snap[nx, ny][3] == 0:
                        if (r, g, b) not in (soil[0], cedar[0]):
                            to_outline.append((x, y, soil[0] if y >= 28 else cedar[0]))
                        break
    for x, y, col in to_outline:
        put_px(img, x, y, col)

    _ = draw
    return img


def draw_oasis_couscous_steamer() -> Image.Image:
    rng = random.Random(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    orange = PAL["orange"]
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    soil = PAL["soil"]
    cha = PAL["cha"]

    # 1. Soft opaque contact shadow beneath copper pot
    for y in range(27, 31):
        for x in range(8, 25):
            d = ellipse_dist(x, y, 16.0, 28.5, 7.6, 1.8)
            if d <= 1.0:
                put_px(img, x, y, cha[0] if d < 0.65 else soil[0])

    # 2. Two large loop handles breaking the left and right outline (x=1..6 and x=25..30)
    # Left handle: outer x=1, shiny core x=2, inner rim x=3, transparent loop hole at x=4..5, y=19..21
    left_handle = {
        # (x, y): shade_idx in orange
        (4, 16): 0, (5, 16): 0, (6, 16): 0,
        (2, 17): 0, (3, 17): 0, (4, 17): 4, (5, 17): 4, (6, 17): 3,
        (1, 18): 0, (2, 18): 5, (3, 18): 4, (4, 18): 0, (5, 18): 0, (6, 18): 1,
        (1, 19): 0, (2, 19): 5, (3, 19): 1,
        (1, 20): 0, (2, 20): 4, (3, 20): 0,
        (1, 21): 0, (2, 21): 3, (3, 21): 1,
        (1, 22): 0, (2, 22): 3, (3, 22): 2, (4, 22): 0, (5, 22): 0, (6, 22): 1,
        (2, 23): 0, (3, 23): 0, (4, 23): 2, (5, 23): 2, (6, 23): 2,
        (4, 24): 0, (5, 24): 0, (6, 24): 0,
    }
    for (hx, hy), idx in left_handle.items():
        put_px(img, hx, hy, orange[idx])

    # Right handle (symmetrical mirror at 31 - x, shaded for top-left light)
    right_shade_map = {5: 3, 4: 3, 3: 2, 2: 1, 1: 1, 0: 0}
    for (hx, hy), idx in left_handle.items():
        rx = 31 - hx
        r_idx = right_shade_map[idx]
        if hy == 17 and idx in (3, 4):
            r_idx = 3  # top bar catchlight
        put_px(img, rx, hy, orange[r_idx])

    # 3. Bulbous hammered copper pot (y=15..28, widest x=6..25)
    pot_spans = {
        15: (8, 23),
        16: (7, 24),   # Rolled copper collar rim
        17: (8, 23),   # Neck crease under collar
        18: (7, 24),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (7, 24),
        25: (7, 24),
        26: (8, 23),
        27: (10, 21),
        28: (11, 20),
    }

    for y, (xl, xr) in pot_spans.items():
        half_w = max(1.0, (xr - xl) / 2.0)
        cx = (xl + xr) / 2.0
        for x in range(xl, xr + 1):
            nx = (x - cx) / half_w
            is_border = (x == xl or x == xr or y == 28 or y == 15)
            # Weld points where handles join pot body cleanly
            if x == xl and y in (17, 23):
                put_px(img, x, y, orange[3 if y == 17 else 2])
                continue
            if x == xr and y in (17, 23):
                put_px(img, x, y, orange[2 if y == 17 else 1])
                continue

            if is_border:
                put_px(img, x, y, orange[0])
                continue

            if y == 16:
                # Rolled copper neck collar
                if nx < -0.35:
                    col = orange[5]
                elif nx < 0.15:
                    col = orange[4]
                elif nx < 0.55:
                    col = orange[3]
                else:
                    col = orange[2]
            elif y == 17:
                # Recessed shadow under neck collar
                col = orange[1] if nx < 0.45 else orange[0]
            else:
                # Bulbous hammered copper shading with specular gleam & right bounce light
                spec_d = math.hypot((x - 10.5) / 2.4, (y - 20.5) / 2.1)
                dimple = ((x * 3 + y * 5) % 7) == 0
                if spec_d < 0.85:
                    col = orange[5]
                elif spec_d < 1.65:
                    col = orange[4] if not dimple else orange[5]
                elif nx > 0.74 and 19 <= y <= 25:
                    # Classic metallic reflected rim bounce light just inside right outline
                    col = orange[2]
                elif nx > 0.36 or y >= 26 and nx > -0.1:
                    col = orange[1]
                elif nx < 0.02 and y <= 25:
                    col = orange[4] if (y <= 21 and not dimple) else orange[3]
                else:
                    col = orange[2] if (nx > 0.18 or dimple) else orange[3]
            put_px(img, x, y, col)

    # Curved 3D shadow line of copper collar front arc around nested basket base
    for x in range(8, 24):
        nx = (x - 15.5) / 8.0
        y_collar_front = int(round(15.6 + 1.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        put_px(img, x, y_collar_front, orange[4] if nx < -0.2 else (orange[3] if nx < 0.35 else orange[2]))
        put_px(img, x, y_collar_front + 1, orange[1] if nx < 0.35 else orange[0])

    # 4. Wide open woven steaming basket (back rim + tapered woven body)
    rim_cx, rim_cy = 15.5, 9.2
    rim_rx, rim_ry = 10.5, 4.7

    # Woven tapered basket walls nesting down into the copper collar (y=9..16)
    for y in range(9, 17):
        t = (y - 9.0) / 7.0
        cur_rx = 10.3 - 2.9 * t
        xl = int(math.ceil(rim_cx - cur_rx))
        xr = int(math.floor(rim_cx + cur_rx))
        for x in range(xl, xr + 1):
            nx = (x - rim_cx) / max(1.0, cur_rx)
            y_bottom_curve = 14.8 + 1.7 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > y_bottom_curve + 0.4:
                continue
            if x == xl or x == xr:
                put_px(img, x, y, straw[0])
                continue
            if abs(y - y_bottom_curve) <= 0.55:
                put_px(img, x, y, cedar[1] if nx >= 0 else straw[1])
                continue

            # Plaited reed basket weave texture
            weave = ((x + (y // 2)) % 2) == 0
            if nx < -0.38:
                col = straw[5] if weave else straw[4]
            elif nx < 0.12:
                col = straw[4] if weave else straw[3]
            elif nx < 0.52:
                col = straw[3] if weave else straw[2]
            else:
                col = straw[2] if weave else straw[1]
            put_px(img, x, y, col)

    # Back half of the wide open basket rim (drawn before couscous mound)
    for y in range(4, 11):
        for x in range(5, 27):
            d = ellipse_dist(x, y, rim_cx, rim_cy, rim_rx, rim_ry)
            if 0.74 <= d <= 1.02 and y <= 9:
                is_outer = ellipse_dist(x, y, rim_cx, rim_cy, rim_rx, rim_ry) > 0.89 and (
                    ellipse_dist(x, y - 1, rim_cx, rim_cy, rim_rx, rim_ry) > 1.02
                    or ellipse_dist(x - 1, y, rim_cx, rim_cy, rim_rx, rim_ry) > 1.02
                    or ellipse_dist(x + 1, y, rim_cx, rim_cy, rim_rx, rim_ry) > 1.02
                )
                if is_outer:
                    col = straw[0]
                else:
                    nx = (x - rim_cx) / rim_rx
                    twist = ((x + y) % 2) == 0
                    if nx < -0.2:
                        col = straw[5] if twist else straw[4]
                    elif nx < 0.35:
                        col = straw[4] if twist else straw[3]
                    else:
                        col = straw[3] if twist else straw[2]
                put_px(img, x, y, col)

    # 5. Pale mound of fluffy couscous heaped on top (crowning slightly at y=3..12)
    couscous_pixels: set[tuple[int, int]] = set()
    for y in range(3, 13):
        for x in range(7, 25):
            # Mound base sits inside inner rim ellipse, domed upward by 2.2px at center
            nx = (x - 15.5) / 8.7
            if abs(nx) > 1.0:
                continue
            x_span = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top_dome = 8.4 - 5.1 * (x_span ** 1.15)
            y_bot_dome = 9.3 + 3.4 * x_span
            if y_top_dome <= y <= y_bot_dome:
                couscous_pixels.add((x, y))

    for (x, y) in couscous_pixels:
        # Exposed top sky edge of couscous dome gets dark cream outline
        above_sky = (x, y - 1) not in couscous_pixels and img.getpixel((x, y - 1))[3] == 0
        side_sky = (
            ((x - 1, y) not in couscous_pixels and img.getpixel((x - 1, y))[3] == 0)
            or ((x + 1, y) not in couscous_pixels and img.getpixel((x + 1, y))[3] == 0)
        )
        if above_sky or side_sky:
            put_px(img, x, y, cream[0] if x >= 15 else cream[1])
            continue

        # Granular semolina lighting from top-left
        lx = (x - 13.0) / 8.5
        ly = (y - 6.0) / 5.5
        d_lit = math.hypot(lx, ly)
        grain = rng.random()
        if d_lit < 0.45:
            col = white[6] if grain < 0.45 else cream[6]
        elif d_lit < 0.85:
            col = cream[6] if grain < 0.5 else cream[5]
        elif d_lit < 1.25:
            col = cream[5] if grain < 0.55 else cream[4]
        else:
            col = cream[4] if grain < 0.35 else (cream[3] if x < 21 else cream[2])
        put_px(img, x, y, col)

    # 6. Front braided rim of the wide open steaming basket wrapping in front of couscous
    for y in range(9, 15):
        for x in range(5, 27):
            d = ellipse_dist(x, y, rim_cx, rim_cy, rim_rx, rim_ry)
            if 0.76 <= d <= 1.03 and y >= 9:
                nx = (x - rim_cx) / rim_rx
                if d >= 0.92:
                    # Lower lip crease of the rolled basket rim
                    is_outer_side = x in (5, 26) or img.getpixel((x, y + 1))[3] == 0
                    col = straw[0] if is_outer_side else (straw[1] if nx > 0.1 else straw[2])
                elif d <= 0.81:
                    # Inner edge hugging the pale couscous mound
                    col = straw[2] if nx > 0.2 else straw[3]
                else:
                    twist = ((x + y) % 2) == 0
                    if nx < -0.25:
                        col = straw[5] if twist else straw[4]
                    elif nx < 0.28:
                        col = straw[4] if twist else straw[3]
                    else:
                        col = straw[3] if twist else straw[2]
                put_px(img, x, y, col)

    return img


def draw_desert_honeycomb_stool() -> Image.Image:
    rng = random.Random(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cream = PAL["cream"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]

    # Strict 3/4 flat-front hexagonal geometry (x=3..28):
    # Flat front & back span x=7..24 (18px), angled side facets span x=3..6 and x=25..28 (4px each)
    def dx_side(x: int) -> int:
        return max(0, 7 - x, x - 24)

    # 1. Soft opaque ground contact shadow under hexagonal base
    for x in range(4, 29):
        dxs = dx_side(min(28, max(3, x - 1)))
        yb = 28 - dxs
        put_px(img, x, yb + 1, soil[0])
        if 8 <= x <= 25:
            put_px(img, x, yb + 2, cedar[0] if x >= 15 else soil[0])

    # 2. Squat hexagonal sandstone stool body (y_seat_bot + 1 .. y_stool_bot)
    for x in range(3, 29):
        dxs = dx_side(x)
        y_top = 15 - dxs
        y_bot = 28 - dxs
        for y in range(y_top, y_bot + 1):
            # Outer side & bottom dark sandstone outlines
            if x in (3, 28) or y == y_bot:
                put_px(img, x, y, cream[0])
                continue

            if x < 7:
                # Left angled hexagonal facet (facing top-left light)
                if y == y_top:
                    col = cream[2]
                elif y < y_top + 6:
                    col = cream[5] if (x + y) % 5 != 0 else cream[4]
                else:
                    col = cream[4] if (x * 3 + y) % 6 != 0 else cream[3]
            elif x == 7:
                # Crisp vertical corner ridge between left facet and front face
                col = cream[2] if y == y_top else cream[5]
            elif x <= 23:
                # Wide flat front sandstone face
                if y == y_top:
                    col = cream[1] if x >= 16 else cream[2]
                else:
                    grain = rng.random()
                    if x <= 13 and y <= 19:
                        col = cream[4] if grain < 0.72 else cream[3]
                    elif x >= 19 and y >= 23:
                        col = cream[2] if grain < 0.65 else cream[3]
                    else:
                        col = cream[3] if grain < 0.8 else (cream[4] if x < 15 else cream[2])
            elif x == 24:
                # Vertical corner ridge between front face and shaded right facet
                col = cream[0] if y == y_top else cream[2]
            else:
                # Right angled hexagonal facet (shaded away from top-left light)
                if y == y_top:
                    col = cream[0]
                elif y < y_top + 5 and x == 25:
                    col = cream[2]
                else:
                    col = cream[1] if (x + y) % 4 != 0 else cream[2]
            put_px(img, x, y, col)

    # 3. One large hexagonal opening cut through the front face (y=17..25, x=9..22)
    # 6 crisp sides: flat top/bottom (x=13..18 at y=17,25) + four 45-deg diagonals meeting at (9,21) & (22,21)
    for y in range(17, 26):
        dy = abs(y - 21)
        xl = 9 + dy
        xr = 22 - dy
        for x in range(xl, xr + 1):
            # 1px dark sandstone outline around all 6 edges of the hexagonal opening
            if y in (17, 25) or x in (xl, xr):
                border_col = cream[1] if (y >= 22 and x == xr) else cream[0]
                put_px(img, x, y, border_col)
                continue

            # 3D carved sandstone wall thickness (left inner tunnel reveal & bottom hexagonal sill)
            if y == 24:
                # Lit flat inner sandstone sill at bottom of opening
                put_px(img, x, y, cream[3] if x <= 16 else cream[2])
                continue
            if x == xl + 1:
                # Left inner diagonal tunnel wall thickness
                put_px(img, x, y, cream[1] if y <= 19 else cream[2])
                continue
            if y == 23 and x in (xl + 2, xr - 1):
                put_px(img, x, y, cream[2])
                continue

            # Clear opening through the hollow stool revealing the desert sand behind!
            if y == 18:
                # Deep interior overhang shadow cast onto the sand behind
                col = cedar[1]
            elif y == 19:
                # Soft edge of stool's interior cast shadow across the sand
                col = cedar[2] if x <= 15 else cedar[3]
            else:
                # Sunlit wind-rippled golden desert sand visible behind the stool
                ripple = math.sin(x * 0.55 + y * 1.15)
                if y == 20:
                    col = cedar[5] if ripple > 0 else cedar[4]
                elif y in (21, 22):
                    if ripple > 0.35:
                        col = yellow[4]
                    elif ripple > -0.25:
                        col = cedar[6]
                    else:
                        col = cedar[5]
                else:
                    col = cedar[6] if (x + y) % 2 == 0 else cedar[5]
            put_px(img, x, y, col)

    # 4. Solid amber seat capping the hexagonal stool (top plane y=4..12 + 2px slab rim y=13..14)
    for x in range(3, 29):
        dxs = dx_side(x)
        y_back = 4 + dxs
        y_front_top = 12 - dxs
        y_seat_bot = 14 - dxs

        for y in range(y_back, y_seat_bot + 1):
            # Outer perimeter & bottom seam outline in darkest amber shade
            if x in (3, 28) or y == y_back or y == y_seat_bot:
                put_px(img, x, y, orange[0])
                continue

            if y > y_front_top:
                # Vertical 3D slab thickness of the solid amber seat
                if x < 7:
                    col = orange[4]
                elif x == 7:
                    col = orange[5]
                elif x <= 23:
                    col = orange[3] if x <= 17 else orange[2]
                else:
                    col = orange[1]
                put_px(img, x, y, col)
                continue

            if y == y_front_top:
                # Crisp front bevel highlight along the upper edge of the amber slab
                if x <= 15:
                    col = orange[5]
                elif x <= 23:
                    col = orange[4]
                else:
                    col = orange[2]
                put_px(img, x, y, col)
                continue

            # Flat top plane of the solid amber seat (y_back < y < y_front_top)
            diag1 = (x * 0.55 + y * 1.0)
            if 10.6 <= diag1 <= 12.6 and 6 <= x <= 17:
                # Primary glossy translucent amber sheen
                col = yellow[5] if (9 <= x <= 12 and 6 <= y <= 7) else orange[5]
            elif 15.2 <= diag1 <= 16.3 and 11 <= x <= 21:
                # Secondary warm honey reflection streak
                col = orange[5] if x <= 15 else orange[4]
            elif x + y * 1.4 < 22.0:
                col = orange[4]
            elif x + y * 1.2 < 28.5:
                col = orange[3]
            else:
                col = orange[2]
            put_px(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dune-sand-buried-drum", (32, 32), draw_dune_sand_buried_drum),
        ("fa-oasis-couscous-steamer", (32, 32), draw_oasis_couscous_steamer),
        ("fa-desert-honeycomb-stool", (32, 32), draw_desert_honeycomb_stool),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()