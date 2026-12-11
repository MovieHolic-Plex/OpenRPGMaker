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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_shadow(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        outer_col: tuple[int, int, int, int],
        inner_col: tuple[int, int, int, int],
    ) -> None:
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 0.58:
                    self.put(x, y, inner_col)
                elif d2 <= 1.0:
                    if self.get(x, y) != inner_col:
                        self.put(x, y, outer_col)


def apply_layer_with_outline(
    canvas: PixelCanvas,
    layer: list[list[tuple[int, int, int, int] | None]],
    outline_col: tuple[int, int, int, int],
    preserve_tips: bool = False,
) -> None:
    w, h = canvas.w, canvas.h
    mask = [[layer[y][x] is not None for x in range(w)] for y in range(h)]
    if not preserve_tips:
        for y in range(h):
            for x in range(w):
                if mask[y][x]:
                    nbrs = 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                            nbrs += 1
                    if nbrs == 0:
                        mask[y][x] = False

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
                    is_edge = True
                    break
            col = outline_col if is_edge else layer[y][x]
            if col is not None:
                canvas.put(x, y, col)


def quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    mt = 1.0 - t
    return (
        mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
        mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
    )


def cubic_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    mt = 1.0 - t
    return (
        (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0],
        (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1],
    )


def draw_folded_leaf_leg(
    canvas: PixelCanvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    w_max: float,
    side_mode: str,
    shadow_y_cut: float,
) -> None:
    fol = PAL["foliage"]
    w, h = canvas.w, canvas.h
    layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]

    samples = 64
    pts = [quad_bezier(p0, p1, p2, i / samples) for i in range(samples + 1)]

    for y in range(h):
        for x in range(w):
            best_d2 = 1e9
            best_i = 0
            for i, (sx, sy) in enumerate(pts):
                d2 = (x - sx) ** 2 + (y - sy) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_i = i
            t = best_i / samples
            leaf_r = w_max * math.sin(math.pi * (0.14 + 0.83 * t))
            if t > 0.90:
                leaf_r = max(0.75, leaf_r)
            dist = math.sqrt(best_d2)
            if dist > leaf_r:
                continue

            i0 = max(0, best_i - 1)
            i1 = min(samples, best_i + 1)
            tx = pts[i1][0] - pts[i0][0]
            ty = pts[i1][1] - pts[i0][1]
            tlen = max(1e-6, math.hypot(tx, ty))
            tx /= tlen
            ty /= tlen
            sx, sy = pts[best_i]
            # Signed distance perpendicular to leaf midrib
            cross = (x - sx) * ty - (y - sy) * tx

            if side_mode == "left":
                # Upper-left blade catches top-left sun; lower-right blade folds underneath
                if abs(cross) < 0.65:
                    col = fol[6] if 0.25 <= t <= 0.68 else fol[5]
                elif cross > 0:
                    col = fol[5] if t < 0.65 else fol[4]
                else:
                    col = fol[2] if abs(cross) < leaf_r * 0.55 else fol[1]
            elif side_mode == "right":
                # Upper slope of fold catches light; lower/right tucked half is shaded
                if abs(cross) < 0.65:
                    col = fol[5] if 0.22 <= t <= 0.65 else fol[4]
                elif cross < 0:
                    col = fol[4] if t < 0.6 else fol[3]
                else:
                    col = fol[2] if abs(cross) < leaf_r * 0.5 else fol[1]
            else:
                # Front-center folded leaf: left face lit, central spine bright, right face shaded
                dx_c = x - sx
                if abs(dx_c) < 0.65:
                    col = fol[6] if 0.25 <= t <= 0.62 else fol[5]
                elif dx_c < 0:
                    col = fol[5] if dx_c > -leaf_r * 0.6 and t < 0.72 else fol[4]
                else:
                    col = fol[3] if dx_c < leaf_r * 0.52 else fol[2]

            if y <= shadow_y_cut:
                idx = fol.index(col)
                col = fol[max(1, idx - 2)]

            layer[y][x] = col

    apply_layer_with_outline(canvas, layer, fol[0], preserve_tips=True)


