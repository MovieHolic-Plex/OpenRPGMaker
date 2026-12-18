import math
import os
import pathlib
import random
import sys
from PIL import Image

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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGBS: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for cols in RAMPS.values() for rgba in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def chaikin_smooth(
    pts: list[tuple[float, float, float]], iterations: int = 3
) -> list[tuple[float, float, float]]:
    cur = list(pts)
    for _ in range(iterations):
        nxt = [cur[0]]
        for i in range(len(cur) - 1):
            x0, y0, r0 = cur[i]
            x1, y1, r1 = cur[i + 1]
            nxt.append((0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1, 0.75 * r0 + 0.25 * r1))
            nxt.append((0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1, 0.25 * r0 + 0.75 * r1))
        nxt.append(cur[-1])
        cur = nxt
    samples: list[tuple[float, float, float]] = []
    for i in range(len(cur) - 1):
        x0, y0, r0 = cur[i]
        x1, y1, r1 = cur[i + 1]
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(math.ceil(dist * 6.0)))
        for s in range(steps):
            t = s / steps
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    samples.append(cur[-1])
    return samples


def draw_tube_pass(
    img: Image.Image,
    ctrl_pts: list[tuple[float, float, float]],
    ramp_name: str,
    seamless_joints: list[tuple[float, float, float]] | None = None,
) -> None:
    w, h = img.size
    samples = chaikin_smooth(ctrl_pts, iterations=3)
    joints = seamless_joints or []
    inside = [[False] * w for _ in range(h)]
    norm_info: list[list[tuple[float, float]]] = [[(0.0, 0.0)] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            best_ratio = 999.0
            best_nx = 0.0
            best_ny = 0.0
            for sx, sy, sr in samples:
                dx = x - sx
                dy = y - sy
                if abs(dx) > sr + 0.5 or abs(dy) > sr + 0.5:
                    continue
                d = math.hypot(dx, dy)
                ratio = d / max(sr, 0.01)
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_nx = dx / max(sr, 0.01)
                    best_ny = dy / max(sr, 0.01)
            if best_ratio <= 1.0:
                inside[y][x] = True
                norm_info[y][x] = (best_nx, best_ny)

    lx, ly, lz = -0.55, -0.64, 0.54
    for y in range(h):
        for x in range(w):
            if not inside[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or not inside[ny_i][nx_i]:
                    is_edge = True
                    break
            if is_edge:
                in_joint = False
                for jx, jy, jr in joints:
                    if math.hypot(x - jx, y - jy) <= jr:
                        in_joint = True
                        break
                if not in_joint:
                    put_px(img, x, y, col(ramp_name, 0))
                    continue

            nx, ny = norm_info[y][x]
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            dot = nx * lx + ny * ly + nz * lz
            if dot > 0.77:
                shade = 6
            elif dot > 0.50:
                shade = 5
            elif dot > 0.20:
                shade = 4
            elif dot > -0.10:
                shade = 3
            elif dot > -0.38:
                shade = 2
            else:
                shade = 1
            put_px(img, x, y, col(ramp_name, shade))


def draw_shadow_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> None:
    w, h = img.size
    for y in range(h):
        for x in range(w):
            v = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if v <= 0.48:
                put_px(img, x, y, col("pavement", 0))
            elif v <= 1.0:
                cur = img.getpixel((x, y))
                if cur != col("pavement", 0):
                    put_px(img, x, y, col("pavement", 1))


def draw_wooden_peg(img: Image.Image, x0: int, y_top: int, y_bot: int) -> None:
    # 3/4 top-down wooden cradle stand block (width 5px: x0..x0+4, wider foot x0-1..x0+5)
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x0 + 5):
            if x == x0 or x == x0 + 4 or y == y_bot:
                put_px(img, x, y, col("wood", 0))
            elif y == y_top:
                put_px(img, x, y, col("wood", 0))
            elif y == y_top + 1:
                # 3/4 top bevel plane
                put_px(img, x, y, col("wood", 6 if x == x0 + 1 else 5))
            else:
                # Front face vs darker right 3/4 side plane
                if x == x0 + 1:
                    put_px(img, x, y, col("wood", 5 if y < y_top + 4 else 4))
                elif x == x0 + 2:
                    put_px(img, x, y, col("wood", 4 if (y % 2 == 0) else 3))
                else:
                    put_px(img, x, y, col("wood", 2 if y < y_bot - 1 else 1))
    # Flared foot plinth at bottom for sturdy 3/4 silhouette
    for x in range(x0 - 1, x0 + 6):
        put_px(img, x, y_bot, col("wood", 0))
    put_px(img, x0 - 1, y_bot - 1, col("wood", 0))
    put_px(img, x0, y_bot - 1, col("wood", 5))
    put_px(img, x0 + 4, y_bot - 1, col("wood", 1))
    put_px(img, x0 + 5, y_bot - 1, col("wood", 0))


def draw_buttercup_petal(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    angle_deg: float,
    throat_x: float,
    throat_y: float,
    bias: int = 0,
    internal_seam_left: bool = False,
) -> None:
    w, h = img.size
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    inside = [[False] * w for _ in range(h)]
    uv_map = [[(0.0, 0.0)] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            # Slightly heart-cupped buttercup petal contour
            d2 = u * u + v * v * (1.0 - 0.12 * u)
            if d2 <= 1.0:
                inside[y][x] = True
                uv_map[y][x] = (u, v)

    for y in range(h):
        for x in range(w):
            if not inside[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or not inside[ny_i][nx_i]:
                    is_edge = True
                    break
            if is_edge:
                dist_throat = math.hypot(x - throat_x, y - throat_y)
                if dist_throat < 3.6 and not internal_seam_left:
                    put_px(img, x, y, col("yellow", 1))
                else:
                    # Use yellow[1] where overlapping another yellow petal interior, yellow[0] on outer contour
                    prev = img.getpixel((x, y))
                    if prev in (col("yellow", 2), col("yellow", 3), col("yellow", 4), col("yellow", 5)):
                        put_px(img, x, y, col("yellow", 1))
                    else:
                        put_px(img, x, y, col("yellow", 0))
                continue

            u, v = uv_map[y][x]
            # Top-left sunlight + cupped petal sheen
            light = (-0.55 * (x - cx) / rx - 0.65 * (y - cy) / ry) + 0.35 * (1.0 - (u * u + v * v))
            dist_throat = math.hypot(x - throat_x, y - throat_y)
            if dist_throat < 2.8:
                idx = 2
            elif light > 0.48:
                idx = 5
            elif light > 0.12:
                idx = 4
            elif light > -0.25:
                idx = 3
            else:
                idx = 2
            idx = max(1, min(5, idx + bias))
            put_px(img, x, y, col("yellow", idx))


def make_buttercup_french_horn() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under pegs and right flower overhang
    draw_shadow_ellipse(img, 9.0, 28.6, 4.4, 1.7)
    draw_shadow_ellipse(img, 18.0, 28.6, 4.4, 1.7)
    draw_shadow_ellipse(img, 13.5, 28.5, 5.0, 1.3)
    draw_shadow_ellipse(img, 24.5, 28.8, 3.2, 1.2)

    # 2. Two 3/4 wooden stand pegs (x=7..11 and x=16..20, y=22..29)
    draw_wooden_peg(img, 7, 22, 29)
    draw_wooden_peg(img, 16, 22, 29)

    # 3. Single thick green horn tube: Pass 1 (leadpipe -> bottom arc on pegs -> right side -> inner curl)
    joint_pt = (9.6, 10.4, 2.2)
    pass1 = [
        (4.0, 9.5, 1.4),
        (5.4, 13.5, 2.0),
        (6.0, 18.8, 2.2),
        (9.5, 22.6, 2.3),
        (14.0, 23.3, 2.3),
        (18.5, 21.8, 2.2),
        (20.3, 17.4, 2.2),
        (18.2, 13.8, 2.0),
        (14.0, 15.6, 2.0),
        (10.5, 13.8, 2.0),
        (9.6, 10.4, 2.1),
    ]
    draw_tube_pass(img, pass1, "foliage", seamless_joints=[joint_pt])

    # Cast shadow from green tube onto wooden pegs directly below
    for px_x in (8, 9, 10, 17, 18, 19):
        if img.getpixel((px_x, 26))[3] == 255 and img.getpixel((px_x, 25)) == col("foliage", 0):
            put_px(img, px_x, 26, col("wood", 1))
    # Wooden cradle shoulders hugging front-left of tube
    for px_x in (7, 16):
        put_px(img, px_x, 23, col("wood", 0))
        put_px(img, px_x + 1, 24, col("wood", 5))

    # Flared plant-stem mouthpiece at upper-left (x=1..4, y=7..10)
    mouthpiece_pixels = [
        (1, 8, col("foliage", 0)),
        (2, 7, col("foliage", 0)),
        (3, 7, col("foliage", 0)),
        (1, 9, col("foliage", 0)),
        (2, 10, col("foliage", 0)),
        (3, 10, col("foliage", 0)),
        (4, 8, col("foliage", 0)),
        (2, 8, col("moss", 5)),
        (3, 8, col("moss", 4)),
        (2, 9, col("foliage", 1)),  # dark mouthpiece bore
        (3, 9, col("moss", 3)),
        (4, 9, col("foliage", 5)),
    ]
    for mx, my, mc in mouthpiece_pixels:
        put_px(img, mx, my, mc)

    # 4. Pass 2: Upper loop arching over top and flaring sideways-right into the buttercup bell
    calyx_joint = (21.2, 10.5, 2.9)
    pass2 = [
        (9.6, 10.4, 2.1),
        (10.8, 6.8, 2.2),
        (14.8, 5.4, 2.3),
        (18.8, 6.8, 2.5),
        (21.2, 10.5, 2.8),
    ]
    draw_tube_pass(img, pass2, "foliage", seamless_joints=[joint_pt, calyx_joint])

    # 5. Five-petaled yellow buttercup opening sideways to the right from the upper loop
    tx, ty = 24.8, 11.2
    # Back-upper-right petal (#1) & back-lower-right petal (#2)
    draw_buttercup_petal(img, 26.8, 7.0, 3.1, 2.6, 28.0, tx, ty, bias=0)
    draw_buttercup_petal(img, 26.8, 15.0, 3.1, 2.6, -28.0, tx, ty, bias=-1)
    # Top petal (#3) & bottom petal (#4)
    draw_buttercup_petal(img, 23.4, 5.0, 3.1, 2.6, -10.0, tx, ty, bias=1)
    draw_buttercup_petal(img, 23.4, 17.2, 3.1, 2.6, 10.0, tx, ty, bias=-1)

    # Deep golden-amber cup throat & horn bore opening sideways
    for y in range(8, 15):
        for x in range(22, 28):
            v = ((x - 24.6) / 2.4) ** 2 + ((y - 11.2) / 3.2) ** 2
            if v <= 1.0:
                if x <= 23 and abs(y - 11) <= 1:
                    put_px(img, x, y, col("orange", 1))
                elif v <= 0.45:
                    put_px(img, x, y, col("orange", 2))
                else:
                    put_px(img, x, y, col("orange", 3))

    # Bright buttercup stamens emerging from throat
    for sx, sy, sc in (
        (25, 10, col("yellow", 5)),
        (26, 9, col("cream", 6)),
        (26, 11, col("yellow", 5)),
        (25, 12, col("cream", 6)),
        (26, 13, col("yellow", 4)),
    ):
        put_px(img, sx, sy, sc)

    # Near/front-left petal (#5) cupping the near rim in 3/4 view
    draw_buttercup_petal(
        img, 20.8, 11.2, 2.6, 3.3, 0.0, tx, ty, bias=0, internal_seam_left=True
    )

    # Crisp green sepal points clasping the back of the buttercup cup
    sepal_pts = [
        (18, 8, col("foliage", 0)),
        (19, 8, col("foliage", 5)),
        (20, 8, col("foliage", 4)),
        (18, 9, col("foliage", 5)),
        (19, 9, col("foliage", 4)),
        (18, 10, col("foliage", 4)),
        (18, 11, col("foliage", 3)),
        (18, 12, col("foliage", 2)),
        (19, 13, col("foliage", 2)),
        (18, 13, col("foliage", 0)),
    ]
    for sx, sy, sc in sepal_pts:
        put_px(img, sx, sy, sc)

    return img


def make_acorn_cap_bath_scales() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow
    draw_shadow_ellipse(img, 15.5, 28.2, 10.5, 2.2)

    # 2. Bottom woody stem-nub foot of the upturned acorn cap
    for y in range(26, 30):
        for x in range(13, 19):
            if y == 29 or x in (13, 18):
                put_px(img, x, y, col("darkwood", 0))
            elif x == 14:
                put_px(img, x, y, col("darkwood", 4))
            elif x in (15, 16):
                put_px(img, x, y, col("darkwood", 3))
            else:
                put_px(img, x, y, col("darkwood", 1))

    # 3. Upturned acorn cap bowl (front face y=16..27, x=2..29) with overlapping diamond cupule scales
    cx, cy_top = 15.5, 16.5
    rx_cap, ry_top = 13.5, 5.2
    bowl_mask = [[False] * 32 for _ in range(32)]

    for x in range(2, 30):
        u = (x - cx) / rx_cap
        if abs(u) > 1.0:
            continue
        y_bot = cy_top + 10.7 * (max(0.0, 1.0 - u * u) ** 0.56)
        for y in range(int(math.floor(cy_top)), int(math.floor(y_bot)) + 1):
            bowl_mask[y][x] = True

    for y in range(16, 29):
        for x in range(2, 30):
            if not bowl_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if ny_i >= 17 and (not (0 <= nx_i < 32 and 0 <= ny_i < 32) or not bowl_mask[ny_i][nx_i]):
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, col("wood", 0))
                continue

            u = (x - cx) / rx_cap
            v = (y - cy_top) / 11.0
            # Top-left directional illumination across bowl
            base_light = -0.62 * u - 0.38 * v + 0.45
            # Staggered knobby acorn-cap scale cells
            row = (y - 17) // 2
            cell_x = (x + (row % 2) * 2) % 4
            cell_y = (y - 17) % 2

            if cell_y == 1 and cell_x in (2, 3):
                # Lower-right scale crevice
                idx = 1 if base_light > 0.15 else 0
                put_px(img, x, y, col("wood", max(1, idx) if y < 26 else idx))
            elif cell_y == 0 and cell_x == 0:
                # Top-left scale highlight bump
                if base_light > 0.55:
                    put_px(img, x, y, col("cedar", 4))
                elif base_light > 0.20:
                    put_px(img, x, y, col("wood", 5))
                else:
                    put_px(img, x, y, col("wood", 3))
            else:
                if base_light > 0.58:
                    idx = 5
                elif base_light > 0.30:
                    idx = 4
                elif base_light > 0.02:
                    idx = 3
                else:
                    idx = 2
                put_px(img, x, y, col("wood", idx))

    # 4. Broad standing platform (3/4 top ellipse of upturned acorn cap)
    top_mask = [[False] * 32 for _ in range(32)]
    r_map = [[0.0] * 32 for _ in range(32)]
    for y in range(10, 23):
        for x in range(2, 30):
            r_ell = math.hypot((x - cx) / rx_cap, (y - cy_top) / ry_top)
            if r_ell <= 1.0:
                top_mask[y][x] = True
                r_map[y][x] = r_ell

    for y in range(10, 23):
        for x in range(2, 30):
            if not top_mask[y][x]:
                continue
            is_outer = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not (0 <= nx_i < 32 and 0 <= ny_i < 32) or not top_mask[ny_i][nx_i]:
                    is_outer = True
                    break
            r_ell = r_map[y][x]
            u = (x - cx) / rx_cap
            v = (y - cy_top) / ry_top

            if is_outer:
                # Crisp dark rim outline around back; woody step edge along front
                if y <= 17 or x in (2, 29):
                    put_px(img, x, y, col("wood", 0))
                else:
                    put_px(img, x, y, col("wood", 1))
                continue

            if r_ell > 0.77:
                # Thick woody acorn-cap rim lip
                rim_light = -0.55 * u - 0.45 * v + 0.48
                if rim_light > 0.65:
                    put_px(img, x, y, col("wood", 6))
                elif rim_light > 0.35:
                    put_px(img, x, y, col("wood", 5))
                elif rim_light > 0.05:
                    put_px(img, x, y, col("wood", 4))
                else:
                    put_px(img, x, y, col("wood", 2))
            elif r_ell > 0.69:
                # Inner bevel recess step into standing platform
                if u + v < 0.0:
                    put_px(img, x, y, col("wood", 2))
                else:
                    put_px(img, x, y, col("cedar", 5))
            else:
                # Broad pale-oak standing platform surface
                plat_light = -0.45 * u - 0.35 * v + 0.50
                # Two subtle foot-tread grip ovals on left (x=9..13) and right (x=18..22)
                in_left_pad = ((x - 11.0) / 2.4) ** 2 + ((y - 16.6) / 2.1) ** 2 <= 1.0
                in_right_pad = ((x - 20.0) / 2.4) ** 2 + ((y - 16.6) / 2.1) ** 2 <= 1.0
                if in_left_pad or in_right_pad:
                    if y % 2 == 0:
                        put_px(img, x, y, col("cedar", 3 if x < 16 else 2))
                    else:
                        put_px(img, x, y, col("cedar", 5 if x < 16 else 4))
                else:
                    # Subtle wood ring grain
                    ring = int(r_ell * 9.0) % 2
                    if plat_light > 0.62:
                        put_px(img, x, y, col("cedar", 6 if ring == 0 else 5))
                    elif plat_light > 0.32:
                        put_px(img, x, y, col("cedar", 5 if ring == 0 else 4))
                    else:
                        put_px(img, x, y, col("cedar", 4 if ring == 0 else 3))

    # 5. Cream semicircular dial in 3/4 wooden bezel hood rising behind back rim (y=2..13, x=6..25)
    dcx, dcy = 15.5, 12.2
    hood_rx, hood_ry = 9.2, 9.8
    hood_mask = [[False] * 32 for _ in range(32)]
    for y in range(2, 14):
        for x in range(6, 26):
            if y <= 13:
                d = math.hypot((x - dcx) / hood_rx, (y - dcy) / hood_ry)
                if d <= 1.0 and y <= 12:
                    hood_mask[y][x] = True
                elif y == 13 and 8 <= x <= 23:
                    hood_mask[y][x] = True

    for y in range(2, 14):
        for x in range(6, 26):
            if not hood_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not (0 <= nx_i < 32 and 0 <= ny_i < 32) or not hood_mask[ny_i][nx_i]:
                    is_edge = True
                    break
            if y == 13:
                # Mounting collar sitting right on back rim, casting 1px shadow onto platform
                if x in (8, 23):
                    put_px(img, x, y, col("wood", 0))
                else:
                    put_px(img, x, y, col("wood", 1))
                continue
            if is_edge and y < 12:
                put_px(img, x, y, col("wood", 0))
            elif y == 12:
                put_px(img, x, y, col("wood", 1 if 8 <= x <= 23 else 0))
            else:
                # 3/4 top hood thickness lit from top-left
                u = (x - dcx) / hood_rx
                if u < -0.25:
                    put_px(img, x, y, col("cedar", 5))
                elif u < 0.25:
                    put_px(img, x, y, col("wood", 5))
                else:
                    put_px(img, x, y, col("wood", 3))

    # Cream semicircular dial face (x=9..22, y=5..12)
    dial_rx, dial_ry = 6.8, 7.2
    for y in range(5, 13):
        for x in range(8, 24):
            d = math.hypot((x - dcx) / dial_rx, (y - 12.2) / dial_ry)
            if d <= 1.0 and y <= 12:
                if y == 12 or d > 0.86:
                    put_px(img, x, y, col("cream", 0))
                elif d > 0.72 and y <= 8:
                    # Subtle recessed shadow under top arch
                    put_px(img, x, y, col("cream", 4))
                else:
                    put_px(img, x, y, col("cream", 6 if x <= 16 else 5))

    # Scale tick marks along semicircular arc
    for tx, ty in ((10, 10), (12, 7), (15, 6), (19, 7), (21, 10)):
        put_px(img, tx, ty, col("cream", 0))

    # Single crisp red pointer rising from bottom-center pivot (15..16, 11)
    put_px(img, 15, 11, col("red", 0))
    put_px(img, 16, 11, col("red", 1))
    put_px(img, 15, 10, col("red", 4))
    put_px(img, 16, 10, col("red", 3))
    put_px(img, 16, 9, col("red", 4))
    put_px(img, 17, 9, col("red", 3))
    put_px(img, 17, 8, col("red", 4))
    put_px(img, 18, 8, col("red", 3))
    put_px(img, 18, 7, col("red", 3))

    return img


def draw_cart_wheel(img: Image.Image, cx: float, cy: float) -> None:
    w, h = img.size
    rx, ry = 4.6, 4.8

    # 1. Back/right 3/4 cylindrical wooden tire thickness shifted (+1.5, -0.3)
    tcx, tcy = cx + 1.5, cy - 0.3
    tread_mask = [[False] * w for _ in range(h)]
    for y in range(int(cy - 6), int(cy + 7)):
        for x in range(int(cx - 6), int(cx + 8)):
            if 0 <= x < w and 0 <= y < h:
                if math.hypot((x - tcx) / rx, (y - tcy) / ry) <= 1.0:
                    tread_mask[y][x] = True

    for y in range(int(cy - 6), int(cy + 7)):
        for x in range(int(cx - 6), int(cx + 8)):
            if not (0 <= x < w and 0 <= y < h) or not tread_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or not tread_mask[ny_i][nx_i]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, col("wood", 0))
            else:
                put_px(img, x, y, col("wood", 3 if y < cy else 2))

    # 2. Front spoked wheel face
    face_mask = [[False] * w for _ in range(h)]
    dist_map = [[0.0] * w for _ in range(h)]
    for y in range(int(cy - 6), int(cy + 7)):
        for x in range(int(cx - 6), int(cx + 7)):
            if 0 <= x < w and 0 <= y < h:
                d = math.hypot((x - cx) / rx, (y - cy) / ry)
                if d <= 1.0:
                    face_mask[y][x] = True
                    dist_map[y][x] = d

    for y in range(int(cy - 6), int(cy + 7)):
        for x in range(int(cx - 6), int(cx + 7)):
            if not (0 <= x < w and 0 <= y < h) or not face_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or not face_mask[ny_i][nx_i]:
                    is_edge = True
                    break
            d = dist_map[y][x]
            dx, dy = x - cx, y - cy

            if is_edge:
                # Crisp wood[0] outer rim; wood[1] inner step where 3/4 tread extends right
                if dx > 1.0 and tread_mask[y][min(w - 1, x + 1)]:
                    put_px(img, x, y, col("wood", 1))
                else:
                    put_px(img, x, y, col("wood", 0))
            elif d >= 0.66:
                # Wooden wheel rim lit from top-left
                if dx + dy < -1.0:
                    put_px(img, x, y, col("wood", 6))
                elif dx + dy < 1.5:
                    put_px(img, x, y, col("wood", 5))
                else:
                    put_px(img, x, y, col("wood", 4))
            elif d <= 0.34:
                # Protruding center wooden hub
                if dx <= 0 and dy <= 0:
                    put_px(img, x, y, col("cedar", 5))
                else:
                    put_px(img, x, y, col("wood", 3))
            else:
                # Cross + diagonal spokes against dark recessed wheel shadow
                on_spoke = (abs(dx) <= 0.65) or (abs(dy) <= 0.65)
                if on_spoke:
                    put_px(img, x, y, col("wood", 5 if (dx + dy <= 0) else 4))
                else:
                    put_px(img, x, y, col("darkwood", 1))

    # Wooden axle cradle bracket joining wheel up to pea pod keel
    icx = int(round(cx))
    for y in range(19, 23):
        put_px(img, icx - 2, y, col("darkwood", 0))
        put_px(img, icx - 1, y, col("wood", 3))
        put_px(img, icx, y, col("wood", 2))
        put_px(img, icx + 1, y, col("darkwood", 0))


def draw_lidded_soup_pot(img: Image.Image, cx: float) -> None:
    icx = int(round(cx))

    # 1. Tiny steel side loop handles resting on pod hollow edges
    for hx, shade in ((icx - 4, 5), (icx + 4, 3)):
        put_px(img, hx, 11, col("steel", 0))
        put_px(img, hx, 12, col("steel", shade))
        put_px(img, hx, 13, col("steel", 0))

    # 2. Cylindrical lower soup pot body nestled into pod hollow (y=10..17)
    for y in range(10, 18):
        for x in range(icx - 3, icx + 4):
            dx = x - icx
            if abs(dx) == 3:
                put_px(img, x, y, col("steel", 0))
            elif y == 12:
                # Cast shadow directly under overhanging lid rim
                put_px(img, x, y, col("steel", 1 if dx >= 0 else 2))
            else:
                if dx == -2:
                    put_px(img, x, y, col("steel", 4))
                elif dx == -1:
                    put_px(img, x, y, col("steel", 6))  # vertical metallic specular gleam
                elif dx == 0:
                    put_px(img, x, y, col("steel", 5))
                elif dx == 1:
                    put_px(img, x, y, col("steel", 3))
                else:
                    put_px(img, x, y, col("steel", 2))

    # 3. 3/4 top-down round domed lid (ellipse centered at (cx, 9.4), rx=4.1, ry=2.6)
    lid_mask = [[False] * 48 for _ in range(32)]
    for y in range(6, 13):
        for x in range(icx - 4, icx + 5):
            if math.hypot((x - cx) / 4.1, (y - 9.4) / 2.6) <= 1.0:
                lid_mask[y][x] = True

    for y in range(6, 13):
        for x in range(icx - 4, icx + 5):
            if not lid_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not lid_mask[ny_i][nx_i]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, col("steel", 0))
                continue
            u = (x - cx) / 4.1
            v = (y - 9.4) / 2.6
            light = -0.55 * u - 0.65 * v + 0.45
            if light > 0.78:
                put_px(img, x, y, col("white", 6))
            elif light > 0.50:
                put_px(img, x, y, col("steel", 6))
            elif light > 0.18:
                put_px(img, x, y, col("steel", 5))
            elif light > -0.10:
                put_px(img, x, y, col("steel", 4))
            else:
                put_px(img, x, y, col("steel", 2))

    # 4. Turned wooden lid knob on crown of lid (y=5..7)
    knob_pts = [
        (icx - 1, 6, col("wood", 0)),
        (icx, 5, col("wood", 0)),
        (icx + 1, 6, col("wood", 0)),
        (icx, 6, col("cedar", 6)),
        (icx - 1, 7, col("wood", 4)),
        (icx, 7, col("cedar", 4)),
        (icx + 1, 7, col("wood", 1)),
    ]
    for kx, ky, kc in knob_pts:
        put_px(img, kx, ky, kc)


