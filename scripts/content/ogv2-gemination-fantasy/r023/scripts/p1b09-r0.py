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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgb for ramp in PAL.values() for rgb in ramp}


def rgba(rgb):
    return (rgb[0], rgb[1], rgb[2], 255)


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def put(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = rgba(rgb)

    def rect(self, x0, y0, x1, y1, rgb):
        self.draw.rectangle([x0, y0, x1, y1], fill=rgba(rgb))

    def poly(self, pts, rgb):
        self.draw.polygon(pts, fill=rgba(rgb))

    def line(self, x0, y0, x1, y1, rgb):
        self.draw.line([x0, y0, x1, y1], fill=rgba(rgb), width=1)

    def stamp_outlined(self, interior, outline_rgb, cast_shadow_rgb=None):
        clamped = {}
        for (x, y), col in interior.items():
            if 1 <= x <= self.w - 2 and 1 <= y <= self.h - 2:
                clamped[(x, y)] = col
        if cast_shadow_rgb is not None:
            for (x, y) in clamped:
                sy = y + 2
                sx = x + 1
                if (sx, sy) not in clamped and 0 <= sx < self.w and 0 <= sy < self.h:
                    if self.px[sx, sy][3] == 255:
                        self.px[sx, sy] = rgba(cast_shadow_rgb)
        for (x, y) in clamped:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in clamped and 0 <= nx < self.w and 0 <= ny < self.h:
                    self.px[nx, ny] = rgba(outline_rgb)
        for (x, y), col in clamped.items():
            self.px[x, y] = rgba(col)


def bezier_blade_pixels(bx, by, cx, cy, tx, ty, w_base, tip_power=1.2):
    samples = []
    steps = 36
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        px = mt * mt * bx + 2 * mt * t * cx + t * t * tx
        py = mt * mt * by + 2 * mt * t * cy + t * t * ty
        dx = 2 * mt * (cx - bx) + 2 * t * (tx - cx)
        dy = 2 * mt * (cy - by) + 2 * t * (ty - cy)
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        if ny > 0 and nx > 0:
            pass
        samples.append((t, px, py, nx, ny))

    min_x = max(1, int(min(bx, cx, tx) - w_base - 2))
    max_x = int(max(bx, cx, tx) + w_base + 2)
    min_y = max(1, int(min(by, cy, ty) - w_base - 2))
    max_y = int(max(by, cy, ty) + w_base + 2)

    hits = {}
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d2 = 1e9
            best = None
            for t, sx, sy, nx, ny in samples:
                vx, vy = x - sx, y - sy
                d2 = vx * vx + vy * vy
                if d2 < best_d2:
                    best_d2 = d2
                    best = (t, vx, vy)
            t, vx, vy = best
            hw = max(0.52, w_base * (1.0 - (t ** tip_power) * 0.85))
            if best_d2 <= hw * hw:
                light_dot = (-0.72 * vx - 0.69 * vy) / (hw + 0.25)
                hits[(x, y)] = (t, light_dot, hw)
    return hits


def shade_green_blade(hits, ramp, bias=0):
    interior = {}
    n = len(ramp)
    for (x, y), (t, ldot, _) in hits.items():
        score = 3.2 + ldot * 1.45 + t * 1.05 + bias
        if t < 0.22:
            score -= 0.9
        idx = max(1, min(n - 1, int(round(score))))
        interior[(x, y)] = ramp[idx]
    return interior


def draw_crown_bell(cv, cx0, top_y, tilt_dx, w_scale, light_bias):
    orange = PAL["orange"]
    red = PAL["red"]
    yellow = PAL["yellow"]

    row_hw = [1.45, 2.05, 2.25, 2.15, 2.45, 2.85, 3.20, 3.25]
    interior = {}
    mouth_pixels = []

    for dy, base_hw in enumerate(row_hw):
        y = top_y + dy
        cx = cx0 + tilt_dx * (dy / 7.0)
        hw = base_hw * w_scale
        x_start = int(math.ceil(cx - hw))
        x_end = int(math.floor(cx + hw))
        for x in range(x_start, x_end + 1):
            u = (x - cx) / max(0.8, hw)
            if dy == 7 and abs(u) < 0.56:
                mouth_pixels.append((x, y))
                continue
            score = 3.55 - 1.55 * u - 0.16 * dy + light_bias
            if dy <= 1 and u < 0.2:
                score += 0.75
            if abs(u - 0.08) < 0.20 and 2 <= dy <= 6:
                score -= 0.85
            idx = max(1, min(5, int(round(score))))
            interior[(x, y)] = orange[idx]

    cv.stamp_outlined(interior, orange[0])

    y_mouth = top_y + 7
    cx_bot = cx0 + tilt_dx
    hw_bot = 2.4 * w_scale
    mx0 = int(math.ceil(cx_bot - hw_bot))
    mx1 = int(math.floor(cx_bot + hw_bot))
    for x in range(mx0, mx1 + 1):
        cv.put(x, y_mouth, red[0] if x >= cx_bot else red[1])
        cv.put(x, y_mouth + 1, orange[0])
    for x, y in mouth_pixels:
        cv.put(x, y, red[0])

    if w_scale >= 0.95:
        stamen_xs = [int(round(cx_bot - 1.1)), int(round(cx_bot + 0.9))]
    else:
        stamen_xs = [int(round(cx_bot))]

    for sx in stamen_xs:
        cv.put(sx, y_mouth + 1, yellow[5] if light_bias >= 0 else yellow[4])
        cv.put(sx, y_mouth + 2, yellow[4] if light_bias >= 0 else yellow[3])


def build_crown_imperial():
    cv = SpriteCanvas(32, 48)
    fol = PAL["foliage"]
    soil = PAL["soil"]
    dwood = PAL["darkwood"]
    orange = PAL["orange"]

    # Ground contact shadow
    for y in range(39, 47):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 43.0) / 3.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d < 0.48:
                    cv.put(x, y, dwood[0])
                elif d < 0.82:
                    cv.put(x, y, soil[0])
                else:
                    cv.put(x, y, soil[1])

    # Back basal strap leaves
    back_leaves = [
        (14.5, 39.0, 9.0, 34.0, 4.0, 33.5, 1.9, 0.2),
        (16.5, 39.0, 22.0, 34.5, 27.0, 34.0, 1.9, -0.5),
        (14.0, 40.0, 7.5, 37.0, 3.0, 39.5, 2.1, 0.3),
        (17.0, 40.0, 23.5, 37.5, 28.0, 40.0, 2.1, -0.5),
    ]
    for bx, by, cx, cy, tx, ty, wb, bias in back_leaves:
        hits = bezier_blade_pixels(bx, by, cx, cy, tx, ty, wb, 1.15)
        cv.stamp_outlined(shade_green_blade(hits, fol, bias), fol[0])

    # Thick upright green stem
    for y in range(21, 42):
        under_bells = y <= 26
        cv.put(13, y, fol[0])
        cv.put(14, y, fol[3] if under_bells else fol[5])
        cv.put(15, y, fol[2] if under_bells else fol[4])
        cv.put(16, y, fol[1] if under_bells else fol[3])
        cv.put(17, y, fol[1] if under_bells else fol[2])
        cv.put(18, y, fol[0])

    # Front basal leaves wrapping stem base in 3/4 view
    front_leaves = [
        (14.5, 40.5, 9.5, 41.0, 5.5, 44.0, 2.0, 0.35),
        (16.5, 40.5, 21.5, 41.0, 25.5, 44.0, 2.0, -0.35),
        (15.5, 40.5, 15.2, 42.5, 15.0, 45.0, 1.75, 0.15),
    ]
    for bx, by, cx, cy, tx, ty, wb, bias in front_leaves:
        hits = bezier_blade_pixels(bx, by, cx, cy, tx, ty, wb, 1.1)
        cv.stamp_outlined(shade_green_blade(hits, fol, bias), fol[0])

    # Skirt of four downward-facing orange bells (2 side-back, 2 front)
    draw_crown_bell(cv, cx0=7.2, top_y=13, tilt_dx=-1.3, w_scale=0.84, light_bias=0.25)
    draw_crown_bell(cv, cx0=23.8, top_y=13, tilt_dx=1.3, w_scale=0.84, light_bias=-0.75)
    draw_crown_bell(cv, cx0=11.8, top_y=15, tilt_dx=-0.35, w_scale=1.0, light_bias=0.15)
    draw_crown_bell(cv, cx0=19.2, top_y=15, tilt_dx=0.35, w_scale=1.0, light_bias=-0.55)

    # Subtle contact shadow from leafy crown onto bell shoulders
    for x in (10, 11, 12, 13, 18, 19, 20, 21):
        if cv.px[x, 15][3] == 255 and cv.px[x, 15][:3] != orange[0]:
            cv.put(x, 15, orange[1] if x > 15 else orange[2])

    # Spiky crown of upright leaves with visible 3/4 top rosette bowl
    back_crown_spikes = [
        (12.5, 9.5, 10.0, 5.0, 7.5, 2.5, 1.55, 0.5),
        (18.5, 9.5, 21.0, 5.5, 23.5, 3.0, 1.55, -0.2),
        (14.0, 9.0, 12.8, 4.5, 12.0, 1.8, 1.6, 0.6),
        (17.2, 9.0, 18.5, 4.5, 19.5, 2.0, 1.6, 0.0),
        (15.6, 8.8, 15.6, 4.5, 15.8, 1.8, 1.55, 0.35),
        (11.5, 10.2, 7.5, 8.0, 4.5, 6.2, 1.6, 0.55),
        (19.5, 10.2, 23.5, 8.2, 26.5, 6.5, 1.6, -0.35),
    ]
    for bx, by, cx, cy, tx, ty, wb, bias in back_crown_spikes:
        hits = bezier_blade_pixels(bx, by, cx, cy, tx, ty, wb, 1.25)
        cv.stamp_outlined(shade_green_blade(hits, fol, bias), fol[0])

    # 3/4 top-plane inner crown depression
    bowl = {}
    for y in range(8, 13):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.8
            dy = (y - 10.2) / 2.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d < 0.38:
                    bowl[(x, y)] = fol[1]
                elif d < 0.72:
                    bowl[(x, y)] = fol[2] if x > 15 else fol[3]
                else:
                    bowl[(x, y)] = fol[4]
    cv.stamp_outlined(bowl, fol[0])

    # Front spiky crown leaves flaring over top of bells
    front_crown_spikes = [
        (11.5, 11.0, 8.2, 11.0, 5.5, 11.5, 1.45, 0.4),
        (19.5, 11.0, 22.8, 11.0, 25.5, 11.5, 1.45, -0.35),
        (13.8, 11.2, 12.2, 12.8, 10.8, 14.2, 1.4, 0.35),
        (17.4, 11.2, 19.0, 12.8, 20.4, 14.2, 1.4, -0.25),
        (15.6, 11.3, 15.5, 13.0, 15.5, 14.8, 1.35, 0.25),
    ]
    for bx, by, cx, cy, tx, ty, wb, bias in front_crown_spikes:
        hits = bezier_blade_pixels(bx, by, cx, cy, tx, ty, wb, 1.2)
        cv.stamp_outlined(shade_green_blade(hits, fol, bias), fol[0])

    return cv.img


