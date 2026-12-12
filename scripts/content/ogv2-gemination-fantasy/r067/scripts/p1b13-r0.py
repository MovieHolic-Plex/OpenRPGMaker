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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def set_px(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_braided_coil(
    buf: dict[tuple[int, int], tuple[int, int, int, int]],
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    radius: float,
    x_min: int,
    x_max: int,
    y_min: int,
    y_max: int,
    shade_bias: int = 0,
) -> None:
    white = PAL["white"]
    samples: list[tuple[float, float, float]] = []
    steps = 64
    arc = 0.0
    prev_x, prev_y = p0
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        if i > 0:
            arc += math.hypot(cx - prev_x, cy - prev_y)
        samples.append((cx, cy, arc))
        prev_x, prev_y = cx, cy

    bx0 = max(x_min, int(math.floor(min(p0[0], p1[0], p2[0]) - radius - 1)))
    bx1 = min(x_max, int(math.ceil(max(p0[0], p1[0], p2[0]) + radius + 1)))
    by0 = max(y_min, int(math.floor(min(p0[1], p1[1], p2[1]) - radius - 1)))
    by1 = min(y_max, int(math.ceil(max(p0[1], p1[1], p2[1]) + radius + 1)))

    for y in range(by0, by1 + 1):
        for x in range(bx0, bx1 + 1):
            best_d2 = 1e9
            best_s = 0.0
            best_dy = 0.0
            for sx, sy, s_arc in samples:
                dx = x - sx
                dy = y - sy
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s_arc
                    best_dy = dy
            d = math.sqrt(best_d2)
            if d <= radius:
                right_dim = 1 if x >= 19 else 0
                if d > radius - 0.82:
                    if best_dy >= 0.0:
                        idx = max(0, 1 - right_dim)
                    else:
                        idx = max(1, 2 - right_dim + shade_bias)
                else:
                    phase = (best_s + best_dy * 0.85) % 2.9
                    if phase < 0.78:
                        idx = max(1, 2 - right_dim + shade_bias)
                    else:
                        if best_dy < -0.32:
                            idx = 6 if (x <= 16 and y <= 10 and shade_bias >= 0) else 5
                        elif best_dy < 0.35:
                            idx = 5 - right_dim + shade_bias
                        else:
                            idx = 3 - right_dim + shade_bias
                idx = max(0, min(6, idx))
                buf[(x, y)] = white[idx]


def build_prayer_rope_hamper() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    white = PAL["white"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    for y in range(25, 31):
        for x in range(3, 29):
            nx = (x - 16.0) / 12.6
            ny = (y - 27.6) / 2.6
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                px[x, y] = ink[0] if r2 <= 0.72 else pavement[0]

    # 2. Broad black wicker hamper body (3/4 cylindrical/oval tub)
    def x_left_bound(yv: int) -> int:
        return int(round(3.4 + max(0, yv - 11) * 0.10))

    def y_bottom_bound(xv: int) -> int:
        nx = (xv - 15.5) / 11.4
        if abs(nx) >= 1.0:
            return 25
        return int(round(25.2 + 3.0 * math.sqrt(1.0 - nx * nx)))

    for x in range(3, 29):
        yb = y_bottom_bound(x)
        for y in range(11, yb + 1):
            xl = x_left_bound(y)
            xr = 31 - xl
            if x < xl or x > xr:
                continue
            if x == xl or x == xr or y == yb:
                px[x, y] = kuro[0]
                continue

            nx = (x - 15.5) / 11.5
            # Braided bottom base ring
            if y >= yb - 2:
                twist = (x + y) % 3
                if y == yb - 2 and twist != 0:
                    idx = 3 if nx < -0.1 else (2 if nx < 0.45 else 1)
                else:
                    idx = 2 if nx < -0.1 else (1 if nx < 0.45 else 0)
                px[x, y] = kuro[idx]
                continue

            # Curved wicker weave rows following 3/4 cylinder perspective
            curve = int(round(2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            wy = y - curve
            row = wy // 2
            in_y = wy % 2
            cell_x = (x + (row % 2) * 2) % 4

            if nx < -0.25:
                hi, mid, lo = 4, 3, 1
            elif nx < 0.35:
                hi, mid, lo = 3, 2, 1
            else:
                hi, mid, lo = 2, 1, 0

            if cell_x == 0:
                col_idx = lo
            elif in_y == 0:
                col_idx = hi
                if -0.65 < nx < -0.22 and 18 <= y <= 23 and cell_x == 2 and (row % 2 == 0):
                    col_idx = 5
            else:
                col_idx = mid

            px[x, y] = kuro[col_idx]

    # 3. Back half of rolled wicker rim & dark hamper interior cavity
    draw.ellipse([3, 7, 28, 16], fill=kuro[0])
    for y in range(6, 14):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.3
            ny = (y - 11.3) / 4.8
            r = math.hypot(nx, ny)
            if 0.78 <= r <= 1.04 and y <= 12:
                if r >= 0.96 or r <= 0.82:
                    px[x, y] = kuro[0]
                else:
                    twist = (x - y) % 3
                    base = 4 if x < 14 else (3 if x < 21 else 2)
                    px[x, y] = kuro[max(1, base - (1 if twist == 0 else 0))]

    # 4. Mound of thick white braided rope rising above the rim
    rope_buf: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for y in range(4, 16):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 12.0) / 8.2
            if nx * nx + ny * ny <= 1.0:
                rope_buf[(x, y)] = white[2 if x < 18 else 1]

    # Layered thick braided coils (back-to-front)
    draw_braided_coil(rope_buf, (8.5, 9.0), (15.5, 1.4), (22.5, 9.0), 2.15, 5, 26, 2, 15, 0)
    draw_braided_coil(rope_buf, (5.8, 11.8), (10.2, 3.8), (16.8, 7.6), 2.1, 4, 26, 3, 15, 0)
    draw_braided_coil(rope_buf, (15.0, 7.6), (21.2, 4.2), (25.2, 11.8), 2.1, 5, 27, 3, 15, -1)
    draw_braided_coil(rope_buf, (6.2, 12.6), (15.2, 6.2), (24.5, 12.8), 2.15, 4, 27, 4, 16, 0)
    draw_braided_coil(rope_buf, (5.5, 13.2), (11.0, 10.2), (16.5, 14.5), 2.05, 4, 26, 7, 16, 0)
    draw_braided_coil(rope_buf, (25.5, 13.0), (20.2, 10.6), (14.8, 14.6), 2.05, 5, 27, 7, 16, -1)

    # Outline outer silhouette of rope mound cleanly with white[0]
    rope_coords = set(rope_buf.keys())
    for (rx, ry) in list(rope_coords):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (rx + dx, ry + dy) not in rope_coords:
                is_edge = True
                break
        if is_edge and ry <= 14:
            rope_buf[(rx, ry)] = white[0]

    for (rx, ry), col in rope_buf.items():
        set_px(px, w, h, rx, ry, col)

    # 5. Front half of thick rolled black wicker rim
    rim_samples: list[tuple[float, float]] = []
    for i in range(81):
        ang = math.pi * (i / 80.0)
        rx = 15.5 - 12.3 * math.cos(ang)
        ry = 11.5 + 4.6 * math.sin(ang)
        rim_samples.append((rx, ry))

    for y in range(10, 20):
        for x in range(2, 30):
            best_d = 1e9
            best_dy = 0.0
            for sx, sy in rim_samples:
                d = math.hypot(x - sx, y - sy)
                if d < best_d:
                    best_d = d
                    best_dy = y - sy
            if best_d <= 1.85:
                if best_d >= 1.15:
                    px[x, y] = kuro[0]
                else:
                    twist = (x + y) % 3
                    if x < 12:
                        idx = 5 if (best_dy < 0.1 and twist == 1) else (4 if twist != 0 else 2)
                    elif x < 20:
                        idx = 4 if (best_dy < 0.0 and twist != 0) else (3 if twist != 0 else 1)
                    else:
                        idx = 3 if (best_dy < 0.0 and twist == 1) else (2 if twist != 0 else 1)
                    px[x, y] = kuro[idx]
            elif 1.85 < best_d <= 2.75 and best_dy > 1.2:
                # 1px under-rim shadow cast onto front wicker face
                xl = x_left_bound(y)
                xr = 31 - xl
                if xl < x < xr:
                    px[x, y] = kuro[0]

    # 6. Lead-out white rope folding over front rim into large saffron tassel
    lead_buf: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    draw_braided_coil(lead_buf, (15.0, 12.2), (18.2, 13.4), (18.6, 16.2), 1.65, 13, 22, 10, 17, 0)
    lead_coords = set(lead_buf.keys())
    for (lx, ly), col in lead_buf.items():
        if (lx - 1, ly) not in lead_coords or (lx + 1, ly) not in lead_coords or (lx, ly - 1) not in lead_coords:
            if ly >= 13:
                set_px(px, w, h, lx, ly, white[0])
            else:
                set_px(px, w, h, lx, ly, col)
        else:
            set_px(px, w, h, lx, ly, col)

    # Drop shadow of folded saffron tassel on black wicker front
    for ty in range(17, 28):
        half_w = 2.4 + max(0, ty - 19) * 0.36
        x0 = int(round(19.3 - half_w))
        x1 = int(round(19.6 + half_w))
        for tx in range(x0, x1 + 1):
            if tx < 31 - x_left_bound(ty) and ty < y_bottom_bound(tx):
                px[tx, ty] = kuro[0]

    # Saffron folded neck over rim (y = 15..16)
    for tx in range(17, 21):
        px[tx, 15] = orange[0] if tx in (17, 20) else yellow[4]
    for tx in range(16, 22):
        if tx in (16, 21):
            px[tx, 16] = orange[0]
        elif tx == 17:
            px[tx, 16] = yellow[5]
        elif tx in (18, 19):
            px[tx, 16] = orange[5]
        else:
            px[tx, 16] = orange[3]

    # Saffron ornamental cinch bulb & binding band (y = 17..19)
    for ty, row_cols in (
        (17, [orange[0], yellow[5], yellow[4], orange[4], orange[3], orange[0]]),
        (18, [orange[0], orange[5], orange[4], orange[3], orange[2], orange[0]]),
        (19, [orange[0], orange[3], orange[2], orange[1], orange[1], orange[0]]),
    ):
        for dx, col in enumerate(row_cols):
            px[16 + dx, ty] = col

    # Broad flared saffron tassel fringe skirt (y = 20..26)
    skirt_spans = {
        20: (15, 22),
        21: (15, 22),
        22: (14, 23),
        23: (14, 23),
        24: (14, 23),
        25: (14, 23),
    }
    for ty, (sx0, sx1) in skirt_spans.items():
        for tx in range(sx0, sx1 + 1):
            if tx == sx0 or tx == sx1:
                px[tx, ty] = orange[0]
                continue
            # Fanning vertical silk strand ridges
            rel = tx - sx0
            if rel == 1:
                col = yellow[4] if ty <= 22 else orange[5]
            elif rel == 2:
                col = orange[5] if ty <= 21 else orange[4]
            elif rel == 3:
                col = orange[2]
            elif rel == 4:
                col = orange[4] if ty <= 23 else orange[3]
            elif rel == 5:
                col = orange[3] if ty <= 22 else orange[2]
            elif rel == 6:
                col = orange[1]
            elif rel == 7:
                col = orange[2]
            else:
                col = orange[1]
            px[tx, ty] = col

    # Fringed uneven bottom tips at y = 25..26
    px[16, 25] = orange[0]
    px[19, 25] = orange[0]
    px[21, 25] = orange[0]
    for tx in (14, 15, 17, 18, 20, 22, 23):
        px[tx, 26] = orange[0]

    return img


def build_temple_clapper_bench() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    red = PAL["red"]
    aka = PAL["aka"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    blocks = [(6, 13), (20, 27)]

    # 1. Ground contact shadows under the two low cradle blocks
    for bx0, bx1 in blocks:
        for x in range(bx0 - 1, bx1 + 3):
            px[x, 28] = pavement[0] if x in (bx0 - 1, bx1 + 2) else ink[0]
        for x in range(bx0, bx1 + 2):
            px[x, 29] = pavement[0] if x in (bx0, bx1 + 1) else ink[0]

    # 2. Rear raised shoulders (back horns) of both gold-painted cradle blocks
    for bx0, bx1 in blocks:
        for x in range(bx0, bx1 + 1):
            dip = 1 if (bx0 + 2 <= x <= bx1 - 2) else 0
            y_top = 8 + dip
            px[x, y_top] = yellow[0]
            for y in range(y_top + 1, 16):
                if x == bx0 or x == bx1:
                    px[x, y] = yellow[0]
                elif y == y_top + 1:
                    px[x, y] = yellow[5] if x <= bx0 + 3 else yellow[4]
                elif y <= 11:
                    px[x, y] = yellow[4] if x <= bx1 - 2 else yellow[3]
                else:
                    px[x, y] = yellow[2]

    # 3. Long red wooden bell striker (extending well beyond right support)
    cy = 14.5

    def striker_radius(xv: int) -> float:
        if xv == 2:
            return 2.6
        if xv == 3:
            return 3.6
        if 4 <= xv <= 28:
            return 4.2
        if xv == 29:
            return 4.6
        if xv == 30:
            return 5.3
        if xv == 31:
            return 6.2
        if xv == 32:
            return 7.1
        if xv == 33:
            return 7.8
        if xv == 34:
            return 8.3
        if 35 <= xv <= 41:
            return 8.6
        if xv == 42:
            return 8.3
        if xv == 43:
            return 7.6
        if xv == 44:
            return 6.3
        if xv == 45:
            return 4.3
        return 0.0

    striker_mask: set[tuple[int, int]] = set()
    for x in range(2, 46):
        r = striker_radius(x)
        y0 = int(math.ceil(cy - r))
        y1 = int(math.floor(cy + r))
        for y in range(y0, y1 + 1):
            striker_mask.add((x, y))

    for (x, y) in striker_mask:
        is_outline = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in striker_mask:
                is_outline = True
                break
        if is_outline:
            px[x, y] = red[0]
            continue

        r = striker_radius(x)
        ny = (y - cy) / r

        # Top-left lighting across 3/4 cylindrical/bulbous wooden form
        if ny < -0.56:
            idx = 4
        elif ny < -0.22:
            idx = 5 if x <= 41 else 4
        elif ny < 0.14:
            idx = 4
        elif ny < 0.44:
            idx = 3
        elif ny < 0.72:
            idx = 2
        else:
            idx = 1

        # Subtle right-bottom form shading on heavy swollen bulb
        if x >= 39 and ny > 0.25:
            idx = max(1, idx - 1)

        # Organic longitudinal wood-grain streaks
        grain = ((y * 5) + (x // 4) + (1 if x >= 33 else 0)) % 8
        if grain == 0 and idx >= 3 and not (-0.48 <= ny < -0.28 and 33 <= x <= 39):
            idx -= 1

        # Turned cylindrical decorative collar grooves wrapping in 3D
        wrap_shift = 1 if abs(ny) < 0.52 else 0
        for ring_x in (15, 30, 41):
            if x == ring_x + wrap_shift:
                idx = max(1, idx - 2)
            elif x == ring_x + wrap_shift + 1:
                idx = min(5, idx + 1)

        # Shadow cast slightly onto shaft by cradle horns
        if x in (14, 28) and ny > 0.15:
            idx = max(1, idx - 1)

        col = red[idx]
        # Subtle worn wood impact zone on right striking face
        if x in (43, 44) and -0.45 <= ny <= 0.35:
            col = aka[6] if (x == 44 and ny < 0.0) else aka[5]

        px[x, y] = col

    # 4. Front horns and gold-painted carved bodies of both low cradle blocks
    for bx0, bx1 in blocks:
        # Concave front cradle horn hugging lower curve of striker
        for x in range(bx0, bx1 + 1):
            dip = 1 if (bx0 + 2 <= x <= bx1 - 2) else 0
            y_horn = 16 + dip
            px[x, y_horn] = yellow[0]
            for y in range(y_horn + 1, 20):
                if x == bx0 or x == bx1:
                    px[x, y] = yellow[0]
                elif y == y_horn + 1:
                    px[x, y] = yellow[5] if x <= bx0 + 3 else yellow[4]
                else:
                    px[x, y] = yellow[4] if x <= bx1 - 2 else yellow[3]

        # Crisp front-top bevel edge at y = 20
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1):
                px[x, 20] = yellow[0]
            elif x <= bx0 + 4:
                px[x, 20] = yellow[5]
            else:
                px[x, 20] = yellow[4]

        # Front face with recessed carved gold panel (y = 21..25)
        for y in range(21, 26):
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1):
                    px[x, y] = yellow[0]
                elif x == bx0 + 1:
                    px[x, y] = yellow[4] if y <= 23 else yellow[3]
                elif x == bx1 - 1:
                    px[x, y] = yellow[2]
                elif y == 21:
                    px[x, y] = yellow[3]
                elif y == 25:
                    px[x, y] = yellow[2]
                else:
                    # Recessed temple panel (bx0+2 .. bx1-2, y = 22..24)
                    if y == 22 or x == bx0 + 2:
                        px[x, y] = yellow[1]
                    elif y == 24 or x == bx1 - 2:
                        px[x, y] = yellow[3]
                    else:
                        px[x, y] = orange[2]

        # Flared low base plinth molding (y = 26..28)
        for x in range(bx0 - 1, bx1 + 2):
            if x in (bx0 - 1, bx1 + 1):
                px[x, 26] = yellow[0]
                px[x, 27] = yellow[0]
                px[x, 28] = yellow[0]
            else:
                px[x, 26] = yellow[5] if x <= bx0 + 3 else (yellow[4] if x <= bx1 - 1 else yellow[3])
                px[x, 27] = yellow[3] if x <= bx0 + 2 else (yellow[2] if x <= bx1 - 2 else yellow[1])
                px[x, 28] = yellow[0]

    return img


def build_pearl_diving_seal_statue() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    concrete = PAL["concrete"]
    ibushi = PAL["ibushi"]
    white = PAL["white"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under plinth
    for x in range(3, 29):
        px[x, 45] = pavement[0] if x in (3, 28) else ink[0]
    for x in range(5, 28):
        px[x, 46] = pavement[0] if x in (5, 6, 26, 27) else ink[0]

    # 2. Square marble plinth in strict 3/4 top-down (y = 28..45)
    # Flat top plane (x = 5..26, y = 28..35)
    for y in range(28, 36):
        for x in range(5, 27):
            if y == 28 or x in (5, 26):
                px[x, y] = concrete[0]
            elif y == 35:
                px[x, y] = concrete[6] if x <= 17 else concrete[5]
            else:
                base = 6 if (x + y <= 40) else (5 if (x + y <= 52) else 4)
                # Subtle diagonal marble veining
                vein = (x - y * 2) % 11
                if vein == 0:
                    base = max(3, base - 1)
                elif vein == 1 and base < 6:
                    base += 1
                px[x, y] = concrete[base]

    # Cornice overhang lip (y = 36..37)
    for x in range(4, 28):
        if x in (4, 27):
            px[x, 36] = concrete[0]
        elif x <= 13:
            px[x, 36] = concrete[6]
        elif x <= 21:
            px[x, 36] = concrete[5]
        else:
            px[x, 36] = concrete[4]
    px[4, 37] = concrete[0]
    px[27, 37] = concrete[0]
    for x in range(5, 27):
        px[x, 37] = concrete[0] if x in (5, 26) else (concrete[2] if x <= 18 else concrete[1])

    # Main front face with recessed square/rectangular marble panel (y = 38..42)
    for y in range(38, 43):
        for x in range(5, 27):
            if x in (5, 26):
                px[x, y] = concrete[0]
            elif x in (6, 7):
                px[x, y] = concrete[5] if (x == 6 and y <= 40) else concrete[4]
            elif x in (24, 25):
                px[x, y] = concrete[3] if x == 24 else concrete[2]
            elif y == 42:
                px[x, y] = concrete[4] if x <= 17 else concrete[3]
            else:
                # Recessed panel (x = 8..23, y = 38..41)
                if y == 38 or x == 8:
                    px[x, y] = concrete[2]
                elif y == 41 or x == 23:
                    px[x, y] = concrete[5]
                else:
                    c_idx = 4 if x <= 16 else 3
                    if (x + y * 2) % 9 == 0:
                        c_idx -= 1
                    elif (x + y * 2) % 9 == 1:
                        c_idx += 1
                    px[x, y] = concrete[c_idx]

    # Stepped base plinth molding (y = 43..45)
    for x in range(4, 28):
        if x in (4, 27):
            px[x, 43] = concrete[0]
            px[x, 44] = concrete[0]
            px[x, 45] = concrete[0]
        else:
            px[x, 43] = concrete[6] if x <= 15 else (concrete[5] if x <= 22 else concrete[4])
            px[x, 44] = concrete[4] if x <= 13 else (concrete[3] if x <= 20 else concrete[2])
            px[x, 45] = concrete[0]

    # Contact shadow of seal & braced flippers cast onto marble top plane
    for y in range(30, 35):
        for x in range(6, 26):
            in_body_sh = ((x - 17.5) / 7.5) ** 2 + ((y - 32.0) / 2.3) ** 2 <= 1.0
            in_lflip_sh = 6 <= x <= 12 and 31 <= y <= 33
            in_rflip_sh = 14 <= x <= 22 and 32 <= y <= 34
            if in_body_sh or in_lflip_sh or in_rflip_sh:
                px[x, y] = concrete[1] if (11 <= x <= 22 and 31 <= y <= 33) else concrete[2]

    # 3. Polished gray stone seal sitting upright on plinth
    # 3a. Carved tail / twin hind-flippers fanned back-right on plinth top (x = 21..26, y = 28..32)
    tail_rows = {
        28: (21, 24),
        29: (21, 26),
        30: (21, 26),
        31: (21, 25),
        32: (21, 24),
    }
    tail_mask = {(x, y) for y, (x0, x1) in tail_rows.items() for x in range(x0, x1 + 1)}
    for (x, y) in tail_mask:
        edge = any((x + dx, y + dy) not in tail_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            px[x, y] = ibushi[0]
        elif (x, y) in ((23, 30), (24, 30), (25, 30)):
            px[x, y] = ibushi[1]
        elif y == 29:
            px[x, y] = ibushi[4]
        else:
            px[x, y] = ibushi[3] if x <= 23 else ibushi[2]

    # 3b. Main seated torso, proud arched chest, neck, and upturned snout
    body_rows = {
        11: (13, 15),
        12: (12, 17),
        13: (11, 19),
        14: (12, 20),
        15: (13, 20),
        16: (13, 20),
        17: (12, 21),
        18: (11, 21),
        19: (10, 21),
        20: (10, 22),
        21: (10, 22),
        22: (10, 22),
        23: (10, 22),
        24: (10, 23),
        25: (10, 23),
        26: (10, 23),
        27: (11, 23),
        28: (11, 23),
        29: (11, 22),
        30: (11, 22),
        31: (12, 21),
        32: (13, 19),
    }
    body_mask = {(x, y) for y, (x0, x1) in body_rows.items() for x in range(x0, x1 + 1)}
    for (x, y) in body_mask:
        edge = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            px[x, y] = ibushi[0]
            continue
        x0, x1 = body_rows[y]
        u = (x - x0) / max(1.0, float(x1 - x0))
        if u < 0.16:
            idx = 4
        elif u < 0.38:
            idx = 6 if (18 <= y <= 25 or 12 <= y <= 13) else 5
        elif u < 0.62:
            idx = 4
        elif u < 0.82:
            idx = 3
        else:
            idx = 2
        # Polished stone pinpoint specular gleams
        if (x, y) in ((13, 12), (12, 20), (12, 21), (12, 22)):
            idx = 7
        px[x, y] = ibushi[idx]

    # Sculpted facial details on upturned seal head
    px[14, 11] = ibushi[5]  # raised nose bridge touching pearl
    px[12, 13] = ibushi[1]  # carved muzzle smile cleft
    px[13, 13] = ibushi[2]
    px[16, 13] = ibushi[0]  # carved stone eye
    px[17, 13] = ibushi[1]
    px[16, 12] = ibushi[6]  # brow catch-light

    # 3c. Viewer's left front flipper braced forward-left on plinth
    lflip_rows = {
        22: (9, 11),
        23: (8, 11),
        24: (8, 11),
        25: (7, 11),
        26: (7, 10),
        27: (7, 10),
        28: (6, 10),
        29: (6, 11),
        30: (5, 11),
        31: (5, 11),
        32: (6, 10),
    }
    lflip_mask = {(x, y) for y, (x0, x1) in lflip_rows.items() for x in range(x0, x1 + 1)}
    for (x, y) in lflip_mask:
        edge = any((x + dx, y + dy) not in lflip_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            # Seamless shoulder blend at top-right, dark crease lower down, outer outline on left/bottom
            if y <= 24 and x >= 10:
                px[x, y] = ibushi[5] if x == 10 else ibushi[3]
            elif x >= 10 and 25 <= y <= 31 and (x, y) in body_mask:
                px[x, y] = ibushi[1]
            else:
                px[x, y] = ibushi[0]
        else:
            if y >= 29:
                # Upward-facing braced flipper paddle
                if (x, y) in ((7, 30), (6, 31), (9, 30), (8, 31)):
                    px[x, y] = ibushi[2]
                else:
                    px[x, y] = ibushi[6] if x <= 8 else ibushi[5]
            else:
                px[x, y] = ibushi[6] if x == lflip_rows[y][0] + 1 else ibushi[4]

    # 3d. Viewer's right front flipper braced forward-right in front of torso
    rflip_rows = {
        22: (17, 20),
        23: (17, 21),
        24: (17, 21),
        25: (17, 21),
        26: (16, 20),
        27: (16, 20),
        28: (16, 20),
        29: (15, 20),
        30: (14, 21),
        31: (14, 21),
        32: (14, 21),
        33: (15, 20),
    }
    rflip_mask = {(x, y) for y, (x0, x1) in rflip_rows.items() for x in range(x0, x1 + 1)}
    for (x, y) in rflip_mask:
        edge = any((x + dx, y + dy) not in rflip_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            if y == 22 and 18 <= x <= 19:
                px[x, y] = ibushi[4]
            elif y <= 29 and (x, y) in body_mask:
                px[x, y] = ibushi[1]
            else:
                px[x, y] = ibushi[0]
        else:
            if y >= 30:
                # Flat braced front paddle resting on marble plinth
                if (x, y) in ((16, 31), (16, 32), (18, 31), (18, 32)):
                    px[x, y] = ibushi[2]
                elif x <= 17 and y <= 31:
                    px[x, y] = ibushi[6]
                elif x <= 19:
                    px[x, y] = ibushi[5]
                else:
                    px[x, y] = ibushi[3]
            else:
                u_arm = x - rflip_rows[y][0]
                px[x, y] = ibushi[5] if u_arm == 1 else (ibushi[4] if u_arm == 2 else ibushi[3])

    # 4. Large white stone pearl balanced on raised nose (9x9 sphere at cx=14, cy=6)
    pearl_spans = {
        2: (12, 16),
        3: (11, 17),
        4: (10, 18),
        5: (10, 18),
        6: (10, 18),
        7: (10, 18),
        8: (10, 18),
        9: (11, 17),
        10: (12, 16),
    }
    pearl_mask = {(x, y) for y, (x0, x1) in pearl_spans.items() for x in range(x0, x1 + 1)}
    for (x, y) in pearl_mask:
        edge = any((x + dx, y + dy) not in pearl_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            px[x, y] = white[0]
            continue
        # Spherical lighting from top-left (highlight center around (12.6, 4.6))
        d_hi = math.hypot(x - 12.6, y - 4.6)
        if d_hi <= 1.25:
            idx = 6
        elif d_hi <= 2.55:
            idx = 5
        elif d_hi <= 3.85:
            idx = 4
        elif d_hi <= 4.85:
            idx = 3
        else:
            idx = 2
        # Subtle reflected stone bounce light at bottom-center above nose
        if y == 9 and x in (13, 14):
            idx = max(idx, 3)
        px[x, y] = white[idx]

    return img


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-prayer-rope-hamper", (32, 32), build_prayer_rope_hamper()),
        ("fa-temple-clapper-bench", (48, 32), build_temple_clapper_bench()),
        ("fa-pearl-diving-seal-statue", (32, 48), build_pearl_diving_seal_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()