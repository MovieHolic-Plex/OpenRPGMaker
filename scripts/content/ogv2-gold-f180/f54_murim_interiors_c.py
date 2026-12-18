#!/usr/bin/env python3
"""F54 — Murim-Wuxia Part 2: Indoor Inn, Forge & Mechanism Furniture C (6 Sprites).

Produces 6 strict 3/4 top-down pixel-art sprites for `murim-wuxia` (`ogv2-f180`):
  1. mu-f18-in-inn-wine-counter.png        (5x3 = 80x48px, type: "furniture")
     Jianghu Inn Rosewood & Celadon Wine Bar Counter (`객잔 주대`) backed by
     crimson-sealed clay wine jars, bamboo wine ladles & steamed bun tray.
  2. mu-f18-in-sword-casting-furnace.png   (4x4 = 64x64px, type: "furniture")
     Divine Swordsmith Indoor Stone-and-Bronze Casting Furnace pouring molten
     gold-orange steel into a jian-blade stone mold + horned anvil.
  3. mu-f18-in-zhuge-mechanism-console.png (4x3 = 64x48px, type: "furniture")
     Sect Secret-Chamber Interlocking Bronze Gear & Bagua Lock Pedestal
     (`기관 제어반`) with rotating octagonal jade dial & iron levers.
  4. mu-f18-in-scholar-calligraphy-desk.png (4x3 = 64x48px, type: "furniture")
     Master's Carved Rosewood Writing Table (`서안`) with unrolled white Xuan
     scroll (landscape sketch, zero text!), brush hanger rack, inkstone & bronze seal.
  5. mu-f18-in-palace-silk-chandelier.png  (3x3 = 48x48px, type: "furniture", hang: true)
     Hanging Hexagonal Carved Rosewood & Glowing Silk Palace Lantern Chandelier
     (`육각 궁등`) with crimson silk tassels.
  6. mu-f18-in-peony-brocade-carpet.png    (4x3 = 64x48px, type: "furniture", hang: false)
     Flat 3/4 Woven Crimson-and-Celadon Imperial Cloud & Lotus Medallion Floor Rug.

Strict Art & Technical Rules:
  - 100% locked to `harness/object-gen-v2/palettes/murim-wuxia.json`
    (`pv=0`, `av=0`, `#000000=0`).
  - ZERO Hanja, Hangul, English, or numeric text anywhere — pure pictorial &
    geometric motifs only.
  - Material-colored `[0]` ramp contours (`darkwood[0]`, `stone[0]`, `kuro[0]`,
    `brick[0]`, `maple[0]`, `teal[0]`).
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer spatial hash in 0..255 for rosewood, stone & silk grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Strict ramp lookup over `murim-wuxia.json` returning opaque RGBA colors."""

    def __init__(self, json_path: Path = PALETTE_PATH) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, hex_list in raw["ramps"].items():
            cols: list[RGBA] = []
            for h in hex_list:
                s = h.strip().lstrip("#")
                rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {name}")
                self.allowed_rgb.add(rgb)
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas guaranteeing binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[RGBA] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if color[3] == 0:
            if not only_empty:
                self.buf[idx] = CLEAR
            return
        if only_empty and self.buf[idx][3] != 0:
            return
        rgb = (color[0], color[1], color[2])
        if rgb == (0, 0, 0) or rgb not in self.pal.allowed_rgb:
            raise ValueError(f"Color {rgb} at ({x},{y}) violates murim-wuxia.json")
        self.buf[idx] = (rgb[0], rgb[1], rgb[2], 255)

    def rc(self, x: int, y: int, ramp: str, idx: int, *, only_empty: bool = False) -> None:
        self.px(x, y, self.pal.c(ramp, idx), only_empty=only_empty)

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. mu-f18-in-inn-wine-counter.png (80x48, 5x3, type: "furniture")
#    Jianghu Inn Rosewood & Celadon Wine Bar Counter (`객잔 주대`) backed by
#    crimson-sealed clay wine jars, bamboo wine ladles & steamed bun tray.
# ===========================================================================


def _draw_sealed_clay_wine_jar(cv: PixelCanvas, pal: PaletteBank, cx: int, by: int) -> None:
    """Plump Jianghu terracotta wine jar with braided rope & ruffled crimson cloth seal."""
    c = pal.c
    # Plump spherical clay belly (rx=5.3, ry=6.0 centered at by-6)
    jcy = by - 6.0
    for y in range(by - 12, by + 1):
        for x in range(cx - 6, cx + 7):
            nx = (x - cx) / 5.4
            ny = (y - jcy) / 6.2
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            if r2 > 0.77:
                cv.px(x, y, c("brick", 0))
            else:
                lit = -nx * 0.65 - ny * 0.55
                if lit > 0.42:
                    col = c("aka", 6)
                elif lit > 0.12:
                    col = c("brick", 5)
                elif lit > -0.22:
                    col = c("brick", 4)
                else:
                    col = c("brick", 2)
                cv.px(x, y, col)

    # Braided straw rope harness & decorative geometric diamond patch (zero text!)
    cv.hline(cx - 4, cx + 4, by - 6, c("straw", 4))
    cv.px(cx - 3, by - 6, c("straw", 5))
    cv.px(cx + 2, by - 6, c("straw", 2))
    for dy in (-2, -1, 0, 1, 2):
        span = 2 - abs(dy)
        for dx in range(-span, span + 1):
            is_edge = abs(dx) + abs(dy) == 2
            cv.px(cx + dx, by - 5 + dy, c("red", 3 if is_edge else 4))
    cv.px(cx, by - 5, c("orange", 5))

    # Ruffled crimson silk cloth stopper cap & golden hemp neck cord
    cv.hline(cx - 3, cx + 3, by - 12, c("orange", 4))
    cv.px(cx - 1, by - 12, c("orange", 5))
    # Flared crimson cloth ears draping over rim
    for dx, dy, idx in (
        (-4, -12, 2), (-3, -13, 4), (-2, -14, 5), (-1, -14, 4),
        (0, -14, 5), (1, -14, 4), (2, -14, 3), (3, -13, 3), (4, -12, 1),
        (-4, -11, 3), (4, -11, 2), (-2, -15, 3), (2, -15, 2),
    ):
        cv.px(cx + dx, by + dy, c("red", idx))
    cv.hline(cx - 2, cx + 2, by - 13, c("red", 4))
    cv.px(cx - 1, by - 13, c("red", 5))