def draw_silver_mullein_leaf(cv, bx, by, cx, cy, tx, ty, w_max, light_bias, rng):
    mid = PAL["midori"]
    cw = PAL["coolwhite"]

    samples = []
    steps = 36
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        px = mt * mt * bx + 2 * mt * t * cx + t * t * tx
        py = mt * mt * by + 2 * mt * t * cy + t * t * ty
        samples.append((t, px, py))

    min_x = max(1, int(min(bx, cx, tx) - w_max - 2))
    max_x = min(cv.w - 2, int(max(bx, cx, tx) + w_max + 2))
    min_y = max(1, int(min(by, cy, ty) - w_max - 2))
    max_y = min(cv.h - 2, int(max(by, cy, ty) + w_max + 2))

    interior = {}
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d2 = 1e9
            best_t = 0.0
            best_v = (0.0, 0.0)
            for t, sx, sy in samples:
                vx, vy = x - sx, y - sy
                d2 = vx * vx + vy * vy
                if d2 < best_d2:
                    best_d2 = d2
                    best_t = t
                    best_v = (vx, vy)
            # Broad obovate spoon-shaped mullein blade
            bulb = math.sin(math.pi * (best_t ** 0.72))
            hw = w_max * (0.36 + 0.74 * bulb)
            if best_t > 0.9:
                hw *= max(0.35, 1.0 - (best_t - 0.9) * 4.2)
            if best_d2 <= hw * hw:
                vx, vy = best_v
                dist = math.sqrt(best_d2)
                ldot = (-0.70 * vx - 0.71 * vy) / (hw + 0.35)
                fuzz = (rng.random() - 0.5) * 0.35
                val = ldot + light_bias + best_t * 0.25 + fuzz

                if dist <= 0.58 and 0.12 <= best_t <= 0.82:
                    col = cw[5] if light_bias >= 0 else cw[4]
                elif val > 0.72:
                    col = cw[4]
                elif val > 0.38:
                    col = mid[7]
                elif val > 0.08:
                    col = cw[3] if ((x + y) % 2 == 0) else mid[6]
                elif val > -0.25:
                    col = mid[6]
                elif val > -0.58:
                    col = mid[5]
                else:
                    col = mid[4]

                if best_t < 0.18:
                    col = mid[4] if val < 0 else mid[5]
                interior[(x, y)] = col

    cv.stamp_outlined(interior, mid[0], cast_shadow_rgb=mid[1])


