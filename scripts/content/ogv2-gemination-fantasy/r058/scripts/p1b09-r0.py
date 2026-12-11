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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = col

    def get_px(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.set_px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.set_px(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        self.draw.rectangle([int(x1), int(y1), int(x2), int(y2)], fill=col)

    def poly(self, pts, col):
        self.draw.polygon([(int(x), int(y)) for x, y in pts], fill=col)

    def line(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def is_region_boundary(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def make_mask(w, h, fn):
    return [[bool(fn(x, y)) for x in range(w)] for y in range(h)]


def draw_ellipse_shadow(c, cx, cy, rx, ry, inner_col, outer_col):
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.55:
                c.set_px(x, y, inner_col)
            elif d2 <= 1.0:
                c.set_px(x, y, outer_col)


def draw_pointed_leaf(c, x0, y0, x1, y1, half_w, shade_shift=0):
    fol = PAL["foliage"]
    vx = x1 - x0
    vy = y1 - y0
    length = math.hypot(vx, vy)
    if length < 0.5:
        return
    ux, uy = vx / length, vy / length
    px_n, py_n = -uy, ux

    mask = [[False] * c.w for _ in range(c.h)]
    meta = {}

    min_x = max(0, int(min(x0, x1) - half_w - 2))
    max_x = min(c.w - 1, int(max(x0, x1) + half_w + 2))
    min_y = max(0, int(min(y0, y1) - half_w - 2))
    max_y = min(c.h - 1, int(max(y0, y1) + half_w + 2))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            rx = x - x0
            ry = y - y0
            proj = (rx * ux + ry * uy) / length
            if -0.05 <= proj <= 1.03:
                t = max(0.0, min(1.0, proj))
                perp = rx * px_n + ry * py_n
                w_here = half_w * math.sin(math.pi * (t ** 0.68))
                if t > 0.82:
                    w_here = max(w_here, 0.55 * (1.03 - t) / 0.21)
                if abs(perp) <= w_here + 0.18:
                    mask[y][x] = True
                    meta[(x, y)] = (t, perp, w_here)

    tx, ty = int(round(x1)), int(round(y1))
    if 0 <= tx < c.w and 0 <= ty < c.h:
        mask[ty][tx] = True
        meta[(tx, ty)] = (1.0, 0.0, 0.2)
    bx, by = int(round(x0 + 0.86 * vx)), int(round(y0 + 0.86 * vy))
    if 0 <= bx < c.w and 0 <= by < c.h:
        mask[by][bx] = True
        meta.setdefault((bx, by), (0.86, 0.0, 0.6))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if not mask[y][x]:
                continue
            if is_region_boundary(mask, x, y, c.w, c.h):
                c.set_px(x, y, fol[0])
            else:
                t, perp, _ = meta[(x, y)]
                # Light comes from top-left (-0.7, -0.7)
                # Check if pixel sits on upper-left half of leaf blade
                nx_world = perp * px_n
                ny_world = perp * py_n
                lit = -(nx_world * 0.7 + ny_world * 0.7)
                if abs(perp) < 0.48 and 0.15 < t < 0.82:
                    idx = 5 + shade_shift
                elif lit >= 0.15:
                    idx = 4 + shade_shift + (1 if t < 0.55 else 0)
                elif lit >= -0.2:
                    idx = 3 + shade_shift
                else:
                    idx = 2 + min(0, shade_shift)
                idx = max(1, min(6, idx))
                c.set_px(x, y, fol[idx])


def draw_fuchsia_bell(c, cx, ty, size="large", lean=0):
    pk = PAL["pink"]
    rt = PAL["rooftile"]
    rd = PAL["red"]

    if size == "large":
        # Top calyx node & tube
        c.set_px(cx, ty, pk[0])
        c.set_px(cx - 1, ty + 1, pk[0])
        c.set_px(cx, ty + 1, rd[4])
        c.set_px(cx + 1, ty + 1, pk[0])

        # Flared reflexed upper sepals (signature weeping fuchsia wings)
        c.set_px(cx - 2, ty + 2, pk[4])
        c.set_px(cx - 1, ty + 2, pk[5])
        c.set_px(cx, ty + 2, rd[4])
        c.set_px(cx + 1, ty + 2, pk[2])
        c.set_px(cx + 2, ty + 2, pk[0])
        c.set_px(cx - 3, ty + 2, pk[0])

        # Inner plum-magenta bell corolla skirt
        c.set_px(cx - 2, ty + 3, pk[0])
        c.set_px(cx - 1, ty + 3, pk[3])
        c.set_px(cx, ty + 3, rt[1])
        c.set_px(cx + 1, ty + 3, pk[1])
        c.set_px(cx + 2, ty + 3, pk[0])

        # Flared lower bell petals
        c.set_px(cx - 2, ty + 4, pk[0])
        c.set_px(cx - 1, ty + 4, pk[5])
        c.set_px(cx, ty + 4, pk[2])
        c.set_px(cx + 1, ty + 4, pk[1])
        c.set_px(cx + 2, ty + 4, pk[0])

        # Bottom outline + dainty hanging stamens
        c.set_px(cx - 1, ty + 5, pk[0])
        c.set_px(cx, ty + 5, pk[4])
        c.set_px(cx + 1, ty + 5, pk[0])
        c.set_px(cx + lean, ty + 6, pk[5])

    elif size == "medium":
        c.set_px(cx, ty, pk[0])
        c.set_px(cx - 1, ty + 1, pk[4])
        c.set_px(cx, ty + 1, rd[4])
        c.set_px(cx + 1, ty + 1, pk[2])
        c.set_px(cx - 2, ty + 1, pk[0])
        c.set_px(cx + 2, ty + 1, pk[0])

        c.set_px(cx - 1, ty + 2, pk[3])
        c.set_px(cx, ty + 2, rt[1])
        c.set_px(cx + 1, ty + 2, pk[1])
        c.set_px(cx - 2, ty + 2, pk[0])
        c.set_px(cx + 2, ty + 2, pk[0])

        c.set_px(cx - 1, ty + 3, pk[5])
        c.set_px(cx, ty + 3, pk[2])
        c.set_px(cx + 1, ty + 3, pk[0])
        c.set_px(cx - 2, ty + 3, pk[0])

        c.set_px(cx + lean, ty + 4, pk[5])

    else:  # bud
        c.set_px(cx, ty, pk[0])
        c.set_px(cx - 1, ty + 1, pk[0])
        c.set_px(cx, ty + 1, pk[4])
        c.set_px(cx + 1, ty + 1, pk[0])
        c.set_px(cx - 1, ty + 2, pk[0])
        c.set_px(cx, ty + 2, pk[5])
        c.set_px(cx + 1, ty + 2, pk[0])
        c.set_px(cx, ty + 3, pk[2])


def build_weeping_fuchsia_basket():
    random.seed(101)
    c = PixelCanvas(32, 32)
    fol = PAL["foliage"]
    ced = PAL["cedar"]
    wd = PAL["wood"]
    sl = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under basket, spilled soil & front handle
    draw_ellipse_shadow(c, 15.5, 28.3, 12.2, 2.3, ink[0], sl[0])

    # 2. Upper & background arching foliage spray (upward and outward)
    leaf_puffs_bg = [
        (5.5, 8.0, 3.2, 2.4),
        (9.0, 5.5, 3.6, 2.7),
        (13.5, 4.2, 3.8, 2.8),
        (18.0, 4.5, 3.8, 2.8),
        (22.5, 6.2, 3.6, 2.6),
        (26.0, 9.5, 3.3, 2.6),
        (26.5, 13.5, 3.2, 2.5),
        (14.5, 8.5, 4.5, 3.2),
        (19.5, 9.2, 4.2, 3.2),
        (10.0, 9.5, 3.5, 2.6),
        (23.0, 12.5, 3.8, 2.8),
        (18.5, 13.5, 3.8, 2.8),
    ]

    def in_bg_foliage(x, y):
        # Keep lower-left wicker basket top plane clearly uncovered
        if x <= 11 and y >= 13:
            return False
        for px_c, py_c, rx, ry in leaf_puffs_bg:
            if ((x - px_c) / rx) ** 2 + ((y - py_c) / ry) ** 2 <= 1.0:
                return True
        return False

    bg_mask = make_mask(32, 32, in_bg_foliage)
    for y in range(32):
        for x in range(32):
            if not bg_mask[y][x]:
                continue
            if is_region_boundary(bg_mask, x, y, 32, 32):
                c.set_px(x, y, fol[0])
            else:
                # 3/4 top-left canopy shading + clustered leaf texture
                light = (14.0 - x) * 0.08 + (10.0 - y) * 0.16
                tex = ((x * 3 + y * 5) % 5) * 0.08 - 0.15
                val = light + tex
                if val > 0.72:
                    col = fol[6]
                elif val > 0.35:
                    col = fol[5]
                elif val > 0.0:
                    col = fol[4]
                elif val > -0.45:
                    col = fol[3]
                elif val > -0.85:
                    col = fol[2]
                else:
                    col = fol[1]
                c.set_px(x, y, col)

    # Arching stems connecting basket mouth outward through canopy
    arch_stems = [
        [(14, 16), (11, 12), (7, 9), (4, 9)],
        [(15, 15), (13, 10), (10, 6), (8, 4)],
        [(16, 15), (15, 9), (15, 4)],
        [(17, 15), (19, 9), (21, 5)],
        [(18, 16), (22, 11), (26, 9), (28, 11)],
        [(19, 17), (23, 15), (27, 15)],
    ]
    for pts in arch_stems:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fol[4])

    # 3. Wicker basket planted on its side (x=3..20, y=12..24)
    # Barrel tapers from closed rounded base at back-left (5.5, 18.0) to open mouth (15.5, 19.0)
    def in_basket_barrel(x, y):
        # Project onto tilted basket axis from (5.0, 17.8) to (16.0, 19.0)
        ax, ay = 5.0, 17.8
        bx, by = 16.0, 19.0
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        t = ((x - ax) * vx + (y - ay) * vy) / L2
        if t < -0.18 or t > 1.02:
            return False
        cx_t = ax + t * vx
        cy_t = ay + t * vy
        # Perpendicular radius swells slightly in middle like a woven belly basket
        t_clamped = max(0.0, min(1.0, t))
        ry_t = 3.6 + 1.8 * math.sin(math.pi * (0.18 + 0.72 * t_clamped))
        if t < 0:
            # Rounded basket base cap
            cap = 1.0 - (t / -0.18) ** 2
            ry_t *= math.sqrt(max(0.0, cap))
        dist = abs((x - cx_t) * (-vy) + (y - cy_t) * vx) / math.sqrt(L2)
        return dist <= ry_t

    basket_mask = make_mask(32, 32, in_basket_barrel)
    for y in range(32):
        for x in range(32):
            if not basket_mask[y][x]:
                continue
            if is_region_boundary(basket_mask, x, y, 32, 32):
                c.set_px(x, y, wd[0])
            else:
                cy_mid = 17.8 + ((x - 5.0) / 11.0) * 1.2
                ny = (y - cy_mid) / 5.0
                # Distinct 3/4 top plane vs shaded curved front-bottom side
                weave = ((x + (y % 2) * 2) % 4)
                rib = (x % 3 == 0)
                if ny < -0.32:
                    # Top plane lit from top-left
                    col = ced[6] if (weave < 2 and x < 12) else (ced[5] if not rib else ced[4])
                elif ny < 0.12:
                    col = ced[4] if weave < 2 else ced[3]
                elif ny < 0.52:
                    col = ced[3] if weave < 2 else ced[2]
                else:
                    col = ced[1] if weave < 2 else wd[2]
                c.set_px(x, y, col)

    # 4. Open braided basket rim & dark soil packed inside mouth (centered around 16.2, 19.0)
    rim_cx, rim_cy = 16.2, 19.0
    rim_rx, rim_ry = 4.5, 5.4

    def rim_dist2(x, y):
        # Slight 3/4 tilt on mouth ellipse
        dx = x - rim_cx
        dy = y - rim_cy
        rx_r = dx * 0.96 + dy * 0.28
        ry_r = -dx * 0.28 + dy * 0.96
        return (rx_r / rim_rx) ** 2 + (ry_r / rim_ry) ** 2

    rim_mask = make_mask(32, 32, lambda x, y: rim_dist2(x, y) <= 1.0)
    for y in range(32):
        for x in range(32):
            if not rim_mask[y][x]:
                continue
            d2 = rim_dist2(x, y)
            if is_region_boundary(rim_mask, x, y, 32, 32):
                c.set_px(x, y, wd[0])
            elif d2 >= 0.50:
                # Thick braided rim collar
                braid = (x + y) % 2 == 0
                if y < rim_cy - 1 and x < rim_cx + 2:
                    c.set_px(x, y, ced[6] if braid else ced[5])
                elif y < rim_cy + 2:
                    c.set_px(x, y, ced[4] if braid else ced[3])
                else:
                    c.set_px(x, y, ced[2] if braid else wd[2])
            else:
                # Dark soil inside basket mouth
                if d2 > 0.36:
                    c.set_px(x, y, sl[0])
                else:
                    clod = (x * 7 + y * 3) % 5
                    c.set_px(x, y, sl[3] if (clod == 0 and y < 19) else (sl[2] if clod < 3 else sl[1]))

    # 5. Spilled dark soil mound at the front (x=7..25, y=22..28)
    def in_spilled_soil(x, y):
        d1 = ((x - 16.5) / 8.8) ** 2 + ((y - 25.4) / 3.1) ** 2 <= 1.0
        d2 = ((x - 14.5) / 5.5) ** 2 + ((y - 23.2) / 2.4) ** 2 <= 1.0
        return d1 or d2

    soil_mask = make_mask(32, 32, in_spilled_soil)
    for y in range(32):
        for x in range(32):
            if not soil_mask[y][x]:
                continue
            if is_region_boundary(soil_mask, x, y, 32, 32):
                c.set_px(x, y, sl[0])
            else:
                clod = (x * 5 + y * 9) % 7
                if y <= 23 and x <= 18:
                    c.set_px(x, y, sl[3] if clod < 3 else sl[2])
                elif y <= 25:
                    c.set_px(x, y, sl[2] if clod < 4 else sl[1])
                else:
                    c.set_px(x, y, sl[1] if clod < 4 else sl[0])

    #Foreground foliage shoots emerging directly out of the planted basket mouth
    draw_pointed_leaf(c, 15, 17, 11, 13, 1.7, shade_shift=1)
    draw_pointed_leaf(c, 16, 17, 15, 11, 1.8, shade_shift=1)
    draw_pointed_leaf(c, 17, 18, 22, 14, 1.8, shade_shift=0)
    draw_pointed_leaf(c, 17, 19, 24, 19, 1.7, shade_shift=0)
    draw_pointed_leaf(c, 15, 19, 19, 22, 1.5, shade_shift=-1)

    # Extra crisp pointed leaves in upper canopy for 3/4 depth
    draw_pointed_leaf(c, 12, 8, 6, 6, 1.6, shade_shift=1)
    draw_pointed_leaf(c, 15, 7, 12, 2, 1.6, shade_shift=1)
    draw_pointed_leaf(c, 17, 7, 20, 2, 1.6, shade_shift=0)
    draw_pointed_leaf(c, 20, 9, 26, 7, 1.6, shade_shift=0)

    # 6. Thick braided basket handle resting against the soil at the front
    # Curves from lower-left rim (11, 21) forward across soil (16, 26.5) to right rim (21, 20)
    handle_samples = []
    p0 = (11.2, 21.2)
    p1 = (8.8, 26.8)
    p2 = (23.5, 27.2)
    p3 = (20.8, 20.0)
    for i in range(65):
        t = i / 64.0
        mt = 1.0 - t
        hx = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        hy = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        handle_samples.append((hx, hy))

    def in_front_handle(x, y):
        for hx, hy in handle_samples:
            if (x - hx) ** 2 + (y - hy) ** 2 <= 1.75 ** 2:
                return True
        return False

    handle_mask = make_mask(32, 32, in_front_handle)

    # Contact shadow crease directly under the handle on the soil
    for y in range(22, 30):
        for x in range(8, 25):
            if handle_mask[y][x] and y + 1 < 31 and not handle_mask[y + 1][x]:
                c.set_px(x, y + 1, ink[0])

    for y in range(18, 30):
        for x in range(7, 25):
            if not handle_mask[y][x]:
                continue
            if is_region_boundary(handle_mask, x, y, 32, 32):
                c.set_px(x, y, wd[0])
            else:
                # Top-lit braided rope handle highlights
                above_in = y > 0 and handle_mask[y - 1][x]
                below_in = y + 1 < 32 and handle_mask[y + 1][x]
                twist = (x + y) % 2 == 0
                if not above_in or (y <= 25 and x <= 18):
                    c.set_px(x, y, ced[6] if twist else ced[5])
                elif below_in:
                    c.set_px(x, y, ced[5] if twist else ced[4])
                else:
                    c.set_px(x, y, ced[3] if twist else ced[2])

    # 7. Spray of weeping pink fuchsia bells upward and outward
    # Pedicel stems + drooping bells placed cleanly across top, left, and right arches
    bells = [
        (4, 9, "large", -1),
        (9, 3, "medium", 0),
        (15, 2, "large", 0),
        (13, 8, "medium", 0),
        (21, 4, "large", 1),
        (27, 8, "large", 1),
        (25, 15, "medium", 1),
        (19, 11, "medium", 0),
        (2, 13, "bud", 0),
        (29, 13, "bud", 0),
    ]
    for bx, by, bsize, blean in bells:
        c.set_px(bx, max(0, by - 1), fol[2])
        draw_fuchsia_bell(c, bx, by, size=bsize, lean=blean)

    return c.img


def build_butterfly_bush():
    random.seed(202)
    c = PixelCanvas(32, 32)
    fol = PAL["foliage"]
    ink = PAL["ink"]
    pk = PAL["pink"]
    nv = PAL["navy"]
    rt = PAL["rooftile"]
    cn = PAL["concrete"]
    og = PAL["orange"]

    # 1. Soft opaque contact shadow under shrub skirt
    draw_ellipse_shadow(c, 15.5, 29.0, 10.5, 1.8, ink[0], fol[0])

    # 2. Rounded 3/4 green shrub core (x=6..25, y=12..25)
    shrub_puffs = [
        (11.0, 17.5, 5.2, 4.2),
        (15.5, 16.5, 5.6, 4.4),
        (20.0, 17.5, 5.2, 4.2),
        (9.5, 21.0, 5.0, 3.8),
        (15.5, 21.5, 6.2, 4.0),
        (21.5, 21.0, 5.0, 3.8),
    ]

    def in_shrub_core(x, y):
        for cx_p, cy_p, rx, ry in shrub_puffs:
            if ((x - cx_p) / rx) ** 2 + ((y - cy_p) / ry) ** 2 <= 1.0:
                return True
        return False

    shrub_mask = make_mask(32, 32, in_shrub_core)
    for y in range(32):
        for x in range(32):
            if not shrub_mask[y][x]:
                continue
            if is_region_boundary(shrub_mask, x, y, 32, 32):
                c.set_px(x, y, fol[0])
            else:
                # Top-left lit 3/4 shrub crown above darker lower front under-skirt
                light = (14.5 - x) * 0.08 + (16.5 - y) * 0.17
                bump = ((x * 5 + y * 3) % 4) * 0.08 - 0.12
                v = light + bump
                if v > 0.55:
                    c.set_px(x, y, fol[5])
                elif v > 0.18:
                    c.set_px(x, y, fol[4])
                elif v > -0.25:
                    c.set_px(x, y, fol[3])
                elif v > -0.65:
                    c.set_px(x, y, fol[2])
                else:
                    c.set_px(x, y, fol[1])

    # 3. Skirt of pointed leaves below (two overlapping tiers fanning outward & downward)
    upper_skirt = [
        (9, 18, 2, 20, 1.9, 1),
        (11, 18, 5, 23, 2.0, 1),
        (14, 18, 11, 24, 2.0, 0),
        (17, 18, 20, 24, 2.0, 0),
        (20, 18, 26, 23, 2.0, 0),
        (22, 18, 29, 20, 1.9, -1),
    ]
    for x0, y0, x1, y1, hw, sh in upper_skirt:
        draw_pointed_leaf(c, x0, y0, x1, y1, hw, shade_shift=sh)

    lower_skirt = [
        (8, 20, 3, 25, 2.0, 1),
        (11, 21, 6, 28, 2.1, 1),
        (13, 21, 11, 29, 2.1, 0),
        (16, 21, 16, 29, 2.2, 0),
        (19, 21, 21, 29, 2.1, 0),
        (21, 21, 25, 28, 2.1, -1),
        (23, 20, 28, 25, 2.0, -1),
    ]
    for x0, y0, x1, y1, hw, sh in lower_skirt:
        draw_pointed_leaf(c, x0, y0, x1, y1, hw, shade_shift=sh)

    # Pointed upper crown leaves framing the clear V-notches between spikes
    draw_pointed_leaf(c, 12, 15, 10, 11, 1.5, shade_shift=1)
    draw_pointed_leaf(c, 19, 15, 21, 11, 1.5, shade_shift=0)
    draw_pointed_leaf(c, 9, 16, 4, 16, 1.6, shade_shift=1)
    draw_pointed_leaf(c, 22, 16, 27, 16, 1.6, shade_shift=0)

    # 4. Three heavy purple flower cones bowing outward with clear V-notches between them
    def draw_purple_cone(p0, p1, p2, r_base, r_tip, nectar_pts):
        florets = []
        steps = 22
        for i in range(steps + 1):
            t = i / float(steps)
            mt = 1.0 - t
            bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            # Heavy plump cone profile: full near base/mid, tapering cleanly to tip
            r = r_tip + (r_base - r_tip) * ((1.0 - t) ** 0.72)
            # Tangent & normal for bumpy floret clusters along cone edge
            tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
            ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
            tl = max(0.001, math.hypot(tx, ty))
            nx, ny = -ty / tl, tx / tl
            florets.append((bx, by, r, t, nx, ny))
            if 0.08 < t < 0.85 and i % 3 == 1:
                side = 1 if (i // 3) % 2 == 0 else -1
                florets.append((bx + nx * side * r * 0.42, by + ny * side * r * 0.42, r * 0.68, t, nx, ny))

        def in_cone(x, y):
            for fx, fy, fr, _, _, _ in florets:
                if (x - fx) ** 2 + (y - fy) ** 2 <= fr * fr:
                    return True
            return False

        cone_mask = make_mask(32, 32, in_cone)

        # Cast subtle dark pocket shadow on shrub directly beneath cone base
        for y in range(11, 20):
            for x in range(2, 30):
                if cone_mask[y][x] and y + 1 < 32 and not cone_mask[y + 1][x]:
                    if c.get_px(x, y + 1)[3] == 255:
                        c.set_px(x, y + 1, fol[0])

        for y in range(32):
            for x in range(32):
                if not cone_mask[y][x]:
                    continue
                if is_region_boundary(cone_mask, x, y, 32, 32):
                    c.set_px(x, y, ink[0])
                else:
                    # Find nearest spine sample for 3D cylindrical/conical lighting
                    best_d = 999.0
                    rel_dx, rel_dy, best_r = 0.0, 0.0, 2.0
                    for fx, fy, fr, _, _, _ in florets[: steps + 1]:
                        d = math.hypot(x - fx, y - fy)
                        if d < best_d:
                            best_d = d
                            rel_dx = (x - fx) / max(1.0, fr)
                            rel_dy = (y - fy) / max(1.0, fr)
                            best_r = fr
                    # Top-left light on 3/4 cone cylinder + floret bump stipple
                    light = -(rel_dx * 0.58 + rel_dy * 0.72)
                    floret_tex = ((x * 3 + y * 5) % 4) * 0.14 - 0.18
                    val = light + floret_tex
                    if val > 0.52:
                        col = pk[4] if (x + y) % 2 == 0 else nv[5]
                    elif val > 0.22:
                        col = pk[3] if (x + y) % 2 == 0 else nv[4]
                    elif val > -0.08:
                        col = pk[2] if (x * 2 + y) % 2 == 0 else cn[1]
                    elif val > -0.38:
                        col = rt[1] if (x + y) % 2 == 0 else pk[1]
                    else:
                        col = ink[2] if best_r > 1.8 else ink[1]
                    c.set_px(x, y, col)

        for nx_p, ny_p in nectar_pts:
            if 0 <= nx_p < 32 and 0 <= ny_p < 32 and cone_mask[ny_p][nx_p]:
                if not is_region_boundary(cone_mask, nx_p, ny_p, 32, 32):
                    c.set_px(nx_p, ny_p, og[4])

    # Center cone (tall heavy panicle bowing slightly upper-right, leaving clear left & right notches)
    draw_purple_cone(
        p0=(15.5, 13.8),
        p1=(15.2, 6.2),
        p2=(17.5, 1.8),
        r_base=3.4,
        r_tip=1.0,
        nectar_pts=[(15, 10), (16, 6)],
    )

    # Left cone (heavy panicle arching up-left and bowing outward/downward to x=1..2)
    draw_purple_cone(
        p0=(9.8, 15.0),
        p1=(5.2, 8.2),
        p2=(1.6, 12.5),
        r_base=3.2,
        r_tip=1.0,
        nectar_pts=[(7, 12), (4, 10)],
    )

    # Right cone (heavy panicle arching up-right and bowing outward/downward to x=29..30)
    draw_purple_cone(
        p0=(21.2, 15.0),
        p1=(25.8, 8.4),
        p2=(29.5, 12.8),
        r_base=3.2,
        r_tip=1.0,
        nectar_pts=[(23, 12), (26, 11)],
    )

    # Small green calyx leaves cupping the base of each bowing spike
    c.set_px(10, 16, fol[4])
    c.set_px(11, 15, fol[5])
    c.set_px(15, 15, fol[4])
    c.set_px(16, 15, fol[3])
    c.set_px(20, 15, fol[4])
    c.set_px(21, 16, fol[3])

    return c.img


def build_cantaloupe_hammock_cart():
    random.seed(303)
    c = PixelCanvas(48, 32)
    wd = PAL["wood"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    kin = PAL["kinari"]
    brk = PAL["brick"]
    rt = PAL["rooftile"]
    og = PAL["orange"]
    st = PAL["straw"]
    ms = PAL["moss"]
    stl = PAL["steel"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    yl = PAL["yellow"]

    # 1. Soft opaque contact shadows under central wheel and low side support skids
    draw_ellipse_shadow(c, 23.5, 29.3, 8.2, 1.5, asp[0], pav[0])
    draw_ellipse_shadow(c, 9.5, 27.0, 3.2, 1.2, asp[0], pav[0])
    draw_ellipse_shadow(c, 37.5, 27.0, 3.2, 1.2, asp[0], pav[0])

    # 2. Under-frame wooden support skids & diagonal axle brackets
    # Left & right low wooden support feet under the handle posts
    for sx, lit_c, shd_c in ((8, wd[4], wd[2]), (37, wd[3], wd[1])):
        c.rect(sx, 20, sx + 2, 26, wd[0])
        c.vline(sx + 1, 20, 25, lit_c)
        c.set_px(sx + 1, 25, shd_c)

    # Axle struts running from cart side posts down to central wheel hub
    for x0, y0, x1, y1 in ((11, 20, 18, 25), (36, 20, 29, 25)):
        c.line(x0, y0, x1, y1, wd[2])
        c.line(x0, y0 - 1, x1, y1 - 1, wd[4])
        c.line(x0, y0 + 1, x1, y1 + 1, wd[0])

    # 3. Russet wheel visible beneath the sagging front edge (x=18..29, y=20..30)
    w_cx, w_cy = 23.0, 25.0
    w_rx, w_ry = 4.8, 5.0

    # 3/4 right-side tire tread thickness (2px shift to x+1.8)
    for y in range(19, 31):
        for x in range(18, 31):
            d_tread = ((x - (w_cx + 1.7)) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2
            if d_tread <= 1.0:
                if d_tread > 0.72:
                    c.set_px(x, y, brk[0])
                else:
                    c.set_px(x, y, brk[2] if y % 2 == 0 else brk[1])

    # Front 3/4 russet wheel rim, spokes, and hub
    wheel_mask = make_mask(
        48, 32, lambda x, y: ((x - w_cx) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2 <= 1.0
    )
    for y in range(19, 31):
        for x in range(17, 30):
            if not wheel_mask[y][x]:
                continue
            d2 = ((x - w_cx) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2
            if is_region_boundary(wheel_mask, x, y, 48, 32):
                c.set_px(x, y, brk[0])
            elif d2 >= 0.42:
                # Russet wooden wheel rim lit from top-left
                if x <= w_cx and y <= w_cy + 1:
                    c.set_px(x, y, rt[4] if (x + y) % 2 == 0 else brk[5])
                elif x <= w_cx + 2 and y <= w_cy + 3:
                    c.set_px(x, y, brk[4])
                else:
                    c.set_px(x, y, brk[3] if (x + y) % 2 == 0 else brk[2])
            else:
                # Recessed wheel interior + russet spokes
                dx, dy = x - int(w_cx), y - int(w_cy)
                if dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    c.set_px(x, y, brk[4] if dx <= 0 else brk[2])
                else:
                    c.set_px(x, y, brk[0])

    # Wheel hub
    c.rect(22, 25, 24, 26, stl[1])
    c.set_px(22, 25, stl[5])
    c.set_px(23, 25, stl[3])

    # 4. Back rails of the two low cart handles + back canvas hammock pocket
    def draw_wood_bar(x1, y1, x2, y2, top_col, side_col):
        # 3px thick wooden beam with wood[0] outline, lit top plane, and shaded front face
        pts_len = max(abs(x2 - x1), abs(y2 - y1), 1)
        for i in range(pts_len + 1):
            t = i / float(pts_len)
            bx = int(round(x1 + t * (x2 - x1)))
            by = int(round(y1 + t * (y2 - y1)))
            c.set_px(bx, by - 1, wd[0])
            c.set_px(bx, by, top_col)
            c.set_px(bx, by + 1, side_col)
            c.set_px(bx, by + 2, wd[0])

    # Back handle rails (left & right)
    draw_wood_bar(4, 12, 12, 12, wd[6], wd[4])
    draw_wood_bar(35, 12, 43, 12, wd[5], wd[3])
    c.vline(3, 11, 14, wd[0])
    c.vline(44, 11, 14, wd[0])

    # Angled end grip dowels connecting back rails to front rails (3/4 loop handles)
    for i in range(7):
        t = i / 6.0
        # Left grip bar from (4, 12) down-left to (2, 18)
        lx = int(round(4.0 - 2.0 * t))
        ly = int(round(12.0 + 6.0 * t))
        c.set_px(lx - 1, ly, wd[0])
        c.set_px(lx, ly, ced[6] if i < 4 else ced[5])
        c.set_px(lx + 1, ly, ced[4])
        c.set_px(lx + 2, ly, wd[0])

        # Right grip bar from (43, 12) down-right to (45, 18)
        rx = int(round(43.0 + 2.0 * t))
        ry = int(round(12.0 + 6.0 * t))
        c.set_px(rx - 2, ry, wd[0])
        c.set_px(rx - 1, ry, ced[5] if i < 4 else ced[4])
        c.set_px(rx, ry, wd[3])
        c.set_px(rx + 1, ry, wd[0])

    # Deep canvas sling back rim & shadowed interior pocket (x=11..36, y=10..17)
    for x in range(11, 37):
        u = (x - 23.5) / 12.5
        y_back = int(round(10.2 + 1.4 * (1.0 - u * u)))
        c.set_px(x, y_back, crm[0])
        c.set_px(x, y_back + 1, crm[4] if x < 24 else crm[3])
        for y in range(y_back + 2, 18):
            c.set_px(x, y, kin[1] if x > 24 else crm[1])

    # Spreader bars on left (12,10 -> 10,18) and right (35,10 -> 37,18) framing the sling
    for i in range(9):
        t = i / 8.0
        lx = int(round(12.0 - 2.0 * t))
        ly = 10 + i
        c.set_px(lx - 1, ly, wd[0])
        c.set_px(lx, ly, wd[6])
        c.set_px(lx + 1, ly, wd[4])
        c.set_px(lx + 2, ly, wd[0])

        rx = int(round(35.0 + 2.0 * t))
        ry = 10 + i
        c.set_px(rx - 2, ry, wd[0])
        c.set_px(rx - 1, ry, wd[5])
        c.set_px(rx, ry, wd[3])
        c.set_px(rx + 1, ry, wd[0])

    # 5. One large ribbed cantaloupe melon sitting deep inside the sling (x=14..33, y=2..19)
    m_cx, m_cy = 23.5, 10.6
    m_rx, m_ry = 9.7, 8.4
    pitch = math.radians(38.0)
    cos_p, sin_p = math.cos(pitch), math.sin(pitch)

    melon_meta = {}
    melon_mask = [[False] * 48 for _ in range(32)]

    for y in range(1, 21):
        for x in range(13, 35):
            nx = (x - m_cx) / m_rx
            ny = (y - m_cy) / m_ry
            r2 = nx * nx + ny * ny
            if r2 > 1.06:
                continue
            sz = math.sqrt(max(0.0, 1.0 - min(1.0, r2)))
            # Rotate into melon object space where north pole (stem crown) tilts toward viewer in 3/4 view
            obj_x = nx
            obj_y = ny * cos_p + sz * sin_p
            obj_z = -ny * sin_p + sz * cos_p
            # Pole is along -obj_y (top of melon tilted 38 deg forward -> screen y ~ 5.4)
            lon = math.atan2(obj_x, obj_z)
            pole_dist = math.hypot(obj_x, obj_z)
            # 10 meridian ribs around circumference
            rib_wave = abs(math.sin(5.0 * lon))
            # Scalloped lobe bulge between recessed rib grooves
            r_lim = 0.96 + 0.055 * rib_wave
            if r2 <= r_lim * r_lim:
                melon_mask[y][x] = True
                melon_meta[(x, y)] = (nx, ny, sz, rib_wave, pole_dist, obj_y)

    for y in range(1, 21):
        for x in range(13, 35):
            if not melon_mask[y][x]:
                continue
            nx, ny, sz, rib_wave, pole_dist, obj_y = melon_meta[(x, y)]
            if is_region_boundary(melon_mask, x, y, 48, 32):
                c.set_px(x, y, og[0] if (nx < 0.25 and ny < 0.35) else st[0])
                continue

            # Top-left 3/4 directional sunlight
            ndotl = (-0.56 * nx - 0.62 * ny + 0.55 * sz)
            is_groove = (rib_wave < 0.24 and pole_dist > 0.18)
            is_scar = (pole_dist <= 0.18 and obj_y < 0)

            if is_scar:
                c.set_px(x, y, ms[1] if pole_dist < 0.11 else st[2])
            elif is_groove:
                # Recessed olive-tan cantaloupe rib crease
                if ndotl > 0.45:
                    c.set_px(x, y, ms[3])
                elif ndotl > 0.08:
                    c.set_px(x, y, ms[2])
                elif ndotl > -0.25:
                    c.set_px(x, y, st[1])
                else:
                    c.set_px(x, y, ms[1])
            else:
                # Plump golden-ochre cantaloupe lobe with pale straw netted rind texture
                net = ((x * 3 + y * 5) % 4 == 0) or ((x - y) % 5 == 0)
                if ndotl > 0.62:
                    c.set_px(x, y, st[5] if net else og[5])
                elif ndotl > 0.34:
                    c.set_px(x, y, st[4] if net else og[4])
                elif ndotl > 0.04:
                    c.set_px(x, y, st[3] if net else og[3])
                elif ndotl > -0.28:
                    c.set_px(x, y, st[2] if net else og[2])
                else:
                    c.set_px(x, y, og[1])

    # Crisp curly woody-green cantaloupe stem stub on the 3/4 top crown
    c.set_px(23, 5, ms[1])
    c.set_px(24, 5, st[1])
    c.set_px(23, 4, ms[3])
    c.set_px(22, 4, ms[4])
    c.set_px(22, 3, ms[0])
    c.set_px(21, 4, ms[0])

    # 6. Deep canvas sling front wall & sagging front edge (x=10..37, y=13..23)
    # Leaves y=24..30 of the russet wheel clearly visible directly beneath the sag!
    def sling_bounds(x):
        u = (x - 23.5) / 13.0
        u2 = min(1.0, u * u)
        y_top = 13.4 + 3.6 * (1.0 - u2)
        y_bot = 17.6 + 5.4 * (1.0 - u2)
        return y_top, y_bot

    def in_front_sling(x, y):
        if x < 10 or x > 37:
            return False
        yt, yb = sling_bounds(x)
        return int(round(yt)) <= y <= int(round(yb))

    sling_mask = make_mask(48, 32, in_front_sling)
    for y in range(12, 25):
        for x in range(10, 38):
            if not sling_mask[y][x]:
                continue
            yt, yb = sling_bounds(x)
            y_top_i = int(round(yt))
            y_bot_i = int(round(yb))

            if y == y_bot_i or x in (10, 37):
                c.set_px(x, y, crm[0])
            elif y == y_top_i:
                # Crisp dark canvas lip cradling the melon
                c.set_px(x, y, crm[0] if x > 27 else crm[1])
            elif y == y_bot_i - 1:
                # Thick rolled sagging front canvas hem highlight
                if x < 22:
                    c.set_px(x, y, crm[6])
                elif x < 29:
                    c.set_px(x, y, crm[5])
                else:
                    c.set_px(x, y, crm[3])
            else:
                # Deep canvas pouch shading + diagonal tension folds pulling toward corners
                fold_l = abs((y - 15) - 0.55 * (x - 12)) < 0.75 and x < 22
                fold_r = abs((y - 15) - 0.55 * (35 - x)) < 0.75 and x > 25
                if fold_l:
                    c.set_px(x, y, crm[5])
                elif fold_r:
                    c.set_px(x, y, crm[2])
                else:
                    light = (24.0 - x) * 0.07 + (19.5 - y) * 0.14
                    if light > 0.55:
                        c.set_px(x, y, crm[5])
                    elif light > 0.12:
                        c.set_px(x, y, crm[4])
                    elif light > -0.35:
                        c.set_px(x, y, crm[3])
                    else:
                        c.set_px(x, y, crm[2] if y < y_bot_i - 2 else crm[1])

    # 7. Front rails of the two low cart handles + brass corner grommets
    draw_wood_bar(2, 18, 10, 18, wd[6], wd[3])
    draw_wood_bar(37, 18, 45, 18, wd[5], wd[2])
    c.vline(1, 17, 20, wd[0])
    c.vline(46, 17, 20, wd[0])

    # Brass/gold sling rivets at front spreader corners
    c.set_px(11, 16, yl[4])
    c.set_px(36, 16, yl[3])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-weeping-fuchsia-basket", (32, 32), build_weeping_fuchsia_basket()),
        ("fa-garden-butterfly-bush", (32, 32), build_butterfly_bush()),
        ("fa-garden-cantaloupe-hammock-cart", (48, 32), build_cantaloupe_hammock_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()