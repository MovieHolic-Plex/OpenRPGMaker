import math
import os
import pathlib
import random
import sys
from PIL import Image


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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x, y, col):
        ix = int(x)
        iy = int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def line(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def ellipse_mask(w, h, cx, cy, rx, ry, angle_deg=0.0):
    pts = set()
    rad = math.radians(angle_deg)
    ca = math.cos(rad)
    sa = math.sin(rad)
    x_min = max(0, int(math.floor(cx - max(rx, ry) - 1)))
    x_max = min(w - 1, int(math.ceil(cx + max(rx, ry) + 1)))
    y_min = max(0, int(math.floor(cy - max(rx, ry) - 1)))
    y_max = min(h - 1, int(math.ceil(cy + max(rx, ry) + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - cy
            ux = dx * ca + dy * sa
            uy = -dx * sa + dy * ca
            if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    return (x, y)


def quad_tangent(p0, p1, p2, t):
    dx = 2.0 * (1.0 - t) * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    dy = 2.0 * (1.0 - t) * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    ln = math.hypot(dx, dy)
    if ln < 1e-6:
        return (0.0, -1.0)
    return (dx / ln, dy / ln)


def mask_outline(mask, w, h):
    out = set()
    for x, y in mask:
        if (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            out.add((x, y))
    return out


def draw_soil_pad(canvas, cx, cy, rx, ry, shadow_rx, rng):
    soil = PAL["soil"]
    mask = ellipse_mask(canvas.w, canvas.h, cx, cy, rx, ry)
    out = mask_outline(mask, canvas.w, canvas.h)
    for x, y in mask:
        if (x, y) in out:
            canvas.put(x, y, soil[0])
            continue
        nx = ((x + 0.5) - cx) / rx
        ny = ((y + 0.5) - cy) / ry
        in_core_shadow = (((x + 0.5) - (cx + 0.5)) / shadow_rx) ** 2 + (
            ((y + 0.5) - (cy - 0.1)) / (ry * 0.65)
        ) ** 2 <= 1.0
        if in_core_shadow:
            canvas.put(x, y, soil[0])
        else:
            lit = -0.55 * nx - 0.45 * ny + (rng.random() - 0.5) * 0.28
            if lit > 0.25:
                canvas.put(x, y, soil[3])
            elif lit > -0.1:
                canvas.put(x, y, soil[2])
            else:
                canvas.put(x, y, soil[1])


def draw_cardoon_frond(canvas, p0, p1, p2, max_r, teeth, shade_shift):
    midori = PAL["midori"]
    w, h = canvas.w, canvas.h
    mask = set()
    spine_samples = []
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        bx, by = quad_bezier(p0, p1, p2, t)
        tx, ty = quad_tangent(p0, p1, p2, t)
        spine_samples.append((t, bx, by, tx, ty))
        env = math.sin(math.pi * (t ** 0.72))
        r = max(0.75, 1.05 * (1.0 - t) + max_r * env)
        mask |= ellipse_mask(w, h, bx, by, r, r)

    for tk, side_scale, reach in teeth:
        bx, by = quad_bezier(p0, p1, p2, tk)
        tx, ty = quad_tangent(p0, p1, p2, tk)
        nx, ny = -ty, tx
        for sgn in (-1.0, 1.0):
            tip_x = bx + sgn * nx * reach * side_scale + tx * (reach * 0.55)
            tip_y = by + sgn * ny * reach * side_scale + ty * (reach * 0.55)
            sub = 12
            for j in range(sub + 1):
                u = j / sub
                lx = bx + (tip_x - bx) * u
                ly = by + (tip_y - by) * u
                lr = max(0.58, 1.45 * (1.0 - 0.62 * u))
                mask |= ellipse_mask(w, h, lx, ly, lr, lr)

    out = mask_outline(mask, w, h)
    for x, y in mask:
        if (x, y) in out:
            canvas.put(x, y, midori[0])
            continue
        px_c = x + 0.5
        py_c = y + 0.5
        best_d = 999.0
        best_t = 0.0
        best_side = 0.0
        for t, bx, by, tx, ty in spine_samples:
            d = math.hypot(px_c - bx, py_c - by)
            if d < best_d:
                best_d = d
                best_t = t
                nx, ny = -ty, tx
                best_side = (px_c - bx) * nx + (py_c - by) * ny

        if best_d <= 0.78 and best_t < 0.84:
            rib_idx = min(7, max(4, 6 + shade_shift))
            canvas.put(x, y, midori[rib_idx])
        else:
            global_light = (15.5 - px_c) * 0.06 + (12.0 - py_c) * 0.07
            fold_light = 0.45 if best_side < 0 else -0.35
            raw = 3.8 + global_light + fold_light + shade_shift
            idx = max(1, min(6, int(round(raw))))
            canvas.put(x, y, midori[idx])


def make_cardoon_blancher():
    rng = random.Random(101)
    c = PixelCanvas(32, 48)
    soil = PAL["soil"]
    straw = PAL["straw"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    midori = PAL["midori"]

    # 1. Rooted soil mound and opaque contact shadow
    draw_soil_pad(c, 15.5, 43.2, 10.8, 3.3, 7.6, rng)
    for px_x, px_y, s_idx in [
        (8, 42, 4), (9, 42, 3), (11, 43, 4), (12, 44, 3),
        (19, 44, 2), (21, 43, 2), (23, 42, 1),
    ]:
        c.put(px_x, px_y, soil[s_idx])

    # 2. Back rim of open straw collar (3/4 top opening)
    back_rim = ellipse_mask(32, 48, 15.5, 22.0, 7.6, 2.7)
    back_out = mask_outline(back_rim, 32, 48)
    for x, y in back_rim:
        if (x, y) in back_out:
            c.put(x, y, straw[0])
        else:
            c.put(x, y, straw[1] if x > 15 else straw[2])

    # 3. Back broad toothed cardoon fronds bursting out of top
    draw_cardoon_frond(
        c, (13.0, 14.5), (9.5, 7.5), (5.0, 2.0), 2.3,
        [(0.30, 1.0, 3.0), (0.56, 1.0, 2.8), (0.80, 0.9, 2.1)], -1
    )
    draw_cardoon_frond(
        c, (17.5, 14.5), (21.5, 8.0), (26.5, 3.5), 2.3,
        [(0.30, 1.0, 3.0), (0.56, 1.0, 2.7), (0.80, 0.9, 2.0)], -2
    )
    draw_cardoon_frond(
        c, (15.8, 13.5), (16.5, 7.0), (18.5, 1.8), 2.5,
        [(0.32, 1.0, 3.1), (0.58, 1.0, 2.8), (0.82, 0.85, 2.0)], 0
    )

    # 4. Side arching plumes & front-side cascading toothed fronds
    draw_cardoon_frond(
        c, (11.5, 16.0), (6.5, 9.5), (2.2, 11.2), 2.4,
        [(0.28, 1.0, 3.1), (0.55, 1.0, 2.9), (0.80, 0.85, 2.1)], 1
    )
    draw_cardoon_frond(
        c, (19.8, 16.0), (25.0, 10.0), (29.2, 12.2), 2.4,
        [(0.28, 1.0, 3.1), (0.55, 1.0, 2.8), (0.80, 0.85, 2.1)], -1
    )
    draw_cardoon_frond(
        c, (11.2, 17.5), (6.8, 15.8), (3.2, 19.5), 2.1,
        [(0.34, 1.0, 2.7), (0.65, 0.95, 2.3)], 1
    )
    draw_cardoon_frond(
        c, (20.2, 17.5), (24.5, 16.2), (28.0, 20.2), 2.1,
        [(0.34, 1.0, 2.7), (0.65, 0.95, 2.3)], -1
    )

    # 5. Tall sheaf of ribbed ivory cardoon stalks emerging from open sleeve
    stalk_specs = [
        (10.5, 9.5, 14, 24, [0, 5, 4]),
        (12.8, 11.8, 12, 25, [1, 6, 5, 4]),
        (15.5, 15.3, 11, 25, [1, 6, 5, 4, 3]),
        (18.0, 18.8, 12, 25, [1, 4, 3, 2]),
        (20.2, 21.2, 14, 24, [1, 3, 2, 0]),
    ]
    sheaf_mask = set()
    stalk_shade = {}
    for x_bot, x_top, y_top, y_bot, cols in stalk_specs:
        w_stalk = len(cols)
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / max(1, (y_bot - y_top))
            cx_s = x_top + (x_bot - x_top) * t
            left_x = int(round(cx_s - w_stalk * 0.5))
            for k, c_idx in enumerate(cols):
                px_x = left_x + k
                if 0 <= px_x < 32 and 0 <= y < 48:
                    sheaf_mask.add((px_x, y))
                    stalk_shade[(px_x, y)] = c_idx

    sheaf_out = mask_outline(sheaf_mask, 32, 48)
    for (x, y) in sheaf_mask:
        if (x, y) in sheaf_out and (x <= 10 or x >= 21 or y <= 12):
            c.put(x, y, cream[0])
        else:
            c.put(x, y, cream[stalk_shade[(x, y)]])

    # Central forward-tilted top-plane frond rising directly from center ivory stalk
    draw_cardoon_frond(
        c, (14.8, 12.8), (13.2, 7.8), (11.2, 3.8), 2.3,
        [(0.32, 1.0, 2.8), (0.62, 0.95, 2.4)], 1
    )
    # Blend ivory stalk ribs cleanly into central frond base
    c.line(14, 15, 14, 12, cream[6])
    c.line(15, 16, 15, 13, cream[5])
    c.put(13, 11, midori[7])

    # 6. Cinched straw sleeve (front 3/4 cylindrical face & flaring rooted skirt)
    sleeve_mask = set()
    half_widths = {}
    front_lip_y = {}
    for x in range(7, 25):
        dx = (x - 15.5) / 7.5
        if abs(dx) <= 1.0:
            front_lip_y[x] = int(round(22.6 + 2.1 * (1.0 - dx * dx)))
        else:
            front_lip_y[x] = 23

    for y in range(22, 44):
        if y <= 27:
            t = (y - 22) / 5.0
            hw = 7.3 - 1.6 * math.sin(0.5 * math.pi * t)
        elif y <= 31:
            t = (y - 27) / 4.0
            hw = 5.7 + 0.9 * math.sin(math.pi * t)
        elif y <= 36:
            t = (y - 31) / 5.0
            hw = 6.3 - 0.7 * math.sin(0.5 * math.pi * t)
        else:
            t = (y - 36) / 7.0
            hw = 5.6 + 2.1 * t
        half_widths[y] = hw
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            lip = front_lip_y.get(x, 23)
            # Ragged straw skirt hem at y=42..43
            bot_lim = 42 + ((x * 7 + 3) % 2)
            if lip <= y <= bot_lim:
                sleeve_mask.add((x, y))

    sleeve_out = mask_outline(sleeve_mask, 32, 48)
    for x, y in sleeve_mask:
        if (x, y) in sleeve_out:
            # Front top collar lip gets crisp dark inner edge with bright straw below it
            c.put(x, y, straw[0])
            continue
        hw = half_widths[y]
        nx = (x - 15.5) / max(1.0, hw)
        reed_id = (x + (1 if y > 31 else 0)) % 3
        reed_mod = 0.45 if reed_id == 0 else (-0.35 if reed_id == 2 else 0.05)

        # Cinch compression shadow right next to twine bands (y~27, y~36)
        cinch_y1 = 27 + (1 if 13 <= x <= 18 else 0)
        cinch_y2 = 36 + (1 if 13 <= x <= 18 else 0)
        pinch_dark = -0.75 if (abs(y - cinch_y1) == 1 or abs(y - cinch_y2) == 1) else 0.0

        lip = front_lip_y.get(x, 23)
        lip_boost = 0.85 if y == lip + 1 else 0.0

        val = 3.3 - 1.9 * nx + reed_mod + pinch_dark + lip_boost
        if (x * 13 + y * 5) % 17 == 0:
            val -= 0.7
        idx = max(1, min(5, int(round(val))))
        c.put(x, y, straw[idx])

    # 7. Two curved 3/4 twine cinch bands + front knots
    for base_y in (27, 36):
        hw = half_widths[base_y]
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            cy_band = base_y + (1 if 12 <= x <= 19 else 0)
            nx = (x - 15.5) / max(1.0, hw)
            if x == x0 or x == x1:
                c.put(x, cy_band, wood[0])
                c.put(x, cy_band + 1, wood[0])
            else:
                top_idx = 5 if nx < -0.2 else (4 if nx < 0.35 else 2)
                bot_idx = 2 if nx < 0.1 else 1
                c.put(x, cy_band, wood[top_idx])
                c.put(x, cy_band + 1, wood[bot_idx])
        # Knot and short hanging tail
        kx = 14 if base_y == 27 else 15
        ky = base_y + 1
        c.put(kx, ky, wood[5])
        c.put(kx + 1, ky, wood[3])
        c.put(kx, ky + 1, wood[4])
        c.put(kx + 1, ky + 2, wood[1])
        c.put(kx - 1, ky + 2, wood[2])

    return c.img


def draw_sprout_bud(canvas, cx, cy, is_left_side):
    foliage = PAL["foliage"]
    mask = ellipse_mask(canvas.w, canvas.h, cx, cy, 2.55, 2.1)
    out = mask_outline(mask, canvas.w, canvas.h)
    for x, y in mask:
        if (x, y) in out:
            canvas.put(x, y, foliage[0])
            continue
        dx = (x + 0.5) - cx
        dy = (y + 0.5) - cy
        lit = -0.65 * dx - 0.75 * dy + (0.45 if is_left_side else -0.15)
        if lit > 0.85:
            idx = 6
        elif lit > 0.25:
            idx = 5
        elif lit > -0.35:
            idx = 4
        elif lit > -0.95:
            idx = 3
        else:
            idx = 2
        canvas.put(x, y, foliage[idx])

    # Crisp wrapped leaf-fold crease inside each Brussels sprout
    ix = int(round(cx))
    iy = int(round(cy))
    canvas.put(ix, iy + 1, foliage[2])
    canvas.put(ix + 1, iy, foliage[2 if not is_left_side else 3])
    canvas.put(ix - 1, iy - 1, foliage[6 if is_left_side else 5])


def draw_umbrella_leaf(canvas, p_hub, p_mid, p_tip, rx, ry, angle_deg, shade_bias):
    teal = PAL["teal"]
    w, h = canvas.w, canvas.h
    cx = p_tip[0] * 0.65 + p_mid[0] * 0.35
    cy = p_tip[1] * 0.65 + p_mid[1] * 0.35
    mask = ellipse_mask(w, h, cx, cy, rx, ry, angle_deg)

    # Short petiole stem connecting hub to leaf blade
    for i in range(14):
        t = i / 13.0
        bx, by = quad_bezier(p_hub, p_mid, (cx, cy), t)
        mask |= ellipse_mask(w, h, bx, by, 1.15, 1.05)

    out = mask_outline(mask, w, h)
    for x, y in mask:
        if (x, y) in out:
            canvas.put(x, y, teal[0])
            continue
        px_c = x + 0.5
        py_c = y + 0.5
        # Distance from petiole/midrib line
        vx = p_tip[0] - p_hub[0]
        vy = p_tip[1] - p_hub[1]
        vlen = max(1e-5, math.hypot(vx, vy))
        proj = ((px_c - p_hub[0]) * vx + (py_c - p_hub[1]) * vy) / (vlen * vlen)
        proj_clamped = max(0.0, min(0.86, proj))
        rib_x = p_hub[0] + vx * proj_clamped
        rib_y = p_hub[1] + vy * proj_clamped
        d_rib = math.hypot(px_c - rib_x, py_c - rib_y)

        if d_rib <= 0.72 and proj < 0.82:
            v_idx = min(5, max(3, 4 + (1 if shade_bias >= 0 else 0)))
            canvas.put(x, y, teal[v_idx])
        else:
            lit = (15.5 - px_c) * 0.08 + (8.0 - py_c) * 0.12 + shade_bias * 0.65
            idx = max(1, min(5, int(round(2.9 + lit))))
            canvas.put(x, y, teal[idx])


def make_brussels_sprout_stalk():
    rng = random.Random(202)
    c = PixelCanvas(32, 32)
    soil = PAL["soil"]
    moss = PAL["moss"]
    teal = PAL["teal"]

    # 1. Ground soil mound and contact shadow
    draw_soil_pad(c, 15.5, 28.4, 8.8, 2.3, 6.2, rng)
    c.put(9, 28, soil[4])
    c.put(11, 29, soil[3])
    c.put(20, 29, soil[2])

    # 2. Thick upright woody-green stalk
    stalk_mask = set()
    for y in range(11, 29):
        hw = 3.2 if y < 25 else (3.6 if y < 27 else 4.2)
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            stalk_mask.add((x, y))

    stalk_out = mask_outline(stalk_mask, 32, 32)
    for x, y in stalk_mask:
        if (x, y) in stalk_out:
            c.put(x, y, moss[0])
        elif y <= 13:
            # Deep umbrella cast shadow on upper stalk neck
            c.put(x, y, moss[1] if x < 16 else moss[0])
        else:
            nx = (x - 15.5) / 3.2
            if nx < -0.35:
                idx = 4
            elif nx < 0.15:
                idx = 3
            elif nx < 0.55:
                idx = 2
            else:
                idx = 1
            # Subtle horizontal node scar rings
            if y in (16, 20, 24) and 14 <= x <= 17:
                idx = max(1, idx - 1)
            elif y in (17, 21, 25) and 14 <= x <= 16:
                idx = min(5, idx + 1)
            c.put(x, y, moss[idx])

    # 3. Two staggered vertical rows of plump green sprouts (drawn bottom-to-top for 3/4 overlap)
    sprouts = [
        (18.8, 26.7, False),
        (12.1, 25.3, True),
        (19.3, 23.1, False),
        (11.6, 21.6, True),
        (19.5, 19.4, False),
        (11.5, 17.9, True),
        (19.1, 15.7, False),
        (11.9, 14.2, True),
    ]
    for sx, sy, is_left in sprouts:
        draw_sprout_bud(c, sx, sy, is_left)

    # 4. Loose umbrella of blue-green leaves (3/4 top plane rosette)
    hub = (15.5, 6.5)
    # Back triplet of leaves
    draw_umbrella_leaf(c, hub, (15.5, 4.2), (15.5, 2.2), 4.3, 2.5, 0.0, 0.2)
    draw_umbrella_leaf(c, hub, (11.0, 4.8), (6.0, 3.6), 4.6, 2.6, 18.0, 0.9)
    draw_umbrella_leaf(c, hub, (20.0, 4.8), (25.0, 3.8), 4.6, 2.6, -18.0, -0.4)

    # Outer drooping left & right umbrella leaves with loose petiole gaps
    draw_umbrella_leaf(c, (13.5, 7.0), (8.5, 8.2), (3.6, 10.6), 4.6, 2.8, -24.0, 0.8)
    draw_umbrella_leaf(c, (17.5, 7.0), (22.5, 8.4), (27.4, 11.2), 4.6, 2.8, 24.0, -0.7)

    # Front-left and front-right broad cupped canopy leaves
    draw_umbrella_leaf(c, (14.5, 7.0), (11.8, 8.8), (10.2, 10.6), 3.9, 2.7, -15.0, 0.5)
    draw_umbrella_leaf(c, (16.5, 7.0), (19.2, 9.0), (20.8, 11.0), 3.9, 2.7, 15.0, -0.3)

    # Rosette center crown detail
    c.put(15, 6, teal[5])
    c.put(16, 6, teal[4])
    c.put(15, 7, teal[4])
    c.put(16, 7, teal[2])
    c.put(14, 6, teal[5])

    return c.img


def draw_kohlrabi_stalk_and_leaf(canvas, p0, p1, p2, stalk_r, blade_specs, shade_bias):
    midori = PAL["midori"]
    w, h = canvas.w, canvas.h
    stalk_mask = set()
    stalk_pts = []
    for i in range(25):
        t = i / 24.0
        bx, by = quad_bezier(p0, p1, p2, t)
        stalk_pts.append((t, bx, by))
        r = stalk_r * (1.0 - 0.18 * t)
        stalk_mask |= ellipse_mask(w, h, bx, by, r, r)

    blade_mask = set()
    for cx, cy, rx, ry, ang in blade_specs:
        blade_mask |= ellipse_mask(w, h, cx, cy, rx, ry, ang)

    full_mask = stalk_mask | blade_mask
    out = mask_outline(full_mask, w, h)

    # Midrib target inside leaf blade
    main_cx, main_cy = blade_specs[0][0], blade_specs[0][1]
    rib_tip_x = p2[0] + (main_cx - p2[0]) * 1.35
    rib_tip_y = p2[1] + (main_cy - p2[1]) * 1.35

    for x, y in full_mask:
        if (x, y) in out:
            canvas.put(x, y, midori[0])
            continue
        px_c = x + 0.5
        py_c = y + 0.5
        if (x, y) in stalk_mask and (x, y) not in blade_mask:
            # Thick cylindrical petiole shading (bright pale-green top ridge)
            best_by = py_c
            for _, bx, by in stalk_pts:
                if abs(px_c - bx) < 1.8:
                    best_by = by
                    break
            if py_c <= best_by + 0.15:
                canvas.put(x, y, midori[min(7, 6 + max(0, shade_bias))])
            else:
                canvas.put(x, y, midori[max(2, 4 + shade_bias)])
        else:
            # Leaf blade surface + central vein
            vx = rib_tip_x - p2[0]
            vy = rib_tip_y - p2[1]
            vlen = max(1e-5, math.hypot(vx, vy))
            proj = max(0.0, min(0.85, ((px_c - p2[0]) * vx + (py_c - p2[1]) * vy) / (vlen * vlen)))
            rx_p = p2[0] + vx * proj
            ry_p = p2[1] + vy * proj
            if math.hypot(px_c - rx_p, py_c - ry_p) <= 0.72:
                canvas.put(x, y, midori[min(7, 6 + max(0, shade_bias))])
            else:
                lit = (14.0 - px_c) * 0.05 + (10.0 - py_c) * 0.08 + shade_bias * 0.7
                idx = max(2, min(6, int(round(4.1 + lit))))
                canvas.put(x, y, midori[idx])


def make_kohlrabi():
    rng = random.Random(303)
    c = PixelCanvas(32, 32)
    soil = PAL["soil"]
    kinari = PAL["kinari"]
    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    ink = PAL["ink"]
    white = PAL["white"]

    # 1. Soil pad and opaque dark contact shadow directly below bulb
    draw_soil_pad(c, 15.5, 28.3, 9.2, 2.2, 5.4, rng)
    c.put(8, 28, soil[4])
    c.put(10, 29, soil[3])
    c.put(21, 29, soil[2])

    # 2. Narrow taproot holding the violet bulb clearly above the soil (y=23..28)
    root_pixels = [
        (14, 23, pink[0]), (15, 23, pink[1]), (16, 23, kinari[2]), (17, 23, pink[0]),
        (14, 24, kinari[0]), (15, 24, kinari[3]), (16, 24, kinari[2]), (17, 24, kinari[0]),
        (14, 25, kinari[0]), (15, 25, kinari[3]), (16, 25, kinari[0]),
        (14, 26, kinari[0]), (15, 26, kinari[2]), (16, 26, kinari[0]),
        (14, 27, soil[0]), (15, 27, kinari[1]), (16, 27, soil[0]),
        (13, 27, kinari[1]), (17, 28, kinari[0]), (15, 28, soil[0]),
    ]
    for rx_p, ry_p, col in root_pixels:
        c.put(rx_p, ry_p, col)

    # 3. Stalk 1 (HIGHEST height: attaches on upper-left-back side at y=13)
    draw_kohlrabi_stalk_and_leaf(
        c,
        (11.0, 13.0),
        (8.6, 9.5),
        (7.0, 6.8),
        1.65,
        [
            (5.6, 4.4, 4.5, 2.7, 18.0),
            (3.0, 5.5, 2.3, 1.8, 10.0),
            (8.2, 3.3, 2.4, 1.7, 25.0),
        ],
        1,
    )

    # 4. Round violet kohlrabi bulb sitting above the soil (y=11..23, x=8..23)
    bulb_cx, bulb_cy = 15.5, 17.1
    bulb_rx, bulb_ry = 7.3, 6.1
    bulb_mask = ellipse_mask(32, 32, bulb_cx, bulb_cy, bulb_rx, bulb_ry)
    bulb_out = mask_outline(bulb_mask, 32, 32)

    for x, y in bulb_mask:
        if (x, y) in bulb_out:
            c.put(x, y, pink[0])
            continue
        nx = ((x + 0.5) - bulb_cx) / bulb_rx
        ny = ((y + 0.5) - bulb_cy) / bulb_ry
        light = -0.62 * nx - 0.72 * ny

        # Waxy violet-plum ramp with cool deep violet underside bounce
        if light > 0.62:
            col = pink[4]
        elif light > 0.26:
            col = pink[3]
        elif light > -0.14:
            col = pink[2]
        elif light > -0.48:
            col = pink[1]
        elif light > -0.76:
            col = rooftile[1]
        else:
            col = ink[2]
        c.put(x, y, col)

    # 3/4 Top-plane crown ring, central apical bud dimple, and waxy bloom highlight
    c.put(15, 13, pink[1])
    c.put(16, 13, rooftile[1])
    c.put(14, 13, pink[3])
    c.put(15, 12, pink[4])
    c.put(16, 12, pink[3])
    c.put(15, 14, pink[3])
    c.put(16, 14, pink[2])
    # Waxy lavender sheen on upper-left dome & subtle growth-scar arcs
    c.put(12, 13, white[2])
    c.put(13, 13, pink[4])
    c.put(11, 14, white[2])
    c.put(13, 18, pink[3])
    c.put(14, 19, pink[2])
    c.put(17, 20, rooftile[1])
    c.put(18, 19, rooftile[1])

    # Raised violet socket collar for Stalk 1 (upper-left side, y=13)
    c.put(10, 12, pink[3])
    c.put(10, 13, pink[2])
    c.put(11, 14, pink[1])

    # 5. Stalk 2 (MIDDLE height: attaches on middle-right side at y=16)
    draw_kohlrabi_stalk_and_leaf(
        c,
        (21.6, 16.0),
        (24.5, 13.6),
        (25.8, 10.6),
        1.65,
        [
            (26.2, 7.6, 4.3, 2.7, -20.0),
            (28.5, 8.8, 2.2, 1.7, -10.0),
            (24.0, 6.4, 2.3, 1.7, -25.0),
        ],
        0,
    )
    # Raised violet socket collar on right bulb wall (y=15..17)
    c.put(21, 15, pink[2])
    c.put(21, 16, pink[1])
    c.put(21, 17, rooftile[1])
    c.put(22, 17, pink[0])

    # 6. Stalk 3 (LOWEST height: attaches on lower-left-front side at y=19)
    draw_kohlrabi_stalk_and_leaf(
        c,
        (10.3, 19.0),
        (7.8, 18.0),
        (5.8, 17.0),
        1.6,
        [
            (3.9, 16.8, 3.1, 2.8, 15.0),
            (2.8, 18.6, 2.0, 1.7, 5.0),
        ],
        0,
    )
    # Raised 3D violet socket collar on front-left bulb wall (y=18..20)
    c.put(10, 18, pink[3])
    c.put(11, 18, pink[3])
    c.put(11, 19, pink[2])
    c.put(10, 20, rooftile[1])
    c.put(11, 20, pink[1])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-cardoon-blancher", (32, 48), make_cardoon_blancher()),
        ("fa-garden-brussels-sprout-stalk", (32, 32), make_brussels_sprout_stalk()),
        ("fa-garden-kohlrabi", (32, 32), make_kohlrabi()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()