def draw_curled_front_leaf(cv, cx0, y_start, half_w, drop_h, tilt_x, light_bias):
    mid = PAL["midori"]
    cw = PAL["coolwhite"]
    interior = {}

    for dy in range(drop_h + 1):
        y = y_start + dy
        t = dy / max(1.0, float(drop_h))
        cx = cx0 + tilt_x * t
        if t < 0.45:
            hw = half_w * (0.72 + 0.35 * (t / 0.45))
        else:
            hw = half_w * (1.07 - 0.38 * ((t - 0.45) / 0.55) ** 1.3)

        x0 = int(math.ceil(cx - hw))
        x1 = int(math.floor(cx + hw))
        for x in range(x0, x1 + 1):
            u = (x - cx) / max(0.8, hw)
            # Arch rollover crest at t ~ 0.32..0.52, then curled downturned tip
            if abs(u) < 0.22 and t < 0.62:
                col = cw[5] if light_bias >= 0 else cw[4]
            elif 0.26 <= t <= 0.50:
                # Bright silver curl crest catching top-left light
                if u < -0.15 + light_bias * 0.2:
                    col = cw[5]
                elif u < 0.35:
                    col = cw[4]
                else:
                    col = mid[7]
            elif t < 0.26:
                col = mid[7] if u < 0.1 else mid[6]
            elif t < 0.72:
                # Steep front drop face
                col = mid[6] if (u < 0.0 and light_bias >= -0.2) else mid[5]
            elif t < 0.88:
                col = mid[4] if u < 0.1 else mid[3]
            else:
                # Underside curled lip hovering over soil
                col = mid[2]
            interior[(x, y)] = col

    cv.stamp_outlined(interior, mid[0])


