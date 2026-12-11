#!/usr/bin/env python3
"""1-Pass pixel-art generator for Sengoku/Edo batch se03_b08.

World: sengoku_edo / Category: se03_shrine_temple_garden / Batch: se03_b08
Title: 설국 겨울 에도·눈 덮인 정원·가마쿠라·코타츠 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: Strict 3/4 top-down RPG pixel art (clear top + front planes, top-left lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (OBJGEN_ROOT, OBJGEN_ROOT / "src"):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. se-w03-win-kota (3x3 = 48x48, Class A)
# 겨울 다다미방 빨간 이불 덮인 코타츠·귤
# Cozy wooden kotatsu heated table draped with crimson quilt and topped with a basket of mikan.
# ---------------------------------------------------------------------------
def make_win_kota() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    asp = R["asphalt"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    aka = R["aka"]
    whi = R["white"]
    crm = R["cream"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    fol = R["foliage"]
    tel = R["teal"]

    # Ground contact shadow beneath draped futon & tucked zabuton floor cushions
    c.ellipse(23.5, 31.0, 21.0, 14.0, asp[0])
    c.hline(8, 39, 45, asp[1])

    # --- 1) Tucked Indigo-Brocade Zabuton Floor Cushions Peeking Left, Right & Rear ---
    # Rear zabuton edge peeking behind kotatsu (x=17..30, y=4..8)
    c.rect(17, 4, 30, 8, nav[0])
    c.rect(18, 5, 29, 7, nav[2])
    c.hline(19, 28, 5, blu[3])
    c.px(23, 6, cha[6])
    c.px(24, 6, yel[4])

    # Left zabuton cushion half-tucked under futon (x=2..9, y=19..31)
    c.rect(2, 19, 9, 31, nav[0])
    c.px(2, 19, None)
    c.px(2, 31, None)
    c.rect(3, 20, 8, 28, nav[2])
    c.hline(3, 8, 20, blu[3])
    c.vline(3, 20, 28, blu[3])
    c.hline(3, 8, 29, nav[1])
    c.hline(3, 8, 30, nav[0])
    c.px(3, 20, whi[5])  # corner tuft stitch
    c.px(5, 24, cha[7])
    c.px(6, 24, org[4])

    # Right zabuton cushion half-tucked under futon (x=38..45, y=19..31)
    c.rect(38, 19, 45, 31, nav[0])
    c.px(45, 19, None)
    c.px(45, 31, None)
    c.rect(39, 20, 44, 28, nav[1])
    c.hline(39, 43, 20, nav[2])
    c.hline(39, 44, 29, nav[0])
    c.px(44, 20, crm[4])
    c.px(41, 24, cha[6])
    c.px(42, 24, org[3])

    # --- 2) Billowing Crimson Quilted Kakebuton Futon Skirt & Pooled Floor Folds (x=5..42, y=10..44) ---
    # Soft white cotton-fleece inner lining collar peeking along scalloped bottom hem (y=39..44)
    for x in range(7, 41):
        wave = int(round(1.4 * math.sin((x - 7) * 0.42)))
        yb = 42 + (1 if wave > 0 else 0)
        c.px(x, yb + 1, asp[0])
        c.px(x, yb, crm[2] if x > 28 else crm[3])
        c.px(x, yb - 1, whi[6] if x < 24 else whi[5])
        c.px(x, yb - 2, crm[5])
    # Subtle warm amber kotatsu heater under-glow glimpsed beneath center-left fold gap
    c.hline(19, 23, 43, org[3])
    c.hline(20, 22, 42, org[5])
    c.px(21, 42, yel[5])

    # Main billowing crimson quilt silhouette (trapezoidal dome skirt x=5..42, y=10..41)
    for y in range(10, 42):
        if y < 22:
            t = (y - 10) / 12.0
            xl = int(round(10 - 4.5 * t))
            xr = int(round(37 + 4.5 * t))
        elif y < 35:
            t = (y - 22) / 13.0
            xl = int(round(5.5 - 0.8 * math.sin(t * math.pi)))
            xr = int(round(41.5 + 0.8 * math.sin(t * math.pi)))
        else:
            t = (y - 35) / 7.0
            xl = int(round(6 + 2.5 * t))
            xr = int(round(41 - 2.5 * t))

        for x in range(xl, xr + 1):
            # Scalloped bottom crimson edge meeting white fleece lining
            pleat = math.sin((x - 8) * 0.42)
            hem_y = 40 + (1 if pleat > 0.2 else 0)
            if y > hem_y:
                continue
            if x == xl or x == xr or y == 10 or y == hem_y:
                c.px(x, y, mapl[0] if x > 26 or y == hem_y else red[0])
                continue

            # 3/4 Top-left lighting + vertical billowy drape folds on front/side skirt
            if y < 26:
                # Upper sloping quilt shoulders surrounding tabletop
                if x < 18 and y < 21:
                    col = red[4] if (x + y) % 5 != 0 else red[3]
                elif x < 28:
                    col = red[3]
                elif x < 35:
                    col = red[2]
                else:
                    col = mapl[2] if y < 20 else mapl[1]
                # Traditional Edo komon gold/white quilting stitch crosses
                if (x + y) % 6 == 0 and (x - y) % 6 == 0:
                    col = cha[7] if x < 26 else cha[5]
            else:
                # Hanging front plane (y=26..40) with 4 plump rounded pleats
                fold_v = math.sin((x - 7) * 0.42)
                bias = -0.25 if x > 28 else (0.2 if x < 19 else 0.0)
                val = fold_v + bias
                if val > 0.55:
                    col = red[4] if y < 34 else red[3]
                elif val > 0.0:
                    col = red[3] if y < 36 else red[2]
                elif val > -0.5:
                    col = red[2] if x < 26 else mapl[2]
                else:
                    col = mapl[1] if y < 37 else mapl[0]

                # Decorative Edo golden-dot & white-stitch pattern across crimson quilt
                if y in (30, 35) and (x % 5 == 2) and val > -0.4:
                    col = cha[6] if x < 30 else cha[5]
                elif y == 32 and (x % 5 == 2) and val > -0.3:
                    col = crm[5]
            c.px(x, y, col)

    # Extra crisp deep crease lines defining the front quilt folds
    for fx0, fy0, fx1, fy1, fcol in (
        (13, 27, 11, 38, mapl[0]),
        (21, 28, 20, 39, mapl[1]),
        (29, 28, 30, 39, mapl[0]),
        (36, 26, 38, 37, mapl[0]),
    ):
        c.line(fx0, fy0, fx1, fy1, fcol)

    # Soft shadow cast by wooden tenban tabletop onto crimson quilt
    c.hline(10, 38, 27, mapl[0])
    c.vline(38, 10, 26, mapl[0])

    # --- 3) Polished Keyaki/Zelkova Wood Kotatsu Tabletop (Tenban, x=10..37, y=7..26) ---
    c.rect(10, 7, 37, 26, dwd[0])
    for cx_cut, cy_cut in ((10, 7), (37, 7), (10, 26), (37, 26)):
        c.px(cx_cut, cy_cut, red[1])

    # Top wooden plane (x=11..36, y=8..23) with warm top-left lit wood grain
    for y in range(8, 24):
        for x in range(11, 37):
            if y == 8 or x == 11:
                col = cha[6] if (x + y) < 38 else cha[5]
            else:
                grain = (x // 4 + y * 2) % 5
                if x + y < 28:
                    col = cha[5] if grain != 0 else flw[4]
                elif x + y < 44:
                    col = cha[4] if grain != 1 else flw[3]
                else:
                    col = cha[3] if grain != 2 else wod[4]
            c.px(x, y, col)

    # Inner decorative framed inlay border on tenban tabletop
    c.frame(12, 9, 35, 22, wod[3])
    c.hline(12, 34, 9, cha[5])
    # Crisp front tabletop bevel (y=24) & 2px front slab thickness (y=25..26)
    c.hline(11, 36, 24, cha[6])
    c.hline(11, 36, 25, wod[3])
    c.hline(11, 36, 26, dwd[1])

    # --- 4) Woven Bamboo Basket Piled with Bright Orange Mikan Mandarins (x=14..26, y=10..21) ---
    # Tabletop contact shadow under basket
    c.ellipse(20.5, 18.0, 6.5, 3.3, dwd[2])
    # Woven bamboo basket bowl & braided rim
    c.ellipse(20.0, 16.8, 6.2, 3.4, dwd[1])
    for y in range(14, 21):
        for x in range(14, 27):
            dx = (x - 20.0) / 5.6
            dy = (y - 16.8) / 2.9
            if dx * dx + dy * dy <= 1.0:
                if y >= 18:
                    # Front woven bamboo basket wall
                    weave = (x + y) % 2 == 0
                    c.px(x, y, yel[3] if weave else cha[4])
                else:
                    c.px(x, y, cha[2])
    # Braided golden bamboo basket rim highlight
    c.hline(15, 25, 18, yel[4])
    c.px(14, 17, yel[4])
    c.px(25, 17, cha[5])

    # 5 Plump Glossy Orange Mikan Tangerines piled inside basket
    mikans = [
        (17, 15),
        (20, 14),
        (23, 15),
        (18, 17),
        (22, 17),
        (20, 12),  # top crown mandarin
    ]
    for mx, my in mikans:
        for dy in range(-2, 2):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 4:
                    if dx <= -1 and dy <= 0:
                        mc = org[5]
                    elif dx >= 1 and dy >= 1:
                        mc = org[2]
                    elif dy == 1:
                        mc = org[3]
                    else:
                        mc = org[4]
                    c.px(mx + dx, my + dy, mc)
        c.px(mx - 1, my - 1, yel[5])   # glossy citrus highlight
        c.px(mx, my - 2, grn[4] if mx % 2 == 0 else fol[4])  # tiny green stem leaf

    # --- 5) Steaming Celadon Yunomi Teacup on Coaster & Peeled Mikan Slice (x=28..34, y=11..21) ---
    # Dark wood square coaster (x=29..34, y=17..21)
    c.rect(29, 18, 34, 21, dwd[1])
    c.hline(29, 33, 18, wod[4])
    # Glazed teal/celadon ceramic teacup (x=30..33, y=14..19)
    c.rect(30, 15, 33, 19, tel[1])
    c.rect(30, 15, 32, 18, tel[3])
    c.vline(30, 15, 18, tel[4])
    c.hline(30, 33, 14, whi[5])
    c.hline(31, 32, 15, grn[3])  # hot green sencha tea
    # Delicate wisp of white steam above hot tea
    c.px(31, 12, whi[5])
    c.px(32, 11, whi[6])
    c.px(31, 10, crm[5])
    # Small peeled mikan segment resting on tabletop at (27..28, 19..20)
    c.px(27, 19, org[5])
    c.px(28, 19, org[4])
    c.px(27, 20, aka[6])

    return c


# ---------------------------------------------------------------------------
# 2. se-w03-win-kama (4x3 = 64x48, Class A)
# 촛불 켜진 눈 집 가마쿠라(눈 이글루) 쉼터
# Carved domed Japanese snow-hut kamakura glowing warm golden orange from a candle inside.
# ---------------------------------------------------------------------------
def make_win_kama() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    asp = R["asphalt"]
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    crm = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    brk = R["brick"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    grn = R["green"]
    fol = R["foliage"]

    # Ground contact shadow & wide snow apron foundation (x=2..61, y=35..46)
    c.ellipse(31.5, 40.5, 29.5, 6.2, asp[0])
    c.hline(10, 53, 46, asp[1])

    # Flanking soft snowdrifts at left (x=3..16) and right (x=47..60)
    for cx_d, cy_d, rx_d, ry_d in ((10.0, 39.5, 7.5, 5.2), (53.0, 39.5, 7.5, 5.0), (31.5, 39.5, 26.5, 5.8)):
        for y in range(int(cy_d - ry_d - 1), int(cy_d + ry_d + 2)):
            for x in range(int(cx_d - rx_d - 1), int(cx_d + rx_d + 2)):
                dx = (x - cx_d) / rx_d
                dy = (y - cy_d) / ry_d
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 > 0.86:
                        sc = til[2] if y > cy_d else cwh[1]
                    elif dx + dy < -0.25:
                        sc = whi[6]
                    elif dx + dy < 0.35:
                        sc = whi[5]
                    elif dx + dy < 0.75:
                        sc = cwh[3]
                    else:
                        sc = cwh[2]
                    c.px(x, y, sc)

    # --- 1) Sculpted Thick Packed-Snow Kamakura Dome (x=7..56, y=4..42) ---
    cx_k, cy_k = 31.5, 36.5
    rx_k, ry_k = 24.5, 32.0
    for y in range(4, 43):
        for x in range(6, 58):
            dx = (x - cx_k) / rx_k
            # Authentic Akita kamakura squat bell-dome profile
            dy = (y - cy_k) / ry_k if y <= cy_k else (y - cy_k) / 7.5
            # Slight organic hand-sculpted snow wave
            wobble = 0.025 * math.sin(x * 0.45 + y * 0.3)
            r2 = dx * dx + (abs(dy) ** 1.75 if y <= cy_k else dy * dy) + wobble
            if r2 <= 1.0:
                if r2 > 0.91:
                    # Crisp winter slate-blue snow silhouette (lighter cool slate on lit top-left, deeper on shaded right)
                    col = cwh[0] if (dx + dy < -0.1) else til[2]
                else:
                    # Top-left daylight illumination across 3D snow dome
                    illum = -0.62 * dx - 0.58 * dy
                    # Subtle packed snow-pat texture (organic clusters, never concentric bands)
                    pat = ((x * 7 + y * 13) % 17 == 0) or ((x // 4 + y // 3) % 7 == 0 and (x + y) % 2 == 0)
                    if illum > 0.42:
                        col = whi[6] if not pat else whi[5]
                    elif illum > 0.12:
                        col = whi[5] if not pat else whi[6]
                    elif illum > -0.14:
                        col = cwh[4] if not pat else whi[5]
                    elif illum > -0.36:
                        col = cwh[3] if not pat else til[6]
                    else:
                        col = til[5] if not pat else cwh[2]
                c.px(x, y, col)

    # --- 2) Thick Carved Snow Archway & Warm Candlelit Chamber (x=18..44, y=18..42) ---
    # Plump overhanging snow brow over the arched entrance (x=17..45, y=16..22)
    for x in range(18, 45):
        arch_top = int(round(17.5 + 4.8 * (((x - 31.0) / 13.0) ** 2)))
        c.px(x, arch_top - 2, whi[6] if x < 34 else whi[5])
        c.px(x, arch_top - 1, whi[5] if x < 32 else cwh[4])
        c.px(x, arch_top, cwh[3] if x < 31 else til[4])

    # Carve arched opening (x=20..42, y=19..41) showing 4px thick left snow wall reveal + warm glowing interior
    for y in range(19, 42):
        for x in range(20, 43):
            dx_a = (x - 31.0) / 11.2
            if y < 30:
                dy_a = (y - 30.0) / 11.2
                inside = (dx_a * dx_a + dy_a * dy_a <= 1.0)
            else:
                inside = abs(dx_a) <= 1.0
            if not inside:
                continue

            # Thick carved left snow-wall jamb (x=20..23) catching warm golden bounce light from candle!
            wall_left = 20 + int(round(1.5 * max(0.0, 1.0 - ((y - 31.0) / 12.0) ** 2)))
            if x <= wall_left + 2:
                if x == 20:
                    c.px(x, y, til[3])
                elif x == wall_left + 2:
                    c.px(x, y, aka[7] if y > 24 else org[4])
                else:
                    c.px(x, y, crm[5] if y < 25 else aka[6])
                continue
            if x == 42:
                c.px(x, y, brk[2])
                continue

            # Warm glowing snow chamber interior (radial amber glow around candle at (33, 25))
            dist = math.hypot((x - 33.0) * 0.85, (y - 26.0) * 1.0)
            if dist < 3.2:
                icol = yel[5]
            elif dist < 6.0:
                icol = org[5]
            elif dist < 9.2:
                icol = org[4]
            elif dist < 12.5:
                icol = org[3]
            else:
                icol = brk[3] if (x + y) % 3 != 0 else brk[2]
            c.px(x, y, icol)

    # Carved rear snow-altar shelf (Suijin niche, x=28..38, y=27..28) inside chamber
    c.hline(28, 38, 27, aka[7])
    c.hline(28, 38, 28, org[3])
    # Flickering white tallow candle on brass dish (x=32..33, y=22..26)
    c.hline(31, 34, 26, cha[5])
    c.vline(32, 24, 26, whi[6])
    c.vline(33, 24, 26, crm[5])
    c.px(32, 22, whi[6])   # bright flame core
    c.px(32, 23, yel[5])
    c.px(33, 23, org[5])
    # Miniature kagami-mochi snow/rice-cake offering with tiny mikan on right side of shelf (x=35..37, y=24..26)
    c.hline(35, 37, 26, whi[6])
    c.hline(35, 36, 25, crm[6])
    c.px(36, 24, org[4])

    # Woven golden straw mat (mushiro) laid across chamber floor (x=24..41, y=36..41)
    for y in range(36, 42):
        for x in range(24, 42):
            if y == 36:
                c.px(x, y, cha[5])
            else:
                c.px(x, y, yel[4] if (x + y) % 2 == 0 else cha[6])
    # Small glowing terracotta hibachi brazier warming the mat inside (x=26..29, y=34..38)
    c.rect(26, 35, 29, 38, red[2])
    c.hline(26, 29, 35, red[3])
    c.hline(27, 28, 34, yel[5])
    c.px(27, 35, org[5])

    # Warm golden-amber candlelight spilling out across the snowy front threshold (x=19..43, y=41..45)
    for y in range(41, 46):
        spread = y - 41
        for x in range(22 - spread, 41 + spread):
            dist_t = abs(x - 31.5) / (9.5 + spread)
            if y == 41:
                tc = yel[5] if dist_t < 0.45 else aka[7]
            elif y == 42:
                tc = aka[7] if dist_t < 0.5 else crm[5]
            elif y == 43:
                tc = aka[7] if dist_t < 0.3 else whi[6]
            else:
                tc = whi[6] if dist_t < 0.45 else whi[5]
            c.px(x, y, tc)

    # --- 3) Exterior Snow-Country Props: Cedar Snow-Paddle (Left) & Snow Rabbit (Right) ---
    # Cedar snow shovel / paddle (yuki-bera) planted upright in left snowbank (x=8..12, y=24..42)
    c.vline(10, 24, 34, dwd[1])
    c.vline(9, 24, 34, cha[5])
    c.hline(8, 11, 24, cha[6])  # T-grip handle
    c.rect(8, 34, 12, 41, dwd[1])
    c.rect(9, 34, 11, 40, cha[4])
    c.vline(9, 34, 40, cha[6])
    # Fresh snow heaped over shovel toe
    c.hline(8, 13, 41, whi[6])
    c.hline(7, 13, 42, cwh[3])

    # Cute miniature Yuki-Usagi (snow bunny) perched on right snowbank (x=50..56, y=36..41)
    c.ellipse(53.0, 39.0, 3.0, 2.2, til[2])
    c.ellipse(53.0, 38.8, 2.4, 1.7, whi[5])
    c.px(52, 38, whi[6])
    c.px(51, 38, whi[6])
    c.px(51, 39, red[3])  # red nanten berry eye
    c.px(53, 37, grn[3])  # green camellia leaf ears
    c.px(54, 37, fol[4])

    return c


# ---------------------------------------------------------------------------
# 3. se-w03-win-yuki (4x4 = 64x64, Class B)
# 소나무 눈 무게 지탱하는 유키즈리(눈밧줄)
# Snow-dusted Japanese pine sheltered by a conical umbrella of taut golden yukizuri ropes.
# STRICT RULE: Organic irregular clustered multi-lobed foliage puffs (NEVER smooth lollipop ovals).
# ---------------------------------------------------------------------------
def make_win_yuki() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    asp = R["asphalt"]
    stn = R["stone"]
    mos = R["moss"]
    soi = R["soil"]
    wod = R["wood"]
    dwd = R["darkwood"]
    brk = R["brick"]
    ced = R["cedar"]
    fol = R["foliage"]
    mid = R["midori"]
    grn = R["green"]
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    yel = R["yellow"]
    cha = R["cha"]

    # --- 1) Snowy Garden Mound, Mossy Granite Rock & Root Base (y=50..62) ---
    c.ellipse(32.0, 58.0, 23.0, 4.2, asp[0])
    c.hline(14, 49, 62, asp[1])

    # Irregular multi-lobed snow-covered root mound
    for mx, my, rx, ry in (
        (23.0, 56.5, 9.5, 3.5),
        (33.0, 57.0, 11.5, 3.8),
        (43.0, 56.8, 8.5, 3.2),
    ):
        for y in range(int(my - ry - 1), int(my + ry + 2)):
            for x in range(int(mx - rx - 1), int(mx + rx + 2)):
                dx = (x - mx) / rx
                dy = (y - my) / ry
                if dx * dx + dy * dy <= 1.0:
                    if dy > 0.65:
                        c.px(x, y, til[2])
                    elif dy < -0.15 and dx < 0.35:
                        c.px(x, y, whi[6])
                    elif dy < 0.3:
                        c.px(x, y, whi[5])
                    else:
                        c.px(x, y, cwh[2])

    # Mossy weathered garden boulder nestled at left base (x=12..23, y=49..58)
    for y in range(50, 58):
        for x in range(13, 23):
            dx = (x - 17.5) / 5.0
            dy = (y - 54.0) / 3.8
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy > 0.8:
                    c.px(x, y, stn[0])
                elif y <= 52:
                    c.px(x, y, whi[6] if x < 19 else cwh[3])  # snow cap on boulder
                elif (x + y) % 3 == 0 and y < 55:
                    c.px(x, y, mos[2])
                else:
                    c.px(x, y, stn[3] if x < 18 else stn[1])

    # --- 2) Sculptural Crooked Red/Black Pine Trunk, Sweeping Boughs & Wooden Crutch Prop ---
    # Rustic Y-fork timber crutch prop (hoozue) supporting heavy lower-right bough (x=47..50, y=44..58)
    c.vline(48, 46, 57, dwd[1])
    c.vline(49, 46, 57, ced[3])
    c.px(47, 45, ced[4])
    c.px(50, 45, dwd[1])

    # Gnarled S-curved trunk rising from roots (y=27..57)
    trunk_centerline = [
        (30, 56, 4), (29, 54, 4), (28, 52, 4), (28, 50, 3), (27, 48, 3),
        (27, 46, 3), (28, 44, 3), (29, 42, 3), (30, 40, 3), (30, 38, 3),
        (29, 36, 2), (29, 34, 2), (30, 32, 2), (30, 30, 2), (31, 28, 2),
    ]
    for tx, ty, hw in trunk_centerline:
        for yy in range(ty - 1, ty + 2):
            for xx in range(tx - hw, tx + hw + 1):
                if xx == tx - hw or xx == tx + hw:
                    bcol = dwd[0]
                elif xx < tx:
                    bcol = brk[2] if (xx + yy) % 3 == 0 else wod[3]
                elif xx == tx:
                    bcol = wod[2] if yy % 2 == 0 else brk[1]
                else:
                    bcol = dwd[1]
                c.px(xx, yy, bcol)

    # Sweeping horizontal pine branches reaching out to tiered foliage pads
    branches = [
        (28, 45, 13, 43),   # lower-left sweeping bough
        (31, 45, 50, 45),   # lower-right braced bough
        (28, 37, 16, 34),   # mid-left bough
        (31, 38, 46, 35),   # mid-right bough
        (29, 31, 21, 28),   # upper-left bough
        (31, 31, 41, 29),   # upper-right bough
    ]
    for x0, y0, x1, y1 in branches:
        c.line(x0, y0, x1, y1, wod[3])
        c.line(x0, y0 + 1, x1, y1 + 1, dwd[0])

    # --- 3) Organic Irregular Multi-Lobed Pine Needle Pads + Bumpy Snow Cushions ---
    # Helper paints an asymmetric cluster of small sub-puffs + jagged needle tips + top snow pillows
    def paint_pine_cluster(sub_lobes: list[tuple[float, float, float, float]], snow_flag: bool = True) -> None:
        pts: set[tuple[int, int]] = set()
        min_x, max_x, min_y, max_y = 64, 0, 64, 0
        for lx, ly, rx, ry in sub_lobes:
            for y in range(max(0, int(ly - ry - 2)), min(63, int(ly + ry + 3))):
                for x in range(max(0, int(lx - rx - 2)), min(63, int(lx + rx + 3))):
                    dx = (x - lx) / rx
                    dy = (y - ly) / ry
                    # Irregular serrated needle edge modulation so NO lobe is ever a smooth oval
                    jag = 0.14 * math.sin(x * 1.9 + y * 1.1) + 0.09 * math.cos(x * 2.7 - y * 1.7)
                    if dx * dx + dy * dy + jag <= 1.0:
                        pts.add((x, y))
                        min_x, max_x = min(min_x, x), max(max_x, x)
                        min_y, max_y = min(min_y, y), max(max_y, y)

        # Add serrated hanging pine-needle fringe tufts along bottom edge
        fringe: set[tuple[int, int]] = set()
        for (x, y) in list(pts):
            if (x, y + 1) not in pts and (x * 3 + y) % 3 == 0:
                fringe.add((x, y + 1))
                if x % 4 == 1:
                    fringe.add((x, y + 2))
        pts |= fringe

        # First paint crisp multi-toned dark emerald Japanese pine needles
        cx_mid = 0.5 * (min_x + max_x)
        cy_mid = 0.5 * (min_y + max_y)
        for (x, y) in pts:
            is_edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge and y >= cy_mid:
                ncol = fol[0]
            elif y < cy_mid - 1 and x < cx_mid + 3:
                ncol = fol[4] if (x + y) % 2 == 0 else grn[3]
            elif y < cy_mid + 1:
                ncol = fol[3] if (x * 2 + y) % 3 != 0 else mid[3]
            else:
                ncol = fol[1] if (x + y) % 2 == 0 else mid[1]
            c.px(x, y, ncol)

        if not snow_flag:
            return

        # Drape irregular scalloped snow cushions ONLY across upper sub-lobe crests (letting jagged pine needles show below!)
        for lx, ly, rx, ry in sub_lobes:
            for x in range(int(lx - rx), int(lx + rx + 1)):
                # Find highest pixel of this column inside cluster near this lobe
                rel = abs(x - lx) / max(1.0, rx)
                if rel > 0.88:
                    continue
                y_top = None
                for yy in range(max(0, int(ly - ry - 2)), int(ly + 2)):
                    if (x, yy) in pts:
                        y_top = yy
                        break
                if y_top is None:
                    continue
                snow_d = 2 + (1 if rel < 0.48 and (x % 3 != 0) else 0)
                for sd in range(snow_d):
                    sy = y_top + sd
                    if (x, sy) not in pts:
                        continue
                    if sd == 0:
                        sc = whi[6] if x <= cx_mid + 2 else whi[5]
                    elif sd == 1 and snow_d == 3:
                        sc = whi[5] if x <= cx_mid else cwh[4]
                    else:
                        sc = cwh[3] if x < cx_mid else til[5]
                    c.px(x, sy, sc)

    # 7 distinct tiered, asymmetric, multi-lobed pine bough pads
    # Back-center foliage pad
    paint_pine_cluster([(26, 34, 4.0, 2.5), (31, 33, 4.5, 2.6), (36, 34, 3.8, 2.4)], snow_flag=True)
    # Lower-left sweeping multi-lobed pad (x=6..23, y=39..47)
    paint_pine_cluster([
        (9, 43, 3.4, 2.3), (13, 41, 4.2, 2.6), (17, 42, 4.0, 2.5),
        (21, 43, 3.3, 2.2), (14, 44, 3.8, 2.2),
    ])
    # Lower-right braced multi-lobed pad (x=39..57, y=40..48)
    paint_pine_cluster([
        (42, 43, 3.6, 2.4), (46, 42, 4.3, 2.7), (51, 43, 4.0, 2.5),
        (54, 45, 3.0, 2.1), (48, 45, 3.8, 2.2),
    ])
    # Mid-left multi-lobed pad (x=11..26, y=30..37)
    paint_pine_cluster([
        (13, 34, 3.3, 2.2), (17, 32, 4.2, 2.6), (21, 33, 3.8, 2.4), (24, 34, 2.8, 2.0),
    ])
    # Mid-right multi-lobed pad (x=36..52, y=31..38)
    paint_pine_cluster([
        (39, 34, 3.4, 2.2), (43, 33, 4.2, 2.6), (48, 34, 3.6, 2.4), (45, 36, 3.2, 2.0),
    ])
    # Front-center layered pad (x=21..38, y=40..47)
    paint_pine_cluster([
        (24, 43, 3.5, 2.3), (28, 42, 4.2, 2.5), (33, 43, 3.8, 2.4), (36, 44, 2.8, 2.0),
    ])
    # Upper crown multi-lobed pad (x=19..43, y=22..29)
    paint_pine_cluster([
        (22, 26, 3.3, 2.2), (26, 24, 4.2, 2.6), (31, 23, 4.4, 2.7),
        (36, 24, 4.0, 2.5), (40, 26, 3.1, 2.1),
    ])

    # --- 4) Tall Central Shinchu Cedar Pole, Straw Warabocchi Finial & Taut Golden Yukizuri Ropes ---
    # Central peeled-cedar mast passing cleanly up through crown to apex (x=31..32, y=4..54)
    for y in range(6, 54):
        # Let front center pad overlap lower pole slightly at y=41..45 for authentic 3D depth
        if 41 <= y <= 45:
            continue
        c.px(31, y, ced[5] if y < 24 else ced[4])
        c.px(32, y, wod[3] if y < 24 else dwd[2])

    # Mid-cone horizontal bamboo spreader hoop (ring at y=16..18, x=24..39)
    for hx in range(25, 39):
        hy = 17 + (1 if 28 <= hx <= 35 else 0)
        c.px(hx, hy, cha[5] if hx < 33 else cha[4])

    # Taut golden hemp/straw yukizuri suspension ropes radiating from apex collar (31..32, 7) to boughs
    rope_anchors = [
        (31, 7, 10, 41, yel[5]),
        (31, 7, 15, 31, yel[4]),
        (31, 7, 18, 41, cha[7]),
        (31, 7, 23, 24, yel[5]),
        (31, 7, 28, 41, cha[6]),
        (32, 7, 36, 42, cha[6]),
        (32, 7, 40, 24, cha[6]),
        (32, 7, 46, 32, cha[5]),
        (32, 7, 52, 41, yel[3]),
    ]
    for rx0, ry0, rx1, ry1, rcol in rope_anchors:
        c.line(rx0, ry0, rx1, ry1, rcol)
        # Small golden straw knot where rope ties onto snow-dusted pine bough
        c.px(rx1, ry1, yel[5])
        c.px(rx1, ry1 + 1, cha[5])

    # Ornamental woven-straw conical apex cap (warabocchi, x=29..34, y=2..8) with snow tuft
    c.rect(30, 5, 33, 8, cha[5])
    c.hline(29, 34, 7, yel[4])
    c.hline(29, 34, 8, cha[3])
    c.hline(30, 33, 4, yel[5])
    c.hline(31, 32, 3, whi[6])
    c.px(31, 2, whi[6])

    return c


# ---------------------------------------------------------------------------
# 4. se-w03-win-fenc (4x2 = 64x32, Class A)
# 눈 소복이 쌓인 대나무 정원 담장
# Split-bamboo garden fence capped with crisp sculpted pillows of fresh white winter snow.
# ---------------------------------------------------------------------------
def make_win_fenc() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    asp = R["asphalt"]
    stn = R["stone"]
    mos = R["moss"]
    dwd = R["darkwood"]
    wod = R["wood"]
    kur = R["kuro"]
    mid = R["midori"]
    yel = R["yellow"]
    cha = R["cha"]
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    gls = R["glass"]
    fol = R["foliage"]
    red = R["red"]

    # Ground contact shadow along fence footprint (x=2..61, y=29..30)
    c.rect(3, 29, 60, 30, asp[0])
    c.hline(6, 57, 31, asp[1])

    # --- 1) Weathered Granite Foundation Curb (y=24..28) ---
    c.rect(3, 24, 60, 28, stn[0])
    for x in range(4, 60):
        joint = (x in (16, 29, 43))
        if joint:
            c.vline(x, 25, 28, stn[0])
        else:
            c.px(x, 25, stn[3] if x % 5 != 0 else mos[2])
            c.px(x, 26, stn[2])
            c.px(x, 27, stn[1])

    # --- 2) Split-Bamboo Kenninji-gaki Lattice Bays & Three Charred Cedar Posts (y=8..25) ---
    # Two split-bamboo bays: x=7..29 and x=34..56
    for bx0, bx1 in ((7, 29), (34, 56)):
        c.rect(bx0, 8, bx1, 25, mid[0])
        for x in range(bx0, bx1 + 1):
            culm_idx = (x - bx0) % 3
            for y in range(9, 25):
                if culm_idx == 2:
                    # Crisp vertical split-bamboo seam groove
                    bcol = mid[1] if y % 5 != 0 else dwd[1]
                elif culm_idx == 0:
                    # Sunlit left ridge of bamboo culm (weathered green-gold)
                    if (x // 3) % 3 == 0:
                        bcol = yel[3] if y < 17 else yel[2]
                    else:
                        bcol = mid[5] if y < 16 else mid[4]
                else:
                    if (x // 3) % 3 == 0:
                        bcol = cha[5] if y < 17 else cha[4]
                    else:
                        bcol = mid[4] if y < 18 else mid[3]
                # Subtle horizontal bamboo node ring
                if (y + (x // 3) * 2) % 7 == 0 and culm_idx != 2:
                    bcol = mid[6] if culm_idx == 0 else mid[2]
                c.px(x, y, bcol)

        # Three horizontal half-round golden-bamboo cross-rails (osae-buchi) at y=12..13, 18..19, 23..24
        for ry in (12, 18, 23):
            c.hline(bx0, bx1, ry, yel[4])
            c.hline(bx0, bx1, ry + 1, cha[4])
            # Black palm-twine (shuro-nawa) X-lashings along each cross-rail
            for kx in range(bx0 + 3, bx1 - 1, 6):
                c.rect(kx, ry, kx + 1, ry + 1, kur[0])
                c.px(kx, ry, kur[2])

    # Three sturdy dark-cedar fence posts: left (3..6), center (30..33), right (57..60)
    for px0 in (3, 30, 57):
        c.rect(px0, 7, px0 + 3, 27, dwd[0])
        c.vline(px0 + 1, 8, 26, wod[4])
        c.vline(px0 + 2, 8, 26, wod[2])
        c.px(px0 + 1, 13, kur[0])
        c.px(px0 + 1, 19, kur[0])

    # --- 3) Crisp Sculpted Pillows of Fresh White Winter Snow Capping Posts & Top Ridge (y=3..11) ---
    for x in range(2, 62):
        # Extra plump snow caps atop the three posts, gently scalloped snow cushions over the two bays
        on_post = (2 <= x <= 7) or (29 <= x <= 34) or (56 <= x <= 61)
        if on_post:
            y_top = 3 if x not in (2, 7, 29, 34, 56, 61) else 4
            y_bot = 9
        else:
            wave = math.sin((x - 7) * 0.35)
            y_top = 4 if wave > -0.2 else 5
            y_bot = 9 + (1 if wave > 0.35 else 0)

        for y in range(y_top, y_bot + 1):
            if y == y_top:
                sc = cwh[0] if x in (2, 61) else whi[6]
            elif y == y_top + 1:
                sc = whi[6]
            elif y <= y_bot - 2:
                sc = whi[5] if (x + y) % 4 != 0 else cwh[4]
            elif y == y_bot - 1:
                sc = cwh[3] if x < 46 else til[5]
            else:
                sc = til[4] if on_post else cwh[1]
            c.px(x, y, sc)
    c.vline(2, 5, 8, cwh[1])
    c.vline(61, 5, 8, til[2])

    # Delicate tiny glistening icicles hanging beneath snow ridge
    for ix, ilen in ((12, 2), (22, 1), (39, 2), (49, 1)):
        c.px(ix, 10, whi[6])
        c.px(ix, 11, gls[6])
        if ilen == 2:
            c.px(ix, 12, gls[5])

    # --- 4) Uneven Winter Snowdrifts Banked Along Bottom Base + Red Camellia Sprig ---
    for x in range(3, 61):
        drift_h = int(round(1.8 + 1.4 * math.sin(x * 0.28 + 0.6)))
        if 19 <= x <= 25 or 44 <= x <= 49:
            drift_h = 1  # let granite foundation stones peek through naturally!
        y0 = 29 - drift_h
        for y in range(y0, 30):
            if y == y0:
                c.px(x, y, whi[6])
            elif y == 29:
                c.px(x, y, cwh[2])
            else:
                c.px(x, y, whi[5] if x % 3 != 0 else cwh[4])

    # Small winter red camellia (tsubaki) sprig peeking beside left fence post (x=1..6, y=20..26)
    for lx, ly, lc in (
        (2, 23, fol[2]), (3, 22, fol[4]), (4, 23, fol[3]), (2, 24, fol[1]), (5, 24, fol[2]),
        (3, 21, red[4]), (4, 21, red[3]), (3, 20, whi[6]),  # snow-kissed crimson camellia bloom
    ):
        c.px(lx, ly, lc)

    return c


# ---------------------------------------------------------------------------
# 5. se-w03-win-lnt (2x3 = 32x48, Class A)
# 눈 모자 쓴 화강암 유키미 석등롱
# Wide-capped stone garden lantern topped with a soft blanket of snow and warm amber light.
# ---------------------------------------------------------------------------
def make_win_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    asp = R["asphalt"]
    stn = R["stone"]
    mos = R["moss"]
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow & snowy mossy garden stone pad (x=4..27, y=40..46)
    c.ellipse(15.5, 43.0, 11.5, 3.2, asp[0])
    c.hline(7, 24, 46, asp[1])
    for y in range(40, 46):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 42.5) / 2.8
            if dx * dx + dy * dy <= 1.0:
                if y == 45:
                    c.px(x, y, cwh[1])
                elif (x + y) % 5 == 0 and 10 <= x <= 21:
                    c.px(x, y, mos[2])
                elif x < 16 and y <= 42:
                    c.px(x, y, whi[6])
                else:
                    c.px(x, y, whi[5] if y < 44 else cwh[3])

    # Warm amber lantern glow reflected softly on the snow directly beneath the 3 legs
    c.hline(12, 19, 42, cha[7])
    c.hline(13, 18, 41, yel[5])

    # --- 1) Three Curved Granite Yukimi-doro Legs (Ashi, y=33..44) ---
    # Left curved leg (x=6..11, y=33..43)
    left_leg = [
        (9, 34, stn[0]), (10, 34, stn[3]), (11, 34, cha[5]),
        (8, 35, stn[0]), (9, 35, stn[4]), (10, 35, stn[3]), (11, 35, cha[5]),
        (7, 36, stn[0]), (8, 36, stn[4]), (9, 36, stn[2]), (10, 36, stn[0]),
        (7, 37, stn[0]), (8, 37, stn[4]), (9, 37, stn[2]),
        (6, 38, stn[0]), (7, 38, stn[4]), (8, 38, stn[2]), (9, 38, stn[0]),
        (6, 39, stn[0]), (7, 39, stn[3]), (8, 39, stn[1]),
        (6, 40, stn[0]), (7, 40, whi[6]), (8, 40, stn[2]),
        (6, 41, stn[0]), (7, 41, stn[3]), (8, 41, stn[0]),
        (6, 42, stn[1]), (7, 42, stn[2]),
    ]
    # Right curved leg (x=20..25, y=33..43)
    right_leg = [
        (20, 34, cha[5]), (21, 34, stn[2]), (22, 34, stn[0]),
        (20, 35, cha[4]), (21, 35, stn[2]), (22, 35, stn[1]), (23, 35, stn[0]),
        (21, 36, stn[0]), (22, 36, stn[2]), (23, 36, stn[1]), (24, 36, stn[0]),
        (22, 37, stn[2]), (23, 37, stn[1]), (24, 37, stn[0]),
        (22, 38, stn[0]), (23, 38, stn[2]), (24, 38, stn[1]), (25, 38, stn[0]),
        (23, 39, stn[2]), (24, 39, stn[1]), (25, 39, stn[0]),
        (23, 40, stn[1]), (24, 40, cwh[4]), (25, 40, stn[0]),
        (23, 41, stn[0]), (24, 41, stn[1]), (25, 41, stn[0]),
        (24, 42, stn[1]), (25, 42, stn[0]),
    ]
    for lx, ly, lc in left_leg + right_leg:
        c.px(lx, ly, lc)

    # Center-front sculpted granite leg (x=14..17, y=34..44)
    c.rect(14, 34, 17, 43, stn[0])
    c.vline(15, 34, 42, stn[4])
    c.vline(16, 34, 42, stn[2])
    c.hline(14, 17, 43, stn[1])

    # --- 2) Carved Hexagonal Granite Middle Platform (Chudai, x=6..25, y=29..34) ---
    c.rect(7, 29, 24, 33, stn[0])
    c.rect(6, 30, 25, 32, stn[0])
    c.hline(7, 24, 30, stn[4])
    c.hline(7, 17, 30, stn[5])
    c.hline(7, 24, 31, stn[3])
    c.hline(8, 23, 32, stn[2])
    # Tiny snow tufts resting on protruding left & right tips of chudai
    c.hline(6, 8, 29, whi[6])
    c.hline(23, 25, 29, whi[5])

    # --- 3) Hexagonal Stone Firebox (Hibukuro) Glowing Warm Amber (x=9..22, y=19..29) ---
    c.rect(9, 19, 22, 29, stn[0])
    # Carved stone corner & center mullions
    c.vline(10, 20, 28, stn[4])
    c.vline(15, 20, 28, stn[3])
    c.vline(16, 20, 28, stn[2])
    c.vline(21, 20, 28, stn[1])
    c.hline(10, 21, 20, cha[5])  # warm eave light on upper firebox trim
    c.hline(10, 21, 28, cha[6])  # warm sill glow

    # Left & right glowing lattice windows (x=11..14 and x=17..20, y=21..27)
    for wx0, wx1 in ((11, 14), (17, 20)):
        for wy in range(21, 28):
            for wx in range(wx0, wx1 + 1):
                if wy in (23, 24) and wx in (wx0 + 1, wx0 + 2):
                    wcol = whi[6] if wy == 24 and wx == wx0 + 1 else yel[5]
                elif wy in (22, 25):
                    wcol = org[5]
                else:
                    wcol = org[4]
                c.px(wx, wy, wcol)
        # Delicate red-brown wooden shoji lattice crossbar inside firebox window
        c.hline(wx0, wx1, 24, org[3])
        c.px(wx0 + 1, 24, yel[5])

    # --- 4) Wide Hexagonal Umbrella Roof (Kasa) Blanket of Fresh Winter Snow (x=2..29, y=2..19) ---
    # Carved granite underside eave & upturned warabi-te corner scrolls (y=15..19)
    c.rect(3, 16, 28, 18, stn[0])
    c.hline(5, 26, 19, stn[0])
    c.hline(4, 27, 17, stn[2])
    c.hline(9, 22, 18, cha[5])   # warm golden bounce light under stone eave!
    c.px(2, 15, stn[0])
    c.px(2, 16, stn[3])
    c.px(29, 15, stn[0])
    c.px(29, 16, stn[1])

    # Thick, soft, sculpted 3/4 blanket of snow (yuki-boshi) covering wide umbrella roof (y=6..17)
    for y in range(6, 18):
        # Umbrella dome width grows smoothly from apex (y=6, half_w=4) to wide rim (y=15, half_w=13.5)
        if y <= 15:
            t = (y - 6) / 9.0
            hw = 3.5 + 10.3 * (t ** 0.78)
        else:
            # Scalloped overhanging front snow lip at y=16..17
            hw = 13.0 if y == 16 else 11.2
        xl = max(2, int(round(15.5 - hw)))
        xr = min(29, int(round(15.5 + hw)))

        for x in range(xl, xr + 1):
            if y >= 16:
                # Gently scalloped overhanging snow cushion edge
                scallop = (x % 6 in (0, 5))
                if y == 17 and scallop:
                    continue
            if x == xl or x == xr or y == 6:
                sc = cwh[0] if x <= 16 else til[2]
            else:
                nx = (x - 15.5) / max(1.0, hw)
                ny = (y - 11.0) / 6.0
                illum = -0.62 * nx - 0.50 * ny
                if y == 17 or (y == 16 and (x % 6 in (0, 5))):
                    sc = cwh[2] if x < 18 else til[4]
                elif illum > 0.35:
                    sc = whi[6]
                elif illum > 0.02:
                    sc = whi[5]
                elif illum > -0.28:
                    sc = cwh[4]
                else:
                    sc = cwh[3] if y < 14 else til[5]
            c.px(x, y, sc)

    # Top carved stone lotus-bud finial (hoju, x=14..17, y=2..7) with tiny snow cap
    c.rect(14, 4, 17, 7, stn[0])
    c.px(14, 6, stn[4])
    c.px(15, 5, stn[4])
    c.px(16, 5, stn[2])
    c.px(15, 6, stn[3])
    c.px(16, 6, stn[2])
    # Cute tuft of white snow perched on the hoju tip
    c.hline(14, 17, 4, whi[5])
    c.hline(14, 16, 3, whi[6])
    c.px(15, 2, whi[6])

    return c


# ---------------------------------------------------------------------------
# 6. se-w03-win-sled (3x2 = 48x32, Class A)
# 설국 짐 운반 나무 썰매(소리)·짚짐
# Curved-runner wooden winter snow sled piled with wrapped firewood and woven straw bundles.
# ---------------------------------------------------------------------------
def make_win_sled() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    asp = R["asphalt"]
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    yel = R["yellow"]
    strw = R["straw"]
    red = R["red"]

    # Snow runner ruts & ground contact shadow beneath sled (x=2..45, y=24..30)
    c.rect(8, 28, 43, 29, asp[0])
    c.hline(4, 45, 30, cwh[2])
    c.hline(6, 44, 29, whi[5])
    c.rect(10, 26, 42, 28, asp[0])

    # --- 1) Far Runner, Slatted Cedar Sled Bed & Coiled Hemp Pull-Rope ---
    # Far steam-bent wooden runner & upturned front prow (x=5..9, y=13..21)
    far_prow = [
        (6, 13, dwd[1]), (7, 13, cha[5]),
        (5, 14, dwd[1]), (6, 14, cha[4]),
        (5, 15, dwd[0]), (6, 15, wod[3]),
        (6, 16, dwd[0]), (7, 16, wod[3]),
        (7, 17, dwd[0]), (8, 17, wod[2]),
        (8, 18, dwd[0]), (9, 18, wod[2]),
    ]
    for px_x, px_y, pcol in far_prow:
        c.px(px_x, px_y, pcol)

    # Coiled golden hemp pull-rope (hiki-nawa) tied to front runner crossbar & resting on snow (x=1..9, y=17..28)
    c.line(6, 15, 4, 18, cha[5])  # front wooden crossbar linking twin runner horns
    rope_pts = [
        (4, 19, yel[4]), (3, 20, yel[5]), (2, 21, yel[4]), (2, 22, cha[5]),
        (2, 23, yel[4]), (3, 24, yel[5]), (4, 25, cha[6]), (3, 26, yel[4]),
        (2, 27, cha[5]), (3, 28, yel[5]), (4, 28, yel[4]), (5, 28, cha[5]),
        (6, 27, yel[4]), (5, 26, cha[6]),
    ]
    for rx, ry, rc in rope_pts:
        c.px(rx, ry, rc)

    # 3/4 Slatted Cedar Cargo Deck (x=8..44, y=19..24)
    c.rect(8, 19, 44, 24, dwd[0])
    for y in range(20, 24):
        for x in range(9, 44):
            if (x - 9) % 4 == 3:
                c.px(x, y, dwd[1])
            else:
                c.px(x, y, ced[5] if y == 20 else (ced[4] if y == 21 else wod[3]))
    c.hline(8, 44, 23, cha[5])  # crisp front deck rail highlight

    # --- 2) Front-Left Cargo: Lashed Bundle of Split Firewood Logs (Maki, x=10..26, y=9..21) ---
    # Stacked logs extending left-front (cut end-grain faces at x=10..14) to right (bark barrels x=15..25)
    log_ends = [
        (11, 17, 2.0, 1.8),
        (15, 18, 2.1, 1.8),
        (19, 18, 2.0, 1.8),
        (13, 14, 2.1, 1.8),
        (17, 14, 2.1, 1.8),
        (15, 11, 2.0, 1.7),
    ]
    # First draw dark fissured bark log barrels projecting back-right (x=13..25, y=10..20)
    for lx, ly, _, _ in log_ends:
        for seg in range(1, 8):
            bx = lx + seg
            by = ly - (seg // 3)
            c.px(bx, by - 1, wod[4] if seg < 4 else wod[3])
            c.px(bx, by, wod[2])
            c.px(bx, by + 1, dwd[1])
            c.px(bx, by - 2, dwd[0])
    # Braided crimson & hemp binding strap cinching firewood bundle tight (x=18..22, y=10..20)
    for sy in range(10, 20):
        sx = 19 + (sy - 10) // 4
        c.px(sx, sy, red[3] if sy < 16 else red[2])
        c.px(sx + 1, sy, yel[4] if sy % 2 == 0 else red[1])
    # Crisp pale golden-cedar cut end-grain faces on front-left of each split log
    for lx, ly, rx, ry in log_ends:
        c.ellipse(lx, ly, rx + 0.5, ry + 0.5, dwd[0])
        c.ellipse(lx, ly, rx - 0.2, ry - 0.2, ced[5])
        c.px(int(lx) - 1, int(ly) - 1, cha[7])
        c.px(int(lx), int(ly), wod[4])  # heartwood pith dot

    # Light snow dusting atop firewood bundle (x=13..21, y=9..11)
    c.hline(14, 19, 9, whi[6])
    c.hline(13, 20, 10, whi[5])
    c.px(18, 11, cwh[3])

    # --- 3) Rear-Right Cargo: Stacked Woven Straw Bundles / Bales (Tawara, x=24..43, y=4..21) ---
    def draw_straw_bale(x0: int, y0: int, x1: int, y1: int) -> None:
        c.rect(x0, y0, x1, y1, dwd[0])
        c.px(x0, y0, None)
        c.px(x1, y0, None)
        c.px(x0, y1, None)
        c.px(x1, y1, None)
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                # Left circular woven straw end-cap (x0+1..x0+3)
                if x <= x0 + 3:
                    col = yel[4] if (x + y) % 2 == 0 else strw[4]
                else:
                    # Horizontal braided straw plaiting + 3 vertical dark twine cinch bands
                    if x in (x0 + 6, x0 + 11, x1 - 3):
                        col = dwd[2] if y > (y0 + y1) // 2 else cha[3]
                    elif y <= y0 + 2:
                        col = yel[5] if (x + y) % 2 == 0 else cha[7]
                    elif y <= (y0 + y1) // 2 + 1:
                        col = yel[4] if (x + y) % 2 == 0 else cha[6]
                    else:
                        col = cha[5] if (x + y) % 2 == 0 else yel[2]
                c.px(x, y, col)

    # Lower hefty straw bale (x=25..43, y=12..21) & upper stacked straw bale (x=24..40, y=5..13)
    draw_straw_bale(25, 12, 43, 21)
    draw_straw_bale(24, 5, 40, 13)

    # Crisp fresh snow cushion resting on top of the upper & rear straw bales
    for sx in range(25, 40):
        c.px(sx, 4 if 27 <= sx <= 36 else 5, whi[6])
        c.px(sx, 5 if 27 <= sx <= 36 else 6, whi[5] if sx < 35 else cwh[4])
        if 28 <= sx <= 34:
            c.px(sx, 6, cwh[3])
    c.hline(39, 42, 12, whi[6])
    c.hline(40, 42, 13, cwh[3])

    # --- 4) Near Steam-Bent Wooden Sled Runner, Iron Shoe & Stanchion Struts (x=3..44, y=15..28) ---
    # 4 sturdy vertical stanchion struts (tsuka) connecting runner to deck
    for sx in (12, 21, 31, 40):
        c.rect(sx, 24, sx + 2, 26, dwd[0])
        c.px(sx + 1, 24, cha[5])
        c.px(sx + 1, 25, wod[3])

    # Horizontal main beam of near runner (x=9..43, y=26..28) with steel bottom shoe
    c.hline(9, 43, 26, cha[6])
    c.hline(9, 43, 27, wod[3])
    c.hline(10, 42, 28, stl[3])
    c.px(43, 26, cha[5])
    c.px(44, 25, cha[6])  # slight rear runner kick-up

    # Graceful upturned front horn of near runner curving from (9, 27) up to (3, 16)
    near_prow = [
        (8, 26, cha[6]), (8, 27, dwd[0]), (7, 25, cha[6]), (7, 26, wod[3]), (7, 27, stl[2]),
        (6, 24, cha[6]), (6, 25, wod[3]), (5, 22, cha[6]), (5, 23, cha[5]), (6, 23, dwd[0]),
        (4, 20, cha[6]), (4, 21, cha[5]), (5, 21, dwd[0]),
        (3, 18, cha[7]), (4, 18, wod[3]), (3, 19, cha[5]), (4, 19, dwd[0]),
        (3, 16, whi[6]), (4, 16, cha[7]), (3, 17, cha[7]), (4, 17, dwd[1]),
    ]
    for px_x, px_y, pcol in near_prow:
        c.px(px_x, px_y, pcol)

    return c


# ---------------------------------------------------------------------------
# 7. se-w03-win-man (2x2 = 32x32, Class A)
# 대나무 빗자루 든 귀여운 일본 눈토끼·눈사람
# Two-tiered Japanese yukidaruma snowman wearing a red cloth scarf and bamboo broom.
# ---------------------------------------------------------------------------
def make_win_man() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    til = R["tile"]
    kur = R["kuro"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    pnk = R["pink"]
    yel = R["yellow"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    grn = R["green"]
    fol = R["foliage"]

    # Snowy ground pad & contact shadow (x=2..29, y=24..30)
    c.ellipse(15.5, 27.5, 13.0, 3.0, asp[0])
    c.hline(6, 25, 30, asp[1])
    for y in range(24, 30):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.5
            dy = (y - 26.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                if y == 29:
                    c.px(x, y, cwh[1])
                elif x < 16 and y <= 26:
                    c.px(x, y, whi[6])
                else:
                    c.px(x, y, whi[5] if y < 28 else cwh[3])

    # --- 1) Plump Two-Tiered Japanese Yukidaruma Snowman (cx=14, y=4..27) ---
    def draw_snowball(cx: float, cy: float, rx: float, ry: float) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                r2 = dx * dx + dy * dy
                if r2 <= 1.0:
                    if r2 > 0.80:
                        sc = cwh[0] if (dx + dy < 0.0) else til[2]
                    else:
                        illum = -0.62 * dx - 0.58 * dy
                        if illum > 0.25:
                            sc = whi[6]
                        elif illum > -0.10:
                            sc = whi[5]
                        elif illum > -0.40:
                            sc = cwh[4]
                        else:
                            sc = cwh[2] if dy < 0.5 else til[5]
                    c.px(x, y, sc)

    # Lower plump belly snowball (cx=13.8, cy=20.5, rx=7.2, ry=6.3)
    draw_snowball(13.8, 20.5, 7.2, 6.3)
    # Upper round head snowball (cx=13.8, cy=10.2, rx=5.5, ry=5.0)
    draw_snowball(13.8, 10.2, 5.5, 5.0)

    # Two black-charcoal belly buttons
    c.rect(13, 19, 14, 19, kur[0])
    c.rect(13, 22, 14, 22, kur[0])

    # Expressive charcoal eyes, cute orange nose & rosy winter cheeks on head
    c.px(11, 9, kur[0])
    c.px(16, 9, kur[0])
    c.px(10, 11, pnk[4])
    c.px(17, 11, pnk[4])
    c.px(13, 10, org[5])
    c.px(14, 10, org[4])
    # Tiny snow-dusted upside-down red wooden mini-cap / hair tuft accent? Keep pure classic snow head with cute snow-puff crest!
    c.hline(12, 15, 5, whi[6])

    # --- 2) Snug Vibrant Crimson Cloth Scarf & Hanging Knotted Tail (y=13..21) ---
    for x in range(9, 19):
        sy = 14 if 10 <= x <= 17 else 13
        c.px(x, sy, red[4] if x < 14 else red[3])
        c.px(x, sy + 1, red[3] if x < 15 else red[2])
        c.px(x, sy + 2, mapl[1])
    # Plump scarf knot & fluttering crimson tail on front-right (x=15..19, y=15..21)
    c.rect(15, 15, 17, 17, red[3])
    c.px(16, 15, red[4])
    for ty, tx in ((18, 16), (19, 16), (20, 17)):
        c.px(tx, ty, red[3])
        c.px(tx + 1, ty, red[2])
        c.px(tx + 2, ty, mapl[0])
    c.px(17, 21, red[4])  # tassel fringe tip
    c.px(18, 21, crm[5])

    # Small crooked right twig arm waving gently (x=20..23, y=16..18)
    c.line(20, 18, 23, 16, wod[2])
    c.px(23, 15, wod[3])
    c.px(24, 17, wod[2])

    # --- 3) Rustic Bamboo Twig Broom (Take-boki) Held at Left Side (x=2..8, y=3..27) ---
    # Left twig arm holding bamboo broom pole
    c.line(7, 18, 5, 17, wod[2])
    # Slender golden-green bamboo pole (x=5..6, y=12..27)
    for by in range(12, 28):
        bx = 5 + (by - 12) // 8
        c.px(bx, by, yel[4] if by % 4 != 0 else cha[4])
        c.px(bx + 1, by, dwd[1])
    # Splayed dark bamboo-twig brush head at top (x=2..8, y=3..12) bound with twin golden straw bands
    twig_rays = [
        (5, 11, 2, 5, wod[3]),
        (5, 11, 3, 4, cha[4]),
        (5, 11, 5, 3, wod[4]),
        (6, 11, 6, 4, wod[2]),
        (6, 11, 8, 5, dwd[2]),
        (5, 10, 2, 7, dwd[2]),
        (6, 10, 8, 7, wod[3]),
    ]
    for x0, y0, x1, y1, tcol in twig_rays:
        c.line(x0, y0, x1, y1, tcol)
    # Braided golden straw binding rings around twig bundle neck (y=10..12)
    c.hline(4, 6, 10, yel[5])
    c.hline(4, 6, 11, cha[5])
    # Little puff of white snow perched on the broom bristles
    c.px(3, 4, whi[6])
    c.px(4, 3, whi[6])
    c.px(5, 3, whi[5])

    # --- 4) Cute Japanese Yuki-Usagi (Snow Rabbit) Nestled at Right Front (x=20..28, y=21..27) ---
    c.ellipse(24.2, 24.8, 3.8, 2.6, til[2])
    c.ellipse(24.0, 24.6, 3.1, 2.0, whi[5])
    c.rect(22, 23, 24, 24, whi[6])
    c.px(28, 25, whi[6])  # fluffy round bunny tail
    # Two bright red nanten-berry eyes & two green camellia-leaf ears
    c.px(21, 24, red[3])
    c.px(22, 25, red[4])
    c.hline(23, 25, 22, grn[3])
    c.hline(24, 26, 23, fol[4])

    return c


# ---------------------------------------------------------------------------
# 8. se-w03-win-braz (2x2 = 32x32, Class A)
# 겨울 현관 숯불 피우는 도자기 히바치·주전자
# Glazed blue-and-white ceramic hibachi warming an iron kettle beside glowing red charcoal.
# ---------------------------------------------------------------------------
def make_win_braz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    whi = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    blu = R["blue"]
    nav = R["navy"]
    strw = R["straw"]
    stn = R["stone"]
    red = R["red"]
    mapl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    kur = R["kuro"]
    stl = R["steel"]

    # Ground contact shadow & dark polished keyaki wood hearth board (x=3..28, y=24..30)
    c.rect(4, 29, 27, 30, asp[0])
    c.rect(3, 24, 28, 28, dwd[0])
    c.px(3, 24, None)
    c.px(28, 24, None)
    c.rect(4, 25, 27, 26, wod[3])
    c.hline(4, 25, 25, cha[4])
    c.hline(4, 27, 27, dwd[2])

    # Pair of slender brass fire-chopsticks (hibashi) resting on front-right board edge (x=20..27, y=25..27)
    c.line(21, 25, 27, 26, cha[7])
    c.line(20, 26, 26, 27, cha[6])

    # --- 1) Barrel-Shaped Glazed Blue-and-White Sometsuke Porcelain Hibachi (x=5..25, y=11..26) ---
    for y in range(12, 27):
        # Graceful curved porcelain barrel profile
        t = (y - 19.0) / 7.5
        hw = 9.8 - 1.5 * (t * t)
        xl = int(round(15.0 - hw))
        xr = int(round(15.0 + hw))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 26:
                c.px(x, y, nav[0] if x < 18 else til[1])
                continue
            # Cylindrical top-left glossy porcelain lighting
            nx = (x - 15.0) / hw
            if nx < -0.45:
                base_c = whi[6]
            elif nx < 0.15:
                base_c = whi[5]
            elif nx < 0.58:
                base_c = cwh[4]
            else:
                base_c = cwh[2]

            # Hand-painted cobalt-blue Edo sometsuke bands & pine/wave scroll motif
            if y in (17, 24):
                col = blu[3] if nx < 0.2 else nav[2]
            elif 19 <= y <= 22:
                # Crisp cobalt blue wave/arabesque porcelain pattern
                pat = ((x + y) % 4 == 0) or (y == 20 and x % 4 == 1) or (y == 21 and x % 4 == 3)
                if pat:
                    col = blu[3] if nx < -0.1 else (blu[2] if nx < 0.45 else nav[2])
                else:
                    col = base_c
            else:
                col = base_c

            # Glossy vertical white specular gleam on left porcelain curve
            if x == xl + 2 and 16 <= y <= 23 and y not in (17, 24):
                col = whi[6]
            c.px(x, y, col)

    # --- 2) 3/4 Open Glazed Ceramic Rim, Fine Kiln Ash & Glowing Red Charcoal Bed (x=6..24, y=10..16) ---
    c.ellipse(15.0, 13.5, 9.0, 3.0, nav[1])
    c.ellipse(15.0, 13.5, 8.2, 2.4, whi[6])
    # Inner ash bowl (fine warm-grey hai wood ash)
    c.ellipse(15.0, 13.7, 7.0, 1.9, strw[4])
    c.hline(9, 21, 13, stn[5])

    # Glowing fiery red-orange Bincho-tan charcoal embers visible beside & beneath kettle (x=10..21, y=12..15)
    charcoal_pts = [
        (16, 13, red[3]), (17, 13, org[5]), (18, 13, yel[5]), (19, 13, org[4]), (20, 13, mapl[2]),
        (15, 14, org[5]), (16, 14, yel[5]), (17, 14, org[5]), (18, 14, red[4]), (19, 14, org[4]), (20, 14, red[2]),
        (11, 14, org[4]), (12, 14, yel[5]), (13, 14, org[5]), (14, 14, red[3]),
        (17, 12, mapl[3]), (18, 12, org[4]), (19, 12, kur[1]),  # half-burned black charcoal tip
    ]
    for cx_c, cy_c, ccol in charcoal_pts:
        c.px(cx_c, cy_c, ccol)
    # Iron trivet leg (gotoku) peeking out of coals at x=18, y=12..14
    c.vline(17, 12, 13, kur[1])

    # --- 3) Cast-Iron Tetsubin Kettle Warming Over Left-Center Coals + White Steam (x=6..18, y=3..14) ---
    # Squat cast-iron hobnail (arare) kettle body (x=9..17, y=7..13)
    c.ellipse(13.0, 10.5, 4.6, 3.1, kur[0])
    for ky in range(8, 13):
        for kx in range(9, 18):
            dx = (kx - 13.0) / 4.2
            dy = (ky - 10.5) / 2.6
            if dx * dx + dy * dy <= 1.0:
                if ky == 12:
                    # Warm orange charcoal firelight bouncing off iron kettle belly!
                    kcol = org[4] if kx in (13, 14, 15) else mapl[2]
                elif dx < -0.2 and (kx + ky) % 2 == 0:
                    kcol = stl[4]  # arare hobnail iron highlight
                elif dx < 0.25:
                    kcol = kur[3] if (kx + ky) % 2 == 0 else kur[2]
                else:
                    kcol = kur[1]
                c.px(kx, ky, kcol)

    # Bronze kettle lid & tiny brass knob (x=11..15, y=7..8)
    c.hline(11, 15, 8, cha[5])
    c.px(13, 7, cha[7])

    # Arched black-iron bail handle (tsuru) curving overhead (x=10..16, y=3..8)
    handle_pts = [
        (10, 8, kur[1]), (10, 6, kur[2]), (10, 5, stl[3]), (11, 4, stl[3]),
        (12, 3, stl[4]), (13, 3, kur[2]), (14, 3, kur[2]),
        (15, 4, kur[1]), (16, 5, kur[1]), (16, 6, kur[0]), (16, 8, kur[0]),
    ]
    for hx, hy, hc in handle_pts:
        c.px(hx, hy, hc)

    # Short curved cast-iron spout on left (x=7..9, y=9..11) + curling white winter steam (x=5..7, y=2..8)
    c.px(8, 10, kur[2])
    c.px(8, 11, kur[0])
    c.px(7, 9, stl[3])
    c.px(7, 10, kur[1])
    for sx, sy, scol in ((6, 7, whi[6]), (5, 6, whi[5]), (6, 5, cwh[4]), (7, 4, whi[6]), (6, 2, whi[5])):
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 9. se-w03-win-boot (2x2 = 32x32, Class A)
# 눈길용 짚장화(와라구쓰)·설피 걸이
# Rustic entry rack holding braided straw snow-boots and bentwood snowshoes.
# ---------------------------------------------------------------------------
def make_win_boot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    whi = R["white"]
    cwh = R["coolwhite"]

    # Ground contact shadow beneath rustic cedar genkan rack
    c.rect(4, 28, 27, 29, asp[0])
    c.hline(6, 25, 30, asp[1])

    # --- 1) Rustic Cedar Entry Rack Frame & Snow-Drip Bottom Shelf (x=3..28, y=3..28) ---
    # Bottom slatted wooden drip shelf (x=4..27, y=22..28)
    c.rect(4, 22, 27, 27, dwd[0])
    for y in range(23, 27):
        for x in range(5, 27):
            if (x - 5) % 4 == 3:
                c.px(x, y, dwd[1])
            else:
                c.px(x, y, ced[4] if y <= 24 else wod[3])
    c.hline(4, 27, 26, cha[5])  # front shelf arris
    # Legs at 4 corners
    c.rect(4, 27, 6, 28, dwd[0])
    c.rect(25, 27, 27, 28, dwd[0])

    # Small patches of melted white snow dripped onto wooden slats under boots/snowshoes
    c.hline(7, 10, 26, whi[5])
    c.px(8, 25, whi[6])
    c.hline(19, 23, 25, cwh[4])
    c.px(21, 24, whi[6])

    # Twin stout upright cedar side posts (x=4..6 and x=25..27, y=3..27) + upper & middle crossbars
    for px0 in (4, 25):
        c.rect(px0, 3, px0 + 2, 27, dwd[0])
        c.vline(px0 + 1, 4, 26, wod[4] if px0 == 4 else wod[3])
        c.px(px0 + 1, 3, ced[5])
    # Top peg rail (y=5..7) & middle brace rail (y=14..15)
    c.rect(6, 5, 25, 7, dwd[0])
    c.hline(7, 24, 6, wod[4])
    c.rect(6, 14, 25, 15, dwd[1])
    c.hline(7, 24, 14, wod[3])

    # --- 2) Pair of Braided Golden Straw Snow-Boots (Waragutsu / Fukagutsu, x=6..18, y=15..26) ---
    def draw_straw_boot(bx: int, by: int) -> None:
        # Ankle shaft (bx+2..bx+5, by..by+6) + snow-frosted foot (bx..bx+5, by+6..by+10)
        c.rect(bx + 2, by, bx + 5, by + 7, dwd[0])
        c.rect(bx, by + 6, bx + 5, by + 10, dwd[0])
        c.px(bx, by + 6, None)
        # Braided golden rice-straw shaft & vamp plaiting
        for yy in range(by + 1, by + 10):
            x_start = bx + 3 if yy < by + 6 else bx + 1
            for xx in range(x_start, bx + 5):
                plait = (xx + yy) % 2 == 0
                if yy == by + 1:
                    sc = yel[5]
                elif yy == by + 3:
                    # Snug crimson cloth ankle tie cord!
                    sc = red[4] if xx == x_start else red[3]
                elif yy >= by + 9:
                    sc = cha[4]
                else:
                    sc = yel[4] if plait else cha[6]
                c.px(xx, yy, sc)
        # Cute red bow knot at front of ankle & crisp white snow clinging to boot toe
        c.px(bx + 2, by + 3, red[4])
        c.px(bx + 1, by + 7, whi[6])
        c.px(bx + 2, by + 7, whi[5])
        c.px(bx + 1, by + 9, whi[6])

    draw_straw_boot(6, 15)
    draw_straw_boot(12, 15)

    # --- 3) Pair of Oval Bentwood-and-Rope Japanese Snowshoes (Kanjiki) Hanging on Pegs ---
    def draw_kanjiki(cx: float, cy: float, rx: float, ry: float) -> None:
        # Wooden peg at top of hoop
        c.px(int(cx), int(cy - ry - 1), ced[5])
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                r2 = dx * dx + dy * dy
                if 0.50 <= r2 <= 1.05:
                    # Steam-bent mulberry wood outer hoop
                    if r2 > 0.85 or r2 < 0.58:
                        c.px(x, y, dwd[0] if dx > 0.3 else wod[2])
                    else:
                        c.px(x, y, cha[6] if (dx + dy) < 0 else cha[4])
                elif r2 < 0.50:
                    # Open interior crossed by wooden toe-bars & golden/red hemp webbing!
                    iy = y - int(cy)
                    ix = x - int(cx)
                    if iy in (-2, 2):
                        c.px(x, y, wod[4])
                    elif abs(ix) == abs(iy):
                        c.px(x, y, red[3] if iy <= 0 else yel[4])

    # Upper-left hanging kanjiki snowshoe (cx=11.0, cy=10.5) & larger foreground right kanjiki (cx=21.5, cy=14.5)
    draw_kanjiki(11.0, 10.2, 3.6, 4.4)
    draw_kanjiki(21.5, 14.5, 4.2, 6.2)
    # Touch of fresh snow frost clinging to lower rim of right snowshoe
    c.hline(20, 23, 20, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. se-w03-win-path (3x2 = 48x32, Class C, decal=True)
# 눈 쌓인 정원 발자국·디딤돌(바닥)
# Walkable crisp white winter snow path revealing dark stepping stones and geta tracks.
# ---------------------------------------------------------------------------
def make_win_path() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    til = R["tile"]
    flg = R["flagstone"]
    stn = R["stone"]
    mos = R["moss"]
    red = R["red"]

    # --- 1) Organic Scalloped Walkable Winter Snow Path Blanket (x=1..46, y=2..29) ---
    # Calm figure-ground snow palette with organic wavy outer margin (transparent corners so decals blend naturally)
    for y in range(2, 30):
        top_edge = 2.6 + 1.3 * math.sin(y * 0.2 + 0.5)
        for x in range(1, 47):
            # Wavy organic snow-patch silhouette across the 48x32 3x2 decal
            y_hi = 2.4 + 1.4 * math.sin(x * 0.24 + 0.4) + (2.5 if x < 5 else (2.5 if x > 42 else 0.0))
            y_lo = 29.2 - 1.4 * math.cos(x * 0.22 + 0.9) - (2.5 if x < 5 else (2.5 if x > 42 else 0.0))
            x_hi = 1.5 + 1.2 * math.sin(y * 0.35)
            x_lo = 46.2 - 1.2 * math.cos(y * 0.33)
            if y < y_hi or y > y_lo or x < x_hi or x > x_lo:
                continue

            # Soft outer drift rim (calm coolwhite bevel, never harsh black outline on floor decal)
            if y < y_hi + 1.0 or x < x_hi + 1.0:
                sc = cwh[3]
            elif y > y_lo - 1.1 or x > x_lo - 1.1:
                sc = cwh[2]
            else:
                # Calm, soft undulating winter snow surface
                drift = math.sin(x * 0.19 + y * 0.28)
                if drift > 0.35:
                    sc = whi[6]
                elif drift > -0.25:
                    sc = whi[5] if (x + y) % 5 != 0 else crm[6]
                else:
                    sc = cwh[4]
            c.px(x, y, sc)
            _ = top_edge

    # --- 2) Four Weathered Dark-Granite Garden Stepping Stones (Tobi-ishi) in S-Curve ---
    stones = [
        (9.0, 18.0, 4.4, 3.3),
        (19.5, 10.5, 4.8, 3.4),
        (29.5, 20.5, 4.8, 3.5),
        (39.5, 12.5, 4.2, 3.2),
    ]
    for scx, scy, srx, sry in stones:
        # Soft snow melt-cup depression ring around stepping stone
        for y in range(int(scy - sry - 2), int(scy + sry + 3)):
            for x in range(int(scx - srx - 2), int(scx + srx + 3)):
                dx = (x - scx) / (srx + 1.1)
                dy = (y - scy) / (sry + 1.0)
                r2 = dx * dx + dy * dy + 0.08 * math.sin(x * 1.3 + y)
                if 0.72 < r2 <= 1.05 and c.get_a(x, y) == 255:
                    c.px(x, y, whi[6] if (dx + dy) > 0.1 else cwh[2])

        # Flat walkable dark wet-granite stepping stone slab
        for y in range(int(scy - sry - 1), int(scy + sry + 2)):
            for x in range(int(scx - srx - 1), int(scx + srx + 2)):
                dx = (x - scx) / srx
                dy = (y - scy) / sry
                poly = dx * dx + dy * dy + 0.10 * math.sin(x * 1.4 - y * 1.1)
                if poly <= 1.0:
                    if poly > 0.80:
                        col = flg[1]
                    elif (x + y) % 7 == 0 and dx > 0.2:
                        col = mos[2]  # subtle winter moss fleck
                    elif dx + dy < -0.15:
                        col = flg[3]
                    else:
                        col = flg[2] if (x * 3 + y) % 4 != 0 else stn[2]
                    c.px(x, y, col)

        # Tiny crescent puff of fresh snow resting on upper-left shoulder of each stepping stone
        sx0 = int(round(scx - srx * 0.55))
        sy0 = int(round(scy - sry * 0.65))
        c.hline(sx0, sx0 + 2, sy0, whi[6])
        c.px(sx0, sy0 + 1, cwh[4])

    # --- 3) Crisp Traditional Geta Wooden-Clog Tracks & Fallen Red Camellia Petals ---
    # Each geta print in snow: faint sole oval + two crisp parallel rectangular tooth impressions (ni-mai-ba)
    geta_tracks = [
        (8, 9),
        (18, 22),
        (29, 10),
        (39, 22),
    ]
    for gx, gy in geta_tracks:
        c.rect(gx - 2, gy - 1, gx + 2, gy + 2, cwh[4])
        # Twin vertical/angled geta wooden clog tooth impressions pressed into snow
        c.vline(gx - 1, gy - 1, gy + 1, cwh[2])
        c.vline(gx + 1, gy - 1, gy + 1, cwh[2])
        c.px(gx - 1, gy, til[5])
        c.px(gx + 1, gy, til[5])
        # Crisp sunlit snow rim displaced beside teeth
        c.px(gx, gy + 2, whi[6])
        c.px(gx + 2, gy + 2, whi[6])

    # Three tiny fallen crimson winter camellia petals resting on the white snow
    for px_x, px_y, pcol in ((14, 15, red[4]), (25, 14, red[3]), (34, 16, red[4])):
        c.px(px_x, px_y, pcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w03-win-kota", 3, 3, "Class A", make_win_kota),
    ("se-w03-win-kama", 4, 3, "Class A", make_win_kama),
    ("se-w03-win-yuki", 4, 4, "Class B", make_win_yuki),
    ("se-w03-win-fenc", 4, 2, "Class A", make_win_fenc),
    ("se-w03-win-lnt", 2, 3, "Class A", make_win_lnt),
    ("se-w03-win-sled", 3, 2, "Class A", make_win_sled),
    ("se-w03-win-man", 2, 2, "Class A", make_win_man),
    ("se-w03-win-braz", 2, 2, "Class A", make_win_braz),
    ("se-w03-win-boot", 2, 2, "Class A", make_win_boot),
    ("se-w03-win-path", 3, 2, "Class C (decal)", make_win_path),
]


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 310
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se03_shrine_temple_garden - Batch se03_b08 Snowy Winter Edo, Kamakura & Kotatsu (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 242, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 32, 42, 255),
            outline=(68, 78, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 82, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 82, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(98, 110, 132, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 44, 58, 255),
            outline=(96, 106, 128, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 245, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 180, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size {(canvas.w, canvas.h)}"
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verification: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
