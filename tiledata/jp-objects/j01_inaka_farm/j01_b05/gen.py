#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel-art generator for:
Japanese Rural Objects — J01 (j01_inaka_farm), Batch j01_b05
(벼 건조 はざ掛け·짚더미·비닐하우스·모판 10종)

All opaque pixels are 100% locked to fable-city.json (pv=0),
binary alpha 0/255 (av=0), and zero #000000 (0px).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def shadow_band(self, x0: int, x1: int, y0: int, y1: int) -> None:
        dark = PAL["asphalt"][1]
        mid = PAL["asphalt"][2]
        for y in range(y0, y1 + 1):
            inset = abs(y - (y0 + y1) // 2)
            for x in range(x0 + inset, x1 - inset + 1):
                col = dark if (y < y1 and x0 + inset < x < x1 - inset) else mid
                self.set_if_empty(x, y, col)

    def save(self, filename: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / filename
        self.img.save(out)
        return out


def draw_bamboo_pole(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    lit: bool = True,
) -> None:
    """Draw a 2px-thick seasoned greenish-straw bamboo pole with dark node rings."""
    moss = PAL["moss"]
    straw = PAL["straw"]
    core = straw[4] if lit else moss[2]
    edge = moss[3] if lit else moss[1]
    node = moss[0] if not lit else straw[1]

    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        is_node = (i % 6 == 3)
        if abs(y1 - y0) >= abs(x1 - x0):
            cv.set(x, y, node if is_node else core)
            cv.set(x + 1, y, node if is_node else edge)
        else:
            cv.set(x, y, node if is_node else core)
            cv.set(x, y + 1, node if is_node else edge)


def draw_stubble_tuft(cv: Canvas, cx: int, cy: int) -> None:
    straw = PAL["straw"]
    soil = PAL["soil"]
    cv.set(cx - 1, cy, soil[1])
    cv.set(cx, cy, soil[2])
    cv.set(cx + 1, cy, soil[1])
    cv.set(cx - 1, cy - 1, straw[2])
    cv.set(cx, cy - 1, straw[3])
    cv.set(cx, cy - 2, straw[4])
    cv.set(cx + 1, cy - 1, straw[2])


# ==============================================================================
# 1. jp-j01-hazakake-gold (4x2 = 64x32, Form-Class C)
# ==============================================================================
def gen_hazakake_gold() -> None:
    cv = Canvas(64, 32)
    straw = PAL["straw"]
    yel = PAL["yellow"]
    wood = PAL["wood"]
    moss = PAL["moss"]
    soil = PAL["soil"]

    # Ground shadow & autumn paddy stubble along base
    cv.shadow_band(3, 61, 27, 30)
    for tx in (7, 16, 25, 36, 46, 56):
        draw_stubble_tuft(cv, tx, 29)

    # Back legs of A-frame bamboo supports (planted higher y=25..26, darker)
    draw_bamboo_pole(cv, 7, 4, 12, 26, lit=False)
    draw_bamboo_pole(cv, 30, 4, 35, 26, lit=False)
    draw_bamboo_pole(cv, 55, 4, 59, 26, lit=False)

    # Center front A-frame leg sits behind the overhanging middle sheaves (peeks at top & bottom!)
    draw_bamboo_pole(cv, 33, 3, 28, 28, lit=True)

    # Lower horizontal brace pole peeking underneath sheaves
    draw_bamboo_pole(cv, 5, 20, 58, 20, lit=False)

    # Upper main horizontal bamboo bar (y=8..9)
    draw_bamboo_pole(cv, 2, 8, 61, 8, lit=True)

    # Center A-frame X-lashing peeking between left & right sheaf banks (x=31..33)
    cv.rect(31, 7, 33, 9, wood[1])
    cv.set(31, 7, wood[3])

    # Thick golden harvested rice sheaves draped heavily over the upper bamboo rack
    # 5 bundles on left span + 5 bundles on right span (center bamboo knot peeks at x=31..32!)
    bundle_xs = [9, 13, 17, 21, 26, 33, 37, 41, 45, 50]
    for idx, bx in enumerate(bundle_xs):
        w = 4
        bot = 25 + (idx % 2)
        is_sun_crest = (idx % 3 != 2)

        for dx in range(w):
            x = bx + dx
            top_y = 6 if (0 < dx < w - 1) else 7
            for y in range(top_y, bot + 1):
                if y <= 7:
                    col = yel[5] if (dx == 1 and is_sun_crest) else (yel[4] if dx <= 2 else straw[4])
                elif y <= 10:
                    col = yel[4] if dx <= 1 else (straw[4] if dx == 2 else straw[3])
                elif y == 11:
                    # Hemp binding twine around waist of sheaf
                    col = wood[2] if dx <= 1 else wood[1]
                elif y <= 18:
                    # Dense vertical straw stalks
                    if dx == 0:
                        col = straw[4] if is_sun_crest else straw[3]
                    elif dx == 1:
                        col = yel[4] if ((y + idx) % 3 == 0) else straw[4]
                    elif dx == 2:
                        col = straw[2] if ((y + idx) % 3 == 1) else straw[3]
                    else:
                        col = straw[0] if y > 13 else straw[1]
                else:
                    # Heavy drooping golden rice grain panicles at bottom
                    grain_hash = (x * 5 + y * 3 + idx) % 5
                    if dx == 3:
                        col = straw[0] if y < bot else wood[0]
                    elif grain_hash == 0:
                        col = yel[5] if dx <= 1 else yel[3]
                    elif grain_hash in (1, 2):
                        col = yel[4] if dx <= 1 else yel[2]
                    elif grain_hash == 3:
                        col = straw[4] if dx <= 1 else straw[2]
                    else:
                        col = straw[2] if dx <= 1 else straw[1]
                cv.set(x, y, col)

        # Fringed grain tips & deep shadow crease between sheaves
        cv.set(bx + 1, bot + 1, yel[3])
        cv.set(bx + 2, bot + 1, straw[2])
        if bx not in (26, 50):
            cv.vline(bx + w, 9, bot - 1, straw[0])
        cv.set(bx, 6, straw[2])

    # Dark outline caps along upper sheaf ridge so silhouette pops cleanly
    for x in range(9, 54):
        if 30 <= x <= 32:
            continue
        for y in (5, 6):
            if cv.get(x, y)[3] == 0 and cv.get(x, y + 1)[3] == 255:
                cv.set(x, y, straw[1] if x % 2 == 0 else straw[2])

    # Outer front A-frame bamboo legs crossing clearly on left & right ends (planted lower y=29)
    draw_bamboo_pole(cv, 10, 3, 3, 29, lit=True)
    draw_bamboo_pole(cv, 53, 3, 60, 29, lit=True)

    # Dark hemp rope lashings at outer X-intersections
    for lx, ly in ((8, 8), (55, 8)):
        cv.rect(lx, ly, lx + 2, ly + 2, wood[1])
        cv.set(lx, ly, wood[3])
        cv.set(lx + 2, ly + 2, wood[0])

    # Projecting bamboo pole tips on left & right ends
    cv.rect(1, 8, 3, 9, moss[4])
    cv.set(1, 9, moss[1])
    cv.rect(60, 8, 62, 9, moss[3])
    cv.set(62, 9, moss[0])

    # Scattered fallen golden rice stalks at ground level
    for gx, gy in ((14, 28), (15, 28), (22, 29), (41, 28), (42, 29), (49, 28)):
        cv.set(gx, gy, yel[3] if gx % 2 == 0 else straw[3])
    cv.set(4, 29, soil[1])
    cv.set(60, 29, soil[1])

    cv.save("jp-j01-hazakake-gold.png")


# ==============================================================================
# 2. jp-j01-hazakake-empty (4x2 = 64x32, Form-Class C)
# ==============================================================================
def gen_hazakake_empty() -> None:
    cv = Canvas(64, 32)
    straw = PAL["straw"]
    yel = PAL["yellow"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    asphalt = PAL["asphalt"]

    # Grounded diagonal pole shadows on autumn ground
    cv.hline(4, 60, 29, asphalt[2])
    cv.hline(6, 58, 28, asphalt[1])
    for sx in range(8, 56, 4):
        cv.set(sx, 27, asphalt[2])

    # Autumn cut rice stubble clumps & leftover chaff
    for tx in (9, 17, 24, 33, 41, 48, 55):
        draw_stubble_tuft(cv, tx, 28 + (tx % 2))
    for cx, cy in ((13, 28), (20, 29), (28, 28), (37, 29), (45, 28), (52, 29)):
        cv.set(cx, cy, straw[3] if cx % 2 == 0 else yel[2])
        cv.set(cx + 1, cy, soil[2])

    # Back legs of 3 crossed bamboo A-frames (planted higher y=25..26, shaded)
    draw_bamboo_pole(cv, 6, 4, 14, 25, lit=False)
    draw_bamboo_pole(cv, 30, 4, 36, 25, lit=False)
    draw_bamboo_pole(cv, 53, 4, 59, 25, lit=False)

    # Lower horizontal bamboo drying bar (y=18..19)
    draw_bamboo_pole(cv, 4, 18, 59, 18, lit=False)

    # Upper main horizontal bamboo drying bar (y=9..10)
    draw_bamboo_pole(cv, 2, 9, 61, 9, lit=True)

    # Front legs of 3 crossed bamboo A-frames (planted lower y=29, sunlit)
    draw_bamboo_pole(cv, 12, 3, 4, 29, lit=True)
    draw_bamboo_pole(cv, 34, 3, 27, 29, lit=True)
    draw_bamboo_pole(cv, 57, 3, 49, 29, lit=True)

    # Dark hemp rope X-lashings at upper & lower joints
    for lx, ly in ((8, 8), (31, 8), (54, 8), (6, 18), (29, 18), (51, 18)):
        cv.rect(lx, ly, lx + 2, ly + 2, wood[1])
        cv.set(lx, ly, wood[3])
        cv.set(lx + 2, ly + 2, wood[0])

    # Dangling hemp twine loops & forgotten straw wisps hanging from bars
    twine_specs = [
        (15, 10, 16),
        (19, 10, 15),
        (23, 10, 17),
        (26, 10, 14),
        (38, 10, 16),
        (42, 10, 15),
        (46, 10, 17),
        (17, 19, 24),
        (25, 19, 23),
        (40, 19, 25),
        (45, 19, 23),
    ]
    for tx, y0, y1 in twine_specs:
        cv.set(tx, y0, wood[2])
        for y in range(y0 + 1, y1 + 1):
            sway = 1 if (y == y1 and tx % 2 == 0) else 0
            col = cream[3] if y % 2 == 0 else straw[3]
            cv.set(tx + sway, y, col)
        if tx in (19, 38, 46):
            cv.set(tx - 1, y0 + 2, yel[3])
            cv.set(tx + 1, y0 + 3, straw[4])

    cv.save("jp-j01-hazakake-empty.png")


# ==============================================================================
# 3. jp-j01-wara-nio-stack (2x2 = 32x32, Form-Class C)
# ==============================================================================
def gen_wara_nio_stack() -> None:
    cv = Canvas(32, 32)
    straw = PAL["straw"]
    yel = PAL["yellow"]
    wood = PAL["wood"]
    moss = PAL["moss"]
    cedar = PAL["cedar"]

    # Ground shadow ellipse
    cv.ellipse_fill(16.5, 28.2, 12.5, 2.6, PAL["asphalt"][1])
    cv.ellipse_fill(16.0, 28.0, 11.5, 2.0, PAL["asphalt"][0])

    # Projecting center bamboo pole (x=15..16, y=1..6)
    cv.vline(15, 1, 6, moss[4])
    cv.vline(16, 1, 6, moss[2])
    cv.hline(15, 16, 1, straw[5])
    cv.hline(15, 16, 3, moss[0])  # bamboo node

    # Top conical straw cap (waraboushi, y=5..10) + tiered bundled body (y=10..27)
    for y in range(5, 28):
        if y <= 9:
            half_w = 2 + int((y - 5) * 1.15)
        elif y <= 16:
            half_w = 6 + int((y - 9) * 0.58)
        else:
            half_w = 10 + int((y - 16) * 0.2)

        x_left = 15 - half_w
        x_right = 16 + half_w
        span = max(x_right - x_left, 1)

        for x in range(x_left, x_right + 1):
            rel = (x - x_left) / span
            # Vertical straw bundle ribs rather than noisy speckle
            rib = (x - 4) % 3

            if x == x_left:
                cv.set(x, y, straw[1] if y < 24 else straw[0])
                continue
            if x == x_right:
                cv.set(x, y, straw[0] if y > 9 else straw[1])
                continue

            if y <= 8:
                if rel < 0.45:
                    col = yel[5] if rib == 0 else yel[4]
                elif rel < 0.75:
                    col = straw[4] if rib != 2 else yel[3]
                else:
                    col = straw[2]
            else:
                tier_dip = 1 if y in (10, 18) else 0
                if rel < 0.28:
                    idx = 4 - tier_dip
                    col = yel[min(idx + (1 if rib == 0 and y < 20 else 0), 4)] if rib != 2 else straw[max(idx, 2)]
                elif rel < 0.56:
                    idx = 4 - tier_dip if rib == 0 else 3 - tier_dip
                    col = straw[max(idx, 2)] if rib != 1 else yel[max(idx - 1, 2)]
                elif rel < 0.80:
                    idx = 2 - tier_dip if rib == 2 else 3 - tier_dip
                    col = straw[max(idx, 1)] if rib != 1 else cedar[3]
                else:
                    col = straw[1] if (rib == 0 and tier_dip == 0) else straw[0]
            cv.set(x, y, col)

    # 3/4 curved dark hemp rope bindings hugging the cone (asymmetric knots so zero face pareidolia!)
    rope_rings = [
        (9, 6, -2),
        (15, 9, 3),
        (21, 11, -4),
    ]
    for base_y, half_w, knot_dx in rope_rings:
        for dx in range(-half_w + 1, half_w):
            x = 15 + dx
            # Smooth 3/4 downward arc across front of cone
            norm = abs(dx) / max(half_w, 1)
            sag = 2 if norm < 0.4 else (1 if norm < 0.78 else 0)
            ry = base_y + sag
            col = wood[3] if dx < -2 else (wood[2] if dx < 3 else wood[0])
            cv.set(x, ry, col)
            if dx == knot_dx:
                cv.set(x, ry, wood[1])
                cv.set(x, ry + 1, wood[2])
                cv.set(x + 1, ry + 1, wood[0])

    # Scalloped straw bundle skirt fringe along bottom y=27..28
    for x in range(5, 27):
        if x % 3 == 0:
            cv.set(x, 28, straw[0])
        elif x < 15:
            cv.set(x, 27, yel[3] if x % 2 == 0 else straw[3])
            cv.set(x, 28, straw[2])
        else:
            cv.set(x, 27, straw[2] if x % 2 == 0 else straw[1])
            cv.set(x, 28, straw[1])

    cv.save("jp-j01-wara-nio-stack.png")


# ==============================================================================
# 4. jp-j01-hay-rolls-white (3x2 = 48x32, Form-Class A)
# ==============================================================================
def draw_silage_roll(cv: Canvas, x0: int, y0: int, w: int, h: int, tag_color: tuple[int, int, int, int]) -> None:
    """Upright cylindrical white silage marshmallow bale with deep 7px 3/4 elliptical top cap."""
    white = PAL["white"]
    cw = PAL["coolwhite"]
    top_h = 7
    cx = x0 + (w - 1) / 2.0
    cy_top = y0 + (top_h - 1) / 2.0
    cy_bot = y0 + h - 3.5
    rx = w / 2.0 - 0.3
    ry_top = top_h / 2.0
    ry_bot = 2.8

    for x in range(x0, x0 + w):
        nx = (x - cx) / max(rx, 0.001)
        if abs(nx) > 1.0:
            continue
        edge_drop = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_start = int(round(cy_top))
        y_end = int(round(cy_bot + ry_bot * edge_drop))
        rel = (x - x0) / max(w - 1, 1)

        for y in range(y_start, y_end + 1):
            if x == x0 or x == x0 + w - 1 or y == y_end:
                col = cw[0] if rel > 0.5 else cw[1]
            else:
                is_band = (y in (y0 + 10, y0 + 15))
                if rel < 0.22:
                    col = cw[4] if is_band else white[5]
                elif rel < 0.52:
                    col = white[5] if is_band else white[6]
                elif rel < 0.76:
                    col = cw[3] if is_band else cw[4]
                else:
                    col = cw[1] if is_band else cw[2]
            cv.set(x, y, col)

    # Crisp 7px 3/4 elliptical top cap
    for y in range(y0, y0 + top_h + 1):
        for x in range(x0, x0 + w):
            nx = (x - cx) / max(rx, 0.001)
            ny = (y - cy_top) / max(ry_top, 0.001)
            r2 = nx * nx + ny * ny
            if r2 <= 1.05:
                if r2 >= 0.78:
                    if ny < 0:
                        col = cw[1] if nx > 0.3 else cw[2]
                    else:
                        col = white[6] if nx < 0.45 else cw[4]
                elif 0.20 <= r2 <= 0.34:
                    col = cw[4] if (nx + ny) < 0 else cw[3]
                elif r2 < 0.08:
                    col = cw[3]
                else:
                    col = white[6] if (nx * 0.6 + ny * 0.4) < 0.25 else white[5]
                cv.set(x, y, col)

    for x in range(x0 + 2, x0 + w - 2):
        nx = (x - cx) / max(rx, 0.001)
        ry_front = int(round(cy_top + ry_top * math.sqrt(max(0.0, 1.0 - nx * nx)))) + 1
        cv.set(x, ry_front, cw[3] if nx < 0.2 else cw[2])

    mx = int(cx) - 1
    my = y0 + top_h + 4
    cv.set(mx, my, tag_color)
    cv.set(mx + 1, my, tag_color)


def gen_hay_rolls_white() -> None:
    cv = Canvas(48, 32)
    straw = PAL["straw"]
    yel = PAL["yellow"]
    wood = PAL["wood"]

    cv.shadow_band(2, 46, 27, 30)

    # Back-left white cylindrical silage roll
    draw_silage_roll(cv, 2, 4, 15, 23, PAL["blue"][3])

    # Bound golden rectangular straw bale on right (x=31..45, y=10..28, Form-Class A box!)
    bx0, bx1 = 31, 45
    # 6px flat rectangular 3/4 top plane (y=10..15, horizontal compressed golden straw streaks)
    for y in range(10, 16):
        for x in range(bx0, bx1 + 1):
            if y == 10 or x in (bx0, bx1):
                col = straw[2] if x < 42 and y > 10 else straw[1]
            else:
                streak = ((x // 2) + y * 2) % 3
                if streak == 0:
                    col = yel[4] if x < 41 else yel[3]
                elif streak == 1:
                    col = straw[5] if x < 40 else straw[4]
                else:
                    col = straw[4]
            cv.set(x, y, col)

    # 1px bright sunlit front bevel edge (y=16) + 1px eave shadow crease (y=17)
    cv.hline(bx0 + 1, bx1 - 1, 16, yel[5])
    cv.set(bx0, 16, straw[2])
    cv.set(bx1, 16, straw[0])
    cv.hline(bx0 + 1, bx1 - 1, 17, straw[1])
    cv.set(bx0, 17, straw[1])
    cv.set(bx1, 17, straw[0])

    # Vertical front face of compressed straw bale (y=18..28, horizontal layered fibers, zero checkerboard!)
    for y in range(18, 29):
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                col = straw[1]
            elif x == bx1 or y == 28:
                col = straw[0]
            else:
                # 2-3px horizontal straw fiber segments
                seg = ((x // 3) + y * 2) % 4
                if x < 39:
                    col = yel[3] if seg == 0 else (straw[3] if seg in (1, 2) else straw[2])
                else:
                    col = straw[3] if seg == 0 else (straw[2] if seg in (1, 2) else straw[1])
            cv.set(x, y, col)

    # Two taut baling-twine cords wrapping across top plane AND front face
    for tx in (35, 41):
        cv.vline(tx, 11, 15, wood[3])
        cv.set(tx, 16, wood[4])
        cv.vline(tx, 17, 27, wood[1])

    # Foreground center-left white cylindrical silage roll
    draw_silage_roll(cv, 15, 7, 16, 23, PAL["green"][3])

    # Loose golden hay wisps around base
    for gx, gy in ((13, 28), (30, 29), (33, 29), (44, 29)):
        cv.set(gx, gy, yel[3] if gx % 2 == 0 else straw[3])

    cv.save("jp-j01-hay-rolls-white.png")


# ==============================================================================
# 5. jp-j01-rice-seedling-trays (3x2 = 48x32, Form-Class A)
# ==============================================================================
def draw_seedling_tray_top(cv: Canvas, x0: int, y0: int, w: int, h: int, seed_offset: int) -> None:
    """3/4 rectangular top plane of an emerald naebako rice-seedling tray (vertical micro-sprouts!)."""
    blue = PAL["blue"]
    fol = PAL["foliage"]
    grn = PAL["green"]
    lawn = PAL["lawn"]
    soil = PAL["soil"]

    # Blue plastic tray outer rim
    cv.rect(x0, y0, x0 + w - 1, y0 + h - 1, blue[2])
    cv.hline(x0, x0 + w - 1, y0, blue[1])
    cv.hline(x0, x0 + w - 1, y0 + h - 1, blue[4])
    cv.vline(x0 + w - 1, y0, y0 + h - 1, blue[1])

    # Lush vertical rice shoots (1-2px upright grass tufts, ZERO diagonal stripes!)
    # Pre-Fill lush mid-green carpet
    cv.rect(x0 + 1, y0, x0 + w - 2, y0 + h - 2, fol[4])

    for x in range(x0 + 1, x0 + w - 1):
        col_hash = ((x * 13 + seed_offset * 7) ^ (x * 3)) % 5
        # Upright sprout tips peeking 1px above back tray rim
        if col_hash in (0, 2, 3):
            cv.set(x, y0 - 1, fol[6] if col_hash == 0 else grn[4])
        # Vertical 2px shoot blades inside the seedling mat
        for y in range(y0, y0 + h - 2):
            h2 = ((x * 17) ^ (y * 29) ^ (seed_offset * 11)) % 7
            if h2 == 0:
                col = fol[6]  # sunlit shoot tip
            elif h2 in (1, 2):
                col = grn[4]
            elif h2 in (3, 4):
                col = lawn[4]
            elif h2 == 5:
                col = fol[3]  # deep root shadow pocket
            else:
                col = fol[5]
            cv.set(x, y, col)
        # Dark moist soil root line peeking right behind the front blue rim
        cv.set(x, y0 + h - 2, soil[1] if (x + seed_offset) % 3 == 0 else fol[2])


def gen_rice_seedling_trays() -> None:
    cv = Canvas(48, 32)
    steel = PAL["steel"]
    blue = PAL["blue"]
    fol = PAL["foliage"]
    grn = PAL["green"]
    white = PAL["white"]

    cv.shadow_band(3, 45, 28, 30)

    # Strict Form-Class A rectangular steel staging rack (x=3..44, vertical sides!)
    rx0, rx1 = 3, 44
    cv.hline(rx0, rx1, 4, steel[1])
    cv.vline(rx0, 4, 29, steel[2])
    cv.vline(rx0 + 1, 5, 29, steel[5])
    cv.vline(rx1 - 1, 5, 29, steel[3])
    cv.vline(rx1, 4, 29, steel[0])

    # Dark steel deck under top trays (y=5..14 -> 10px deep 3/4 top plane!)
    cv.rect(rx0 + 2, 5, rx1 - 2, 14, steel[1])

    # 3 emerald rice seedling trays (naebako) side-by-side on top deck
    for idx, tx in enumerate((5, 18, 31)):
        draw_seedling_tray_top(cv, tx, 5, 12, 10, idx + 1)

    # Crisp front steel angle-iron shelf rail (y=15..16) + 1px eave shadow (y=17)
    cv.hline(rx0 + 1, rx1 - 1, 15, steel[6])
    cv.hline(rx0 + 1, rx1 - 1, 16, steel[3])
    cv.hline(rx0 + 2, rx1 - 2, 17, steel[0])

    # Lower shelf interior bay (y=18..25) holding second tier of 3 seedling trays
    cv.rect(rx0 + 2, 18, rx1 - 2, 25, steel[0])
    for idx, tx in enumerate((5, 18, 31)):
        for y in range(18, 23):
            for x in range(tx + 1, tx + 11):
                h2 = ((x * 19) ^ (y * 23) ^ (idx * 7)) % 6
                if y == 18:
                    col = fol[2] if h2 % 2 == 0 else fol[1]
                elif h2 == 0:
                    col = grn[4]
                elif h2 in (1, 2):
                    col = fol[4]
                else:
                    col = fol[3]
                cv.set(x, y, col)
        # Lower blue plastic tray front face (y=23..25)
        cv.rect(tx, 23, tx + 11, 25, blue[2])
        cv.hline(tx, tx + 11, 23, blue[4])
        cv.hline(tx, tx + 11, 25, blue[0])

    # Lower front steel crossbar (y=26..27) + center vertical support post
    cv.hline(rx0 + 1, rx1 - 1, 26, steel[4])
    cv.hline(rx0 + 1, rx1 - 1, 27, steel[1])
    cv.vline(23, 15, 28, steel[4])
    cv.vline(24, 15, 28, steel[1])

    for fx in (rx0, 23, rx1 - 1):
        cv.hline(fx, fx + 1, 29, steel[1])

    # White cultivar label tag clipped to front-left corner
    cv.rect(6, 15, 9, 18, white[6])
    cv.hline(6, 9, 18, white[2])
    cv.set(7, 16, PAL["red"][3])
    cv.set(8, 16, steel[2])

    cv.save("jp-j01-rice-seedling-trays.png")


# ==============================================================================
# 6. jp-j01-mini-tunnel-hoop (3x2 = 48x32, Form-Class A)
# ==============================================================================
def gen_mini_tunnel_hoop() -> None:
    cv = Canvas(48, 32)
    soil = PAL["soil"]
    glass = PAL["glass"]
    cw = PAL["coolwhite"]
    white = PAL["white"]
    fol = PAL["foliage"]
    grn = PAL["green"]
    red = PAL["red"]
    kuro = PAL["kuro"]
    midori = PAL["midori"]

    cv.shadow_band(3, 45, 28, 30)

    # Strict Form-Class A rectangular footprint x=3..44 (strictly vertical left/right walls!)
    x0, x1 = 3, 44

    # Raised dark-soil bed ridge along base (y=20..28)
    for y in range(20, 29):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                col = soil[0]
            elif y == 27:
                col = soil[1] if (x % 3 != 0) else soil[2]
            else:
                col = soil[2] if ((x * 5 + y * 3) % 4 == 0) else soil[1]
            cv.set(x, y, col)

    # Translucent arched tunnel vault top (y=5..16 -> 12px deep 3/4 arched vault!)
    for y in range(5, 17):
        for x in range(x0, x1 + 1):
            # Rounded hoop shoulder at very top corners (y=5..6) while side walls x=3,44 stay vertical y=7..28!
            if y == 5 and x in (x0, x0 + 1, x1 - 1, x1):
                continue
            if y == 6 and x in (x0, x1):
                continue
            if x in (x0, x1):
                cv.set(x, y, cw[1])
                continue
            if y == 5 or (y == 6 and x in (x0 + 1, x1 - 1)):
                cv.set(x, y, cw[2])
                continue

            if y <= 7:
                col = white[6] if (8 <= x <= 38 and y == 6) else cw[5]
            else:
                sheen = ((x + y) % 14 in (0, 1))
                col = white[6] if sheen else (glass[6] if y < 13 else cw[4])
            cv.set(x, y, col)

    # Soft diffused organic spinach rosettes visible under the translucent plastic roof (y=9..13)
    for sx in (8, 13, 18, 23, 28, 33, 38):
        sy = 10 + (sx % 2)
        cv.set(sx, sy, midori[5])
        cv.set(sx - 1, sy + 1, midori[4])
        cv.set(sx, sy + 1, midori[5])
        cv.set(sx + 1, sy + 1, glass[5])
        cv.set(sx, sy + 2, midori[4])

    # Re-apply bright diagonal plastic sheen streaks over the diffused leaves so they sit *behind* the film!
    for y in range(8, 15):
        for x in range(x0 + 2, x1 - 1):
            if (x + y) % 14 == 0:
                cv.set(x, y, white[6])

    # Rolled-up front ventilation plastic bundle along y=16..17 + 1px dark eave shadow
    cv.hline(x0 + 1, x1 - 1, 16, white[6])
    cv.hline(x0 + 1, x1 - 1, 17, cw[3])
    cv.hline(x0 + 2, x1 - 2, 18, kuro[1])

    # Crisp interior rows peeking through open front flap: back spinach (y=19..20) + front strawberries (y=21..25)
    for cx in range(7, 42, 5):
        # Back row spinach
        cv.set(cx, 19, grn[4])
        cv.set(cx - 1, 20, fol[5])
        cv.set(cx, 20, fol[4])
        cv.set(cx + 1, 20, grn[3])
        # Front row strawberry plant with ripe red berries & white blossom
        cv.rect(cx - 1, 22, cx + 2, 24, fol[3])
        cv.set(cx - 1, 22, fol[5])
        cv.set(cx + 1, 22, grn[4])
        cv.set(cx, 24, red[3])
        cv.set(cx, 23, red[4])
        if cx % 2 == 1:
            cv.set(cx + 2, 23, white[6])
        else:
            cv.set(cx + 2, 24, red[2])

    # Translucent plastic end-skirts wrapping left & right corners
    for side_x0, side_x1 in ((x0 + 1, x0 + 3), (x1 - 3, x1 - 1)):
        for y in range(17, 26):
            for x in range(side_x0, side_x1 + 1):
                cv.set(x, y, cw[3] if (x + y) % 2 == 0 else glass[5])

    # 5 arched white PVC/steel tunnel hoops spanning over the vault
    for hx in (4, 14, 24, 33, 43):
        top_start = 7 if hx in (4, 43) else 6
        cv.vline(hx, top_start, 26, cw[5] if hx < 35 else cw[4])
        cv.set(hx, top_start - 1, cw[2])
        # Orange film-clip holding rolled flap at y=16..17
        cv.set(hx, 16, PAL["orange"][3])
        cv.set(hx, 17, PAL["orange"][2])

    # Dark sandbag weights pinning skirt along front bed edge
    for wx in (8, 19, 29, 39):
        cv.rect(wx, 26, wx + 2, 27, kuro[2])
        cv.set(wx, 26, kuro[4])

    cv.save("jp-j01-mini-tunnel-hoop.png")


# ==============================================================================
# 7. jp-j01-greenhouse-vent-fan (2x2 = 32x32, Form-Class A)
# ==============================================================================
def gen_greenhouse_vent_fan() -> None:
    cv = Canvas(32, 32)
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    ora = PAL["orange"]
    yel = PAL["yellow"]
    cw = PAL["coolwhite"]

    cv.shadow_band(2, 30, 28, 30)

    # --- LEFT UNIT: Galvanized Box Exhaust Fan (x=2..17, y=4..28) ---
    fx0, fx1 = 2, 17
    # 6px deep flat 3/4 rectangular top plane (y=4..9)
    cv.rect(fx0, 4, fx1, 9, steel[5])
    cv.hline(fx0, fx1, 4, steel[1])
    cv.vline(fx0, 4, 28, steel[1])
    cv.vline(fx1, 4, 28, steel[0])
    cv.hline(fx0 + 2, fx1 - 2, 6, steel[4])
    cv.rect(5, 5, 8, 7, steel[3])
    cv.set(6, 5, steel[6])
    cv.set(14, 5, steel[3])
    cv.set(14, 8, steel[3])

    # 1px bright front bevel (y=10) + 1px dark under-lip shadow (y=11)
    cv.hline(fx0 + 1, fx1 - 1, 10, steel[6])
    cv.hline(fx0 + 1, fx1 - 1, 11, steel[1])

    # Front cabinet frame (y=12..27) + yellow safety caution decal at top-right corner
    cv.rect(fx0 + 1, 12, fx1 - 1, 27, steel[4])
    cv.vline(fx0 + 1, 12, 27, steel[5])
    cv.vline(fx1 - 1, 12, 27, steel[2])
    cv.hline(fx0 + 1, fx1 - 1, 27, steel[1])
    cv.set(15, 12, yel[4])

    # Interior louvered shutter box (x=4..15, y=13..25) with dark circular fan blades behind
    cv.rect(4, 13, 15, 25, kuro[1])
    cv.ellipse_fill(9.5, 19.0, 5.0, 5.0, kuro[0])
    cv.ellipse_fill(9.5, 19.0, 1.6, 1.6, steel[3])
    for ly in (14, 16, 18, 20, 22, 24):
        for x in range(4, 16):
            over_fan = ((x - 9.5) ** 2 + (ly - 19.0) ** 2) <= 19.0
            cv.set(x, ly, steel[3] if over_fan else steel[5])
            if x in (4, 15):
                cv.set(x, ly, steel[2])

    cv.rect(3, 28, 5, 28, kuro[1])
    cv.rect(14, 28, 16, 28, kuro[1])

    # --- RIGHT UNIT: Red Industrial Kerosene Greenhouse Heater (x=19..29, y=8..28) ---
    hx0, hx1 = 19, 29
    cv.rect(23, 3, 26, 9, steel[4])
    cv.vline(23, 3, 9, steel[6])
    cv.vline(26, 3, 9, steel[1])
    cv.hline(23, 26, 2, steel[2])
    cv.hline(24, 25, 3, kuro[0])
    cv.hline(23, 26, 4, steel[6])

    # 5px flat 3/4 rectangular red heater top plane (y=8..12)
    cv.rect(hx0, 8, hx1, 12, red[3])
    cv.hline(hx0, hx1, 8, red[0])
    cv.vline(hx0, 8, 28, red[0])
    cv.vline(hx1, 8, 28, red[0])
    cv.hline(hx0 + 1, hx1 - 1, 9, red[4])
    cv.rect(23, 8, 26, 10, steel[3])
    cv.set(23, 9, steel[5])

    cv.hline(hx0 + 1, hx1 - 1, 13, red[5])
    cv.hline(hx0 + 1, hx1 - 1, 14, red[1])

    for y in range(15, 25):
        for x in range(hx0 + 1, hx1):
            cv.set(x, y, red[3] if x < 24 else red[2])
    cv.rect(21, 16, 27, 18, kuro[1])
    cv.set(22, 17, ora[4])
    cv.set(23, 17, yel[4])
    cv.set(24, 17, ora[3])
    cv.set(26, 17, cw[4])
    cv.rect(21, 20, 27, 22, cw[4])
    cv.set(22, 21, red[3])
    cv.set(24, 21, PAL["green"][3])
    cv.set(26, 21, kuro[2])

    cv.rect(hx0, 25, hx1, 28, kuro[1])
    cv.hline(hx0 + 1, hx1 - 1, 25, kuro[3])
    cv.set(20, 26, red[3])
    cv.set(18, 24, kuro[1])
    cv.set(18, 25, kuro[2])

    cv.save("jp-j01-greenhouse-vent-fan.png")


# ==============================================================================
# 8. jp-j01-greenhouse-torn (4x3 = 64x48, Form-Class A)
# ==============================================================================
def gen_greenhouse_torn() -> None:
    cv = Canvas(64, 48)
    steel = PAL["steel"]
    brick = PAL["brick"]
    white = PAL["white"]
    cw = PAL["coolwhite"]
    cream = PAL["cream"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    soil = PAL["soil"]
    straw = PAL["straw"]
    kuro = PAL["kuro"]

    # Overgrown dark soil & grounded shadow along 64x48 footprint (x=3..60, y=30..46)
    cv.shadow_band(2, 61, 43, 46)
    for y in range(30, 45):
        for x in range(4, 60):
            h = (x * 5 + y * 7) % 5
            if y == 44:
                col = soil[0]
            elif h == 0:
                col = moss[1]
            elif h in (1, 2):
                col = soil[1]
            else:
                col = soil[2] if y < 38 else soil[1]
            cv.set(x, y, col)

    # Back wall interior steel posts & horizontal girts (shaded dark for clear 3/4 interior depth)
    arch_xs = [3, 14, 25, 38, 49, 60]
    cv.hline(6, 57, 15, steel[1])
    cv.hline(5, 58, 25, kuro[2])
    for ax in arch_xs:
        bx = ax + 2 if ax < 32 else ax - 2
        cv.vline(bx, 13, 33, kuro[2])

    # Mid-ground weeds & dead stalks erupting inside the abandoned greenhouse (y=20..38)
    weed_columns = [
        (8, 24, fol[2]), (11, 21, moss[3]), (14, 26, fol[3]), (18, 23, straw[2]),
        (21, 20, fol[3]), (24, 25, moss[2]), (29, 27, straw[3]), (33, 22, fol[2]),
        (36, 25, moss[3]), (41, 19, fol[3]), (44, 24, straw[2]), (47, 22, moss[2]),
        (51, 23, fol[4]), (54, 20, moss[3]), (57, 26, fol[2]),
    ]
    for wx, wy_top, top_c in weed_columns:
        for y in range(wy_top, 38):
            sway = -1 if (y - wy_top) < 3 and wx % 2 == 0 else (1 if (y - wy_top) < 2 else 0)
            col = top_c if y < wy_top + 4 else (fol[1] if y % 2 == 0 else moss[1])
            cv.set(wx + sway, y, col)
            if y > wy_top + 3 and (y + wx) % 3 == 0:
                cv.set(wx + 1, y, moss[2])

    # Toppled rusty planter pot & rotted wooden crate inside
    cv.rect(42, 36, 47, 40, brick[2])
    cv.hline(42, 47, 36, brick[4])
    cv.vline(42, 36, 40, kuro[0])
    cv.rect(11, 35, 18, 40, PAL["wood"][2])
    cv.hline(11, 18, 35, PAL["wood"][4])
    cv.hline(12, 17, 37, PAL["darkwood"][0])

    # --- 3/4 BARREL-VAULTED STEEL PIPE SKELETON (x=3..60, y=4..43) ---
    # Curved barrel-vault shoulder on top 6px (y=4..10) + strictly vertical walls (y=11..43, x=3 & x=60)!
    def arch_x_at_y(base_ax: int, y: int) -> int:
        if y >= 11:
            return base_ax
        # Smooth arched shoulder curving inward toward ridge crown (y=4) on outer & inner ribs!
        lift = 11 - y  # 1..7
        curve = (lift * lift) // 14  # 0..3 px curve at crest
        if base_ax < 20:
            return base_ax + curve
        if base_ax > 43:
            return base_ax - curve
        if base_ax < 32:
            return base_ax + (curve // 2)
        return base_ax - (curve // 2)

    # Horizontal ridge & purlin pipes across the 15px-deep 3/4 barrel vault (y=4..18)
    cv.hline(6, 57, 4, steel[4])   # top crown ridge pipe
    cv.hline(6, 57, 5, steel[1])
    cv.hline(5, 58, 9, steel[5])   # upper sunlit vault purlin
    cv.hline(4, 59, 13, steel[3])  # mid-front vault purlin
    cv.hline(3, 60, 18, steel[5])  # front eave header pipe
    cv.hline(3, 60, 19, steel[1])

    # 6 curved arch roof ribs (y=4..18) + strictly vertical front posts (y=19..43) with rust patches
    for idx, base_ax in enumerate(arch_xs):
        for y in range(4, 19):
            ax = arch_x_at_y(base_ax, y)
            rust = ((y + idx * 3) % 6 == 0)
            # Top of barrel vault (y=5..13) is sunlit steel[5..6]
            lit_steel = steel[6] if 6 <= y <= 11 else steel[4]
            col = brick[3] if rust else lit_steel
            cv.set(ax, y, col)
            sh_x = ax + 1 if base_ax <= 32 else ax - 1
            cv.set(sh_x, y, brick[1] if rust else steel[1])

        for y in range(19, 44):
            rust = ((y + idx * 2) % 6 in (0, 1))
            col = brick[3] if rust else steel[4]
            cv.set(base_ax, y, col)
            sh_x = base_ax + 1 if base_ax <= 32 else base_ax - 1
            cv.set(sh_x, y, brick[1] if rust else steel[1])

    # Crooked rusted sliding door frame in center front (x=25..38, y=19..43)
    cv.hline(25, 38, 20, steel[3])
    for y in range(21, 43):
        shift = 1 if y > 32 else 0
        cv.set(27 + shift, y, brick[2] if y % 4 == 0 else steel[3])
        cv.set(32 + shift, y, steel[2])
    cv.hline(27, 32, 30, brick[3])
    for y in range(31, 41):
        for x in range(28, 32):
            if not (x == 30 and 34 <= y <= 37):
                cv.set(x + (1 if y > 32 else 0), y, cw[2] if (x + y) % 3 == 0 else cream[3])

    # --- TATTERED FLAPPING WHITE/TRANSLUCENT PLASTIC FILM SHEETS ---
    # Left barrel-vault torn vinyl sheet hugging the curved left arch shoulder!
    for y in range(5, 20):
        left_bound = arch_x_at_y(3, y) + 1
        rip_right = 24 - max(0, (y - 7) // 2) + ((y * 3) % 3 - 1)
        for x in range(left_bound, min(rip_right, 25)):
            # Clean diagonal slash tear exposing rusted rib (ZERO checkerboard!)
            if (11 <= y <= 15) and (abs((x - 11) - (y - 11)) <= 1):
                continue
            mossy = ((x * 3 + y * 5) % 13 == 0) and y > 13
            fold = ((x + y) % 7 == 0)
            if mossy:
                col = moss[3]
            elif x == rip_right - 1:
                col = white[6]
            elif 6 <= y <= 10:
                col = white[6] if not fold else white[5]
            elif y == 5:
                col = cw[3]
            else:
                col = cw[3] if fold else cream[4]
            cv.set(x, y, col)

    # Right barrel-vault tattered vinyl patch hugging the curved right arch shoulder
    for y in range(5, 19):
        right_bound = arch_x_at_y(60, y) - 1
        rip_left = 39 + ((y * 5) % 3) + (2 if y > 12 else 0)
        for x in range(rip_left, right_bound + 1):
            # Clean jagged window rip around x=48..51, y=9..13
            if 9 <= y <= 13 and (48 + (y % 2)) <= x <= 51:
                continue
            mossy = ((x * 7 + y * 3) % 12 == 0) and y > 11
            if mossy:
                col = moss[2]
            elif x == rip_left:
                col = white[6]
            elif 6 <= y <= 10:
                col = white[5] if (x + y) % 5 != 0 else cw[3]
            else:
                col = cw[4] if (x - y) % 5 == 0 else white[3]
            cv.set(x, y, col)

    # Ragged hanging plastic ribbons flapping from front eaves & sides
    ribbons = [
        (5, 19, 32, 0),
        (9, 19, 28, 1),
        (17, 19, 34, 1),
        (21, 19, 26, 0),
        (43, 19, 30, -1),
        (52, 19, 35, 1),
        (57, 19, 29, -1),
    ]
    for rx, y_start, y_end, drift in ribbons:
        for y in range(y_start, y_end + 1):
            t = y - y_start
            dx = (drift * (t // 4)) + (1 if (t % 5 == 3) else 0)
            w_strip = 2 if t < (y_end - y_start - 3) else 1
            for s in range(w_strip):
                col = white[5] if s == 0 else (cw[2] if t % 2 == 0 else cream[2])
                cv.set(rx + dx + s, y, col)

    # Creeping ivy spiralling up ribs x=14 & x=60 + tall foreground weeds & susuki plumes
    for vy in range(22, 43, 2):
        ix = 14 + (1 if (vy // 2) % 2 == 0 else -1)
        cv.set(ix, vy, fol[4])
        cv.set(ix, vy + 1, fol[2])
    for vy in range(25, 43, 2):
        ix = 59 + (1 if (vy // 2) % 2 == 0 else 0)
        cv.set(ix, vy, fol[3])

    fg_clumps = [
        (6, 43, 7), (10, 44, 6), (22, 43, 9), (34, 44, 10),
        (38, 43, 7), (50, 44, 8), (56, 43, 6),
    ]
    for cx, cy, height in fg_clumps:
        for dy in range(height):
            y = cy - dy
            spread = 2 if dy < 3 else 1
            for dx in range(-spread, spread + 1):
                if abs(dx) == spread and dy % 2 == 1:
                    continue
                col = fol[5] if (dy >= height - 2 and dx <= 0) else (
                    fol[4] if dx < 0 else (fol[3] if dy > 2 else fol[1])
                )
                cv.set(cx + dx, y, col)
        if height >= 8:
            for py in range(cy - height - 3, cy - height + 1):
                cv.set(cx + (1 if py % 2 == 0 else 0), py, straw[4] if py < cy - height - 1 else straw[3])

    cv.save("jp-j01-greenhouse-torn.png")


# ==============================================================================
# 9. jp-j01-rice-sacks-pallet (3x2 = 48x32, Form-Class A)
# ==============================================================================
def draw_kraft_sack_front(cv: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    """Plump pillowed 30kg kraft paper rice sack front face with rounded ends & crease seam."""
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Subtle 1px pillowed corner tuck at bottom corners
            if y == y1 and x in (x0, x1):
                col = wood[0]
            elif x == x0 or x == x1:
                col = wood[2]
            elif y == y1:
                col = wood[1]
            elif y == y0:
                col = cedar[5] if x < (x0 + x1) // 2 else cedar[4]
            elif y == y0 + 1:
                col = cedar[4] if x < x0 + (x1 - x0) * 3 // 4 else cedar[3]
            else:
                col = cedar[3] if x < x0 + (x1 - x0) * 2 // 3 else cedar[2]
            cv.set(x, y, col)
    # Crimped red-brown stitched paper end bands
    cv.vline(x0 + 1, y0, y1 - 1, PAL["brick"][3])
    cv.vline(x1 - 1, y0, y1 - 1, PAL["brick"][2])


def draw_kraft_sack_top(cv: Canvas, x0: int, x1: int, y0: int, y1: int) -> None:
    """7px deep 3/4 pillowed kraft paper sack top face with circular Japanese 玄米 stamp."""
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    red = PAL["red"]

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (y == y0 and x in (x0, x1)):
                continue
            if y == y0 or x in (x0, x1):
                col = wood[2]
            elif y == y1:
                col = cream[5]  # 1px crisp sunlit front edge of top sack
            else:
                # Subtle pillowed crown highlight in center-left of sack top
                is_crown = (x0 + 3 <= x <= x1 - 4) and (y0 + 1 <= y <= y1 - 2)
                col = cedar[6] if is_crown else cedar[5]
            cv.set(x, y, col)

    cv.vline(x0 + 1, y0 + 1, y1 - 1, PAL["brick"][3])
    cv.vline(x1 - 1, y0 + 1, y1 - 1, PAL["brick"][2])

    # Iconic dark emblem + red seal stamped on 3/4 top face of 30kg 玄米 sack
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    for dx, dy in ((-2, 0), (2, 0), (-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1)):
        cv.set(cx + dx, cy + dy, wood[1])
    cv.set(cx, cy, wood[0])
    cv.set(cx + 3, cy + 1, red[2])


def gen_rice_sacks_pallet() -> None:
    cv = Canvas(48, 32)
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    dw = PAL["darkwood"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    steel = PAL["steel"]

    cv.shadow_band(2, 46, 28, 30)

    # Timber pallet base (x=3..44, y=23..28, strictly rectangular)
    px0, px1 = 3, 44
    cv.rect(px0, 23, px1, 24, cedar[4])
    cv.hline(px0, px1, 23, wood[1])
    cv.vline(px0, 23, 28, wood[1])
    cv.vline(px1, 23, 28, wood[0])
    cv.hline(px0 + 1, px1 - 1, 25, cedar[5])
    cv.rect(px0 + 1, 26, px1 - 1, 28, wood[3])
    cv.hline(px0, px1, 28, dw[1])
    cv.rect(8, 26, 19, 27, dw[0])
    cv.rect(28, 26, 39, 27, dw[0])

    # 3 tiers of plump 30kg brown kraft paper rice sacks (x=5..42, y=5..23)
    draw_kraft_sack_front(cv, 5, 23, 20, 23)
    draw_kraft_sack_front(cv, 24, 42, 20, 23)

    draw_kraft_sack_front(cv, 5, 23, 16, 19)
    draw_kraft_sack_front(cv, 24, 42, 16, 19)

    draw_kraft_sack_front(cv, 5, 23, 12, 15)
    draw_kraft_sack_front(cv, 24, 42, 12, 15)
    draw_kraft_sack_top(cv, 5, 23, 5, 11)
    draw_kraft_sack_top(cv, 24, 42, 5, 11)

    # Folded vivid blue poly tarp edge (ブルーシート) over right side (7px deep 3/4 top + front skirt)
    for y in range(5, 12):
        for x in range(29, 44):
            if y == 5 or x == 43:
                col = navy[1]
            elif x == 29 or y == 11:
                col = blue[5]
            else:
                col = blue[4] if (x + y) % 3 != 0 else blue[3]
            cv.set(x, y, col)
    for y in range(6, 11):
        cv.set(30, y, blue[5])
        cv.set(31, y, blue[2])

    for y in range(12, 19):
        fold_in = 1 if y > 16 else 0
        x_start = 30 + fold_in
        cv.set(x_start - 1, y, wood[1])
        for x in range(x_start, 44):
            if x == 43 or y == 18:
                col = navy[1]
            elif x == x_start:
                col = blue[4]
            elif y == 12:
                col = navy[2]
            else:
                col = blue[3] if (x % 3 != 0) else blue[2]
            cv.set(x, y, col)

    cv.set(41, 17, steel[6])
    cv.vline(41, 18, 24, wood[0])

    cv.save("jp-j01-rice-sacks-pallet.png")


# ==============================================================================
# 10. jp-j01-paddy-work-tent (3x2 = 48x32, Form-Class A)
# ==============================================================================
def gen_paddy_work_tent() -> None:
    cv = Canvas(48, 32)
    blue = PAL["blue"]
    navy = PAL["navy"]
    white = PAL["white"]
    cw = PAL["coolwhite"]
    steel = PAL["steel"]
    straw = PAL["straw"]
    yel = PAL["yellow"]
    red = PAL["red"]
    moss = PAL["moss"]
    kuro = PAL["kuro"]

    # Ground shadow & woven green rush rest mat (ござ) under canopy
    cv.shadow_band(3, 45, 27, 30)
    for y in range(21, 29):
        for x in range(6, 42):
            if y in (21, 28) or x in (6, 41):
                col = moss[1] if y == 28 else blue[2]
            else:
                col = moss[4] if ((x + y) % 2 == 0 and y > 23) else moss[3]
            cv.set(x, y, col)

    # Back telescopic tent legs (x=6, x=41, y=14..24, shaded for 3/4 depth)
    cv.vline(6, 14, 24, steel[2])
    cv.vline(41, 14, 24, steel[2])

    # --- POP-UP BLUE CANOPY ROOF (x=3..44, y=3..14, Form-Class A!) ---
    # Clean rectangular 9px deep 3/4 canopy roof plane (y=3..11, strictly vertical left/right x=3..44!)
    rx0, rx1 = 3, 44
    apex_x, apex_y = 24, 4
    for y in range(3, 12):
        for x in range(rx0, rx1 + 1):
            if y == 3 or x in (rx0, rx1):
                cv.set(x, y, navy[1])
                continue
            dx = x - apex_x
            dy = max(y - apex_y, 1)
            on_seam = (abs(abs(dx) - dy * 2) == 0)
            if on_seam:
                col = blue[2] if dx > 0 else blue[5]
            elif dx < -dy * 2:
                col = blue[5] if y < 9 else blue[4]
            elif dx > dy * 2:
                col = blue[2] if (x + y) % 4 == 0 else blue[3]
            else:
                col = blue[4] if x < 28 else blue[3]
            cv.set(x, y, col)

    # Center tent finial peak & white corner reinforcement patches
    cv.rect(23, 3, 24, 4, white[6])
    cv.set(23, 2, navy[1])
    cv.set(24, 2, navy[1])
    cv.rect(rx0 + 1, 10, rx0 + 2, 11, white[5])
    cv.rect(rx1 - 2, 10, rx1 - 1, 11, white[4])

    # Crisp white piping along front roof eave (y=11)
    cv.hline(rx0 + 1, rx1 - 1, 11, white[6])

    # 3px vertical front valance skirt (y=12..14) + 1px dark under-canopy shadow (y=15)
    for x in range(rx0, rx1 + 1):
        if x in (rx0, rx1):
            cv.vline(x, 12, 14, navy[0])
        else:
            cv.set(x, 12, blue[3] if x < 26 else blue[2])
            cv.set(x, 13, blue[2] if x < 26 else blue[1])
            cv.set(x, 14, cw[4] if (x % 6 in (1, 2, 3, 4)) else navy[1])
    cv.hline(rx0 + 2, rx1 - 2, 15, navy[0])

    # --- SHELTERED BREAK-TIME ITEMS UNDER THE CANOPY ---
    # 1) Red cylindrical insulated water jug on folding stand (left: x=9..14, y=15..27)
    cv.vline(9, 24, 27, steel[2])
    cv.vline(14, 24, 27, steel[1])
    cv.rect(9, 17, 14, 24, red[3])
    cv.vline(9, 17, 24, red[4])
    cv.vline(10, 17, 24, red[5])
    cv.vline(14, 17, 24, red[1])
    cv.hline(9, 14, 24, red[1])
    cv.hline(10, 13, 15, white[6])
    cv.hline(9, 14, 16, white[5])
    cv.hline(9, 14, 17, cw[2])
    cv.set(12, 23, steel[6])
    cv.set(12, 24, white[6])
    cv.rect(16, 24, 17, 26, white[5])

    # 2) Two woven straw hats (麦わら帽子) + folded sweat towels on center mat
    cv.hline(19, 25, 24, straw[4])
    cv.hline(20, 24, 25, yel[4])
    cv.hline(20, 24, 23, red[2])
    cv.hline(21, 23, 22, yel[4])
    cv.set(21, 21, yel[5])
    cv.set(22, 21, straw[4])

    cv.hline(24, 29, 21, straw[3])
    cv.hline(25, 28, 20, navy[2])
    cv.hline(25, 28, 19, straw[4])

    cv.rect(25, 24, 29, 25, white[6])
    cv.hline(25, 29, 25, cw[3])
    cv.rect(25, 26, 29, 27, blue[4])
    cv.hline(25, 29, 27, blue[2])

    # 3) Hard blue-and-white cooler box on right (x=31..40, y=17..26, Form-Class A mini-box)
    cv.rect(31, 17, 40, 20, white[5])
    cv.hline(31, 40, 17, cw[1])
    cv.hline(32, 39, 18, white[6])
    cv.hline(32, 39, 20, white[6])
    cv.hline(34, 37, 19, cw[2])
    cv.rect(31, 21, 40, 26, blue[3])
    cv.vline(31, 17, 26, navy[1])
    cv.vline(40, 17, 26, navy[0])
    cv.hline(31, 40, 26, navy[1])
    cv.hline(32, 39, 21, navy[2])
    cv.rect(35, 22, 36, 23, white[6])

    # Front telescopic steel corner legs (x=4, x=43, y=15..29) + blue sandbag weights
    for lx in (4, 43):
        cv.vline(lx, 15, 29, steel[5])
        cv.vline(lx + (1 if lx == 4 else -1), 15, 29, steel[2])
        cv.rect(lx - 1, 27, lx + 1, 29, kuro[2])
        cv.set(lx, 27, blue[3])

    cv.save("jp-j01-paddy-work-tent.png")


# ==============================================================================
# 4x Labeled QA Contact Sheet (preview_4x.png)
# ==============================================================================
ITEMS = [
    ("jp-j01-hazakake-gold", "4x2 (64x32) Class C"),
    ("jp-j01-hazakake-empty", "4x2 (64x32) Class C"),
    ("jp-j01-wara-nio-stack", "2x2 (32x32) Class C"),
    ("jp-j01-hay-rolls-white", "3x2 (48x32) Class A"),
    ("jp-j01-rice-seedling-trays", "3x2 (48x32) Class A"),
    ("jp-j01-mini-tunnel-hoop", "3x2 (48x32) Class A"),
    ("jp-j01-greenhouse-vent-fan", "2x2 (32x32) Class A"),
    ("jp-j01-greenhouse-torn", "4x3 (64x48) Class A"),
    ("jp-j01-rice-sacks-pallet", "3x2 (48x32) Class A"),
    ("jp-j01-paddy-work-tent", "3x2 (48x32) Class A"),
]


def build_preview_4x() -> None:
    cols = 2
    rows = 5
    cell_w = 340
    cell_h = 248
    pad = 16
    header_h = 42
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J01 Inaka Farm - Batch j01_b05 (4x Nearest-Neighbor QA Sheet | fable-city.json)",
        fill=(240, 238, 230, 255),
        font=font,
    )

    for idx, (stem, meta) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 12
        cy1 = cy0 + cell_h - 12

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(48, 52, 64, 255), outline=(86, 92, 110, 255))
        draw.text((cx0 + 10, cy0 + 8), f"{idx + 1}. {stem}", fill=(250, 244, 216, 255), font=font)
        draw.text((cx0 + 10, cy0 + 22), meta, fill=(176, 186, 204, 255), font=font)

        piece = Image.open(PIECES_DIR / f"{stem}.png").convert("RGBA")
        up = piece.resize((piece.width * 4, piece.height * 4), Image.Resampling.NEAREST)

        px0 = cx0 + (cell_w - 12 - up.width) // 2
        py0 = cy0 + 42 + (cell_h - 58 - up.height) // 2
        for gy in range(0, up.height, 8):
            for gx in range(0, up.width, 8):
                chk = (64, 68, 82, 255) if ((gx // 8 + gy // 8) % 2 == 0) else (56, 60, 74, 255)
                draw.rectangle(
                    [px0 + gx, py0 + gy, px0 + min(gx + 7, up.width - 1), py0 + min(gy + 7, up.height - 1)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (px0, py0))

        for tx in range(0, up.width + 1, 64):
            draw.line([(px0 + tx, py0), (px0 + tx, py0 + up.height)], fill=(120, 190, 140, 90))
        for ty in range(0, up.height + 1, 64):
            draw.line([(px0, py0 + ty), (px0 + up.width, py0 + ty)], fill=(120, 190, 140, 90))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_hazakake_gold()
    gen_hazakake_empty()
    gen_wara_nio_stack()
    gen_hay_rolls_white()
    gen_rice_seedling_trays()
    gen_mini_tunnel_hoop()
    gen_greenhouse_vent_fan()
    gen_greenhouse_torn()
    gen_rice_sacks_pallet()
    gen_paddy_work_tent()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and 4x sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