def build_mullein_rosette():
    rng = random.Random(4202)
    cv = SpriteCanvas(32, 48)
    soil = PAL["soil"]
    dwood = PAL["darkwood"]
    mid = PAL["midori"]
    cw = PAL["coolwhite"]
    moss = PAL["moss"]
    yel = PAL["yellow"]
    ora = PAL["orange"]

    # Exposed soil bed underneath the low silver rosette
    soil_interior = {}
    for y in range(36, 46):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.8
            dy = (y - 41.5) / 4.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                n = rng.random()
                if y <= 41:
                    col = dwood[0] if d < 0.72 else soil[0]
                elif x < 14:
                    col = soil[4] if n > 0.62 else (soil[3] if n > 0.22 else soil[2])
                elif x < 21:
                    col = soil[3] if n > 0.55 else soil[2]
                else:
                    col = soil[2] if n > 0.45 else soil[1]
                soil_interior[(x, y)] = col
    cv.stamp_outlined(soil_interior, soil[0])

    # Back tier of overlapping broad silver leaves
    back_rosette = [
        (14.5, 33.0, 10.5, 28.5, 6.0, 26.5, 2.7, 0.35),
        (16.5, 33.0, 20.5, 28.5, 25.0, 26.5, 2.7, -0.15),
        (15.0, 32.5, 13.0, 28.0, 11.5, 25.5, 2.4, 0.30),
        (16.0, 32.5, 18.0, 28.0, 19.5, 25.5, 2.4, -0.05),
    ]
    for bx, by, cx, cy, tx, ty, wm, bias in back_rosette:
        draw_silver_mullein_leaf(cv, bx, by, cx, cy, tx, ty, wm, bias, rng)

    # Wide side wings of overlapping silver rosette leaves
    side_rosette = [
        (13.8, 33.5, 7.5, 31.8, 2.2, 32.2, 3.1, 0.40),
        (17.2, 33.5, 23.5, 31.8, 28.8, 32.2, 3.1, -0.25),
        (13.5, 34.8, 7.2, 36.2, 2.5, 37.8, 3.0, 0.25),
        (17.5, 34.8, 23.8, 36.2, 28.5, 37.8, 3.0, -0.35),
    ]
    for bx, by, cx, cy, tx, ty, wm, bias in side_rosette:
        draw_silver_mullein_leaf(cv, bx, by, cx, cy, tx, ty, wm, bias, rng)

    # Front leaves curled outward and downward over the exposed soil, plus cast shadows on soil
    for sx in range(5, 27):
        for sy in (43, 44):
            if cv.px[sx, sy][3] == 255 and cv.px[sx, sy][:3] != soil[0]:
                cv.put(sx, sy, dwood[0] if sy == 43 else soil[0])

    draw_curled_front_leaf(cv, cx0=9.0, y_start=35, half_w=3.6, drop_h=7, tilt_x=-1.6, light_bias=0.25)
    draw_curled_front_leaf(cv, cx0=22.0, y_start=35, half_w=3.6, drop_h=7, tilt_x=1.6, light_bias=-0.30)
    draw_curled_front_leaf(cv, cx0=15.5, y_start=35, half_w=4.1, drop_h=8, tilt_x=0.0, light_bias=0.10)

    # Inner cupped rosette whorl cradling the flower spike base
    inner_whorl = [
        (14.5, 34.2, 11.2, 31.8, 9.0, 30.2, 2.1, 0.35),
        (16.5, 34.2, 19.8, 31.8, 22.0, 30.2, 2.1, -0.20),
    ]
    for bx, by, cx, cy, tx, ty, wm, bias in inner_whorl:
        draw_silver_mullein_leaf(cv, bx, by, cx, cy, tx, ty, wm, bias, rng)

    # Stout woolly stalk emerging from rosette center
    stalk = {}
    for y in range(28, 35):
        for x in range(13, 19):
            if x == 13:
                stalk[(x, y)] = cw[4]
            elif x == 14:
                stalk[(x, y)] = mid[7]
            elif x in (15, 16):
                stalk[(x, y)] = mid[5]
            else:
                stalk[(x, y)] = mid[3]
    cv.stamp_outlined(stalk, mid[0])

    # Small front-inner silver bracts clasping stalk base
    for x, y, c in (
        (12, 33, mid[0]), (13, 33, cw[4]), (14, 34, mid[7]), (15, 35, mid[6]),
        (16, 35, mid[5]), (17, 34, mid[5]), (18, 33, mid[4]), (19, 33, mid[0]),
    ):
        cv.put(x, y, c)

    # Stout yellow flower spike core (moss/woolly calyx cylinder)
    core = {}
    for y in range(3, 31):
        hw = 2.2 if y < 5 else (3.1 if y < 8 else 3.6)
        x0 = int(math.ceil(15.5 - hw))
        x1 = int(math.floor(15.5 + hw))
        for x in range(x0, x1 + 1):
            core[(x, y)] = mid[5] if x < 15 else (moss[3] if x < 17 else moss[1])
    cv.stamp_outlined(core, mid[0])

    # Individual plump 5-petal yellow mullein florets packed in 3/4 curved tiers
    florets = []
    tiers_y = [29, 26, 23, 20, 17, 14, 11, 8]
    for idx_t, ty in enumerate(tiers_y):
        shift = (idx_t % 2) * 0.5 - 0.25
        florets.append((12.3 + shift * 0.4, ty - 1, 1.55, 0.55, True))
        florets.append((18.7 + shift * 0.4, ty - 1, 1.55, -0.65, False))
        florets.append((15.5 + shift, ty, 1.85, 0.15, True))

    floret_body = {}
    floret_centers = []
    floret_creases = []

    for fx, fy, rad, lbias, has_center in florets:
        ix0 = int(math.floor(fx - rad - 0.5))
        ix1 = int(math.ceil(fx + rad + 0.5))
        iy0 = int(math.floor(fy - rad - 0.5))
        iy1 = int(math.ceil(fy + rad + 0.5))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = x - fx
                dy = y - fy
                d = math.hypot(dx, dy)
                if d <= rad:
                    ldot = (-0.68 * dx - 0.73 * dy) / max(0.8, rad)
                    s = 3.6 + ldot * 1.35 + lbias
                    c_idx = max(1, min(5, int(round(s))))
                    floret_body[(x, y)] = yel[c_idx]
                    if dy >= rad - 0.55 and c_idx > 1:
                        floret_creases.append((x, y, yel[max(1, c_idx - 2)]))
        if has_center:
            floret_centers.append((int(round(fx)), int(round(fy)), lbias))

    # Woolly rounded top bud crown (3/4 top dome of the flower spike)
    top_buds = [
        (14.2, 5.5, 1.4, "yel_bud"),
        (17.0, 5.5, 1.4, "moss_bud"),
        (15.5, 3.6, 1.6, "crown_bud"),
    ]
    bud_pixels = {}
    for bx, by, br, kind in top_buds:
        for y in range(2, 8):
            for x in range(12, 20):
                d = math.hypot(x - bx, y - by)
                if d <= br:
                    top_left = (x - bx) + (y - by) < 0
                    if kind == "yel_bud":
                        bud_pixels[(x, y)] = yel[5] if top_left else yel[3]
                    elif kind == "moss_bud":
                        bud_pixels[(x, y)] = moss[4] if top_left else moss[2]
                    else:
                        bud_pixels[(x, y)] = mid[7] if top_left else moss[3]

    cv.stamp_outlined(floret_body, yel[0])
    for x, y, col in floret_creases:
        cv.put(x, y, col)
    for cx, cy, lbias in floret_centers:
        cv.put(cx, cy, ora[3] if lbias >= 0 else ora[2])

    # Tiny woolly green-silver calyxes peeking naturally between florets
    for gx, gy, gc in (
        (14, 10, mid[6]), (17, 12, moss[2]), (13, 16, mid[5]),
        (17, 19, moss[2]), (14, 22, mid[5]), (17, 25, moss[2]),
    ):
        cv.put(gx, gy, gc)

    cv.stamp_outlined(bud_pixels, moss[0])
    cv.put(15, 3, yel[5])
    cv.put(14, 4, cw[4])

    return cv.img


