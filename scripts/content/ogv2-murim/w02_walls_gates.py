#!/usr/bin/env python3
"""OGv2 Murim Worker MU-02 — Courtyard Walls, Fences, Cliff Stairs & Grand Mountain Gate.

Generates 6 authentic 3/4 top-down Wuxia sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha, zero #000000, zero modern text):
  1. mu-bld-shanmen-pailou.png (96x80, 6x5) — Grand Righteous Sect Mountain Gate Pailou (open dx=2..3)
  2. mu-wall-courtyard-h.png   (48x32, 3x2) — Jianghu White-Plaster Courtyard Wall (Horizontal)
  3. mu-wall-courtyard-v.png   (16x48, 1x3) — Jianghu White-Plaster Courtyard Wall (Vertical)
  4. mu-wall-bamboo-fence.png  (48x32, 3x2) — Woven Jade-Bamboo Hermitage Fence
  5. mu-prop-cliff-stairs.png  (48x64, 3x4) — Mountain Sect Stone Stairway (Walkable N-S Steps)
  6. mu-prop-sect-monolith.png (32x48, 2x3) — Towering Sect Boundary Stone Monolith
"""
from __future__ import annotations

import json
import sys
import shutil
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: int, cy: int, r: int, c: Color) -> None:
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        return im


# ==============================================================================
# Shared Wuxia Architectural Helpers
# ==============================================================================
def _draw_kawara_sweeping_roof(
    c: Canvas,
    rx0: int,
    rx1: int,
    y_ridge: int,
    ex0: int,
    ex1: int,
    y_eave: int,
    *,
    lift_l: int = 4,
    lift_r: int = 4,
    wing_w: int = 12,
    draw_ridge: bool = True,
    chimi_l: bool = True,
    chimi_r: bool = True,
    gold_trim: bool = False,
) -> None:
    """Draw a 3/4 blue-grey `kawara` pitched roof with upturned flying eaves (비첨)."""
    kuro = R["kuro"]
    kaw = R["kawara"]
    ib = R["ibushi"]
    yel = R["yellow"]
    dw = R["darkwood"]

    shades = [kuro[0], kaw[1], kaw[2], kaw[3], kaw[4], kaw[5], kaw[6]]
    acc = [kuro[0], kaw[0], kaw[2], kaw[5], kaw[7]]
    outline = kuro[0]

    cx = (ex0 + ex1) / 2.0
    span_h = max(1, y_eave - y_ridge)

    def eave_y_at(x: int) -> int:
        dl = x - ex0
        dr = ex1 - x
        if dl < wing_w and lift_l > 0:
            u = (wing_w - dl) / float(wing_w)
            return y_eave - int(round(lift_l * (u ** 1.6)))
        if dr < wing_w and lift_r > 0:
            u = (wing_w - dr) / float(wing_w)
            return y_eave - int(round(lift_r * (u ** 1.6)))
        return y_eave

    def top_y_at(x: int) -> int:
        if x < rx0:
            u = (rx0 - x) / float(max(1, rx0 - ex0))
            e_end = eave_y_at(ex0)
            return int(round(y_ridge + (e_end - 2 - y_ridge) * (u ** 0.88)))
        if x > rx1:
            u = (x - rx1) / float(max(1, ex1 - rx1))
            e_end = eave_y_at(ex1)
            return int(round(y_ridge + (e_end - 2 - y_ridge) * (u ** 0.88)))
        return y_ridge

    for x in range(ex0, ex1 + 1):
        yt = top_y_at(x)
        ye = max(yt, eave_y_at(x))
        lit = 1 if x < cx - 3 else (0 if x < cx + 9 else -1)
        for y in range(yt, ye + 1):
            t = (y - y_ridge) / float(span_h)
            fan = (x - cx) / (0.86 + 0.20 * t)
            rib_mod = int(round(fan + 240)) % 3
            course = (y - ye) % 4 == 0
            if y == yt:
                c.px(x, y, outline)
                continue
            if y == ye:
                if rib_mod == 0:
                    c.px(x, y, yel[4] if gold_trim else kaw[6])
                elif rib_mod == 1:
                    c.px(x, y, shades[4])
                else:
                    c.px(x, y, shades[1])
                continue
            base_idx = 2 if t < 0.28 else (3 if t < 0.68 else 4)
            idx = max(
                1,
                min(6, base_idx + lit + (1 if rib_mod == 0 else (-1 if rib_mod == 2 else 0))),
            )
            if course and rib_mod != 0:
                idx = max(1, idx - 1)
            col = acc[min(4, max(1, idx - 1))] if ((x + y * 3) % 13 == 0) else shades[idx]
            c.px(x, y, col)

        c.px(x, ye + 1, outline)
        if ex0 + 2 <= x <= ex1 - 2:
            c.px(x, ye + 2, dw[0])

    # Sweeping diagonal hip ridges (추녀마루) + upturned flying eave horns (비첨)
    ey_l = eave_y_at(ex0)
    ey_r = eave_y_at(ex1)
    if rx0 > ex0:
        c.line(rx0, y_ridge + 1, ex0, ey_l, kaw[6])
        c.line(rx0 + 1, y_ridge + 2, ex0 + 2, ey_l, kaw[1])
        c.px(ex0 - 1, ey_l - 1, outline)
        c.px(ex0, ey_l - 1, yel[4] if gold_trim else kaw[7])
        c.px(ex0 + 2, ey_l - 1, kaw[5])
    if rx1 < ex1:
        c.line(rx1, y_ridge + 1, ex1, ey_r, kaw[5])
        c.line(rx1 - 1, y_ridge + 2, ex1 - 2, ey_r, kaw[0])
        c.px(ex1 + 1, ey_r - 1, outline)
        c.px(ex1, ey_r - 1, yel[3] if gold_trim else kaw[6])
        c.px(ex1 - 2, ey_r - 1, kaw[4])

    if draw_ridge:
        c.hline(rx0, rx1, y_ridge - 3, outline)
        c.hline(rx0, rx1, y_ridge - 2, kaw[7])
        for x in range(rx0 + 1, rx1):
            c.px(x, y_ridge - 1, kaw[5] if x % 2 == 0 else kaw[2])
        c.hline(rx0, rx1, y_ridge, kaw[1])
        c.hline(rx0 + 1, rx1 - 1, y_ridge + 1, outline)

        if chimi_l:
            c.vline(rx0 - 1, y_ridge - 6, y_ridge - 1, outline)
            c.vline(rx0, y_ridge - 7, y_ridge - 2, yel[4] if gold_trim else kaw[6])
            c.vline(rx0 + 1, y_ridge - 6, y_ridge - 2, kaw[4])
            c.px(rx0 + 2, y_ridge - 6, yel[5] if gold_trim else ib[6])

        if chimi_r:
            c.vline(rx1 + 1, y_ridge - 6, y_ridge - 1, outline)
            c.vline(rx1, y_ridge - 7, y_ridge - 2, yel[3] if gold_trim else kaw[5])
            c.vline(rx1 - 1, y_ridge - 6, y_ridge - 2, kaw[3])
            c.px(rx1 - 2, y_ridge - 6, yel[4] if gold_trim else ib[5])


