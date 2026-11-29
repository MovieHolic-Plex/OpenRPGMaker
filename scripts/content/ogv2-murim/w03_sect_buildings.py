#!/usr/bin/env python3
"""OGv2 Murim Worker MU-03 — Sect Halls, Forge, Clinic & Unorthodox Cult Buildings (1-Pass).

Generates 6 authentic 3/4 top-down Wuxia architectural sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha, zero #000000, zero ASCII text):
  1. mu-bld-martial-dojo.png   (96x96,  6x6, south door dx=2..3, dy=5) — Martial Training Hall
  2. mu-bld-zhangmen-hall.png  (96x80,  6x5, south door dx=2..3, dy=4) — Sect Leader's Residence
  3. mu-bld-sword-forge.png    (96x80,  6x5, south door dx=2,    dy=4) — Master Swordsmith Forge
  4. mu-bld-medicine-hall.png  (80x80,  5x5, south door dx=2,    dy=4) — Valley Healer's Herbal Clinic
  5. mu-bld-demon-hall.png     (112x96, 7x6, south door dx=3,    dy=5) — Unorthodox Demon Cult Sanctum
  6. mu-bld-teahouse.png       (80x80,  5x5, south door dx=2,    dy=4) — Jianghu Wayside Bamboo Teahouse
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
# Shared Wuxia Architectural Primitives
# ==============================================================================
def _draw_timber_column(
    c: Canvas, x: int, y0: int, y1: int, width: int = 3, *, style: str = "wood"
) -> None:
    wd = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    mp = R["maple"]
    yel = R["yellow"]
    st = R["stone"]
    wh = R["white"]
    kuro = R["kuro"]

    for y in range(y0, y1 + 1):
        under = y < y0 + 2
        if style == "red":
            c0 = red[0]
            c1 = red[2] if under else red[4]
            c2 = red[1] if under else red[2]
        elif style == "demon":
            c0 = kuro[0]
            c1 = mp[2] if under else red[3]
            c2 = mp[1] if under else mp[2]
        else:
            c0 = wd[0]
            c1 = wd[3] if under else ced[4]
            c2 = wd[2] if under else wd[4]
        c.px(x, y, c0)
        if width >= 2:
            c.px(x + 1, y, c1)
        if width >= 3:
            c.px(x + 2, y, c2)
        if width >= 4:
            c.px(x + 3, y, c0)

    if style in ("red", "demon"):
        c.hline(x, x + width - 1, y1 - 2, yel[3] if style == "red" else red[4])

    px0, px1 = x - 1, x + width
    if style == "red":
        c.hline(px0 + 1, px1 - 1, y1 - 1, wh[5])
        c.hline(px0, px1, y1, wh[3])
        c.hline(px0, px1, y1 + 1, st[2])
    elif style == "demon":
        c.hline(px0 + 1, px1 - 1, y1 - 1, kuro[3])
        c.hline(px0, px1, y1, kuro[1])
        c.hline(px0, px1, y1 + 1, kuro[0])
    else:
        c.hline(px0 + 1, px1 - 1, y1 - 1, st[4])
        c.hline(px0, px1, y1, st[2])
        c.hline(px0, px1, y1 + 1, st[0])


def _draw_red_lantern(c: Canvas, cx: int, y_top: int, *, large: bool = False) -> None:
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    kuro = R["kuro"]
    c.px(cx, y_top, kuro[1])
    if large:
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
    else:
        c.px(cx, y_top + 1, yel[4])
        c.rect(cx - 1, y_top + 2, cx + 1, y_top + 4, red[3])
        c.px(cx - 1, y_top + 3, red[4])
        c.px(cx, y_top + 3, ora[5])
        c.px(cx, y_top + 2, yel[5])
        c.px(cx, y_top + 5, yel[3])
        c.px(cx, y_top + 6, red[4])


def _draw_dougong_band(c: Canvas, x0: int, x1: int, y: int, *, style: str = "wood") -> None:
    dw = R["darkwood"]
    ced = R["cedar"]
    red = R["red"]
    mp = R["maple"]
    yel = R["yellow"]
    mid = R["midori"]
    kuro = R["kuro"]

    c.hline(x0, x1, y, kuro[0] if style == "demon" else dw[0])
    c.hline(x0, x1, y + 1, mp[1] if style == "demon" else dw[1])
    c.hline(
        x0,
        x1,
        y + 2,
        red[2] if style in ("jade_gold", "demon") else ced[2],
    )
    for bx in range(x0 + 3, x1 - 2, 6):
        if style == "jade_gold":
            c.hline(bx - 1, bx + 1, y, mid[4])
            c.px(bx, y + 1, yel[4])
            c.px(bx - 1, y + 1, red[4])
            c.px(bx + 1, y + 1, red[3])
        elif style == "demon":
            c.hline(bx - 1, bx + 1, y, red[3])
            c.px(bx, y + 1, red[4])
            c.px(bx - 1, y + 1, mp[2])
            c.px(bx + 1, y + 1, mp[2])
        else:
            c.hline(bx - 1, bx + 1, y, ced[4])
            c.px(bx, y + 1, ced[5])
            c.px(bx - 1, y + 1, ced[2])


def _draw_wuxia_sweeping_roof(
    c: Canvas,
    rx0: int,
    rx1: int,
    y_ridge: int,
    ex0: int,
    ex1: int,
    y_eave: int,
    style: str = "kawara",
    *,
    lift_max: int = 4,
    wing_w: int = 14,
    draw_ridge: bool = True,
    trim_mode: str = "none",
) -> None:
    """Draw a generous 3/4 Wuxia tiled roof with curved flying eaves (처마 곡선) and hip ridges."""
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    mid = R["midori"]
    teal = R["teal"]
    yel = R["yellow"]
    rt = R["rooftile"]
    cha = R["cha"]
    st = R["straw"]
    ced = R["cedar"]
    navy = R["navy"]
    red = R["red"]
    mp = R["maple"]
    dw = R["darkwood"]

    if style == "kawara":
        shades = [kuro[0], kaw[0], kaw[1], kaw[2], kaw[3], kaw[4], kaw[5]]
        acc = [kuro[0], ib[1], kaw[2], ib[4], kaw[6]]
        outline = kuro[0]
        hip_hi, hip_lo = kaw[5], kaw[4]
    elif style == "ibushi":
        shades = [kuro[0], kuro[1], ib[1], ib[2], ib[3], ib[4], ib[5]]
        acc = [kuro[0], kuro[1], kaw[1], ib[3], ib[6]]
        outline = kuro[0]
        hip_hi, hip_lo = ib[5], ib[4]
    elif style == "emerald":
        shades = [teal[0], mid[1], teal[1], mid[3], teal[3], teal[4], teal[5]]
        acc = [mid[0], mid[2], teal[2], mid[4], mid[6]]
        outline = teal[0]
        hip_hi, hip_lo = mid[6], teal[4]
    elif style == "herbal_gold":
        shades = [cha[0], cha[1], cha[2], rt[3], cha[4], rt[4], rt[5]]
        acc = [cha[0], rt[1], cha[3], cha[5], rt[6]]
        outline = cha[0]
        hip_hi, hip_lo = cha[6], cha[5]
    elif style == "demon":
        shades = [kuro[0], navy[0], kuro[1], navy[1], kuro[2], navy[2], kuro[3]]
        acc = [kuro[0], mp[0], navy[1], mp[2], navy[3]]
        outline = kuro[0]
        hip_hi, hip_lo = red[4], mp[4]
    elif style == "thatch":
        shades = [ced[0], st[0], ced[2], st[1], st[2], st[3], st[4]]
        acc = [ced[0], ced[1], ced[3], st[2], st[5]]
        outline = ced[0]
        hip_hi, hip_lo = ced[5], ced[4]
    else:
        shades = [kuro[0], kuro[1], kuro[2], ib[2], ib[3], ib[4], ib[5]]
        acc = [kuro[0], kaw[1], kaw[2], kuro[4], ib[6]]
        outline = kuro[0]
        hip_hi, hip_lo = ib[5], ib[4]

    if trim_mode == "gold":
        hip_hi, hip_lo = yel[4], yel[3]
    elif trim_mode == "crimson":
        hip_hi, hip_lo = red[4], mp[4]

    cx = (ex0 + ex1) / 2.0
    span_h = max(1, y_eave - y_ridge)

    def eave_y_at(x: int) -> int:
        d_left = x - ex0
        d_right = ex1 - x
        d = min(d_left, d_right)
        if d < wing_w:
            u = (wing_w - d) / float(wing_w)
            return y_eave - int(round(lift_max * (u ** 1.65)))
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
        lit = 1 if x < cx - 3 else (0 if x < cx + 10 else -1)
        for y in range(yt, ye + 1):
            t = (y - y_ridge) / float(span_h)
            if style == "thatch":
                # Layered rustic reed/cedar bundles with horizontal bamboo binding
                reed = (x + (y // 2) * 3) % 5
                if y == yt:
                    c.px(x, y, outline)
                    continue
                if y == ye:
                    c.px(x, y, st[4] if x % 2 == 0 else ced[3])
                    continue
                if y in (yt + span_h // 2, ye - 3):
                    c.px(x, y, ced[4] if x % 3 != 0 else R["moss"][2])
                    continue
                base_idx = 3 if t < 0.4 else (4 if t < 0.75 else 5)
                idx = max(1, min(6, base_idx + lit + (1 if reed == 0 else (-1 if reed == 3 else 0))))
                c.px(x, y, shades[idx])
                continue

            fan = (x - cx) / (0.86 + 0.22 * t)
            rib_mod = int(round(fan + 240)) % 3
            course = (y - ye) % 4 == 0
            if y == yt:
                c.px(x, y, outline)
                continue
            if y == ye:
                if rib_mod == 0:
                    if trim_mode == "gold":
                        c.px(x, y, yel[4])
                    elif trim_mode == "crimson":
                        c.px(x, y, red[4])
                    else:
                        c.px(x, y, shades[6])
                elif rib_mod == 1:
                    c.px(x, y, shades[4])
                else:
                    c.px(x, y, shades[1])
                continue

            base_idx = 2 if t < 0.25 else (3 if t < 0.65 else 4)
            idx = max(1, min(6, base_idx + lit + (1 if rib_mod == 0 else (-1 if rib_mod == 2 else 0))))
            if course and rib_mod != 0:
                idx = max(1, idx - 1)
            col = acc[min(4, max(1, idx - 1))] if ((x * 3 + y * 5) % 13 == 0) else shades[idx]
            c.px(x, y, col)

        c.px(x, ye + 1, outline)
        if ex0 + 2 <= x <= ex1 - 2:
            c.px(x, ye + 2, kuro[0] if style == "demon" else dw[0])

    # Sweeping diagonal hip ridges (추녀마루)
    ey_l = eave_y_at(ex0)
    ey_r = eave_y_at(ex1)
    c.line(rx0, y_ridge + 1, ex0, ey_l, hip_hi)
    c.line(rx0 + 1, y_ridge + 2, ex0 + 2, ey_l, outline)
    c.line(rx1, y_ridge + 1, ex1, ey_r, hip_lo)
    c.line(rx1 - 1, y_ridge + 2, ex1 - 2, ey_r, outline)

    # Upturned flying eave horn tips (비첨)
    c.px(ex0 - 1, ey_l - 1, outline)
    c.px(ex0, ey_l - 1, hip_hi)
    c.px(ex0 + 2, ey_l - 1, shades[5])
    c.px(ex1 + 1, ey_r - 1, outline)
    c.px(ex1, ey_r - 1, hip_lo)
    c.px(ex1 - 2, ey_r - 1, shades[4])

    if trim_mode == "crimson":
        # Extra spiked demon eave barbs
        c.px(ex0 - 2, ey_l - 2, red[4])
        c.px(ex0 - 1, ey_l - 2, mp[3])
        c.px(ex1 + 2, ey_r - 2, red[3])
        c.px(ex1 + 1, ey_r - 2, mp[2])

    if draw_ridge:
        c.hline(rx0, rx1, y_ridge - 3, outline)
        if trim_mode == "gold":
            r_top = yel[4]
            r_mid = yel[2]
        elif trim_mode == "crimson":
            r_top = red[4]
            r_mid = mp[3]
        elif style == "herbal_gold":
            r_top = cha[6]
            r_mid = cha[4]
        else:
            r_top = ib[6]
            r_mid = ib[4]
        c.hline(rx0, rx1, y_ridge - 2, r_top)
        for x in range(rx0 + 1, rx1):
            c.px(x, y_ridge - 1, r_mid if x % 2 == 0 else shades[2])
        c.hline(rx0, rx1, y_ridge, shades[1])
        c.hline(rx0 + 1, rx1 - 1, y_ridge + 1, outline)

        # Left & right Chimi (치미) finials
        fin_hi = yel[4] if trim_mode == "gold" else (red[4] if trim_mode == "crimson" else r_top)
        fin_lo = yel[3] if trim_mode == "gold" else (mp[4] if trim_mode == "crimson" else r_mid)
        c.vline(rx0 - 1, y_ridge - 6, y_ridge - 1, outline)
        c.vline(rx0, y_ridge - 7, y_ridge - 2, fin_hi)
        c.vline(rx0 + 1, y_ridge - 6, y_ridge - 2, fin_lo)
        c.px(rx0 + 2, y_ridge - 6, fin_hi)

        c.vline(rx1 + 1, y_ridge - 6, y_ridge - 1, outline)
        c.vline(rx1, y_ridge - 7, y_ridge - 2, fin_lo)
        c.vline(rx1 - 1, y_ridge - 6, y_ridge - 2, shades[3])
        c.px(rx1 - 2, y_ridge - 6, fin_hi)


# ==============================================================================
# 1. mu-bld-martial-dojo.png (96x96, 6x6, south door at dx=2..3, dy=5)
# ==============================================================================
def build_martial_dojo() -> Canvas:
    c = Canvas(96, 96)
    kuro = R["kuro"]
    kaw = R["kawara"]
    ib = R["ibushi"]
    wd = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    st = R["stone"]
    fl = R["flagstone"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    steel = R["steel"]
    pav = R["pavement"]
    moss = R["moss"]

    # Ground contact shadow
    c.rect(5, 86, 90, 92, pav[1])
    c.rect(7, 87, 88, 91, pav[0])
    c.rect(29, 90, 66, 95, pav[0])

    # Raised stone foundation plinth (x=6..89, y=82..89)
    c.rect(6, 82, 89, 89, st[0])
    c.hline(7, 88, 82, st[5])
    c.hline(7, 88, 83, st[4])
    for y in range(84, 89):
        for x in range(7, 89):
            col = st[3] if x < 48 else st[2]
            if (x + (y // 2) * 6) % 10 == 0:
                col = st[1]
            elif y == 84 and x % 9 == 3:
                col = st[5]
            c.px(x, y, col)
    c.hline(6, 89, 89, kuro[0])

    # Timber Facade Body (x=8..87, y=45..82)
    c.rect(8, 45, 87, 82, dw[0])
    # Heavy cedar upper tie-beam
    c.rect(9, 46, 86, 49, wd[3])
    c.hline(9, 86, 46, ced[4])

    # Left & Right Lattice Window Bays: (11..28) and (67..84)
    for bx0, bx1 in ((11, 28), (67, 84)):
        # Cream plaster upper transom
        c.rect(bx0, 50, bx1, 53, cr[4] if bx0 < 48 else cr[3])
        c.hline(bx0, bx1, 53, wd[2])
        # Cedar geometric lattice window (y=54..71)
        c.rect(bx0 + 1, 54, bx1 - 1, 71, dw[1])
        c.box_outline(bx0 + 1, 54, bx1 - 1, 71, ced[4])
        # Warm interior training lantern glow
        c.rect(bx0 + 3, 58, bx1 - 3, 67, ora[1])
        c.rect(bx0 + 5, 60, bx1 - 5, 65, ora[3])
        c.px((bx0 + bx1) // 2, 62, yel[4])
        for lx in range(bx0 + 3, bx1 - 1, 3):
            c.vline(lx, 55, 70, ced[4] if bx0 < 48 else ced[3])
        for ly in (59, 64, 68):
            c.hline(bx0 + 2, bx1 - 2, ly, ced[3])
        # Heavy cedar sill & vertical timber wainscot (y=72..81)
        c.hline(bx0, bx1, 72, ced[5])
        for x in range(bx0, bx1 + 1):
            c.vline(x, 73, 81, wd[4] if x % 3 != 0 else wd[1])

    # Left Exterior Martial Spear & Halberd Rack (병장기 거치대, x=11..25, y=67..87)
    c.hline(12, 24, 77, ced[4])
    c.hline(12, 24, 83, wd[3])
    c.vline(12, 75, 86, wd[2])
    c.vline(24, 75, 86, wd[2])
    for sx in (15, 18, 21):
        c.vline(sx, 69, 86, ced[5])
        c.vline(sx, 64, 67, steel[5])
        c.px(sx, 63, steel[6])
        c.px(sx - 1, 68, red[4])  # red horsehair spear tassel
        c.px(sx + 1, 68, red[3])

    # Right Exterior Stone Strength-Locks (석쇄 단련기구, x=71..84, y=80..88)
    for lx in (72, 79):
        c.rect(lx, 83, lx + 4, 87, fl[3])
        c.hline(lx, lx + 4, 83, fl[5])
        c.hline(lx + 1, lx + 3, 81, fl[4])
        c.px(lx + 2, 82, kuro[1])

    # Central Double Open Training Hall Doors (dx=2..3 -> x=32..63, y=50..83)
    c.rect(32, 50, 63, 83, dw[0])
    c.box_outline(32, 50, 63, 82, ced[4])
    # Folded open cedar-and-brass double door leaves: left (33..39) & right (56..62)
    for dx0, dx1 in ((33, 39), (56, 62)):
        c.rect(dx0, 51, dx1, 81, wd[3])
        c.box_outline(dx0, 51, dx1, 81, ced[5])
        for ly in range(54, 69, 3):
            c.hline(dx0 + 1, dx1 - 1, ly, ced[4])
        c.vline((dx0 + dx1) // 2, 52, 69, ced[3])
        # Brass door studs on lower panel
        c.px(dx0 + 2, 73, yel[4])
        c.px(dx1 - 2, 73, yel[4])
        c.px(dx0 + 2, 77, yel[3])
        c.px(dx1 - 2, 77, yel[3])

    # Open Dojo Interior (x=40..55, y=51..82): floorboards, martial wall scroll & wooden dummy!
    c.rect(40, 51, 55, 72, dw[1])
    c.rect(40, 73, 55, 82, fw[2])
    for fy in (75, 78, 81):
        c.hline(40, 55, fy, fw[1])
    c.rect(42, 75, 49, 80, R["straw"][3])  # woven sparring mat gleam
    # Back wall round Taiji martial shield/emblem
    c.disc(45, 60, 3, cr[5])
    c.px(44, 59, kuro[1])
    c.px(46, 61, red[3])
    # Wooden training dummy (목인장) inside right of portal
    c.vline(52, 60, 74, ced[4])
    c.vline(53, 60, 74, wd[3])
    c.hline(49, 54, 64, ced[5])  # upper peg arms
    c.hline(50, 54, 67, ced[4])  # middle peg arm
    c.hline(50, 54, 73, wd[2])   # base frame

    # 4 Sturdy Timber Columns
    for col_x in (8, 29, 64, 85):
        _draw_timber_column(c, col_x, 46, 82, width=3, style="wood")

    # Red Silk Lanterns flanking the open training hall doors
    _draw_red_lantern(c, 30, 51, large=True)
    _draw_red_lantern(c, 65, 51, large=True)

    # Stepped Stone Threshold at South Center (dx=2..3, dy=5 -> x=32..63, y=83..95)
    for si, sy in enumerate((83, 87, 91)):
        sx0 = 32
        sx1 = 63
        c.hline(sx0, sx1, sy, fl[5])
        c.hline(sx0, sx1, sy + 1, st[4])
        c.hline(sx0, sx1, sy + 2, st[2])
        c.hline(sx0, sx1, sy + 3, kuro[1])
        # Subtle central mortar joints
        c.px(40, sy + 1, st[2])
        c.px(48, sy + 1, st[2])
        c.px(56, sy + 1, st[2])
    # Flanking carved stone cheek blocks (x=29..31 and x=64..66, y=83..94)
    for cx0 in (29, 64):
        c.rect(cx0, 83, cx0 + 2, 94, st[3])
        c.hline(cx0, cx0 + 2, 83, st[5])
        c.vline(cx0 + 2, 84, 94, st[1])
        c.hline(cx0, cx0 + 2, 94, kuro[0])
    # Bottom row threshold lip on y=95 across dx=2..3 (x=32..63)
    c.hline(32, 63, 94, fl[4])
    c.hline(32, 63, 95, st[1])

    # Sweeping Kawara Dark-Grey Tiled Hip-and-Gable Roof (y=4..44, ~42% of 96px!)
    _draw_dougong_band(c, 8, 87, 43, style="wood")
    _draw_wuxia_sweeping_roof(
        c,
        rx0=16, rx1=79, y_ridge=11,
        ex0=2, ex1=93, y_eave=41,
        style="kawara", lift_max=5, wing_w=15,
        draw_ridge=True, trim_mode="none",
    )
    # Hip-and-gable triangular side gable pockets (팔작 합각, under ridge ends)
    for gx, dir_s in ((17, 1), (78, -1)):
        for dy_g in range(1, 6):
            span = dy_g
            x_a = gx if dir_s == 1 else gx - span
            x_b = gx + span if dir_s == 1 else gx
            c.hline(x_a, x_b, 12 + dy_g, dw[1] if dy_g in (1, 5) else cr[3])
        c.hline(gx - (5 if dir_s == -1 else 0), gx + (5 if dir_s == 1 else 0), 18, ced[3])
    # Subtle moss tufts on weathered kawara tiles
    for mx, my in ((24, 32), (25, 33), (70, 35), (71, 35)):
        c.px(mx, my, moss[3])

    # Central Hip-and-Gable Front Pediment Accent & Ridge Martial Halberd Finial
    # Ridge ornament (x=45..50, y=3..9): bronze lotus base + upright martial spearhead
    c.hline(44, 51, 8, R["cha"][5])
    c.rect(46, 5, 49, 7, yel[3])
    c.vline(47, 2, 6, yel[5])
    c.vline(48, 3, 6, yel[4])
    c.px(45, 5, red[4])
    c.px(50, 5, red[3])

    # Ornate Martial Hall Plaque under Eave Center (연무관 현판, zero ASCII, x=36..59, y=41..49)
    c.rect(36, 41, 59, 49, kuro[0])
    c.box_outline(37, 42, 58, 48, ced[5])
    c.rect(38, 43, 57, 47, wd[1])
    # Pictorial crossed golden halberds & central martial drum emblem
    c.disc(47, 45, 1, yel[5])
    c.line(41, 47, 45, 43, yel[4])
    c.line(54, 47, 50, 43, yel[4])
    c.px(41, 44, red[4])
    c.px(54, 44, red[4])

    return c


# ==============================================================================
# 2. mu-bld-zhangmen-hall.png (96x80, 6x5, south door at dx=2..3, dy=4)
# ==============================================================================
def build_zhangmen_hall() -> Canvas:
    c = Canvas(96, 80)
    kuro = R["kuro"]
    teal = R["teal"]
    mid = R["midori"]
    yel = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    ora = R["orange"]
    ced = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["stone"]
    navy = R["navy"]
    pav = R["pavement"]

    # Ground contact shadow
    c.rect(6, 70, 89, 76, pav[1])
    c.rect(8, 71, 87, 75, pav[0])
    c.rect(30, 74, 65, 79, pav[0])

    # Dignified Stone Sumeru Terrace (x=7..88, y=66..73)
    c.rect(7, 66, 88, 73, st[0])
    c.hline(8, 87, 66, wh[6])
    c.hline(8, 87, 67, st[5])
    for y in range(68, 73):
        for x in range(8, 88):
            col = st[4] if x < 48 else st[3]
            if (x % 12) in (0, 11):
                col = st[2]
            elif y == 70 and (x % 12) in (4, 5, 6, 7):
                col = wh[5]
            c.px(x, y, col)
    c.hline(7, 88, 73, kuro[1])

    # White Plaster & Vermilion Pillar Front Wall (x=9..86, y=37..66)
    c.rect(9, 37, 86, 66, dw[0])
    # Vermilion & jade-gold architrave beam
    c.rect(10, 38, 85, 40, red[2])
    c.hline(10, 85, 38, red[4])
    for x in range(15, 82, 8):
        c.px(x, 39, yel[4])
        c.px(x + 1, 39, teal[4])

    # Left & Right White Plaster Bays with Circular Moon-Window Lattices!
    for bx0, bx1, mcx in ((12, 29, 20), (66, 83, 74)):
        lit_side = bx0 < 48
        c.rect(bx0, 41, bx1, 62, wh[5] if lit_side else wh[4])
        c.hline(bx0, bx1, 41, cw[3])
        # Subtle grey-stone lower dado wainscot (y=62..65)
        c.rect(bx0, 62, bx1, 65, st[3] if lit_side else st[2])
        c.hline(bx0, bx1, 62, cw[4])

        # Circular Moon-Window Lattice (원형 월창 격자, center=(mcx, 51), r=6)
        mcy = 51
        c.disc(mcx, mcy, 6, red[2])
        c.disc(mcx, mcy, 5, dw[0])
        # Warm scholarly interior glow + jade bamboo shadow
        c.disc(mcx, mcy, 3, ora[2])
        c.disc(mcx, mcy, 2, ora[4])
        c.px(mcx, mcy - 1, yel[5])
        # Delicate ice-ray / grid lattice inside circular moon window
        c.vline(mcx - 2, mcy - 4, mcy + 4, ced[4])
        c.vline(mcx + 2, mcy - 4, mcy + 4, ced[4])
        c.hline(mcx - 4, mcx + 4, mcy - 2, ced[4])
        c.hline(mcx - 4, mcx + 4, mcy + 2, ced[4])
        # Crisp circular crimson trim highlight
        c.px(mcx - 4, mcy - 4, red[4])
        c.px(mcx - 5, mcy - 2, red[4])
        c.px(mcx - 2, mcy - 5, red[4])

    # Central South Double Door on Terrace (dx=2..3 -> x=32..63, y=44..66)
    c.rect(33, 44, 62, 66, dw[0])
    c.box_outline(33, 44, 62, 65, red[4])
    # Vermilion & gold lattice double doors (left leaf 34..42, right leaf 53..61, open center 43..52)
    for dx0, dx1 in ((34, 42), (53, 61)):
        c.rect(dx0, 45, dx1, 64, red[2])
        c.box_outline(dx0, 45, dx1, 64, red[3])
        for ly in range(47, 58, 3):
            c.hline(dx0 + 1, dx1 - 1, ly, yel[3])
        c.vline((dx0 + dx1) // 2, 46, 57, yel[4])
        # Gilded ring knockers
        c.px((dx0 + dx1) // 2, 60, yel[5])
        c.px((dx0 + dx1) // 2, 61, yel[3])

    # Dignified Sect Leader Interior (x=43..52, y=45..65): polished wood, jade screen & censer
    c.rect(43, 45, 52, 57, navy[0])
    c.rect(43, 58, 52, 65, fw[3])
    c.rect(45, 48, 50, 54, teal[2])
    c.box_outline(45, 48, 50, 54, yel[3])
    c.px(47, 50, teal[5])
    c.px(48, 51, wh[6])
    # Golden tripod incense burner on threshold table
    c.rect(46, 58, 49, 60, yel[4])
    c.px(47, 57, yel[5])
    c.hline(35, 60, 65, wh[5])

    # 4 Vermilion Lacquered Pillars on White Plinths
    for col_x in (9, 30, 63, 84):
        _draw_timber_column(c, col_x, 38, 65, width=3, style="red")

    # Carved Stone Terrace Balustrades flanking entrance (x=8..29 and x=66..87, y=62..67)
    for rx0, rx1 in ((8, 29), (66, 87)):
        c.hline(rx0, rx1, 63, wh[6])
        c.hline(rx0, rx1, 64, cw[3])
        for px in range(rx0, rx1 + 1, 7):
            c.vline(px, 62, 66, wh[5])
            c.px(px, 61, yel[4])

    # South Stone Terrace Stairway at dx=2..3, dy=4 (x=32..63, y=67..79)
    for si, sy in enumerate((67, 71, 75)):
        c.hline(33, 62, sy, wh[6])
        c.hline(33, 62, sy + 1, st[5])
        c.hline(33, 62, sy + 2, st[3])
        c.hline(33, 62, sy + 3, st[1])
        # Central carved jade-stone spirit ramp (답도, x=44..51)
        c.hline(44, 51, sy + 1, cw[4])
        c.px(47, sy + 1, wh[6])
    # Flanking white-stone stair cheek rails & newel posts (x=31..32 and x=63..64)
    for nx in (31, 63):
        c.rect(nx, 66, nx + 1, 78, wh[5])
        c.vline(nx + 1, 67, 78, st[3])
        c.px(nx, 65, yel[4])
        c.hline(nx, nx + 1, 78, st[0])
    # Crisp bottom row landing on y=79 across dx=2..3 (x=32..63)
    c.hline(32, 63, 78, st[4])
    c.hline(32, 63, 79, st[1])

    # Emerald-Glazed Sweeping Roof (teal/midori with yellow finials, y=3..36, ~42.5% of 80px)
    _draw_dougong_band(c, 9, 86, 35, style="jade_gold")
    _draw_wuxia_sweeping_roof(
        c,
        rx0=16, rx1=79, y_ridge=10,
        ex0=2, ex1=93, y_eave=33,
        style="emerald", lift_max=5, wing_w=15,
        draw_ridge=True, trim_mode="gold",
    )
    # Golden wind bells under upturned emerald eave horns
    for bx in (4, 91):
        c.px(bx, 30, yel[5])
        c.hline(bx - 1, bx + 1, 31, yel[3])
        c.px(bx, 32, ora[4])

    # Central Golden Lotus-Pearl Ridge Finial (x=45..50, y=2..7)
    c.hline(45, 50, 7, yel[3])
    c.disc(47, 5, 2, yel[4])
    c.px(47, 4, yel[5])
    c.px(47, 2, yel[5])
    c.px(47, 3, wh[6])

    # Ceremonial Plaque above Central Door (정심원 현판, zero ASCII, x=37..58, y=35..43)
    c.rect(37, 35, 58, 43, kuro[0])
    c.box_outline(38, 36, 57, 42, yel[4])
    c.rect(39, 37, 56, 41, navy[0])
    # Emerald jade cloud & golden lotus emblem
    c.disc(47, 39, 1, teal[5])
    c.px(47, 38, yel[5])
    c.hline(42, 44, 39, yel[4])
    c.hline(51, 53, 39, yel[4])

    return c


# ==============================================================================
# 3. mu-bld-sword-forge.png (96x80, 6x5, south door at dx=2, dy=4)
# ==============================================================================
def build_sword_forge() -> Canvas:
    c = Canvas(96, 80)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    br = R["brick"]
    st = R["stone"]
    fl = R["flagstone"]
    wd = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    steel = R["steel"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    pav = R["pavement"]

    # Ground contact shadow across workshop & open smithy yard
    c.rect(4, 71, 93, 77, pav[1])
    c.rect(6, 72, 91, 76, pav[0])
    c.rect(30, 74, 49, 79, pav[0])

    # Stone & Flagstone Base across Left Workshop (x=5..59) and Right Smithy Floor (x=59..92)
    c.rect(5, 67, 59, 75, st[0])
    for y in range(68, 75):
        for x in range(6, 59):
            c.px(x, y, fl[3] if (x + y * 3) % 7 != 0 else st[2])
    c.hline(6, 58, 67, fl[5])

    # Open Smithy Flagstone Work Floor on Right (cols 4..5 -> x=59..92, y=63..76)
    c.rect(59, 63, 92, 76, fl[1])
    for y in range(64, 75):
        for x in range(60, 92):
            col = fl[3] if (x + y) % 2 == 0 else fl[2]
            if x % 8 == 0 or y % 5 == 0:
                col = fl[1]
            c.px(x, y, col)
    c.hline(59, 92, 75, st[1])
    c.hline(59, 92, 76, kuro[0])

    # Left Main Workshop Facade (cols 0..3 -> x=6..58, y=38..67)
    c.rect(6, 38, 58, 67, dw[0])
    # Weathered cream plaster upper wall + rugged stone/brick lower wainscot
    c.rect(9, 40, 56, 56, cr[3])
    for y in range(57, 67):
        for x in range(9, 57):
            col = br[3] if ((x // 4) + y) % 2 == 0 else st[3]
            if y % 3 == 0:
                col = st[1]
            c.px(x, y, col)
    c.hline(9, 56, 56, ced[4])

    # Left Bay Forge Hearth Slatted Window (x=11..26, y=44..55) with warm inner glow
    c.rect(11, 44, 26, 55, dw[0])
    c.box_outline(11, 44, 26, 55, wd[3])
    c.rect(13, 46, 24, 53, red[2])
    c.rect(15, 48, 22, 52, ora[4])
    c.px(18, 50, yel[5])
    for lx in range(13, 25, 3):
        c.vline(lx, 45, 54, steel[2])
    # Stacked steel ingots & charcoal basket in front of left bay (x=10..26, y=64..74)
    c.rect(11, 68, 18, 73, wd[2])
    c.hline(11, 18, 68, kuro[2])
    c.px(13, 67, kuro[1])
    c.px(15, 67, red[3])  # glowing charcoal ember
    # Neat stack of raw Wuxia meteoric iron ingots
    c.rect(20, 70, 26, 73, steel[3])
    c.hline(21, 25, 69, steel[5])
    c.px(22, 69, steel[6])

    # South Workshop Doorway at dx=2, dy=4 (tile x=32..47 -> x=32..47, y=45..68)
    c.rect(32, 45, 47, 68, dw[0])
    c.box_outline(32, 45, 47, 67, wd[4])
    # Heavy studded timber door leaves ajar (33..35 and 44..46)
    for dx0, dx1 in ((33, 35), (44, 46)):
        c.rect(dx0, 46, dx1, 66, wd[3])
        c.px(dx0 + 1, 51, steel[4])
        c.px(dx0 + 1, 59, steel[4])
    # Lit workshop interior (x=36..43, y=46..67) with warm hearth reflection & hanging blades
    c.rect(36, 46, 43, 58, dw[1])
    c.rect(36, 59, 43, 67, fw[2])
    c.rect(38, 50, 41, 55, ora[3])
    c.px(39, 52, yel[5])
    c.vline(37, 48, 54, steel[5])

    # Forged Master Blades Rack right of door (x=50..56, y=51..67)
    c.hline(50, 56, 58, wd[3])
    c.hline(50, 56, 65, wd[2])
    for sx, shilt in ((51, yel[4]), (53, red[4]), (55, yel[3])):
        c.vline(sx, 53, 64, steel[5])
        c.px(sx, 52, steel[6])
        c.hline(sx - 1, sx + 1, 55, shilt)
        c.vline(sx, 50, 51, wd[4])

    # Heavy Workshop Timber Columns
    for col_x in (6, 29, 48, 57):
        _draw_timber_column(c, col_x, 39, 67, width=2 if col_x in (29, 48) else 3, style="wood")

    # Hanging Sword Emblem Signboard above dx=2 Door (zero ASCII, x=33..46, y=38..44)
    c.rect(33, 38, 46, 44, kuro[0])
    c.box_outline(34, 39, 45, 43, ced[4])
    c.hline(36, 42, 41, steel[6])  # gleaming horizontal sword blade
    c.vline(43, 40, 42, yel[4])    # golden sword crossguard
    c.px(44, 41, red[4])           # pommel tassel

    # Stepped Flagstone Threshold at dx=2, dy=4 (x=32..47, y=68..79)
    for sy in (68, 72, 76):
        c.hline(32, 47, sy, fl[5])
        c.hline(32, 47, sy + 1, fl[4])
        c.hline(32, 47, sy + 2, st[2])
        if sy + 3 < 80:
            c.hline(32, 47, sy + 3, kuro[1])
    c.vline(31, 68, 78, st[4])
    c.vline(48, 68, 78, st[2])
    c.hline(32, 47, 78, fl[4])
    c.hline(32, 47, 79, st[1])

    # Right Bay: Glowing Smelting Furnace, Anvil & Water Quench Barrel (cols 4..5 -> x=60..92)
    # 1) Glowing Brick & Stone Smelting Furnace (용광로, x=62..78, y=41..64)
    c.rect(63, 41, 77, 64, br[1])
    for y in range(42, 64):
        for x in range(64, 77):
            col = br[3] if ((x // 3) + (y // 2)) % 2 == 0 else br[2]
            if x < 68:
                col = br[4] if y % 3 != 0 else st[2]
            c.px(x, y, col)
    c.hline(62, 78, 41, st[4])
    c.hline(62, 78, 49, steel[2])  # iron reinforcement band
    # Furnace flue pipe rising under/through awning + stone hood cap & ember wisp
    c.rect(67, 19, 73, 40, st[2])
    c.vline(68, 19, 40, st[4])
    c.vline(73, 19, 40, kuro[1])
    c.hline(66, 74, 18, st[5])
    c.hline(66, 74, 19, kuro[1])
    c.px(70, 16, cw[4])
    c.px(71, 15, wh[5])
    c.px(72, 14, cw[3])
    # Roaring arched furnace mouth (x=66..74, y=52..63)
    c.rect(66, 53, 74, 63, kuro[0])
    c.hline(67, 73, 52, st[4])
    c.rect(67, 54, 73, 62, red[3])
    c.rect(68, 55, 72, 62, ora[4])
    c.rect(69, 57, 71, 62, yel[5])
    c.px(70, 59, wh[6])  # white-hot smelting core!
    # Warm firelight spill on flagstones in front of furnace
    c.hline(66, 74, 64, ora[3])
    c.hline(67, 73, 65, ora[1])

    # 2) Heavy Stone/Steel Anvil on Oak Stump (모루, x=64..74, y=67..74) + Glowing Blade
    c.rect(66, 71, 72, 74, wd[3])
    c.vline(67, 71, 74, ced[4])
    c.hline(63, 75, 68, steel[5])  # horned anvil top face
    c.px(62, 68, steel[4])         # anvil horn tip
    c.hline(64, 74, 69, steel[3])
    c.rect(66, 70, 72, 70, steel[1])
    # Red-hot forged blade & smith's hammer resting on anvil!
    c.hline(65, 71, 67, ora[5])
    c.hline(66, 69, 67, yel[5])
    c.px(73, 67, steel[6])

    # 3) Hooped Wooden Water Quench Barrel (담금질 물통, x=80..88, y=63..74)
    c.rect(81, 65, 87, 74, wd[3])
    c.vline(82, 65, 74, ced[4])
    c.vline(87, 65, 74, wd[1])
    c.hline(81, 87, 67, steel[2])  # upper iron hoop
    c.hline(81, 87, 72, steel[2])  # lower iron hoop
    # Cool blue/teal quench water surface at barrel rim (y=63..65)
    c.hline(81, 87, 63, ced[5])
    c.hline(82, 86, 64, gl[4])
    c.px(83, 64, gl[6])
    c.px(85, 64, R["blue"][4])

    # Open Timber Awning Roof on Right (cols 4..5 -> x=58..94, y=24..40) + Support Posts
    _draw_timber_column(c, 89, 40, 74, width=3, style="wood")
    for x in range(58, 95):
        lift = 2 if x >= 91 else (1 if x >= 88 else 0)
        yt = 24
        ye = 39 - lift
        for y in range(yt, ye + 1):
            if y == yt:
                c.px(x, y, kuro[0])
            elif y == ye:
                c.px(x, y, ced[5] if x % 3 == 0 else wd[3])
            else:
                rafter = (x % 4 == 0)
                c.px(x, y, kaw[3] if rafter else (ib[2] if (y % 3 == 0) else kaw[1]))
        c.px(x, ye + 1, kuro[0])
        c.px(x, ye + 2, dw[0])

    # Main Dark Ibushi/Kawara Tiled Workshop Roof on Left (cols 0..3 -> x=2..61, y=7..38)
    _draw_dougong_band(c, 6, 58, 37, style="wood")
    _draw_wuxia_sweeping_roof(
        c,
        rx0=10, rx1=53, y_ridge=11,
        ex0=2, ex1=61, y_eave=35,
        style="ibushi", lift_max=4, wing_w=12,
        draw_ridge=True, trim_mode="none",
    )

    # Tall Brick & Stone Chimney Stack rising from Left Roof (x=12..21, y=4..22) + Smoke
    c.rect(12, 6, 21, 22, kuro[0])
    for y in range(7, 22):
        for x in range(13, 21):
            col = br[4] if x < 17 else br[2]
            if (x + (y // 2) * 2) % 4 == 0:
                col = st[3] if x < 17 else st[1]
            if y % 3 == 0:
                col = st[1]
            c.px(x, y, col)
    # Stone chimney cap & soot rim
    c.hline(11, 22, 5, st[5])
    c.hline(11, 22, 6, st[2])
    c.hline(13, 20, 4, kuro[1])
    # Binary-alpha forge smoke wisps (y=0..3)
    for sx, sy, scol in (
        (16, 3, cw[3]), (17, 3, wh[5]),
        (17, 2, wh[6]), (18, 2, cw[4]),
        (18, 1, cw[3]), (19, 1, wh[5]),
        (20, 0, cw[4]),
    ):
        c.px(sx, sy, scol)

    return c


# ==============================================================================
# 4. mu-bld-medicine-hall.png (80x80, 5x5, south door at dx=2, dy=4)
# ==============================================================================
def build_medicine_hall() -> Canvas:
    c = Canvas(80, 80)
    kuro = R["kuro"]
    cha = R["cha"]
    rt = R["rooftile"]
    cr = R["cream"]
    wd = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    st = R["stone"]
    fl = R["flagstone"]
    straw = R["straw"]
    fol = R["foliage"]
    moss = R["moss"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    wh = R["white"]
    teal = R["teal"]
    pav = R["pavement"]

    # Ground contact shadow
    c.rect(5, 70, 74, 76, pav[1])
    c.rect(7, 71, 72, 75, pav[0])
    c.rect(30, 74, 49, 79, pav[0])

    # Neat Stone Foundation Plinth (x=6..73, y=68..74)
    c.rect(6, 68, 73, 74, st[0])
    c.hline(7, 72, 68, st[5])
    for y in range(69, 74):
        for x in range(7, 73):
            c.px(x, y, st[3] if (x + y * 3) % 8 != 0 else st[2])
    c.hline(6, 73, 74, kuro[1])

    # Warm Cream Plaster Facade (x=7..72, y=37..68)
    c.rect(7, 37, 72, 68, dw[0])
    c.rect(10, 39, 69, 62, cr[5])
    for x in range(40, 70):
        for y in range(39, 62):
            c.px(x, y, cr[4])
    # Cedar lower wainscot (y=62..67)
    c.hline(10, 69, 62, ced[5])
    for x in range(10, 70):
        c.vline(x, 63, 67, wd[4] if x % 3 != 0 else wd[2])

    # Left & Right Clinic Lattice Windows showing Apothecary Herb Drawers & White Jars!
    for bx0, bx1 in ((12, 27), (52, 67)):
        c.rect(bx0, 48, bx1, 60, dw[1])
        c.box_outline(bx0, 48, bx1, 60, ced[4])
        # Interior apothecary drawer grid (백안자 약장) + white porcelain medicine jars
        for dy in (51, 54, 57):
            c.hline(bx0 + 2, bx1 - 2, dy, ced[3])
            for dx in range(bx0 + 3, bx1 - 2, 3):
                c.px(dx, dy - 1, yel[4])  # tiny brass drawer pulls
        c.rect(bx0 + 3, 56, bx0 + 4, 58, wh[6])
        c.rect(bx1 - 5, 56, bx1 - 4, 58, teal[4])
        # Outer open lattice frame bars
        c.vline((bx0 + bx1) // 2, 49, 59, ced[4])
        c.hline(bx0, bx1, 61, ced[5])

    # Wooden Herb-Drying Racks under the Eaves with Hanging Medicinal Bundles!
    # Left rack (x=11..28, y=39..47) and Right rack (x=51..68, y=39..47)
    for rx0, rx1 in ((11, 28), (51, 68)):
        c.hline(rx0, rx1, 40, ced[5])
        c.hline(rx0, rx1, 41, wd[3])
        for i, hx in enumerate(range(rx0 + 2, rx1 - 1, 4)):
            c.px(hx, 41, straw[5])  # twine tie knot
            c.hline(hx - 1, hx + 1, 42, straw[4])
            mode = (i + (0 if rx0 < 40 else 1)) % 3
            if mode == 0:
                # Green medicinal mugwort / sage bundle (foliage)
                c.rect(hx - 1, 43, hx + 1, 46, fol[4])
                c.vline(hx, 43, 47, fol[5])
                c.px(hx - 1, 45, fol[2])
            elif mode == 1:
                # Crimson goji / cinnabar herb bundle (red)
                c.rect(hx - 1, 43, hx + 1, 46, red[3])
                c.vline(hx, 43, 46, red[4])
                c.px(hx + 1, 44, red[5])
            else:
                # Golden chrysanthemum / astragalus root bundle (yellow)
                c.rect(hx - 1, 43, hx + 1, 46, yel[3])
                c.vline(hx, 43, 47, yel[5])
                c.px(hx - 1, 44, ora[4])

    # Ground-level Woven Bamboo Herb-Drying Stand on Left (x=9..27, y=63..75)
    c.rect(10, 65, 26, 72, wd[2])
    c.box_outline(10, 65, 26, 72, ced[4])
    c.rect(11, 66, 25, 71, straw[4])
    for bi, bx in enumerate((13, 18, 23)):
        c.disc(bx, 68, 2, straw[2])
        if bi == 0:
            c.px(bx - 1, 68, fol[5])
            c.px(bx, 67, fol[4])
        elif bi == 1:
            c.px(bx - 1, 68, red[4])
            c.px(bx, 68, red[3])
        else:
            c.px(bx - 1, 68, yel[5])
            c.px(bx, 68, yel[4])
    c.vline(10, 72, 75, wd[2])
    c.vline(26, 72, 75, wd[2])

    # Right Front: Stone Herb Mortar (약연) & Glazed Medicine Jar (x=54..69, y=65..75)
    c.disc(58, 71, 3, cha[4])
    c.px(57, 70, cha[6])
    c.hline(56, 60, 68, red[4])  # red cloth lid seal on medicinal wine/elixir jar
    c.rect(63, 70, 69, 74, st[4])
    c.hline(63, 69, 70, st[5])
    c.line(65, 67, 68, 70, ced[5])  # wooden pestle

    # Iconic Hanging Golden Gourd Sign Emblem (호리병 약방 표식, x=71..78, y=40..54)
    # Projecting cleanly on a carved timber sign-arm from the right eave post!
    c.hline(71, 77, 41, wd[1])
    c.hline(71, 77, 40, ced[5])
    c.px(75, 42, red[4])           # crimson hanging silk cord
    c.disc(75, 44, 1, yel[4])      # upper gourd bulb
    c.px(75, 44, yel[5])
    c.hline(74, 76, 46, red[4])    # red talisman ribbon around gourd waist
    c.disc(75, 49, 2, cha[5])      # lower plump gourd bulb
    c.disc(75, 49, 1, yel[4])
    c.px(74, 48, yel[5])
    c.px(75, 52, red[4])           # bottom crimson tassel
    c.px(75, 53, yel[4])

    # Central South Clinic Door at dx=2, dy=4 (x=32..47, y=45..68)
    c.rect(32, 45, 47, 68, dw[0])
    c.box_outline(32, 45, 47, 67, ced[4])
    # Open cedar lattice door leaves (33..35 and 44..46)
    for dx0, dx1 in ((33, 35), (44, 46)):
        c.rect(dx0, 46, dx1, 66, ced[3])
        for ly in range(48, 62, 3):
            c.hline(dx0, dx1, ly, ced[5])
    # Warm lit clinic interior (x=36..43, y=46..67) with consultation counter & lantern
    c.rect(36, 46, 43, 58, dw[1])
    c.rect(36, 59, 43, 67, fw[3])
    c.hline(37, 42, 57, ced[5])
    c.px(39, 50, yel[5])
    c.px(40, 50, ora[4])
    c.px(38, 56, wh[6])  # medicine bottle on counter

    # 4 Cedar & Wood Facade Pillars
    for col_x in (7, 29, 48, 70):
        _draw_timber_column(c, col_x, 38, 67, width=2 if col_x in (29, 48) else 3, style="wood")

    # Stepped Stone Threshold at dx=2, dy=4 (x=32..47, y=68..79)
    for sy in (68, 72, 76):
        c.hline(32, 47, sy, fl[5])
        c.hline(32, 47, sy + 1, st[4])
        c.hline(32, 47, sy + 2, st[2])
        if sy + 3 < 80:
            c.hline(32, 47, sy + 3, kuro[1])
    c.vline(31, 68, 78, st[4])
    c.vline(48, 68, 78, st[2])
    c.hline(32, 47, 78, fl[4])
    c.hline(32, 47, 79, st[1])

    # Warm Rooftile/Cha Brownish-Gold Tiled Roof (y=4..36, ~41% of 80px!)
    _draw_dougong_band(c, 7, 72, 35, style="wood")
    _draw_wuxia_sweeping_roof(
        c,
        rx0=14, rx1=65, y_ridge=11,
        ex0=2, ex1=77, y_eave=33,
        style="herbal_gold", lift_max=4, wing_w=13,
        draw_ridge=True, trim_mode="none",
    )
    # Bronze Gourd Finial at Center Ridge (x=37..42, y=3..9)
    c.hline(37, 42, 8, cha[4])
    c.disc(39, 6, 2, yel[3])
    c.px(39, 6, yel[5])
    c.px(39, 4, yel[4])
    c.px(39, 3, yel[5])

    # Herbal Clinic Plaque above Door (약왕곡 의관 현판, zero ASCII, x=33..46, y=36..43)
    c.rect(33, 36, 46, 43, dw[0])
    c.box_outline(34, 37, 45, 42, ced[5])
    c.rect(35, 38, 44, 41, cr[5])
    # Pictorial green herb leaf & golden gourd emblem
    c.px(38, 39, fol[4])
    c.px(39, 40, fol[3])
    c.px(41, 39, yel[4])
    c.px(41, 40, cha[5])

    return c


# ==============================================================================
# 5. mu-bld-demon-hall.png (112x96, 7x6, south door at dx=3, dy=5)
# ==============================================================================
def build_demon_hall() -> Canvas:
    c = Canvas(112, 96)
    kuro = R["kuro"]
    navy = R["navy"]
    st = R["stone"]
    asp = R["asphalt"]
    red = R["red"]
    mp = R["maple"]
    aka = R["aka"]
    ora = R["orange"]
    yel = R["yellow"]
    steel = R["steel"]
    pav = R["pavement"]

    # Ground contact shadow
    c.rect(5, 84, 106, 91, pav[0])
    c.rect(44, 89, 67, 95, pav[0])

    # Obsidian & Dark-Stone Fortress Terrace (x=6..105, y=79..88)
    c.rect(6, 79, 105, 88, kuro[0])
    c.hline(7, 104, 79, kuro[4])
    c.hline(7, 104, 80, asp[3])
    for y in range(81, 88):
        for x in range(7, 105):
            col = asp[2] if x < 56 else asp[1]
            if (x % 14) in (0, 13):
                col = kuro[0]
            elif y == 84 and (x % 14) in (5, 6, 7, 8):
                col = mp[3]  # recessed blood-crimson stone relief band
            c.px(x, y, col)
    c.hline(6, 105, 88, kuro[0])

    # Dark Stone & Crimson-Lacquered Sanctum Facade (x=9..102, y=45..79)
    c.rect(9, 45, 102, 79, kuro[0])
    # Crimson-lacquered architrave beam
    c.rect(10, 46, 101, 49, mp[2])
    c.hline(10, 101, 46, red[4])
    for x in range(16, 97, 9):
        c.px(x, 47, yel[4])
        c.px(x + 1, 47, red[5])

    # Outer Bays (x=13..27 and x=84..98): Dark Stone Fortress Walls + Crimson Cult Banners!
    for bx0, bx1 in ((13, 27), (84, 98)):
        for y in range(50, 79):
            for x in range(bx0, bx1 + 1):
                col = st[1] if ((x // 5) + (y // 3)) % 2 == 0 else asp[2]
                if y % 3 == 0:
                    col = kuro[0]
                c.px(x, y, col)
        # Hanging tattered crimson cult banner (혈기, zero ASCII)
        bcx = (bx0 + bx1) // 2
        c.hline(bcx - 4, bcx + 4, 52, yel[3])
        c.rect(bcx - 3, 53, bcx + 3, 71, mp[2])
        c.vline(bcx - 3, 53, 70, mp[1])
        c.vline(bcx + 3, 53, 70, mp[1])
        c.rect(bcx - 2, 54, bcx + 2, 69, red[3])
        # Flame sigil on banner
        c.vline(bcx, 58, 63, ora[5])
        c.px(bcx, 57, yel[5])
        c.px(bcx - 1, 61, ora[4])
        c.px(bcx + 1, 61, ora[4])
        # Swallowtail jagged banner bottom
        c.px(bcx - 3, 72, mp[2])
        c.px(bcx, 73, red[3])
        c.px(bcx + 3, 72, mp[2])

    # Inner Flanking Bays (x=31..43 and x=68..80): Eerie Blood-Lit Arched Lattice Windows
    for bx0, bx1 in ((31, 43), (68, 80)):
        c.rect(bx0, 50, bx1, 78, asp[1])
        c.rect(bx0 + 2, 53, bx1 - 2, 71, kuro[0])
        c.box_outline(bx0 + 2, 53, bx1 - 2, 71, mp[4])
        # Eerie crimson-orange inner blood-fire glow
        c.rect(bx0 + 4, 56, bx1 - 4, 69, mp[2])
        c.rect(bx0 + 5, 59, bx1 - 5, 67, red[3])
        c.vline((bx0 + bx1) // 2, 61, 65, ora[4])
        # Spiked obsidian lattice bars
        c.vline(bx0 + 5, 54, 70, kuro[1])
        c.vline(bx1 - 5, 54, 70, kuro[1])
        c.hline(bx0 + 3, bx1 - 3, 60, mp[3])
        c.hline(bx0 + 3, bx1 - 3, 66, mp[3])

    # Imposing South Portal at dx=3, dy=5 (tile x=48..63 -> portal x=46..65, y=50..80)
    c.rect(46, 50, 65, 80, kuro[0])
    # Horned crimson-lacquered portal lintel & frame
    c.hline(44, 67, 50, red[4])
    c.hline(45, 66, 51, mp[3])
    c.px(44, 49, red[5])
    c.px(67, 49, red[4])
    c.vline(46, 51, 79, red[3])
    c.vline(65, 51, 79, mp[4])
    # Heavy studded obsidian-and-crimson door leaves ajar (47..50 and 61..64)
    for dx0, dx1 in ((47, 50), (61, 64)):
        c.rect(dx0, 52, dx1, 78, mp[1])
        c.vline(dx0 + 1, 52, 78, kuro[1])
        for sy in (56, 62, 68, 74):
            c.px(dx0 + 2, sy, red[4])
    # Deep sanctum interior (x=51..60, y=52..79): blood-carpet runner & glowing crimson altar!
    c.rect(51, 52, 60, 79, kuro[0])
    c.rect(53, 65, 58, 79, mp[2])
    c.vline(55, 65, 79, red[3])
    c.vline(56, 65, 79, red[3])
    # Glowing blood-chalice / flame altar inside
    c.hline(53, 58, 62, aka[4])
    c.vline(55, 57, 61, red[4])
    c.vline(56, 58, 61, ora[4])
    c.px(55, 56, yel[5])

    # 6 Crimson & Obsidian Pillars
    for col_x in (10, 28, 44, 66, 81, 99):
        _draw_timber_column(c, col_x, 46, 78, width=2 if col_x in (44, 66) else 3, style="demon")

    # Spiked Obsidian Terrace Railings on Left (x=7..36) and Right (x=75..104)
    for rx0, rx1 in ((7, 36), (75, 104)):
        c.hline(rx0, rx1, 76, kuro[4])
        c.hline(rx0, rx1, 77, kuro[1])
        for px in range(rx0, rx1 + 1, 7):
            c.vline(px, 74, 79, kuro[3])
            c.px(px, 73, red[4])

    # Obsidian & Crimson-Runner Portal Steps at dx=3, dy=5 (x=48..63, y=80..95)
    for sy in (80, 84, 88, 92):
        c.hline(47, 64, sy, kuro[4])
        c.hline(47, 64, sy + 1, asp[2])
        c.hline(47, 64, sy + 2, kuro[1])
        if sy + 3 < 96:
            c.hline(47, 64, sy + 3, kuro[0])
        # Blood-crimson carpet runner cascading down center of steps (x=53..58)
        c.hline(53, 58, sy, red[4])
        c.hline(53, 58, sy + 1, mp[3])
        c.hline(53, 58, sy + 2, mp[1])
    # Spiked obsidian cheek walls flanking steps (x=45..46 and x=65..66)
    for nx in (45, 65):
        c.rect(nx, 79, nx + 1, 94, kuro[2])
        c.px(nx, 78, red[4])
        c.hline(nx, nx + 1, 94, kuro[0])
    c.hline(48, 63, 94, asp[3])
    c.hline(53, 58, 94, red[3])
    c.hline(48, 63, 95, kuro[1])

    # Eerie Glowing Red/Orange Braziers Flanking the South Portal! (x=37..43 and x=68..74)
    for bcx in (40, 71):
        # Spiked dark-iron tripod cauldron (y=83..92)
        c.hline(bcx - 3, bcx + 3, 84, kuro[4])
        c.px(bcx - 3, 83, steel[4])  # rim spikes
        c.px(bcx + 3, 83, steel[4])
        c.rect(bcx - 2, 85, bcx + 2, 88, kuro[1])
        c.hline(bcx - 2, bcx + 2, 86, red[3])  # glowing grate slit
        c.vline(bcx - 2, 89, 92, kuro[0])
        c.vline(bcx + 2, 89, 92, kuro[0])
        c.vline(bcx, 89, 91, kuro[2])
        # Roaring blood-fire flames (y=75..83)
        c.disc(bcx, 81, 2, red[4])
        c.vline(bcx - 2, 79, 82, mp[4])
        c.vline(bcx + 2, 80, 82, red[3])
        c.vline(bcx - 1, 77, 82, ora[4])
        c.vline(bcx + 1, 78, 82, ora[4])
        c.vline(bcx, 75, 82, ora[5])
        c.vline(bcx, 79, 81, yel[5])
        c.px(bcx - 1, 75, red[4])

    # Two-Tier Obsidian-Dark Kuro/Navy Spiked Roof with Crimson Ridge Trim (y=2..44, ~44% of 96px)
    # Lower Sweeping Spiked Eave Tier (y=30..44)
    _draw_dougong_band(c, 9, 102, 43, style="demon")
    _draw_wuxia_sweeping_roof(
        c,
        rx0=15, rx1=96, y_ridge=30,
        ex0=2, ex1=109, y_eave=42,
        style="demon", lift_max=6, wing_w=17,
        draw_ridge=False, trim_mode="crimson",
    )

    # Recessed Dark Clerestory Gallery (x=20..91, y=24..30)
    c.rect(20, 24, 91, 30, kuro[0])
    for ux in (23, 37, 74, 88):
        c.vline(ux, 24, 30, red[3])
    for wx in range(27, 85, 5):
        if not (43 <= wx <= 68):
            c.px(wx, 27, red[4])

    # Upper Sweeping Spiked Crown Roof (y=3..25)
    _draw_dougong_band(c, 18, 93, 23, style="demon")
    _draw_wuxia_sweeping_roof(
        c,
        rx0=24, rx1=87, y_ridge=10,
        ex0=10, ex1=101, y_eave=22,
        style="demon", lift_max=5, wing_w=15,
        draw_ridge=True, trim_mode="crimson",
    )

    # Blazing Crimson Flame Finial at Main Ridge Center (혈염 보주, x=52..59, y=1..8)
    c.hline(52, 59, 8, mp[4])
    c.vline(53, 5, 7, red[3])
    c.vline(58, 5, 7, red[3])
    c.rect(54, 4, 57, 7, red[4])
    c.vline(55, 1, 6, ora[5])
    c.vline(56, 2, 6, red[5])
    c.px(55, 4, yel[5])

    # Demon Cult Crest Plaque above Portal (혈마전 현판, zero ASCII, x=44..67, y=41..49)
    c.rect(44, 41, 67, 49, kuro[0])
    c.box_outline(45, 42, 66, 48, red[4])
    c.rect(46, 43, 65, 47, mp[0])
    # Crimson blood-moon & three flame tongues emblem
    c.disc(55, 45, 2, red[4])
    c.px(55, 44, kuro[0])
    c.px(55, 45, ora[5])
    c.px(50, 45, red[4])
    c.px(61, 45, red[4])

    return c


# ==============================================================================
# 6. mu-bld-teahouse.png (80x80, 5x5, south door at dx=2, dy=4)
# ==============================================================================
def build_teahouse() -> Canvas:
    c = Canvas(80, 80)
    kuro = R["kuro"]
    kaw = R["kawara"]
    wd = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    straw = R["straw"]
    st = R["stone"]
    fl = R["flagstone"]
    fol = R["foliage"]
    grn = R["green"]
    blue = R["blue"]
    navy = R["navy"]
    wh = R["white"]
    cw = R["coolwhite"]
    teal = R["teal"]
    cha = R["cha"]
    ora = R["orange"]
    yel = R["yellow"]
    pav = R["pavement"]

    # Ground contact shadow
    c.rect(5, 70, 74, 76, pav[1])
    c.rect(7, 71, 72, 75, pav[0])
    c.rect(30, 74, 49, 79, pav[0])

    # Flanking Wayside Green Bamboo Culms & Leaves (강호 죽림 다관 분위기, x=1..7 and x=72..78)
    for bx, top_y in ((4, 18), (6, 26), (74, 22), (76, 30)):
        for y in range(top_y, 73):
            c.px(bx, y, fol[3] if y % 6 == 0 else grn[4])
            if bx in (4, 74):
                c.px(bx + 1, y, fol[2])
        # Delicate bamboo leaf clusters near top & mid culm
        for ly in (top_y, top_y + 7, top_y + 15):
            c.hline(bx - 2, bx + 2, ly, fol[5])
            c.px(bx - 3, ly + 1, fol[4])
            c.px(bx + 3, ly + 1, grn[5])

    # Stone Plinth & Wooden Veranda Deck (x=7..72, y=67..74)
    c.rect(7, 67, 72, 74, st[1])
    c.hline(7, 72, 67, fw[5])
    c.hline(7, 72, 68, ced[4])
    for y in range(69, 74):
        for x in range(8, 72):
            c.px(x, y, st[3] if (x + y * 3) % 7 != 0 else st[2])
    c.hline(7, 72, 74, kuro[1])

    # Open Wooden Veranda Facade (x=8..71, y=38..67)
    c.rect(8, 38, 71, 67, dw[0])
    c.rect(10, 40, 69, 60, cr[4])

    # Left Veranda Bay (x=10..30): Hanging Blue Cloth Tea Banner (zero Latin text!) & Tea Bench
    # Lattice window behind banner
    c.rect(12, 44, 28, 57, dw[1])
    c.box_outline(12, 44, 28, 57, ced[4])
    c.vline(20, 45, 56, ced[3])
    c.hline(13, 27, 50, ced[3])
    c.px(24, 48, ora[4])
    # Hanging Blue Cloth Tea Banner (청색 다관 포렴/배너, x=12..23, y=40..56, zero text!)
    c.hline(11, 24, 40, ced[5])  # bamboo hanging rod
    c.rect(12, 41, 23, 54, blue[2])
    c.vline(12, 41, 53, navy[1])
    c.vline(23, 41, 53, navy[1])
    c.rect(13, 42, 22, 52, blue[3])
    c.vline(14, 42, 51, blue[4])
    # Crisp white porcelain teacup & rising steam crest on blue cloth (pictorial, zero text!)
    c.hline(16, 19, 48, wh[6])
    c.hline(15, 20, 47, wh[6])
    c.hline(16, 19, 49, cw[4])
    c.px(17, 44, wh[5])  # steam wisp 1
    c.px(18, 45, cw[4])  # steam wisp 2
    # Swallowtail banner notches at bottom (y=54..56)
    c.hline(12, 15, 55, blue[2])
    c.hline(20, 23, 55, blue[2])
    c.px(13, 56, navy[2])
    c.px(22, 56, navy[2])

    # Right Veranda Bay (x=49..69): Porcelain Teapot & Teacups Display Counter!
    c.rect(50, 42, 68, 55, dw[1])
    c.box_outline(50, 42, 68, 55, ced[4])
    # Upper wooden shelf with celadon & bamboo tea canisters (y=47)
    c.hline(51, 67, 47, ced[4])
    c.rect(53, 44, 55, 46, teal[4])
    c.rect(58, 44, 60, 46, wh[5])
    c.rect(63, 44, 65, 46, cha[5])
    # Tea counter top (y=55..56) with Blue-and-White Porcelain Teapot & 3 Teacups!
    c.hline(50, 68, 55, fw[5])
    c.hline(50, 68, 56, ced[4])
    # Plump porcelain teapot (x=53..58, y=50..54)
    c.disc(55, 52, 2, wh[6])
    c.px(55, 52, blue[4])       # blue floral glaze dot
    c.px(55, 49, wh[6])         # lid knob
    c.px(52, 51, wh[5])         # curved teapot spout
    c.px(58, 51, cw[3])         # teapot handle
    # Three dainty porcelain/celadon teacups (x=60, 63, 66)
    for cx_cup, ccol in ((60, wh[6]), (63, teal[5]), (66, wh[6])):
        c.rect(cx_cup, 53, cx_cup + 1, 54, ccol)
    # Small clay charcoal tea-stove (풍로) with glowing ember on far right
    c.rect(65, 57, 68, 60, cha[4])
    c.px(66, 58, ora[5])

    # Open Wooden Veranda Railings on Left (x=9..30) and Right (x=49..70, y=59..66)
    for rx0, rx1 in ((9, 30), (49, 70)):
        c.hline(rx0, rx1, 59, fw[5])  # top cedar handrail
        c.hline(rx0, rx1, 60, ced[3])
        for rx in range(rx0 + 1, rx1):
            if rx % 4 == 0:
                c.vline(rx, 61, 66, ced[5])
            elif rx % 2 == 0:
                c.px(rx, 63, ced[4])
                c.px(rx, 61, dw[0])
                c.px(rx, 65, dw[0])
            else:
                c.vline(rx, 61, 65, dw[0])

    # Welcoming South Entrance at dx=2, dy=4 (tile x=32..47 -> x=32..47, y=40..67)
    c.rect(32, 40, 47, 67, dw[0])
    # Rolled straw bamboo blind (주렴, y=40..44) + short blue valence border
    for y in range(40, 44):
        for x in range(33, 47):
            c.px(x, y, straw[4] if (x + y) % 2 == 0 else straw[2])
    c.hline(33, 46, 44, blue[3])
    c.hline(33, 46, 45, wh[5])
    # Cozy Teahouse Interior (x=34..45, y=46..67): warm floorboards, wooden tea table & lantern
    c.rect(34, 46, 45, 57, dw[1])
    c.rect(34, 58, 45, 67, fw[3])
    c.hline(36, 43, 59, fw[5])  # inner low tea table
    c.vline(37, 60, 64, wd[3])
    c.vline(42, 60, 64, wd[3])
    c.px(39, 58, wh[6])         # teapot inside
    c.disc(39, 49, 1, yel[5])   # warm overhead tea lantern
    c.px(40, 49, ora[4])

    # 4 Cedar Veranda Columns
    for col_x in (8, 30, 48, 69):
        _draw_timber_column(c, col_x, 38, 66, width=2 if col_x in (30, 48) else 3, style="wood")

    # Welcoming Stone Stepping Threshold at dx=2, dy=4 (x=32..47, y=68..79)
    for sy in (68, 72, 76):
        c.hline(32, 47, sy, fl[5])
        c.hline(32, 47, sy + 1, fl[4])
        c.hline(32, 47, sy + 2, st[2])
        if sy + 3 < 80:
            c.hline(32, 47, sy + 3, kuro[1])
    c.vline(31, 68, 78, ced[3])
    c.vline(48, 68, 78, wd[2])
    c.hline(32, 47, 78, fl[4])
    c.hline(32, 47, 79, st[1])

    # Charming Two-Tier Roof (y=4..38, ~42.5% of 80px!):
    # 1) Lower Cedar/Straw Veranda Skirt Roof (y=25..38)
    _draw_wuxia_sweeping_roof(
        c,
        rx0=13, rx1=66, y_ridge=25,
        ex0=3, ex1=76, y_eave=36,
        style="thatch", lift_max=3, wing_w=11,
        draw_ridge=False, trim_mode="none",
    )

    # Cozy Bamboo-Lattice Clerestory Attic Band (x=17..62, y=20..25)
    c.rect(17, 20, 62, 25, dw[1])
    for wx in range(20, 60, 4):
        c.vline(wx, 21, 24, ced[4])
        if wx in (32, 44):
            c.px(wx + 1, 22, yel[4])

    # 2) Upper Kawara Tiled Crown Roof (y=4..21)
    _draw_dougong_band(c, 16, 63, 19, style="wood")
    _draw_wuxia_sweeping_roof(
        c,
        rx0=22, rx1=57, y_ridge=9,
        ex0=12, ex1=67, y_eave=18,
        style="kawara", lift_max=3, wing_w=10,
        draw_ridge=True, trim_mode="none",
    )

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)
    pal = load_palette(PALETTE_PATH)

    builders = [
        ("mu-bld-martial-dojo.png", build_martial_dojo, "dx=2..3, dy=5"),
        ("mu-bld-zhangmen-hall.png", build_zhangmen_hall, "dx=2..3, dy=4"),
        ("mu-bld-sword-forge.png", build_sword_forge, "dx=2, dy=4"),
        ("mu-bld-medicine-hall.png", build_medicine_hall, "dx=2, dy=4"),
        ("mu-bld-demon-hall.png", build_demon_hall, "dx=3, dy=5"),
        ("mu-bld-teahouse.png", build_teahouse, "dx=2, dy=4"),
    ]

    all_ok = True
    for filename, fn, door_spec in builders:
        canvas = fn()
        out_path = _stage_dir / filename
        canvas.to_image().save(out_path)
        rep = verify_sprite(out_path, pal, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{filename:28s} {rep.width:3d}x{rep.height:<3d} "
            f"door=({door_spec:12s}) opaque={rep.opaque_pixels:5d} "
            f"colors={rep.unique_colors:2d} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"sha256={rep.pixel_sha256[:12]} [{status}]"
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