def draw_oval_leaflet(cv, cx, cy, rx, ry, angle_deg, light_bias):
    fol = PAL["foliage"]
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    x0 = max(1, int(math.floor(cx - max(rx, ry) - 1)))
    x1 = min(cv.w - 2, int(math.ceil(cx + max(rx, ry) + 1)))
    y0 = max(1, int(math.floor(cy - max(rx, ry) - 1)))
    y1 = min(cv.h - 2, int(math.ceil(cy + max(rx, ry) + 1)))

    interior = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx, dy = x - cx, y - cy
            ux = dx * ca + dy * sa
            uy = -dx * sa + dy * ca
            d = (ux / rx) ** 2 + (uy / ry) ** 2
            if d <= 1.0:
                ldot = (-0.70 * dx - 0.71 * dy) / max(1.0, (rx + ry) * 0.5)
                score = 3.8 + ldot * 1.45 + light_bias
                if abs(uy) < 0.42 and abs(ux) < rx * 0.65:
                    score -= 0.45
                idx = max(1, min(6, int(round(score))))
                interior[(x, y)] = fol[idx]

    cv.stamp_outlined(interior, fol[0])


def draw_waisted_peanut_pod(cv, x1, y1, x2, y2, r_lobe, r_waist, shade_bias):
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    vx, vy = x2 - x1, y2 - y1
    seg_len2 = vx * vx + vy * vy or 1.0

    min_x = max(1, int(math.floor(min(x1, x2) - r_lobe - 1)))
    max_x = min(cv.w - 2, int(math.ceil(max(x1, x2) + r_lobe + 1)))
    min_y = max(1, int(math.floor(min(y1, y2) - r_lobe - 1)))
    max_y = min(cv.h - 2, int(math.ceil(max(y1, y2) + r_lobe + 1)))

    interior = {}
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            d1 = math.hypot(x - x1, y - y1)
            d2 = math.hypot(x - x2, y - y2)
            t = ((x - x1) * vx + (y - y1) * vy) / seg_len2
            t_clamped = max(0.0, min(1.0, t))
            px = x1 + t_clamped * vx
            py = y1 + t_clamped * vy
            dp = math.hypot(x - px, y - py)

            in_pod = (d1 <= r_lobe) or (d2 <= r_lobe) or (0.22 <= t <= 0.78 and dp <= r_waist)
            if not in_pod:
                continue

            # Dome shading on each seed chamber + darker saddle pinch across the waist
            if d1 <= d2:
                lx, ly = (x - x1) / r_lobe, (y - y1) / r_lobe
            else:
                lx, ly = (x - x2) / r_lobe, (y - y2) / r_lobe

            ldot = -0.68 * lx - 0.73 * ly
            waist_factor = math.exp(-((t - 0.5) / 0.17) ** 2)
            score = 4.25 + ldot * 1.55 - waist_factor * 1.35 + shade_bias

            if score >= 5.75 and waist_factor < 0.35:
                col = cream[4]
            else:
                idx = max(1, min(6, int(round(score))))
                col = cedar[idx]
            interior[(x, y)] = col

    cv.stamp_outlined(interior, cedar[0])