def _draw_dougong_frieze(c: Canvas, x0: int, x1: int, y: int) -> None:
    """Ornate Wuxia jade-vermilion-gold bracket set (두공) under roof eaves."""
    dw = R["darkwood"]
    red = R["red"]
    yel = R["yellow"]
    mid = R["midori"]
    c.hline(x0, x1, y, dw[0])
    c.hline(x0, x1, y + 1, dw[1])
    c.hline(x0, x1, y + 2, red[2])
    for bx in range(x0 + 3, x1 - 2, 5):
        c.hline(bx - 1, bx + 1, y, mid[5])
        c.px(bx, y + 1, yel[4])
        c.px(bx - 1, y + 1, red[4])
        c.px(bx + 1, y + 1, red[3])


def _draw_red_lantern(c: Canvas, cx: int, y_top: int) -> None:
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    kuro = R["kuro"]
    c.px(cx, y_top, kuro[1])
    c.hline(cx - 1, cx + 1, y_top + 1, yel[4])
    c.rect(cx - 2, y_top + 2, cx + 2, y_top + 5, red[3])
    c.vline(cx - 2, y_top + 2, y_top + 5, red[1])
    c.vline(cx + 2, y_top + 2, y_top + 5, red[1])
    c.rect(cx - 1, y_top + 2, cx + 1, y_top + 5, red[4])
    c.vline(cx, y_top + 3, y_top + 4, ora[5])
    c.px(cx, y_top + 3, yel[5])
    c.hline(cx - 1, cx + 1, y_top + 6, yel[3])
    c.px(cx, y_top + 7, red[4])
    c.px(cx, y_top + 8, yel[4])