def _draw_counter_back_credenza_and_ladles(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Elevated rear rosewood wine-jar shelf (x=5..56, y=1..20) & bamboo ladles."""
    c = pal.c
    # Rear rosewood credenza ledge supporting the 3 sealed wine jars
    cv.rect(5, 11, 46, 20, c("darkwood", 0))
    cv.hline(6, 45, 11, c("cha", 5))
    cv.rect(6, 12, 45, 15, c("cha", 3))
    cv.hline(6, 45, 12, c("cha", 4))
    cv.rect(6, 16, 45, 19, c("darkwood", 2))
    for post_x in (6, 20, 33, 44):
        cv.vline(post_x, 12, 19, c("cha", 4))

    # Three plump crimson-sealed Jianghu clay wine jars perched on rear shelf
    for jx in (12, 25, 38):
        _draw_sealed_clay_wine_jar(cv, pal, jx, 15)

    # Bamboo Wine-Ladle Rack on back-right behind counter (x=47..56, y=2..16)
    cv.vline(48, 3, 15, c("darkwood", 0))
    cv.vline(49, 3, 15, c("cha", 4))
    cv.vline(55, 3, 15, c("darkwood", 0))
    cv.vline(54, 3, 15, c("cha", 3))
    cv.hline(47, 56, 4, c("cha", 5))
    cv.hline(47, 56, 5, c("darkwood", 0))
    # Two long-handled green-bamboo wine ladles (`대나무 술국자`) + crimson loops
    for lx in (50, 53):
        cv.px(lx, 2, c("red", 4))
        cv.px(lx, 3, c("orange", 5))
        cv.vline(lx, 4, 12, c("midori", 5 if lx == 50 else 4))
        cv.px(lx, 8, c("midori", 6))  # bamboo node ring
        # Hollow cut-bamboo ladle cup at bottom
        cv.rect(lx - 1, 12, lx + 1, 14, c("midori", 2))
        cv.px(lx - 1, 12, c("midori", 6))
        cv.px(lx, 13, c("cha", 6))
        cv.hline(lx - 1, lx + 1, 15, c("foliage", 0))


def _draw_inn_counter_carcase(cv: PixelCanvas, pal: PaletteBank) -> None:
    """3/4 rosewood & celadon-tile bar counter carcase, front panels & brass foot-rail."""
    c = pal.c
    # 2-tone grounded contact shadow hugging the counter base (x=4..76, y=44..46)
    cv.hline(5, 75, 46, c("ink", 1))
    cv.rect(4, 44, 76, 45, c("ink", 0))
    cv.vline(76, 40, 44, c("ink", 1))

    # 3/4 Counter Top Plane (x=2..76, y=14..26 -> 13px visible top plane!)
    cv.rect(2, 14, 76, 26, c("darkwood", 0))
    for y, col_r in ((15, 6), (16, 4), (24, 5), (25, 3)):
        cv.hline(3, 75, y, c("cha", col_r))
    cv.vline(3, 15, 25, c("cha", 5))
    cv.vline(4, 16, 24, c("cha", 4))
    cv.vline(74, 16, 24, c("cha", 3))
    cv.vline(75, 15, 25, c("cha", 2))

    # 3 Inset Glazed Celadon Stone Counter Slabs (x=6..27, 30..51, 54..72, y=17..23)
    for sx0, sx1 in ((6, 27), (30, 51), (54, 72)):
        cv.box_outline(sx0 - 1, 16, sx1 + 1, 24, c("darkwood", 2))
        for y in range(17, 24):
            for x in range(sx0, sx1 + 1):
                h = dhash(x, y, 5401)
                if (x + y * 2) % 11 == 0 and h > 130:
                    col = c("teal", 5)
                elif y <= 18 or (x - sx0) <= 2:
                    col = c("midori", 5 if (h & 3) == 0 else 4)
                else:
                    col = c("teal", 3 if (h & 1) else 2)
                cv.px(x, y, col)
    for dx_r in (28, 29, 52, 53):
        cv.vline(dx_r, 16, 24, c("cha", 4 if (dx_r & 1) == 0 else 3))

    # Front Overhanging Lip Shadow & Carved Rosewood Facade (x=3..75, y=27..44)
    cv.rect(3, 27, 75, 43, c("darkwood", 0))
    cv.hline(4, 74, 27, c("darkwood", 1))
    cv.hline(4, 74, 28, c("cha", 2))
    for sx in (4, 5, 21, 22, 38, 39, 56, 57, 73, 74):
        cv.vline(sx, 28, 42, c("cha", 4 if (sx % 2 == 0) else 2))
    for bx in (4, 21, 38, 56, 73):
        cv.px(bx, 29, c("orange", 5))
        cv.px(bx + 1, 29, c("orange", 3))
        cv.px(bx, 40, c("orange", 4))

    # 4 Recessed Celadon & Openwork Rosewood Cloud-Fret Panels (y=29..40)
    for px0, px1 in ((7, 19), (24, 36), (41, 54), (59, 71)):
        cv.box_outline(px0 - 1, 29, px1 + 1, 40, c("darkwood", 1))
        for y in range(30, 40):
            cv.hline(px0, px1, y, c("teal", 2 if y <= 33 else 1))
        mcx, mcy = (px0 + px1) // 2, 34
        cv.hline(px0 + 1, px1 - 1, 30, c("cha", 3))
        cv.hline(px0 + 1, px1 - 1, 39, c("cha", 4))
        for dy in range(-3, 4):
            span = 4 - abs(dy)
            for dx in range(-span, span + 1):
                dist = abs(dx) + abs(dy)
                if dist in (3, 4):
                    cv.px(mcx + dx, mcy + dy, c("cha", 5 if dy <= 0 else 3))
                elif dist <= 1:
                    cv.px(mcx + dx, mcy + dy, c("orange", 5) if dist == 0 else c("cha", 6))

    # Scalloped rosewood bracket feet & gleaming brass customer foot-rail (y=41..44)
    for fx in (4, 21, 38, 56, 72):
        cv.rect(fx, 41, fx + 3, 44, c("darkwood", 0))
        cv.rect(fx + 1, 41, fx + 2, 43, c("cha", 3))
    for sx_b in (10, 30, 48, 66):
        cv.rect(sx_b, 41, sx_b + 1, 43, c("kuro", 1))
    cv.hline(6, 73, 42, c("orange", 5))
    cv.hline(6, 73, 43, c("orange", 3))
    for gx in range(9, 71, 8):
        cv.px(gx, 42, c("white", 6))


def _draw_inn_counter_top_props(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Unsealed serving jar, celadon wine pot & cups, steamed baozi basket & abacus."""
    c = pal.c
    # 1) Left Counter: Open Serving Clay Jar with Amber Wine & Dipper Handle (x=8..18, y=13..23)
    for y in range(15, 24):
        for x in range(8, 18):
            nx, ny = (x - 12.5) / 4.8, (y - 19.2) / 4.3
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                cv.px(x, y, c("brick", 0) if r2 > 0.74 else c("brick", 5 if nx + ny < 0 else 3))
    cv.rect(10, 14, 15, 16, c("brick", 1))
    cv.hline(11, 14, 15, c("orange", 5))
    cv.px(12, 15, c("white", 6))
    cv.line(13, 15, 18, 10, c("midori", 6))
    cv.line(14, 15, 19, 10, c("cha", 5))

    # 2) Center-Left: Crimson Lacquer Tray with Celadon Gourd Wine Pot & 3 Cups (x=23..43, y=12..24)
    cv.rect(23, 18, 43, 23, c("maple", 0))
    cv.rect(24, 19, 42, 22, c("maple", 2))
    cv.box_outline(24, 18, 42, 22, c("cha", 5))
    cv.fill_ellipse(29.5, 18.0, 3.3, 3.0, lambda x, y, nx, ny: c("teal", 0) if nx * nx + ny * ny > 0.72 else c("teal", 5 if nx + ny < -0.2 else 3))
    cv.fill_ellipse(29.5, 13.8, 2.1, 2.0, lambda x, y, nx, ny: c("teal", 0) if nx * nx + ny * ny > 0.70 else c("teal", 4))
    cv.px(29, 12, c("orange", 5))
    cv.px(28, 17, c("white", 6))
    cv.line(26, 17, 24, 15, c("teal", 4))
    cv.line(32, 14, 34, 17, c("teal", 3))
    for cx_cup, cy_cup in ((36, 19), (40, 18), (39, 21)):
        cv.rect(cx_cup - 1, cy_cup, cx_cup + 1, cy_cup + 1, c("teal", 1))
        cv.hline(cx_cup - 1, cx_cup + 1, cy_cup, c("teal", 5))
        cv.px(cx_cup, cy_cup, c("orange", 5))

    # 3) Center-Right: Woven Bamboo Steamer Basket (`만두 찜기`) with 5 Distinct Baozi & Steam
    for y in range(13, 24):
        for x in range(47, 63):
            nx, ny = (x - 54.5) / 7.6, (y - 18.2) / 5.0
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            if y >= 19:
                col = c("darkwood", 0) if (r2 > 0.84 or y == 23) else (c("cha", 6 if (x & 1) else 4) if y == 20 else c("cha", 5 if nx < 0 else 3))
                cv.px(x, y, col)
            else:
                cv.px(x, y, c("cha", 6 if r2 > 0.76 else 1))

    # 5 Distinct snowy-white pleated steamed buns separated by subtle cream shading
    for bx, by in ((51, 15), (56, 15), (59, 17), (51, 18), (55, 18)):
        cv.rect(bx - 1, by - 1, bx + 1, by + 1, c("cream", 3))
        cv.rect(bx - 1, by - 1, bx, by, c("white", 6))
        cv.px(bx + 1, by - 1, c("white", 5))
        cv.px(bx, by - 1, c("cha", 6))
    for sx, sy, ramp_i in ((51, 11, 5), (50, 9, 6), (55, 10, 6), (56, 8, 6), (55, 6, 5), (59, 11, 5), (60, 9, 5)):
        cv.px(sx, sy, c("white", ramp_i))

    # 4) Right End: Rosewood Innkeeper's Abacus (`산판`) & Brass Coin Stack (x=65..74, y=15..22)
    cv.rect(65, 17, 73, 22, c("darkwood", 0))
    cv.box_outline(65, 17, 73, 22, c("cha", 3))
    cv.hline(66, 72, 19, c("cha", 4))
    for ax in range(66, 73, 2):
        cv.px(ax, 18, c("orange", 5))
        cv.px(ax, 20, c("orange", 4))
        cv.px(ax, 21, c("cha", 6))
    cv.vline(74, 15, 18, c("orange", 4))
    cv.px(74, 15, c("orange", 5))


def build_inn_wine_counter(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 48, pal)
    _draw_counter_back_credenza_and_ladles(cv, pal)
    _draw_inn_counter_carcase(cv, pal)
    _draw_inn_counter_top_props(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. mu-f18-in-sword-casting-furnace.png (64x64, 4x4, type: "furniture")
#    Divine Swordsmith Indoor Stone-and-Bronze Casting Furnace pouring molten
#    gold-orange steel into a jian-blade stone mold + horned anvil.
# ===========================================================================


def _draw_furnace_chimney_and_body(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Blue-granite & antique-bronze sword smelting furnace + blazing firebox."""
    c = pal.c
    # Grounded 2-tone contact shadow hugging furnace base, stone mold & anvil (y=50..62)
    cv.rect(5, 50, 16, 52, c("ink", 0))
    cv.hline(6, 15, 53, c("ink", 1))
    cv.rect(15, 58, 46, 61, c("ink", 0))
    cv.hline(16, 46, 62, c("ink", 1))
    cv.fill_ellipse(52.5, 58.0, 8.5, 3.2, lambda x, y, nx, ny: c("ink", 1 if nx * nx + ny * ny > 0.68 else 0))

    # Left Bellows Bamboo/Bronze Tuyere Pipe feeding oxygen into furnace flank (x=1..7, y=31..41)
    cv.line(1, 33, 6, 37, c("darkwood", 0))
    cv.line(1, 34, 6, 38, c("cha", 5))
    cv.line(1, 35, 6, 39, c("cha", 3))
    cv.line(1, 36, 6, 40, c("darkwood", 0))
    cv.vline(3, 34, 37, c("orange", 4))  # bronze collar band

    # Upper Tapered Chimney Hood & Glowing 3/4 Flue Mouth (x=9..31, y=2..17)
    for y in range(5, 18):
        half = 8 + (y - 5) * 4 // 12
        x0, x1 = 20 - half, 20 + half
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, c("stone", 0))
            elif y in (5, 6, 11, 17):
                # Riveted antique-bronze chimney reinforcement collars
                cv.px(x, y, c("cha", 6 if x < 20 else 3))
            else:
                course = ((y - 6) // 3 + (x // 5)) % 3
                lit = 4 if x < 18 else (3 if x < 24 else 2)
                cv.px(x, y, c("stone", max(1, lit - (1 if course == 0 else 0))))
        if y in (6, 11, 17):
            cv.px(x0 + 2, y, c("orange", 5))
            cv.px(x1 - 2, y, c("orange", 4))

    # 3/4 Top Flue Crown Ring & Rising Ember Glow (x=11..29, y=1..6)
    cv.box_outline(11, 2, 29, 6, c("darkwood", 0))
    cv.hline(12, 28, 3, c("cha", 5))
    cv.hline(12, 28, 5, c("cha", 6))
    cv.hline(14, 26, 4, c("orange", 4))
    cv.hline(16, 24, 4, c("orange", 5))
    cv.px(19, 1, c("orange", 5))
    cv.px(22, 0, c("orange", 4))
    cv.px(16, 1, c("red", 4))

    # Main Octagonal Blue-Granite & Bronze Smelting Furnace Body (x=4..36, y=18..51)
    # 3/4 Top Shoulder Ledge (y=18..22)
    cv.rect(5, 18, 35, 22, c("stone", 0))
    cv.hline(6, 34, 19, c("stone", 5))
    cv.hline(6, 34, 20, c("stone", 4))
    cv.hline(5, 35, 21, c("cha", 5))
    cv.hline(5, 35, 22, c("cha", 3))

    # Heavy Coursed Blue-Granite Masonry Body + Riveted Bronze Corner Straps (y=23..50)
    for y in range(23, 51):
        inset = 1 if y >= 48 else 0
        x0, x1 = 4 + inset, 36 - inset
        is_mortar = (y - 23) % 5 == 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 50:
                cv.px(x, y, c("stone", 0))
            elif x in (x0 + 1, x0 + 2, x1 - 2, x1 - 1):
                # Heavy vertical riveted bronze corner pilasters
                cv.px(x, y, c("cha", 5 if x < 20 else 3))
            elif is_mortar or ((x + (y // 5) * 4) % 8 == 0):
                cv.px(x, y, c("stone", 1))
            else:
                # Warm firelight bounce near central firebox + top-left stone shading
                dist_fire = math.hypot(x - 20.0, y - 32.0)
                if dist_fire < 10.5:
                    cv.px(x, y, c("aka", 3 if dist_fire > 8.5 else 4))
                else:
                    cv.px(x, y, c("stone", 4 if x < 17 else (3 if x < 27 else 2)))

    # Bronze rivets along corner pilasters + symmetrical bronze geometric beast crest (y=23..26)
    for ry in range(25, 48, 6):
        cv.px(6, ry, c("orange", 5))
        cv.px(34, ry, c("orange", 4))
    cv.rect(14, 23, 26, 26, c("cha", 2))
    cv.hline(15, 25, 23, c("orange", 4))
    cv.px(17, 24, c("orange", 5))  # left bronze beast eye
    cv.px(23, 24, c("orange", 5))  # right bronze beast eye
    cv.hline(19, 21, 25, c("cha", 6))

    # Blazing Arched Firebox Mouth with Bronze Grate Bars (x=12..28, y=27..37)
    for y in range(27, 38):
        for x in range(12, 29):
            nx = (x - 20.0) / 8.2
            ny = (y - 34.0) / 7.5
            if y < 32 and (nx * nx + ny * ny > 1.0):
                continue
            if x in (12, 28) or y == 37 or (y < 32 and nx * nx + ny * ny > 0.74):
                cv.px(x, y, c("cha", 3 if y < 31 else 1))
            else:
                core = math.hypot((x - 20.0) / 5.5, (y - 34.0) / 4.2)
                if core < 0.45:
                    cv.px(x, y, c("white", 6))
                elif core < 0.78:
                    cv.px(x, y, c("orange", 5))
                elif core < 1.05:
                    cv.px(x, y, c("orange", 4))
                else:
                    cv.px(x, y, c("red", 3))
    # Vertical dark iron grate teeth across lower firebox
    for gx in (16, 20, 24):
        cv.vline(gx, 32, 36, c("darkwood", 1))


def _draw_molten_pour_mold_and_anvil(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Bronze tap spout, molten gold-orange steel cascade, stone jian mold & horned anvil."""
    c = pal.c
    # Protruding Bronze Tap Spout at furnace lower front (x=21..28, y=39..44)
    cv.rect(21, 39, 27, 43, c("darkwood", 0))
    cv.rect(22, 40, 26, 42, c("cha", 5))
    cv.px(22, 40, c("orange", 5))

    # Carved 3/4 Blue-Granite Jian-Blade Casting Mold Trough (x=15..45, y=45..60)
    # 3/4 Top Face of Stone Mold Block (y=45..54) + Chiseled Front Face (y=55..60)
    cv.rect(15, 45, 45, 60, c("stone", 0))
    for y in range(46, 55):
        for x in range(16, 45):
            h = dhash(x, y, 5402)
            # Warm orange reflection around the glowing blade channel
            if 18 <= x <= 43 and 48 <= y <= 52:
                cv.px(x, y, c("aka", 4 if y == 48 else 3))
            else:
                cv.px(x, y, c("stone", 5 if (y == 46 or x <= 18) else (4 if (h & 1) else 3)))
    # Chiseled front elevation of stone mold block + bronze clamp pins
    for y in range(55, 60):
        for x in range(16, 45):
            if (x - 16) % 10 == 0:
                cv.px(x, y, c("stone", 1))
            else:
                cv.px(x, y, c("stone", 3 if y == 55 else 2))
    for cx_pin in (20, 30, 40):
        cv.rect(cx_pin, 55, cx_pin + 1, 57, c("orange", 4))
        cv.px(cx_pin, 55, c("orange", 5))

    # Recessed Double-Edged Wuxia Jian Sword Cavity Filled with Molten Steel (x=18..43, y=48..52)
    # Hilt tang (x=18..21), flared jian crossguard (x=22..24, y=47..53), blade (x=25..41), diamond tip (x=42..43)
    cv.rect(22, 47, 24, 53, c("orange", 3))
    cv.vline(23, 48, 52, c("orange", 5))
    cv.px(23, 50, c("white", 6))
    # Tang & straight double-edged jian blade glowing white-gold
    cv.hline(18, 22, 50, c("orange", 5))
    cv.hline(24, 41, 49, c("orange", 4))
    cv.hline(24, 42, 50, c("white", 6))
    cv.hline(24, 41, 51, c("orange", 5))
    cv.px(43, 50, c("orange", 5))  # sharp glowing sword point
    cv.hline(25, 40, 48, c("red", 3))
    cv.hline(25, 40, 52, c("red", 3))

    # Cascading Molten Gold-Orange Steel Stream from Spout into Mold (x=23..26, y=41..50)
    for y in range(41, 51):
        cv.px(23, y, c("orange", 4))
        cv.px(24, y, c("white", 6))
        cv.px(25, y, c("orange", 5))
        cv.px(26, y, c("red", 4) if (y & 1) else c("orange", 3))
    # Crisp flying molten sparks (binary alpha 255!)
    for sx, sy, col in (
        (21, 43, c("orange", 5)), (28, 44, c("white", 6)),
        (20, 46, c("orange", 4)), (29, 47, c("orange", 5)), (33, 46, c("orange", 5)),
    ):
        cv.px(sx, sy, col)

    # Right Side: Iron-Hooped Timber Stump & Horned Swordsmith Anvil (x=43..61, y=31..58)
    # Bound rosewood stump (x=47..58, y=44..58)
    for y in range(44, 59):
        for x in range(47, 59):
            if x in (47, 58) or y == 58:
                cv.px(x, y, c("darkwood", 0))
            elif y in (47, 54):
                cv.px(x, y, c("kuro", 4 if x < 53 else 2))  # iron stump hoops
            else:
                grain = 1 if ((x + y // 3) % 3 == 0) else 0
                cv.px(x, y, c("cha", (4 if x < 52 else 2) + grain))

    # Classic 3/4 Horned Forging Anvil (x=43..61, y=33..45)
    # Tapered conical left horn (x=43..48, y=35..39)
    for x in range(43, 49):
        half_h = (x - 42) // 2
        for y in range(37 - half_h, 38 + half_h):
            cv.px(x, y, c("kuro", 0) if y == 37 + half_h else c("steel", 5 if y <= 36 else 3))
    # Bright 3/4 flat steel anvil top face (x=48..61, y=33..38)
    cv.rect(48, 33, 61, 38, c("kuro", 0))
    cv.rect(49, 34, 60, 37, c("steel", 5))
    cv.hline(49, 60, 34, c("steel", 6))
    cv.px(58, 35, c("kuro", 0))  # square hardy hole
    # Waisted cast-iron anvil body & flared foot (y=39..45)
    cv.rect(50, 39, 56, 42, c("kuro", 2))
    cv.vline(50, 39, 42, c("kuro", 0))
    cv.vline(56, 39, 42, c("kuro", 0))
    cv.rect(48, 43, 58, 45, c("kuro", 0))
    cv.hline(49, 57, 43, c("steel", 4))
    cv.hline(49, 57, 44, c("kuro", 3))

    # Forged cross-peen hammer resting across anvil top & iron tongs leaning at right
    cv.line(51, 31, 56, 36, c("cha", 6))  # wooden hammer handle
    cv.rect(50, 31, 53, 33, c("kuro", 0))
    cv.hline(50, 53, 31, c("steel", 6))
    cv.line(59, 42, 61, 56, c("kuro", 2))  # leaning smith's tongs
    cv.line(60, 42, 62, 56, c("steel", 4))


def build_sword_casting_furnace(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 64, pal)
    _draw_furnace_chimney_and_body(cv, pal)
    _draw_molten_pour_mold_and_anvil(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. mu-f18-in-zhuge-mechanism-console.png (64x48, 4x3, type: "furniture")
#    Sect Secret-Chamber Interlocking Bronze Gear & Bagua Lock Pedestal
#    (`기관 제어반`) with rotating octagonal jade dial & iron levers.
# ===========================================================================


def _draw_toothed_gear(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    cy: int,
    r_outer: int,
    *,
    bronze: bool = True,
) -> None:
    """Crisp pixel-art interlocking spur gear with 8 distinct teeth & axle hub."""
    c = pal.c
    rim_hi = c("orange", 5) if bronze else c("steel", 5)
    rim_mid = c("cha", 5) if bronze else c("steel", 3)
    rim_lo = c("cha", 2) if bronze else c("kuro", 2)
    con = c("darkwood", 0) if bronze else c("kuro", 0)

    for y in range(cy - r_outer - 1, cy + r_outer + 2):
        for x in range(cx - r_outer - 1, cx + r_outer + 2):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            tooth = math.cos(ang * 8.0) > 0.25
            lim = float(r_outer) if tooth else float(r_outer - 1.3)
            if d > lim:
                continue
            if d > lim - 0.95:
                cv.px(x, y, rim_hi if (dx + dy < 0 and tooth) else con)
            elif d < 1.6:
                cv.px(x, y, c("orange", 5) if d < 0.9 else con)
            elif d < r_outer * 0.52:
                # Open spoked interior with crossbars
                if dx == 0 or dy == 0:
                    cv.px(x, y, rim_mid)
                else:
                    cv.px(x, y, c("ink", 0))
            else:
                cv.px(x, y, rim_hi if (dx + dy < -1) else (rim_mid if dx + dy <= 2 else rim_lo))


def _draw_console_pedestal_and_gearbox(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Stepped bluestone & bronze secret-chamber pedestal + cutaway gear train."""
    c = pal.c
    # Grounded 2-tone contact shadow (x=5..59, y=43..46)
    cv.hline(6, 58, 46, c("ink", 1))
    cv.rect(5, 44, 59, 45, c("ink", 0))

    # Stepped Blue-Granite Base Plinth with Bronze Claw Corner Shoes (x=6..57, y=38..44)
    cv.rect(6, 38, 57, 44, c("stone", 0))
    for y in range(39, 44):
        for x in range(7, 57):
            if y == 39:
                cv.px(x, y, c("stone", 4 if x < 34 else 3))
            elif (x - 7) % 12 == 0:
                cv.px(x, y, c("stone", 1))
            else:
                cv.px(x, y, c("ibushi", 3 if y <= 41 else 2))
    # Bronze corner claw mounts
    for bx0, bx1 in ((6, 11), (52, 57)):
        cv.rect(bx0, 39, bx1, 44, c("darkwood", 0))
        cv.rect(bx0 + 1, 40, bx1 - 1, 43, c("cha", 4))
        cv.hline(bx0 + 1, bx1 - 1, 40, c("orange", 5))

    # Main Console Housing & Cutaway Bronze Gear-Train Front Window (x=8..55, y=25..38)
    cv.rect(8, 25, 55, 38, c("darkwood", 0))
    # Riveted antique-bronze stiles & cornice molding
    cv.hline(9, 54, 25, c("cha", 6))
    cv.hline(9, 54, 26, c("cha", 4))
    cv.hline(9, 54, 38, c("cha", 5))
    for sx in (9, 10, 11, 52, 53, 54):
        cv.vline(sx, 26, 37, c("cha", 5 if sx < 20 else 3))
    for ry in (28, 33, 36):
        cv.px(10, ry, c("orange", 5))
        cv.px(53, ry, c("orange", 4))

    # Deep recessed mechanism cavity (`x=12..51, y=27..37`) + horizontal iron rack bar
    cv.rect(12, 27, 51, 37, c("ink", 0))
    cv.hline(12, 51, 36, c("kuro", 2))
    for tx in range(13, 51, 2):
        cv.px(tx, 35, c("steel", 4))  # toothed linear rack rail

    # Three Interlocking Bronze & Steel Cogwheels inside the front cutaway cavity!
    _draw_toothed_gear(cv, pal, 19, 32, 5, bronze=True)
    _draw_toothed_gear(cv, pal, 31, 31, 6, bronze=False)
    _draw_toothed_gear(cv, pal, 43, 32, 5, bronze=True)

    # Luminous emerald-jade lock indicator gems flanking the cutaway frame
    for gx in (13, 50):
        cv.rect(gx, 28, gx + 1, 29, c("foliage", 5))
        cv.px(gx, 28, c("foliage", 6))


def _draw_console_octagonal_jade_dial_and_levers(cv: PixelCanvas, pal: PaletteBank) -> None:
    """3/4 bronze top deck, rotating octagonal celadon-jade Bagua dial & iron levers."""
    c = pal.c
    # 3/4 Top Mechanism Control Deck (x=8..55, y=10..24 -> 15px visible top plane!)
    cv.rect(8, 10, 55, 24, c("darkwood", 0))
    cv.box_outline(9, 11, 54, 23, c("cha", 5))
    for y in range(12, 23):
        for x in range(10, 54):
            h = dhash(x, y, 5403)
            cv.px(x, y, c("ibushi", 2 if (y <= 15 or (h & 3) == 0) else 1))
    # Corner bronze bolts on top deck
    for bx, by in ((10, 12), (53, 12), (10, 22), (53, 22)):
        cv.px(bx, by, c("orange", 5))

    # Flanking Surface Meshing Bronze Spur Gears on Top Deck (left cx=14, right cx=49)
    _draw_toothed_gear(cv, pal, 15, 17, 4, bronze=True)
    _draw_toothed_gear(cv, pal, 48, 17, 4, bronze=True)

    # Centerpiece: Foreshortened 3/4 Octagonal Celadon-Jade Bagua Lock Dial (cx=31.5, cy=17.0)
    cx, cy = 31.5, 17.0
    for y in range(9, 26):
        for x in range(18, 46):
            nx = (x - cx) / 13.0
            ny = (y - cy) / 7.8
            # Octagonal Chebyshev-Manhattan norm for crisp 8-sided jade dial!
            oct_d = max(abs(nx), abs(ny), (abs(nx) + abs(ny)) * 0.72)
            if oct_d > 1.0:
                continue
            if oct_d > 0.87:
                # Notched gilded-bronze outer bezel ring
                is_detent = (abs(x - 31) <= 1) or (abs(y - 17) <= 0)
                cv.px(x, y, c("orange", 5) if is_detent else c("cha", 4 if ny < 0 else 2))
            elif oct_d > 0.46:
                # Translucent carved celadon-jade octagonal ring
                lit = -nx * 0.5 - ny * 0.6
                if lit > 0.28:
                    col = c("teal", 5)
                elif lit > -0.15:
                    col = c("teal", 4)
                else:
                    col = c("teal", 2)
                cv.px(x, y, col)
            elif oct_d > 0.37:
                # Crisp dark-jade & bronze inner bezel separating Yin-Yang core from celadon ring
                cv.px(x, y, c("teal", 1) if ny < 0 else c("darkwood", 0))
            else:
                # Central Yin-Yang / Taiji Nephrite & Dark-Obsidian Core
                swirl = nx + 0.35 * math.sin(ny * 3.0)
                cv.px(x, y, c("white", 6 if ny < 0 else 5) if swirl <= 0 else c("ink", 0))

    # Twin opposing Taiji eye dots + 8 pure geometric trigram bar marks (ZERO text!)
    cv.px(30, 16, c("ink", 0))
    cv.px(33, 18, c("white", 6))
    # Crisp 2-3px geometric solid/broken bar notches on the 8 octagonal sectors
    cv.hline(30, 33, 11, c("orange", 5))  # N solid bar
    cv.px(30, 23, c("orange", 5))         # S broken bar
    cv.px(33, 23, c("orange", 5))
    cv.vline(21, 16, 18, c("orange", 5))  # W solid bar
    cv.px(42, 16, c("orange", 5))         # E broken bar
    cv.px(42, 18, c("orange", 5))
    for dx_d, dy_d in ((-7, -4), (7, -4), (-7, 4), (7, 4)):
        cv.hline(int(cx + dx_d) - 1, int(cx + dx_d), int(cy + dy_d), c("teal", 1))

    # Flanking Forged-Iron Ratchet Quadrants & Throw Levers (Left x=2..9, Right x=54..61)
    # Left dual ratchet quadrant + 2 staggered levers (crimson & jade grips)
    cv.rect(4, 20, 8, 30, c("kuro", 0))
    cv.rect(5, 21, 7, 29, c("kuro", 3))
    cv.hline(5, 7, 21, c("steel", 5))
    # Forward-thrown left iron lever (crimson lacquer grip)
    cv.line(6, 25, 2, 11, c("kuro", 0))
    cv.line(7, 25, 3, 11, c("steel", 5))
    cv.rect(1, 8, 4, 11, c("red", 1))
    cv.rect(2, 9, 3, 10, c("red", 4))
    cv.px(2, 9, c("red", 5))
    # Rearward-thrown inner left iron lever (celadon jade grip)
    cv.line(7, 23, 6, 7, c("kuro", 1))
    cv.line(8, 23, 7, 7, c("steel", 4))
    cv.rect(5, 5, 8, 7, c("teal", 1))
    cv.hline(6, 7, 5, c("teal", 5))

    # Right heavy master clutch ratchet + angled gilded-knob lever (x=55..62)
    cv.rect(55, 20, 59, 30, c("kuro", 0))
    cv.rect(56, 21, 58, 29, c("kuro", 2))
    cv.hline(56, 58, 21, c("steel", 4))
    cv.line(57, 25, 61, 9, c("kuro", 0))
    cv.line(56, 25, 60, 9, c("steel", 5))
    cv.rect(59, 6, 62, 9, c("darkwood", 0))
    cv.rect(60, 7, 61, 8, c("orange", 5))
    cv.px(60, 7, c("white", 6))


def build_zhuge_mechanism_console(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48, pal)
    _draw_console_pedestal_and_gearbox(cv, pal)
    _draw_console_octagonal_jade_dial_and_levers(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. mu-f18-in-scholar-calligraphy-desk.png (64x48, 4x3, type: "furniture")
#    Master's Carved Rosewood Writing Table (`서안`) with unrolled white Xuan
#    scroll (landscape sketch, zero text!), brush hanger rack, inkstone & bronze seal.
# ===========================================================================


def _draw_rosewood_writing_table_carcase(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Ming/Jianghu carved rosewood writing desk with cloud spandrels & open legs."""
    c = pal.c
    # Grounded 2-tone foot shadows strictly under left & right 3/4 leg assemblies (clean open gap!)
    cv.rect(4, 43, 14, 45, c("ink", 0))
    cv.hline(5, 14, 46, c("ink", 1))
    cv.rect(9, 40, 15, 42, c("ink", 1))
    cv.rect(49, 43, 59, 45, c("ink", 0))
    cv.hline(49, 58, 46, c("ink", 1))
    cv.rect(48, 40, 54, 42, c("ink", 1))

    # Rear 3/4 Rosewood Legs & Side Stretchers (drawn first for authentic 3/4 depth!)
    for rx0 in (10, 50):
        cv.rect(rx0, 32, rx0 + 3, 40, c("darkwood", 0))
        cv.vline(rx0 + 1, 33, 39, c("darkwood", 3))
        cv.vline(rx0 + 2, 33, 39, c("darkwood", 2))
    # Side stretcher bars connecting front & back legs in 3/4 perspective
    cv.line(7, 39, 11, 37, c("cha", 3))
    cv.line(7, 40, 11, 38, c("darkwood", 0))
    cv.line(56, 39, 51, 37, c("cha", 2))
    cv.line(56, 40, 51, 38, c("darkwood", 0))

    # Broad 3/4 Polished Rosewood Tabletop (x=3..60, y=12..26 -> 15px visible top!)
    cv.rect(3, 12, 60, 26, c("darkwood", 0))
    # Outer mitered rosewood frame rails
    cv.hline(4, 59, 13, c("cha", 6))
    cv.hline(4, 59, 14, c("cha", 4))
    cv.hline(4, 59, 24, c("cha", 5))
    cv.hline(4, 59, 25, c("cha", 3))
    cv.vline(4, 13, 25, c("cha", 5))
    cv.vline(5, 14, 24, c("cha", 4))
    cv.vline(58, 14, 24, c("cha", 3))
    cv.vline(59, 13, 25, c("cha", 2))
    # Inset floating burl-rosewood center panel (x=6..57, y=15..23)
    cv.box_outline(6, 15, 57, 23, c("darkwood", 2))
    for y in range(16, 23):
        for x in range(7, 57):
            h = dhash(x // 3, y, 5404)
            cv.px(x, y, c("aka", 3) if (h % 5 == 0) else c("wood", 4 if (x + y < 44) else 3))

    # Recessed Waist, Twin Frieze Drawers & Openwork Cloud Apron (x=5..58, y=27..35)
    cv.hline(5, 58, 27, c("darkwood", 0))
    cv.rect(5, 28, 58, 33, c("darkwood", 0))
    for dx0, dx1 in ((8, 29), (34, 55)):
        cv.rect(dx0, 29, dx1, 32, c("cha", 3))
        cv.hline(dx0, dx1, 29, c("cha", 5))
        # Gleaming brass bail pull handle in drawer center
        mx = (dx0 + dx1) // 2
        cv.hline(mx - 2, mx + 2, 30, c("orange", 5))
        cv.hline(mx - 1, mx + 1, 31, c("orange", 3))
    # Central carved ruyi-cloud medallion between drawers
    cv.rect(30, 29, 33, 33, c("cha", 4))
    cv.hline(31, 32, 30, c("orange", 5))
    cv.hline(31, 32, 31, c("teal", 4))  # tiny jade inlay cabochon

    # Openwork carved cloud spandrels under outer apron corners (y=34..36)
    cv.rect(9, 34, 15, 35, c("cha", 3))
    cv.hline(9, 13, 36, c("darkwood", 0))
    cv.rect(48, 34, 54, 35, c("cha", 2))
    cv.hline(50, 54, 36, c("darkwood", 0))

    # Sturdy Front Rosewood Legs with Brass Hoof Ferrules (x=5..8 & x=55..58, y=33..44)
    for lx0, shade in ((5, 5), (55, 4)):
        cv.rect(lx0, 33, lx0 + 3, 44, c("darkwood", 0))
        cv.vline(lx0 + 1, 33, 41, c("cha", shade))
        cv.vline(lx0 + 2, 33, 41, c("cha", shade - 2))
        # Polished brass horse-hoof foot ferrules at y=42..43
        cv.hline(lx0 + 1, lx0 + 2, 42, c("orange", 5))
        cv.hline(lx0 + 1, lx0 + 2, 43, c("orange", 3))


def _draw_xuan_scroll_brush_rack_and_seals(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Unrolled shan-shui Xuan scroll (ZERO text!), brush rack, inkstone & bronze seal."""
    c = pal.c
    # 1) Center Desk: Unrolled White Xuan Paper Scroll (`산수화 화선지`, x=16..43, y=14..24)
    # Left & right celadon-brocade scroll rollers with protruding jade/wood end knobs
    for rx0 in (16, 42):
        cv.vline(rx0, 14, 24, c("cha", 6))
        cv.px(rx0, 14, c("teal", 5))
        cv.px(rx0, 24, c("teal", 4))
        cv.vline(rx0 + (1 if rx0 == 16 else -1), 15, 23, c("teal", 3))
    # Luminous white Xuan paper sheet (`x=18..40, y=15..23`) + 1px paper edge shadow
    cv.hline(18, 40, 24, c("darkwood", 1))
    for y in range(15, 24):
        for x in range(18, 41):
            cv.px(x, y, c("white", 6 if (x + y < 52) else 5))

    # Celadon jade paperweight bar holding top of scroll (`x=25..34, y=15`)
    cv.hline(25, 34, 15, c("teal", 4))
    cv.hline(26, 32, 15, c("teal", 5))
    cv.px(29, 15, c("orange", 5))

    # Pure Pictorial Shan-Shui Ink-Wash Landscape Sketch on Scroll (ZERO text/glyphs!)
    # Distant misty Jiangnan double-peak ridge on right (`x=29..38, y=17..21`)
    for x, top_y in ((29, 20), (30, 19), (31, 18), (32, 19), (33, 18), (34, 17), (35, 17), (36, 18), (37, 19), (38, 20)):
        cv.vline(x, top_y, 20, c("rooftile", 4 if x in (34, 35) else 5))
    # Asymmetric foreground dark-ink crag on left (`x=20..28, y=16..21`) + cliffside pine
    for x, top_y in ((20, 21), (21, 19), (22, 17), (23, 16), (24, 17), (25, 18), (26, 18), (27, 20), (28, 21)):
        cv.vline(x, top_y, 21, c("ink", 1 if top_y <= 17 else 2))
    cv.hline(25, 29, 18, c("midori", 4))  # miniature cliffside pine bough
    cv.px(26, 17, c("midori", 5))
    # Winding pale mist river + miniature skiff dot + 2x2 solid vermilion seal square
    cv.hline(27, 36, 22, c("glass", 5))
    cv.px(31, 22, c("darkwood", 2))
    cv.hline(30, 37, 21, c("cream", 4))
    cv.rect(38, 16, 39, 17, c("red", 4))  # pure 2x2 red seal square, zero characters!

    # 2) Left Desk: Upright Carved Rosewood Brush Hanger Rack (`필가`, x=5..15, y=2..18)
    # Stepped rosewood base shoe (`x=5..15, y=16..18`)
    cv.rect(5, 16, 15, 18, c("darkwood", 0))
    cv.hline(6, 14, 17, c("cha", 5))
    # Twin vertical rosewood pillars (`x=6` & `x=14`, `y=4..16`)
    cv.vline(6, 4, 16, c("cha", 5))
    cv.vline(7, 5, 16, c("darkwood", 0))
    cv.vline(14, 4, 16, c("cha", 4))
    cv.vline(13, 5, 16, c("darkwood", 0))
    # Upturned carved dragon/cloud top crossbar (`x=4..16, y=2..5`)
    cv.hline(4, 16, 3, c("darkwood", 0))
    cv.hline(5, 15, 4, c("cha", 6))
    cv.px(4, 2, c("cha", 6))
    cv.px(16, 2, c("cha", 5))
    cv.px(10, 2, c("orange", 5))  # central brass cloud finial

    # 3 Hanging Calligraphy Brushes (bamboo & celadon shafts + dark ink-tipped bristles)
    brush_specs = ((8, 12, "cha", 6), (10, 13, "teal", 5), (12, 11, "cha", 5))
    for bx, tip_y, shaft_ramp, shaft_idx in brush_specs:
        cv.px(bx, 5, c("red", 4))  # silk suspension loop
        cv.vline(bx, 6, tip_y - 2, c(shaft_ramp, shaft_idx))
        # Tapered white/ink wolf-hair brush head
        cv.px(bx, tip_y - 1, c("white", 5))
        cv.px(bx, tip_y, c("ink", 1))
        cv.px(bx, tip_y + 1, c("ink", 0))

    # 3) Right Desk: Carved Dark Duan Inkstone (`벼루`), Inkstick & Celadon Water Dropper
    cv.rect(45, 15, 52, 20, c("asphalt", 0))
    cv.box_outline(45, 15, 52, 20, c("stone", 3))
    # Glossy freshly ground black ink pool + wet specular glint
    cv.rect(46, 16, 50, 19, c("ink", 0))
    cv.px(47, 17, c("glass", 5))
    # Angled gilt-capped black inkstick (`먹`) resting across inkstone corner
    cv.line(50, 18, 53, 15, c("kuro", 1))
    cv.px(53, 15, c("orange", 5))
    # Round celadon porcelain water dropper (`연적`, x=54..57, y=15..18)
    cv.rect(54, 16, 57, 18, c("teal", 2))
    cv.hline(55, 56, 15, c("teal", 5))
    cv.px(55, 16, c("white", 6))

    # 4) Front-Right Desk: Gilded Bronze Master's Seal (`옥새`) & Cinnabar Paste Box (`인주함`)
    # Square gilded bronze seal with sculpted beast knob (`x=46..50, y=20..24`)
    cv.rect(46, 21, 50, 24, c("darkwood", 0))
    cv.rect(47, 21, 49, 23, c("orange", 4))
    cv.px(47, 21, c("orange", 5))
    cv.rect(47, 19, 49, 20, c("orange", 5))
    cv.px(48, 19, c("white", 6))
    # Open white porcelain rouge box showing bright vermilion cinnabar paste (`x=52..56, y=20..23`)
    cv.rect(52, 20, 56, 23, c("stone", 1))
    cv.rect(53, 20, 55, 22, c("white", 6))
    cv.rect(53, 21, 55, 22, c("red", 4))
    cv.px(54, 21, c("red", 5))


def build_scholar_calligraphy_desk(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48, pal)
    _draw_rosewood_writing_table_carcase(cv, pal)
    _draw_xuan_scroll_brush_rack_and_seals(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. mu-f18-in-palace-silk-chandelier.png (48x48, 3x3, furniture, hang: true)
#    Hanging Hexagonal Carved Rosewood & Glowing Silk Palace Lantern Chandelier
#    (`육각 궁등`) with crimson silk tassels. (ZERO floor shadow!)
# ===========================================================================


def _draw_chandelier_canopy_and_eave_roof(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Gilded bronze ceiling canopy, jade chain & 3/4 hexagonal upturned rosewood roof."""
    c = pal.c
    # 1) Ceiling Gilded-Bronze Lotus Rose & Linked Chain with Jade Bead (x=19..28, y=0..9)
    cv.rect(19, 0, 28, 2, c("darkwood", 0))
    cv.hline(20, 27, 0, c("orange", 5))
    cv.hline(20, 27, 1, c("cha", 6))
    cv.hline(21, 26, 2, c("orange", 3))
    # Linked bronze chain + carved celadon-jade auspicious bead (`y=3..8`)
    for y in range(3, 9):
        cv.px(23, y, c("orange", 5) if (y & 1) == 0 else c("cha", 3))
        cv.px(24, y, c("darkwood", 0) if (y & 1) == 0 else c("orange", 4))
    cv.rect(22, 5, 25, 6, c("teal", 2))
    cv.hline(23, 24, 5, c("teal", 5))
    cv.px(22, 5, c("white", 6))

    # Crown gilded lotus finial collar (`x=19..28, y=8..10`)
    cv.rect(19, 8, 28, 10, c("darkwood", 0))
    cv.hline(20, 27, 8, c("orange", 5))
    cv.hline(20, 27, 9, c("cha", 5))
    cv.px(22, 8, c("white", 6))

    # 2) 3/4 Hexagonal Carved Rosewood & Celadon-Rib Lantern Roof (x=5..42, y=10..18)
    for y in range(10, 19):
        t = (y - 10) / 8.0
        half = int(round(5.0 + t * 13.0))
        x0, x1 = 23 - half, 24 + half
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 18:
                cv.px(x, y, c("darkwood", 0))
            else:
                rib_l = int(round(21.0 - t * 6.5))
                rib_r = int(round(26.0 + t * 6.5))
                if x in (rib_l, rib_r):
                    cv.px(x, y, c("orange", 5 if x == rib_l else 4))
                elif x < rib_l:
                    cv.px(x, y, c("cha", 5 if (y & 1) == 0 else 4))
                elif x <= rib_r:
                    cv.px(x, y, c("cha", 4 if y <= 14 else 3))
                else:
                    cv.px(x, y, c("cha", 3 if (y & 1) == 0 else 2))

    # Carved gilded dragon-horn eave brackets at all 4 visible hexagonal roof tips
    for hx, dir_x in ((5, -1), (42, 1)):
        cv.px(hx + dir_x, 15, c("orange", 5))
        cv.px(hx + dir_x * 2, 14, c("cha", 7))
        cv.px(hx, 16, c("cha", 6))
        cv.px(hx + dir_x, 16, c("darkwood", 0))
        cv.px(hx, 17, c("darkwood", 0))


def _draw_chandelier_glowing_silk_and_tassel(cv: PixelCanvas, pal: PaletteBank) -> None:
    """True 3/4 hexagonal painted-silk body, eave tassels & flowing crimson central tassel."""
    c = pal.c
    # 3) True 3/4 Hexagonal Carved Rosewood Frame & 3 Luminous Painted-Silk Facets
    # Outer side facets step up 2px toward x=9/38 for authentic hexagonal 3/4 geometry!
    for x in range(9, 39):
        if x < 17:
            step_up = (17 - x) // 3
        elif x > 30:
            step_up = (x - 30) // 3
        else:
            step_up = 0
        y_top = 18
        y_bot = 35 - step_up

        for y in range(y_top, y_bot + 1):
            if y in (y_top, y_bot) or x in (9, 38):
                cv.px(x, y, c("darkwood", 0))
            elif x in (10, 37):
                cv.px(x, y, c("cha", 5 if x == 10 else 2))
            elif x in (17, 18, 29, 30):
                # Front-left & front-right carved rosewood hexagonal corner struts
                cv.px(x, y, c("cha", 5 if x in (17, 29) else 2))
            elif y in (y_top + 1, y_bot - 1):
                # Openwork rosewood key-fret collar moldings top & bottom
                cv.px(x, y, c("cha", 5 if (x & 1) == 0 else 3))
            else:
                # Radial warm candle/oil-lamp glow across silk panels
                is_center = 19 <= x <= 28
                d = math.hypot((x - 23.5) / (6.2 if is_center else 12.2), (y - 26.2) / 6.2)
                if d < 0.34:
                    col = c("white", 6)
                elif d < 0.68:
                    col = c("orange", 5)
                elif d < 1.02:
                    col = c("orange", 4)
                else:
                    col = c("aka", 6 if x < 24 else 5)
                cv.px(x, y, col)

    # Gilded corner clasps on the hexagonal struts
    for sy in (20, 33):
        cv.px(17, sy, c("orange", 5))
        cv.px(30, sy, c("orange", 4))

    # Delicate hand-painted crimson plum-blossom sprigs across all 3 silk facets (ZERO text!)
    # Center facet plum bough
    cv.line(21, 31, 25, 25, c("cha", 3))
    cv.line(25, 27, 27, 24, c("cha", 3))
    for px_b, py_b, r_idx in (
        (22, 28, 4), (23, 27, 5), (26, 24, 4), (27, 23, 5),
        # Left angled silk facet sprig
        (13, 28, 3), (14, 26, 4), (15, 25, 5),
        # Right angled silk facet sprig
        (34, 28, 3), (33, 26, 4), (32, 25, 4),
    ):
        cv.px(px_b, py_b, c("red", r_idx))
    cv.px(13, 27, c("cha", 3))
    cv.px(34, 27, c("cha", 3))
    cv.px(24, 26, c("white", 6))  # luminous inner candle flame heart

    # 4) Four Foreground & Side Crimson Silk Eave Tassels (drawn AFTER body so front pair pops!)
    for fx in (15, 32):
        cv.px(fx, 16, c("orange", 5))
        cv.px(fx, 17, c("cha", 7))
    eave_tassels = ((4, 17, True), (15, 18, False), (32, 18, False), (43, 17, True))
    for tx, ty0, is_outer in eave_tassels:
        cv.px(tx, ty0, c("orange", 5))      # gilded suspension bead
        cv.px(tx, ty0 + 1, c("teal", 5))    # tiny jade spacer bead
        cv.px(tx, ty0 + 2, c("red", 5))
        cv.px(tx, ty0 + 3, c("red", 4))
        cv.px(tx, ty0 + 4, c("red", 3))
        if is_outer:
            cv.px(tx - (1 if tx < 24 else 0), ty0 + 5, c("red", 2))
            cv.px(tx + (0 if tx < 24 else 1), ty0 + 5, c("maple", 2))
        else:
            cv.px(tx, ty0 + 5, c("maple", 2))

    # 5) Lower Stepped Rosewood Base & Gilded Lotus Pendant Cup (x=13..34, y=35..39)
    cv.rect(14, 35, 33, 36, c("darkwood", 0))
    cv.hline(15, 32, 35, c("cha", 5))
    cv.hline(16, 31, 36, c("orange", 4))
    # Tiny gilded corner pearl drops under hexagonal struts
    for px_d in (17, 30):
        cv.px(px_d, 36, c("orange", 5))
        cv.px(px_d, 37, c("red", 4))
    cv.rect(18, 37, 29, 38, c("darkwood", 0))
    cv.hline(19, 28, 37, c("cha", 4))
    cv.rect(21, 38, 26, 39, c("orange", 4))
    cv.hline(22, 25, 38, c("orange", 5))
    cv.px(23, 38, c("white", 6))

    # 6) Imperial Crimson Silk Auspicious Knot, Celadon Jade Ring & Flowing Tassel (y=40..47)
    cv.hline(21, 26, 40, c("red", 3))
    cv.hline(22, 25, 40, c("red", 5))
    cv.hline(20, 27, 41, c("maple", 2))
    cv.hline(22, 25, 41, c("red", 4))
    cv.hline(22, 25, 42, c("teal", 5))
    cv.px(25, 42, c("teal", 3))
    cv.hline(21, 26, 43, c("orange", 5))
    for y in range(44, 48):
        spread = 1 if y >= 46 else 0
        for x in range(21 - spread, 27 + spread):
            if y == 47 and (x % 2 == 1):
                continue
            shade = 5 if x in (22, 23) and y <= 45 else (4 if x <= 24 else 3)
            cv.px(x, y, c("maple", 1) if x in (21 - spread, 26 + spread) else c("red", shade))


def build_palace_silk_chandelier(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48, pal)
    _draw_chandelier_canopy_and_eave_roof(cv, pal)
    _draw_chandelier_glowing_silk_and_tassel(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. mu-f18-in-peony-brocade-carpet.png (64x48, 4x3, furniture, hang: false)
#    Flat 3/4 Woven Crimson-and-Celadon Imperial Cloud & Lotus Medallion Floor Rug.
# ===========================================================================


def _draw_carpet_fringe_and_celadon_border(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Flat 3/4 rectangular carpet grounding edge, silk fringes & celadon key-fret border."""
    c = pal.c
    # 1) Subtle 1px Bottom/Right Pile Grounding Shadow (`y=44`, `x=59`)
    cv.hline(5, 59, 44, c("ink", 1))
    cv.vline(59, 6, 43, c("pavement", 1))

    # 2) Knotted Ivory-Cream & Gold Silk Fringes on Left (x=2..4) & Right (x=59..61)
    for y in range(5, 43):
        if (y - 5) % 2 == 0:
            cv.px(2, y, c("cream", 6))
            cv.px(3, y, c("cha", 7))
            cv.px(4, y, c("cha", 5))
            cv.px(59, y, c("cha", 5))
            cv.px(60, y, c("cream", 5))
            cv.px(61, y, c("cream", 4))
        else:
            cv.px(4, y, c("cream", 3))
            cv.px(59, y, c("cream", 2))

    # 3) Outer Binding, Golden Guard Lines, Celadon Fret Border & Crimson Field (x=5..58, y=4..43)
    for y in range(4, 44):
        for x in range(5, 59):
            weave = 1 if (((x // 2) + y) % 3 == 0 and dhash(x, y, 5406) > 120) else 0

            # 1px front pile edge (`y=43`) & outer crimson-burgundy selvedge (`x=5,58`, `y=4`)
            if y == 43:
                cv.px(x, y, c("maple", 0))
                continue
            if x in (5, 58) or y == 4:
                cv.px(x, y, c("maple", 2 if (y == 4 or x == 5) else 1))
                continue

            # Outer (`x=6,57` / `y=5,42`) & Inner (`x=11,52` / `y=10,37`) Golden Silk Guard Stripes
            in_outer_gold = x in (6, 57) or y in (5, 42)
            in_inner_gold = (11 <= x <= 52 and y in (10, 37)) or (10 <= y <= 37 and x in (11, 52))
            if in_outer_gold:
                cv.px(x, y, c("cha", 7 - weave if (x + y < 56) else 6 - weave))
                continue
            if in_inner_gold:
                cv.px(x, y, c("cha", 6 - weave))
                continue

            # Celadon-Jade Brocade Border Band with Golden Geometric Key-Fret (`x=7..10,53..56`, `y=6..9,38..41`)
            if x < 11 or x > 52 or y < 10 or y > 37:
                fret = ((x // 2) + (y // 2)) % 3 == 0
                if fret:
                    cv.px(x, y, c("cha", 6 - weave))
                else:
                    cv.px(x, y, c("teal", 3 + weave if (x + y < 60) else 2 + weave))
                continue

            # Main Imperial Crimson Woven Silk Field (`x=12..51, y=11..36`)
            base_crimson = 3 if (15 <= x <= 48 and 13 <= y <= 34) else 2
            if ((x * 2 + y) % 9 == 0) and dhash(x, y, 5407) > 150:
                cv.px(x, y, c("red", 2 + weave))
            else:
                cv.px(x, y, c("maple", base_crimson + weave))

    # 4) Four Corner Peony Rosettes + Mid-Border Celadon Jewel Lozenges
    for ccx, ccy in ((8, 7), (55, 7), (8, 40), (55, 40)):
        cv.rect(ccx - 1, ccy - 1, ccx + 1, ccy + 1, c("red", 3))
        cv.px(ccx, ccy, c("orange", 5))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(ccx + ox, ccy + oy, c("pink", 5))
    for mx_b, my_b in ((31, 7), (31, 40), (8, 23), (55, 23)):
        cv.rect(mx_b - 1, my_b - 1, mx_b + 1, my_b + 1, c("cha", 6))
        cv.px(mx_b, my_b, c("teal", 5))


def _draw_carpet_clouds_and_lotus_medallion(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Corner celadon ruyi cloud scrolls, vine spandrels & 3/4 lotus-peony medallion."""
    c = pal.c
    # 5) Four Inner-Field Celadon & Gold Auspicious Cloud Scrolls + Peony Sprigs
    cloud_quads = ((13, 12, 1, 1), (50, 12, -1, 1), (13, 35, 1, -1), (50, 35, -1, -1))
    for qx, qy, sx, sy in cloud_quads:
        for dx, dy, col in (
            # Ruyi cloud head in celadon-jade & golden silk thread
            (0, 0, c("cha", 7)), (1, 0, c("teal", 5)), (2, 0, c("teal", 4)), (3, 0, c("cha", 6)),
            (0, 1, c("teal", 5)), (1, 1, c("white", 5)), (2, 1, c("teal", 4)), (3, 1, c("teal", 3)),
            (0, 2, c("teal", 4)), (1, 2, c("cha", 6)), (2, 2, c("cha", 5)),
            # Trailing golden vine tendril & blooming pink peony bud with sage leaf
            (4, 1, c("cha", 6)), (5, 1, c("pink", 5)), (6, 1, c("red", 4)),
            (5, 2, c("red", 4)), (6, 2, c("midori", 5)),
            (1, 3, c("cha", 6)), (1, 4, c("pink", 5)), (1, 5, c("red", 4)),
            (2, 4, c("midori", 5)),
        ):
            cv.px(qx + dx * sx, qy + dy * sy, col)

    # Delicate woven gold-and-sage tendril & lotus-bud spandrels at N/S/E/W of crimson field
    for vx, vy in ((14, 23), (15, 22), (15, 24), (49, 23), (48, 22), (48, 24)):
        cv.px(vx, vy, c("cha", 6) if vx in (14, 49) else c("midori", 4))
    cv.px(13, 23, c("pink", 5))
    cv.px(50, 23, c("pink", 5))

    # Symmetrical North & South woven golden ruyi crest clasps framing the central medallion
    for cy_clasp, dir_y in ((12, 1), (35, -1)):
        cv.hline(29, 34, cy_clasp, c("cha", 6))
        cv.hline(30, 33, cy_clasp, c("cha", 7))
        cv.px(28, cy_clasp + dir_y, c("teal", 4))
        cv.px(35, cy_clasp + dir_y, c("teal", 4))
        cv.px(27, cy_clasp, c("pink", 4))
        cv.px(36, cy_clasp, c("pink", 4))

    # Symmetrical West & East woven celadon-and-gold lotus side brackets (`x=14..16` & `x=47..49`)
    for cx_br, dir_x in ((15, 1), (48, -1)):
        cv.vline(cx_br, 20, 27, c("teal", 4))
        cv.px(cx_br, 23, c("cha", 7))
        cv.px(cx_br, 24, c("cha", 7))
        cv.px(cx_br + dir_x, 21, c("cha", 6))
        cv.px(cx_br + dir_x, 26, c("cha", 6))
        cv.px(cx_br - dir_x, 19, c("pink", 4))
        cv.px(cx_br - dir_x, 28, c("pink", 4))

    # 6) Foreshortened 3/4 Eight-Petal Imperial Lotus & Peony Medallion (`cx=31.5, cy=23.5`)
    cx, cy = 31.5, 23.5
    rx_m, ry_m = 14.8, 10.2
    for y in range(12, 36):
        for x in range(16, 48):
            nx = (x - cx) / rx_m
            ny = (y - cy) / ry_m
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)
            petal8 = 0.86 + 0.14 * math.cos(ang * 8.0)
            sepal8 = 0.82 + 0.14 * math.cos(ang * 8.0 + math.pi)
            if r > max(petal8, sepal8):
                continue

            if r > petal8 - 0.11 and math.cos(ang * 8.0) >= -0.2:
                cv.px(x, y, c("cha", 7 if ny < 0 else 6))
            elif r > petal8 - 0.12:
                cv.px(x, y, c("teal", 5 if ny < 0 else 4))
            elif r > 0.56:
                lobe = math.cos(ang * 8.0)
                if lobe > 0.35 and r > 0.70:
                    cv.px(x, y, c("pink", 5))
                elif lobe > -0.15:
                    cv.px(x, y, c("red", 4 if ny <= 0 else 3))
                else:
                    cv.px(x, y, c("teal", 3))
            elif r > 0.44:
                is_pearl = int(round((ang + math.pi) / (math.pi / 6.0))) % 2 == 0
                cv.px(x, y, c("cha", 7) if is_pearl else c("teal", 4))
            elif r > 0.23:
                lobe4 = math.cos(ang * 4.0)
                cv.px(x, y, c("pink", 5 if ny < 0 else 4) if lobe4 > 0.1 else c("red", 3))
            else:
                cv.px(x, y, c("orange", 5) if r < 0.13 else c("cha", 6))

    # Crisp cardinal & diagonal jewel accents inside the 3/4 lotus medallion
    cv.hline(31, 32, 23, c("white", 6))
    cv.hline(31, 32, 24, c("orange", 5))
    for dx_p, dy_p in ((-13, 0), (14, 0), (0, -9), (0, 10)):
        cv.px(int(cx + dx_p), int(cy + dy_p), c("cha", 7))
    for dx_d, dy_d in ((-9, -6), (10, -6), (-9, 7), (10, 7)):
        cv.px(int(cx + dx_d), int(cy + dy_d), c("pink", 5))
        cv.px(int(cx + dx_d), int(cy + dy_d) + (1 if dy_d < 0 else -1), c("cha", 6))


def build_peony_brocade_carpet(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48, pal)
    _draw_carpet_fringe_and_celadon_border(cv, pal)
    _draw_carpet_clouds_and_lotus_medallion(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("mu-f18-in-inn-wine-counter.png", (80, 48), build_inn_wine_counter),
    ("mu-f18-in-sword-casting-furnace.png", (64, 64), build_sword_casting_furnace),
    ("mu-f18-in-zhuge-mechanism-console.png", (64, 48), build_zhuge_mechanism_console),
    ("mu-f18-in-scholar-calligraphy-desk.png", (64, 48), build_scholar_calligraphy_desk),
    ("mu-f18-in-palace-silk-chandelier.png", (48, 48), build_palace_silk_chandelier),
    ("mu-f18-in-peony-brocade-carpet.png", (64, 48), build_peony_brocade_carpet),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f54_murim_interiors_c_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")

            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")

            rep = verify_sprite(stage_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0:
                failed += 1
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )
            staged_files.append(stage_path)

            if preview_4x_dir is not None:
                preview_4x_dir.mkdir(parents=True, exist_ok=True)
                up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
                up.save(preview_4x_dir / filename, format="PNG")

        if failed:
            print(f"F54 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F54 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F54 Murim-Wuxia Indoor Inn, Forge & Mechanism Furniture C (6 PNGs)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Target output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path (murim-wuxia.json)",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
