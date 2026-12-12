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
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def col(ramp, idx):
    arr = PAL[ramp]
    idx = max(0, min(len(arr) - 1, int(idx)))
    r, g, b = arr[idx]
    return (r, g, b, 255)


class Mask:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.g = [[False] * w for _ in range(h)]

    def set(self, x, y, val=True):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = val

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.g[y][x]
        return False

    def add_disk(self, cx, cy, r):
        x0 = max(0, int(math.floor(cx - r - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + r + 1)))
        y0 = max(0, int(math.floor(cy - r - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + r + 1)))
        r2 = r * r
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.g[y][x] = True

    def add_ellipse(self, cx, cy, rx, ry, angle_deg=0.0):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        rmax = max(rx, ry) + 2
        x0 = max(0, int(math.floor(cx - rmax)))
        x1 = min(self.w - 1, int(math.ceil(cx + rmax)))
        y0 = max(0, int(math.floor(cy - rmax)))
        y1 = min(self.h - 1, int(math.ceil(cy + rmax)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx, dy = x - cx, y - cy
                ux = dx * ca + dy * sa
                uy = -dx * sa + dy * ca
                if (ux / max(0.001, rx)) ** 2 + (uy / max(0.001, ry)) ** 2 <= 1.0:
                    self.g[y][x] = True

    def add_quad_bezier(self, p0, p1, p2, r0, r1, r2, steps=60):
        for i in range(steps + 1):
            t = i / float(steps)
            u = 1.0 - t
            x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
            y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
            r = u * u * r0 + 2 * u * t * r1 + t * t * r2
            self.add_disk(x, y, r)

    def is_boundary(self, x, y):
        if not self.get(x, y):
            return False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if not self.get(nx, ny):
                return True
        return False


class Layer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = [[(0, 0, 0, 0)] * w for _ in range(h)]

    def set_px(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = rgba

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def blit_to(self, dst, predicate=None):
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c[3] == 255 and (predicate is None or predicate(x, y)):
                    dst.set_px(x, y, c)

    def to_image(self):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c[3] == 255:
                    draw.point((x, y), fill=c)
        return img


def draw_contact_shadow(canvas, cx, cy, rx, ry, extra_spots=()):
    m_outer = Mask(canvas.w, canvas.h)
    m_inner = Mask(canvas.w, canvas.h)
    m_outer.add_ellipse(cx, cy, rx, ry)
    m_inner.add_ellipse(cx, cy, rx * 0.68, ry * 0.65)
    for sx, sy, sr in extra_spots:
        m_outer.add_ellipse(sx, sy, sr * 1.4, sr * 0.9)
        m_inner.add_ellipse(sx, sy, sr * 0.9, sr * 0.6)
    for y in range(canvas.h):
        for x in range(canvas.w):
            if m_inner.get(x, y):
                canvas.set_px(x, y, col("pavement", 0))
            elif m_outer.get(x, y):
                canvas.set_px(x, y, col("pavement", 1))


def build_parasol_layer(w, h, tip_x, tip_y, base_x, hem_y, loop_shadow_y):
    layer = Layer(w, h)
    # Closed ivory canopy mask (flaring out toward the pleated hem)
    canopy = Mask(w, h)
    y_start = tip_y + 4
    span_y = float(hem_y - y_start)
    for y in range(y_start, hem_y + 3):
        t = max(0.0, min(1.08, (y - y_start) / span_y))
        cx = tip_x + (base_x - tip_x) * min(1.0, t)
        if t < 0.45:
            hw = 1.25 + 2.05 * (t / 0.45)
        else:
            u = (t - 0.45) / 0.55
            hw = 3.30 + 2.45 * (u ** 1.18)
        for x in range(int(math.floor(cx - hw - 1)), int(math.ceil(cx + hw + 1)) + 1):
            if abs(x - cx) <= hw:
                rel = (x - cx) / max(0.5, hw)
                # 3 scalloped pleats at the bottom hem
                scallop = 1.15 * abs(math.cos(rel * 1.5 * math.pi))
                y_limit = hem_y - 0.5 + scallop
                if y <= y_limit:
                    canopy.set(x, y, True)

    # Short wooden shaft nib poking out below the folded canopy into the root cradle
    shaft = Mask(w, h)
    for y in range(hem_y + 1, hem_y + 4):
        for x in range(int(round(base_x)) - 1, int(round(base_x)) + 2):
            shaft.set(x, y, True)
    for y in range(h):
        for x in range(w):
            if shaft.get(x, y):
                if x == int(round(base_x)):
                    layer.set_px(x, y, col("wood", 4 if y < hem_y + 3 else 0))
                else:
                    layer.set_px(x, y, col("wood", 0))

    # Render ivory canopy with 3 longitudinal pleats and top-left light
    for y in range(h):
        t = max(0.0, min(1.0, (y - y_start) / max(1.0, span_y)))
        cx = tip_x + (base_x - tip_x) * t
        hw = 1.25 + 2.05 * (t / 0.45) if t < 0.45 else 3.30 + 2.45 * (((t - 0.45) / 0.55) ** 1.18)
        for x in range(w):
            if not canopy.get(x, y):
                continue
            if canopy.is_boundary(x, y):
                layer.set_px(x, y, col("cream", 0))
                continue
            rel = (x - cx) / max(0.8, hw)  # -1..1 across canopy
            # Pleat ridge modulation + overall cylinder top-left lighting
            if rel < -0.32:
                # Left lit pleat
                pleat_pos = (rel + 1.0) / 0.68
                shade = 6 if pleat_pos < 0.55 else 5
            elif rel < 0.32:
                # Center pleat
                pleat_pos = (rel + 0.32) / 0.64
                if pleat_pos < 0.16:
                    shade = 3  # pleat crease
                elif pleat_pos < 0.62:
                    shade = 5
                else:
                    shade = 4
            else:
                # Right shaded pleat
                pleat_pos = (rel - 0.32) / 0.68
                if pleat_pos < 0.18:
                    shade = 2  # pleat crease
                elif pleat_pos < 0.55:
                    shade = 3
                else:
                    shade = 1

            # Upper taper catches slightly brighter top light; cast shadow right under willow loop
            if y < y_start + 5 and shade < 6:
                shade = min(6, shade + 1)
            if loop_shadow_y <= y <= loop_shadow_y + 2:
                shade = max(1, shade - 1)
            # Subtle warm hem trim highlight on left scallop crests
            if y >= hem_y - 1 and shade >= 4:
                shade = min(6, shade)
            layer.set_px(x, y, col("cream", shade))

    # Pointed tip finial (ivory/golden elven spire tapering to 1px point)
    tx = int(round(tip_x))
    layer.set_px(tx, tip_y, col("yellow", 0))
    for dy, shades in (
        (1, (0, 5, 0)),
        (2, (0, 4, 0)),
        (3, (0, 4, 1)),
        (4, (0, 5, 3, 0)),
    ):
        yy = tip_y + dy
        if len(shades) == 3:
            for i, s in enumerate(shades):
                layer.set_px(tx - 1 + i, yy, col("yellow", s))
        else:
            for i, s in enumerate(shades):
                layer.set_px(tx - 1 + i, yy, col("yellow", s))

    return layer


def make_umbrella_stand():
    w, h = 32, 48
    canvas = Layer(w, h)

    # 1. Soft opaque contact shadow under tripod feet
    draw_contact_shadow(
        canvas,
        15.5,
        43.2,
        10.8,
        2.6,
        extra_spots=((5.5, 43.0, 2.2), (25.5, 43.0, 2.2), (15.5, 45.0, 2.4)),
    )

    # 2. Build Tripod Root Foot & Cradle Cup (wood ramp)
    roots_mask = Mask(w, h)
    # Central root cradle hub where parasol bases sit
    roots_mask.add_ellipse(15.5, 36.8, 5.2, 2.3)
    # Three distinct spreading tripod root feet (left, right, front-center)
    roots_mask.add_quad_bezier((13.5, 37.0), (8.5, 38.5), (5.0, 43.0), 2.1, 1.7, 1.25)
    roots_mask.add_disk(4.5, 43.0, 1.1)
    roots_mask.add_quad_bezier((17.5, 37.0), (22.5, 38.5), (26.0, 43.0), 2.1, 1.7, 1.25)
    roots_mask.add_disk(26.5, 43.0, 1.1)
    roots_mask.add_quad_bezier((15.5, 37.5), (15.2, 41.2), (15.5, 45.0), 2.2, 1.85, 1.35)

    # Rear-right & left lower wooden brace roots rising toward the willow loop
    stem_back_mask = Mask(w, h)
    stem_back_mask.add_quad_bezier((18.8, 36.2), (24.5, 30.5), (25.8, 21.5), 1.45, 1.3, 1.35)

    for y in range(h):
        for x in range(w):
            if stem_back_mask.get(x, y):
                if stem_back_mask.is_boundary(x, y):
                    canvas.set_px(x, y, col("wood", 0))
                else:
                    canvas.set_px(x, y, col("wood", 3 if x <= 24 else 2))

    # Pre-render tripod root layer
    roots_layer = Layer(w, h)
    for y in range(h):
        for x in range(w):
            if not roots_mask.get(x, y):
                continue
            if roots_mask.is_boundary(x, y):
                roots_layer.set_px(x, y, col("wood", 0))
                continue
            # Top-left directional wood shading + 3/4 cradle cup depth
            if y <= 36 and 12 <= x <= 19:
                # Top hollow of root cradle cup
                roots_layer.set_px(x, y, col("wood", 2 if x < 16 else 1))
            else:
                dx = x - 15.5
                if dx < -3.0:
                    shade = 5 if y < 41 else 4
                elif abs(dx) <= 2.4 and y >= 38:
                    # Front-center tripod leg pops forward with bright left ridge
                    shade = 6 if dx <= -0.3 else (4 if dx <= 0.8 else 2)
                elif dx < 2.0:
                    shade = 4 if y < 39 else 3
                else:
                    shade = 3 if y < 40 else 2
                if (x + y) % 5 == 0 and 2 <= shade <= 5:
                    shade = min(6, shade + 1)
                roots_layer.set_px(x, y, col("wood", shade))
    # Internal crease around front-center tripod root leg so all 3 legs read distinctly
    for yy in (38, 39):
        roots_layer.set_px(13, yy, col("wood", 1))
        roots_layer.set_px(18, yy, col("wood", 0))

    # Draw back lip of root cradle first
    roots_layer.blit_to(canvas, lambda x, y: y <= 36)

    # 3. Build Thick Tilted Willow Loop + Fiddlehead Spiral + Left Willow Stalk (moss ramp)
    willow_mask = Mask(w, h)
    loop_cx, loop_cy = 16.6, 19.3
    loop_rx, loop_ry = 9.8, 4.4
    tilt_rad = math.radians(13.0)
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)

    for i in range(180):
        ang = (2.0 * math.pi * i) / 180.0
        ex = loop_rx * math.cos(ang)
        ey = loop_ry * math.sin(ang)
        px = loop_cx + ex * ct - ey * st
        py = loop_cy + ex * st + ey * ct
        # Front arc slightly thicker in 3/4 view
        tube_r = 1.95 if math.sin(ang) > 0 else 1.55
        willow_mask.add_disk(px, py, tube_r)

    # Left main willow stalk rising from root hub up into loop & curling into a fiddlehead spiral
    willow_mask.add_quad_bezier((12.2, 36.2), (6.6, 29.5), (6.8, 17.8), 1.6, 1.55, 1.75)
    # Fiddlehead fern/willow coil on the upper-left crest of the tilted loop
    spiral_pts = [
        (6.8, 17.2, 1.65),
        (5.2, 14.5, 1.55),
        (3.6, 13.5, 1.45),
        (2.8, 15.0, 1.35),
        (3.4, 16.8, 1.25),
        (5.0, 16.9, 1.15),
        (5.3, 15.4, 1.05),
    ]
    for i in range(len(spiral_pts) - 1):
        x0, y0, r0 = spiral_pts[i]
        x1, y1, r1 = spiral_pts[i + 1]
        for s in range(12):
            f = s / 11.0
            willow_mask.add_disk(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r0 + (r1 - r0) * f)

    willow_layer = Layer(w, h)
    for y in range(h):
        for x in range(w):
            if not willow_mask.get(x, y):
                continue
            if willow_mask.is_boundary(x, y):
                willow_layer.set_px(x, y, col("moss", 0))
                continue
            # Distinguish back half vs front half & top-left illumination
            is_back = (y < 19) and (9 <= x <= 24)
            if is_back:
                shade = 3 if not willow_mask.get(x, y - 1) or not willow_mask.get(x, y - 2) else 1
                if x < 15 and shade < 3:
                    shade += 1
            else:
                # Top edge of thick front willow loop & fiddlehead catches bright top-left light
                top_dist = 0
                while top_dist < 4 and willow_mask.get(x, y - 1 - top_dist):
                    top_dist += 1
                if top_dist == 0:
                    shade = 5 if x < 18 else 4
                elif top_dist == 1:
                    shade = 4 if x < 20 else 3
                else:
                    shade = 2 if x < 18 else 1
                # Twisted willow strand diagonal texture
                if (x + y) % 4 == 0 and 1 < shade < 5:
                    shade += 1
            willow_layer.set_px(x, y, col("moss", shade))

    # Accent inner curl crease of the fiddlehead so the coil reads unmistakably at 1x
    willow_layer.set_px(4, 15, col("moss", 0))
    willow_layer.set_px(4, 14, col("moss", 1))
    willow_layer.set_px(5, 15, col("moss", 5))

    # Stamp back arch of tilted willow loop behind the parasols
    willow_layer.blit_to(canvas, lambda x, y: y <= 18 and x >= 8)

    # 4. Draw Two Closed Ivory Parasols standing through the tilted loop
    parasol_left = build_parasol_layer(w, h, tip_x=12.0, tip_y=1, base_x=12.5, hem_y=33, loop_shadow_y=22)
    parasol_right = build_parasol_layer(w, h, tip_x=22.0, tip_y=4, base_x=19.2, hem_y=34, loop_shadow_y=23)
    parasol_left.blit_to(canvas)
    parasol_right.blit_to(canvas)

    # 5. Stamp front of Tripod Root Foot below the spreading canopies
    roots_layer.blit_to(canvas, lambda x, y: y >= 37)

    # 6. Stamp front thick rim of Tilted Willow Loop, Fiddlehead Spiral, and Left Stalk
    willow_layer.blit_to(canvas, lambda x, y: y >= 19 or x <= 8 or x >= 25)

    return canvas.to_image()


def make_lily_bird_feeder():
    w, h = 32, 32
    canvas = Layer(w, h)
    rng = random.Random(101)

    # 1. Soft opaque contact shadow under the three spreading feet
    draw_contact_shadow(
        canvas,
        15.5,
        28.2,
        10.5,
        2.1,
        extra_spots=((5.5, 28.0, 2.0), (25.5, 28.0, 2.0), (15.5, 29.2, 2.2)),
    )

    # 2. Short Green Stem, Calyx & Three Spreading Feet (foliage ramp)
    stem_mask = Mask(w, h)
    # Sepal calyx collar hugging cup bottom
    stem_mask.add_ellipse(15.5, 20.5, 5.6, 1.9)
    # Short vertical green stem
    for y in range(21, 26):
        for x in range(13, 19):
            stem_mask.set(x, y, True)
    # Three spreading organic feet (left, right, front-center)
    stem_mask.add_quad_bezier((13.5, 24.5), (9.0, 25.5), (4.5, 27.8), 1.85, 1.6, 1.15)
    stem_mask.add_quad_bezier((17.5, 24.5), (22.0, 25.5), (26.5, 27.8), 1.85, 1.6, 1.15)
    stem_mask.add_quad_bezier((15.5, 24.8), (15.5, 27.0), (15.5, 29.2), 2.1, 1.85, 1.25)

    for y in range(h):
        for x in range(w):
            if not stem_mask.get(x, y):
                continue
            if stem_mask.is_boundary(x, y):
                canvas.set_px(x, y, col("foliage", 0))
                continue
            dx = x - 15.5
            if abs(dx) <= 2.2 and y >= 25:
                # Front-center foot lit on top-left
                shade = 5 if dx <= -0.3 else (4 if dx <= 0.8 else 2)
            elif dx < -2.0:
                shade = 5 if not stem_mask.get(x, y - 2) else 4
            elif dx < 1.5:
                shade = 4 if y < 25 else 3
            else:
                shade = 3 if not stem_mask.get(x, y - 2) else 2
            if y <= 21:
                shade = max(1, shade - 1)  # shadow directly under broad lily cup
            canvas.set_px(x, y, col("foliage", shade))
    # Foot overlap crease around front-center foot
    canvas.set_px(13, 26, col("foliage", 1))
    canvas.set_px(18, 26, col("foliage", 0))

    # 3. Broad White Lily Cup with Six Raised Petal Tips
    # 6 distinct raised petal tips around the 3/4 rim:
    # Back-left (9,2), Back-right (22,2), Far-left (2,6), Far-right (29,6), Front-left (9,10), Front-right (22,10)
    back_top_y = [99] * w
    for x in range(2, 30):
        # Baseline inner rim curve across back & sides
        nx = (x - 15.5) / 13.5
        base = 5.6 + 2.4 * (nx * nx)
        # Subtract peaks for the 4 back/side raised petal tips
        p_bl = 3.8 * math.exp(-((x - 9.0) / 2.3) ** 2)
        p_br = 3.8 * math.exp(-((x - 22.0) / 2.3) ** 2)
        p_fl = 3.6 * math.exp(-((x - 2.3) / 1.9) ** 2)
        p_fr = 3.6 * math.exp(-((x - 28.7) / 1.9) ** 2)
        back_top_y[x] = int(round(base - max(p_bl, p_br, p_fl, p_fr)))
    # Crisp 1px pointed tips at exact petal peaks
    back_top_y[9] = 2
    back_top_y[22] = 2
    back_top_y[2] = 6
    back_top_y[29] = 6

    cup_bot_y = [0] * w
    for x in range(2, 30):
        adx = abs(x - 15.5)
        if adx <= 5.5:
            yb = 20.0 - 0.15 * (5.5 - adx)
        else:
            u = (adx - 5.5) / 8.0
            yb = 20.0 - 11.5 * (u ** 1.45)
        cup_bot_y[x] = int(round(yb))
    cup_bot_y[2] = max(cup_bot_y[2], 8)
    cup_bot_y[29] = max(cup_bot_y[29], 8)

    full_cup = Mask(w, h)
    for x in range(2, 30):
        for y in range(back_top_y[x], cup_bot_y[x] + 1):
            full_cup.set(x, y, True)

    # Draw inner back wall of white lily cup first
    for y in range(h):
        for x in range(w):
            if not full_cup.get(x, y):
                continue
            if full_cup.is_boundary(x, y):
                canvas.set_px(x, y, col("white", 0))
                continue
            # Concave interior shading: top-left light illuminates right inner wall, shades left inner wall
            if x < 11:
                shade = 3 if y > back_top_y[x] + 2 else 4
            elif x < 18:
                shade = 4 if y > 6 else 5
            else:
                shade = 6 if y < 8 else 5
            # Subtle vertical petal midribs on back petals
            if x in (9, 22) and y <= 7:
                shade = min(6, shade + 1)
            if x in (15, 16) and y <= 8:
                shade = 2  # cleft crease between back-left and back-right petals
            canvas.set_px(x, y, col("white", shade))

    # 4. Golden Grain Mound inside the basin (visible between all 6 raised petal tips)
    grain_mask = Mask(w, h)
    grain_mask.add_ellipse(15.5, 9.6, 10.6, 4.1)
    grain_mask.add_ellipse(15.5, 8.8, 7.6, 3.3)
    for y in range(h):
        for x in range(w):
            if not grain_mask.get(x, y):
                continue
            # Keep grain strictly inside the lily cup walls
            if not full_cup.get(x, y) or full_cup.is_boundary(x, y):
                continue
            if y <= back_top_y[x]:
                continue
            if grain_mask.is_boundary(x, y) and y <= 8:
                canvas.set_px(x, y, col("yellow", 1 if x > 12 else 0))
                continue
            # Seed cluster texture with top-left golden lighting
            dx = (x - 14.0) / 10.0
            dy = (y - 8.2) / 4.0
            dist = dx * dx + dy * dy
            base_s = 5 if dist < 0.25 else (4 if dist < 0.65 else 3)
            if x > 21 or y > 12:
                base_s = max(1, base_s - 1)
            # Crisp individual grain texture
            speck = (x * 7 + y * 13 + rng.randint(0, 1)) % 5
            if speck == 0:
                shade = min(5, base_s + 1)
            elif speck == 1:
                shade = max(1, base_s - 1)
            elif speck == 2 and y >= 9:
                shade = max(0, base_s - 2)
            else:
                shade = base_s
            canvas.set_px(x, y, col("yellow", shade))

    # 5. Front White Lily Chalice & Front Raised Petal Tips overlapping in front of the golden grain
    front_top_y = [99] * w
    for x in range(2, 30):
        if x <= 4:
            front_top_y[x] = back_top_y[x]
        elif x >= 27:
            front_top_y[x] = back_top_y[x]
        else:
            # Base valley dips down to y=13..14 so golden grain shows prominently between tips
            nx = (x - 15.5) / 11.0
            valley = 13.7 - 1.5 * (nx * nx)
            # Two raised front petal tips at x=9 and x=22 rising up to y=10!
            p_fl = 3.7 * math.exp(-((x - 9.2) / 2.15) ** 2)
            p_fr = 3.7 * math.exp(-((x - 21.8) / 2.15) ** 2)
            front_top_y[x] = int(round(valley - max(p_fl, p_fr)))
    front_top_y[9] = 10
    front_top_y[22] = 10

    front_mask = Mask(w, h)
    for x in range(2, 30):
        y0 = max(back_top_y[x], front_top_y[x])
        for y in range(y0, cup_bot_y[x] + 1):
            if full_cup.get(x, y):
                front_mask.set(x, y, True)

    for y in range(h):
        for x in range(w):
            if not front_mask.get(x, y):
                continue
            if front_mask.is_boundary(x, y):
                canvas.set_px(x, y, col("white", 0))
                continue
            # Convex 3D outer lily petals lit from top-left
            dx = x - 15.5
            below_rim = y - front_top_y[x]
            if dx < -3.0:
                shade = 6 if below_rim <= 3 and y < 16 else (5 if y < 18 else 4)
            elif dx < 1.0:
                shade = 5 if y < 17 else 4
            elif dx < 6.5:
                shade = 5 if below_rim <= 2 else (4 if y < 17 else 3)
            else:
                shade = 3 if y < 15 else (2 if y < 18 else 1)

            # Sculpted petal overlap creases curving down to the green calyx
            if (x == 15 and y >= 15) or (x == 7 and 13 <= y <= 17) or (x == 24 and 13 <= y <= 17):
                shade = max(1, shade - 2)
            elif (x in (9, 22)) and below_rim in (1, 2):
                shade = min(6, shade + 1)  # raised front petal midrib highlight
            canvas.set_px(x, y, col("white", shade))

    return canvas.to_image()


def build_beech_shelf_layer(w, h, x_attach, x_tip, cy, max_hy):
    layer = Layer(w, h)
    top_mask = Mask(w, h)
    full_mask = Mask(w, h)

    x_min = min(x_attach, x_tip)
    x_max = max(x_attach, x_tip)
    span = float(max(1, x_max - x_min))

    mid_y_at = {}
    for x in range(x_min, x_max + 1):
        # t = 0 at trunk petiole attachment, t = 1 at pointed beech-leaf tip
        t = abs(x - x_attach) / span
        # Gentle organic arch along leaf blade
        ymid = cy - 0.7 * math.sin(math.pi * t)
        mid_y_at[x] = ymid

        if t >= 0.96:
            hy = 0.2
        else:
            # Broad beech-leaf oval blade with subtle serrated teeth along margin
            teeth = 0.48 * math.sin(t * math.pi * 7.0) if 0.14 < t < 0.90 else 0.0
            hy = max_hy * (math.sin(math.pi * (t ** 0.72))) * (1.0 - 0.12 * t) + teeth
            hy = max(0.6, hy)

        y_top = int(round(ymid - hy * 0.88))
        y_front_lip = int(round(ymid + hy * 0.95))
        # 2px front shelf thickness along broad blade, tapering to 1px at pointed tip
        thick = 1 if t > 0.86 else 2
        for y in range(y_top, y_front_lip + 1):
            top_mask.set(x, y, True)
            full_mask.set(x, y, True)
        for y in range(y_front_lip + 1, y_front_lip + thick + 1):
            full_mask.set(x, y, True)

    # Ensure crisp 1px sharp leaf point at x_tip
    tip_y = int(round(cy))
    full_mask.set(x_tip, tip_y, True)
    top_mask.set(x_tip, tip_y, True)

    direction = 1 if x_tip > x_attach else -1
    for y in range(h):
        for x in range(w):
            if not full_mask.get(x, y):
                continue
            if full_mask.is_boundary(x, y):
                layer.set_px(x, y, col("foliage", 0))
                continue

            if not top_mask.get(x, y):
                # Front shelf rim / thickness showing depth in 3/4 view
                shade = 2 if x < 16 else 1
                layer.set_px(x, y, col("foliage", shade))
                continue

            # Top plane of broad beech-leaf shelf (clearly visible flat horizontal surface)
            ymid = mid_y_at.get(x, cy)
            dy = y - ymid
            # Top-left lighting across leaf surface
            if x < 14 and dy <= 0:
                shade = 5
            elif x < 21 and dy <= 1.2:
                shade = 4
            else:
                shade = 3

            # Front lip highlight separating flat top plane from front thickness
            if not top_mask.get(x, y + 1):
                shade = min(5, shade + 1) if x < 20 else shade

            # Beech-leaf central midrib and herringbone parallel lateral veins
            rel_x = (x - x_attach) * direction
            if abs(dy) <= 0.48 and 1 <= rel_x <= span - 2:
                shade = 6
            elif 0.48 < dy <= 1.35 and 2 <= rel_x <= span - 3:
                shade = max(2, shade - 1)  # subtle midrib shadow
            else:
                # Diagonal herringbone beech veins angling toward tip
                vein_coord = rel_x - abs(dy) * 1.45
                if rel_x > 2 and abs(dy) >= 1.1 and int(round(vein_coord)) % 4 == 0:
                    shade = min(6, shade + 1)

            layer.set_px(x, y, col("foliage", shade))

    return layer


def make_beech_corner_shelf():
    w, h = 32, 48
    canvas = Layer(w, h)

    # 1. Soft opaque contact shadow under flared root base
    draw_contact_shadow(
        canvas,
        15.5,
        44.2,
        11.2,
        2.3,
        extra_spots=((6.0, 43.5, 2.0), (11.5, 45.0, 2.1), (20.0, 45.0, 2.1), (25.5, 43.5, 2.0)),
    )

    # 2. Single Forked Trunk & Flared Root Base (wood ramp)
    trunk_mask = Mask(w, h)
    # Flared root base with 4 distinct spreading buttresses
    trunk_mask.add_quad_bezier((14.0, 36.5), (10.0, 40.5), (5.5, 43.2), 2.3, 1.9, 1.3)
    trunk_mask.add_quad_bezier((14.8, 37.0), (12.8, 41.5), (11.2, 44.8), 2.4, 2.0, 1.45)
    trunk_mask.add_quad_bezier((16.4, 37.0), (18.4, 41.5), (20.2, 44.8), 2.4, 2.0, 1.45)
    trunk_mask.add_quad_bezier((17.2, 36.5), (21.2, 40.5), (25.5, 43.2), 2.3, 1.9, 1.3)
    trunk_mask.add_ellipse(15.6, 41.2, 5.8, 3.0)

    # Single lower trunk rising from flared roots to the fork junction at y=20
    trunk_mask.add_quad_bezier((15.6, 39.0), (15.2, 29.0), (15.5, 19.5), 2.9, 2.55, 2.45)

    # Forked upper trunk: Left Fork Branch & Right Fork Branch rising clearly through top
    trunk_mask.add_quad_bezier((14.8, 20.0), (11.6, 12.0), (10.2, 2.2), 2.1, 1.75, 1.25)
    trunk_mask.add_quad_bezier((16.4, 20.0), (19.6, 12.0), (21.0, 3.2), 2.1, 1.75, 1.25)

    trunk_layer = Layer(w, h)
    for y in range(h):
        for x in range(w):
            if not trunk_mask.get(x, y):
                continue
            if trunk_mask.is_boundary(x, y):
                trunk_layer.set_px(x, y, col("wood", 0))
                continue

            # Cylindrical shading for left fork, right fork, single trunk, and flared roots
            if y < 19:
                # Separate cylindrical shading for each branch of the fork
                branch_cx = 11.4 + (y - 2) * 0.18 if x <= 15 else 20.6 - (y - 3) * 0.18
                dx = x - branch_cx
                shade = 5 if dx < -0.4 else (4 if dx < 0.6 else 2)
            elif y < 37:
                dx = x - 15.4
                shade = 6 if dx < -1.3 else (5 if dx < -0.2 else (4 if dx < 1.0 else 2))
            else:
                # Flared root buttresses with bark grooves between roots
                dx = x - 15.6
                if dx < -4.5:
                    shade = 5
                elif -3.2 <= dx <= -2.0 and y >= 41:
                    shade = 2  # root groove
                elif dx < 0.0:
                    shade = 5 if y < 43 else 4
                elif 0.0 <= dx <= 1.2 and y >= 41:
                    shade = 1  # central root groove
                elif dx < 4.5:
                    shade = 4 if dx < 3.2 else 2
                else:
                    shade = 2

            # Subtle vertical bark texture & cast shadows underneath the 3 shelves
            if (x * 3 + y) % 7 == 0 and 2 <= shade <= 5 and y < 38:
                shade = max(1, shade - 1)
            if y in (15, 16, 26, 27, 37, 38):
                shade = max(1, shade - 2)
            trunk_layer.set_px(x, y, col("wood", shade))

    trunk_layer.blit_to(canvas)

    # 3. Three Broad Beech-Leaf Shelves spiraling around the forked trunk (alternating Left, Right, Left)
    # Bottom Shelf (Shelf 1): wraps around lower trunk, pointed tip LEFT at x=2
    shelf_bot = build_beech_shelf_layer(w, h, x_attach=23, x_tip=2, cy=31.5, max_hy=4.2)
    shelf_bot.blit_to(canvas)
    # Spiral wrap: trunk rises out of the back-right petiole collar of Bottom Shelf
    trunk_layer.blit_to(canvas, lambda x, y: 26 <= y <= 31 and 14 <= x <= 19)
    for xx in range(14, 19):
        if trunk_mask.get(xx, 31) and not trunk_mask.is_boundary(xx, 31):
            canvas.set_px(xx, 31, col("foliage", 0))

    # Middle Shelf (Shelf 2): spirals opposite way around fork junction, pointed tip RIGHT at x=29
    shelf_mid = build_beech_shelf_layer(w, h, x_attach=8, x_tip=29, cy=20.8, max_hy=4.0)
    shelf_mid.blit_to(canvas)
    # Spiral wrap: Left Fork branch rises in front of the back petiole collar of Middle Shelf
    trunk_layer.blit_to(canvas, lambda x, y: 15 <= y <= 20 and 10 <= x <= 15)
    for xx in range(11, 15):
        if trunk_mask.get(xx, 20) and not trunk_mask.is_boundary(xx, 20):
            canvas.set_px(xx, 20, col("foliage", 0))

    # Top Shelf (Shelf 3): spirals back around upper fork, pointed tip LEFT at x=3
    shelf_top = build_beech_shelf_layer(w, h, x_attach=22, x_tip=3, cy=10.0, max_hy=3.8)
    shelf_top.blit_to(canvas)
    # Spiral wrap: Right Fork branch rises in front of the back-right petiole collar of Top Shelf
    trunk_layer.blit_to(canvas, lambda x, y: 2 <= y <= 9 and 18 <= x <= 23)
    for xx in range(19, 22):
        if trunk_mask.get(xx, 9) and not trunk_mask.is_boundary(xx, 9):
            canvas.set_px(xx, 9, col("foliage", 0))

    return canvas.to_image()


def verify_sprite(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Output directory argument sys.argv[1] is required.")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elf-fiddlehead-umbrella-stand", (32, 48), make_umbrella_stand()),
        ("fa-elf-lily-seed-bird-feeder", (32, 32), make_lily_bird_feeder()),
        ("fa-elf-beech-leaf-corner-shelf", (32, 48), make_beech_corner_shelf()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()