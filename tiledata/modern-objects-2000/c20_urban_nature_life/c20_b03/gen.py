#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b03
Christmas, Year-End Illumination & Winter Festival (10 sprites)
1-Pass Blank-Slate Pixel-Art Generator locked 100% to fable-city.json.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal = {}
    allowed = set()
    for ramp_name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {ramp_name}"
            cols.append(rgb + (255,))
            allowed.add(rgb)
        pal[ramp_name] = cols
    return pal, allowed


PAL, ALLOWED_RGB = load_palette()


def C(ramp: str, idx: int):
    arr = PAL[ramp]
    idx = max(0, min(len(arr) - 1, idx))
    return arr[idx]


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.px = [[(0, 0, 0, 0) for _ in range(w)] for _ in range(h)]

    def put(self, x: int, y: int, col):
        if col is None:
            return
        ix, iy = int(round(x)), int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[iy][ix] = col

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col):
        ix, iy = int(round(x)), int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            if self.px[iy][ix][3] == 0:
                self.px[iy][ix] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.put(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col, only_empty=False):
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    if only_empty:
                        self.put_if_empty(x, y, col)
                    else:
                        self.put(x, y, col)

    def drop_shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float):
        self.ellipse(cx + 1.0, cy + 0.5, rx, ry, C("pavement", 0), only_empty=True)
        self.ellipse(cx + 0.5, cy, max(1.0, rx - 1.2), max(1.0, ry - 0.8), C("asphalt", 0), only_empty=True)

    def drop_shadow_rect(self, x0: int, y0: int, x1: int, y1: int):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                is_edge = (x == x0 or x == x1 or y == y0 or y == y1)
                self.put_if_empty(x, y, C("pavement", 0) if is_edge else C("asphalt", 0))

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        return img


def draw_pine_cluster(cv: Canvas, cx: float, cy: float, rx: float, ry: float, snow=False, shade_bias=0):
    """Organic scalloped pine needle cluster (never flat lollipop circle)."""
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 2))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(0.8, rx)
            dy = (y - cy) / max(0.8, ry)
            # Scalloped jagged pine needle silhouette
            angle_jag = 0.14 * math.sin(x * 1.9 + y * 0.7) + 0.08 * math.cos(x * 0.9 - y * 1.7)
            # Drooping lower bough fingers
            if dy > 0.2:
                finger = 0.18 * (1.0 if ((x + int(cx)) % 3 != 2) else -0.5)
            else:
                finger = 0.0
            dist = dx * dx + dy * dy
            if dist <= 1.0 + angle_jag + finger:
                # Shading from top-left light source
                lit = (-dx * 0.45 - dy * 0.65) + 0.08 * (((x * 7 + y * 13) % 5) - 2)
                if snow and dy < -0.25 and lit > 0.05:
                    col = C("white", 6) if lit > 0.42 else C("coolwhite", 4 if lit > 0.2 else 3)
                else:
                    lvl = 2 + shade_bias
                    if dist > 0.85 and dy > 0.15:
                        lvl = 0
                    elif lit > 0.48:
                        lvl = 4 + shade_bias
                    elif lit > 0.18:
                        lvl = 3 + shade_bias
                    elif lit > -0.18:
                        lvl = 2 + shade_bias
                    elif lit > -0.45:
                        lvl = 1 + shade_bias
                    else:
                        lvl = 0
                    lvl = max(0, min(5, lvl))
                    if lvl >= 3 and ((x + y) % 3 == 0):
                        col = C("green", min(4, lvl))
                    else:
                        col = C("foliage", lvl)
                cv.put(x, y, col)