def make_scalloped_petal_picnic_table() -> Image.Image:
    w, h = 48, 32
    c = PixelCanvas(w, h)
    yel = PAL["yellow"]
    ora = PAL["orange"]
    fol = PAL["foliage"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadows under table & three leaf feet
    c.ellipse_shadow(23.5, 25.0, 14.5, 3.0, pav[0], ink[0])
    c.ellipse_shadow(6.8, 25.8, 4.2, 1.5, pav[0], ink[0])
    c.ellipse_shadow(40.2, 25.8, 4.2, 1.5, pav[0], ink[0])
    c.ellipse_shadow(23.5, 29.0, 5.2, 1.5, pav[0], ink[0])

    # 2. Sturdy dark green central calyx column underneath tabletop
    calyx_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    for y in range(16, 25):
        half_w = 5.5 - (y - 16) * 0.28
        for x in range(int(23.5 - half_w), int(23.5 + half_w) + 1):
            calyx_layer[y][x] = fol[2] if x < 22 and y > 19 else fol[1]
    apply_layer_with_outline(c, calyx_layer, fol[0])

    # 3. Three sturdy folded green leaf legs positioned under the 150, 30, and 90 deg petal clefts
    draw_folded_leaf_leg(c, (14.0, 15.8), (7.2, 17.2), (5.0, 25.2), 3.3, "left", 18.2)
    draw_folded_leaf_leg(c, (33.0, 15.8), (39.8, 17.2), (42.0, 25.2), 3.3, "right", 18.2)
    draw_folded_leaf_leg(c, (23.5, 17.2), (23.5, 23.2), (23.5, 28.5), 4.3, "center", 19.6)

    # 4. Six broad yellow petals forming the low scalloped tabletop
    cx, cy = 23.5, 10.6
    rx, ry = 20.6, 7.3
    thick = 3

    def petal_r_max(theta: float) -> tuple[float, float]:
        d = ((theta + math.pi / 6.0) % (math.pi / 3.0)) - (math.pi / 6.0)
        s = abs(d) / (math.pi / 6.0)
        # Broad scalloped lobe with deep cleft at s=1 and gentle heart dip at s=0
        shoulder = 0.61 + 0.42 * ((1.0 - (s**2.5)) ** 0.62)
        scallop_dip = 0.035 * max(0.0, 1.0 - (s / 0.42) ** 2)
        return shoulder - scallop_dip, s

    top_mask = [[False] * w for _ in range(h)]
    s_grid = [[0.0] * w for _ in range(h)]
    r_grid = [[0.0] * w for _ in range(h)]
    th_grid = [[0.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            u = (x - cx) / rx
            v = (y - cy) / ry
            r = math.hypot(u, v)
            theta = math.atan2(v, u)
            rmax, s = petal_r_max(theta)
            s_grid[y][x] = s
            r_grid[y][x] = r
            th_grid[y][x] = theta
            if r <= rmax:
                top_mask[y][x] = True

    body_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if top_mask[y][x]:
                body_mask[y][x] = True
            else:
                for dt in range(1, thick + 1):
                    if y - dt >= 0 and top_mask[y - dt][x]:
                        body_mask[y][x] = True
                        break

    table_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not body_mask[y][x]:
                continue
            if top_mask[y][x]:
                u = (x - cx) / rx
                v = (y - cy) / ry
                r = r_grid[y][x]
                s = s_grid[y][x]
                # Top-left directional light + gentle dome highlight per petal
                light = (-0.58 * u - 0.52 * v) + 0.14 * (1.0 - s * s)
                if light > 0.22:
                    col = yel[5]
                elif light > -0.08:
                    col = yel[4]
                else:
                    col = yel[3]

                # Front bevel rim highlight along front edge of top plane
                if y + 1 < h and not top_mask[y + 1][x] and body_mask[y + 1][x]:
                    col = yel[5] if x < cx + 5 else yel[4]

                # Delicate central petal vein
                if 0.42 <= r <= 0.80 and s < 0.085:
                    col = yel[3] if col == yel[5] else yel[2]

                # Radial cleft grooves separating the 6 petals
                if r >= 0.34 and s > 0.90:
                    col = yel[1] if x >= cx - 1 or y >= cy else yel[2]

                # Cast shadow from the raised central orange cup toward bottom-right
                cup_sh = ((x - 25.0) / 8.5) ** 2 + ((y - 11.7) / 3.9) ** 2
                if cup_sh <= 1.0:
                    col = yel[1] if cup_sh <= 0.72 else yel[2]

                table_layer[y][x] = col
            else:
                # 3px vertical front face of the scalloped yellow petals
                depth_t = 1
                while depth_t <= thick and not top_mask[y - depth_t][x]:
                    depth_t += 1
                if x < cx - 6:
                    col = yel[3] if depth_t == 1 else yel[2]
                elif x < cx + 5:
                    col = yel[2]
                else:
                    col = yel[2] if depth_t == 1 else yel[1]
                table_layer[y][x] = col

    apply_layer_with_outline(c, table_layer, yel[0])

    # Crisp dark crease dots right inside the 6 cleft notches so every petal divides cleanly
    for k in range(6):
        ang = math.radians(30 + 60 * k)
        for rr in (0.48, 0.56):
            gx = int(round(cx + rx * rr * math.cos(ang)))
            gy = int(round(cy + ry * rr * math.sin(ang)))
            c.put(gx, gy, yel[1])

    # 5. Raised orange cup (daffodil corona) in the center of the tabletop
    cup_cx = 23.5
    base_cy, base_rx, base_ry = 10.7, 6.9, 3.0
    top_cy, top_rx, top_ry = 6.2, 8.1, 3.3

    def cup_rim_r(theta: float) -> float:
        return 1.0 + 0.055 * math.cos(8.0 * theta)

    cup_top_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            u = (x - cup_cx) / top_rx
            v = (y - top_cy) / top_ry
            r = math.hypot(u, v)
            th = math.atan2(v, u)
            if r <= cup_rim_r(th):
                cup_top_mask[y][x] = True

    cup_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            in_wall = False
            # Sweep smoothly from base ellipse on tabletop up to flared top rim
            for step in range(13):
                t = step / 12.0
                ecy = base_cy * (1.0 - t) + top_cy * t
                erx = base_rx * (1.0 - t) + top_rx * t
                ery = base_ry * (1.0 - t) + top_ry * t
                u = (x - cup_cx) / erx
                v = (y - ecy) / ery
                r = math.hypot(u, v)
                th = math.atan2(v, u)
                if r <= 1.0 + 0.045 * t * math.cos(8.0 * th):
                    in_wall = True
                    break

            if not in_wall and not cup_top_mask[y][x]:
                continue

            if cup_top_mask[y][x]:
                u = (x - cup_cx) / top_rx
                v = (y - top_cy) / top_ry
                r = math.hypot(u, v)
                th = math.atan2(v, u)
                rr = cup_rim_r(th)
                if r >= rr - 0.26:
                    # Ruffled orange corona lip
                    cup_layer[y][x] = ora[5] if (u + v < 0.35) else ora[4]
                else:
                    # Hollow interior of the raised cup (top-left inner wall shaded, bottom-right lit)
                    if r < 0.36:
                        cup_layer[y][x] = ora[0]
                    elif u + 0.6 * v < -0.05:
                        cup_layer[y][x] = ora[1]
                    elif u + 0.6 * v < 0.32:
                        cup_layer[y][x] = ora[2]
                    else:
                        cup_layer[y][x] = ora[3]
            else:
                # Exterior vertical fluted wall of the raised cup
                nx = (x - cup_cx) / top_rx
                flute = 0.11 * math.sin((x - cup_cx) * 1.65)
                shade = -nx + flute
                if shade > 0.45:
                    col = ora[5]
                elif shade > 0.12:
                    col = ora[4]
                elif shade > -0.25:
                    col = ora[3]
                elif shade > -0.58:
                    col = ora[2]
                else:
                    col = ora[1]
                cup_layer[y][x] = col

    apply_layer_with_outline(c, cup_layer, ora[0])

    # Tiny bright golden anthers peeking inside the orange cup center
    for sx, sy, col in ((22, 6, yel[5]), (24, 6, yel[5]), (23, 7, yel[4]), (25, 7, yel[5])):
        c.put(sx, sy, col)

    return c.img


def draw_bellflower_handle(canvas: PixelCanvas, side: str) -> None:
    nav = PAL["navy"]
    ink = PAL["ink"]
    wht = PAL["white"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    w, h = canvas.w, canvas.h

    if side == "left":
        bx, by = 8.6, 7.7
        mx, my = 3.5, 3.8
    else:
        bx, by = 22.4, 7.7
        mx, my = 27.5, 3.8

    ax = mx - bx
    ay = my - by
    alen = math.hypot(ax, ay)
    ex, ey = ax / alen, ay / alen
    # Perpendicular vector pointing generally upward
    px_v, py_v = -ey, ex
    if py_v > 0:
        px_v, py_v = -px_v, -py_v

    bell_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]

    for y in range(1, h - 1):
        for x in range(1, w - 1):
            dx = x - bx
            dy = y - by
            s = dx * ex + dy * ey
            p = dx * px_v + dy * py_v
            ap = abs(p)

            if s < -0.4 or s > 6.9:
                continue

            # Plump bell belly -> subtle waist -> wide flared 3-lobed trumpet mouth
            if s < 1.8:
                rad = 1.6 + 1.55 * math.sin(max(0.0, (s + 0.4) / 2.2) * (math.pi / 2.0))
            elif s < 3.6:
                t = (s - 1.8) / 1.8
                rad = 3.15 * (1.0 - t) + 2.75 * t
            else:
                t = min(1.0, (s - 3.6) / 2.7)
                rad = 2.75 + 1.95 * (t**1.25)

            # Flared petal lobes extending at top, center, and bottom of mouth
            lobe_ext = 0.55 * math.cos((p / max(1.0, rad)) * math.pi * 2.0)
            s_limit = 6.05 + max(-0.35, lobe_ext)
            if s > s_limit or ap > rad:
                continue

            # Top-left global light source (-0.707, -0.707)
            nx = (p / max(1.0, rad)) * px_v + ((s - 3.0) / 4.0) * ex * 0.35
            ny = (p / max(1.0, rad)) * py_v + ((s - 3.0) / 4.0) * ey * 0.35
            rib = 0.12 * math.cos(p * 1.6)
            light = -0.68 * nx - 0.73 * ny + rib

            if s >= s_limit - 1.15:
                # Bright flared bell lip
                if light > 0.22:
                    col = wht[3]
                elif light > -0.15:
                    col = nav[5]
                else:
                    col = nav[4]
            else:
                if light > 0.42:
                    col = nav[5]
                elif light > 0.10:
                    col = nav[4]
                elif light > -0.22:
                    col = nav[3]
                elif light > -0.50:
                    col = nav[2]
                else:
                    col = ink[1]

            bell_layer[y][x] = col

    apply_layer_with_outline(canvas, bell_layer, ink[0], preserve_tips=True)

    # Carve 3/4 elliptical opening inside the flared mouth so it clearly reads as a hollow bell
    ocx = bx + ex * 5.25
    ocy = by + ey * 5.25
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            dx = x - ocx
            dy = y - ocy
            ds = (dx * ex + dy * ey) / 1.45
            dp = (dx * px_v + dy * py_v) / 2.95
            d2 = ds * ds + dp * dp
            if d2 <= 0.92:
                # Deep violet throat inside bell mouth
                if d2 <= 0.42:
                    canvas.put(x, y, ink[0])
                elif (x - ocx) + (y - ocy) < 0:
                    canvas.put(x, y, ink[1])
                else:
                    canvas.put(x, y, nav[2])
            elif d2 <= 1.32:
                # Crisp pale violet rim highlight around the flared mouth opening
                if canvas.get(x, y)[3] == 255 and canvas.get(x, y) != ink[0]:
                    canvas.put(x, y, wht[3] if (y <= ocy) else nav[5])

    # Golden stamen clapper peeking inside each bellflower mouth
    stx = int(round(ocx + ex * 0.2))
    sty = int(round(ocy + ey * 0.2))
    canvas.put(stx, sty, yel[5])
    if side == "left":
        canvas.put(stx + 1, sty, yel[4])
    else:
        canvas.put(stx - 1, sty, yel[4])

    # Lush 3-pointed green calyx cap clasping the base of the bellflower where the rope attaches
    calyx_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            dx = x - bx
            dy = y - by
            s = dx * ex + dy * ey
            p = dx * px_v + dy * py_v
            sepal_reach = 1.65 + 0.65 * math.cos(p * 1.9)
            if -0.8 <= s <= sepal_reach and abs(p) <= 2.25 - 0.25 * max(0.0, s):
                if p < -0.35 or (side == "right" and y < by):
                    col = fol[5] if s < 0.9 else fol[4]
                elif p < 0.65:
                    col = fol[3]
                else:
                    col = fol[2]
                calyx_layer[y][x] = col

    apply_layer_with_outline(canvas, calyx_layer, fol[0], preserve_tips=True)


def make_bluebell_fairy_skipping_rope() -> Image.Image:
    w, h = 32, 16
    c = PixelCanvas(w, h)
    fol = PAL["foliage"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    p0 = (8.6, 7.8)
    p1 = (9.2, 13.9)
    p2 = (21.8, 13.9)
    p3 = (22.4, 7.8)

    samples = 80
    rope_pts = [cubic_bezier(p0, p1, p2, p3, i / samples) for i in range(samples + 1)]

    # 1. Ground contact shadows under handles & loose U rope (opaque dark ramp shades)
    c.ellipse_shadow(5.5, 8.8, 4.2, 1.6, pav[0], ink[0])
    c.ellipse_shadow(25.5, 8.8, 4.2, 1.6, pav[0], ink[0])
    for rx, ry in rope_pts:
        ix = int(round(rx))
        iy = int(round(ry + 1.85))
        if 0 <= ix < w and 0 <= iy < h:
            c.put(ix, iy, ink[0])
            if iy + 1 < h and iy < 14:
                if c.get(ix, iy + 1)[3] == 0:
                    c.put(ix, iy + 1, pav[0])

    # 2. Thick braided green skipping rope lying in a loose U
    rope_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    rope_r = 1.72
    for y in range(1, h):
        for x in range(1, w - 1):
            best_d2 = 1e9
            best_i = 0
            for i, (rx, ry) in enumerate(rope_pts):
                d2 = (x - rx) ** 2 + (y - ry) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_i = i
            if best_d2 > rope_r * rope_r:
                continue

            rx, ry = rope_pts[best_i]
            dy = y - ry
            # Braided vine twist pattern along arc index + 3/4 top-lit cylindrical shading
            twist = (best_i + x - y) % 5
            if dy < -0.15:
                col = fol[6] if twist in (0, 1) else fol[5]
            elif dy < 0.55:
                col = fol[5] if twist == 0 else (fol[4] if twist in (1, 2) else fol[3])
            else:
                col = fol[2] if twist != 3 else fol[1]
            rope_layer[y][x] = col

    apply_layer_with_outline(c, rope_layer, fol[0])

    # 3. Two large violet bellflower handles with flared mouths at the two ends of the U
    draw_bellflower_handle(c, "left")
    draw_bellflower_handle(c, "right")

    return c.img


def draw_seed_disc_wheel(
    canvas: PixelCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    is_far: bool,
) -> None:
    wod = PAL["wood"]
    ced = PAL["cedar"]
    w, h = canvas.w, canvas.h

    # 3/4 cylindrical seed-husk rim offset slightly back-right
    off_x, off_y = (1.1, 0.5) if is_far else (1.5, 0.6)
    wheel_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            fx = (x - cx) / rx
            fy = (y - cy) / ry
            fd2 = fx * fx + fy * fy

            bx = (x - (cx + off_x)) / rx
            by = (y - (cy + off_y)) / ry
            bd2 = bx * bx + by * by

            if fd2 > 1.0 and bd2 > 1.0:
                continue

            if fd2 <= 1.0:
                r = math.sqrt(fd2)
                ang = math.atan2(fy, fx)
                if r >= 0.72:
                    # Seed-coat outer bevel
                    if fx + fy < -0.15:
                        col = ced[3] if is_far else ced[4]
                    elif fx + fy < 0.35:
                        col = wod[4] if not is_far else wod[3]
                    else:
                        col = wod[2] if not is_far else wod[1]
                elif r <= 0.26:
                    # Central raised seed-pip hub
                    col = ced[4] if is_far else ced[6]
                else:
                    # Striated seed-disc kernel face
                    spoke = abs(math.sin(ang * 3.0)) < 0.24
                    if spoke:
                        col = wod[3] if is_far else ced[2]
                    elif fx + fy < -0.25:
                        col = ced[4] if is_far else ced[5]
                    elif fx + fy < 0.25:
                        col = ced[3] if is_far else ced[4]
                    else:
                        col = ced[2] if is_far else ced[3]
                wheel_layer[y][x] = col
            else:
                # 3D cylindrical seed-husk rim tread
                wheel_layer[y][x] = wod[2] if (y < cy and not is_far) else wod[1]

    apply_layer_with_outline(canvas, wheel_layer, wod[0])

    # Crisp hub ring detail on foreground wheels
    hcx, hcy = int(round(cx)), int(round(cy))
    if not is_far:
        canvas.put(hcx, hcy, ced[6])
        canvas.put(hcx + 1, hcy + 1, wod[1])
    else:
        canvas.put(hcx, hcy, ced[4])


def draw_tilted_envelope(
    canvas: PixelCanvas,
    tl: tuple[float, float],
    tr: tuple[float, float],
    br: tuple[float, float],
    bl: tuple[float, float],
    seal_xy: tuple[int, int],
    shade_bias: int = 0,
) -> None:
    crm = PAL["cream"]
    red = PAL["red"]
    w, h = canvas.w, canvas.h
    env_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]

    def edge_fn(a: tuple[float, float], b: tuple[float, float], px_f: float, py_f: float) -> float:
        return (px_f - a[0]) * (b[1] - a[1]) - (py_f - a[1]) * (b[0] - a[0])

    # Quad interior via bilinear / half-plane test (clockwise in screen coords: tl->tr->br->bl)
    apex = (
        0.5 * (tl[0] + tr[0]) * 0.62 + 0.5 * (bl[0] + br[0]) * 0.38,
        0.5 * (tl[1] + tr[1]) * 0.58 + 0.5 * (bl[1] + br[1]) * 0.42,
    )

    for y in range(h):
        for x in range(w):
            e0 = edge_fn(tl, tr, x, y)
            e1 = edge_fn(tr, br, x, y)
            e2 = edge_fn(br, bl, x, y)
            e3 = edge_fn(bl, tl, x, y)
            if not (e0 <= 0.45 and e1 <= 0.45 and e2 <= 0.45 and e3 <= 0.45):
                continue

            # Determine if inside top triangular envelope flap (tl -> tr -> apex)
            f0 = edge_fn(tl, tr, x, y)
            f1 = edge_fn(tr, apex, x, y)
            f2 = edge_fn(apex, tl, x, y)
            in_flap = f0 <= 0.45 and f1 <= 0.45 and f2 <= 0.45

            # Normalized horizontal & vertical coordinates for paper shading
            u = (x - tl[0]) / max(1.0, (tr[0] - tl[0]))
            if in_flap:
                idx = 6 if u < 0.58 else 5
            else:
                idx = 5 if u < 0.62 else 4
                if y >= 12:
                    idx -= 1
            idx = max(2, min(6, idx + shade_bias))
            env_layer[y][x] = crm[idx]

    apply_layer_with_outline(canvas, env_layer, crm[0], preserve_tips=True)

    # Crisp envelope V-flap crease lines
    ax_i, ay_i = int(round(apex[0])), int(round(apex[1]))
    canvas.line(int(round(tl[0])) + 1, int(round(tl[1])) + 1, ax_i, ay_i, crm[2])
    canvas.line(int(round(tr[0])) - 1, int(round(tr[1])) + 1, ax_i, ay_i, crm[2])

    # Tiny crimson wax seal at flap apex
    sx, sy = seal_xy
    canvas.put(sx, sy, red[4])
    canvas.put(sx + 1, sy, red[3])
    canvas.put(sx, sy + 1, red[3])
    canvas.put(sx + 1, sy + 1, red[1])


def make_lady_slipper_post_cart() -> Image.Image:
    w, h = 48, 32
    c = PixelCanvas(w, h)
    pnk = PAL["pink"]
    crm = PAL["cream"]
    fol = PAL["foliage"]
    wod = PAL["wood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadows under all four wheels and cart chassis
    c.ellipse_shadow(7.5, 23.8, 4.5, 1.3, pav[0], ink[0])
    c.ellipse_shadow(40.2, 23.8, 4.5, 1.3, pav[0], ink[0])
    c.ellipse_shadow(23.8, 27.8, 13.5, 1.8, pav[0], ink[0])
    c.ellipse_shadow(14.5, 29.0, 5.2, 1.4, pav[0], ink[0])
    c.ellipse_shadow(32.5, 29.0, 5.2, 1.4, pav[0], ink[0])

    # 2. Far-side pair of seed-disc wheels (visible beneath the upswept curled toe & heel)
    draw_seed_disc_wheel(c, 7.2, 20.3, 4.0, 3.6, is_far=True)
    draw_seed_disc_wheel(c, 40.5, 20.3, 4.0, 3.6, is_far=True)

    # Far axle struts connecting far wheels to stem chassis
    c.line(8, 20, 14, 23, wod[0])
    c.line(8, 21, 14, 24, wod[2])
    c.line(40, 20, 33, 23, wod[0])
    c.line(40, 21, 33, 24, wod[2])

    # 3. Rear dorsal orchid petal hood & back rim / deep shaded interior of slipper opening
    open_cx, open_cy = 25.5, 12.2
    open_rx, open_ry = 10.6, 3.3

    back_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    for y in range(4, 18):
        for x in range(14, 44):
            # Flared pink orchid dorsal petal at the rear heel (right side)
            hx = (x - 39.2) / 3.8
            hy = (y - 9.2) / 4.2
            in_hood = (hx * hx + hy * hy <= 1.0) and (x >= 35)

            ox = (x - open_cx) / open_rx
            oy = (y - open_cy) / open_ry
            od2 = ox * ox + oy * oy
            in_open = od2 <= 1.18 and y <= 16

            if in_open:
                if od2 >= 0.85 and y <= open_cy + 0.5:
                    # Rolled back rim of slipper opening
                    back_layer[y][x] = pnk[5] if x < 26 else pnk[4]
                else:
                    # Deep shaded slipper pouch cavity
                    if ox < -0.15 or oy > 0.15:
                        back_layer[y][x] = pnk[0]
                    elif ox < 0.45:
                        back_layer[y][x] = pnk[1]
                    else:
                        back_layer[y][x] = pnk[2]
            elif in_hood:
                back_layer[y][x] = pnk[5] if (x + y < 48) else (pnk[4] if y < 11 else pnk[3])

    apply_layer_with_outline(c, back_layer, pnk[0], preserve_tips=True)
    # Subtle botanical orchid speckles inside rear throat
    c.put(32, 11, crm[4])
    c.put(34, 12, crm[4])

    # 4. Three cream envelopes fanning out of the deep opening behind the curled toe
    draw_tilted_envelope(c, (13.0, 6.0), (21.0, 3.0), (23.0, 15.0), (15.0, 15.5), (17, 7), shade_bias=0)
    draw_tilted_envelope(c, (28.0, 3.0), (36.0, 6.0), (34.0, 15.5), (26.0, 15.0), (31, 7), shade_bias=-1)
    draw_tilted_envelope(c, (20.0, 1.0), (29.0, 1.0), (29.0, 15.5), (20.0, 15.5), (24, 5), shade_bias=0)

    # 5. Front pink slipper body, rolled front opening collar, and curled left toe
    def front_lip_y(x_val: float) -> float:
        nx = max(-1.0, min(1.0, (x_val - open_cx) / open_rx))
        return open_cy + open_ry * math.sqrt(max(0.0, 1.0 - nx * nx)) - 0.35

    def bottom_keel_y(x_val: float) -> float:
        if x_val < 12.0:
            t = max(0.0, (12.0 - x_val) / 9.5)
            return 19.6 - 5.4 * (t**1.35)
        elif x_val <= 25.0:
            t = (x_val - 12.0) / 13.0
            return 19.6 + 3.6 * math.sin(t * math.pi / 2.0)
        else:
            t = min(1.0, (x_val - 25.0) / 16.5)
            return 23.2 - 7.8 * (t**1.45)

    slipper_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    for y in range(5, 26):
        for x in range(2, 43):
            in_pouch = False
            yb = bottom_keel_y(x)

            # Main pouch & vamp bridge behind the curled toe
            if 5 <= x <= 41:
                if x < 15.5:
                    # Smooth rounded slipper vamp sloping down from curled toe into opening
                    t = (15.5 - x) / 10.5
                    yt = 13.3 - 3.3 * (t**1.15)
                elif x <= 35.8:
                    yt = front_lip_y(x)
                else:
                    t = (x - 35.8) / 5.5
                    yt = 12.4 - 2.6 * t
                if yt <= y <= yb:
                    in_pouch = True

            # Upswept curled slipper toe on the left (x = 2..10, y = 7..16)
            tx1 = (x - 5.6) / 3.6
            ty1 = (y - 11.4) / 4.2
            in_toe_arch = tx1 * tx1 + ty1 * ty1 <= 1.0

            # Inward-hooked bud tip of the curled toe (x = 5..10, y = 7..10)
            tx2 = (x - 7.8) / 2.5
            ty2 = (y - 8.4) / 1.8
            in_toe_hook = tx2 * tx2 + ty2 * ty2 <= 1.0

            # Carve tiny notch beneath the inward hook so the spiral curl reads crisply
            in_curl_notch = (8.3 <= x <= 10.8) and (9.6 <= y <= 10.9)

            if not ((in_pouch or in_toe_arch or in_toe_hook) and not in_curl_notch):
                continue

            # Rich 3/4 top-left shading + rolled front lip + curved longitudinal slipper veins
            if 15.2 <= x <= 35.8 and y <= front_lip_y(x) + 1.8:
                # Plump rolled front collar rim overlapping the envelope bases
                col = pnk[5] if x < 27 else pnk[4]
            elif 15.5 <= x <= 35.5 and front_lip_y(x) + 1.8 < y <= front_lip_y(x) + 2.8:
                # Soft under-collar crease
                col = pnk[2]
            else:
                # General 3/4 lighting across curved slipper toe & belly
                rel_y = (y - 9.0) / max(1.0, (yb - 8.0))
                rel_x = (x - 4.0) / 38.0
                shade = -0.55 * rel_x - 0.72 * rel_y
                # Delicate longitudinal orchid veins curving along the pouch
                vein_phase = (y - 0.55 * yb - 5.5)
                is_vein = (13 <= x <= 35) and (abs(vein_phase - 2.2) < 0.42 or abs(vein_phase - 4.6) < 0.42)

                if shade > -0.32:
                    col = pnk[5]
                elif shade > -0.52:
                    col = pnk[4]
                elif shade > -0.72:
                    col = pnk[3]
                elif shade > -0.88:
                    col = pnk[2]
                else:
                    col = pnk[1]

                if is_vein and col in (pnk[3], pnk[4]):
                    col = pnk[2] if col == pnk[3] else pnk[3]

            slipper_layer[y][x] = col

    apply_layer_with_outline(c, slipper_layer, pnk[0], preserve_tips=True)

    # Explicit spiral crease accent on the curled toe
    c.put(8, 9, pnk[1])
    c.put(9, 9, pnk[0])
    c.put(7, 10, pnk[2])

    # 6. Sturdy green stem chassis keel & rear leafy calyx scroll handle
    stem_layer: list[list[tuple[int, int, int, int] | None]] = [[None] * w for _ in range(h)]
    # Bottom stem cradle gripping the keel between the axles
    for x in range(11, 37):
        ky = int(round(bottom_keel_y(x)))
        for y in range(ky, min(h - 3, ky + 3)):
            stem_layer[y][x] = fol[4] if (y == ky and x < 25) else (fol[3] if y == ky else fol[2])

    # Rear green calyx bract wrapping the heel and curling into a post-cart handle at x=37..45
    scroll_pts = [quad_bezier((35.5, 19.5), (43.5, 15.0), (44.0, 8.0), i / 36.0) for i in range(37)]
    for y in range(6, 22):
        for x in range(34, 46):
            best_d2 = min((x - sx) ** 2 + (y - sy) ** 2 for sx, sy in scroll_pts)
            rad = 2.0 if y > 11 else 1.6
            if best_d2 <= rad * rad:
                stem_layer[y][x] = fol[5] if (x + y < 51) else (fol[4] if y < 15 else fol[2])
    # Curled tip of rear calyx handle
    stem_layer[8][42] = fol[5]
    stem_layer[9][41] = fol[4]

    apply_layer_with_outline(c, stem_layer, fol[0], preserve_tips=True)

    # 7. Near-side foreground pair of seed-disc wheels
    draw_seed_disc_wheel(c, 14.5, 24.8, 4.6, 4.1, is_far=False)
    draw_seed_disc_wheel(c, 32.5, 24.8, 4.6, 4.1, is_far=False)

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-scalloped-petal-picnic-table", (48, 32), make_scalloped_petal_picnic_table()),
        ("fa-bluebell-fairy-skipping-rope", (32, 16), make_bluebell_fairy_skipping_rope()),
        ("fa-lady-slipper-post-cart", (48, 32), make_lady_slipper_post_cart()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()