def build_peanut_lift():
    rng = random.Random(7731)
    cv = SpriteCanvas(32, 32)
    soil = PAL["soil"]
    dwood = PAL["darkwood"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    cedar = PAL["cedar"]

    # Ground contact shadow underneath both ends of the lying plant
    for y in range(20, 30):
        for x in range(2, 31):
            d_left = ((x - 9.0) / 7.2) ** 2 + ((y - 25.0) / 3.4) ** 2
            d_right = ((x - 22.2) / 8.0) ** 2 + ((y - 25.2) / 3.6) ** 2
            d = min(d_left, d_right)
            if d <= 1.0:
                if d < 0.50:
                    cv.put(x, y, dwood[0])
                elif d < 0.82:
                    cv.put(x, y, soil[0])
                else:
                    cv.put(x, y, soil[1] if rng.random() > 0.35 else soil[0])

    # Small freshly-lifted soil clods & root whiskers around the pod end
    for rx0, ry0, rx1, ry1 in ((26, 10, 29, 9), (27, 20, 30, 22), (17, 26, 15, 28)):
        cv.line(rx0, ry0, rx1, ry1, soil[0])
        cv.put(rx0, ry0, soil[2])
        cv.put((rx0 + rx1) // 2, (ry0 + ry1) // 2, soil[3])

    for sx, sy, sc in ((19, 27, soil[2]), (24, 27, soil[3]), (28, 25, soil[2]), (16, 25, soil[1])):
        cv.put(sx, sy, sc)

    # Bundled crown, green haulm stems (left) and brownish pegs/gynophores (right)
    stems = {}
    for x in range(9, 17):
        for y in range(13, 21):
            if abs(y - 16.5) <= (2.4 if x >= 13 else 1.8):
                stems[(x, y)] = moss[3] if y < 17 else moss[2]
    for x in range(15, 21):
        for y in range(11, 22):
            if abs(y - 16.5) <= 3.2:
                stems[(x, y)] = cedar[3] if y < 16 else soil[2]
    cv.stamp_outlined(stems, soil[0])

    # Front/lower green oval leaflets forming the 3/4 front face of the foliage pile (left end)
    lower_ovals = [
        (4.5, 21.5, 2.7, 1.9, -15, -0.55),
        (9.5, 23.0, 2.8, 1.9, 10, -0.45),
        (13.2, 21.2, 2.5, 1.8, 22, -0.55),
        (3.8, 16.5, 2.7, 2.0, -10, -0.10),
        (8.8, 18.2, 2.8, 2.0, 6, -0.15),
        (12.8, 17.5, 2.5, 1.8, 15, -0.25),
    ]
    for cx, cy, rx, ry, ang, lb in lower_ovals:
        draw_oval_leaflet(cv, cx, cy, rx, ry, ang, lb)

    # Branching green stems visible inside the oval leaf mound
    cv.line(7, 13, 14, 16, fol[3])
    cv.line(8, 19, 14, 17, moss[3])
    cv.put(13, 15, fol[4])
    cv.put(14, 16, moss[4])

    # Top-plane green oval leaflets catching top-left light
    upper_ovals = [
        (11.5, 8.0, 2.7, 1.9, 18, 0.35),
        (5.8, 8.2, 2.8, 2.0, -14, 0.65),
        (3.8, 12.2, 2.7, 1.9, -8, 0.55),
        (12.2, 12.5, 2.6, 1.9, 12, 0.25),
        (7.8, 13.0, 2.9, 2.0, 4, 0.55),
    ]
    for cx, cy, rx, ry, ang, lb in upper_ovals:
        draw_oval_leaflet(cv, cx, cy, rx, ry, ang, lb)

    # Dense exposed bunch of waisted buff pods at the right end (layered back/bottom to front/top)
    pods = [
        (17.5, 8.5, 21.3, 7.8, 1.75, 0.95, 0.20),
        (22.5, 8.8, 26.2, 10.5, 1.75, 0.95, 0.10),
        (24.0, 14.5, 27.6, 16.2, 1.80, 0.95, -0.25),
        (23.5, 20.2, 27.2, 21.8, 1.75, 0.95, -0.55),
        (16.8, 21.2, 20.4, 23.0, 1.75, 0.95, -0.45),
        (20.6, 23.5, 24.6, 23.5, 1.80, 0.95, -0.40),
        (17.2, 13.5, 21.2, 13.5, 1.82, 0.92, 0.35),
        (20.4, 18.2, 24.4, 18.2, 1.82, 0.92, 0.15),
    ]
    for x1, y1, x2, y2, rl, rw, sb in pods:
        draw_waisted_peanut_pod(cv, x1, y1, x2, y2, rl, rw, sb)

    # Peg connections and dark lifted-soil flecks nestled between the exposed pods
    for px, py, pc in (
        (15, 12, cedar[3]), (16, 11, cedar[4]), (15, 18, cedar[2]), (16, 19, soil[2]),
        (22, 11, soil[1]), (19, 16, soil[1]), (25, 19, soil[1]), (19, 21, soil[0]),
    ):
        cv.put(px, py, pc)

    return cv.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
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
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python draw_sprites.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-crown-imperial", (32, 48), build_crown_imperial()),
        ("fa-garden-mullein-rosette", (32, 48), build_mullein_rosette()),
        ("fa-garden-peanut-lift", (32, 32), build_peanut_lift()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()