# ==============================================================================
# 1. mu-bld-shanmen-pailou.png (96x80, 6x5 tiles)
#    Grand Righteous Sect Mountain Gate Pailou (명문정파 산문 패루)
#    Open walkable central passage across cols dx=2..3 (x=32..63) at bottom!
# ==============================================================================
def build_shanmen_pailou() -> Canvas:
    c = Canvas(96, 80)
    kuro = R["kuro"]
    kaw = R["kawara"]
    wh = R["white"]
    st = R["stone"]
    pav = R["pavement"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    navy = R["navy"]
    mid = R["midori"]

    # --------------------------------------------------------------------------
    # Ground Shadows & Stepped Stone Wing Plinths (keeping dx=2..3 x=32..63 OPEN!)
    # --------------------------------------------------------------------------
    c.rect(5, 72, 31, 76, pav[1])
    c.rect(7, 73, 31, 75, pav[0])
    c.rect(24, 75, 31, 78, pav[1])

    c.rect(64, 72, 92, 76, pav[1])
    c.rect(64, 73, 90, 75, pav[0])
    c.rect(64, 75, 73, 78, pav[1])

    # Side-bay stone foundation kerbs (x=5..31 and x=64..90, y=70..74)
    for sx0, sx1 in ((5, 31), (64, 90)):
        c.rect(sx0, 70, sx1, 74, st[3])
        c.hline(sx0, sx1, 70, wh[4])
        c.hline(sx0, sx1, 71, st[5])
        for x in range(sx0 + 1, sx1, 6):
            c.vline(x, 71, 73, st[1])
        c.hline(sx0, sx1, 74, kuro[0])

    # Side-bay carved white-stone balustrades (한백옥 석난간, left x=12..24, right x=71..83)
    for bx0, bx1 in ((12, 24), (71, 83)):
        c.hline(bx0, bx1, 62, kuro[0])
        c.hline(bx0, bx1, 63, wh[6])
        c.hline(bx0, bx1, 64, wh[4])
        c.rect(bx0, 65, bx1, 69, st[4])
        for lx in range(bx0 + 2, bx1 - 1, 4):
            c.rect(lx, 66, lx + 1, 68, st[1])
            c.px(lx, 65, wh[5])
        c.hline(bx0, bx1, 69, st[2])

    # --------------------------------------------------------------------------
    # 4 Tall Vermilion Lacquer Pillars (주홍 기둥) — strictly outside x=32..63!
    #   Outer Left: x=7..10   | Inner Left: x=27..30
    #   Inner Right: x=65..68 | Outer Right: x=85..88
    # --------------------------------------------------------------------------
    pillar_specs = [
        (7, 39, 71),
        (27, 25, 74),
        (65, 25, 74),
        (85, 39, 71),
    ]
    for px_col, py0, py1 in pillar_specs:
        for y in range(py0, py1 + 1):
            c.px(px_col, y, red[0])
            c.px(px_col + 1, y, red[5] if y % 9 != 0 else yel[4])
            c.px(px_col + 2, y, red[3] if y % 9 != 0 else yel[3])
            c.px(px_col + 3, y, aka[1])

    # --------------------------------------------------------------------------
    # Side-Bay Painted Beams, Arch Spandrels & Hanging Sect Lanterns
    # --------------------------------------------------------------------------
    for sx0, sx1, lcx in ((11, 26, 18), (69, 84, 76)):
        _draw_dougong_frieze(c, sx0 - 2, sx1 + 1, 39)
        c.rect(sx0, 42, sx1, 47, red[2])
        c.hline(sx0, sx1, 42, yel[3])
        c.rect(sx0 + 2, 43, sx1 - 2, 45, mid[2])
        for mx in range(sx0 + 4, sx1 - 2, 4):
            c.px(mx, 44, yel[4])
        c.hline(sx0, sx1, 47, kuro[0])
        c.rect(sx0, 48, sx0 + 2, 49, red[3])
        c.px(sx0, 50, yel[3])
        c.rect(sx1 - 2, 48, sx1, 49, red[3])
        c.px(sx1, 50, yel[3])
        _draw_red_lantern(c, lcx, 48)

    # --------------------------------------------------------------------------
    # Flanking Side-Bay `kawara` Sweeping Roofs (차루, cleanly abutting inner pillars!)
    # --------------------------------------------------------------------------
    _draw_kawara_sweeping_roof(
        c,
        rx0=8, rx1=26, y_ridge=27,
        ex0=1, ex1=26, y_eave=37,
        lift_l=4, lift_r=0, wing_w=10,
        draw_ridge=True, chimi_l=True, chimi_r=False, gold_trim=False,
    )
    _draw_kawara_sweeping_roof(
        c,
        rx0=69, rx1=87, y_ridge=27,
        ex0=69, ex1=94, y_eave=37,
        lift_l=0, lift_r=4, wing_w=10,
        draw_ridge=True, chimi_l=False, chimi_r=True, gold_trim=False,
    )

    # --------------------------------------------------------------------------
    # Central Bay Upper Plaque Story, Lower Drip Eave & Main Archway Lintel
    # --------------------------------------------------------------------------
    c.rect(31, 26, 64, 37, red[1])
    for y in range(27, 37, 2):
        for x in range(31, 65, 2):
            c.px(x, y, red[3])

    # Central Ornate Navy/Yellow Horizontal Sect Plaque (산문 현판, x=35..60, y=26..36)
    c.rect(35, 26, 60, 36, kuro[0])
    c.box_outline(36, 27, 59, 35, yel[4])
    for gx, gy in ((36, 27), (59, 27), (36, 35), (59, 35)):
        c.px(gx, gy, yel[5])
    c.rect(37, 28, 58, 34, navy[0])
    c.hline(38, 57, 28, navy[2])
    c.hline(38, 57, 29, navy[1])
    # Crimson sect seal stamp on left + symmetric seal-style brush strokes (ZERO phonetic/ASCII!)
    c.rect(39, 30, 40, 32, red[3])
    # Seal-cluster 1: symmetrical mountain-gate seal strokes (x=42..45, y=29..33)
    c.px(43, 29, yel[5])
    c.px(44, 29, yel[4])
    c.hline(42, 45, 31, yel[5])
    c.vline(42, 31, 33, yel[4])
    c.vline(45, 31, 33, yel[4])
    c.px(43, 33, yel[3])
    # Seal-cluster 2: central sect peak & cloud emblem strokes (x=47..50, y=29..33)
    c.vline(48, 29, 33, yel[5])
    c.vline(49, 30, 33, yel[4])
    c.px(47, 31, yel[4])
    c.px(50, 31, yel[4])
    c.hline(47, 50, 33, yel[5])
    # Seal-cluster 3: balanced pavilion-eave seal strokes (x=52..56, y=29..33)
    c.hline(52, 56, 29, yel[5])
    c.px(54, 30, yel[4])
    c.rect(53, 31, 55, 32, yel[5])
    c.px(54, 32, navy[0])
    c.px(52, 33, yel[4])
    c.px(56, 33, yel[3])

    # Central Lower `kawara` Skirt Roof (중양 협첨, x=21..74, y=37..42)
    _draw_kawara_sweeping_roof(
        c,
        rx0=27, rx1=68, y_ridge=37,
        ex0=21, ex1=74, y_eave=41,
        lift_l=3, lift_r=3, wing_w=8,
        draw_ridge=False, gold_trim=True,
    )

    # Grand Central Archway Beam (대액방, x=31..64, y=42..46)
    c.hline(31, 64, 42, kuro[0])
    c.rect(31, 43, 64, 46, red[2])
    c.hline(31, 64, 43, yel[4])
    for mx in range(34, 62, 5):
        c.rect(mx, 44, mx + 2, 45, mid[4])
        c.px(mx + 1, 44, yel[5])
    c.hline(31, 64, 46, kuro[0])

    # Openwork carved corner spandrels (작체, y=47..49) framing the open dx=2..3 portal
    c.hline(31, 35, 47, red[4])
    c.hline(31, 33, 48, yel[4])
    c.px(31, 49, red[3])

    c.hline(60, 64, 47, red[3])
    c.hline(62, 64, 48, yel[3])
    c.px(64, 49, red[2])

    # Ensure central passage dx=2..3 (x=32..63) at y=49..79 is 100% OPEN & WALKABLE!
    c.clear_rect(32, 49, 63, 79)

    # --------------------------------------------------------------------------
    # Carved White/Stone Drum-Bases (포고석 / 협간석) on all 4 Pillars
    # --------------------------------------------------------------------------
    def draw_drum_plinth(px_col: int, y_bot: int, *, inner: bool) -> None:
        c.hline(px_col, px_col + 3, y_bot - 10, yel[4])
        c.hline(px_col, px_col + 3, y_bot - 9, yel[2])
        if inner:
            dx0 = 24 if px_col < 48 else 64
            dx1 = 31 if px_col < 48 else 71
        else:
            dx0 = px_col - 2
            dx1 = px_col + 5
        c.rect(dx0, y_bot - 7, dx1, y_bot - 2, st[4])
        c.box_outline(dx0, y_bot - 7, dx1, y_bot - 2, kuro[0])
        c.hline(dx0 + 1, dx1 - 1, y_bot - 7, wh[6])
        c.rect(dx0 + 1, y_bot - 6, dx1 - 1, y_bot - 3, wh[4])
        mid_x = (dx0 + dx1) // 2
        c.disc(mid_x, y_bot - 5, 1, wh[6])
        c.px(mid_x + 1, y_bot - 4, st[2])
        c.hline(dx0, dx1, y_bot - 1, st[5])
        c.hline(dx0, dx1, y_bot, st[2])
        c.hline(dx0, dx1, y_bot + 1, kuro[0])

    draw_drum_plinth(7, 73, inner=False)
    draw_drum_plinth(27, 75, inner=True)
    draw_drum_plinth(65, 75, inner=True)
    draw_drum_plinth(85, 73, inner=False)

    # --------------------------------------------------------------------------
    # Monumental Central Upper Main Roof (주루, `kawara` blue-grey flying eaves)
    # --------------------------------------------------------------------------
    _draw_dougong_frieze(c, 25, 70, 24)
    _draw_kawara_sweeping_roof(
        c,
        rx0=30, rx1=65, y_ridge=9,
        ex0=17, ex1=78, y_eave=23,
        lift_l=4, lift_r=4, wing_w=14,
        draw_ridge=True, chimi_l=True, chimi_r=True, gold_trim=True,
    )

    # Golden Flame Cintamani Finial (보주) crowning the central ridge (x=46..49, y=1..6)
    c.hline(45, 50, 6, kaw[6])
    c.rect(46, 3, 49, 5, yel[4])
    c.vline(47, 2, 5, yel[5])
    c.px(47, 1, wh[6])
    c.px(48, 2, yel[4])

    # Final safety guarantee: central walkable passage dx=2..3 at bottom is clear
    c.clear_rect(32, 49, 63, 79)

    return c


# ==============================================================================
# 2. mu-wall-courtyard-h.png (48x32, 3x2 tiles)
#    Jianghu White-Plaster Courtyard Wall Horizontal Segment (백회 기와담 가로)
# ==============================================================================
def build_courtyard_wall_h() -> Canvas:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    kaw = R["kawara"]
    wh = R["white"]
    cr = R["cream"]
    st = R["stone"]
    wd = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    moss = R["moss"]
    pav = R["pavement"]

    # Clean seamless horizontal ground shadow at bottom (y=29..31, zero comb-teeth!)
    c.hline(0, 47, 29, pav[0])
    c.hline(0, 47, 30, pav[1])
    c.hline(0, 47, 31, pav[2])

    # --------------------------------------------------------------------------
    # Dark `kawara` Ridged Roof Coping on Top (y=2..11, 10px 3/4 top surface)
    #   Period-4 horizontal tile ribs across x=0..47 for seamless H-tiling!
    # --------------------------------------------------------------------------
    c.hline(0, 47, 2, kuro[0])
    for x in range(0, 48):
        joint = (x % 6 == 0)
        c.px(x, 3, kaw[4] if joint else kaw[7])
        c.px(x, 4, kaw[2] if joint else kaw[5])
    c.hline(0, 47, 5, kaw[0])

    # 3/4 sloped concave/convex blue-grey `kawara` roof tiles (y=6..10)
    for x in range(0, 48):
        rm = x % 4
        for y in range(6, 10):
            if rm == 0:
                col = kaw[5] if y < 8 else kaw[4]
            elif rm == 1:
                col = kaw[3] if y != 8 else kaw[2]
            elif rm == 2:
                col = kaw[2] if y == 6 else kaw[1]
            else:
                col = kaw[3] if y == 6 else kaw[2]
            if (x in (9, 10) and y == 9) or (x == 37 and y == 8):
                col = moss[3]
            c.px(x, y, col)

        if rm == 0:
            c.px(x, 10, kaw[6])
        elif rm == 1:
            c.px(x, 10, kaw[4])
        else:
            c.px(x, 10, kaw[1])

    c.hline(0, 47, 11, kuro[0])

    # --------------------------------------------------------------------------
    # Clean `white`/`cream` Lime-Plaster Wall + Timber Trim + `stone` Base (y=12..28)
    # --------------------------------------------------------------------------
    c.hline(0, 47, 12, wh[1])
    c.hline(0, 47, 13, wd[2])
    for x in range(2, 48, 8):
        c.hline(x, min(47, x + 2), 13, ced[3])

    for y in range(14, 24):
        for x in range(0, 48):
            if y == 14:
                col = wh[4]
            elif y <= 18:
                col = wh[6] if (x + y) % 11 != 0 else wh[5]
            elif y <= 21:
                col = wh[5] if (x * 3 + y) % 7 != 0 else cr[6]
            else:
                col = cr[5] if (x + y) % 5 != 0 else wh[4]
            c.px(x, y, col)

    # Slim timber bay pilasters at x=11 and x=36 for 3-tile courtyard rhythm
    for px_line in (11, 36):
        c.vline(px_line, 14, 22, wd[2])
        c.vline(px_line + 1, 14, 22, ced[3])

    # Traditional Jianghu grey-tile floral openwork window (화창/누창) in center bay (x=20..27, y=15..21)
    c.rect(20, 15, 27, 21, kaw[2])
    c.box_outline(20, 15, 27, 21, st[1])
    c.hline(21, 26, 15, kaw[5])
    c.rect(21, 16, 26, 20, dw[0])
    c.hline(21, 26, 18, kaw[5])
    c.vline(23, 16, 20, kaw[5])
    c.vline(24, 16, 20, kaw[4])
    c.px(22, 17, kaw[4])
    c.px(25, 17, kaw[3])
    c.px(22, 19, kaw[3])
    c.px(25, 19, kaw[3])

    # Lower timber waist stringcourse (y=23)
    c.hline(0, 47, 23, wd[3])
    for x in range(0, 48, 4):
        c.px(x, 23, wd[1])

    # Carved `stone` base plinth (석기단, y=24..28)
    c.hline(0, 47, 24, st[6])
    for y in range(25, 28):
        offset = 4 if y == 26 else 0
        for x in range(0, 48):
            seam = ((x + offset) % 8 == 0)
            if seam:
                c.px(x, y, st[1])
            elif y == 25:
                c.px(x, y, st[5] if (x % 8) < 4 else st[4])
            elif y == 26:
                c.px(x, y, st[4] if ((x + 4) % 8) < 5 else st[3])
            else:
                c.px(x, y, st[2])
    c.hline(6, 8, 27, moss[2])
    c.px(7, 26, moss[3])
    c.hline(0, 47, 28, kuro[0])

    return c


# ==============================================================================
# 3. mu-wall-courtyard-v.png (16x48, 1x3 tiles)
#    Jianghu White-Plaster Courtyard Wall Vertical Segment (백회 기와담 세로)
# ==============================================================================
def build_courtyard_wall_v() -> Canvas:
    c = Canvas(16, 48)
    kuro = R["kuro"]
    kaw = R["kawara"]
    wh = R["white"]
    cr = R["cream"]
    st = R["stone"]
    wd = R["wood"]
    ced = R["cedar"]
    pav = R["pavement"]

    # East-side & south-end opaque ground shadow (x=13..15 along run, y=45..47 at bottom)
    c.rect(13, 2, 14, 45, pav[1])
    c.vline(13, 3, 44, pav[0])
    c.vline(15, 5, 44, pav[2])
    c.rect(3, 45, 14, 46, pav[1])
    c.hline(3, 13, 45, pav[0])
    c.hline(4, 13, 47, pav[2])

    # --------------------------------------------------------------------------
    # North-South `kawara` Tiled Ridge Top along Vertical Run (y=0..30, x=1..13)
    # --------------------------------------------------------------------------
    for y in range(0, 29):
        rib = (y % 3 == 0)
        sub = (y % 3 == 1)
        c.px(1, y, kuro[0])
        c.px(2, y, kaw[6] if rib else (kaw[4] if sub else kaw[2]))
        c.px(3, y, kaw[5] if rib else (kaw[4] if sub else kaw[2]))
        c.px(4, y, kaw[5] if rib else (kaw[3] if sub else kaw[2]))
        c.px(5, y, kaw[6] if rib else (kaw[4] if sub else kaw[3]))
        c.px(6, y, kaw[1])

        r_joint = (y % 4 == 0)
        c.px(7, y, kaw[4] if r_joint else kaw[7])
        c.px(8, y, kaw[2] if r_joint else kaw[5])

        c.px(9, y, kaw[0])
        c.px(10, y, kaw[4] if rib else (kaw[2] if sub else kaw[1]))
        c.px(11, y, kaw[3] if rib else (kaw[2] if sub else kaw[1]))
        c.px(12, y, kaw[4] if rib else (kaw[2] if sub else kaw[0]))
        c.px(13, y, kuro[0])

    # South-end pitched gable coping overhang & finial end-tile (망와, y=26..32)
    c.rect(6, 26, 9, 29, kuro[0])
    c.rect(7, 26, 8, 28, kaw[7])
    c.px(7, 27, wh[6])
    c.hline(3, 11, 28, kaw[6])
    c.hline(2, 12, 29, kaw[5])
    c.hline(1, 13, 30, kuro[0])
    c.hline(2, 12, 31, wd[1])
    c.hline(3, 11, 32, ced[3])

    # --------------------------------------------------------------------------
    # South-End `white`/`stone` Gable Wall Face at Bottom (y=33..44, x=2..12)
    # --------------------------------------------------------------------------
    for y in range(33, 40):
        c.px(2, y, st[1])
        c.px(12, y, kuro[0])
        for x in range(3, 12):
            if y == 33:
                col = wh[3]
            elif x <= 8:
                col = wh[6] if y < 37 else wh[5]
            elif x <= 10:
                col = wh[5] if y < 37 else cr[5]
            else:
                col = wh[3]
            c.px(x, y, col)

    c.hline(3, 11, 39, wd[3])

    # Carved `stone` south-end base plinth (y=40..44, x=2..12)
    c.hline(2, 12, 40, st[6])
    c.px(2, 40, st[2])
    c.px(12, 40, kuro[0])
    for y in range(41, 44):
        c.px(2, y, st[1])
        c.px(12, y, kuro[0])
        for x in range(3, 12):
            if x == 7 and y in (41, 42):
                c.px(x, y, st[1])
            elif y == 41:
                c.px(x, y, st[5] if x < 8 else st[4])
            elif y == 42:
                c.px(x, y, st[4] if x < 8 else st[3])
            else:
                c.px(x, y, st[2])
    c.hline(2, 12, 44, kuro[0])

    return c


# ==============================================================================
# 4. mu-wall-bamboo-fence.png (48x32, 3x2 tiles)
#    Woven Jade-Bamboo Hermitage Fence (죽림 대나무 울타리)
# ==============================================================================
def build_bamboo_fence() -> Canvas:
    c = Canvas(48, 32)
    fol = R["foliage"]
    mid = R["midori"]
    strw = R["straw"]
    dw = R["darkwood"]
    soil = R["soil"]
    kuro = R["kuro"]
    st = R["stone"]
    moss = R["moss"]

    # Clean smooth `soil`/`kuro` base ground shadow along bottom (y=28..31, zero comb-teeth!)
    c.hline(0, 47, 28, kuro[0])
    c.hline(0, 47, 29, soil[0])
    c.hline(0, 47, 30, soil[1])
    c.hline(1, 46, 31, soil[2])

    # --------------------------------------------------------------------------
    # Vertical Bundled Jade-Bamboo Culms (y=4..27, x=1..46)
    # --------------------------------------------------------------------------
    for ci in range(15):
        bx = 1 + ci * 3
        use_jade = (ci % 5 != 3)
        node_y1 = 11 + ((ci * 5) % 6)
        node_y2 = node_y1 + 8

        # Visible 3/4 cut culm ring along top coping line (y=4..5)
        c.px(bx, 5, mid[6] if use_jade else strw[5])
        c.px(bx + 1, 4, strw[5])  # pale bamboo inner pith rim in 3/4 view
        c.px(bx + 1, 5, dw[1])    # hollow culm center visible in 3/4 view
        c.px(bx + 2, 5, fol[3] if use_jade else strw[3])

        for y in range(6, 28):
            is_node = (y == node_y1 or y == node_y2)
            if is_node:
                c.px(bx, y, strw[5])
                c.px(bx + 1, y, mid[6] if use_jade else strw[4])
                c.px(bx + 2, y, fol[1])
            else:
                if use_jade:
                    l_col = mid[5] if (ci % 2 == 0) else fol[5]
                    m_col = mid[3] if (ci % 2 == 0) else fol[3]
                    r_col = fol[0]
                else:
                    l_col = strw[4]
                    m_col = strw[3]
                    r_col = strw[0]
                if y >= 25:
                    l_col = mid[3] if use_jade else strw[3]
                    m_col = fol[2] if use_jade else strw[2]
                c.px(bx, y, l_col)
                c.px(bx + 1, y, m_col)
                c.px(bx + 2, y, r_col)

    # --------------------------------------------------------------------------
    # 3/4 Top Bundled Bamboo Coping Rail (압연, y=6..10) with Visible Top Nodes
    # --------------------------------------------------------------------------
    c.hline(0, 47, 6, fol[0])
    for x in range(0, 48):
        node = (x % 8 == 4)
        if node:
            c.px(x, 7, strw[5])
            c.px(x, 8, strw[4])
            c.px(x, 9, fol[2])
        else:
            c.px(x, 7, mid[6] if (x // 8) % 2 == 0 else fol[6])
            c.px(x, 8, mid[4] if (x // 8) % 2 == 0 else fol[4])
            c.px(x, 9, fol[2])
    c.hline(0, 47, 10, dw[0])

    # --------------------------------------------------------------------------
    # Horizontal Ledger Rails & Crisp Cross-Lattice Bracing + `darkwood` Twine
    # --------------------------------------------------------------------------
    for ry in (14, 22):
        for x in range(0, 48):
            r_node = ((x + ry) % 9 == 0)
            c.px(x, ry, strw[5] if not r_node else strw[3])
            c.px(x, ry + 1, strw[3] if not r_node else dw[2])

    # Crisp 1px diagonal cross-lattice (죽격자) across left bay (x=5..21) & right bay (x=26..42)
    for bay_x0, bay_x1 in ((5, 21), (26, 42)):
        for k in (bay_x0, bay_x0 + 8):
            x_end = min(bay_x1, k + 8)
            c.line(k, 11, x_end, 26, strw[5])
            c.line(x_end, 11, k, 26, strw[4])

        # `darkwood` hemp twine X-lashings at rail & lattice intersections
        for lx in (bay_x0 + 4, bay_x0 + 12):
            for ly in (14, 18, 22):
                c.rect(lx - 1, ly, lx, ly + 1, dw[1])
                c.px(lx - 1, ly, dw[3])
                c.px(lx, ly + 1, dw[0])

    # --------------------------------------------------------------------------
    # 3 Sturdy Main Bamboo Posts (친주, x=1..4, x=22..25, x=43..46) with 3/4 Top Caps
    # --------------------------------------------------------------------------
    for px0 in (1, 22, 43):
        c.hline(px0 + 1, px0 + 2, 2, fol[1])
        c.hline(px0, px0 + 3, 3, strw[5])
        c.px(px0 + 1, 3, dw[1])
        c.px(px0 + 2, 3, strw[2])
        c.hline(px0, px0 + 3, 4, mid[6])
        for y in range(5, 28):
            is_pnode = y in (10, 17, 24)
            c.px(px0, y, fol[1])
            c.px(px0 + 1, y, strw[5] if is_pnode else mid[6])
            c.px(px0 + 2, y, strw[4] if is_pnode else fol[4])
            c.px(px0 + 3, y, dw[0] if is_pnode else fol[1])

        # Heavy `darkwood` braided twine knots binding rails to main posts
        for ky in (7, 14, 22):
            c.rect(px0, ky, px0 + 3, ky + 2, dw[1])
            c.px(px0 + 1, ky, dw[4])
            c.px(px0 + 2, ky + 1, dw[3])
            c.hline(px0, px0 + 3, ky + 2, dw[0])

        # Mossy footing stones wedging each post (y=26..28)
        c.rect(px0 - 1, 26, px0 + 4, 27, st[2])
        c.hline(px0, px0 + 3, 26, moss[3])

    # Delicate sprig of jade bamboo leaves on middle post (x=25..28, y=2..5)
    c.px(25, 4, fol[4])
    c.hline(26, 27, 3, fol[6])
    c.px(28, 2, mid[6])
    c.hline(26, 28, 5, fol[5])

    return c


# ==============================================================================
# 5. mu-prop-cliff-stairs.png (48x64, 3x4 tiles)
#    Mountain Sect Stone Stairway (산문 석계단, walkable north-south steps)
# ==============================================================================
def build_cliff_stairs() -> Canvas:
    c = Canvas(48, 64)
    fl = R["flagstone"]
    st = R["stone"]
    wh = R["white"]
    kuro = R["kuro"]
    pav = R["pavement"]
    moss = R["moss"]

    # Right-side cliff shadow & bottom step threshold shadow
    c.rect(45, 3, 46, 62, pav[1])
    c.vline(45, 4, 61, pav[0])
    c.vline(47, 7, 61, pav[2])
    c.rect(2, 61, 46, 63, pav[1])
    c.hline(3, 45, 61, pav[0])

    # --------------------------------------------------------------------------
    # Central Walkable `flagstone` Steps Ascending South-to-North (x=9..38, y=0..61)
    #   10 grand chiseled granite steps (6px each: 4px 3/4 tread + 2px front riser)
    # --------------------------------------------------------------------------
    c.hline(9, 38, 0, fl[4])
    c.hline(9, 38, 1, fl[2])

    for step_idx in range(10):
        sy = 2 + step_idx * 6
        joints = (
            (16, 25, 33)
            if step_idx % 3 == 0
            else ((14, 23, 31) if step_idx % 3 == 1 else (18, 27, 34))
        )

        # Front bevel highlight along tread nose (y = sy)
        for x in range(9, 39):
            if x in joints:
                c.px(x, sy, fl[2])
            elif 19 <= x <= 28:
                c.px(x, sy, wh[5] if (x + step_idx) % 4 != 0 else fl[5])
            elif x < 19:
                c.px(x, sy, fl[5])
            else:
                c.px(x, sy, fl[4])

        # 3/4 Horizontal Tread Surface (디딤돌, y = sy+1 .. sy+3)
        for dy in (1, 2, 3):
            y = sy + dy
            for x in range(9, 39):
                if x in joints:
                    c.px(x, y, fl[1] if dy == 3 else fl[2])
                    continue
                if dy == 3:
                    col = fl[2] if x < 30 else fl[1]
                elif 18 <= x <= 29:
                    col = fl[5] if (dy == 1 and (x + step_idx) % 3 == 0) else fl[4]
                elif x < 18:
                    col = fl[4] if (x + y * 3) % 5 != 0 else fl[3]
                else:
                    col = fl[3] if (x + y) % 4 != 0 else fl[2]

                if dy == 2 and (x * 7 + step_idx * 5) % 13 == 0:
                    col = st[5] if 17 <= x <= 29 else fl[2]
                if (x in (10, 11) and step_idx in (2, 6, 8) and dy >= 2) or (
                    x in (36, 37) and step_idx in (1, 5, 9) and dy >= 2
                ):
                    col = moss[3] if dy == 2 else moss[2]
                c.px(x, y, col)

        # Crisp Vertical Stone Riser (챌면, y = sy+4) & Base Shadow (y = sy+5)
        for x in range(9, 39):
            if x in joints:
                c.px(x, sy + 4, fl[0])
            else:
                c.px(x, sy + 4, fl[2] if x < 26 else fl[1])
            c.px(x, sy + 5, kuro[0] if x >= 11 else fl[0])

    # Crisp inner shadow seam alongside raised balustrades
    c.vline(9, 0, 60, fl[1])
    c.vline(38, 0, 60, kuro[0])

    # --------------------------------------------------------------------------
    # Flanking Carved `stone`/`white` Stepped Balustrades & Pillar Posts
    #   Left Balustrade: x=2..8  |  Right Balustrade: x=39..45
    # --------------------------------------------------------------------------
    def draw_stepped_balustrade(bx0: int, is_left: bool) -> None:
        bx1 = bx0 + 6
        for seg_y0, seg_y1 in ((10, 23), (33, 47)):
            for y in range(seg_y0, seg_y1 + 1):
                c.px(bx0, y, kuro[0])
                c.px(bx1, y, kuro[0])
                # Smooth sculpted white/stone coping rail top (x=bx0+1 .. bx1-1)
                step_band = (y - seg_y0) % 7
                if step_band == 0:
                    # Step drop bevel across coping rail
                    c.hline(bx0 + 1, bx1 - 1, y, wh[6])
                elif step_band <= 4:
                    # Continuous 3/4 white-marble coping top plane
                    c.px(bx0 + 1, y, wh[6] if is_left else wh[5])
                    c.px(bx0 + 2, y, wh[5])
                    c.px(bx0 + 3, y, wh[4])
                    c.px(bx0 + 4, y, st[5])
                    c.px(bx0 + 5, y, st[3])
                else:
                    # Molded riser & carved side relief under coping step
                    c.px(bx0 + 1, y, st[5])
                    c.px(bx0 + 2, y, st[4])
                    c.px(bx0 + 3, y, st[2])
                    c.px(bx0 + 4, y, st[3])
                    c.px(bx0 + 5, y, st[1])

    draw_stepped_balustrade(2, is_left=True)
    draw_stepped_balustrade(39, is_left=False)

    def draw_newel_post(px0: int, py_top: int, py_bot: int, *, grand: bool = False) -> None:
        px1 = px0 + 6
        # Sculpted lotus-bud finial cap (연화봉, py_top .. py_top+4)
        c.hline(px0 + 2, px1 - 2, py_top, kuro[0])
        c.hline(px0 + 1, px1 - 1, py_top + 1, kuro[0])
        c.hline(px0 + 2, px1 - 2, py_top + 1, wh[6])
        c.rect(px0 + 1, py_top + 2, px1 - 1, py_top + 3, wh[5])
        c.px(px0 + 2, py_top + 2, wh[6])
        c.vline(px1 - 1, py_top + 2, py_top + 3, st[4])
        c.vline(px0, py_top + 2, py_top + 3, kuro[0])
        c.vline(px1, py_top + 2, py_top + 3, kuro[0])
        # Lotus petal collar
        c.hline(px0, px1, py_top + 4, st[2])
        c.px(px0, py_top + 4, kuro[0])
        c.px(px1, py_top + 4, kuro[0])
        c.hline(px0 + 1, px1 - 1, py_top + 5, wh[6])

        for y in range(py_top + 6, py_bot - 1):
            c.px(px0, y, kuro[0])
            c.px(px0 + 1, y, wh[6] if grand and y < py_top + 10 else wh[5])
            c.px(px0 + 2, y, wh[4])
            c.px(px0 + 3, y, st[5])
            c.px(px0 + 4, y, st[4])
            c.px(px0 + 5, y, st[2])
            c.px(px1, y, kuro[0])
            if grand and y in (py_top + 8, py_top + 11):
                c.px(px0 + 2, y, wh[6])
                c.px(px0 + 3, y, st[3])
                c.px(px0 + 4, y, wh[5])

        c.hline(px0, px1, py_bot - 1, st[5])
        c.hline(px0, px1, py_bot, st[2])
        c.hline(px0, px1, py_bot + 1, kuro[0])

    draw_newel_post(2, 0, 10, grand=False)
    draw_newel_post(39, 0, 10, grand=False)

    draw_newel_post(2, 22, 33, grand=False)
    draw_newel_post(39, 22, 33, grand=False)

    draw_newel_post(2, 46, 60, grand=True)
    draw_newel_post(39, 46, 60, grand=True)

    return c


# ==============================================================================
# 6. mu-prop-sect-monolith.png (32x48, 2x3 tiles)
#    Towering Sect Boundary Stone Monolith (문파 경계석비)
# ==============================================================================
def build_sect_monolith() -> Canvas:
    c = Canvas(32, 48)
    st = R["stone"]
    kaw = R["kawara"]
    wh = R["white"]
    kuro = R["kuro"]
    pav = R["pavement"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    ora = R["orange"]
    moss = R["moss"]
    fol = R["foliage"]

    # --------------------------------------------------------------------------
    # Opaque Bottom-Right Ground Shadow (y=40..46, x=3..30)
    # --------------------------------------------------------------------------
    c.rect(4, 41, 29, 45, pav[1])
    c.rect(5, 42, 27, 44, pav[0])
    c.rect(24, 39, 30, 43, pav[1])
    c.hline(6, 26, 46, pav[2])

    # --------------------------------------------------------------------------
    # Stepped Carved Stone Pedestal (석조 기단·연화대, x=3..25, y=33..44)
    # --------------------------------------------------------------------------
    c.hline(4, 24, 38, kuro[0])
    c.hline(4, 24, 39, st[6])
    c.hline(4, 24, 40, st[5])
    c.rect(3, 41, 25, 43, st[3])
    c.rect(4, 41, 15, 43, st[4])
    c.rect(19, 41, 24, 43, st[2])
    for jx in (9, 16, 21):
        c.vline(jx, 41, 43, st[1])
    c.vline(3, 39, 43, kuro[0])
    c.vline(25, 39, 43, kuro[0])
    c.hline(3, 25, 44, kuro[0])

    # Upper carved lotus-petal socket pedestal (연화 대좌, x=5..23, y=33..38)
    c.hline(6, 22, 33, kuro[0])
    c.hline(6, 22, 34, wh[5])
    c.rect(5, 35, 23, 38, st[4])
    c.vline(5, 34, 38, kuro[0])
    c.vline(23, 34, 38, kuro[0])
    for lx in (7, 10, 13, 16, 19):
        c.px(lx, 35, wh[5] if lx < 16 else st[5])
        c.px(lx, 36, st[5] if lx < 16 else st[3])
        c.px(lx + 1, 36, st[2])
        c.px(lx, 37, st[2])
    c.hline(6, 22, 38, st[1])

    # Creeping mountain moss on left pedestal corner
    c.rect(4, 40, 6, 42, moss[3])
    c.px(5, 39, fol[4])
    c.px(7, 42, moss[2])
    c.px(4, 43, fol[2])

    # --------------------------------------------------------------------------
    # Towering Rugged Natural Crag Boulder (기암 괴석비, y=1..34)
    #   Jagged sword-peak crag with distinct left shoulder spur & 3/4 top planes!
    # --------------------------------------------------------------------------
    crag_rows: list[tuple[int, int, int]] = [
        (15, 16, 17),  # y=1  jagged sword-peak summit
        (14, 16, 18),  # y=2
        (13, 17, 19),  # y=3
        (12, 17, 20),  # y=4
        (11, 18, 21),  # y=5
        (8, 18, 21),   # y=6  sharp left crag spur juts out!
        (7, 18, 22),   # y=7
        (6, 18, 22),   # y=8
        (6, 19, 23),   # y=9
        (5, 19, 23),   # y=10 rugged upper crag overhang
        (5, 19, 23),   # y=11
        (6, 19, 24),   # y=12 widest jagged shoulder
        (6, 19, 24),   # y=13
        (6, 19, 23),   # y=14
        (7, 18, 23),   # y=15 crag cleft
        (7, 18, 22),   # y=16
        (6, 18, 22),   # y=17
        (6, 18, 23),   # y=18
        (6, 18, 22),   # y=19
        (7, 18, 21),   # y=20 waist bound by talisman sash
        (7, 18, 21),   # y=21
        (7, 18, 22),   # y=22
        (6, 18, 22),   # y=23
        (6, 18, 23),   # y=24 lower crag swell
        (6, 18, 23),   # y=25
        (7, 18, 22),   # y=26
        (7, 18, 22),   # y=27
        (7, 18, 21),   # y=28
        (7, 18, 21),   # y=29
        (7, 18, 21),   # y=30
        (8, 18, 21),   # y=31
        (8, 17, 20),   # y=32
        (8, 17, 20),   # y=33
        (8, 17, 20),   # y=34 socket base
    ]

    for idx, (xl, xf, xr) in enumerate(crag_rows):
        y = 1 + idx
        for x in range(xl, xr + 1):
            if x == xl or x == xr or idx == 0:
                c.px(x, y, kuro[0])
                continue
            if y <= 8 and x <= xf:
                # Bright sky-facing 3/4 top granite facets
                col = kaw[7] if x <= xl + 3 else kaw[6]
            elif y <= 13 and x <= xl + 3:
                col = kaw[6] if y % 2 == 0 else st[6]
            elif x <= xl + 1:
                col = st[6] if y < 22 else st[5]
            elif x <= xf:
                if (x + y * 2) % 11 == 0:
                    col = kaw[3]
                elif y < 18:
                    col = kaw[4] if x < 15 else st[4]
                else:
                    col = st[4] if x < 15 else kaw[3]
            else:
                col = kaw[2] if (x == xf + 1 and y < 18) else (kaw[1] if x < xr - 1 else st[0])
            c.px(x, y, col)

    # Craggy angular rock facets & chisel scar lines
    c.line(7, 7, 10, 12, kaw[7])
    c.line(10, 6, 11, 10, kaw[2])  # cleft shadow behind left crag spur
    c.line(15, 3, 18, 9, kaw[5])
    c.line(8, 15, 10, 18, kaw[2])
    c.line(17, 24, 19, 29, kaw[1])

    # --------------------------------------------------------------------------
    # Deeply Engraved Vertical Crimson `red` Calligraphy Strokes (NO Latin text!)
    # --------------------------------------------------------------------------
    # Glyph 1 (y=8..12, x=12..16): recessed chisel shadow + crimson seal brush
    c.hline(12, 16, 8, red[0])
    c.hline(12, 16, 9, red[4])
    c.px(14, 9, red[5])
    c.vline(13, 10, 12, red[4])
    c.vline(15, 10, 12, red[3])
    c.px(14, 11, red[5])

    # Glyph 2 (y=14..18, x=12..16): symmetric warning seal strokes
    c.px(14, 14, red[5])
    c.px(13, 14, red[0])
    c.hline(12, 16, 15, red[4])
    c.px(12, 16, red[0])
    c.rect(13, 16, 15, 17, red[4])
    c.px(14, 16, red[5])
    c.hline(12, 16, 18, red[3])

    # Glyph 3 (below sash, y=24..27, x=12..16): carved sword-ward glyph
    c.hline(12, 16, 24, red[4])
    c.px(14, 24, red[5])
    c.px(14, 25, red[5])
    c.px(12, 26, red[4])
    c.px(16, 26, red[3])
    c.hline(13, 15, 27, red[4])
    c.px(13, 25, red[0])

    # Glyph 4 (y=29..32, x=12..16): base boundary seal mark
    c.rect(13, 29, 15, 31, red[3])
    c.px(14, 29, red[5])
    c.px(12, 30, red[4])
    c.px(16, 30, red[3])
    c.hline(13, 15, 32, red[2])

    # --------------------------------------------------------------------------
    # Fluttering `red`/`yellow` Talisman Cloth & Golden Paper Charm (y=18..29)
    # --------------------------------------------------------------------------
    c.hline(6, 22, 20, red[1])
    c.hline(6, 22, 21, red[4])
    c.hline(7, 21, 22, red[2])
    for gx in (7, 10, 13, 16, 19):
        c.px(gx, 20, yel[5])
        c.px(gx + 1, 21, yel[4])

    # Hanging golden-yellow paper talisman strip on front-left (황부, x=8..10, y=22..28)
    c.rect(8, 22, 10, 27, yel[4])
    c.vline(8, 22, 27, yel[5])
    c.vline(10, 22, 27, ora[3])
    c.px(9, 28, yel[4])
    c.px(9, 23, red[3])
    c.px(9, 25, red[4])
    c.px(9, 26, red[2])

    # Ceremonial knot at right hip (x=20..23, y=20..23)
    c.rect(20, 20, 23, 22, red[3])
    c.px(21, 20, yel[5])
    c.px(22, 21, red[5])
    c.px(21, 22, yel[4])

    # Upper streaming ribbon (y=18..21, x=23..30)
    upper_ribbon = [
        (23, 20, red[4]), (24, 19, red[5]), (25, 19, yel[4]),
        (24, 20, red[3]), (25, 20, red[4]), (26, 19, red[5]), (27, 18, yel[5]),
        (26, 20, red[3]), (27, 19, red[4]), (28, 18, red[4]), (29, 18, yel[4]),
        (28, 19, red[2]), (29, 19, red[3]), (30, 19, yel[5]),
        (24, 21, kuro[0]), (26, 21, kuro[0]), (28, 20, kuro[0]),
    ]
    for rx, ry, rcol in upper_ribbon:
        c.px(rx, ry, rcol)

    # Lower streaming ribbon (y=23..28, x=22..29)
    lower_ribbon = [
        (22, 23, red[4]), (23, 23, red[5]), (24, 24, red[4]), (25, 24, yel[4]),
        (23, 24, red[2]), (24, 25, red[3]), (25, 25, red[4]), (26, 25, red[5]),
        (26, 26, red[3]), (27, 26, red[4]), (28, 27, yel[5]),
        (27, 27, red[2]), (28, 28, red[3]), (29, 28, yel[4]),
        (23, 25, kuro[0]), (25, 26, kuro[0]), (27, 28, kuro[0]),
    ]
    for rx, ry, rcol in lower_ribbon:
        c.px(rx, ry, rcol)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)
    allowed = load_palette(PALETTE_PATH)

    builders = [
        ("mu-bld-shanmen-pailou.png", build_shanmen_pailou),
        ("mu-wall-courtyard-h.png", build_courtyard_wall_h),
        ("mu-wall-courtyard-v.png", build_courtyard_wall_v),
        ("mu-wall-bamboo-fence.png", build_bamboo_fence),
        ("mu-prop-cliff-stairs.png", build_cliff_stairs),
        ("mu-prop-sect-monolith.png", build_sect_monolith),
    ]

    all_ok = True
    for filename, fn in builders:
        canvas = fn()
        out_path = _stage_dir / filename
        canvas.to_image().save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{filename:30s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:16]} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        _stage_tmp.cleanup()
        raise SystemExit(1)
    for _f in _stage_dir.glob('*.png'):
        shutil.copy2(_f, OUT_DIR / _f.name)
    _stage_tmp.cleanup()


if __name__ == "__main__":
    main()
