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


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px_access[ix, iy] = col

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px_access[ix, iy]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.px(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(int(y1), int(y2) + 1):
            self.hline(x1, x2, y, col)

    def line(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, fill_col, outline_col=None):
        ipts = [(int(round(x)), int(round(y))) for x, y in pts]
        self.draw.polygon(ipts, fill=fill_col, outline=outline_col)

    def ellipse_fill(self, cx, cy, rx, ry, col):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0
                ny = (y - cy) / ry if ry > 0 else 0
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    pix = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_sawtooth_leaf(c, x0, y0, cx, cy, x1, y1, base_hw=1.8, tier=1, teeth_sides=(1, -1)):
    fol = PAL["foliage"]
    steps = 28
    spine = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * x0 + 2 * mt * t * cx + t * t * x1
        by = mt * mt * y0 + 2 * mt * t * cy + t * t * y1
        tx = 2 * mt * (cx - x0) + 2 * t * (x1 - cx)
        ty = 2 * mt * (cy - y0) + 2 * t * (y1 - cy)
        ln = math.hypot(tx, ty) or 1.0
        tx /= ln
        ty /= ln
        nx, ny = -ty, tx
        spine.append((t, bx, by, tx, ty, nx, ny))

    # Pass 1: dark outline silhouette
    for t, bx, by, tx, ty, nx, ny in spine:
        if t > 0.94:
            c.px(round(bx), round(by), fol[0])
            continue
        hw = base_hw * (1.0 - 0.80 * (t ** 1.25))
        span = hw + 0.78
        samples = max(3, int(math.ceil(span * 4)))
        for s in range(-samples, samples + 1):
            d = (s / samples) * span
            c.px(round(bx + nx * d), round(by + ny * d), fol[0])

    # Pass 2: shaded V-channeled blade interior
    light_x, light_y = -0.707, -0.707
    for t, bx, by, tx, ty, nx, ny in spine:
        if t > 0.90:
            continue
        hw = base_hw * (1.0 - 0.82 * (t ** 1.25))
        if hw < 0.35:
            col_tip = fol[5] if tier >= 2 else fol[3]
            c.px(round(bx), round(by), col_tip)
            continue
        n_dot = nx * light_x + ny * light_y
        samples = max(3, int(math.ceil(hw * 4)))
        for s in range(-samples, samples + 1):
            d = (s / samples) * hw
            side_light = (1.0 if d >= 0 else -1.0) * n_dot
            if abs(d) < 0.32:
                # Central stiff leaf groove
                idx = 2 if tier == 0 else (3 if tier == 1 else 4)
            else:
                base_idx = 2 if tier == 0 else (3 if tier == 1 else 4)
                if side_light > 0.15:
                    idx = min(6, base_idx + (2 if (0.2 < t < 0.72 and tier >= 1) else 1))
                elif side_light < -0.2:
                    idx = max(1, base_idx - 1)
                else:
                    idx = base_idx
            if t < 0.18:
                idx = max(1, idx - 1)
            c.px(round(bx + nx * d), round(by + ny * d), fol[idx])

    # Pass 3: crisp sawtooth spines along leaf edges
    tooth_ts = (0.28, 0.52, 0.74)
    for tt in tooth_ts:
        idx_s = min(steps, max(0, int(round(tt * steps))))
        t, bx, by, tx, ty, nx, ny = spine[idx_s]
        hw = base_hw * (1.0 - 0.80 * (t ** 1.25))
        for sgn in teeth_sides:
            # Sawtooth spine tip jutting outward & slightly toward leaf apex
            sx = round(bx + nx * sgn * (hw + 1.15) + tx * 0.45)
            sy = round(by + ny * sgn * (hw + 1.15) + ty * 0.45)
            side_light = sgn * (nx * light_x + ny * light_y)
            spine_col = fol[5] if (side_light > 0 and tier >= 1) else (fol[4] if tier >= 1 else fol[2])
            c.px(sx, sy, fol[0])
            ix = round(bx + nx * sgn * (hw + 0.45) + tx * 0.25)
            iy = round(by + ny * sgn * (hw + 0.45) + ty * 0.25)
            c.px(ix, iy, spine_col)


def build_pineapple_crown_shipment():
    c = SpriteCanvas(32, 32)
    fol = PAL["foliage"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    strw = PAL["straw"]
    kur = PAL["kuro"]
    stl = PAL["steel"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    c.hline(8, 23, 30, asp[1])
    c.hline(6, 25, 29, asp[1])
    c.hline(9, 22, 29, asp[0])
    c.hline(6, 25, 28, asp[0])

    # 2. Three fanning cut pineapple crowns (back-center first, then left & right)
    # Center-back crown (base at x=16, y=15)
    draw_sawtooth_leaf(c, 16, 14, 12, 8, 10, 2, base_hw=1.7, tier=0, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 16, 14, 20, 8, 22, 2, base_hw=1.7, tier=0, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 16, 14, 15, 7, 16, 1, base_hw=1.9, tier=1, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 15, 14, 12, 9, 9, 5, base_hw=1.6, tier=1, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 17, 14, 20, 9, 23, 5, base_hw=1.6, tier=1, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 16, 15, 14, 10, 13, 6, base_hw=1.5, tier=2, teeth_sides=(1,))
    draw_sawtooth_leaf(c, 16, 15, 18, 10, 19, 6, base_hw=1.5, tier=2, teeth_sides=(-1,))

    # Left crown fanning up-left (base at x=9, y=17)
    draw_sawtooth_leaf(c, 9, 16, 6, 10, 5, 3, base_hw=1.7, tier=0, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 10, 16, 11, 11, 12, 6, base_hw=1.5, tier=0, teeth_sides=(-1,))
    draw_sawtooth_leaf(c, 9, 16, 4, 11, 2, 6, base_hw=1.8, tier=1, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 8, 17, 3, 14, 1, 11, base_hw=1.7, tier=1, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 9, 16, 7, 11, 8, 6, base_hw=1.6, tier=2, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 9, 17, 5, 15, 3, 14, base_hw=1.4, tier=2, teeth_sides=(1,))

    # Right crown fanning up-right (base at x=23, y=17)
    draw_sawtooth_leaf(c, 23, 16, 26, 10, 27, 3, base_hw=1.7, tier=0, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 22, 16, 21, 11, 20, 6, base_hw=1.5, tier=0, teeth_sides=(1,))
    draw_sawtooth_leaf(c, 23, 16, 28, 11, 30, 6, base_hw=1.8, tier=1, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 24, 17, 29, 14, 30, 11, base_hw=1.7, tier=1, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 23, 16, 25, 11, 24, 6, base_hw=1.6, tier=2, teeth_sides=(1, -1))
    draw_sawtooth_leaf(c, 23, 17, 27, 15, 29, 14, base_hw=1.4, tier=1, teeth_sides=(-1,))

    # Short 3/4 top-down rosette whorl leaves curling forward over each crown core
    for rx, ry, lx in ((16, 14, 16), (9, 16, 8), (23, 16, 24)):
        c.hline(rx - 2, rx + 2, ry - 2, fol[1])
        c.hline(rx - 1, rx + 1, ry - 3, fol[4])
        c.px(lx, ry - 4, fol[6])
        c.px(rx - 2, ry - 1, fol[5])
        c.px(rx + 2, ry - 1, fol[2])

    # Crisp hand-tuned sawtooth notches on key outer leaf blades for unmistakable 1x silhouette
    saw_highlights = [
        (3, 8, fol[5]), (2, 8, fol[0]), (4, 5, fol[6]), (3, 5, fol[0]),
        (14, 3, fol[6]), (14, 4, fol[0]), (18, 3, fol[4]), (18, 4, fol[0]),
        (28, 5, fol[4]), (29, 5, fol[0]), (29, 8, fol[4]), (30, 8, fol[0]),
        (2, 12, fol[5]), (1, 12, fol[0]), (29, 12, fol[3]), (30, 12, fol[0]),
    ]
    for sx, sy, scol in saw_highlights:
        c.px(sx, sy, scol)

    # 3. Cut pineapple fruit crown bases nestled in the top plane of the ochre wrapping
    # Three scaly golden-orange cut collars visible in 3/4 view (y=14..19)
    crown_bases = [
        (16, 15.5, 3.3, 1.8),  # center-back cut crown base
        (9, 17.2, 3.4, 1.9),   # left cut crown base
        (23, 17.2, 3.4, 1.9),  # right cut crown base
    ]
    for bx, by, brx, bry in crown_bases:
        c.ellipse_fill(bx, by, brx + 0.6, bry + 0.5, org[0])
        c.ellipse_fill(bx, by, brx, bry, org[2])
        for dy in (-1, 0, 1):
            for dx in range(-2, 3):
                px_x, px_y = int(round(bx + dx)), int(round(by + dy))
                if (dx + dy) % 2 == 0:
                    c.px(px_x, px_y, org[4] if dx <= 0 else org[3])
                else:
                    c.px(px_x, px_y, org[1])

    # 4. Single ochre root wrapping bundle (3/4 top-down gathered collar + rounded woven body)
    # Back/side ochre collar rim behind and around the 3 bases
    c.hline(5, 7, 16, yel[0])
    c.hline(24, 26, 16, yel[0])
    c.px(4, 17, yel[0])
    c.px(27, 17, yel[0])
    c.px(5, 17, yel[4])
    c.px(26, 17, yel[2])

    # Bundle body row profile: bulges slightly above & below the cinched tarred strap
    row_spans = {
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
    }
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 28:
                c.px(x, y, yel[0])
                continue
            # Top-left lit ochre burlap shading with subtle woven cross-texture
            rel = (x - xl) / max(1, (xr - xl))
            weave = ((x + y) % 2 == 0)
            if y <= 20:
                # Pleated top collar rim overlapping front of the 3 pineapple bases
                if rel < 0.35:
                    col = yel[4] if weave else yel[3]
                elif rel < 0.72:
                    col = yel[3] if weave else yel[2]
                else:
                    col = yel[2] if weave else yel[1]
            elif y >= 27:
                col = yel[1]
            else:
                if rel < 0.30:
                    col = yel[4] if (weave and y < 26) else yel[3]
                elif rel < 0.68:
                    col = yel[3] if weave else yel[2]
                elif rel < 0.86:
                    col = yel[2] if weave else yel[1]
                else:
                    col = yel[1]
            c.px(x, y, col)

    # Gathered ochre burlap top lip folds curving individually under each of the 3 crowns
    for x in range(5, 27):
        lip_y = 18 if (x in (5, 12, 13, 19, 20, 26)) else 19
        c.px(x, lip_y - 1, yel[0])
        if x < 18:
            c.px(x, lip_y, yel[4] if x < 12 else yel[3])
        else:
            c.px(x, lip_y, yel[2])
    # Specular highlight on top-left ochre fold & pleat creases between the 3 bundled roots
    c.hline(6, 9, 19, yel[5])
    c.px(13, 19, yel[4])
    for py in (20, 21, 25, 26):
        c.px(12, py, yel[1])
        c.px(13, py, yel[3])
        c.px(19, py, yel[1])
        c.px(20, py, yel[2])
    # Loose ochre root-fiber wisps peeking at bottom pleats
    c.px(10, 27, strw[3])
    c.px(16, 27, strw[2])

    # 5. Broad tarred strap cinched tightly across the front (4px tall, curved in 3/4 view)
    for x in range(5, 27):
        sy = 21 if (x <= 7 or x >= 24) else 22
        # Top & bottom dark tar edges + cast shadow below strap
        c.px(x, sy, kur[0])
        c.px(x, sy + 3, kur[0])
        if sy + 4 <= 27 and 6 <= x <= 25:
            c.px(x, sy + 4, yel[1] if x < 20 else yel[0])

        if x == 5 or x == 26:
            c.px(x, sy + 1, kur[0])
            c.px(x, sy + 2, kur[0])
        else:
            # Thick glossy tarred strap body
            if x < 14:
                c.px(x, sy + 1, kur[3] if x % 3 != 0 else kur[4])
                c.px(x, sy + 2, kur[2])
            elif x < 21:
                c.px(x, sy + 1, kur[2])
                c.px(x, sy + 2, kur[1])
            else:
                c.px(x, sy + 1, kur[1])
                c.px(x, sy + 2, kur[0])

    # Tarred lashing overlap & iron rivet clasp on the broad strap
    c.vline(18, 22, 25, kur[0])
    c.px(19, 23, stl[4])
    c.px(19, 24, stl[2])
    c.px(20, 23, kur[3])

    return c.img


def draw_paddle_foot(c, cx, cy, rx, ry, lit_boost=0):
    blu = PAL["blue"]
    # Broad flat spatulate paddle foot in 3/4 view with crisp dark blue outline
    c.ellipse_fill(cx, cy + 0.4, rx + 0.9, ry + 0.85, blu[0])
    # Lower rim thickness
    c.ellipse_fill(cx, cy + 0.5, rx, ry, blu[1 + min(1, lit_boost)])
    # Top flat flared paddle surface
    c.ellipse_fill(cx, cy - 0.35, rx, max(0.9, ry - 0.35), blu[3 + lit_boost])
    # Top-left specular highlight on broad paddle blade
    c.px(round(cx - rx * 0.45), round(cy - ry * 0.45), blu[min(5, 4 + lit_boost)])
    c.px(round(cx - rx * 0.10), round(cy - ry * 0.55), blu[min(5, 4 + lit_boost)])


def draw_stool_oval_seat(c, cx, cy, rx, ry, shaded_top=False):
    blu = PAL["blue"]
    crm = PAL["cream"]

    # Outer blue molded seat shell & apron
    c.ellipse_fill(cx, cy + 0.9, rx + 1.6, ry + 1.5, blu[0])
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            nx = (x - cx) / (rx + 0.8)
            ny = (y - (cy + 0.8)) / (ry + 0.75)
            if nx * nx + ny * ny <= 1.0:
                if nx < -0.35:
                    col = blu[4] if ny < 0 else blu[3]
                elif nx < 0.35:
                    col = blu[3] if ny < 0 else blu[2]
                else:
                    col = blu[2] if ny < 0 else blu[1]
                c.px(x, y, col)

    # Arched front cutout under blue seat apron
    arch_y = int(round(cy + ry + 1.6))
    for ax in range(int(round(cx - 3)), int(round(cx + 4))):
        if c.get(ax, arch_y)[3] == 255:
            c.px(ax, arch_y, (0, 0, 0, 0))
            c.px(ax, arch_y - 1, blu[0])

    # Inset cream oval seat top plane
    c.ellipse_fill(cx, cy, rx + 0.4, ry + 0.4, crm[0])
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x - cx) / (rx - 0.35)
            ny = (y - cy) / (ry - 0.35)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if shaded_top and ny < -0.05:
                    # Cast shadow from upper nested stool onto lower cream oval seat
                    col = crm[2] if ny < -0.45 else crm[3]
                else:
                    light = -0.55 * nx - 0.65 * ny
                    if light > 0.32:
                        col = crm[6]
                    elif light > -0.10:
                        col = crm[5]
                    elif light > -0.48:
                        col = crm[4]
                    else:
                        col = crm[3]
                c.px(x, y, col)


def draw_flared_leg(c, x0, y0, x1, y1, half_w0, half_w1, shade_shift=0):
    blu = PAL["blue"]
    steps = max(abs(int(y1 - y0)), abs(int(x1 - x0))) * 2 + 2
    # Pass 1: outline
    for i in range(steps + 1):
        t = i / steps
        lx = x0 + (x1 - x0) * t
        ly = y0 + (y1 - y0) * t
        hw = half_w0 + (half_w1 - half_w0) * (t ** 1.3)
        c.hline(round(lx - hw - 0.9), round(lx + hw + 0.9), round(ly), blu[0])
    # Pass 2: shaded blue leg interior
    for i in range(steps + 1):
        t = i / steps
        lx = x0 + (x1 - x0) * t
        ly = y0 + (y1 - y0) * t
        hw = half_w0 + (half_w1 - half_w0) * (t ** 1.3)
        xl, xr = int(round(lx - hw)), int(round(lx + hw))
        for x in range(xl, xr + 1):
            if x == xl:
                idx = max(1, min(5, 4 + shade_shift))
            elif x == xr:
                idx = max(1, min(5, 2 + shade_shift))
            else:
                idx = max(1, min(5, 3 + shade_shift))
            c.px(x, round(ly), blu[idx])


def build_stackable_ferry_stools():
    c = SpriteCanvas(32, 32)
    blu = PAL["blue"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Soft contact shadows under the staggered pairs of paddle feet & stool center
    c.ellipse_fill(15.5, 27.5, 9.5, 2.2, asp[1])
    c.ellipse_fill(15.5, 27.8, 6.5, 1.4, asp[0])
    for fx, fy in ((4.5, 27.5), (10.5, 29.5), (20.0, 29.5), (26.5, 27.5)):
        c.ellipse_fill(fx, fy + 0.6, 3.2, 1.3, asp[0])

    # 2. Back legs & subtle rear paddle feet in deep shadow for 3D grounding
    draw_flared_leg(c, 9.0, 16, 7.0, 22, 0.7, 1.1, shade_shift=-2)
    draw_paddle_foot(c, 6.5, 22.5, 2.0, 1.0, lit_boost=-1)
    draw_flared_leg(c, 22.0, 16, 23.5, 22, 0.7, 1.1, shade_shift=-2)
    draw_paddle_foot(c, 24.0, 22.5, 2.0, 1.0, lit_boost=-1)

    # 3. Lower stool front legs & broad paddle feet (L1 outer-left, R1 inner-right)
    draw_flared_leg(c, 8.2, 17, 5.0, 25, 0.8, 1.3, shade_shift=0)
    draw_paddle_foot(c, 4.5, 26.3, 2.5, 1.4, lit_boost=1)

    draw_flared_leg(c, 19.5, 18, 19.8, 27, 0.8, 1.3, shade_shift=-1)
    draw_paddle_foot(c, 19.8, 28.3, 2.5, 1.4, lit_boost=0)

    # 4. Lower nested stool: blue collar + clearly visible second cream oval seat (y=11..19)
    draw_stool_oval_seat(c, cx=15.8, cy=14.6, rx=8.4, ry=3.2, shaded_top=True)

    # 5. Upper stool long nesting legs & broad paddle feet staggered beside lower feet
    # Left-front upper leg -> Paddle Foot L2 (inner-left, staggered forward-right of L1)
    draw_flared_leg(c, 9.2, 10, 10.3, 27, 0.8, 1.3, shade_shift=1)
    draw_paddle_foot(c, 10.5, 28.3, 2.5, 1.4, lit_boost=1)

    # Right-front upper leg -> Paddle Foot R2 (outer-right, staggered back-right of R1)
    draw_flared_leg(c, 23.5, 9, 26.2, 25, 0.8, 1.3, shade_shift=0)
    draw_paddle_foot(c, 26.5, 26.3, 2.5, 1.4, lit_boost=0)

    # 6. Upper nested stool: blue molded seat rim + full 3/4 cream oval top seat (y=2..11)
    draw_stool_oval_seat(c, cx=15.5, cy=6.4, rx=8.6, ry=3.4, shaded_top=False)

    # Molded ferry handhold slot in center of top cream oval seat
    c.hline(14, 17, 6, crm[1])
    c.hline(14, 17, 7, crm[6])
    c.px(13, 6, crm[3])
    c.px(18, 6, crm[3])

    # Crisp rim highlights where upper legs flare out from the upper blue apron
    c.px(9, 10, blu[5])
    c.px(10, 11, blu[4])
    c.px(23, 10, blu[3])

    return c.img


def build_lobster_pot_bench():
    c = SpriteCanvas(48, 32)
    fw = PAL["floorwood"]
    ced = PAL["cedar"]
    dw = PAL["darkwood"]
    strw = PAL["straw"]
    brk = PAL["brick"]
    blu = PAL["blue"]
    stl = PAL["steel"]
    asp = PAL["asphalt"]

    # 1. Grounded contact shadow beneath base skids
    c.hline(4, 44, 29, asp[1])
    c.hline(6, 40, 30, asp[1])
    c.hline(5, 42, 28, asp[0])
    c.hline(6, 38, 29, asp[0])

    # 2. Hemp hauling toggle loop on left end of pot
    c.px(2, 20, strw[0])
    c.px(2, 21, strw[0])
    c.px(3, 19, strw[0])
    c.px(3, 22, strw[0])
    c.px(3, 20, strw[4])
    c.px(3, 21, strw[2])

    # 3. Dark hollow interior cavity of the lobster pot (x=5..42, y=12..26)
    c.rect(5, 12, 34, 26, dw[0])
    c.ellipse_fill(38.0, 19.5, 5.8, 7.5, dw[0])

    # Subtle interior details visible ONLY through 1px gaps between honey-brown slats:
    # Clay ballast brick on pot floor (x=10..15, y=24..25) & interior parlor net mesh (x=22..31)
    c.rect(10, 24, 15, 25, brk[2])
    c.hline(10, 14, 24, brk[4])
    for ny in range(15, 26):
        for nx in range(21, 33):
            if (nx + ny) % 3 == 0:
                c.px(nx, ny, strw[2] if ny < 21 else strw[1])

    # 4. Internal vertical curved oak ribs/bows at x=5..6, x=19..20, x=32..34
    for rx in (5, 19, 33):
        c.vline(rx, 12, 26, fw[1])
        c.vline(rx + 1, 12, 26, fw[2])
    c.vline(4, 12, 27, fw[0])

    # 5. Four horizontal honey-brown wooden laths/slats spanning the arched front face (x=5..33)
    slat_specs = [
        # (y_top, top_col, bot_col, hi_col)
        (13, fw[2], fw[3], fw[4]),  # tucked right under blue seat overhang
        (16, fw[5], fw[4], ced[6]), # upper curve catching strong top-left sunlight
        (19, fw[4], fw[3], fw[5]),  # mid front slat
        (22, fw[3], fw[2], fw[4]),  # lower front slat
    ]
    for sy, tcol, bcol, hcol in slat_specs:
        c.px(4, sy, fw[0])
        c.px(4, sy + 1, fw[0])
        for x in range(5, 34):
            if x < 16:
                c.px(x, sy, hcol if (x % 5 != 0) else tcol)
                c.px(x, sy + 1, tcol)
            elif x < 27:
                c.px(x, sy, tcol)
                c.px(x, sy + 1, bcol)
            else:
                c.px(x, sy, bcol)
                c.px(x, sy + 1, fw[1] if bcol == fw[2] else fw[2])
        # Fastener nail heads at the three vertical bow frames
        for nx in (6, 19, 32):
            c.px(nx, sy + 1, fw[0])
            c.px(nx, sy, stl[4] if sy in (16, 19) else fw[1])

    # 6. Heavy honey-brown bottom oak runner skids (y=26..28)
    c.hline(3, 36, 26, fw[4])
    c.hline(4, 18, 26, fw[5])
    c.hline(3, 36, 27, fw[2])
    c.hline(4, 20, 27, fw[3])
    c.hline(3, 36, 28, fw[0])
    c.px(2, 27, fw[0])
    c.px(3, 27, fw[3])

    # 7. Near end arched wooden frame & round knitted funnel mouth (x=33..44, y=12..27)
    # Foreshortened half-round D-arch bulkhead at the near (right) end
    for y in range(12, 28):
        # Arched right outer profile of half-round lobster pot
        dy = (y - 20.0) / 8.5
        right_x = int(round(44.2 - 1.8 * (dy * dy) - (0.6 if y < 15 else 0.0)))
        left_x = 33
        for x in range(left_x, right_x + 1):
            if x == right_x or y == 27 or (y == 26 and x >= 41):
                c.px(x, y, fw[0])
            elif x == left_x:
                c.px(x, y, fw[4] if y < 22 else fw[3])
            elif x == left_x + 1:
                c.px(x, y, fw[0])
            else:
                # Shaded honey-brown end-wall framing slats (facing right, away from top-left light)
                col = fw[3] if (y in (14, 17, 20, 23) and x < 41) else fw[2]
                if x >= right_x - 1:
                    col = fw[1]
                c.px(x, y, col)

    # Protruding honey-brown slat end-grain tips overlapping the near-end arch seam
    for sy in (13, 16, 19, 22):
        c.px(33, sy, fw[5] if sy <= 19 else fw[4])
        c.px(33, sy + 1, fw[3])
        c.px(34, sy, fw[0])
        c.px(34, sy + 1, fw[0])

    # Round funnel mouth centered in the near end (cx=38.5, cy=19.8)
    fcx, fcy = 38.6, 19.8
    for y in range(14, 26):
        for x in range(34, 44):
            dx = x - fcx
            dy = (y - fcy) * 0.92
            r = math.hypot(dx, dy)
            if r <= 4.6:
                if r > 3.75:
                    # Wooden circular entrance hoop ring
                    ang_light = (-dx - dy)
                    if r > 4.25:
                        c.px(x, y, fw[0])
                    elif ang_light > 1.2:
                        c.px(x, y, fw[4])
                    elif ang_light > -1.2:
                        c.px(x, y, fw[3])
                    else:
                        c.px(x, y, fw[1])
                elif r > 1.65:
                    # Conical knitted twine funnel receding inward (inside-cone lighting!)
                    inside_light = (dx * 0.55 + dy * 0.65)
                    mesh = ((x + y) % 2 == 0)
                    if r > 3.15 and inside_light < -0.5:
                        col = strw[0]
                    elif inside_light > 0.6:
                        col = strw[4] if mesh else strw[3]
                    elif inside_light > -0.4:
                        col = strw[3] if mesh else strw[2]
                    else:
                        col = strw[1] if mesh else strw[2]
                    c.px(x, y, col)
                else:
                    # Deep pitch-dark inner funnel throat opening (shifted slightly left/inward)
                    c.px(x, y, dw[0])

    # Crisp twine inner ring knot around the dark funnel throat (x=37..39, y=19..21)
    c.rect(37, 19, 39, 21, dw[0])
    for kx, ky in ((36, 19), (36, 20), (37, 18), (38, 18)):
        c.px(kx, ky, strw[1])
    for kx, ky in ((40, 19), (40, 20), (40, 21), (38, 22), (39, 22)):
        c.px(kx, ky, strw[4])

    # 8. Flat blue bench seat across the top (strict 3/4 top-down, y=3..12, x=2..45)
    # Top plane spans y=3..10 (8px tall = ~31% of 26px total height), front edge y=11..12
    for y in range(3, 11):
        t = (y - 3) / 7.0
        xl = int(round(4.5 - 2.0 * t))
        xr = int(round(42.5 + 2.5 * t))
        for x in range(xl, xr + 1):
            if y == 3 or x == xl or x == xr:
                c.px(x, y, blu[0])
            elif y == 4:
                # Top-left lit back bevel of flat blue bench seat
                c.px(x, y, blu[5] if x < 34 else blu[4])
            elif y == 7:
                # Horizontal seam between the two flat blue bench planks
                c.px(x, y, blu[1] if x > xl + 1 else blu[2])
            elif y == 8:
                # Crisp highlight along front plank's upper edge
                c.px(x, y, blu[5] if x < 28 else blu[4])
            else:
                # Painted marine blue plank surface with subtle horizontal woodgrain
                rel = (x - xl) / max(1, (xr - xl))
                grain = ((x // 4 + y * 3) % 5 == 0)
                if rel < 0.12:
                    col = blu[5] if y in (5, 9) else blu[4]
                elif rel < 0.68:
                    col = blu[3] if grain else blu[4]
                elif rel < 0.88:
                    col = blu[4] if (grain and y < 9) else blu[3]
                else:
                    col = blu[2] if y == 10 else blu[3]
                c.px(x, y, col)

    # Front horizontal thickness face of flat blue bench seat (y=11..12)
    c.hline(2, 43, 10, blu[4])
    c.hline(2, 24, 10, blu[5])
    c.px(2, 10, blu[0])
    c.hline(2, 43, 11, blu[2])
    c.hline(33, 43, 11, blu[1])
    c.px(2, 11, blu[0])
    c.hline(3, 43, 12, blu[0])

    # Shaded right end thickness edge of the flat blue seat (x=43..45, y=4..11)
    c.px(43, 5, blu[0])
    c.px(43, 6, blu[1])
    c.px(44, 6, blu[0])
    c.px(44, 7, blu[1])
    c.px(44, 8, blu[1])
    c.px(45, 8, blu[0])
    c.px(44, 9, blu[1])
    c.px(45, 9, blu[0])
    c.px(44, 10, blu[1])
    c.px(45, 10, blu[0])
    c.px(44, 11, blu[0])

    # Countersunk mounting bolts fastening the flat blue bench planks onto the pot frame
    for bx, by in ((7, 5), (6, 9), (38, 5), (39, 9)):
        c.px(bx, by, stl[2])
        c.px(bx + 1, by, stl[5])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pineapple-crown-shipment", 32, 32, build_pineapple_crown_shipment()),
        ("fa-stackable-ferry-stools", 32, 32, build_stackable_ferry_stools()),
        ("fa-lobster-pot-bench", 48, 32, build_lobster_pot_bench()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()