def draw_mini_gift(cv: Canvas, x0: int, y0: int, w: int, top_h: int, front_h: int,
                   ramp: str, rib_ramp: str, bow=True):
    """Form-Class A 3/4 gift box with crisp rectangular top plane, lid lip, and front face."""
    x1 = x0 + w - 1
    y_top1 = y0 + top_h - 1
    y_bot = y_top1 + front_h

    # Outline & body
    dark_out = C("maple", 0) if ramp == "red" else C(ramp, 0)
    # 3/4 Top plane
    for y in range(y0, y_top1 + 1):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y0:
                cv.put(x, y, dark_out)
            elif y == y_top1:
                cv.put(x, y, C(ramp, min(len(PAL[ramp]) - 1, 5 if ramp in ("cream", "white") else 4)))
            else:
                shade = 4 if (x - x0 + y - y0) < (w // 2 + top_h // 2) else 3
                if ramp in ("cream", "white"):
                    shade += 1
                cv.put(x, y, C(ramp, shade))

    # Front face
    for y in range(y_top1 + 1, y_bot + 1):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y_bot:
                cv.put(x, y, dark_out)
            elif y == y_top1 + 1:
                # Lid overhang shadow
                cv.put(x, y, C(ramp, 1 if ramp not in ("cream", "white") else 2))
            else:
                is_left = (x - x0) < (w * 0.62)
                base_i = (3 if is_left else 2) if ramp not in ("cream", "white") else (4 if is_left else 3)
                # Subtle festive wrap pattern on larger boxes
                if w >= 11 and ((x + y) % 4 == 0) and y < y_bot - 1:
                    base_i = min(len(PAL[ramp]) - 1, base_i + 1)
                cv.put(x, y, C(ramp, base_i))

    # Cross ribbon on 3/4 top + vertical ribbon down front
    rcx = (x0 + x1) // 2
    rcy = (y0 + y_top1) // 2
    rw = 2 if w >= 10 else 1
    rib_hi = 5 if rib_ramp in ("cream", "white", "yellow") else 4
    rib_mid = rib_hi - 1
    rib_lo = max(1, rib_hi - 2)

    # Horizontal ribbon across top plane
    for x in range(x0 + 1, x1):
        cv.put(x, rcy, C(rib_ramp, rib_hi))
        if top_h >= 5 and rcy + 1 < y_top1:
            cv.put(x, rcy + 1, C(rib_ramp, rib_mid))

    # Vertical ribbon across top plane & down front face
    for rx in range(rcx, rcx + rw):
        if x0 < rx < x1:
            for y in range(y0 + 1, y_top1 + 1):
                cv.put(rx, y, C(rib_ramp, rib_hi if y == y_top1 else rib_mid))
            for y in range(y_top1 + 1, y_bot):
                cv.put(rx, y, C(rib_ramp, rib_lo if y == y_top1 + 1 else rib_mid))

    # Sculpted ribbon bow on top center
    if bow:
        bx = rcx
        by = rcy - 1
        cv.put(bx, by, C(rib_ramp, rib_hi))
        cv.put(bx - 1, by - 1, C(rib_ramp, rib_hi))
        cv.put(bx - 2, by - 1, C(rib_ramp, rib_mid))
        cv.put(bx - 2, by, C(rib_ramp, rib_lo))
        cv.put(bx + rw, by - 1, C(rib_ramp, rib_hi))
        cv.put(bx + rw + 1, by - 1, C(rib_ramp, rib_mid))
        cv.put(bx + rw + 1, by, C(rib_ramp, rib_lo))
        if w >= 11:
            cv.put(bx - 3, by, C(rib_ramp, rib_mid))
            cv.put(bx + rw + 2, by, C(rib_ramp, rib_mid))
            cv.put(bx - 1, by + 1, C(rib_ramp, rib_lo))
            cv.put(bx + rw, by + 1, C(rib_ramp, rib_lo))


# ==============================================================================
# 1. mo2k-c20-xmas-tree-plaza (3x4 = 48x64, Form-Class C)
# ==============================================================================
def gen_xmas_tree_plaza() -> Canvas:
    cv = Canvas(48, 64)

    # Grounded plaza shadow
    cv.drop_shadow_ellipse(24, 58, 20, 4.5)

    # Octagonal crimson & gold tree collar planter (y=49..58, x=15..32)
    cv.ellipse(23.5, 50, 9.0, 2.5, C("yellow", 3))
    cv.ellipse(23.5, 50, 7.5, 1.8, C("soil", 1))
    for y in range(51, 59):
        span = 9 if y < 58 else 8
        for x in range(24 - span, 24 + span):
            if x == 24 - span or x == 24 + span - 1 or y == 58:
                cv.put(x, y, C("maple", 0))
            elif y in (51, 57):
                cv.put(x, y, C("yellow", 4 if x < 24 else 2))
            elif x in (19, 28):
                cv.put(x, y, C("yellow", 3 if x < 24 else 2))
            else:
                cv.put(x, y, C("red", 3 if x < 22 else (2 if x < 27 else 1)))

    # Sturdy cedar trunk above planter
    for y in range(45, 51):
        for x in range(21, 27):
            cv.put(x, y, C("wood", 1 if x in (21, 26) else (4 if x == 22 else 2)))

    # Tier 4 (lowest widest fir bough clusters, y=36..50)
    t4_lobes = [
        (10, 45, 6.2, 4.2, False), (48 - 11, 45, 6.2, 4.2, False),
        (15, 46, 6.5, 4.5, False), (32, 46, 6.5, 4.5, False),
        (24, 47, 7.2, 4.6, False),
        (13, 41, 6.5, 4.2, True), (34, 41, 6.5, 4.2, True), (24, 41, 8.0, 4.5, False),
    ]
    for lx, ly, rx, ry, sn in t4_lobes:
        draw_pine_cluster(cv, lx, ly, rx, ry, snow=sn, shade_bias=0)

    # Deep overhang shadow under Tier 3 (strictly clipped to existing foliage)
    for y in range(36, 41):
        for x in range(10, 38):
            if ((x - 24) / 13.5) ** 2 + ((y - 38.2) / 2.3) ** 2 <= 1.0 and cv.get(x, y)[3] > 0:
                cv.put(x, y, C("foliage", 0))

    # Tier 3 (y=26..39)
    t3_lobes = [
        (12, 35, 5.8, 4.0, False), (35, 35, 5.8, 4.0, False),
        (18, 36, 6.2, 4.2, False), (29, 36, 6.2, 4.2, False),
        (24, 37, 6.5, 4.2, False),
        (16, 31, 6.0, 4.0, True), (31, 31, 6.0, 4.0, True), (24, 31, 7.0, 4.2, False),
    ]
    for lx, ly, rx, ry, sn in t3_lobes:
        draw_pine_cluster(cv, lx, ly, rx, ry, snow=sn, shade_bias=0)

    for y in range(26, 31):
        for x in range(13, 35):
            if ((x - 24) / 10.5) ** 2 + ((y - 28.2) / 2.0) ** 2 <= 1.0 and cv.get(x, y)[3] > 0:
                cv.put(x, y, C("foliage", 0))

    # Tier 2 (y=17..29)
    t2_lobes = [
        (15, 25, 5.2, 3.8, False), (32, 25, 5.2, 3.8, False),
        (20, 26, 5.6, 4.0, False), (27, 26, 5.6, 4.0, False),
        (18, 21, 5.0, 3.6, True), (29, 21, 5.0, 3.6, True), (24, 22, 5.8, 3.8, False),
    ]
    for lx, ly, rx, ry, sn in t2_lobes:
        draw_pine_cluster(cv, lx, ly, rx, ry, snow=sn, shade_bias=0)

    for y in range(17, 21):
        for x in range(16, 32):
            if ((x - 24) / 7.5) ** 2 + ((y - 18.5) / 1.8) ** 2 <= 1.0 and cv.get(x, y)[3] > 0:
                cv.put(x, y, C("foliage", 0))

    # Tier 1 (Crown boughs y=9..19)
    t1_lobes = [
        (19, 16, 4.5, 3.5, False), (28, 16, 4.5, 3.5, False), (24, 17, 5.0, 3.6, False),
        (21, 12, 3.6, 3.0, True), (26, 12, 3.6, 3.0, False), (24, 10, 2.8, 2.8, False),
    ]
    for lx, ly, rx, ry, sn in t1_lobes:
        draw_pine_cluster(cv, lx, ly, rx, ry, snow=sn, shade_bias=1)

    # Draping warm-gold fairy light garlands (3 sweeping 3D curves)
    garlands = [
        (18, 14, 29, 16, 2.2),
        (14, 23, 33, 26, 3.2),
        (10, 33, 37, 36, 3.8),
        (7, 43, 40, 45, 4.2),
    ]
    for gx0, gy0, gx1, gy1, sag in garlands:
        steps = gx1 - gx0
        for i in range(steps + 1):
            t = i / max(1, steps)
            gx = int(round(gx0 + (gx1 - gx0) * t))
            gy = int(round(gy0 + (gy1 - gy0) * t + math.sin(t * math.pi) * sag))
            if i % 3 == 0:
                cv.put(gx, gy, C("cream", 6))
                cv.put(gx, gy + 1, C("yellow", 4))
                if cv.get(gx - 1, gy)[3] > 0:
                    cv.put(gx - 1, gy, C("yellow", 3))
            elif i % 3 == 1:
                cv.put(gx, gy, C("yellow", 5))
            else:
                cv.put(gx, gy, C("orange", 4))

    # Glossy holiday baubles (crimson, gold, icy-blue)
    def bauble(bx, by, ramp):
        cv.put(bx, by, C(ramp, 3))
        cv.put(bx + 1, by, C(ramp, 2))
        cv.put(bx, by + 1, C(ramp, 2))
        cv.put(bx + 1, by + 1, C(ramp, 1))
        cv.put(bx, by, C("cream", 6) if ramp != "blue" else C("coolwhite", 5))

    for bx, by in [(21, 14), (28, 22), (16, 26), (33, 33), (22, 36), (13, 45), (35, 43)]:
        bauble(bx, by, "red")
    for bx, by in [(25, 17), (19, 29), (30, 27), (26, 42), (17, 47)]:
        bauble(bx, by, "yellow")
    for bx, by in [(23, 23), (14, 35), (29, 39), (32, 47)]:
        bauble(bx, by, "blue")

    # Festive crimson ribbon bows on boughs
    for rx, ry in [(24, 20), (18, 32), (30, 31), (23, 45)]:
        cv.put(rx, ry, C("red", 4))
        cv.put(rx - 1, ry - 1, C("red", 3))
        cv.put(rx + 1, ry - 1, C("red", 3))
        cv.put(rx - 1, ry + 1, C("red", 2))
        cv.put(rx + 1, ry + 1, C("red", 2))

    # Radiant 8-point Top Star (cx=24, cy=5)
    sx, sy = 24, 5
    # Outer golden rays
    for d in range(1, 5):
        col = C("yellow", 5 if d <= 2 else 4)
        cv.put(sx, sy - d, col)
        cv.put(sx, sy + d, col)
        cv.put(sx - d, sy, col)
        cv.put(sx + d, sy, col)
    for d in range(1, 3):
        cv.put(sx - d, sy - d, C("orange", 4))
        cv.put(sx + d, sy - d, C("orange", 4))
        cv.put(sx - d, sy + d, C("orange", 4))
        cv.put(sx + d, sy + d, C("orange", 4))
    # Bright white-gold core
    cv.rect(sx - 1, sy - 1, sx + 1, sy + 1, C("yellow", 5))
    cv.put(sx, sy, C("white", 6))
    cv.put(sx, sy - 1, C("cream", 6))
    cv.put(sx - 1, sy, C("cream", 6))

    # Miniature 3/4 wrapped gifts around the plaza base
    draw_mini_gift(cv, 6, 51, 8, 3, 6, "green", "yellow", bow=True)
    draw_mini_gift(cv, 34, 50, 8, 3, 7, "red", "cream", bow=True)
    draw_mini_gift(cv, 12, 55, 7, 3, 5, "cream", "red", bow=True)
    draw_mini_gift(cv, 29, 55, 7, 3, 5, "blue", "yellow", bow=True)

    return cv


# ==============================================================================
# 2. mo2k-c20-xmas-gift-pile (2x2 = 32x32, Form-Class A)
# ==============================================================================
def gen_xmas_gift_pile() -> Canvas:
    cv = Canvas(32, 32)

    # Grounded drop shadow for the whole cluster
    cv.drop_shadow_rect(3, 25, 30, 30)

    # Back-Left Tall Emerald Gift Box (w=14, 6px 3/4 top + 12px front)
    draw_mini_gift(cv, 2, 5, 14, 6, 12, "green", "yellow", bow=True)

    # Back-Right Royal Crimson Gift Box (w=14, 6px 3/4 top + 12px front)
    draw_mini_gift(cv, 16, 6, 14, 6, 12, "red", "cream", bow=True)

    # Front-Left Ivory-Cream Luxury Gift Box (w=13, 5px 3/4 top + 9px front)
    draw_mini_gift(cv, 4, 15, 13, 5, 9, "cream", "red", bow=True)

    # Front-Right Golden Foil Holiday Box (w=12, 5px 3/4 top + 8px front)
    draw_mini_gift(cv, 17, 17, 12, 5, 8, "yellow", "red", bow=True)

    # Tiny white paper gift tag on front-right golden box
    cv.put(25, 24, C("white", 6))
    cv.put(26, 24, C("cream", 5))
    cv.put(26, 25, C("white", 6))

    return cv


# ==============================================================================
# 3. mo2k-c20-xmas-market-hut (4x3 = 64x48, Form-Class A)
# ==============================================================================
def gen_xmas_market_hut() -> Canvas:
    cv = Canvas(64, 48)

    # Grounded plaza shadow
    cv.drop_shadow_rect(4, 43, 61, 47)

    # --- 1) Lower Chalet Timber Apron & Frame (x=5..58, y=23..45) ---
    # Timber vertical planking below counter (y=38..45)
    for y in range(38, 46):
        for x in range(5, 59):
            if x in (5, 58) or y == 45:
                cv.put(x, y, C("darkwood", 0))
            elif y == 44:
                cv.put(x, y, C("darkwood", 2))
            elif y == 38:
                cv.put(x, y, C("darkwood", 1))  # Counter overhang shadow
            else:
                plank = (x - 6) % 4
                if plank == 0:
                    col = C("wood", 2)
                elif plank == 1:
                    col = C("cedar", 4 if x < 42 else 3)
                else:
                    col = C("cedar", 3 if x < 42 else 2)
                cv.put(x, y, col)

    # Festive red & gold triangular bunting across lower timber front
    for bx_start in range(9, 53, 6):
        is_red = ((bx_start // 6) % 2 == 0)
        ramp = "red" if is_red else "yellow"
        for dy in range(3):
            for dx in range(dy, 5 - dy):
                cv.put(bx_start + dx, 39 + dy, C(ramp, 4 if dy == 0 else 3))
        cv.put(bx_start + 5, 39, C("cream", 5))

    # --- 2) Warm Glowing Interior Window & Timber Posts (y=23..34) ---
    # Warm amber interior backdrop
    for y in range(23, 35):
        for x in range(8, 56):
            glow = 5 if (23 <= x <= 40 and y <= 28) else (4 if y <= 30 else 3)
            cv.put(x, y, C("orange", min(5, glow)) if y > 26 else C("yellow", min(5, glow)))

    # Interior wooden back shelves & festive goods
    cv.hline(9, 20, 29, C("wood", 2))
    cv.hline(43, 54, 29, C("wood", 2))
    # Left bay: mini gift boxes & hanging golden pretzel/stars
    cv.rect(11, 26, 13, 28, C("red", 3))
    cv.put(12, 26, C("yellow", 5))
    cv.rect(15, 25, 18, 28, C("green", 3))
    cv.put(16, 25, C("red", 4))
    # Center bay: Copper Gluhwein (Mulled Wine) Kettle & Menu Chalkboard
    cv.rect(25, 25, 30, 29, C("kuro", 1))
    cv.rect(24, 24, 31, 24, C("wood", 3))
    cv.hline(26, 29, 26, C("cream", 6))
    cv.hline(26, 28, 28, C("yellow", 4))
    # Copper kettle on right of center bay
    for ky in range(27, 34):
        for kx in range(34, 39):
            cv.put(kx, ky, C("rooftile", 5 if kx == 35 else (4 if kx < 38 else 3)))
    cv.hline(35, 37, 26, C("yellow", 4))
    cv.put(36, 25, C("yellow", 5))
    # Warm hanging Edison bulbs inside booth
    for lx in (15, 28, 36, 48):
        cv.put(lx, 23, C("wood", 1))
        cv.put(lx, 24, C("white", 6))
        cv.put(lx, 25, C("cream", 6))

    # Right bay: Spiced wine & honey jars
    for jx, jramp in [(45, "red"), (48, "yellow"), (51, "maple")]:
        cv.rect(jx, 26, jx + 1, 28, C(jramp, 3))
        cv.put(jx, 25, C("cream", 5))

    # Heavy vertical chalet timber posts & mullions
    posts = [(5, 9), (21, 22), (41, 42), (54, 58)]
    for px0, px1 in posts:
        for y in range(22, 35):
            for x in range(px0, px1 + 1):
                if x == px0 or x == px1:
                    cv.put(x, y, C("darkwood", 1))
                elif x == px0 + 1:
                    cv.put(x, y, C("cedar", 4))
                else:
                    cv.put(x, y, C("wood", 3))

    # Vertical evergreen sprigs & fairy bulbs climbing outer posts
    for py in range(23, 34):
        for px in (7, 56):
            cv.put(px, py, C("foliage", 3 if py % 2 == 0 else 1))
            if py % 3 == 1:
                cv.put(px + (1 if px < 32 else -1), py, C("foliage", 2))
                cv.put(px, py, C("yellow", 5))

    # --- 3) Strict Form-Class A 3/4 Serving Counter (x=3..60, y=34..37) ---
    # 4px-deep parallel rectangular 3/4 counter top
    for y in range(34, 38):
        for x in range(3, 61):
            if x in (3, 60):
                cv.put(x, y, C("darkwood", 1))
            elif y == 34:
                cv.put(x, y, C("wood", 2))
            elif y == 37:
                cv.put(x, y, C("cedar", 6))  # Crisp 1px front edge highlight
            else:
                cv.put(x, y, C("cedar", 5 if (x + y) % 5 != 0 else 4))

    # Steaming Mulled Wine (Gluhwein / Vin Chaud) cups on counter
    for mx in (24, 29, 34):
        # Mug body (3x4)
        cv.rect(mx, 32, mx + 2, 35, C("red", 3))
        cv.vline(mx + 2, 32, 35, C("red", 2))
        cv.put(mx + 3, 33, C("red", 3))  # handle
        cv.put(mx + 3, 34, C("red", 2))
        cv.hline(mx, mx + 2, 32, C("white", 6))  # rim
        cv.put(mx + 1, 32, C("maple", 2))  # hot spiced wine
        # Rising white steam pixels
        cv.put(mx + 1, 30, C("coolwhite", 5))
        cv.put(mx + (0 if mx % 2 == 0 else 2), 28, C("white", 6))

    # Wooden tray of sugar-dusted holiday stollen/pastries on left counter
    cv.rect(11, 34, 18, 36, C("wood", 2))
    cv.rect(12, 33, 14, 35, C("orange", 4))
    cv.hline(12, 14, 33, C("white", 6))
    cv.rect(15, 33, 17, 35, C("orange", 3))
    cv.hline(15, 17, 33, C("coolwhite", 5))

    # Mini warm brass counter lantern on right counter
    cv.rect(46, 32, 48, 35, C("yellow", 3))
    cv.put(47, 33, C("white", 6))
    cv.put(47, 34, C("yellow", 5))
    cv.hline(46, 48, 31, C("darkwood", 1))

    # --- 4) Timber Fascia, Evergreen Garland & Central Wreath (y=18..23) ---
    for y in range(18, 23):
        for x in range(4, 60):
            if y == 18:
                cv.put(x, y, C("darkwood", 0))
            else:
                cv.put(x, y, C("wood", 3 if y < 21 else 2))

    # Scalloped pine garland & glowing fairy lights under eaves
    for x in range(5, 59):
        sag = int(round(1.4 * abs(math.sin((x - 5) * math.pi / 13.0))))
        gy = 19 + sag
        cv.put(x, gy, C("foliage", 3 if x % 2 == 0 else 2))
        cv.put(x, gy + 1, C("foliage", 1))
        if x % 4 == 1:
            cv.put(x, gy, C("cream", 6))
        elif x % 4 == 3:
            cv.put(x, gy + 1, C("red", 4))

    # --- 5) Snow-Dusted 3/4 Pitched Chalet Roof (x=2..61, y=3..18) ---
    # Deep 14px 3/4 pitched roof plane (no trapezoid narrowing: straight gable sides!)
    for y in range(3, 18):
        for x in range(2, 62):
            if y == 3:
                if 4 <= x <= 59:
                    # Smooth continuous cedar ridge beam with organic snow pillows
                    in_snow = math.sin(x * 0.22 + 0.6) > -0.15
                    cv.put(x, y, C("white", 6) if in_snow else C("wood", 3))
                continue
            if x in (2, 61):
                cv.put(x, y, C("wood", 1))
            elif x in (3, 60):
                cv.put(x, y, C("cedar", 3 if y < 14 else 2))
            else:
                # Thick sculpted snow blanket with subtle shingle contour lines
                drift = math.sin(x * 0.22 + 0.6) * 1.1 + math.cos(x * 0.55) * 0.5
                if y == 4 and drift < -0.5:
                    col = C("cedar", 4)
                elif y <= 7 + drift:
                    col = C("white", 6)
                elif y <= 12 + drift:
                    # Subtle horizontal snow-shingle ripples
                    is_ripple = (y in (9, 12)) and ((x // 4) % 2 == (y % 2))
                    col = C("coolwhite", 4 if is_ripple else 5)
                elif y <= 15:
                    col = C("coolwhite", 4 if x < 46 else 3)
                else:
                    # Scalloped overhanging snow eave
                    col = C("white", 5) if ((x + 1) % 5 != 0) else C("coolwhite", 3)
                cv.put(x, y, col)

    # Tiny crystalline icicles hanging along front snow eaves (y=18..19)
    for ix in (7, 13, 19, 44, 51, 56):
        cv.put(ix, 18, C("coolwhite", 5))
        cv.put(ix, 19, C("glass", 6))

    # Centerpiece Holiday Wreath mounted on fascia/eave center (cx=32, cy=18)
    wcx, wcy = 32, 18
    for wy in range(wcy - 4, wcy + 5):
        for wx in range(wcx - 4, wcx + 5):
            d2 = (wx - wcx) ** 2 + (wy - wcy) ** 2
            if 3 <= d2 <= 20:
                lit = (wx < wcx) or (wy < wcy)
                cv.put(wx, wy, C("foliage", 4 if lit else 2))
    # Crimson velvet bow & golden bell on central wreath
    cv.put(wcx, wcy - 4, C("red", 4))
    cv.put(wcx - 1, wcy - 4, C("red", 3))
    cv.put(wcx + 1, wcy - 4, C("red", 3))
    cv.put(wcx, wcy, C("yellow", 5))
    cv.put(wcx - 3, wcy, C("cream", 6))
    cv.put(wcx + 3, wcy, C("red", 4))
    cv.put(wcx, wcy + 3, C("cream", 6))

    # Snow mounds banked at bottom corners
    cv.ellipse(5, 45, 3.0, 1.8, C("coolwhite", 4))
    cv.put(4, 44, C("white", 6))
    cv.ellipse(58, 45, 3.0, 1.8, C("coolwhite", 3))
    cv.put(58, 44, C("coolwhite", 5))

    return cv


# ==============================================================================
# 4. mo2k-c20-reindeer-light (2x3 = 32x48, Form-Class C)
# ==============================================================================
def gen_reindeer_light() -> Canvas:
    cv = Canvas(32, 48)

    # Grounded drop shadow
    cv.drop_shadow_ellipse(16.5, 43.5, 12.5, 3.5)

    # Low 3/4 dark-steel festival plinth base (x=5..26, y=39..45)
    # 4px-deep 3/4 elliptical top plane + 2px front rim
    cv.ellipse(16, 43, 10.5, 3.0, C("steel", 0))
    cv.ellipse(16, 42.5, 10.5, 2.8, C("steel", 1))
    cv.ellipse(16, 41.2, 10.2, 2.6, C("steel", 3))
    # Warm golden LED reflection pool on top of the dark base!
    cv.ellipse(16, 41.2, 6.8, 1.6, C("yellow", 1))
    cv.ellipse(16, 41.2, 4.0, 1.0, C("yellow", 2))

    # Helper to draw glowing wireframe struts with dark-bronze outer contrast halo
    wire_pts = []

    def add_seg(x0, y0, x1, y1, tier="front"):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            wire_pts.append((x, y, tier))
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    # --- Far/Back legs (shifted higher & warmer amber for 3/4 depth) ---
    # Far hind leg
    add_seg(21, 26, 23, 32, "back")
    add_seg(23, 32, 21, 40, "back")
    # Far foreleg
    add_seg(13, 26, 15, 33, "back")
    add_seg(15, 33, 14, 40, "back")

    # --- Far antler (right/back, golden-amber) ---
    add_seg(12, 11, 16, 6, "back")
    add_seg(16, 6, 21, 2, "back")
    add_seg(17, 5, 17, 2, "back")
    add_seg(19, 4, 23, 5, "back")
    add_seg(14, 8, 18, 8, "back")

    # --- Sleek Reindeer Wireframe Body Volume (x=10..24, y=21..26) ---
    add_seg(10, 22, 16, 21, "front")
    add_seg(16, 21, 23, 21, "front")
    add_seg(23, 21, 25, 24, "front")
    add_seg(25, 24, 22, 26, "front")
    add_seg(22, 26, 13, 26, "front")
    add_seg(13, 26, 10, 24, "front")
    add_seg(10, 24, 10, 22, "front")
    # Perky tail
    add_seg(24, 21, 27, 19, "front")
    add_seg(27, 19, 26, 22, "front")

    # Internal 3D wireframe lattice ribs inside torso
    add_seg(14, 21, 13, 26, "mesh")
    add_seg(18, 21, 17, 26, "mesh")
    add_seg(21, 21, 21, 26, "mesh")
    add_seg(11, 24, 24, 24, "mesh")
    add_seg(13, 22, 18, 26, "mesh")
    add_seg(18, 21, 23, 25, "mesh")

    # --- Proud Arched Neck & Noble Head (facing 3/4 left-front) ---
    add_seg(10, 23, 9, 15, "front")
    add_seg(13, 22, 12, 14, "front")
    add_seg(10, 18, 12, 17, "mesh")
    # Head & tapered snout
    add_seg(9, 14, 5, 14, "front")
    add_seg(5, 14, 5, 13, "front")
    add_seg(5, 13, 9, 11, "front")
    add_seg(9, 11, 12, 12, "front")
    add_seg(12, 12, 12, 14, "front")
    # Ear
    add_seg(12, 12, 15, 11, "front")

    # --- Near/Front legs (shifted lower & brighter gold for 3/4 depth) ---
    # Near hind leg
    add_seg(23, 25, 25, 33, "front")
    add_seg(25, 33, 24, 42, "front")
    add_seg(22, 26, 24, 33, "mesh")
    # Near foreleg
    add_seg(11, 26, 10, 34, "front")
    add_seg(10, 34, 11, 42, "front")
    add_seg(12, 26, 11, 34, "mesh")

    # --- Near Antler (left/front, brilliant glowing starlight gold) ---
    add_seg(9, 11, 8, 6, "front")
    add_seg(8, 6, 6, 2, "front")
    add_seg(8, 6, 11, 2, "front")
    add_seg(8, 8, 5, 6, "front")
    add_seg(9, 4, 13, 4, "front")

    # Pass 1: Subtle dark-amber contrast outline around sculpture so gold glows sharply
    for wx, wy, _ in wire_pts:
        for ox, oy in ((wx - 1, wy), (wx + 1, wy), (wx, wy - 1), (wx, wy + 1)):
            if oy < 42:
                cv.put_if_empty(ox, oy, C("yellow", 0))

    # Pass 2: Draw back struts, mesh ribs, then brilliant front struts
    for wx, wy, tier in wire_pts:
        if tier == "back":
            cv.put(wx, wy, C("orange", 3 if (wx + wy) % 2 == 0 else 4))
    for wx, wy, tier in wire_pts:
        if tier == "mesh":
            cv.put(wx, wy, C("yellow", 3 if (wx + wy) % 2 == 0 else 4))
    for wx, wy, tier in wire_pts:
        if tier == "front":
            cv.put(wx, wy, C("yellow", 5 if (wx + wy) % 3 != 0 else 4))

    # Pass 3: Sparkling white-gold LED nodes across antlers & body joints
    sparkles = [
        (7, 2), (12, 3), (18, 2), (22, 3), (6, 6), (24, 6), (9, 6),
        (5, 14), (10, 13), (11, 24), (15, 23), (19, 25), (23, 23),
        (26, 21), (10, 35), (25, 34), (11, 41), (24, 41)
    ]
    for sx, sy in sparkles:
        cv.put(sx, sy, C("white", 6) if (sx + sy) % 2 == 0 else C("cream", 6))

    # Festive Crimson Velvet Neck Bow & Golden Sleigh Bell (x=8..15, y=17..22)
    cv.line(9, 18, 13, 19, C("red", 3))
    # Bow loops & trailing tails
    cv.put(8, 17, C("red", 4))
    cv.put(7, 17, C("red", 3))
    cv.put(7, 18, C("red", 2))
    cv.put(8, 18, C("red", 3))
    cv.put(12, 18, C("red", 4))
    cv.put(13, 18, C("red", 3))
    cv.put(8, 20, C("red", 3))
    cv.put(7, 21, C("red", 2))
    cv.put(11, 20, C("red", 2))
    # Golden sleigh bell at throat
    cv.put(10, 19, C("yellow", 5))
    cv.put(10, 20, C("cream", 6))

    # Small snow puffs on base rim
    cv.put(7, 42, C("coolwhite", 5))
    cv.put(8, 42, C("white", 6))
    cv.put(23, 43, C("coolwhite", 4))

    return cv


# ==============================================================================
# 5. mo2k-c20-xmas-wreath-wall (3x2 = 48x32, Form-Class B)
# ==============================================================================
def gen_xmas_wreath_wall() -> Canvas:
    cv = Canvas(48, 32)

    # --- 1) Upper Wall Evergreen Pine Swag Garlands flanking the Center Wreath ---
    swag_centers = []
    # Left swag hanging gracefully from top-left pin (3, 4) dipping to (9, 10) into wreath top-shoulder (16, 6)
    for i in range(13):
        t = i / 12.0
        sx = 3.5 + t * 13.0
        sy = 4.5 + math.sin(t * math.pi) * 5.0 + t * 1.0
        swag_centers.append((sx, sy))
    # Right swag from wreath right-shoulder (31, 5.5) dipping to (38, 10) up to top-right pin (44, 4.5)
    for i in range(13):
        t = i / 12.0
        sx = 31.0 + t * 13.0
        sy = 5.5 + math.sin(t * math.pi) * 5.0 - t * 1.0
        swag_centers.append((sx, sy))

    # Wall drop shadow under swags & central wreath
    for sx, sy in swag_centers:
        cv.ellipse(sx + 1, sy + 2, 2.5, 2.5, C("pavement", 0), only_empty=True)
    for wy in range(4, 28):
        for wx in range(12, 37):
            d = math.hypot(wx - 24.5, wy - 15.5)
            if 4.0 <= d <= 10.8:
                cv.put_if_empty(wx, wy, C("pavement", 0))

    # Render fluffy pine swag clusters (slightly shaded so the front circular wreath pops forward!)
    for idx, (sx, sy) in enumerate(swag_centers):
        draw_pine_cluster(cv, sx, sy, 2.4, 2.3, snow=(idx % 5 == 2), shade_bias=-1)

    # Golden brass mounting rosettes & mini crimson bows at outer wall pins (x=3,y=4 and x=44,y=4)
    for rx in (3, 44):
        cv.rect(rx - 1, 3, rx + 1, 5, C("yellow", 3))
        cv.put(rx, 3, C("yellow", 5))
        cv.put(rx, 4, C("cream", 6))
        cv.put(rx - 1, 6, C("red", 4))
        cv.put(rx + 1, 6, C("red", 3))
        cv.put(rx - 1, 7, C("red", 2))
        cv.put(rx + 1, 7, C("red", 2))

    # --- 2) Grand Centerpiece Circular Evergreen Wreath (cx=23.5, cy=14.0) ---
    wcx, wcy = 23.5, 14.0
    # Dark separation contour so circular wreath ring reads crisply in front of the swags
    for y in range(2, 26):
        for x in range(12, 36):
            d = math.hypot(x - wcx, y - wcy)
            if 9.8 <= d <= 10.9 and cv.get(x, y)[3] > 0:
                cv.put(x, y, C("foliage", 0))

    for idx_ang in range(16):
        ang = idx_ang * (2 * math.pi / 16.0)
        px = wcx + math.cos(ang) * 7.4
        py = wcy + math.sin(ang) * 7.4
        is_top = (py < wcy - 2)
        draw_pine_cluster(cv, px, py, 3.1, 3.0, snow=(is_top and idx_ang % 4 == 1),
                          shade_bias=(1 if py < wcy and px < wcx else 0))

    # Clean inner wreath hole & crisp inner dark pine rim
    for y in range(9, 20):
        for x in range(19, 29):
            d = math.hypot(x - wcx, y - wcy)
            if d < 3.6:
                cv.px[y][x] = (0, 0, 0, 0)
            elif d < 4.5:
                cv.put(x, y, C("foliage", 0))

    # Twin Gleaming Golden Bells hanging inside the wreath aperture!
    for bx, by in [(21, 11), (24, 12)]:
        cv.put(bx + 1, by, C("yellow", 4))
        cv.rect(bx, by + 1, bx + 2, by + 3, C("yellow", 3))
        cv.put(bx, by + 1, C("cream", 6))
        cv.put(bx + 1, by + 2, C("yellow", 5))
        cv.put(bx + 2, by + 2, C("orange", 3))
        cv.hline(bx, bx + 2, by + 3, C("yellow", 4))
        cv.put(bx + 1, by + 4, C("orange", 4))

    # Fairy light bulbs & holly berries woven across swags and wreath
    bulbs = [
        (6, 8), (10, 10), (14, 8), (33, 8), (37, 10), (41, 8),
        (20, 6), (27, 6), (16, 12), (31, 12), (17, 18), (30, 18), (24, 5)
    ]
    for lx, ly in bulbs:
        cv.put(lx, ly, C("cream", 6))
        cv.put(lx + 1, ly, C("yellow", 5))

    berries = [
        (8, 9), (39, 9), (18, 8), (29, 8), (16, 15), (31, 15), (19, 20), (28, 20)
    ]
    for bx, by in berries:
        cv.put(bx, by, C("red", 4))
        cv.put(bx + 1, by + 1, C("red", 3))

    # --- 3) Sumptuous Crimson Velvet Bow & Fluttering Swallowtail Ribbons (y=18..30) ---
    # Wall shadow behind hanging ribbons
    for ry in range(21, 31):
        cv.put_if_empty(20, ry, C("pavement", 0))
        cv.put_if_empty(29, ry, C("pavement", 0))

    # Left bow loop (x=17..22, y=18..23) & Right bow loop (x=25..30, y=18..23)
    for y in range(18, 24):
        for x in range(17, 23):
            if x == 17 or y in (18, 23):
                cv.put(x, y, C("maple", 1))
            elif y == 19 and x < 21:
                cv.put(x, y, C("red", 4))
            elif y == 21 and x in (19, 20):
                cv.put(x, y, C("maple", 1))  # velvet crease
            else:
                cv.put(x, y, C("red", 3 if y < 22 else 2))

        for x in range(25, 31):
            if x == 30 or y in (18, 23):
                cv.put(x, y, C("maple", 1))
            elif y == 19 and x < 29:
                cv.put(x, y, C("red", 4))
            elif y == 21 and x in (27, 28):
                cv.put(x, y, C("maple", 1))
            else:
                cv.put(x, y, C("red", 3 if y < 22 else 2))

    # Center ribbon knot (x=22..25, y=19..22) trimmed in gold
    cv.rect(22, 19, 25, 22, C("red", 3))
    cv.rect(23, 19, 24, 21, C("red", 4))
    cv.put(23, 20, C("yellow", 5))

    # Swallowtail hanging ribbon tails (y=23..30)
    for dy in range(7):
        y = 23 + dy
        lx = 19 - (1 if dy >= 4 else 0)
        rx = 26 + (1 if dy >= 4 else 0)
        for dx in range(3):
            if dy == 6 and dx == 1:
                continue  # V-notch swallowtail cut!
            cv.put(lx + dx, y, C("red", 3 if dx == 0 else (2 if dx == 1 else 1)))
            cv.put(rx + dx, y, C("red", 3 if dx == 0 else (2 if dx == 1 else 1)))

    return cv


# ==============================================================================
# 6. mo2k-c20-santa-mailbox (1x2 = 16x32, Form-Class A)
# ==============================================================================
def gen_santa_mailbox() -> Canvas:
    cv = Canvas(16, 32)

    # Grounded drop shadow
    cv.drop_shadow_rect(2, 27, 15, 30)

    # Molded Crimson Cast-Iron Pedestal Base (x=2..12, y=24..29)
    # 2px 3/4 plinth ledge + 4px front base
    cv.hline(2, 12, 24, C("yellow", 4))
    cv.hline(2, 12, 25, C("red", 4))
    for y in range(26, 30):
        for x in range(2, 13):
            if x in (2, 12) or y == 29:
                cv.put(x, y, C("maple", 0))
            else:
                cv.put(x, y, C("red", 3 if x < 7 else (2 if x < 10 else 1)))

    # Vertical Crimson Mailbox Column (x=3..11, y=8..23)
    for y in range(9, 24):
        for x in range(3, 12):
            if x in (3, 11):
                cv.put(x, y, C("maple", 0))
            elif y == 9:
                cv.put(x, y, C("maple", 1))  # Snow cap overhang shadow!
            else:
                cv.put(x, y, C("red", 4 if x == 4 else (3 if x < 8 else (2 if x < 10 else 1))))

    # Golden Brass Mail Slot Hood (x=4..10, y=10..12) + Peeking Wish Letter!
    cv.hline(4, 10, 10, C("yellow", 4))
    cv.put(4, 10, C("yellow", 5))
    cv.hline(4, 10, 11, C("ink", 0))  # Mail slot opening
    cv.hline(4, 10, 12, C("yellow", 3))
    # Corner of white wish envelope tucked right into slot!
    cv.rect(6, 11, 9, 12, C("white", 6))
    cv.put(8, 12, C("red", 4))  # Tiny wax seal/stamp

    # 'NORTH POLE' Gold-Framed Cream Enamel Plaque (x=4..10, y=14..20)
    cv.rect(4, 14, 10, 20, C("yellow", 3))
    cv.hline(4, 10, 14, C("yellow", 5))
    cv.rect(5, 15, 9, 19, C("cream", 6))
    # Tiny festive emblem & letter lines inside plaque
    cv.put(7, 16, C("red", 3))
    cv.put(6, 16, C("green", 3))
    cv.put(8, 16, C("green", 3))
    cv.hline(6, 8, 18, C("navy", 2))

    # Strict Form-Class A 3/4 Snow-Capped Crimson Crown Top (x=2..12, y=2..8 -> 6px deep 3/4 top!)
    # Crimson 3/4 metal postbox cornice peeking crisply beneath sculpted snow pillow
    cv.rect(2, 3, 12, 8, C("red", 3))
    cv.hline(2, 12, 8, C("yellow", 4))  # Golden front cornice rim!
    cv.vline(2, 4, 8, C("maple", 0))
    cv.vline(12, 4, 8, C("maple", 0))
    # Fluffy 3/4 snow cushion resting atop the postbox roof (y=2..7)
    for y in range(3, 8):
        for x in range(3, 12):
            if y <= 5:
                col = C("white", 6) if x < 10 else C("coolwhite", 5)
            elif y == 6:
                col = C("coolwhite", 5) if x < 9 else C("coolwhite", 4)
            else:
                # Scalloped snow overhang dripping slightly over gold cornice
                if x in (4, 5, 8, 9):
                    col = C("white", 5)
                else:
                    continue
            cv.put(x, y, col)
    cv.hline(4, 10, 2, C("coolwhite", 4))
    cv.hline(5, 9, 3, C("white", 6))

    # Gleaming Golden Finial Knob peeking atop snow crown
    cv.rect(7, 1, 8, 2, C("yellow", 5))
    cv.put(7, 1, C("cream", 6))

    # Tiny Ribbon-Tied Wrapped Letters stacked beside right base (x=9..14, y=24..29)
    # Back tilted envelope
    cv.rect(10, 23, 14, 27, C("coolwhite", 3))
    cv.rect(11, 24, 13, 26, C("cream", 5))
    # Front crisp wish parcel/letter with 2px 3/4 top & red cross-ribbon
    cv.rect(9, 25, 14, 29, C("cream", 3))
    cv.rect(10, 25, 13, 26, C("white", 6))
    cv.rect(10, 27, 13, 28, C("cream", 5))
    cv.vline(11, 25, 29, C("red", 3))
    cv.hline(9, 14, 26, C("red", 4))
    cv.put(11, 25, C("yellow", 5))

    return cv


# ==============================================================================
# 7. mo2k-c20-winter-arch-led (4x3 = 64x48, Form-Class C)
# ==============================================================================
def gen_winter_arch_led() -> Canvas:
    cv = Canvas(64, 48)

    # Grounded drop shadows under left & right pedestals
    cv.drop_shadow_rect(3, 42, 16, 47)
    cv.drop_shadow_rect(48, 42, 61, 47)

    # --- 1) Recessed Back Arch Ring (4px higher & slightly narrower for true 3/4 tunnel vault!) ---
    bcx, bcy = 32.0, 28.0
    for y in range(3, 39):
        for x in range(6, 58):
            if y <= 24:
                d = math.hypot((x - bcx) / 1.0, (y - (bcy - 4)) / 0.92)
                in_back = (16.2 <= d <= 19.8)
            else:
                # Inner recessed tunnel legs visible along x=13..15 and x=48..50!
                in_back = (12 <= x <= 15) or (48 <= x <= 51)
            if in_back:
                if (x + y) % 5 == 0:
                    cv.put(x, y, C("glass", 5))
                elif (x * 3 + y) % 6 == 0:
                    cv.put(x, y, C("yellow", 4))
                else:
                    cv.put(x, y, C("navy", 2 if (x + y) % 2 == 0 else 1))

    # Overhead 3/4 Tunnel Vault Lattice Struts linking Back Arch to Front Arch
    for deg in range(20, 165, 18):
        rad = math.radians(deg)
        fx = int(round(32.0 - math.cos(rad) * 23.0))
        fy = int(round(29.0 - math.sin(rad) * 21.0))
        bx = int(round(32.0 - math.cos(rad) * 19.0))
        by = int(round(24.0 - math.sin(rad) * 17.5))
        cv.line(bx, by, fx, fy, C("blue", 4) if (deg // 18) % 2 == 0 else C("yellow", 3))

    # --- 2) Grand Front Illumination Archway (x=4..59, y=5..39) ---
    fcx, fcy = 32.0, 29.0
    for y in range(4, 40):
        for x in range(3, 61):
            if y <= 28:
                dx = (x - fcx)
                dy = (y - fcy) / 0.90
                d = math.hypot(dx, dy)
                in_arch = (18.2 <= d <= 25.4)
                band_pos = d - 18.2
            else:
                if 4 <= x <= 13:
                    in_arch = True
                    band_pos = 13 - x
                elif 50 <= x <= 59:
                    in_arch = True
                    band_pos = x - 50
                else:
                    in_arch = False
                    band_pos = 0

            if in_arch:
                # Outer / inner dark armature edge
                if band_pos < 1.1 or band_pos > 6.2:
                    cv.put(x, y, C("navy", 0))
                else:
                    # Intertwined spiral ribbons of Warm Gold & Icy Blue Starlight!
                    wave = math.sin(x * 0.45 + y * 0.45)
                    spark = ((x * 7 + y * 11) % 9)
                    if wave > 0.15:
                        # Warm gold LED garland strand
                        if spark == 0:
                            col = C("white", 6)
                        elif spark in (1, 2):
                            col = C("cream", 6)
                        elif band_pos < 4.0:
                            col = C("yellow", 5)
                        else:
                            col = C("orange", 4)
                    elif wave < -0.20:
                        # Icy-blue crystal snowflake garland strand
                        if spark == 0:
                            col = C("white", 6)
                        elif spark in (1, 3):
                            col = C("glass", 6)
                        else:
                            col = C("glass", 5 if band_pos < 4.2 else 4)
                    else:
                        # Lush dark evergreen & midnight truss base between LED bands
                        col = C("foliage", 2 if (x + y) % 2 == 0 else 1)
                    cv.put(x, y, col)

    # --- 3) Hanging Icicle Light Drops inside Arch Soffit ---
    for ix in range(17, 48, 3):
        # Find inner arch ceiling y at ix
        dx = ix - fcx
        if abs(dx) < 17.5:
            inner_y = int(round(fcy - math.sqrt(max(0.0, 18.2 ** 2 - dx ** 2)) * 0.90))
            drop_len = 3 if (ix % 6 == 2) else 2
            for dy in range(1, drop_len + 1):
                col = C("white", 6) if dy == drop_len else (C("glass", 6) if ix % 2 == 0 else C("yellow", 5))
                cv.put(ix, inner_y + dy, col)

    # --- 4) Radiant Center Keystone Bethlehem Star / Snowflake Medallion (cx=32, cy=8) ---
    kcx, kcy = 32, 8
    cv.ellipse(kcx, kcy, 4.5, 4.5, C("navy", 1))
    for d in range(1, 6):
        c_main = C("cream", 6) if d <= 2 else (C("yellow", 5) if d <= 4 else C("orange", 4))
        cv.put(kcx, kcy - d, c_main)
        cv.put(kcx, kcy + d, c_main)
        cv.put(kcx - d, kcy, c_main)
        cv.put(kcx + d, kcy, c_main)
    for d in range(1, 4):
        c_ice = C("glass", 6) if d <= 2 else C("blue", 4)
        cv.put(kcx - d, kcy - d, c_ice)
        cv.put(kcx + d, kcy - d, c_ice)
        cv.put(kcx - d, kcy + d, c_ice)
        cv.put(kcx + d, kcy + d, c_ice)
    cv.put(kcx, kcy, C("white", 6))

    # Festive crimson bows at arch haunches (x=11,y=25 and x=52,y=25)
    for bx in (9, 54):
        cv.rect(bx - 2, 24, bx + 2, 26, C("red", 3))
        cv.put(bx - 2, 24, C("red", 4))
        cv.put(bx + 2, 24, C("red", 4))
        cv.put(bx, 25, C("yellow", 5))
        cv.put(bx - 1, 27, C("red", 2))
        cv.put(bx + 1, 27, C("red", 2))

    # --- 5) Weighted 3/4 Plaza Planter Pedestals (x=3..14 and x=49..60, y=38..45) ---
    for px0 in (3, 49):
        px1 = px0 + 11
        # 4px-deep 3/4 top cap (y=38..41)
        for y in range(38, 42):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y == 38:
                    cv.put(x, y, C("steel", 1))
                elif y == 41:
                    cv.put(x, y, C("yellow", 5))  # Gold front rim edge
                else:
                    cv.put(x, y, C("coolwhite", 5 if x < px0 + 7 else 4))  # Snow-dusted cap
        # 4px vertical crimson & gold front face (y=42..45)
        for y in range(42, 46):
            for x in range(px0, px1 + 1):
                if x in (px0, px1) or y == 45:
                    cv.put(x, y, C("maple", 0))
                elif x in (px0 + 3, px1 - 3):
                    cv.put(x, y, C("yellow", 3))
                else:
                    cv.put(x, y, C("red", 3 if x < px0 + 7 else 2))

    return cv


# ==============================================================================
# 8. mo2k-c20-nutcracker-guard (1x3 = 16x48, Form-Class C)
# ==============================================================================
def gen_nutcracker_guard() -> Canvas:
    cv = Canvas(16, 48)

    # Grounded drop shadow
    cv.drop_shadow_rect(2, 44, 14, 47)

    # --- 1) Square 3/4 Crimson & Gold Plinth (x=2..13, y=39..45) ---
    # 4px-deep 3/4 plinth top (y=39..42)
    for y in range(39, 43):
        for x in range(2, 14):
            if x in (2, 13) or y == 39:
                cv.put(x, y, C("maple", 0))
            elif y == 42:
                cv.put(x, y, C("yellow", 4))  # Bright gold front edge
            else:
                cv.put(x, y, C("red", 3 if x < 9 else 2))
    # Plinth vertical front face (y=43..45)
    for y in range(43, 46):
        for x in range(2, 14):
            if x in (2, 13) or y == 45:
                cv.put(x, y, C("maple", 0))
            elif y == 44 and 5 <= x <= 10:
                cv.put(x, y, C("yellow", 4))  # Brass plaque
            else:
                cv.put(x, y, C("red", 2 if x < 8 else 1))

    # --- 2) Tall Glossy Black Cavalry Boots & White Dress Trousers (y=27..40) ---
    # Boots (left leg x=4..7, right leg x=8..11, y=33..40)
    for y in range(33, 41):
        for lx0 in (4, 8):
            cv.put(lx0, y, C("kuro", 0))
            cv.put(lx0 + 1, y, C("kuro", 3 if y < 39 else 2))  # Gloss specular
            cv.put(lx0 + 2, y, C("kuro", 1))
            cv.put(lx0 + 3, y, C("kuro", 0))
    # Golden boot cuffs at y=33
    cv.hline(4, 7, 33, C("yellow", 4))
    cv.hline(8, 11, 33, C("yellow", 3))

    # Crisp white dress trousers (y=27..32)
    for y in range(27, 33):
        cv.put(4, y, C("coolwhite", 2))
        cv.put(5, y, C("white", 6))
        cv.put(6, y, C("white", 5))
        cv.put(7, y, C("coolwhite", 2))
        cv.put(8, y, C("coolwhite", 2))
        cv.put(9, y, C("white", 5))
        cv.put(10, y, C("coolwhite", 4))
        cv.put(11, y, C("coolwhite", 1))

    # --- 3) Crimson Hussar Regiment Jacket & Epaulets (y=17..27) ---
    for y in range(18, 28):
        for x in range(4, 12):
            if x in (4, 11):
                cv.put(x, y, C("maple", 0))
            else:
                cv.put(x, y, C("red", 3 if x < 8 else 2))

    # Gold hussar chest braiding & center buttons
    for by in (19, 21, 23):
        cv.hline(5, 10, by, C("yellow", 4))
        cv.put(7, by, C("cream", 6))
        cv.put(8, by, C("yellow", 5))

    # Black belt & gleaming gold buckle (y=24)
    cv.hline(4, 11, 24, C("kuro", 0))
    cv.rect(7, 24, 8, 25, C("yellow", 5))

    # Wooden arms at attention (x=2..3 and x=12..13, y=18..26)
    for y in range(19, 25):
        cv.put(2, y, C("maple", 0))
        cv.put(3, y, C("red", 3))
        cv.put(12, y, C("red", 2))
        cv.put(13, y, C("maple", 0))
    # White gloved hands
    cv.rect(2, 25, 3, 26, C("white", 6))
    cv.rect(12, 25, 13, 26, C("coolwhite", 5))

    # Broad Golden Bullion Epaulets on shoulders (y=17..19)
    cv.rect(2, 17, 4, 18, C("yellow", 5))
    cv.put(2, 18, C("orange", 4))
    cv.rect(11, 17, 13, 18, C("yellow", 4))
    cv.put(13, 18, C("orange", 3))

    # --- 4) Carved Wooden Face, Rosy Cheeks & White Beard (y=11..18) ---
    for y in range(11, 17):
        for x in range(4, 12):
            if x in (4, 11):
                cv.put(x, y, C("wood", 2))
            else:
                cv.put(x, y, C("kinari", 4 if x < 9 else 3))
    # Expressive eyes & eyebrows
    cv.put(6, 12, C("kuro", 0))
    cv.put(9, 12, C("kuro", 0))
    cv.put(6, 11, C("white", 6))
    cv.put(9, 11, C("white", 6))
    # Rosy toy-soldier cheeks
    cv.put(5, 13, C("red", 4))
    cv.put(10, 13, C("red", 4))
    # Curled white mustache (y=14), iconic nutcracker toothy jaw (y=15), & tufted white beard (y=16..19)
    cv.hline(5, 10, 14, C("white", 6))
    cv.put(6, 15, C("kuro", 0))
    cv.put(7, 15, C("white", 6))
    cv.put(8, 15, C("white", 6))
    cv.put(9, 15, C("kuro", 0))
    for y in range(16, 19):
        cv.put(6, y, C("white", 6))
        cv.put(7, y, C("coolwhite", 4 if y == 17 else 5))
        cv.put(8, y, C("white", 6))
        cv.put(9, y, C("coolwhite", 4))

    # --- 5) Tall Black-Lacquer Shako Guard Hat & Plume (y=1..11) ---
    # 3/4 elliptical shako crown top (y=2..4)
    cv.hline(4, 11, 2, C("kuro", 2))
    cv.hline(3, 12, 3, C("kuro", 3))
    cv.hline(4, 11, 4, C("kuro", 4))
    # Shako cylinder (y=5..10)
    for y in range(5, 10):
        for x in range(3, 13):
            if x in (3, 12):
                cv.put(x, y, C("kuro", 0))
            elif x in (4, 5):
                cv.put(x, y, C("kuro", 2))
            else:
                cv.put(x, y, C("kuro", 1))
    # Gold visor brim & chin-chain (y=10)
    cv.hline(3, 12, 10, C("yellow", 4))
    cv.hline(5, 10, 10, C("yellow", 5))
    # Golden starburst cockade & crimson-gold plume
    cv.rect(7, 6, 8, 8, C("yellow", 5))
    cv.put(7, 7, C("cream", 6))
    cv.rect(7, 1, 8, 3, C("red", 4))
    cv.put(7, 1, C("yellow", 5))
    cv.put(8, 0, C("red", 3))

    # --- 6) Tall Golden Toy Halberd held in right hand (x=13..14, y=8..40) ---
    cv.vline(13, 14, 40, C("yellow", 3))
    cv.vline(13, 14, 24, C("yellow", 4))
    # Ornate golden halberd blade & finial (y=8..14)
    cv.vline(13, 8, 13, C("yellow", 5))
    cv.put(13, 8, C("cream", 6))
    cv.rect(14, 10, 15, 13, C("yellow", 4))
    cv.put(14, 11, C("cream", 6))

    return cv


# ==============================================================================
# 9. mo2k-c20-snow-globe-photo (3x3 = 48x48, Form-Class C)
# ==============================================================================
def gen_snow_globe_photo() -> Canvas:
    cv = Canvas(48, 48)

    # Grounded plaza shadow
    cv.drop_shadow_ellipse(24, 43.5, 20, 4.0)

    # --- 1) Tiered Crimson & Gold Pedestal Base (y=33..45) ---
    # Crisp 2px bottom golden brass molding ring
    cv.ellipse(24, 43.0, 18.2, 3.2, C("wood", 0))
    cv.ellipse(24, 42.4, 17.8, 2.9, C("yellow", 3))
    cv.ellipse(24, 41.8, 17.4, 2.6, C("yellow", 4))

    # Sculpted crimson pedestal drum (y=35..42)
    for y in range(35, 43):
        half_w = 17 if y < 42 else 15
        for x in range(24 - half_w, 24 + half_w):
            if x == 24 - half_w or x == 24 + half_w - 1:
                cv.put(x, y, C("maple", 0))
            elif y == 42 and (x < 11 or x > 36):
                continue
            else:
                lit = 4 if x < 16 else (3 if x < 28 else (2 if x < 35 else 1))
                cv.put(x, y, C("red", lit))

    # Golden decorative molding & holiday nameplate on front of base
    cv.ellipse(24, 35.0, 17.5, 3.5, C("yellow", 4))
    cv.rect(18, 38, 29, 41, C("yellow", 4))
    cv.rect(19, 39, 28, 40, C("cream", 5))
    # Tiny holly garnishes flanking nameplate
    for hx in (13, 34):
        cv.put(hx, 39, C("green", 3))
        cv.put(hx + 1, 39, C("red", 4))
        cv.put(hx, 40, C("foliage", 2))

    # --- 2) Crystal Glass Sphere & Winter Twilight Diorama (cx=24, cy=20, r=17.2) ---
    gcx, gcy, gr = 24.0, 20.0, 17.2

    # Fill interior winter twilight sky backdrop
    for y in range(2, 38):
        for x in range(6, 43):
            d = math.hypot(x - gcx, y - gcy)
            if d <= gr:
                # Deep winter twilight gradient
                if y < 12:
                    col = C("navy", 1 if (x + y) % 3 != 0 else 2)
                elif y < 21:
                    col = C("glass", 1 if y < 16 else 2)
                else:
                    col = C("glass", 2 if y < 27 else 3)
                cv.put(x, y, col)

    # Interior 3/4 snowy diorama ground floor inside sphere (y=29..35)
    for y in range(29, 36):
        for x in range(9, 40):
            if math.hypot(x - gcx, y - gcy) <= gr - 0.8:
                hill = 30.5 + 1.2 * math.sin((x - 10) * 0.3)
                if y >= hill:
                    cv.put(x, y, C("white", 6) if y < hill + 1.6 else C("coolwhite", 4 if x < 28 else 3))

    # Miniature Snowy Evergreen Pine Trees inside Globe!
    def mini_snow_pine(tx, ty_base, h):
        for py in range(ty_base - h, ty_base + 1):
            t = (py - (ty_base - h)) / max(1, h)
            hw = int(round(0.6 + t * (h * 0.36) + (0.7 if (py % 3 == 2) else 0.0)))
            for px in range(tx - hw, tx + hw + 1):
                if math.hypot(px - gcx, py - gcy) <= gr - 1.2:
                    is_tip = (py % 3 == 0) and (px <= tx + 1)
                    if is_tip:
                        cv.put(px, py, C("white", 6) if px <= tx else C("coolwhite", 4))
                    else:
                        cv.put(px, py, C("foliage", 4 if px < tx else (3 if px == tx else 1)))
        # Tiny glowing star & fairy dots
        cv.put(tx, ty_base - h - 1, C("yellow", 5))
        cv.put(tx - 1, ty_base - h // 2, C("cream", 6))
        cv.put(tx + 1, ty_base - h // 3, C("red", 4))

    mini_snow_pine(16, 31, 14)
    mini_snow_pine(31, 31, 12)
    mini_snow_pine(23, 30, 9)

    # Charming miniature red holiday cabin & tiny snowman inside globe!
    # Mini cabin (x=21..27, y=25..32)
    cv.rect(21, 27, 27, 32, C("red", 3))
    cv.vline(27, 27, 32, C("red", 2))
    # Glowing warm golden cabin window
    cv.rect(23, 28, 25, 30, C("yellow", 5))
    cv.put(24, 29, C("white", 6))
    # Pitched snowy cabin roof
    for ry, rx0, rx1 in [(24, 23, 25), (25, 21, 27), (26, 20, 28)]:
        cv.hline(rx0, rx1, ry, C("white", 6) if ry < 26 else C("coolwhite", 5))

    # Cute miniature snowman on left (x=12..13, y=28..32)
    cv.rect(12, 30, 13, 32, C("white", 6))
    cv.put(13, 31, C("coolwhite", 4))
    cv.put(12, 28, C("white", 6))
    cv.put(12, 29, C("red", 4))  # Tiny red scarf!

    # Swirling magical snowflakes inside dome
    flakes = [
        (14, 11), (20, 8), (27, 9), (33, 13), (11, 18), (24, 14),
        (36, 20), (19, 21), (28, 21), (13, 24), (35, 26), (22, 11)
    ]
    for fx, fy in flakes:
        cv.put(fx, fy, C("white", 6) if (fx + fy) % 2 == 0 else C("glass", 6))

    # --- 3) Crisp Curved Glass Sphere Rim & Specular Crescent Reflections ---
    for y in range(2, 38):
        for x in range(6, 43):
            d = math.hypot(x - gcx, y - gcy)
            # Outer 1px glass contour
            if gr - 1.05 <= d <= gr + 0.35:
                if y > 33:
                    continue  # Seated inside gold collar
                lit_rim = (x < gcx and y < gcy + 4)
                if lit_rim:
                    cv.put(x, y, C("glass", 6) if (x + y) < 34 else C("glass", 5))
                else:
                    cv.put(x, y, C("glass", 3) if y < 26 else C("navy", 0))
            # Curved upper-left specular window reflection crescent (r=13.5..14.8)
            elif 13.3 <= d <= 14.8 and x < gcx - 2 and y < gcy - 2:
                cv.put(x, y, C("white", 6) if d < 14.1 else C("glass", 6))
            # Secondary lower-right rim reflection glint
            elif 14.2 <= d <= 15.2 and x > gcx + 5 and 22 <= y <= 29:
                cv.put(x, y, C("glass", 5))

    # Re-seat front lip of golden collar cleanly around base of glass dome
    for x in range(9, 40):
        dy = int(round(33.5 + 2.2 * math.sin(((x - 8) / 32.0) * math.pi)))
        if dy >= 35:
            cv.put(x, dy, C("yellow", 5 if x < 26 else 3))

    return cv


# ==============================================================================
# 10. mo2k-c20-winter-hotchoco (3x2 = 48x32, Form-Class A)
# ==============================================================================
def gen_winter_hotchoco() -> Canvas:
    cv = Canvas(48, 32)

    # Grounded street drop shadow
    cv.drop_shadow_rect(3, 27, 46, 31)

    # --- 1) Overhead Street-Cart Frame, Striped Awning Valance & Warm Hanging Bulb ---
    # Steel support poles rising from back corners of cart (x=19, x=44, y=4..12)
    cv.vline(19, 4, 12, C("steel", 2))
    cv.vline(44, 4, 12, C("steel", 1))

    # Compact 3/4 red-and-cream winter pocha canopy strip (x=18..45, y=1..5)
    for y in range(1, 6):
        for x in range(18, 46):
            stripe = ((x - 18) // 3) % 2 == 0
            if x in (18, 45) or y == 1:
                cv.put(x, y, C("maple", 0) if stripe else C("cream", 1))
            elif y <= 3:
                # 3/4 pitched top strip
                cv.put(x, y, C("red", 4 if y == 3 else 3) if stripe else C("cream", 6 if y == 3 else 5))
            else:
                # Scalloped front valance
                if y == 5 and ((x - 18) % 3 == 1):
                    cv.put(x, y, C("red", 2) if stripe else C("cream", 4))
                elif y == 4:
                    cv.put(x, y, C("red", 3) if stripe else C("cream", 5))

    # Glowing warm incandescent hanging bulb (cx=31, y=5..8)
    cv.put(31, 5, C("kuro", 1))
    cv.put(31, 6, C("white", 6))
    cv.put(31, 7, C("cream", 6))
    for hx, hy in [(30, 6), (32, 6), (30, 7), (32, 7), (31, 8)]:
        cv.put_if_empty(hx, hy, C("yellow", 5))

    # --- 2) Left Side: Korean Roasted Sweet-Potato Iron Drum (군고구마 통, x=3..17, y=3..29) ---
    # Iron legs
    cv.rect(4, 27, 5, 29, C("kuro", 1))
    cv.rect(15, 27, 16, 29, C("kuro", 0))

    # Cylindrical seasoned-iron drum body (x=3..17, y=13..27)
    for y in range(13, 28):
        for x in range(3, 18):
            if x in (3, 17) or y == 27:
                cv.put(x, y, C("kuro", 0))
            elif y in (18, 22):
                # Iron reinforcement bands
                cv.put(x, y, C("steel", 3 if x < 10 else 1))
            else:
                sh = 3 if x in (5, 6) else (2 if x < 12 else 1)
                if (x + y) % 7 == 0 and 6 <= x <= 14:
                    cv.put(x, y, C("cha", 2))  # Warm heat patina
                else:
                    cv.put(x, y, C("steel", sh))

    # Little pull-out sweet-potato roasting drawers on front (y=16..17)
    for dx in (5, 9, 13):
        cv.rect(dx, 16, dx + 2, 17, C("kuro", 1))
        cv.put(dx + 1, 16, C("orange", 4))  # Warm amber heat glow

    # Glowing orange charcoal firebox slot at bottom front (x=7..13, y=24..25)
    cv.rect(6, 24, 14, 25, C("kuro", 0))
    cv.hline(7, 13, 24, C("orange", 4))
    cv.hline(8, 12, 25, C("yellow", 5))
    cv.put(10, 24, C("white", 6))
    cv.put(7, 25, C("red", 3))

    # Strict Form-Class A 5px-deep 3/4 Elliptical Drum Lid (cx=10, y=10..14)
    cv.ellipse(10, 12.5, 7.2, 2.5, C("kuro", 0))
    cv.ellipse(10, 12.0, 6.4, 2.0, C("steel", 3))
    cv.hline(5, 15, 14, C("steel", 4))  # Crisp 1px front rim highlight

    # Golden-amber roasted sweet potatoes (군고구마) resting on top warming rack!
    cv.rect(9, 11, 12, 12, C("maple", 2))
    cv.put(10, 11, C("yellow", 5))
    cv.put(11, 11, C("orange", 4))
    cv.rect(12, 12, 15, 13, C("maple", 3))
    cv.put(13, 12, C("yellow", 5))

    # Short iron stovepipe chimney (x=5..7, y=4..11) + puffing winter steam!
    for y in range(4, 12):
        cv.put(5, y, C("kuro", 1))
        cv.put(6, y, C("steel", 4))
        cv.put(7, y, C("steel", 2))
    cv.hline(5, 7, 4, C("kuro", 0))
    # Puffing white steam wisps
    cv.put(6, 2, C("coolwhite", 5))
    cv.put(5, 1, C("white", 6))
    cv.put(7, 1, C("coolwhite", 4))
    cv.put(4, 0, C("coolwhite", 5))

    # --- 3) Right Side: Form-Class A 3/4 Street-Food Cart (Bungeoppang & Hot Choco, x=18..45) ---
    # 6px-deep parallel rectangular 3/4 counter top (y=11..16)
    for y in range(11, 17):
        for x in range(18, 46):
            if x in (18, 45) or y == 11:
                cv.put(x, y, C("steel", 1) if x < 34 else C("darkwood", 1))
            elif y == 16:
                cv.put(x, y, C("steel", 6) if x < 34 else C("cedar", 6))  # 1px front edge
            else:
                if x < 34:
                    cv.put(x, y, C("steel", 4 if (x + y) % 3 != 0 else 5))
                else:
                    cv.put(x, y, C("cedar", 5 if x < 41 else 4))

    # Cast-iron Bungeoppang (붕어빵) waffle grill on left deck (x=20..30, y=12..15)
    cv.rect(20, 12, 30, 15, C("kuro", 1))
    # 4 golden fish-shaped bungeoppang pastries!
    for fx, fy in [(21, 12), (26, 12), (21, 14), (26, 14)]:
        cv.put(fx, fy, C("yellow", 5))
        cv.put(fx + 1, fy, C("orange", 4))
        cv.put(fx + 2, fy, C("orange", 3))  # tail fin
    # Brass batter kettle beside iron (x=31..33, y=11..14)
    cv.rect(31, 12, 33, 14, C("yellow", 4))
    cv.put(31, 12, C("cream", 6))
    cv.put(32, 11, C("yellow", 5))

    # Festive Red Hot-Choco Dispenser & Steaming Cups on right deck (x=35..44)
    cv.rect(35, 9, 38, 14, C("red", 3))
    cv.vline(35, 10, 14, C("red", 4))
    cv.hline(35, 38, 9, C("steel", 5))
    cv.put(36, 8, C("steel", 6))
    # Two steaming hot-choco cups (x=40..41 and x=42..43, y=12..15)
    for cx_cup in (40, 43):
        cv.rect(cx_cup, 13, cx_cup + 1, 15, C("cream", 6))
        cv.put(cx_cup, 14, C("red", 3))  # cup sleeve
        cv.put(cx_cup, 12, C("wood", 2))  # rich hot chocolate
        cv.put(cx_cup + 1, 12, C("white", 6))  # marshmallow / foam
        cv.put(cx_cup, 10, C("coolwhite", 5))  # steam pixel

    # Vertical Cart Front Body (x=18..45, y=17..27)
    for y in range(17, 28):
        for x in range(18, 46):
            if x in (18, 45) or y == 27:
                cv.put(x, y, C("darkwood", 0))
            elif y == 17:
                cv.put(x, y, C("darkwood", 1))  # Counter overhang shadow
            else:
                cv.put(x, y, C("cedar", 3 if (x % 3 != 0) else 2))

    # Crisp Korean Street-Food Placard on Front (x=21..42, y=19..25)
    cv.rect(21, 19, 42, 25, C("red", 2))
    cv.rect(22, 20, 41, 24, C("cream", 6))
    # Cute golden Bungeoppang fish icon on left of sign
    cv.rect(24, 21, 27, 23, C("orange", 4))
    cv.put(24, 22, C("yellow", 5))
    cv.put(28, 21, C("orange", 3))
    cv.put(28, 23, C("orange", 3))
    cv.put(25, 22, C("wood", 1))  # tiny fish eye
    # Crisp pixel menu lettering / hot choco mug icon on right of sign
    cv.hline(31, 35, 21, C("red", 2))
    cv.hline(31, 34, 23, C("wood", 2))
    cv.rect(37, 21, 39, 23, C("red", 3))
    cv.put(40, 22, C("red", 3))
    cv.hline(37, 39, 21, C("white", 6))

    # Spoked Push-Cart Wheel & Stand Leg (y=24..30)
    wcx, wcy = 24, 27
    for wy in range(24, 31):
        for wx in range(21, 28):
            d = math.hypot(wx - wcx, wy - wcy)
            if 2.1 <= d <= 3.3:
                cv.put(wx, wy, C("kuro", 1 if wy < 28 else 0))
            elif d < 1.2:
                cv.put(wx, wy, C("steel", 5))
            elif wx == wcx or wy == wcy:
                cv.put(wx, wy, C("steel", 3))
    # Right cart support leg
    cv.rect(41, 27, 42, 29, C("steel", 2))

    return cv


SPRITES = [
    ("mo2k-c20-xmas-tree-plaza", (3, 4), "Class C", gen_xmas_tree_plaza),
    ("mo2k-c20-xmas-gift-pile", (2, 2), "Class A", gen_xmas_gift_pile),
    ("mo2k-c20-xmas-market-hut", (4, 3), "Class A", gen_xmas_market_hut),
    ("mo2k-c20-reindeer-light", (2, 3), "Class C", gen_reindeer_light),
    ("mo2k-c20-xmas-wreath-wall", (3, 2), "Class B", gen_xmas_wreath_wall),
    ("mo2k-c20-santa-mailbox", (1, 2), "Class A", gen_santa_mailbox),
    ("mo2k-c20-winter-arch-led", (4, 3), "Class C", gen_winter_arch_led),
    ("mo2k-c20-nutcracker-guard", (1, 3), "Class C", gen_nutcracker_guard),
    ("mo2k-c20-snow-globe-photo", (3, 3), "Class C", gen_snow_globe_photo),
    ("mo2k-c20-winter-hotchoco", (3, 2), "Class A", gen_winter_hotchoco),
]


def build_preview_4x(rendered):
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 320
    pad = 20
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 | c20_b03 (Christmas, Year-End Illumination & Winter Festival) | 4x Nearest QA",
        fill=(250, 243, 220, 255),
        font=font,
    )

    for idx, (name, (tw, th), fclass, img) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h

        # Card background
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6],
                       fill=(42, 38, 64, 255), outline=(90, 84, 108, 255))

        # Checkerboard stage sized to scaled sprite
        sw, sh = img.width * scale, img.height * scale
        sx = x0 + (cell_w - sw) // 2
        sy = y0 + 42 + (cell_h - 62 - sh) // 2

        chk = 8
        for cy in range(0, sh, chk):
            for cx in range(0, sw, chk):
                c_bg = (62, 58, 82, 255) if ((cx // chk + cy // chk) % 2 == 0) else (52, 48, 70, 255)
                draw.rectangle(
                    [sx + cx, sy + cy, min(sx + sw - 1, sx + cx + chk - 1), min(sy + sh - 1, sy + cy + chk - 1)],
                    fill=c_bg,
                )

        # Paste 4x nearest-neighbor sprite
        up = img.resize((sw, sh), resample=Image.NEAREST)
        sheet.alpha_composite(up, (sx, sy))

        # Draw 16px*4 (=64px) tile grid boundary
        draw.rectangle([sx - 1, sy - 1, sx + sw, sy + sh], outline=(118, 112, 132, 255))

        # Labels
        short_id = name.replace("mo2k-c20-", "")
        draw.text((x0 + 12, y0 + 10), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (x0 + 12, y0 + 24),
            f"{tw}x{th} ({img.width}x{img.height}px) [{fclass}]",
            fill=(236, 208, 96, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for name, (tw, th), fclass, fn in SPRITES:
        cv = fn()
        assert cv.w == tw * 16 and cv.h == th * 16, f"Size mismatch for {name}"
        img = cv.to_image()
        # Self-audit strict palette, binary alpha, and zero pure black
        for y in range(img.height):
            for x in range(img.width):
                r, g, b, a = img.getpixel((x, y))
                assert a in (0, 255), f"Alpha violation in {name} at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black in {name} at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation in {name} at ({x},{y}): {(r,g,b)}"
        out_path = PIECES_DIR / f"{name}.png"
        img.save(out_path)
        rendered.append((name, (tw, th), fclass, img))
        print(f"Generated {out_path.name} ({img.width}x{img.height}px)")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
