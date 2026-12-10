import math
import os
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.put(x, y, color)

    def ellipse_fill(self, cx, cy, rx, ry, color):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.001, rx)
                dy = (y - cy) / max(0.001, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise RuntimeError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise RuntimeError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise RuntimeError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise RuntimeError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")
    if opaque_count == 0:
        raise RuntimeError(f"{sprite_id}: empty image")


def draw_aloe_leaf(canvas, p0, p1, p2, w_base, w_mid, shade_bias=0, add_teeth=True):
    teal = PAL["teal"]
    samples = []
    steps = 72
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(0.001, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen
        nx, ny = -ty, tx
        # Orient normal consistently toward top-left light source
        if nx * (-0.45) + ny * (-0.89) < 0:
            nx, ny = -nx, -ny
        if t < 0.35:
            u = t / 0.35
            hw = w_base + (w_mid - w_base) * u
        else:
            u = (t - 0.35) / 0.65
            hw = w_mid * (1.0 - u ** 1.25) + 0.55 * (u ** 1.25)
        samples.append((t, bx, by, nx, ny, hw))

    mask = {}
    for y in range(canvas.h):
        for x in range(canvas.w):
            best_ratio = 999.0
            best_info = None
            for t, bx, by, nx, ny, hw in samples:
                dx = x - bx
                dy = y - by
                dist = math.hypot(dx, dy)
                ratio = dist / max(0.45, hw)
                if ratio < best_ratio:
                    best_ratio = ratio
                    s_up = (dx * nx + dy * ny) / max(0.45, hw)
                    best_info = (t, s_up, dist, hw)
            if best_ratio <= 1.0 and best_info is not None:
                mask[(x, y)] = best_info

    # Ensure crisp curled tip pixel
    tip_pt = (int(round(p2[0])), int(round(p2[1])))
    if 0 <= tip_pt[0] < canvas.w and 0 <= tip_pt[1] < canvas.h:
        mask[tip_pt] = (1.0, 0.0, 0.0, 0.55)

    outline = set()
    for (x, y) in mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                outline.add((x, y))
                break

    for (x, y), (t, s_up, _dist, _hw) in mask.items():
        if (x, y) in outline:
            canvas.put(x, y, teal[0])
            continue
        if t < 0.14:
            idx = 1
        else:
            # Upper top-left scoop is sunlit; thick bottom-right keel is shaded
            if s_up > 0.22:
                idx = 4 if (0.20 < t < 0.80) else 3
            elif s_up > -0.22:
                idx = 3 if t < 0.85 else 4
            elif s_up > -0.58:
                idx = 2
            else:
                idx = 1
            if x < 14 and y < 36 and s_up > 0.35 and 0.30 < t < 0.68:
                idx = min(5, idx + 1)
        idx = max(1, min(5, idx + shade_bias))
        canvas.put(x, y, teal[idx])

    if add_teeth:
        for tooth_t in (0.34, 0.58, 0.78):
            idx_s = int(round(tooth_t * steps))
            _t, bx, by, nx, ny, hw = samples[idx_s]
            tx = int(round(bx + nx * max(0.8, hw - 0.9)))
            ty = int(round(by + ny * max(0.8, hw - 0.9)))
            if (tx, ty) in mask and (tx, ty) not in outline:
                canvas.put(tx, ty, teal[5])


def draw_flower_spike(canvas, cx_top, cx_bot, y_top, y_bot):
    orange = PAL["orange"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    height = y_bot - y_top
    spike_mask = {}

    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / max(1.0, float(height))
        cx = cx_top + (cx_bot - cx_top) * t
        if t < 0.12:
            hw = 0.7 + t * 8.0
        elif t < 0.68:
            u = (t - 0.12) / 0.56
            hw = 1.66 + u * 2.65
        elif t < 0.88:
            hw = 4.3
        else:
            u = (t - 0.88) / 0.12
            hw = 4.3 - u * 1.3

        # Scallop slightly every 3 rows for clustered tubular buds
        tier = (y - y_top) % 3
        if t > 0.25 and tier == 2:
            hw -= 0.35

        x0 = int(math.ceil(cx - hw))
        x1 = int(math.floor(cx + hw))
        for x in range(x0, x1 + 1):
            spike_mask[(x, y)] = (t, x - cx, hw, tier)

    outline = set()
    for (x, y) in spike_mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in spike_mask:
                outline.add((x, y))
                break

    for (x, y), (t, dx, hw, tier) in spike_mask.items():
        if (x, y) in outline:
            canvas.put(x, y, orange[0])
            continue
        nx = dx / max(1.0, hw)
        bud_col = (x + ((y - y_top) // 3)) % 3
        if t < 0.22:
            # Tight sunlit apical buds
            color = orange[5] if nx <= 0.1 else orange[4]
        else:
            if tier == 0:
                # Upper shoulder of drooping floret tier
                if nx < -0.25:
                    color = yellow[4] if bud_col == 0 else orange[5]
                elif nx < 0.25:
                    color = orange[4]
                else:
                    color = orange[3]
            elif tier == 1:
                # Mid tubular floret body
                if bud_col == 2 and nx > -0.1:
                    color = orange[2]
                elif nx < -0.2:
                    color = orange[4]
                elif nx < 0.3:
                    color = orange[3]
                else:
                    color = orange[2]
            else:
                # Shaded lower tips / crevices between hanging florets
                if nx < -0.25:
                    color = orange[3]
                elif nx < 0.25:
                    color = orange[2] if bud_col != 1 else red[3]
                else:
                    color = orange[1]
        canvas.put(x, y, color)


def build_dune_aloe_bloom():
    c = Canvas(32, 48)
    soil = PAL["soil"]
    midori = PAL["midori"]
    straw = PAL["straw"]

    # Ground contact shadow under curling rosette
    c.ellipse_fill(15.5, 42.0, 13.0, 3.8, soil[1])
    c.ellipse_fill(15.5, 41.8, 10.2, 2.7, soil[0])
    c.ellipse_fill(5.0, 39.5, 3.2, 1.5, soil[1])
    c.ellipse_fill(26.5, 40.0, 3.2, 1.5, soil[1])

    # Back tier of aloe leaves (forming visible 3/4 top-plane crown)
    draw_aloe_leaf(c, (15.0, 33.5), (11.0, 27.0), (6.0, 25.0), 2.5, 2.7, shade_bias=-1, add_teeth=False)
    draw_aloe_leaf(c, (16.5, 33.5), (20.5, 27.0), (25.5, 25.5), 2.5, 2.7, shade_bias=-1, add_teeth=False)
    draw_aloe_leaf(c, (14.0, 34.0), (7.5, 29.0), (2.0, 30.5), 2.7, 3.0, shade_bias=0, add_teeth=True)
    draw_aloe_leaf(c, (17.5, 34.0), (24.0, 29.5), (29.5, 31.5), 2.7, 3.0, shade_bias=-1, add_teeth=True)

    # Wide lateral leaves curling outward at ground level
    draw_aloe_leaf(c, (14.0, 35.0), (6.5, 33.5), (1.0, 38.0), 2.9, 3.3, shade_bias=0, add_teeth=True)
    draw_aloe_leaf(c, (17.5, 35.0), (25.0, 34.0), (30.0, 38.5), 2.9, 3.3, shade_bias=0, add_teeth=True)

    # Stout central flower stalk rising out of the rosette center
    for y in range(21, 36):
        x0 = 13 if y >= 26 else 14
        x1 = 18
        c.put(x0, y, midori[0])
        c.put(x1, y, midori[0])
        cols = [midori[5], midori[4], midori[3], midori[2]] if (x1 - x0 == 5) else [midori[5], midori[3], midori[2]]
        for i, col in enumerate(cols):
            c.put(x0 + 1 + i, y, col)

    # Left & right stout branches into the two flower spikes
    for step in range(7):
        y = 22 - step
        lx = int(round(14.5 - step * 0.65))
        c.hline(lx - 1, lx + 2, y, midori[0])
        c.put(lx, y, midori[5])
        c.put(lx + 1, y, midori[3])

        if step <= 5:
            rx = int(round(16.5 + step * 0.85))
            c.hline(rx - 1, rx + 2, y + 1, midori[0])
            c.put(rx, y + 1, midori[4])
            c.put(rx + 1, y + 1, midori[2])

    # Small papery stem bracts
    c.put(14, 29, straw[4])
    c.put(15, 29, straw[3])
    c.put(16, 25, straw[4])
    c.put(17, 25, straw[2])

    # Two tapered orange flower spikes
    draw_flower_spike(c, 10.0, 10.5, 1, 19)
    draw_flower_spike(c, 21.0, 21.0, 4, 20)

    # Foreground leaves cupping around stalk base and curling outward at ground level
    draw_aloe_leaf(c, (14.5, 35.5), (8.5, 38.5), (3.0, 42.5), 2.9, 3.3, shade_bias=0, add_teeth=True)
    draw_aloe_leaf(c, (17.0, 35.5), (23.0, 38.5), (28.0, 42.5), 2.9, 3.3, shade_bias=0, add_teeth=True)
    draw_aloe_leaf(c, (15.8, 36.0), (15.5, 41.0), (11.5, 45.0), 3.0, 3.4, shade_bias=0, add_teeth=True)

    return c.img


def draw_pole_segment(canvas, x_start, x_end):
    dw = PAL["darkwood"]
    if x_start > x_end:
        x_start, x_end = x_end, x_start
    for x in range(int(x_start), int(x_end) + 1):
        py = int(round(15.6 - (x - 10.0) * 0.16))
        canvas.put(x, py - 1, dw[0])
        canvas.put(x, py, dw[5])
        canvas.put(x, py + 1, dw[3])
        canvas.put(x, py + 2, dw[0])


def draw_sesame_ring(canvas, cx, cy, rx_mid, ry_mid, tr, lean_x, ring_idx, overlap_shadow=False):
    fw = PAL["floorwood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]

    curve_pts = []
    n_ang = 96
    for i in range(n_ang):
        th = (2.0 * math.pi * i) / n_ang
        ct = math.cos(th)
        st = math.sin(th)
        px = cx + rx_mid * ct - lean_x * st
        py = cy + ry_mid * st
        curve_pts.append((th, px, py))

    mask = {}
    x0 = int(math.floor(cx - rx_mid - tr - 2))
    x1 = int(math.ceil(cx + rx_mid + tr + 2))
    y0 = int(math.floor(cy - ry_mid - tr - 2))
    y1 = int(math.ceil(cy + ry_mid + tr + 2))

    for y in range(max(0, y0), min(canvas.h, y1 + 1)):
        for x in range(max(0, x0), min(canvas.w, x1 + 1)):
            best_d = 999.0
            best_pt = None
            for th, px, py in curve_pts:
                d = math.hypot(x - px, y - py)
                if d < best_d:
                    best_d = d
                    best_pt = (th, px, py)
            if best_d <= tr and best_pt is not None:
                mask[(x, y)] = (best_d, best_pt[0], best_pt[1], best_pt[2])

    outline = set()
    for (x, y) in mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                outline.add((x, y))
                break

    seed_candidates = []
    for (x, y), (d, th, px, py) in mask.items():
        if (x, y) in outline:
            canvas.put(x, y, fw[0])
            continue
        nx = (x - px) / max(0.1, tr)
        ny = (y - py) / max(0.1, tr)
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        # Top-left 3/4 directional light + subtle braided simit dough twist
        twist = 0.08 * math.sin(7.0 * th + ring_idx * 0.7)
        lit = nx * (-0.48) + ny * (-0.64) + nz * 0.60 + twist

        if overlap_shadow and x < cx - 0.5 and y > cy - 4.0:
            lit -= 0.14

        if lit > 0.60:
            col = fw[5]
        elif lit > 0.34:
            col = fw[4]
        elif lit > 0.08:
            col = fw[3]
        elif lit > -0.18:
            col = fw[2]
        else:
            col = fw[1]
        canvas.put(x, y, col)

        if lit > 0.24 and d < tr - 0.85:
            seed_candidates.append((x, y, lit))

    placed_seeds = set()
    for x, y, lit in seed_candidates:
        hval = (x * 17 + y * 31 + ring_idx * 13) % 9
        if hval == 0:
            if any((x + dx, y + dy) in placed_seeds for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                continue
            placed_seeds.add((x, y))
            canvas.put(x, y, cream[5] if lit > 0.50 else yellow[4])


def draw_forked_foot(canvas, side):
    dw = PAL["darkwood"]
    # Short splayed wooden legs with forked ground feet flanking the first ring
    if side == "left":
        pts = [
            (9, 18), (8, 19), (7, 20), (6, 21), (5, 22), (5, 23),
        ]
        prong_a = [(4, 24), (3, 25), (2, 26), (2, 27)]
        prong_b = [(6, 24), (6, 25), (6, 26), (6, 27)]
    else:
        pts = [
            (19, 18), (20, 19), (21, 20), (22, 21), (23, 22), (23, 23),
        ]
        prong_a = [(22, 24), (22, 25), (22, 26), (22, 27)]
        prong_b = [(24, 24), (25, 25), (26, 26), (26, 27)]

    foot_mask = set()
    for cx, cy in pts + prong_a + prong_b:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 2:
                    foot_mask.add((cx + dx, cy + dy))

    # Carve clean fork notch between the two bottom prongs
    if side == "left":
        for ny in (26, 27, 28):
            foot_mask.discard((4, ny))
            foot_mask.discard((5, 28))
    else:
        for ny in (26, 27, 28):
            foot_mask.discard((24, ny))
            foot_mask.discard((23, 28))

    for (x, y) in foot_mask:
        is_edge = any((x + dx, y + dy) not in foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            canvas.put(x, y, dw[0])
        else:
            if side == "left":
                canvas.put(x, y, dw[5] if y < 24 else dw[4])
            else:
                canvas.put(x, y, dw[4] if x <= 23 else dw[2])


def build_bazaar_ring_bread_pole():
    c = Canvas(48, 32)
    pav = PAL["pavement"]
    dw = PAL["darkwood"]

    # Ground contact shadows under all 5 leaning rings and the two short forked feet
    for sx, sy, srx, sry in (
        (36.5, 21.8, 6.2, 2.2),
        (31.2, 22.8, 6.4, 2.3),
        (25.8, 24.0, 6.6, 2.4),
        (20.2, 25.2, 6.8, 2.5),
        (14.0, 26.5, 7.6, 2.6),
        (4.5, 27.5, 3.6, 1.6),
        (24.0, 27.5, 3.6, 1.6),
    ):
        c.ellipse_fill(sx, sy, srx, sry, pav[1])
    for sx, sy, srx, sry in (
        (36.5, 21.6, 4.5, 1.4),
        (31.2, 22.6, 4.6, 1.4),
        (25.8, 23.8, 4.8, 1.5),
        (20.2, 25.0, 5.0, 1.6),
        (14.0, 26.3, 5.6, 1.7),
        (4.5, 27.5, 2.2, 1.0),
        (24.0, 27.5, 2.2, 1.0),
    ):
        c.ellipse_fill(sx, sy, srx, sry, pav[0])

    # Rear carrying pole handle extending out past the 5th bread ring
    draw_pole_segment(c, 36, 45)
    # Rounded rear pole tip at x=46
    c.vline(46, 9, 10, dw[0])
    c.put(45, 9, dw[0])
    c.put(45, 10, dw[3])

    rings = [
        # (cx, cy, rx_mid, ry_mid, tube_r, lean_x, idx, overlap_shadow)
        (36.5, 12.8, 4.5, 5.5, 2.55, 0.9, 5, True),
        (31.2, 13.8, 4.6, 5.7, 2.60, 0.9, 4, True),
        (25.8, 14.9, 4.8, 5.9, 2.68, 0.8, 3, True),
        (20.2, 16.0, 5.0, 6.1, 2.75, 0.7, 2, True),
    ]

    next_cx = [31, 26, 20, 14]
    for r_info, ncx in zip(rings, next_cx):
        draw_sesame_ring(c, *r_info)
        # Pole segment emerging forward through this ring's upper central hole
        draw_pole_segment(c, ncx, int(round(r_info[0])))

    # Two short forked feet flanking the forward-facing first bread ring
    draw_forked_foot(c, "left")
    draw_forked_foot(c, "right")

    # First bread ring facing squarely forward between the two short forked feet
    draw_sesame_ring(c, 14.0, 17.3, 5.3, 6.2, 2.85, 0.2, 1, False)

    # Front pole tip emerging forward through Ring 1's hole with visible end-grain
    draw_pole_segment(c, 11, 15)
    for dy in (-1, 0, 1, 2):
        for dx in (9, 10):
            py = 16 + dy
            if dx == 9 and dy in (-1, 2):
                continue
            if dx == 9 or dy in (-1, 2):
                c.put(dx, py, dw[0])
            else:
                c.put(dx, py, dw[4] if dy == 0 else dw[3])

    return c.img


def build_dune_palm_cradleboard():
    c = Canvas(32, 48)
    soil = PAL["soil"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]

    # 1. Ground contact shadow linking leaning carrier foot and rear kickstand
    c.ellipse_fill(14.0, 44.0, 6.8, 2.2, soil[1])
    c.ellipse_fill(22.0, 41.2, 7.5, 2.4, soil[1])
    c.ellipse_fill(14.0, 43.8, 4.8, 1.4, soil[0])
    c.ellipse_fill(25.5, 40.2, 3.8, 1.4, soil[0])

    # 2. Wooden kickstand leaning out behind the carrier to the right
    # Rear inner kickstand leg
    for step in range(15):
        y = 24 + step
        x = int(round(19.0 + step * 0.30))
        c.put(x - 1, y, wood[0])
        c.put(x, y, wood[2])
        c.put(x + 1, y, wood[0])

    # Crossbar brace between kickstand legs
    for x in range(21, 28):
        by = 33 + (x - 21) // 3
        c.put(x, by - 1, wood[0])
        c.put(x, by, wood[4])
        c.put(x, by + 1, wood[0])

    # Front-right main kickstand leg
    for step in range(22):
        y = 19 + step
        x = int(round(22.0 + step * 0.30))
        c.put(x - 1, y, wood[0])
        c.put(x, y, wood[5])
        c.put(x + 1, y, wood[3])
        c.put(x + 2, y, wood[0])
    c.hline(27, 29, 41, wood[0])

    # 3. Tapering palm-fiber carrier frame + 3/4 right-side thickness (y=16..44)
    bounds = {}
    for y in range(16, 45):
        t = (y - 16) / 28.0
        if y <= 42:
            hw = 9.5 - 5.2 * (t ** 1.05)
        elif y == 43:
            hw = 3.2
        else:
            hw = 1.8
        cx = 12.8
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))
        side_w = 3 if y < 27 else (2 if y < 43 else 1)
        bounds[y] = (xl, xr, side_w)

        for x in range(xl, xr + side_w + 1):
            if y == 44 or x == xl or x == xr + side_w:
                c.put(x, y, straw[0])
            elif y == 43 and (x <= xl + 1 or x >= xr + side_w - 1):
                c.put(x, y, straw[0])
            elif x > xr:
                # 3/4 side depth plane of woven palm backboard
                weave = (x + y) % 2
                c.put(x, y, straw[2] if (x == xr + 1 and weave == 0) else straw[1])
            else:
                # Front braided palm-fiber rim and tapered base cup
                weave = (x + y) % 3
                if y >= 40:
                    if y >= 42:
                        col = straw[2] if x > 13 else straw[3]
                    else:
                        col = straw[4] if (x < 13 and weave == 0) else straw[3]
                elif x <= xl + 2:
                    col = straw[5] if weave == 0 else (straw[4] if weave == 1 else straw[3])
                elif x >= xr - 1:
                    col = straw[4] if weave == 0 else straw[3]
                else:
                    col = straw[1]
                c.put(x, y, col)

    # 4. Empty ochre sling recessed inside the tapering palm-fiber rims (y=18..39)
    for y in range(18, 40):
        xl, xr, _sw = bounds[y]
        sx1 = xl + 3
        sx2 = xr - 2
        if sx1 > sx2:
            continue
        for x in range(sx1, sx2 + 1):
            # Slack downward-curving neckline showing empty interior backboard above it
            norm_x = (x - 12.8) / max(1.0, (sx2 - sx1) * 0.55)
            y_neck = 18 + int(round(2.0 * max(0.0, 1.0 - norm_x * norm_x)))
            if y < y_neck:
                c.put(x, y, straw[1] if y > 18 else straw[0])
                continue
            if y == y_neck:
                c.put(x, y, orange[0])
                continue
            if y == y_neck + 1:
                c.put(x, y, yellow[3] if x >= 11 else orange[3])
                continue

            if x == sx1 or x == sx2 or y == 39:
                c.put(x, y, orange[0])
                continue

            # Concave shading: hollow shadow on left/top-inner pocket, warm light on inner-right wall & slack folds
            rel = (x - sx1) / max(1.0, float(sx2 - sx1))
            fold = ((x + y // 2) % 4 == 0)
            if rel < 0.28 or y < y_neck + 3:
                col = orange[1]
            elif rel < 0.55:
                col = orange[3] if fold else orange[2]
            elif rel < 0.82:
                col = orange[4] if fold else orange[3]
            else:
                col = yellow[3] if y < 34 else orange[3]
            c.put(x, y, col)

    # 5. Rounded wicker hood at top in strict 3/4 top-down view (y=2..18)
    # Visible top dome plane spans y=2..13 (~28% of object height) + overhanging front arch & dark interior cavity
    hood_mask = {}
    for y in range(2, 19):
        for x in range(3, 26):
            # Dome envelope
            dx = (x - 13.8) / 10.6
            dy = (y - 11.5) / 9.6
            in_dome = (dx * dx + dy * dy <= 1.0) and (y <= 15 or x >= 19)
            if y >= 15 and x >= 20:
                xl_b, xr_b, sw_b = bounds.get(min(y, 44), (3, 22, 3))
                if x > xr_b + sw_b:
                    in_dome = False
            if in_dome:
                hood_mask[(x, y)] = True

    # Carve front opening under the rounded wicker arch
    for y in range(12, 19):
        for x in range(5, 21):
            arch_y = 11.8 + 3.8 * (((x - 12.6) / 8.2) ** 2)
            if y >= arch_y + 1.8:
                hood_mask.pop((x, y), None)

    hood_outline = set()
    for (x, y) in hood_mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in hood_mask:
                hood_outline.add((x, y))
                break

    # Shaded interior head cavity beneath the wicker hood arch
    for y in range(12, 19):
        for x in range(6, 20):
            if (x, y) not in hood_mask:
                arch_y = 11.8 + 3.8 * (((x - 12.6) / 8.2) ** 2)
                if y >= arch_y + 1.5:
                    if y < arch_y + 3.2 or x <= 8:
                        c.put(x, y, straw[0])
                    else:
                        c.put(x, y, straw[2] if (x % 3 == 0 and x >= 14) else straw[1])

    # Shade top wicker dome with curved woven ribs and braided front arch rim
    for (x, y) in hood_mask:
        if (x, y) in hood_outline:
            c.put(x, y, straw[0])
            continue
        arch_y = 11.8 + 3.8 * (((x - 12.6) / 8.2) ** 2)
        if y >= arch_y - 0.3 and 4 <= x <= 21:
            # Thick braided front lip of the wicker hood
            c.put(x, y, straw[5] if x < 14 else (straw[4] if x < 19 else straw[3]))
            continue

        # Concentric curved wicker ribs across the 3/4 top dome plane
        rib_curve = y + 2.2 * (((x - 13.2) / 9.5) ** 2)
        rib_phase = int(round(rib_curve * 1.35)) % 4
        lit = (15.5 - x) * 0.11 + (10.5 - y) * 0.14
        if rib_phase == 0:
            lit -= 0.32
        elif rib_phase == 1:
            lit += 0.22
        if (x + y) % 2 == 0:
            lit += 0.08

        if x >= 22:
            col = straw[1] if rib_phase == 0 else straw[2]
        elif lit > 0.85:
            col = straw[5]
        elif lit > 0.35:
            col = straw[4]
        elif lit > -0.15:
            col = straw[3]
        else:
            col = straw[2]
        c.put(x, y, col)

    # 6. Two broad blue front straps fastening across the empty ochre sling
    for strap_y in (23, 32):
        xl_s, xr_s, _sw = bounds[strap_y + 2]
        bx1 = xl_s + 1
        bx2 = xr_s - 1
        for x in range(bx1, bx2 + 1):
            sag = 1 if (bx1 + 3 <= x <= bx2 - 3) else 0
            yb = strap_y + sag
            if x == bx1 or x == bx2:
                for dy in range(5):
                    c.put(x, yb + dy, blue[0])
                continue

            c.put(x, yb, blue[0])
            c.put(x, yb + 4, blue[0])

            rel = (x - bx1) / max(1.0, float(bx2 - bx1))
            # Woven strap buckle/overlap seam near middle
            if x == 12:
                c.put(x, yb + 1, blue[1])
                c.put(x, yb + 2, blue[1])
                c.put(x, yb + 3, blue[0])
            elif x == 13:
                c.put(x, yb + 1, blue[5])
                c.put(x, yb + 2, blue[4])
                c.put(x, yb + 3, blue[2])
            else:
                if rel < 0.38:
                    c.put(x, yb + 1, blue[5])
                    c.put(x, yb + 2, blue[4])
                    c.put(x, yb + 3, blue[2])
                elif rel < 0.72:
                    c.put(x, yb + 1, blue[4])
                    c.put(x, yb + 2, blue[3])
                    c.put(x, yb + 3, blue[2])
                else:
                    c.put(x, yb + 1, blue[3])
                    c.put(x, yb + 2, blue[2])
                    c.put(x, yb + 3, blue[1])

            # Soft cast shadow from broad strap onto the ochre sling right below
            under = c.get(x, yb + 5)
            if under in (orange[2], orange[3], orange[4], yellow[3]):
                c.put(x, yb + 5, orange[1])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dune-aloe-bloom", (32, 48), build_dune_aloe_bloom()),
        ("fa-bazaar-ring-bread-pole", (48, 32), build_bazaar_ring_bread_pole()),
        ("fa-dune-palm-cradleboard", (32, 48), build_dune_palm_cradleboard()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()