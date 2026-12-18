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


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def bresenham_points(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def draw_line_px(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]
) -> None:
    for x, y in bresenham_points(x0, y0, x1, y1):
        put_px(img, x, y, col)


def point_in_poly(px_x: float, px_y: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > px_y) != (yj > px_y)) and (
            px_x < (xj - xi) * (px_y - yi) / (yj - yi + 1e-12) + xi
        ):
            inside = not inside
        j = i
    return inside


def dist_point_to_seg(
    px: float, py: float, ax: float, ay: float, bx: float, by: float
) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_clover_flask() -> Image.Image:
    """
    id 'fa-clover-flask': 32x32 px.
    Three rounded lobes form the body of a green glass flask,
    with a broad cork above and a single emerald liquid line across its belly.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    midori = PAL["midori"]
    green = PAL["green"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath the three clover lobes
    for y in range(25, 32):
        for x in range(2, 30):
            s_l = ((x - 9.0) / 5.4) ** 2 + ((y - 27.6) / 1.8) ** 2
            s_r = ((x - 22.0) / 5.4) ** 2 + ((y - 27.6) / 1.8) ** 2
            s_f = ((x - 15.5) / 6.3) ** 2 + ((y - 29.4) / 1.8) ** 2
            s = min(s_l, s_r, s_f)
            if s <= 0.62:
                put_px(img, x, y, ink[0])
            elif s <= 1.0:
                put_px(img, x, y, pavement[0])

    # 2. Three-lobed clover flask body mask + shoulder bridge
    body_mask = set()
    for y in range(10, 30):
        for x in range(2, 30):
            d_l = ((x - 8.8) / 6.0) ** 2 + ((y - 20.4) / 6.7) ** 2
            d_r = ((x - 22.2) / 6.0) ** 2 + ((y - 20.4) / 6.7) ** 2
            d_f = ((x - 15.5) / 5.9) ** 2 + ((y - 22.3) / 6.8) ** 2
            in_shoulder = False
            if 10 <= y <= 17:
                t = (y - 10) / 7.0
                half_w = 4.8 + 4.2 * (t ** 1.35)
                if abs(x - 15.5) <= half_w:
                    in_shoulder = True
            if d_l <= 1.0 or d_r <= 1.0 or d_f <= 1.0 or in_shoulder:
                body_mask.add((x, y))

    # Belly liquid line y-coordinate curving across each of the three 3/4 lobes
    def belly_line_y(x: int) -> int:
        if x <= 10:
            return 20 if 6 <= x <= 9 else 19
        if x <= 20:
            return 21 if 13 <= x <= 18 else 20
        return 20 if 22 <= x <= 25 else 19

    # Render flask body interior and material-matched dark outline
    for (x, y) in sorted(body_mask):
        is_edge = any(
            (x + dx, y + dy) not in body_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        y_liq = belly_line_y(x)

        if is_edge and y >= 11:
            put_px(img, x, y, midori[0] if y < y_liq else green[0])
            continue

        # Lobe local coordinates for 3D spherical/3/4 top-left lighting
        d_f = math.hypot((x - 15.5) / 5.9, (y - 22.3) / 6.8)
        d_l = math.hypot((x - 8.8) / 6.0, (y - 20.4) / 6.7)
        d_r = math.hypot((x - 22.2) / 6.0, (y - 20.4) / 6.7)

        if d_f <= 1.0 and y >= 15:
            lx = (x - 15.5) / 5.9
            ly = (y - 22.3) / 6.8
        elif x < 15.5:
            lx = (x - 8.8) / 6.0
            ly = (y - 20.4) / 6.7
        else:
            lx = (x - 22.2) / 6.0
            ly = (y - 20.4) / 6.7

        # Light vector from top-left (-0.65, -0.75)
        light = -0.62 * lx - 0.78 * ly

        # Overlap crease between front-center lobe and left/right lobes
        is_crease = (
            y >= 15
            and 0.82 <= d_f <= 1.0
            and (d_l <= 0.98 or d_r <= 0.98)
            and abs(x - 15.5) >= 3.3
        )

        if y == y_liq:
            # Single bright emerald liquid meniscus line across the belly
            if is_crease:
                put_px(img, x, y, green[3])
            elif x <= 17:
                put_px(img, x, y, green[5])
            elif x <= 24:
                put_px(img, x, y, green[4])
            else:
                put_px(img, x, y, green[3])
        elif y < y_liq:
            # Upper 3/4 top shoulders of translucent green glass
            if is_crease:
                put_px(img, x, y, midori[1] if x > 15.5 else midori[2])
            elif light > 0.52:
                put_px(img, x, y, midori[6])
            elif light > 0.22:
                put_px(img, x, y, midori[5])
            elif light > -0.10:
                put_px(img, x, y, midori[4])
            elif light > -0.42:
                put_px(img, x, y, midori[3])
            else:
                put_px(img, x, y, midori[2])
        else:
            # Deep emerald liquid filling the lower rounded clover lobes
            if is_crease:
                put_px(img, x, y, green[0] if x > 15.5 else green[1])
            elif y == y_liq + 1 and x <= 19:
                put_px(img, x, y, green[3])
            elif light > 0.15:
                put_px(img, x, y, green[3])
            elif light > -0.25:
                put_px(img, x, y, green[2])
            else:
                # Subtle internal emerald bounce light on lower-left belly
                if lx < -0.15 and 0.55 < math.hypot(lx, ly) < 0.85:
                    put_px(img, x, y, green[3])
                else:
                    put_px(img, x, y, green[1])

    # Specular 3/4 top-dome glass highlights on each of the three lobes
    for hx, hy, c in (
        (6, 15, midori[7]),
        (5, 16, midori[7]),
        (7, 15, midori[6]),
        (6, 16, midori[6]),
        (13, 16, midori[7]),
        (13, 17, midori[7]),
        (14, 16, midori[6]),
        (21, 15, midori[7]),
        (22, 15, midori[6]),
        # Liquid gloss dots below meniscus
        (6, 22, green[4]),
        (13, 23, green[4]),
    ):
        if (hx, hy) in body_mask:
            put_px(img, hx, hy, c)

    # 3. Wide flared green-glass neck rim/collar (y = 7..12, x = 7..24)
    rim_mask = set()
    for y in range(7, 13):
        for x in range(7, 25):
            d_top = ((x - 15.5) / 8.2) ** 2 + ((y - 9.4) / 2.5) ** 2
            d_bot = ((x - 15.5) / 7.6) ** 2 + ((y - 10.6) / 2.3) ** 2
            if d_top <= 1.0 or d_bot <= 1.0:
                rim_mask.add((x, y))

    # Cast collar shadow onto upper neck
    for x in range(10, 22):
        if (x, 13) in body_mask:
            put_px(img, x, 13, midori[1] if x >= 15 else midori[2])

    for (x, y) in sorted(rim_mask):
        is_edge = any(
            (x + dx, y + dy) not in rim_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, midori[0])
        else:
            d_top = ((x - 15.5) / 7.4) ** 2 + ((y - 9.2) / 1.9) ** 2
            if d_top <= 1.0:
                put_px(img, x, y, midori[6] if x < 15.5 else midori[4])
            else:
                if x < 12:
                    put_px(img, x, y, midori[5])
                elif x < 17:
                    put_px(img, x, y, midori[4])
                elif x < 21:
                    put_px(img, x, y, midori[2])
                else:
                    put_px(img, x, y, midori[1])

    # 4. Broad cork plugged into the flask mouth (x = 9..22, y = 2..10)
    cork_mask = set()
    for y in range(2, 11):
        for x in range(9, 23):
            d_top = ((x - 15.5) / 6.6) ** 2 + ((y - 4.2) / 2.3) ** 2
            in_cyl = False
            if 4 <= y <= 10:
                t = (y - 4) / 6.0
                hw = 6.4 - 0.8 * t
                nx = (x - 15.5) / hw
                if abs(nx) <= 1.0:
                    y_bot = 8.4 + 1.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
                    if y <= y_bot:
                        in_cyl = True
            if d_top <= 1.0 or in_cyl:
                cork_mask.add((x, y))

    for (x, y) in sorted(cork_mask):
        is_edge = any(
            (x + dx, y + dy) not in cork_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, cedar[0])
            continue

        d_top = ((x - 15.5) / 5.8) ** 2 + ((y - 4.1) / 1.65) ** 2
        if d_top <= 1.0:
            # Clearly visible 3/4 top plane of the broad cork
            if x + y <= 18:
                put_px(img, x, y, cedar[6])
            elif x <= 18:
                put_px(img, x, y, cedar[5])
            else:
                put_px(img, x, y, cedar[4])
        else:
            # Cylindrical front face of cork
            if y == 6 and 11 <= x <= 19:
                # Front bevel edge between cork top plane and side
                put_px(img, x, y, cedar[6] if x <= 14 else cedar[4])
            elif x <= 10:
                put_px(img, x, y, cedar[3])
            elif x <= 13:
                put_px(img, x, y, cedar[5])
            elif x <= 16:
                put_px(img, x, y, cedar[4])
            elif x <= 19:
                put_px(img, x, y, cedar[3])
            else:
                put_px(img, x, y, cedar[2])

    # Cork pores / grain details
    for cx_p, cy_p, col in (
        (13, 4, cedar[3]),
        (17, 3, cedar[3]),
        (18, 5, cedar[2]),
        (12, 8, cedar[3]),
        (16, 8, cedar[2]),
        (19, 7, cedar[1]),
    ):
        if (cx_p, cy_p) in cork_mask:
            put_px(img, cx_p, cy_p, col)

    # Front glass lip overlapping the very base of the broad cork
    for x, col in (
        (10, midori[5]),
        (11, midori[7]),
        (12, midori[7]),
        (13, midori[6]),
        (14, midori[6]),
        (15, midori[5]),
        (16, midori[5]),
        (17, midori[4]),
        (18, midori[4]),
        (19, midori[3]),
        (20, midori[2]),
    ):
        put_px(img, x, 10, col)
        put_px(img, x, 11, midori[3] if x <= 15 else midori[2])
    for x in range(10, 21):
        put_px(img, x, 12, midori[0])

    return img


def draw_tilted_powder_jar() -> Image.Image:
    """
    id 'fa-tilted-powder-jar': 32x32 px.
    A square amber jar rests on one clipped corner, turning its wide mouth
    diagonally upward and exposing a bank of yellow powder behind the flat front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Contact shadow beneath the flat clipped bottom corner (y = 27..30)
    for y in range(27, 31):
        for x in range(7, 24):
            d_sh = ((x - 15.8) / 7.2) ** 2 + ((y - 28.4) / 1.6) ** 2
            if d_sh <= 0.58:
                put_px(img, x, y, ink[0])
            elif d_sh <= 1.0:
                put_px(img, x, y, pavement[0])

    # 3D vertices of the tilted square jar in 3/4 top-down perspective
    # Front flat face (90-degree tilted square with horizontal clipped bottom corner)
    ft = (14.0, 9.0)
    fr = (26.0, 19.0)
    fcb_r = (20.0, 27.0)
    fcb_l = (11.0, 27.0)
    fl = (5.0, 21.0)

    # Back 3/4 vertices shifted (-1, -5) to expose clear top planes (~30% height)
    bt = (13.0, 4.0)
    br = (25.0, 14.0)
    bl = (4.0, 16.0)
    bcb_l = (10.0, 22.0)

    poly_left_low = [bl, fl, fcb_l, bcb_l]
    poly_top_left = [bl, bt, ft, fl]
    poly_top_right = [bt, br, fr, ft]
    poly_front = [ft, fr, fcb_r, fcb_l, fl]

    # 2. Lower-left receding 3/4 side plane
    for y in range(15, 28):
        for x in range(3, 13):
            if point_in_poly(x + 0.2, y + 0.2, poly_left_low):
                put_px(img, x, y, orange[3] if y <= 20 else orange[2])

    # 3. Upper-left 3/4 top shoulder plane (facing top-left light directly)
    for y in range(3, 22):
        for x in range(3, 16):
            if point_in_poly(x + 0.2, y + 0.2, poly_top_left):
                if x + y <= 19:
                    put_px(img, x, y, orange[5])
                elif y <= 14:
                    put_px(img, x, y, orange[4])
                else:
                    put_px(img, x, y, orange[3])

    # 4. Upper-right 3/4 mouth-bearing shoulder plane
    for y in range(3, 20):
        for x in range(12, 27):
            if point_in_poly(x + 0.2, y + 0.2, poly_top_right):
                put_px(img, x, y, orange[3] if x <= 19 else orange[2])

    # Outer dark-amber outlines for back/side 3/4 planes
    draw_line_px(img, 4, 16, 13, 4, orange[0])
    draw_line_px(img, 13, 4, 25, 14, orange[0])
    draw_line_px(img, 25, 14, 26, 19, orange[0])
    draw_line_px(img, 4, 16, 10, 22, orange[0])
    draw_line_px(img, 10, 22, 11, 27, orange[0])
    draw_line_px(img, 4, 16, 5, 21, orange[0])

    # 5. Wide jar neck & rolled mouth pointing diagonally upward-right
    # Shoulder axis unit vector u and outward diagonal normal n
    ux, uy = 12.0 / 15.6205, 10.0 / 15.6205
    nx, ny = 0.6402, -0.7682

    # Short neck connecting shoulder center (19.6, 11.4) to mouth rim (22.4, 8.0)
    neck_mask = set()
    for step in range(0, 13):
        t = step / 12.0
        cx = 19.6 + t * 2.8
        cy = 11.4 - t * 3.4
        a = 5.1 + 0.9 * (t ** 2)
        b = 2.0 + 0.8 * (t ** 2)
        for y in range(2, 17):
            for x in range(14, 30):
                dx = x - cx
                dy = y - cy
                du = dx * ux + dy * uy
                dn = dx * nx + dy * ny
                if (du / a) ** 2 + (dn / b) ** 2 <= 1.0:
                    neck_mask.add((x, y))

    rim_cx, rim_cy = 22.5, 7.9
    rim_a, rim_b = 6.1, 2.9

    for (x, y) in sorted(neck_mask):
        is_edge = any(
            (x + dx, y + dy) not in neck_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx = x - rim_cx
        dy = y - rim_cy
        du = dx * ux + dy * uy
        dn = dx * nx + dy * ny
        d_rim = math.hypot(du / rim_a, dn / rim_b)

        if is_edge:
            put_px(img, x, y, orange[0])
        elif d_rim <= 0.62:
            # Open 3D elliptical mouth cavity looking into the tilted jar
            if dn < -0.2 and du < 0.0:
                put_px(img, x, y, floorwood[0])
            elif du < 1.2:
                put_px(img, x, y, orange[1])
            else:
                put_px(img, x, y, floorwood[2])
        elif d_rim <= 1.04:
            # Thick rolled amber glass rim around wide diagonal mouth
            if du < -1.5:
                put_px(img, x, y, cream[5] if dn < 0 else orange[5])
            elif du < 2.0:
                put_px(img, x, y, orange[5] if dn > 0.2 else orange[4])
            else:
                put_px(img, x, y, orange[3])
        else:
            # Exterior neck collar wall
            if du < -1.2:
                put_px(img, x, y, orange[5])
            elif du < 1.8:
                put_px(img, x, y, orange[4])
            else:
                put_px(img, x, y, orange[2])

    # 6. Flat front square glass face + bank of yellow powder behind it
    front_edges = [
        (ft[0], ft[1], fr[0], fr[1]),
        (fr[0], fr[1], fcb_r[0], fcb_r[1]),
        (fcb_r[0], fcb_r[1], fcb_l[0], fcb_l[1]),
        (fcb_l[0], fcb_l[1], fl[0], fl[1]),
        (fl[0], fl[1], ft[0], ft[1]),
    ]

    rng = random.Random(1337)
    front_mask = set()
    for y in range(9, 28):
        for x in range(5, 27):
            if point_in_poly(x + 0.15, y + 0.15, poly_front):
                front_mask.add((x, y))

    for (x, y) in sorted(front_mask):
        min_edge_d = min(
            dist_point_to_seg(x, y, ax, ay, bx, by)
            for (ax, ay, bx, by) in front_edges
        )

        # Thick amber glass wall framing the interior chamber
        if min_edge_d < 1.85:
            if x <= 14 and y <= 22:
                put_px(img, x, y, orange[4])
            elif y >= 25 or x >= 22:
                put_px(img, x, y, orange[2])
            else:
                put_px(img, x, y, orange[3])
            continue

        # Settled bank of yellow powder behind the flat front glass
        # Slopes gently in the tilted square chamber, with a 2px 3/4 top surface
        y_powder_top = 16.2 + 0.16 * (x - 9) - 1.1 * math.sin(
            max(0.0, min(math.pi, (x - 7) * math.pi / 16.0))
        )
        y_powder_front = y_powder_top + 2.2

        if y < y_powder_top:
            # Hollow dark-amber interior behind upper front glass leading to mouth
            if x + y <= 27:
                put_px(img, x, y, orange[2])
            elif x >= 20:
                put_px(img, x, y, floorwood[1])
            else:
                put_px(img, x, y, orange[1])
        elif y < y_powder_front:
            # Sunlit 3/4 top plane of the yellow powder bank visible inside the jar
            put_px(img, x, y, yellow[5] if x <= 17 else yellow[4])
        else:
            # Front bank of yellow powder pressed against the flat glass front
            grain = rng.random()
            if min_edge_d < 2.6 and (y >= 24 or x >= 20):
                # Warm amber-tinted shadow along bottom-right glass wall
                put_px(img, x, y, yellow[1] if x >= 19 else yellow[2])
            elif x <= 14 and y <= 22:
                put_px(img, x, y, yellow[5] if grain < 0.28 else yellow[4])
            elif x + y <= 39:
                put_px(img, x, y, yellow[4] if grain < 0.45 else yellow[3])
            else:
                put_px(img, x, y, yellow[3] if grain < 0.35 else yellow[2])

    # Crisp 3D bevel highlights where flat front face meets the two 3/4 top planes
    draw_line_px(img, 5, 21, 14, 9, orange[5])
    draw_line_px(img, 14, 9, 25, 18, orange[4])
    put_px(img, 14, 9, cream[6])

    # Dark-amber outer outline around front bottom clipped corner and lower sides
    draw_line_px(img, 5, 21, 11, 27, orange[0])
    draw_line_px(img, 11, 27, 20, 27, orange[0])
    draw_line_px(img, 20, 27, 26, 19, orange[0])

    # Diagonal flat-glass specular reflection streaks crossing front glass & powder
    for gx, gy, col in (
        (13, 12, cream[5]),
        (12, 13, cream[5]),
        (11, 14, cream[5]),
        (10, 16, cream[6]),
        (9, 17, cream[6]),
        (8, 19, cream[6]),
        (15, 13, orange[5]),
        (14, 14, orange[5]),
    ):
        if (gx, gy) in front_mask:
            put_px(img, gx, gy, col)

    return img


def draw_witch_hazel_twigs() -> Image.Image:
    """
    id 'fa-witch-hazel-twigs': 32x16 px.
    A low fan of forked brown twigs bears three shaggy yellow flower clusters
    at one end and a broad linen binding around the cut ends.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Low 3/4 ground contact shadow underneath binding, twigs, and lower cluster
    for sx, sy, col in (
        (3, 12, pavement[0]),
        (4, 12, ink[0]),
        (5, 13, pavement[0]),
        (6, 13, ink[0]),
        (7, 13, ink[0]),
        (8, 13, ink[0]),
        (9, 13, ink[0]),
        (10, 13, ink[0]),
        (11, 13, pavement[0]),
        (12, 12, pavement[0]),
        (13, 12, ink[0]),
        (14, 12, ink[0]),
        (15, 13, pavement[0]),
        (16, 13, ink[0]),
        (18, 14, pavement[0]),
        (19, 14, ink[0]),
        (20, 14, ink[0]),
        (21, 14, ink[0]),
        (22, 14, pavement[0]),
        (25, 11, pavement[0]),
        (26, 11, ink[0]),
        (27, 11, pavement[0]),
    ):
        put_px(img, sx, sy, col)

    # 2. Forked brown twigs (3/4 cylinder bark shading + wood[0] outline)
    twig_cores: list[tuple[int, int]] = []
    segments = [
        # Cut ends protruding left of the linen binding
        (2, 6, 6, 6),
        (1, 8, 6, 8),
        (2, 10, 6, 10),
        # Upper fanning branch + clear Y-fork
        (11, 6, 15, 4),
        (15, 4, 24, 2),
        (15, 4, 18, 6),
        # Middle fanning branch + clear Y-fork to far right
        (11, 8, 18, 7),
        (18, 7, 30, 5),
        (18, 7, 29, 10),
        # Lower fanning branch + clear Y-fork
        (11, 10, 15, 11),
        (15, 11, 25, 13),
        (15, 11, 18, 9),
    ]
    for x0, y0, x1, y1 in segments:
        twig_cores.extend(bresenham_points(x0, y0, x1, y1))

    # Give main stems 2px vertical 3/4 cylinder thickness before outer outline
    thick_twig = set()
    for (tx, ty) in twig_cores:
        thick_twig.add((tx, ty))
        if tx <= 21 and 2 <= ty <= 13:
            thick_twig.add((tx, ty + 1))

    # Outline all twig silhouettes in wood[0]
    twig_outline = set()
    for (tx, ty) in thick_twig:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = tx + dx, ty + dy
            if 0 <= nx < 32 and 0 <= ny < 16 and (nx, ny) not in thick_twig:
                twig_outline.add((nx, ny))

    for (ox, oy) in twig_outline:
        put_px(img, ox, oy, wood[0])

    # Shade twig bark in 3/4 view (top surface lit wood[4]/wood[5], front wood[2]/wood[3])
    for (tx, ty) in sorted(thick_twig):
        above_in = (tx, ty - 1) in thick_twig
        if not above_in:
            put_px(img, tx, ty, wood[5] if (tx + ty) % 3 == 0 else wood[4])
        else:
            put_px(img, tx, ty, wood[3] if tx % 2 == 0 else wood[2])

    # Highlight cut wood pith cross-sections on the left ends
    for px_x, px_y, col in (
        (2, 6, cedar[5]),
        (1, 8, cedar[6]),
        (2, 8, cedar[5]),
        (1, 9, cedar[4]),
        (2, 10, cedar[5]),
        (2, 11, cedar[4]),
    ):
        put_px(img, px_x, px_y, col)

    # 3. Broad linen binding around the cut ends (x = 5..11, y = 4..12)
    bind_mask = set()
    for x in range(5, 12):
        y_top = 4 if 6 <= x <= 10 else 5
        y_bot = 12 if 6 <= x <= 10 else 11
        for y in range(y_top, y_bot + 1):
            bind_mask.add((x, y))

    for (x, y) in sorted(bind_mask):
        is_edge = any(
            (x + dx, y + dy) not in bind_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, cream[0])
            continue

        # Diagonal overlapping cloth wrap folds across top & front planes
        is_fold = ((x + y) % 3 == 0) and x in (7, 9, 10)
        if y <= 6:
            # Bright 3/4 top plane of the broad cylindrical linen binding
            if is_fold:
                put_px(img, x, y, cream[4])
            elif x <= 8:
                put_px(img, x, y, cream[6])
            else:
                put_px(img, x, y, cream[5])
        elif y <= 8:
            # Upper-front curve + tucked horizontal linen wrap knot
            if y == 8 and 7 <= x <= 9:
                put_px(img, x, y, cream[5])
            elif is_fold:
                put_px(img, x, y, cream[3])
            else:
                put_px(img, x, y, cream[4])
        elif y == 9:
            put_px(img, x, y, cream[2] if is_fold else cream[3])
        else:
            put_px(img, x, y, cream[1] if (is_fold or y == 11) else cream[2])

    # 4. Three distinct shaggy yellow witch-hazel flower clusters at the forked end
    cluster_patterns = [
        # Cluster 1: upper-back cluster centered at (20, 4) -> spans x=17..23, y=1..6
        (
            20,
            4,
            [
                (0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                (-2, -1), (-1, -1), (0, -2), (1, -2),
                (2, -1), (2, 0), (-2, 1), (1, 1),
            ],
        ),
        # Cluster 2: far-right tip cluster centered at (27, 8) -> spans x=24..30, y=5..10
        (
            27,
            8,
            [
                (0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                (-2, -1), (-1, -2), (1, -2), (2, -1),
                (2, 0), (2, 1), (-2, 1), (-1, 1),
            ],
        ),
        # Cluster 3: lower-front cluster centered at (20, 12) -> spans x=17..23, y=9..14
        (
            20,
            12,
            [
                (0, 0), (-1, 0), (1, 0), (0, -1), (0, 1),
                (-2, -1), (0, -2), (-1, -2), (2, -1),
                (2, 0), (1, 1), (2, 1), (-2, 1),
            ],
        ),
    ]

    for cx, cy, offsets in cluster_patterns:
        petals = {(cx + dx, cy + dy) for (dx, dy) in offsets}

        # Crisp notched shaggy outline in darkest shade of yellow ramp (yellow[0])
        for (px_x, px_y) in petals:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px_x + ox, px_y + oy
                if (nx, ny) not in petals:
                    put_px(img, nx, ny, yellow[0])

        # 3/4 dome shading across crinkled ribbon petals + tiny warm calyx core
        for (dx, dy) in offsets:
            px_x, px_y = cx + dx, cy + dy
            if dx == 0 and dy == 0:
                put_px(img, px_x, px_y, orange[1])
            elif dx + dy <= -2:
                put_px(img, px_x, px_y, yellow[5])
            elif dx + dy == -1:
                put_px(img, px_x, px_y, yellow[5] if dy <= -1 else yellow[4])
            elif dx + dy == 0:
                put_px(img, px_x, px_y, yellow[4])
            elif dx + dy == 1:
                put_px(img, px_x, px_y, yellow[3])
            else:
                put_px(img, px_x, px_y, yellow[2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-clover-flask", (32, 32), draw_clover_flask()),
        ("fa-tilted-powder-jar", (32, 32), draw_tilted_powder_jar()),
        ("fa-witch-hazel-twigs", (32, 16), draw_witch_hazel_twigs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()