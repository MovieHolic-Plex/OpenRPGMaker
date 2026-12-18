#!/usr/bin/env python3
"""
J05_B10 — Japanese Coastal & Kamakura Port Objects (j05_coast_kamakura_port)
Final Batch j05_b10: 해변·어항 스토리텔링 마이크로 소품 10종

Pure 1-Pass Carbon Medium (object-gen-v2) generator.
Strict rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv = 0)
- Binary alpha only: 0 or 255 (av = 0)
- Pure black #000000 = 0px
- Zero baked-in people
- True 3/4 top-down orthographic perspective per Form-Class C micro-vignettes
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[x, y] = TRANSPARENT
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb != (0, 0, 0) and rgb in ALLOWED_RGB, f"Invalid color {col}"
                self.px[x, y] = (col[0], col[1], col[2], 255)

    def set_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.set(x, y, col)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if rx > 0 and ry > 0:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        self.set(x, y, col)

    def shadow_oval(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if rx > 0 and ry > 0:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        self.set_if_empty(x, y, col)


# ---------------------------------------------------------------------------
# 1. jp-j05-sandcastle-bucket (32x16, 2x1, Class C)
# Charming summer beach detail: cute sculpted sandcastle tower beside a
# bright-yellow plastic pail, red shovel, and starfish
# ---------------------------------------------------------------------------
def gen_sandcastle_bucket() -> Image.Image:
    c = Canvas(32, 16)
    cr = R["cream"]
    so = R["soil"]
    yl = R["yellow"]
    rd = R["red"]
    og = R["orange"]
    cw = R["coolwhite"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground contact shadows
    c.shadow_oval(9.5, 13.5, 7.8, 1.8, so[1])
    c.shadow_oval(23.0, 13.3, 4.2, 1.6, so[1])
    c.shadow_oval(28.0, 13.0, 2.5, 1.4, so[1])

    # Sculpted wet sand mound base under castle (x=2..16, y=10..13)
    c.ellipse(9.2, 12.0, 7.2, 2.2, cr[3])
    c.ellipse(8.8, 11.6, 6.4, 1.8, cr[4])
    c.hline(3, 15, 13, cr[2])
    c.hline(5, 14, 14, so[2])
    c.set(2, 12, so[2])
    c.set(16, 12, so[2])

    # Left side sand turret (x=3..6, y=6..12)
    c.rect(3, 7, 6, 11, cr[3])
    c.vline(3, 7, 11, so[2])
    c.vline(4, 7, 11, cr[5])
    c.vline(5, 7, 11, cr[4])
    c.vline(6, 7, 11, cr[2])
    # Turret 3/4 oval top + tiny battlement
    c.hline(3, 6, 6, cr[5])
    c.set(4, 6, cr[6])
    c.set(3, 5, cr[5])
    c.set(5, 5, cr[4])

    # Right side sand turret (x=12..15, y=7..12)
    c.rect(12, 8, 15, 11, cr[2])
    c.vline(12, 8, 11, cr[4])
    c.vline(13, 8, 11, cr[3])
    c.vline(14, 8, 11, cr[2])
    c.vline(15, 8, 11, so[2])
    c.hline(12, 15, 7, cr[4])
    c.set(13, 7, cr[5])
    c.set(13, 6, cr[4])
    c.set(15, 6, cr[3])

    # Central tall sandcastle keep tower (x=6..12, y=2..12)
    c.rect(6, 4, 12, 12, cr[3])
    c.vline(6, 4, 11, so[3])
    c.vline(7, 4, 11, cr[5])
    c.vline(8, 4, 11, cr[5])
    c.vline(9, 4, 11, cr[4])
    c.vline(10, 4, 11, cr[3])
    c.vline(11, 4, 11, cr[2])
    c.vline(12, 4, 11, so[2])

    # Keep 3/4 top rim & 3 cute crenellations (y=2..4)
    c.hline(6, 12, 3, cr[5])
    c.hline(7, 11, 4, cr[3])  # lip shadow under crown
    # Three battlements at x=6..7, x=9, x=11..12
    c.rect(6, 2, 7, 3, cr[6])
    c.set(9, 2, cr[6])
    c.set(9, 3, cr[5])
    c.rect(11, 2, 12, 3, cr[4])
    c.set(11, 2, cr[5])
    # Top outline softness
    c.set(5, 6, so[3])
    c.set(6, 1, TRANSPARENT)

    # Tiny upper turret window + front arched sandcastle doorway
    c.set(9, 5, so[1])
    c.set(9, 6, so[2])
    # Arched gate (x=8..10, y=9..12)
    c.hline(8, 10, 9, so[2])
    c.set(9, 9, so[0])
    c.rect(8, 10, 10, 12, so[1])
    c.vline(9, 10, 12, so[0])
    c.set(7, 10, cr[5])  # sunlit arch pillar

    # Cute 5-point coral-orange starfish resting at front-right of sandcastle (x=13..17, y=10..14)
    c.set(15, 12, og[4])
    c.set(15, 11, og[5])
    c.set(15, 10, rd[4])  # top arm
    c.set(13, 11, rd[4])  # upper-left arm
    c.set(14, 12, og[4])
    c.set(17, 11, rd[3])  # upper-right arm
    c.set(16, 12, rd[3])
    c.set(14, 13, rd[4])  # lower-left arm
    c.set(13, 14, rd[2])
    c.set(16, 13, rd[3])  # lower-right arm
    c.set(17, 14, rd[1])
    c.set(15, 13, rd[2])

    # Red plastic shovel tucked into sand behind/right of bucket (x=26..30, y=2..13)
    # Small sand pat around shovel scoop
    c.hline(26, 30, 12, cr[4])
    c.hline(26, 30, 13, cr[2])
    # Red scoop blade (x=26..30, y=9..12)
    c.rect(27, 9, 30, 11, rd[3])
    c.vline(26, 9, 11, rd[1])
    c.vline(27, 9, 11, rd[4])
    c.set(28, 10, rd[5])
    c.vline(30, 9, 11, rd[0])
    c.hline(27, 29, 12, rd[1])
    # Shovel shaft (x=28, y=5..8)
    c.vline(28, 5, 8, rd[4])
    c.vline(29, 5, 8, rd[1])
    # Shovel D-grip handle (x=27..30, y=2..4)
    c.hline(27, 30, 2, rd[4])
    c.set(27, 2, rd[5])
    c.set(27, 3, rd[4])
    c.set(30, 3, rd[1])
    c.hline(27, 30, 4, rd[2])

    # Bright-yellow plastic beach pail in 3/4 view (x=19..26, y=4..13)
    # Tapered cylindrical pail body (y=7..13)
    for y in range(7, 14):
        x_l = 19 if y < 10 else 20
        x_r = 26 if y < 11 else 25
        for x in range(x_l, x_r + 1):
            if x == x_l:
                col = yl[1]
            elif x == x_l + 1:
                col = yl[5]
            elif x <= 22:
                col = yl[4]
            elif x <= 24:
                col = yl[3]
            elif x == x_r:
                col = yl[0]
            else:
                col = yl[2]
            c.set(x, y, col)
    # Bottom curved rim of pail
    c.hline(20, 25, 13, yl[0])
    c.hline(21, 24, 12, yl[3])
    c.set(21, 12, yl[4])
    # Moulded plastic ridge band at y=9
    c.hline(20, 25, 8, yl[5])
    c.set(25, 8, yl[3])

    # 3/4 elliptical open bucket mouth (x=19..26, y=4..7)
    c.hline(20, 25, 4, yl[4])
    c.hline(19, 26, 5, yl[5])
    c.hline(19, 26, 6, yl[5])
    c.hline(20, 25, 7, yl[4])
    c.set(19, 5, yl[2])
    c.set(26, 5, yl[1])
    c.set(26, 6, yl[0])
    # Bucket dark hollow + sand heaped inside mouth (x=20..25, y=5..6)
    c.hline(20, 25, 5, yl[1])
    c.hline(21, 24, 6, cr[5])
    c.set(22, 5, cr[6])
    c.set(23, 5, cr[4])
    c.set(25, 6, cr[3])

    # Curved white plastic bail handle resting down front-left (x=18..23, y=6..10)
    c.set(19, 6, cw[4])
    c.set(18, 7, wh[6])
    c.set(18, 8, wh[5])
    c.set(19, 9, wh[6])
    c.hline(20, 22, 10, wh[5])
    c.set(23, 9, cw[3])

    return c.img


# ---------------------------------------------------------------------------
# 2. jp-j05-beach-ball-sandals (32x16, 2x1, Class C)
# Playful seaside vignette: colorful striped beach ball resting beside
# turquoise flip-flops and a folded striped beach towel
# ---------------------------------------------------------------------------
def gen_beach_ball_sandals() -> Image.Image:
    c = Canvas(32, 16)
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    asph = R["asphalt"]

    # Ground contact shadows
    c.shadow_oval(7.5, 13.2, 4.8, 1.6, asph[1])
    c.rect(12, 11, 25, 11, asph[1])
    c.shadow_oval(21.5, 13.8, 2.8, 1.2, asph[1])
    c.shadow_oval(27.5, 12.8, 2.8, 1.2, asph[1])

    # 1) Folded striped beach towel in back-middle 3/4 perspective (x=11..25, y=3..10)
    # Top 3/4 rectangular towel surface (x=12..24, y=3..8)
    for y in range(3, 9):
        for x in range(12, 25):
            # Crisp summer stripes along x
            stripe = ((x - 12) // 2) % 2
            if stripe == 0:
                col = bl[4] if y < 7 else bl[3]
                if y == 3:
                    col = bl[5]
            else:
                col = wh[6] if y < 6 else wh[5]
            c.set(x, y, col)
    # Soft fabric borders on top face
    c.hline(12, 24, 3, bl[2])
    for x in range(12, 25):
        if (((x - 12) // 2) % 2) == 1:
            c.set(x, 3, cw[3])
    c.vline(24, 4, 8, bl[1])

    # Thick U-folded towel front thickness (y=9..10) showing two stacked cloth layers
    for x in range(12, 25):
        stripe = ((x - 12) // 2) % 2
        c.set(x, 9, bl[2] if stripe == 0 else cw[3])
        c.set(x, 10, nv[1] if stripe == 0 else cw[1])
    # Left U-fold rounded end (x=11..12, y=8..10)
    c.set(11, 8, bl[3])
    c.set(11, 9, nv[2])
    c.set(11, 10, nv[0])
    # Subtle horizontal crease line in folded front
    for x in range(14, 23, 2):
        c.set(x, 9, nv[1])

    # 2) Colorful striped beach ball on the left (cx=7.0, cy=8.0, r=5.2 -> x=2..12, y=3..13)
    cx, cy, rad = 7.0, 8.0, 5.2
    gr = R["green"]
    # Polar white patch offset upper-center for 3/4 view: (7.0, 5.5)
    px0, py0 = 7.0, 5.5
    for y in range(2, 14):
        for x in range(1, 14):
            dist = math.hypot(x - cx, y - cy)
            if dist <= rad:
                light = ((cx - x) * 0.6 + (cy - y) * 0.8) / rad
                pdist = math.hypot(x - px0, y - py0)
                ang = math.atan2(y - py0, x - px0)  # -pi..pi
                is_rim = dist > rad - 0.95

                if pdist <= 1.25:
                    col = wh[6] if light >= -0.2 else cw[3]
                else:
                    # 6 vibrant summer panels: Red, White, Blue, Yellow, White, Emerald-Green
                    sector = int((((ang + math.pi + 0.35) / (2 * math.pi)) * 6)) % 6
                    if sector == 0:  # upper-left: Crimson Red
                        if is_rim:
                            col = rd[0]
                        elif light > 0.2:
                            col = rd[5]
                        elif light > -0.25:
                            col = rd[4]
                        else:
                            col = rd[2]
                    elif sector == 1:  # top-center: Crisp White
                        if is_rim:
                            col = cw[1]
                        elif light > 0.1:
                            col = wh[6]
                        else:
                            col = wh[4]
                    elif sector == 2:  # upper-right: Ocean Blue
                        if is_rim:
                            col = nv[0]
                        elif light > 0.15:
                            col = bl[5]
                        elif light > -0.3:
                            col = bl[4]
                        else:
                            col = bl[2]
                    elif sector == 3:  # lower-right: Crisp White
                        if is_rim:
                            col = cw[0]
                        elif light > -0.05:
                            col = wh[5]
                        else:
                            col = cw[2]
                    elif sector == 4:  # front-bottom: Sunny Yellow
                        if is_rim:
                            col = yl[0]
                        elif light > 0.1:
                            col = yl[5]
                        elif light > -0.35:
                            col = yl[4]
                        else:
                            col = yl[2]
                    else:  # lower-left: Summer Green
                        if is_rim:
                            col = gr[0]
                        elif light > 0.15:
                            col = gr[5]
                        elif light > -0.25:
                            col = gr[4]
                        else:
                            col = gr[2]
                c.set(x, y, col)

    # Crisp specular highlight dot on upper-left of beach ball
    c.set(5, 5, wh[6])
    c.set(4, 6, wh[6])

    # 3) Pair of turquoise flip-flops in front-right (x=19..30, y=7..14)
    def draw_sandal(sx: int, sy: int) -> None:
        # 5x6 oval turquoise EVA foam footbed in 3/4 perspective
        # Top surface (sx..sx+3, sy..sy+4)
        c.hline(sx + 1, sx + 3, sy, tl[4])
        c.hline(sx, sx + 4, sy + 1, tl[5])
        c.hline(sx, sx + 4, sy + 2, tl[4])
        c.hline(sx + 1, sx + 4, sy + 3, tl[4])
        c.hline(sx + 1, sx + 3, sy + 4, tl[3])
        # 1px thick lower sole rim
        c.set(sx, sy + 3, tl[1])
        c.hline(sx + 1, sx + 3, sy + 5, tl[1])
        c.set(sx + 4, sy + 4, tl[0])
        c.set(sx + 4, sy + 2, tl[2])
        # Crisp white Y-shaped thong strap
        c.set(sx + 2, sy + 1, yl[4])  # cute yellow toe plug
        c.set(sx + 1, sy + 2, wh[6])
        c.set(sx + 3, sy + 2, wh[6])
        c.set(sx, sy + 2, cw[3])
        c.set(sx + 4, sy + 3, cw[3])

    # Left sandal (slightly lower/closer) and right sandal (slightly higher)
    draw_sandal(19, 9)
    draw_sandal(25, 8)

    return c.img


# ---------------------------------------------------------------------------
# 3. jp-j05-watermelon-split (32x16, 2x1, Class C)
# Quintessential Japanese summer beach game vignette: plump green-striped
# watermelon resting on a blue mat beside a wooden striking stick
# ---------------------------------------------------------------------------
def gen_watermelon_split() -> Image.Image:
    c = Canvas(32, 16)
    bl = R["blue"]
    nv = R["navy"]
    cw = R["coolwhite"]
    wh = R["white"]
    gr = R["green"]
    fo = R["foliage"]
    cd = R["cedar"]
    wd = R["wood"]
    rd = R["red"]
    asph = R["asphalt"]

    # 1) Blue vinyl leisure mat in 3/4 perspective (x=2..24, y=6..14)
    # Mat contact edge / thickness at bottom & right
    c.hline(3, 24, 14, nv[0])
    c.vline(24, 7, 14, nv[0])

    # Slightly skewed/folded 3/4 leisure sheet surface
    for y in range(6, 14):
        x0 = 3 if y < 10 else 2
        x1 = 23
        for x in range(x0, x1 + 1):
            if y == 6 or x == x0:
                col = bl[4]
            elif y == 13 or x == x1:
                col = bl[1]
            else:
                col = bl[3] if ((x // 2 + y) % 2 == 0) else bl[2]
            c.set(x, y, col)
    # Subtle fold crease highlight & silver corner grommets on blue tarp
    c.hline(5, 9, 8, bl[4])
    c.set(4, 7, cw[5])
    c.set(22, 7, cw[4])
    c.set(3, 12, cw[5])
    c.set(22, 12, cw[3])

    # Dark oval cast shadow of watermelon onto the blue mat (x=10..19, y=9..12)
    for y in range(9, 13):
        for x in range(10, 20):
            if ((x - 14.8) / 4.8) ** 2 + ((y - 10.6) / 1.9) ** 2 <= 1.0:
                c.set(x, y, nv[1] if y < 12 else nv[0])

    # 2) Plump green-striped Japanese watermelon (suika) (cx=13.0, cy=6.5, rx=5.0, ry=4.6)
    cx, cy, rx, ry = 13.0, 6.6, 5.0, 4.6
    for y in range(2, 12):
        for x in range(8, 19):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                light = (-nx * 0.65 - ny * 0.75)
                is_rim = dist > 0.83

                # Classic jagged vertical-meridian dark suika stripes
                # 3 distinct wavy meridian stripes curving toward top pole (13, 3)
                meridian = (x - 13.0) / max(0.55, math.sqrt(max(0.1, 1.0 - ny * ny * 0.65)))
                jag = 0.35 if (y % 2 == 0) else -0.35
                m_val = meridian + jag
                is_stripe = (
                    abs(m_val + 3.0) < 0.75
                    or abs(m_val - 0.0) < 0.72
                    or abs(m_val - 3.0) < 0.75
                )

                if is_rim:
                    col = fo[0] if light < 0.1 else gr[1]
                elif is_stripe:
                    col = fo[1] if light > 0.2 else fo[0]
                else:
                    if light > 0.42:
                        col = gr[5]
                    elif light > 0.05:
                        col = gr[4]
                    elif light > -0.35:
                        col = gr[3]
                    else:
                        col = gr[2]
                c.set(x, y, col)

    # Glossy upper-left sun glint on watermelon rind
    c.set(10, 4, wh[6])
    c.set(11, 4, gr[5])
    c.set(10, 5, gr[5])
    # Cute curly brown watermelon stem on top crown (x=13..14, y=1..2)
    c.set(13, 2, wd[2])
    c.set(13, 1, cd[4])
    c.set(14, 1, wd[3])

    # 3) Wooden suikawari striking stick (bokuto/bat) resting diagonally at right (x=19..30, y=4..14)
    # Contact shadow first (from (20,14) to (30,6))
    for step in range(11):
        sx = 20 + step
        sy = 14 - int(step * 0.8)
        if sx <= 23 and 6 <= sy <= 13:
            c.set(sx, sy, nv[0])
        else:
            c.set_if_empty(sx, sy, asph[1])
            c.set_if_empty(sx + 1, sy, asph[1])

    # Draw 2.5px thick wooden stick from handle (20,13) up-right to tip (29,4)
    for step in range(10):
        bx = 20 + step
        by = 13 - step
        if step <= 2:
            # White & red cloth grip wrap at handle base
            grip_hi = wh[6] if step != 1 else rd[4]
            grip_lo = cw[3] if step != 1 else rd[2]
            c.set(bx, by - 1, grip_hi)
            c.set(bx, by, grip_hi)
            c.set(bx + 1, by, grip_lo)
        else:
            # Smooth rounded cedar striking stick
            c.set(bx, by - 1, cd[6])
            c.set(bx, by, cd[4])
            c.set(bx + 1, by, wd[2])
    # Stick butt cap & rounded tip outline
    c.set(19, 13, wd[1])
    c.set(20, 14, wd[0])
    c.set(30, 4, cd[5])
    c.set(30, 5, wd[1])

    return c.img


# ---------------------------------------------------------------------------
# 4. jp-j05-glass-bottle-msg (32x16, 2x1, Class C)
# Romantic shoreline micro-prop: corked pale-green glass bottle holding a
# rolled paper letter nestled among pink shells and sea-glass
# ---------------------------------------------------------------------------
def gen_glass_bottle_msg() -> Image.Image:
    c = Canvas(32, 16)
    tl = R["teal"]
    gl = R["glass"]
    md = R["midori"]
    cr = R["cream"]
    kn = R["kinari"]
    pk = R["pink"]
    rd = R["red"]
    bl = R["blue"]
    cd = R["cedar"]
    wd = R["wood"]
    so = R["soil"]
    wh = R["white"]

    # Soft damp shoreline sand nest & contact shadows (organic silhouette, no slab)
    c.shadow_oval(14.5, 12.2, 11.5, 2.5, so[1])
    c.ellipse(14.0, 11.5, 10.5, 2.1, cr[2])
    c.ellipse(13.5, 11.2, 8.8, 1.6, cr[3])

    # 1) Corked pale-green glass bottle resting slightly angled (x=7..23, y=4..11)
    # Bottle body (x=7..17, y=4..11), shoulder (x=18..19, y=5..10), neck & lip (x=20..21, y=6..9)
    # Outer dark sea-glass contour
    c.hline(8, 17, 4, md[1])
    c.hline(8, 17, 11, tl[0])
    c.vline(7, 5, 10, md[1])
    # Fill pale-green glass cylinder
    for y in range(5, 11):
        for x in range(8, 18):
            if y == 5:
                col = md[6]
            elif y == 6:
                col = tl[4]
            elif y == 10:
                col = tl[2]
            else:
                col = md[5]
            c.set(x, y, col)
    # Glass base thickness on left (x=8, y=5..10)
    c.vline(8, 5, 10, tl[3])
    c.set(8, 5, gl[6])

    # Rolled paper letter scroll visible INSIDE the bottle (x=10..16, y=7..9)
    c.hline(10, 16, 7, cr[6])
    c.hline(10, 16, 8, cr[5])
    c.hline(10, 16, 9, cr[3])
    # Scroll spiral end cap on left (x=10, y=7..9)
    c.set(10, 8, so[2])
    # Tiny crimson ribbon / wax seal tied around middle of scroll (x=13, y=7..9)
    c.set(13, 7, rd[4])
    c.set(13, 8, rd[3])
    c.set(13, 9, rd[1])

    # Crisp glass specular shine streak over the top of the bottle (overlying scroll slightly)
    c.hline(9, 16, 5, wh[6])
    c.set(17, 5, gl[6])
    c.set(11, 6, gl[6])
    c.set(15, 6, gl[6])

    # Tapered bottle shoulder (x=18..19, y=5..10)
    c.set(18, 5, md[1])
    c.set(18, 6, gl[6])
    c.set(18, 7, md[5])
    c.set(18, 8, tl[3])
    c.set(18, 9, tl[2])
    c.set(18, 10, tl[0])

    c.set(19, 6, md[1])
    c.set(19, 7, gl[6])
    c.set(19, 8, tl[3])
    c.set(19, 9, tl[0])

    # Narrow bottle neck & thick glass lip ring (x=20..21, y=6..9)
    c.set(20, 6, md[2])
    c.set(20, 7, md[6])
    c.set(20, 8, tl[3])
    c.set(20, 9, tl[0])

    c.set(21, 5, md[2])
    c.set(21, 6, wh[6])  # bright glass lip highlight
    c.set(21, 7, md[5])
    c.set(21, 8, tl[3])
    c.set(21, 9, tl[0])

    # Warm tan cork stopper plugging bottle mouth (x=22..23, y=6..8)
    c.rect(22, 6, 23, 8, cd[4])
    c.set(22, 6, cd[6])
    c.set(23, 6, cd[5])
    c.set(23, 8, wd[2])
    c.set(24, 7, wd[1])

    # 2) Pink scallop shell on left (x=2..7, y=9..13)
    c.hline(3, 6, 9, pk[4])
    c.hline(2, 7, 10, pk[5])
    c.hline(2, 7, 11, pk[3])
    c.hline(3, 6, 12, pk[2])
    c.hline(3, 6, 13, pk[0])
    # Scallop fan ribs
    c.set(3, 10, pk[3])
    c.set(5, 10, pk[3])
    c.set(4, 11, pk[5])
    c.set(6, 11, pk[4])

    # 3) Tiny cream spiral shell in front-left (x=9..12, y=12..14)
    c.hline(9, 12, 12, kn[5])
    c.hline(9, 11, 13, kn[3])
    c.set(10, 12, wh[6])
    c.set(12, 13, so[2])
    c.hline(9, 11, 14, so[1])

    # 4) Luminous frosted turquoise sea-glass shard in front-right (x=18..21, y=11..13)
    c.hline(19, 21, 11, gl[6])
    c.hline(18, 21, 12, tl[4])
    c.set(19, 11, wh[6])
    c.hline(18, 20, 13, tl[1])

    # 5) Coral-pink clam shell + blue sea-glass gem on right (x=23..29, y=8..13)
    # Cobalt blue sea-glass pebble (x=26..29, y=8..10)
    c.hline(27, 28, 8, bl[5])
    c.hline(26, 29, 9, bl[4])
    c.set(27, 8, wh[6])
    c.hline(26, 28, 10, bl[1])

    # Pink shell (x=23..27, y=10..13)
    c.hline(24, 26, 10, pk[5])
    c.hline(23, 27, 11, pk[4])
    c.set(25, 11, pk[5])
    c.hline(23, 27, 12, pk[2])
    c.hline(24, 26, 13, pk[0])

    return c.img


# ---------------------------------------------------------------------------
# 5. jp-j05-hermit-crabs-sh (32x16, 2x1, Class C)
# Lively shoreline micro-detail: two tiny orange-clawed hermit crabs
# scuttling beside coiled dark kelp and white clam shells
# ---------------------------------------------------------------------------
def gen_hermit_crabs_sh() -> Image.Image:
    c = Canvas(32, 16)
    fo = R["foliage"]
    ms = R["moss"]
    md = R["midori"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    cr = R["cream"]
    kn = R["kinari"]
    pk = R["pink"]
    cd = R["cedar"]
    wd = R["wood"]
    so = R["soil"]
    og = R["orange"]
    rd = R["red"]
    ink = R["ink"]

    # 1) Coiled dark wet kelp ribbon winding across top-left & back (x=2..19, y=2..12)
    kelp_pts = [
        (18, 4), (17, 3), (15, 3), (13, 3), (11, 4), (9, 4), (7, 3),
        (5, 4), (4, 5), (3, 7), (3, 9), (4, 10), (6, 9), (7, 7),
    ]
    for kx, ky in kelp_pts:
        c.rect(kx - 1, ky, kx + 1, ky + 1, fo[0])
        c.set(kx, ky, ms[1])
        c.set_if_empty(kx, ky + 2, so[0])
    # Wet kelp sheen highlights & ruffled fronds
    for hx, hy in [(16, 3), (12, 4), (6, 3), (4, 6), (3, 8), (6, 8)]:
        c.set(hx, hy, ms[3])
    c.set(14, 3, md[5])
    c.set(5, 4, md[5])

    # 2) Three crisp white clam shells scattered along shoreline
    def draw_white_clam(cx0: int, cy0: int) -> None:
        c.hline(cx0 + 1, cx0 + 3, cy0, wh[6])
        c.hline(cx0, cx0 + 4, cy0 + 1, wh[5])
        c.set(cx0 + 2, cy0 + 1, cw[3])  # shell rib groove
        c.hline(cx0 + 1, cx0 + 3, cy0 + 2, cw[2])
        c.hline(cx0 + 1, cx0 + 3, cy0 + 3, st[1])

    draw_white_clam(2, 10)   # front-left beside kelp coil
    draw_white_clam(25, 3)   # back-right
    draw_white_clam(16, 12)  # small shell between the two crabs

    # 3) Hermit Crab #1 (Left-center, x=8..17, y=5..13, scuttling right)
    # Contact shadow
    c.shadow_oval(12.5, 12.5, 4.5, 1.5, so[0])
    # Conical spiral whelk shell tilted up-left (x=8..13, y=5..10)
    c.set(8, 5, cr[5])
    c.hline(8, 10, 6, cr[6])
    c.set(10, 6, cd[4])
    c.hline(8, 12, 7, cr[5])
    c.set(9, 7, wd[2])  # spiral suture
    c.set(12, 7, cd[4])
    c.hline(9, 13, 8, cr[4])
    c.set(11, 8, wd[2])
    c.hline(9, 13, 9, cd[3])
    c.set(10, 9, cr[5])
    c.hline(10, 13, 10, wd[1])
    # Shell opening collar (x=12..13, y=7..10)
    c.vline(13, 7, 9, cr[5])

    # Orange crab head, eye-stalks, walking legs & claws emerging right (x=12..17, y=8..13)
    c.rect(13, 9, 15, 11, og[4])
    c.set(14, 9, og[5])
    # Cute dark bead eyes on stalks
    c.set(14, 8, ink[0])
    c.set(16, 8, ink[0])
    # Walking legs (left/bottom)
    c.set(11, 11, og[3])
    c.set(10, 12, rd[2])
    c.set(12, 12, og[4])
    c.set(12, 13, rd[2])
    # Two plump orange claws reaching right-forward
    # Upper-right claw
    c.set(16, 9, og[4])
    c.set(17, 9, og[5])
    c.set(17, 10, rd[3])
    # Front-lower larger pincer claw
    c.set(14, 11, og[5])
    c.set(15, 11, og[5])
    c.set(16, 11, rd[4])
    c.set(14, 12, rd[3])
    c.set(15, 12, rd[2])

    # 4) Hermit Crab #2 (Right, x=20..29, y=6..13, facing left toward Crab #1)
    c.shadow_oval(24.8, 12.6, 4.5, 1.5, so[0])
    # Rose-cream spiral shell tilted up-right (x=24..29, y=6..11)
    c.set(29, 6, kn[4])
    c.hline(27, 29, 7, kn[5])
    c.set(27, 7, pk[3])
    c.hline(25, 29, 8, kn[4])
    c.set(28, 8, pk[2])
    c.hline(24, 28, 9, pk[3])
    c.set(26, 9, kn[5])
    c.hline(24, 28, 10, pk[2])
    c.hline(25, 28, 11, wd[1])
    c.vline(24, 8, 10, kn[5])  # shell aperture rim

    # Orange crab body, eyes, legs & raised greeting claw facing left (x=20..24, y=8..13)
    c.rect(22, 9, 24, 11, og[4])
    c.set(23, 9, og[5])
    # Dark bead eyes
    c.set(21, 8, ink[0])
    c.set(23, 8, ink[0])
    # Raised left orange pincer claw
    c.set(20, 9, og[5])
    c.set(21, 9, og[4])
    c.set(20, 10, rd[3])
    # Lower front claw & walking legs
    c.set(21, 11, og[5])
    c.set(22, 12, rd[3])
    c.set(24, 12, og[4])
    c.set(25, 13, rd[2])
    c.set(27, 12, rd[2])

    return c.img


# ---------------------------------------------------------------------------
# 6. jp-j05-fishing-tackle-sm (32x16, 2x1, Class C)
# Authentic harbor angler detail: small open red tackle box, striped fishing
# floats, and neatly folded blue hand towel
# ---------------------------------------------------------------------------
def gen_fishing_tackle_sm() -> Image.Image:
    c = Canvas(32, 16)
    rd = R["red"]
    st = R["steel"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]
    gr = R["green"]
    bl = R["blue"]
    nv = R["navy"]
    asph = R["asphalt"]

    # Ground contact shadows
    c.rect(3, 13, 15, 14, asph[1])
    c.shadow_oval(18.5, 13.5, 2.8, 1.2, asph[1])
    c.rect(23, 13, 30, 13, asph[1])

    # 1) Small open red tackle box in 3/4 view (x=2..15, y=1..13)
    # Hinged open lid tilted back (x=3..14, y=2..5)
    c.hline(3, 14, 2, rd[4])
    c.set(3, 2, rd[2])
    c.set(14, 2, rd[1])
    # Small dark plastic handle on top of lid (x=7..10, y=1)
    c.hline(7, 10, 1, kr[2])
    c.set(8, 1, kr[4])
    # Recessed inner underside of open lid (y=3..5)
    c.rect(3, 3, 14, 5, rd[1])
    c.vline(2, 3, 5, rd[0])
    c.vline(15, 3, 5, rd[0])
    c.rect(4, 3, 13, 4, rd[2])
    c.hline(4, 13, 5, rd[0])

    # Open 3/4 compartmentalized tackle tray top (x=3..14, y=6..9)
    c.rect(3, 6, 14, 9, st[3])
    c.vline(2, 6, 12, rd[0])
    c.vline(15, 6, 12, rd[0])
    c.hline(3, 14, 6, st[5])  # back tray rim
    # Tray compartment dividers at x=7 and x=11
    c.vline(7, 6, 9, st[5])
    c.vline(11, 6, 9, st[5])
    # Compartment contents:
    # Left cell (x=4..6): shiny silver hooks/sinkers
    c.set(4, 7, st[1])
    c.set(5, 7, wh[6])
    c.set(6, 8, st[6])
    c.set(4, 8, st[2])
    # Center cell (x=8..10): bright yellow & green lures
    c.set(8, 7, yl[5])
    c.set(9, 7, yl[4])
    c.set(10, 8, gr[4])
    c.set(8, 8, st[1])
    # Right cell (x=12..13): tiny orange/red jig beads
    c.set(12, 7, og[4])
    c.set(13, 8, rd[4])
    c.set(12, 8, wh[5])

    # Front red vertical box body (x=3..14, y=9..13)
    c.hline(3, 14, 9, rd[5])   # crisp 1px front top bevel
    c.hline(3, 14, 10, rd[4])
    c.hline(3, 14, 11, rd[3])
    c.hline(3, 14, 12, rd[2])
    c.hline(3, 14, 13, rd[0])  # bottom outline
    # Shiny silver metal front latch clasp (x=8..9, y=9..11)
    c.rect(8, 9, 9, 11, st[5])
    c.set(8, 9, wh[6])
    c.set(9, 11, st[2])

    # 2) Striped fishing floats (uki) in middle foreground (x=16..21, y=5..13)
    # Slender diagonal harbor pencil float (from (16,5) to (21,9))
    c.set(16, 5, og[5])  # glowing orange tip
    c.set(17, 6, wh[6])  # white stripe
    c.set(18, 7, rd[4])  # red stripe
    c.set(18, 6, rd[3])
    c.set(19, 7, yl[5])  # yellow stripe
    c.set(19, 8, kr[2])
    c.set(20, 8, kr[2])  # dark carbon body
    c.set(21, 9, kr[1])

    # Plump round red-and-white bobber float (x=16..20, y=10..13)
    c.set(18, 9, yl[5])  # tiny top peg
    c.hline(17, 19, 10, rd[4])
    c.set(17, 10, rd[5])
    c.hline(16, 20, 11, rd[3])
    c.set(17, 11, rd[5])
    c.hline(16, 20, 12, wh[6])
    c.set(20, 12, cw[2])
    c.hline(17, 19, 13, cw[2])

    # 3) Neatly folded blue hand towel (tenugui) on right (x=22..30, y=6..12)
    # 3/4 flat top face (x=22..29, y=6..10)
    for y in range(6, 11):
        for x in range(22, 30):
            if x in (27, 28):
                # Classic white Japanese tenugui woven stripe band
                col = wh[6] if y < 9 else cw[4]
            else:
                col = bl[4] if y < 8 else bl[3]
                if y == 6:
                    col = bl[5]
            c.set(x, y, col)
    c.vline(22, 6, 10, bl[2])
    c.vline(29, 6, 10, bl[2])
    # 2px folded front cloth layers (y=11..12)
    for x in range(22, 30):
        is_band = x in (27, 28)
        c.set(x, 11, cw[3] if is_band else bl[2])
        c.set(x, 12, cw[1] if is_band else nv[1])
    # Fold crease accent between towel layers
    c.hline(23, 26, 11, nv[1])
    c.set(30, 8, bl[1])
    c.vline(30, 9, 12, nv[0])

    return c.img


# ---------------------------------------------------------------------------
# 7. jp-j05-anchor-rope-coil (32x16, 2x1, Class C)
# Crisp nautical dock vignette: tightly coiled weathered cream maritime
# mooring rope resting beside a compact rusty iron grapnel anchor
# ---------------------------------------------------------------------------
def gen_anchor_rope_coil() -> Image.Image:
    c = Canvas(32, 16)
    cr = R["cream"]
    so = R["soil"]
    wd = R["wood"]
    st = R["steel"]
    kr = R["kuro"]
    rt = R["rooftile"]
    br = R["brick"]
    asph = R["asphalt"]

    # Ground contact shadows
    c.shadow_oval(9.5, 12.8, 7.5, 2.2, asph[1])
    c.shadow_oval(23.5, 12.6, 5.5, 2.0, asph[1])

    # 1) Tightly coiled weathered cream mooring rope in 3/4 view (x=2..17, y=4..13)
    cx, cy, rx, ry = 9.5, 8.2, 7.2, 4.0
    # Lower stacked coil thickness first (shifted +2px down)
    for y in range(7, 14):
        for x in range(2, 18):
            d = math.hypot((x - cx) / rx, (y - (cy + 1.8)) / ry)
            if d <= 1.0:
                c.set(x, y, so[1] if y == 13 else (cr[1] if x > 12 else cr[2]))

    # Upper 3/4 concentric coiled hawser loops
    for y in range(4, 13):
        for x in range(2, 18):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d < 0.16:
                    # Tight center eye of coil
                    col = so[0]
                else:
                    # 3 concentric rope turns with dark grooves between turns
                    ring_pos = (d - 0.16) / 0.84 * 3.0  # 0..3
                    frac = ring_pos - math.floor(ring_pos)
                    light = (-nx * 0.5 - ny * 0.7)
                    twist = ((x + y) % 2 == 0)
                    if frac < 0.20 or d > 0.92:
                        col = so[2] if light > -0.2 else so[1]
                    elif light > 0.25:
                        col = cr[6] if twist else cr[5]
                    elif light > -0.25:
                        col = cr[5] if twist else cr[4]
                    else:
                        col = cr[3] if twist else cr[2]
                c.set(x, y, col)

    # Trailing rope tail snaking from coil bottom-right toward anchor (x=14..19)
    rope_tail = [(14, 12), (15, 12), (16, 12), (17, 11), (18, 11)]
    for rx0, ry0 in rope_tail:
        c.set(rx0, ry0, cr[4])
        c.set(rx0, ry0 + 1, so[1])

    # 2) Compact rusty iron grapnel anchor resting tilted on right (x=18..30, y=2..14)
    # Shackle ring at upper-right (x=26..29, y=2..5)
    c.hline(27, 28, 2, st[5])
    c.set(26, 3, st[5])
    c.set(29, 3, st[3])
    c.set(26, 4, rt[3])
    c.set(29, 4, kr[1])
    c.hline(27, 28, 5, st[3])

    # Forged iron crossbar / collar near top of shank (x=24..28, y=5..7)
    c.set(24, 5, st[5])
    c.set(25, 5, st[4])
    c.set(27, 7, rt[3])
    c.set(28, 7, kr[1])

    # Sturdy diagonal iron shank from (26,5) down-left to crown (21,11)
    shank_pts = [(26, 5), (25, 6), (24, 7), (23, 8), (22, 9), (21, 10), (21, 11)]
    for idx, (sx, sy) in enumerate(shank_pts):
        hi = rt[4] if (idx in (2, 4)) else st[5]
        mid = st[3] if (idx % 2 == 0) else rt[3]
        c.set(sx, sy, hi)
        c.set(sx + 1, sy, mid)
        c.set(sx + 1, sy + 1, kr[0])

    # Heavy forged grapnel crown hub around (20..23, 10..12)
    c.rect(20, 10, 23, 12, st[3])
    c.set(21, 10, st[4])
    c.set(22, 11, rt[3])
    c.hline(20, 23, 13, kr[0])

    # Fluke #1: Bold upper-left curving hook & spade point (x=17..20, y=6..10)
    c.set(19, 10, st[3])
    c.set(18, 9, st[4])
    c.set(18, 8, rt[4])
    c.set(18, 7, st[5])
    c.set(19, 6, st[6])  # bright metallic fluke spade point
    c.set(20, 7, st[4])
    c.set(19, 8, kr[1])
    c.set(17, 8, kr[1])

    # Fluke #2: Front-center heavy downward prong (x=20..23, y=12..14)
    c.set(20, 12, st[4])
    c.set(21, 12, rt[4])
    c.set(20, 13, st[5])
    c.set(21, 13, st[4])
    c.set(22, 13, br[3])
    c.hline(20, 22, 14, kr[0])

    # Fluke #3: Bold lower-right curving hook & spade point (x=24..29, y=9..13)
    c.set(24, 12, rt[3])
    c.set(25, 12, st[4])
    c.set(26, 12, rt[4])
    c.set(27, 11, st[4])
    c.set(28, 10, st[5])
    c.set(28, 9, st[6])   # bright metallic fluke spade point
    c.set(27, 9, st[4])
    c.set(27, 10, rt[3])
    c.hline(24, 27, 13, kr[0])
    c.set(28, 11, kr[0])
    c.set(29, 10, kr[1])

    return c.img


# ---------------------------------------------------------------------------
# 8. jp-j05-seagull-fish-scrap (32x16, 2x1, Class C)
# Lively fishing-port micro-vignette: two bright white seagulls eyeing a
# small silver fish on wet harbor concrete
# ---------------------------------------------------------------------------
def gen_seagull_fish_scrap() -> Image.Image:
    c = Canvas(32, 16)
    wh = R["white"]
    cw = R["coolwhite"]
    kw = R["kawara"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    tl = R["tile"]
    gl = R["glass"]
    pv = R["pavement"]

    # Damp harbor concrete puddle & contact shadow patch (organic contour)
    c.shadow_oval(16.0, 12.6, 11.0, 2.1, pv[1])
    c.ellipse(15.8, 12.2, 7.5, 1.6, tl[1])
    c.ellipse(15.5, 12.0, 5.2, 1.1, tl[2])
    c.set(12, 12, gl[5])  # wet puddle ripple glint
    c.set(19, 13, tl[4])

    # 1) Seagull #1 (Left, x=2..12, y=2..13, standing tall looking down-right at fish)
    # Orange-yellow legs
    c.vline(7, 11, 13, og[4])
    c.set(8, 13, yl[4])
    c.vline(9, 11, 12, og[3])
    c.set(10, 12, yl[4])

    # Tail & dark wingtips extending left (x=2..5, y=8..10)
    c.set(2, 9, wh[5])
    c.hline(2, 4, 8, kr[1])
    c.hline(3, 5, 9, kr[2])
    c.set(4, 10, cw[2])

    # Plump white body & breast (x=5..10, y=5..10)
    c.rect(6, 6, 10, 9, wh[5])
    c.hline(6, 9, 10, cw[3])
    c.vline(10, 6, 9, wh[6])  # sunlit white chest

    # Sleek slate-grey folded wing mantle (x=4..8, y=6..8)
    c.hline(5, 8, 6, kw[5])
    c.hline(4, 8, 7, kw[4])
    c.hline(5, 7, 8, kw[3])

    # Bright white gull head (x=7..10, y=2..5)
    c.hline(8, 10, 2, wh[6])
    c.rect(7, 3, 10, 5, wh[6])
    c.set(7, 5, cw[3])
    # Dark bead eye
    c.set(9, 3, kr[0])
    # Hooked yellow beak pointing right-down (x=11..12, y=3..4)
    c.set(11, 3, yl[5])
    c.set(12, 4, yl[4])
    c.set(11, 4, rd[3])  # classic Japanese umineko red-tipped bill accent

    # 2) Small gleaming silver fish (sardine/aji) lying in center (x=13..18, y=10..12)
    c.hline(13, 17, 10, tl[3])   # blue-silver dorsal back
    c.hline(13, 17, 11, wh[6])   # bright silver belly glint
    c.set(15, 10, cw[5])
    c.hline(14, 16, 12, cw[3])
    c.set(13, 11, cw[4])
    c.set(14, 10, kr[0])         # tiny fish eye
    # Forked tail fin at x=18
    c.set(18, 10, cw[4])
    c.set(18, 12, cw[3])

    # 3) Seagull #2 (Right, x=19..30, y=4..13, leaning head down eyeing the fish)
    # Orange-yellow legs
    c.vline(24, 11, 13, og[4])
    c.set(23, 13, yl[4])
    c.vline(26, 11, 12, og[3])
    c.set(25, 12, yl[4])

    # Raised tail & dark primary wingtips at right (x=28..30, y=7..9)
    c.set(30, 7, kr[1])
    c.hline(28, 30, 8, kr[2])
    c.hline(28, 29, 9, wh[5])

    # White underbelly & arched slate-grey wing back (x=22..28, y=5..10)
    c.rect(22, 7, 27, 9, wh[5])
    c.hline(23, 27, 10, cw[3])
    c.hline(24, 27, 5, kw[5])
    c.hline(23, 28, 6, kw[5])
    c.hline(24, 28, 7, kw[4])
    c.hline(25, 27, 8, kw[3])

    # Lowered eager white head (x=20..23, y=6..9)
    c.rect(20, 6, 23, 8, wh[6])
    c.set(21, 9, cw[4])
    c.set(21, 7, kr[0])  # dark bead eye focused on fish
    # Yellow beak pointing straight down-left at the fish (x=18..19, y=8..9)
    c.set(19, 8, yl[5])
    c.set(18, 9, yl[4])
    c.set(19, 9, rd[3])

    return c.img


# ---------------------------------------------------------------------------
# 9. jp-j05-straw-hat-shell (32x16, 2x1, Class C)
# Nostalgic summer-vacation micro-prop: wide-brim straw sunhat with navy
# ribbon beside a woven basket of collected shells
# ---------------------------------------------------------------------------
def gen_straw_hat_shell() -> Image.Image:
    c = Canvas(32, 16)
    st = R["straw"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    nv = R["navy"]
    pk = R["pink"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    asph = R["asphalt"]

    # Ground contact shadows
    c.shadow_oval(10.2, 12.6, 8.0, 2.2, asph[1])
    c.shadow_oval(24.8, 12.8, 5.0, 1.8, asph[1])

    # 1) Wide-brim woven straw sunhat (mugiwara-boshi) in 3/4 view (x=2..18, y=3..13)
    cx, cy, rx, ry = 10.0, 9.5, 8.0, 3.8
    for y in range(5, 14):
        for x in range(2, 19):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = math.hypot(nx, ny)
            if d <= 1.0:
                light = (-nx * 0.55 - ny * 0.75)
                weave = ((x + y) % 2 == 0)
                if d > 0.87 and ny > 0.15:
                    col = wd[1] if ny > 0.6 else st[1]
                elif light > 0.3:
                    col = cr[5] if weave else st[5]
                elif light > -0.15:
                    col = st[5] if weave else st[4]
                elif light > -0.5:
                    col = st[4] if weave else st[3]
                else:
                    col = st[2]
                c.set(x, y, col)

    # Cast shadow of crown & ribbon onto right side of brim
    c.hline(7, 14, 9, st[2])
    c.set(15, 8, st[2])

    # Domed straw crown rising in center (x=6..14, y=3..8)
    for y in range(3, 8):
        x0 = 7 if y == 3 else 6
        x1 = 13 if y == 3 else 14
        for x in range(x0, x1 + 1):
            weave = ((x + y) % 2 == 0)
            if y == 3:
                col = cr[6] if x <= 10 else st[5]
            elif x <= 8:
                col = cr[5] if weave else st[5]
            elif x <= 11:
                col = st[5] if weave else st[4]
            elif x == 14:
                col = st[2]
            else:
                col = st[3]
            c.set(x, y, col)

    # Crisp deep-navy ribbon band hugging crown base (x=6..14, y=7..8)
    c.hline(6, 14, 7, nv[3])
    c.hline(7, 13, 8, nv[2])
    c.set(7, 7, nv[4])
    c.set(8, 7, nv[4])
    c.set(6, 7, nv[1])
    c.set(14, 7, nv[1])
    # Cute navy bow & twin ribbon tails trailing over right brim (x=13..16, y=7..11)
    c.set(13, 7, nv[4])
    c.set(14, 8, nv[3])
    c.set(15, 9, nv[2])
    c.set(16, 10, nv[1])
    c.set(13, 9, nv[2])
    c.set(14, 10, nv[1])

    # Tiny stray pink seashell resting between hat brim and basket (x=18..19, y=12..13)
    c.set(18, 12, pk[4])
    c.set(19, 12, pk[5])
    c.set(18, 13, pk[1])

    # 2) Woven rattan basket brimming with collected shells (x=20..29, y=2..13)
    # Arching wicker handle over top (x=22..27, y=2..6) with open daylight inside arch
    c.hline(23, 26, 2, cd[5])
    c.set(24, 2, cd[6])
    c.vline(22, 3, 5, cd[4])
    c.vline(27, 3, 5, wd[2])
    c.set(23, 3, wd[2])
    c.set(26, 3, wd[1])

    # Open 3/4 oval basket rim (x=20..29, y=6..8)
    c.hline(21, 28, 5, wd[2])
    c.hline(20, 29, 6, cd[4])
    c.hline(20, 29, 8, cd[5])
    c.set(20, 7, cd[4])
    c.set(29, 7, wd[1])

    # Colorful collected seashells heaped inside basket mouth (x=21..28, y=5..7)
    # Pink scallop
    c.set(22, 6, pk[5])
    c.set(23, 6, pk[4])
    c.set(22, 7, pk[3])
    # Gleaming white clam
    c.set(24, 5, wh[6])
    c.set(25, 6, wh[6])
    c.set(24, 6, cr[5])
    # Turquoise shell / sea-glass
    c.set(26, 6, gl[6])
    c.set(27, 6, tl[4])
    # Golden spiral conch
    c.set(23, 7, cr[6])
    c.set(25, 7, cd[5])
    c.set(27, 7, pk[4])

    # Rounded woven wicker lower basket body (x=20..29, y=9..12)
    for y in range(9, 13):
        x0 = 20 if y < 11 else 21
        x1 = 29 if y < 11 else 28
        for x in range(x0, x1 + 1):
            if x == x0:
                col = wd[2]
            elif x == x1:
                col = wd[0]
            else:
                # Basket cross-weave checkerboard shading
                weave = ((x + y) % 2 == 0)
                if x <= 23:
                    col = cd[5] if weave else cd[3]
                elif x <= 26:
                    col = cd[4] if weave else wd[3]
                else:
                    col = cd[2] if weave else wd[2]
            c.set(x, y, col)
    c.hline(22, 27, 13, wd[0])

    return c.img


# ---------------------------------------------------------------------------
# 10. jp-j05-float-buoys-small (32x16, 2x1, Class C)
# Artisanal coastal decoration: trio of luminous turquoise and amber Japanese
# vintage glass fishing floats netted in hemp cord
# ---------------------------------------------------------------------------
def gen_float_buoys_small() -> Image.Image:
    c = Canvas(32, 16)
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]
    st = R["straw"]
    cr = R["cream"]
    wd = R["wood"]
    kr = R["kuro"]
    wh = R["white"]

    # Ground contact shadows under all three clustered floats
    c.shadow_oval(8.2, 13.4, 5.2, 1.6, kr[1])
    c.shadow_oval(22.5, 13.4, 5.0, 1.6, kr[1])
    c.shadow_oval(15.5, 10.5, 4.0, 1.4, kr[1])

    def draw_glass_float(cx: float, cy: float, rad: float, kind: str) -> None:
        ix0 = int(cx - rad - 1)
        ix1 = int(cx + rad + 2)
        iy0 = int(cy - rad - 1)
        iy1 = int(cy + rad + 2)
        for y in range(iy0, iy1):
            for x in range(ix0, ix1):
                dx = x - cx
                dy = y - cy
                dist = math.hypot(dx, dy)
                if dist <= rad:
                    nx = dx / rad
                    ny = dy / rad
                    is_rim = dist > rad - 0.95
                    # Upper-left main lighting + lower-right translucent glass caustic glow!
                    light = -nx * 0.65 - ny * 0.75
                    caustic = (nx > 0.1 and ny > 0.1 and dist < rad - 1.05 and dist > rad * 0.35)

                    # Hemp diamond net cord pattern wrapping sphere
                    u = (dx + dy)
                    v = (dx - dy)
                    on_net = (
                        not is_rim
                        and (abs((u % 3.6) - 1.8) < 0.42 or abs((v % 3.6) - 1.8) < 0.42)
                    )

                    if is_rim:
                        if kind == "turquoise":
                            col = tl[0] if light < 0.2 else tl[2]
                        elif kind == "aqua":
                            col = gl[0] if light < 0.2 else gl[2]
                        else:
                            col = wd[0] if light < 0.2 else rt[2]
                    elif on_net:
                        col = cr[4] if light > 0.15 else (st[3] if light > -0.3 else st[1])
                    else:
                        if kind == "turquoise":
                            if caustic:
                                col = tl[5]
                            elif light > 0.4:
                                col = gl[6]
                            elif light > 0.0:
                                col = tl[4]
                            elif light > -0.4:
                                col = tl[3]
                            else:
                                col = tl[1]
                        elif kind == "aqua":
                            if caustic:
                                col = gl[5]
                            elif light > 0.35:
                                col = gl[6]
                            elif light > -0.05:
                                col = gl[4]
                            elif light > -0.4:
                                col = gl[3]
                            else:
                                col = gl[1]
                        else:  # amber
                            if caustic:
                                col = yl[4]
                            elif light > 0.4:
                                col = yl[5]
                            elif light > 0.0:
                                col = og[4]
                            elif light > -0.4:
                                col = og[3]
                            else:
                                col = rt[2]
                    c.set(x, y, col)

        # Crisp blown-glass window specular highlight at upper-left
        hx = int(round(cx - rad * 0.38))
        hy = int(round(cy - rad * 0.38))
        c.set(hx, hy, wh[6])
        if rad >= 4.8:
            c.set(hx + 1, hy, wh[6])
            c.set(hx, hy + 1, gl[6] if kind != "amber" else yl[5])

        # Knotted hemp rope crown ring on top of float
        kx = int(round(cx))
        ky = int(round(cy - rad))
        c.set(kx - 1, ky, st[3])
        c.set(kx, ky, cr[4])
        if ky - 1 >= 0:
            c.set(kx, ky - 1, st[2])

    # Back-center medium deep sea-aqua glass float (9x9)
    draw_glass_float(15.0, 5.5, 4.1, "aqua")
    # Front-left large luminous turquoise glass float (11x11)
    draw_glass_float(8.0, 8.5, 5.2, "turquoise")
    # Front-right medium-large warm amber glass float (10x10)
    draw_glass_float(22.2, 9.0, 4.8, "amber")

    # Braided hemp cord loop connecting & trailing on the right ground (x=27..30, y=10..13)
    c.set(27, 11, st[3])
    c.set(28, 11, cr[4])
    c.set(29, 11, st[3])
    c.set(30, 12, st[2])
    c.set(29, 13, st[1])
    c.set(28, 13, wd[1])
    c.set(27, 12, st[2])
    # Connecting hemp knot between the floats in center (x=14..16, y=10..12)
    c.set(14, 11, st[3])
    c.set(15, 11, cr[3])
    c.set(16, 12, st[1])

    return c.img


ITEMS: list[tuple[str, int, int, str, str, object]] = [
    ("jp-j05-sandcastle-bucket", 2, 1, "C", "Sculpted sandcastle tower, yellow pail, red shovel & starfish", gen_sandcastle_bucket),
    ("jp-j05-beach-ball-sandals", 2, 1, "C", "Colorful striped beach ball, turquoise flip-flops & towel", gen_beach_ball_sandals),
    ("jp-j05-watermelon-split", 2, 1, "C", "Plump striped suika watermelon on blue mat & wooden stick", gen_watermelon_split),
    ("jp-j05-glass-bottle-msg", 2, 1, "C", "Corked pale-green bottle with letter, pink shells & sea-glass", gen_glass_bottle_msg),
    ("jp-j05-hermit-crabs-sh", 2, 1, "C", "Two orange-clawed hermit crabs, coiled kelp & white clams", gen_hermit_crabs_sh),
    ("jp-j05-fishing-tackle-sm", 2, 1, "C", "Open red tackle box, striped uki floats & folded blue towel", gen_fishing_tackle_sm),
    ("jp-j05-anchor-rope-coil", 2, 1, "C", "Coiled cream mooring rope beside rusty iron grapnel anchor", gen_anchor_rope_coil),
    ("jp-j05-seagull-fish-scrap", 2, 1, "C", "Two white seagulls eyeing a silver fish on wet concrete", gen_seagull_fish_scrap),
    ("jp-j05-straw-hat-shell", 2, 1, "C", "Wide-brim straw sunhat with navy ribbon & shell basket", gen_straw_hat_shell),
    ("jp-j05-float-buoys-small", 2, 1, "C", "Trio of turquoise & amber vintage glass floats in hemp net", gen_float_buoys_small),
]


def draw_checker(draw: ImageDraw.ImageDraw, x0: int, y0: int, w: int, h: int, cell: int = 8) -> None:
    c1 = (36, 40, 52, 255)
    c2 = (44, 49, 64, 255)
    for yy in range(0, h, cell):
        for xx in range(0, w, cell):
            col = c1 if ((xx // cell + yy // cell) % 2 == 0) else c2
            draw.rectangle([x0 + xx, y0 + yy, x0 + min(w, xx + cell) - 1, y0 + min(h, yy + cell) - 1], fill=col)


def build_preview(rendered: list[tuple[str, int, int, str, str, Image.Image]]) -> None:
    cols = 2
    rows = 5
    card_w = 440
    card_h = 190
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 23, 31, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J05_B10 - Beach & Harbor Storytelling Micro-Props (Final Batch) | 4x + 1x | fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fcls, desc, img) in enumerate(rendered):
        r = idx // cols
        c_idx = idx % cols
        cx = pad + c_idx * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(27, 31, 41, 255), outline=(62, 70, 88, 255))
        draw.text((cx + 12, cy + 10), f"{idx + 1}. {item_id}", fill=(246, 204, 124, 255), font=font)
        draw.text(
            (cx + 12, cy + 26),
            f"{img.width}x{img.height} ({tw}x{th}, Class {fcls}) {desc}",
            fill=(180, 188, 204, 255),
            font=font,
        )

        # 1x thumbnail in top-right corner
        thumb_pad = 6
        tx = cx + card_w - img.width - thumb_pad * 2 - 12
        ty = cy + 10
        draw_checker(draw, tx, ty, img.width + thumb_pad * 2, img.height + thumb_pad * 2, cell=4)
        draw.rectangle(
            [tx, ty, tx + img.width + thumb_pad * 2 - 1, ty + img.height + thumb_pad * 2 - 1],
            outline=(82, 92, 114, 255),
        )
        sheet.alpha_composite(img, (tx + thumb_pad, ty + thumb_pad))
        draw.text((tx, ty + img.height + thumb_pad * 2 + 3), "1x", fill=(148, 156, 174, 255), font=font)

        # 4x nearest-neighbor centerpiece
        up = img.resize((img.width * 4, img.height * 4), resample=Image.Resampling.NEAREST)
        ux = cx + (card_w - up.width) // 2
        uy = cy + 56 + (card_h - 66 - up.height) // 2
        draw_checker(draw, ux, uy, up.width, up.height, cell=8)
        sheet.alpha_composite(up, (ux, uy))
        draw.rectangle([ux - 1, uy - 1, ux + up.width, uy + up.height], outline=(78, 88, 110, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, str, Image.Image]] = []
    for item_id, tw, th, fcls, desc, fn in ITEMS:
        img = fn()
        assert img.size == (tw * 16, th * 16), f"{item_id}: size {img.size} != {(tw * 16, th * 16)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, tw, th, fcls, desc, img))
        print(f"[OK] {out_path.name} ({img.width}x{img.height}, Class {fcls})")

    build_preview(rendered)
    print(f"[OK] {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