def make_peapod_caterers_tray_cart() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows under the two wheels and pod belly
    draw_shadow_ellipse(img, 17.0, 28.8, 5.6, 1.6)
    draw_shadow_ellipse(img, 34.0, 28.8, 5.6, 1.6)
    draw_shadow_ellipse(img, 25.5, 28.8, 9.0, 1.1)

    # 2. Two 3/4 spoked wooden wheels supporting the lengthwise pod
    draw_cart_wheel(img, 17.0, 24.0)
    draw_cart_wheel(img, 34.0, 24.0)

    # 3. Pointed left pea-pod tip curving upward as an ergonomic cart handle
    pod_left_joint = (10.2, 14.8, 3.2)
    handle_ctrl = [
        (1.8, 8.2, 0.9),
        (3.2, 10.2, 1.4),
        (5.4, 12.6, 2.0),
        (7.8, 14.0, 2.6),
        (10.2, 14.8, 3.1),
    ]
    draw_tube_pass(img, handle_ctrl, "foliage", seamless_joints=[pod_left_joint])

    # Leafy right calyx tail & pinched stem tip (x=41..46, y=10..16)
    pod_right_joint = (40.5, 14.5, 2.8)
    tail_ctrl = [
        (40.5, 14.5, 2.7),
        (42.5, 13.8, 1.8),
        (44.2, 12.8, 1.1),
    ]
    draw_tube_pass(img, tail_ctrl, "foliage", seamless_joints=[pod_right_joint])
    calyx_pixels = [
        (44, 10, col("foliage", 0)),
        (45, 10, col("foliage", 0)),
        (44, 11, col("foliage", 6)),
        (45, 11, col("foliage", 5)),
        (46, 11, col("foliage", 0)),
        (45, 12, col("foliage", 4)),
        (46, 12, col("wood", 4)),
        (46, 13, col("foliage", 0)),
        (44, 14, col("foliage", 3)),
        (45, 14, col("foliage", 2)),
        (45, 15, col("foliage", 0)),
        (44, 15, col("foliage", 0)),
    ]
    for qx, qy, qc in calyx_pixels:
        put_px(img, qx, qy, qc)

    # 4. Split pea pod back valve rim & pale-green three-hollow interior (x=9..42, y=8..18)
    pot_centers = (16.0, 25.5, 35.0)
    for x in range(9, 42):
        # Gentle 3-lobe scallop along back pod rim
        swell = max(
            math.exp(-(((x - pc) / 4.2) ** 2)) for pc in pot_centers
        )
        taper = 1.0
        if x < 12:
            taper = (x - 8.5) / 3.5
        elif x > 39:
            taper = (42.5 - x) / 3.5
        y_back = int(round(10.8 - 1.8 * swell * taper))
        y_mid_end = 18

        for y in range(y_back, y_mid_end):
            if y == y_back:
                put_px(img, x, y, col("foliage", 0))
            elif y == y_back + 1:
                put_px(img, x, y, col("foliage", 6 if x < 34 else 5))
            elif y == y_back + 2:
                put_px(img, x, y, col("foliage", 4))
            else:
                # Open split pod hollow interior (moss ramp) with concave pea sockets
                min_pot_d = min(math.hypot((x - pc) / 4.3, (y - 14.2) / 2.8) for pc in pot_centers)
                if min_pot_d < 0.85:
                    put_px(img, x, y, col("moss", 2))
                elif min_pot_d < 1.08:
                    put_px(img, x, y, col("moss", 3))
                else:
                    put_px(img, x, y, col("moss", 5 if y == y_back + 3 else 4))

    # 5. Three round lidded steel soup pots fitted snugly into the three hollows
    for pc in pot_centers:
        draw_lidded_soup_pot(img, pc)

    # 6. Front valve wall of the split pea pod wrapping across lower pot bellies (3/4 overlap!)
    front_mask = [[False] * 48 for _ in range(32)]
    lip_y_arr = [0] * 48
    hull_y_arr = [0] * 48

    for x in range(9, 42):
        swell = max(
            math.exp(-(((x - pc) / 4.5) ** 2)) for pc in pot_centers
        )
        if x < 11:
            t = (x - 9.0) / 2.0
            y_lip = int(round(13.8 + 1.2 * t))
            y_hull = int(round(17.5 + 3.2 * t))
        elif x > 39:
            t = (41.5 - x) / 2.5
            y_lip = int(round(13.5 + 1.3 * t))
            y_hull = int(round(16.5 + 4.0 * t))
        else:
            # Lip dips slightly around each pot and peaks between hollows; hull swells under each hollow
            y_lip = int(round(14.3 + 1.4 * swell))
            y_hull = int(round(20.6 + 1.4 * swell))

        lip_y_arr[x] = y_lip
        hull_y_arr[x] = y_hull
        for y in range(y_lip, y_hull + 1):
            front_mask[y][x] = True

    for x in range(9, 42):
        y_lip = lip_y_arr[x]
        y_hull = hull_y_arr[x]
        span = max(1, y_hull - y_lip)
        # Nearest hollow center for plump 3D segment lighting & inter-segment rib crease
        nearest_pc = min(pot_centers, key=lambda pc: abs(x - pc))
        seg_dx = (x - nearest_pc) / 4.8
        is_rib_crease = x in (21, 30)

        for y in range(y_lip, y_hull + 1):
            if y == y_hull:
                put_px(img, x, y, col("foliage", 0))
            elif y == y_lip:
                # Crisp dark inner lip seam against steel pot / hollow
                put_px(img, x, y, col("foliage", 1 if 11 <= x <= 39 else 0))
            elif y == y_lip + 1:
                # Bright top-lit split pod rim edge
                put_px(img, x, y, col("foliage", 6 if seg_dx <= 0.35 else 5))
            else:
                v_frac = (y - y_lip) / span
                if v_frac > 0.80:
                    put_px(img, x, y, col("foliage", 1 if seg_dx > 0.2 else 2))
                elif is_rib_crease:
                    put_px(img, x, y, col("foliage", 3 if v_frac < 0.55 else 2))
                else:
                    light = -0.38 * seg_dx - 0.55 * (v_frac - 0.35) + 0.35
                    if light > 0.46:
                        put_px(img, x, y, col("foliage", 5))
                    elif light > 0.14:
                        put_px(img, x, y, col("foliage", 4))
                    elif light > -0.15:
                        put_px(img, x, y, col("foliage", 3))
                    else:
                        put_px(img, x, y, col("foliage", 2))

    return img


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-buttercup-french-horn", (32, 32), make_buttercup_french_horn()),
        ("fa-acorn-cap-bath-scales", (32, 32), make_acorn_cap_bath_scales()),
        ("fa-peapod-caterers-tray-cart", (48, 32), make_peapod_caterers_tray_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()