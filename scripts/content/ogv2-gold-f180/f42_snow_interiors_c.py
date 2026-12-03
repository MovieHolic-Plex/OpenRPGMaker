#!/usr/bin/env python3
"""F42 — Authentic object-gen-v2 Gold Standard Snow-North Indoor Furniture C.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `snow-north`
(Indoor Cabin, Furrier & Guild Furniture C):
  1. sn-f18-in-wall-log-cabin.png        (4x3 = 64x48px, type: "structure")
     Horizontally seamless mod 64, 100% opaque Warm Nordic Spruce Notched-Log
     Cabin Indoor Wall — 3/4 top log header (y=0..4), frosted paned window
     showing snowy pines & twilight sky, brass oil lamp & hung snowshoes.
  2. sn-f18-in-cast-iron-woodstove.png   (3x4 = 48x64px, type: "furniture")
     Ornate Blackened Cast-Iron Nordic Parlor Woodstove with tall stovepipe,
     glowing ember window, steaming copper kettle & birch wood basket.
  3. sn-f18-in-furrier-tailor-table.png  (4x3 = 64x48px, type: "furniture")
     Northern Furrier Workbench spread with snow-wolf & seal pelts, iron shears,
     bone awl, wool thread spools & fur-trimmed winter boots.
  4. sn-f18-in-expedition-map-table.png  (4x3 = 64x48px, type: "furniture")
     Arctic Explorer's Spruce Map Table spread with fjord sea-chart (island
     silhouettes, zero text!), brass compass, spyglass & lit oil lantern.
  5. sn-f18-in-nordic-carved-wardrobe.png (3x4 = 48x64px, type: "furniture")
     Tall Carved Dark-Spruce Double Armoire (Skap) with painted geometric
     frost-rosettes, iron strap hinges & stacked wool blankets on top.
  6. sn-f18-in-antler-iron-chandelier.png (3x3 = 48x48px, type: "furniture", hang: true)
     Hanging Reindeer-Antler & Wrought-Iron Ring Chandelier lit with 6 warm
     tallow candles.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/snow-north.json`
    (pv=0, av=0, #000000=0).
  - Zero text, letters, numbers, or runes anywhere (pure Nordic geometry only).
  - Material-colored [0] ramp contours (`darkwood[0]`, `soil[0]`, `cha[0]`,
    `kuro[0]`, `stone[0]`, `wood[0]`, `white[0]`).
  - Crisp 3/4 top-down perspective (visible top planes, grounded 2-tone shadows
    on floor furniture, 100% opaque mod-64 seamless wall, suspended chandelier).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank, Deterministic Hash & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/stone/pelt grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around snow-north.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path = PALETTE_PATH) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            cols = [self._hex_to_rgba(h) for h in hex_list]
            for r, g, b, _ in cols:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black detected in palette ramp {name}")
            self.ramps[name] = cols

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with binary-alpha & mod-W wrap helpers."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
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
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

    def px_w(self, x: int, y: int, color: RGBA) -> None:
        """Horizontal torus-wrapped pixel write for mod-W seamless walls."""
        if not (0 <= y < self.h):
            return
        xw = x % self.w
        self.buf[y * self.w + xw] = color

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def hline_w(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px_w(x, y, color)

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

    def rect_w(self, x0: int, x1: int, y0: int, y1: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_w(x, y, color)

    def line(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        color: RGBA,
        *,
        only_empty: bool = False,
        wrap_x: bool = False,
    ) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if wrap_x:
                self.px_w(x, y, color)
            else:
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

    def to_image(self, *, require_opaque: bool = False) -> Image.Image:
        if require_opaque:
            for idx, px in enumerate(self.buf):
                if px[3] != 255:
                    y, x = divmod(idx, self.w)
                    raise AssertionError(f"Transparent pixel at ({x}, {y}) on opaque structure")
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. sn-f18-in-wall-log-cabin.png (64x48, 4x3, structure, mod-64, 100% opaque)
#    Warm Nordic Spruce Notched-Log Cabin Indoor Wall:
#    - y=0..4: 3/4 top spruce log header & cross-notched crown cap
#    - y=5..40: 6 warm spruce round-log courses + oakum chinking + mod-64
#      saddle-notched intersecting log ends straddling x=61..63, 0..2
#    - Frosted 2x2 paned window (x=8..31, y=9..33) showing twilight sky,
#      snowy fjord ridge & snow-laden pine silhouettes
#    - Mounted brass oil lamp (x=36..44, y=12..29) casting warm spruce glow
#    - Hung pair of bentwood & rawhide snowshoes (x=47..58, y=10..36)
#    - Chiseled fjord-granite & dark-spruce baseboard plinth (y=41..47)
# ===========================================================================


def _draw_cabin_logs_header_and_plinth(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c
    lamp_cx, lamp_cy = 40.5, 18.0

    # 1A. y=0..4: 3/4 Top Spruce Log Header (horizontally periodic mod 64)
    cv.hline_w(0, 63, 0, c("darkwood", 0))
    for y in range(1, 5):
        for x in range(64):
            xm = x % 64
            h = dhash(xm // 3, y, 4201)
            wave = math.sin((xm / 64.0) * 2.0 * math.pi * 2.0)
            if y == 1:
                col = c("cha", 6 if (h & 3) == 0 else 5)
            elif y == 2:
                col = c("cha", 5 if wave > -0.2 else 4)
            elif y == 3:
                col = c("cha", 4 if (h & 1) else 3)
            else:
                col = c("soil", 1 if (h & 3) == 0 else 2)
            cv.px_w(x, y, col)

    # Top header cross-log saddle crown straddling seam x=-3..2 (61..63, 0..2)
    cv.rect_w(-3, 2, 0, 4, c("darkwood", 1))
    cv.rect_w(-2, 1, 1, 3, c("cha", 5))
    cv.hline_w(-1, 0, 1, c("cha", 6))
    cv.hline_w(-2, 1, 4, c("soil", 1))

    # 1B. y=5..40: 6 Stacked Round Spruce Logs (6px per course) + Lamp Warmth
    for y in range(5, 41):
        course, ry = divmod(y - 5, 6)
        for x in range(64):
            xm = x % 64
            dx_t = min(abs(xm - lamp_cx), 64.0 - abs(xm - lamp_cx))
            dist = math.hypot(dx_t, (y - lamp_cy) * 1.15)
            warm = 1 if dist < 13.5 else 0
            grain = dhash((xm + course * 11) // 4, course * 7 + ry, 4202)
            knot = dhash(xm, course, 4203)
            if ry == 0:
                col = c("cedar", 3) if (xm + course * 5) % 7 == 0 else (c("cedar", min(5, 4 + warm)) if (grain & 1) else c("straw", min(4, 3 + warm)))
            elif ry == 1:
                col = c("cha", min(7, 5 + warm + (1 if grain > 190 else 0)))
            elif ry == 2:
                col = c("soil", 2) if (knot == 7 and 6 < xm < 58) else c("cha", min(6, 4 + warm + (1 if grain > 170 else 0)))
            elif ry == 3:
                col = c("soil", 1) if (knot in (7, 8) and 6 < xm < 58) else (c("earth", min(4, 2 + warm)) if grain < 65 else c("cha", min(5, 3 + warm)))
            elif ry == 4:
                col = c("soil", min(4, 2 + warm)) if (grain & 1) else c("cha", min(4, 2 + warm))
            else:
                col = c("soil", 0 if warm == 0 else 1)
            cv.px_w(x, y, col)

    # 1C. Saddle-Notched Cross-Log Ends straddling seam x=-3..2 (centered at x=-0.5)
    for course in range(6):
        cy0 = 5 + course * 6
        cv.rect_w(-3, 2, cy0, cy0 + 5, c("darkwood", 1))
        for dy in range(6):
            for dx in range(-3, 3):
                xc = dx + 0.5
                r2 = xc * xc + (dy - 2.5) * (dy - 2.5)
                if r2 <= 8.5:
                    col = c("soil", 1 if dy > 2 else 2) if r2 > 5.2 else (c("cha", 5 if dy <= 2 else 4) if r2 > 2.0 else c("cha", 6))
                    cv.px_w(dx, cy0 + dy, col)
        cv.hline_w(-1, 0, cy0 + 2, c("cha", 4))
        cv.hline_w(-1, 0, cy0 + 1, c("cha", 7))

    # 1D. y=41..47: Dark-Spruce Dado Trim & Chiseled Fjord Flagstone Baseboard
    cv.hline_w(0, 63, 41, c("darkwood", 0))
    for x in range(64):
        cv.px_w(x, 42, c("wood", 4 if (dhash(x // 3, 42, 4204) & 1) else 3))
    cv.hline_w(0, 63, 43, c("stone", 0))
    for y in range(44, 48):
        offset = 4 if y < 46 else 12
        for x in range(64):
            bx = (x + offset) % 16
            h = dhash(x, y, 4205 + ((x + offset) // 16) % 4)
            if y == 47 or bx == 0:
                col = c("stone", 0)
            elif bx == 1 and y in (44, 46):
                col = c("stone", 4)
            elif y == 44:
                col = c("flagstone", 3 if (h & 1) else 2)
            else:
                col = c("stone", 2 if h > 110 else 1)
            cv.px_w(x, y, col)


def _draw_frosted_window_lamp_and_snowshoes(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 1E. Frosted 2x2 Paned Cabin Window (x=7..32, y=9..34)
    cv.hline(7, 34, 35, c("darkwood", 0))
    cv.vline(33, 10, 34, c("darkwood", 0))
    cv.rect(7, 9, 32, 31, c("darkwood", 0))
    cv.rect(8, 10, 31, 30, c("cha", 3))
    cv.hline(8, 31, 10, c("cha", 6))
    cv.vline(8, 10, 30, c("cha", 5))
    cv.vline(31, 11, 30, c("soil", 1))
    cv.rect(9, 11, 30, 29, c("darkwood", 1))

    # Exterior Twilight Sky, Snowy Fjord Ridge & Snow-Laden Pines (x=10..29, y=12..28)
    for y in range(12, 29):
        for x in range(10, 30):
            col = c("navy", 1) if y <= 14 else (c("navy", 2 if y <= 16 else 3) if y <= 17 else (c("blue", 2 if y == 18 else 3) if y <= 20 else c("glass", 3)))
            cv.px(x, y, col)
    for sx, sy, sc in ((12, 13, 6), (16, 15, 4), (24, 13, 6), (28, 15, 5)):
        cv.px(sx, sy, c("white", sc))

    ridge_h = [22, 21, 20, 19, 20, 21, 22, 22, 21, 20, 20, 21, 22, 21, 20, 19, 20, 21, 21, 22]
    for idx, x in enumerate(range(10, 30)):
        ry = ridge_h[idx]
        cv.px(x, ry, c("white", 5))
        for y in range(ry + 1, 29):
            cv.px(x, y, c("tile", 4 if x % 3 else 5))

    for px_c, top_y, bot_y in ((13, 15, 28), (21, 16, 28), (26, 14, 28)):
        for y in range(top_y, bot_y + 1):
            tier = y - top_y
            half_w = min(4, 1 + tier // 3)
            for dx in range(-half_w, half_w + 1):
                x = px_c + dx
                if 10 <= x <= 29:
                    is_snow = (tier % 3 == 0) or (abs(dx) == half_w and tier % 3 == 1)
                    cv.px(x, y, c("white", 6 if dx <= 0 else 4) if is_snow else c("foliage", 2 if dx < 0 else (1 if dx == 0 else 0)))

    for x0, y0, x1, y1 in ((10, 12, 18, 19), (21, 12, 29, 19), (10, 21, 18, 28), (21, 21, 29, 28)):
        for fx, fy in ((x0, y0), (x0 + 1, y0), (x0, y0 + 1), (x1, y0), (x0, y1), (x1, y1), (x1 - 1, y1), (x1, y1 - 1)):
            cv.px(fx, fy, c("coolwhite", 4))
        cv.px(x0, y0, c("white", 6))
        cv.px(x1, y1, c("white", 5))
        cv.line(x0 + 2, y0 + 4, x0 + 4, y0 + 2, c("glass", 5))

    # Wooden 2x2 Mullions & Projecting 3/4 Spruce Windowsill
    cv.rect(19, 11, 20, 29, c("darkwood", 1))
    cv.vline(19, 11, 29, c("cha", 4))
    cv.hline(9, 30, 19, c("darkwood", 1))
    cv.hline(9, 30, 20, c("cha", 4))
    cv.px(19, 20, c("cha", 5))
    cv.rect(6, 31, 33, 34, c("darkwood", 0))
    cv.hline(7, 32, 31, c("cha", 6))
    cv.hline(7, 32, 32, c("cha", 5))
    cv.hline(7, 32, 33, c("soil", 2))
    for sx in (9, 10, 11, 27, 28):
        cv.px(sx, 31, c("white", 5))

    # 1F. Mounted Brass Cabin Oil Lamp (x=36..44, y=12..29)
    cv.rect(39, 19, 42, 28, c("kuro", 0))
    cv.rect(40, 20, 41, 27, c("kuro", 2))
    cv.px(40, 20, c("steel", 4))
    cv.px(40, 27, c("steel", 4))
    cv.hline(38, 42, 27, c("kuro", 1))
    cv.rect(37, 23, 43, 25, c("orange", 0))
    cv.rect(38, 22, 42, 26, c("orange", 2))
    cv.rect(38, 23, 42, 25, c("orange", 4))
    cv.hline(38, 40, 23, c("yellow", 5))
    cv.px(39, 24, c("orange", 5))
    cv.px(44, 22, c("orange", 4))
    cv.rect(39, 12, 41, 14, c("glass", 4))
    cv.rect(38, 14, 42, 21, c("glass", 3))
    cv.vline(38, 14, 21, c("glass", 6))
    cv.vline(42, 14, 21, c("glass", 4))
    cv.hline(38, 42, 21, c("orange", 3))
    cv.px(40, 15, c("orange", 4))
    cv.hline(39, 41, 16, c("orange", 5))
    cv.hline(39, 41, 17, c("yellow", 5))
    cv.hline(39, 41, 18, c("yellow", 5))
    cv.px(40, 17, c("white", 6))
    cv.px(40, 18, c("white", 6))
    cv.hline(39, 41, 19, c("orange", 4))
    cv.px(40, 20, c("red", 3))

    # 1G. Hung Pair of Bentwood & Rawhide Snowshoes (x=47..58, y=10..36)
    cv.rect(52, 10, 53, 11, c("kuro", 0))
    cv.px(52, 10, c("steel", 5))
    cv.line(52, 11, 50, 14, c("soil", 1))
    cv.line(53, 11, 55, 14, c("soil", 1))

    def _draw_snowshoe(cx: float, top_y: int, tail_y: int, shade_shift: int) -> None:
        body_mid, body_bot = top_y + 9, tail_y - 5
        for y in range(top_y, body_bot + 1):
            ny = (y - body_mid) / 9.0
            rx = 3.4 * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))
            x0, x1 = int(round(cx - rx)), int(round(cx + rx))
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (top_y, top_y + 1, body_bot):
                    col = c("cha", max(1, (5 if x <= cx else 3) - shade_shift))
                elif y in (top_y + 5, top_y + 12):
                    col = c("cha", max(1, 4 - shade_shift))
                elif top_y + 6 <= y <= top_y + 10 and abs(x - cx) <= 1.2:
                    col = c("red", 4 - shade_shift) if y == top_y + 7 else c("soil", 1)
                else:
                    col = c("yellow", max(2, 4 - shade_shift)) if ((x + y) & 1) == 0 else c("earth", max(0, 2 - shade_shift))
                cv.px(x, y, col)
            cv.px(x1 + 1, y, c("darkwood", 0))
        tx = int(round(cx))
        for ty in range(body_bot + 1, tail_y + 1):
            cv.px(tx - 1, ty, c("cha", max(2, 4 - shade_shift)))
            cv.px(tx, ty, c("cha", max(1, 2 - shade_shift)))
            cv.px(tx + 1, ty, c("darkwood", 0))

    _draw_snowshoe(50.2, 12, 34, 1)
    _draw_snowshoe(54.2, 14, 37, 0)


def build_wall_log_cabin(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_cabin_logs_header_and_plinth(cv, pal)
    _draw_frosted_window_lamp_and_snowshoes(cv, pal)
    return cv.to_image(require_opaque=True)


# ===========================================================================
# 2. sn-f18-in-cast-iron-woodstove.png (48x64, 3x4, furniture)
#    Ornate Blackened Cast-Iron Nordic Parlor Woodstove:
#    - Fireproof chiseled fjord-slate hearth slab + warm ember floor glow
#    - Tall blackened cast-iron stovepipe (y=1..22) with brass damper key
#    - 3/4 ornate scalloped cast-iron cooktop + steaming copper kettle
#    - Arched mica/glass firebox window with blazing birch coals & iron grate
#    - Curved cabriole legs + woven firewood basket packed with white birch logs
# ===========================================================================


def _draw_hearth_and_stovepipe(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 2A. Grounded 2-Step Contact Shadow & Chiseled Slate Hearth Pad (x=3..45, y=48..62)
    cv.rect(5, 60, 45, 62, c("ink", 1))
    cv.rect(6, 59, 44, 61, c("ink", 0))
    cv.px(5, 62, CLEAR)
    cv.px(45, 62, CLEAR)

    # 3/4 Slate Hearth Top Surface (x=3..43, y=48..57) & Front Beveled Curb (y=58..60)
    cv.rect(3, 48, 43, 60, c("stone", 0))
    for y in range(49, 58):
        for x in range(4, 43):
            # Flagstone joint grid + warm ember glow directly in front of stove door
            in_joint = (y == 53) or (y < 53 and x in (14, 27, 36)) or (y > 53 and x in (10, 22, 33))
            dist_glow = math.hypot((x - 21.0) * 0.85, (y - 52.5) * 1.6)
            h = dhash(x, y, 4210)
            if in_joint:
                col = c("stone", 0)
            elif dist_glow < 4.8:
                col = c("orange", 4 if dist_glow < 2.6 else 3)
            elif dist_glow < 8.0:
                col = c("cha", 5 if (h & 1) else 4)
            elif x == 4 or y == 49:
                col = c("stone", 4)
            else:
                col = c("flagstone", 3 if h > 140 else (2 if h > 55 else 1))
            cv.px(x, y, col)

    # Front vertical slate curb face (y=58..60)
    cv.hline(4, 42, 58, c("stone", 4))
    for x in range(4, 43):
        if x in (10, 22, 33):
            cv.vline(x, 58, 60, c("stone", 0))
        else:
            cv.px(x, 59, c("stone", 2 if (dhash(x, 59, 4211) & 1) else 1))
            cv.px(x, 60, c("stone", 0))

    # 2B. Tall Blackened Cast-Iron Stovepipe & Brass Damper Key (x=17..28, y=1..22)
    # Ceiling flue trim ring (x=17..26, y=1..3)
    cv.rect(17, 1, 26, 3, c("kuro", 0))
    cv.hline(18, 25, 1, c("steel", 4))
    cv.hline(18, 25, 2, c("kuro", 3))
    cv.px(19, 2, c("steel", 5))

    # Cylindrical vertical stovepipe (x=18..25, y=4..22)
    pipe_tones = [0, 2, 5, 4, 3, 2, 1, 0]
    for y in range(4, 23):
        for dx, tone in enumerate(pipe_tones):
            x = 18 + dx
            if y in (9, 16):
                # Crimped pipe joint bead
                col = c("steel", 4) if dx in (2, 3) else c("kuro", max(0, tone - 1))
            elif y in (10, 17):
                col = c("kuro", min(6, tone + 1)) if dx in (1, 2, 3) else c("kuro", tone)
            else:
                col = c("steel", 4) if (dx == 2 and (y % 3 != 0)) else c("kuro", tone)
            cv.px(x, y, col)

    # Projecting brass flue damper turn-key on right of pipe (x=26..28, y=12..13)
    cv.px(26, 12, c("kuro", 1))
    cv.px(27, 12, c("orange", 5))
    cv.px(28, 12, c("yellow", 5))
    cv.px(27, 13, c("orange", 3))
    cv.px(28, 13, c("orange", 1))


def _draw_parlor_stove_kettle_and_wood_basket(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 2C. 3/4 Cast-Iron Parlor Woodstove Body, Scalloped Cooktop & Cabriole Legs
    # Flue collar base on rear cooktop
    cv.rect(17, 20, 26, 22, c("kuro", 1))
    cv.hline(18, 25, 21, c("kuro", 4))

    # Ornate 3/4 Cast-Iron Cooktop Slab (x=7..35, y=22..30)
    cv.rect(8, 22, 34, 30, c("kuro", 0))
    cv.rect(7, 23, 35, 29, c("kuro", 0))
    for y in range(23, 29):
        for x in range(8, 35):
            if y == 23 or x == 8:
                col = c("steel", 4 if x < 24 else 3)
            elif y == 28:
                col = c("steel", 5 if x < 22 else 3)
            else:
                col = c("kuro", 3 if ((x + y) % 5 != 0) else 4)
            cv.px(x, y, col)
    cv.hline(8, 34, 29, c("kuro", 2))
    cv.hline(8, 34, 30, c("kuro", 0))

    # Left circular cast-iron stove burner eye & lid notch (cx=14.5, cy=25.5)
    for x in range(11, 19):
        for y in range(24, 28):
            dx = (x - 14.5) / 3.4
            dy = (y - 25.5) / 1.9
            r2 = dx * dx + dy * dy
            if 0.62 <= r2 <= 1.05:
                cv.px(x, y, c("kuro", 1 if dy < 0 else 5))
            elif r2 < 0.62:
                cv.px(x, y, c("kuro", 2))
    cv.px(14, 25, c("orange", 3))  # subtle ember seam glint around burner lid

    # Main Parlor Firebox Chest & Fluted Nordic Relief Columns (x=9..33, y=31..47)
    cv.rect(9, 31, 33, 47, c("kuro", 0))
    cv.rect(10, 31, 32, 46, c("kuro", 2))
    # Left & right fluted cast-iron corner pilasters with scroll relief
    for px_col, hi in ((10, 4), (11, 3), (31, 3), (32, 1)):
        for y in range(31, 47):
            tone = hi if (y % 3 != 0) else max(1, hi - 1)
            cv.px(px_col, y, c("kuro", tone))
    cv.hline(10, 32, 32, c("kuro", 4))

    # Arched Firebox Door & Blazing Mica/Glass Ember Window (x=13..29, y=33..45)
    cv.rect(13, 34, 29, 45, c("kuro", 0))
    cv.hline(15, 27, 33, c("kuro", 0))
    cv.hline(15, 27, 34, c("kuro", 4))
    # Glowing birch embers & leaping flames inside window (x=15..27, y=35..44)
    for y in range(35, 45):
        for x in range(15, 28):
            dx, wave = abs(x - 21.0), math.sin(x * 0.9) * 1.1
            if y == 35 and x in (15, 27):
                col = c("kuro", 1)
            elif y >= 42:
                col = c("yellow", 5) if dx < 2.8 else c("orange", 4 if dx < 4.5 else 3)
            elif y >= 39 + wave * 0.5:
                col = c("white", 6) if dx < 2.2 else (c("yellow", 5) if dx < 4.2 else c("orange", 4))
            elif y >= 37 + wave * 0.6:
                col = c("orange", 4 if dx < 3.8 else 2)
            else:
                col = c("red", 3 if dx < 4.0 else 1)
            cv.px(x, y, col)

    for gx in (18, 21, 24):
        cv.vline(gx, 35, 44, c("kuro", 0))
    cv.hline(15, 27, 40, c("kuro", 0))
    for px_l, py_l, rc in ((29, 38, ("yellow", 5)), (30, 38, ("orange", 5)), (30, 39, ("orange", 3)), (29, 40, ("orange", 2))):
        cv.px(px_l, py_l, c(*rc))

    # Projecting Ash-Lip Apron, Brass Draft Spinner & 4 Curved Cabriole Legs (y=47..56)
    cv.rect(8, 47, 34, 49, c("kuro", 0))
    cv.hline(9, 33, 47, c("steel", 4))
    cv.hline(9, 33, 48, c("kuro", 3))
    cv.rect(20, 48, 22, 50, c("orange", 3))
    cv.px(21, 48, c("yellow", 5))
    cv.px(21, 49, c("orange", 5))
    cv.rect(12, 50, 14, 52, c("kuro", 1))
    cv.rect(28, 50, 30, 52, c("kuro", 1))
    for ly, lx0, lx1 in ((50, 9, 12), (51, 8, 11), (52, 8, 11), (53, 8, 10), (54, 9, 11), (55, 8, 11), (56, 8, 11)):
        cv.hline(lx0, lx1, ly, c("kuro", 0))
        cv.px(lx0 + 1, ly, c("kuro", 4 if ly < 55 else 5))
    for ly, lx0, lx1 in ((50, 30, 33), (51, 31, 34), (52, 31, 34), (53, 32, 34), (54, 31, 33), (55, 31, 34), (56, 31, 34)):
        cv.hline(lx0, lx1, ly, c("kuro", 0))
        cv.px(lx0 + 1, ly, c("kuro", 3 if ly < 55 else 4))

    # 2D. Steaming Burnished Copper Kettle on Right Stove Burner (x=21..34, y=5..27)
    cv.hline(26, 31, 13, c("kuro", 0))
    cv.hline(27, 30, 13, c("steel", 4))
    cv.vline(25, 14, 18, c("kuro", 1))
    cv.vline(32, 14, 18, c("kuro", 0))

    def _kettle_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        if nx * nx + ny * ny > 0.78:
            return c("brick", 0)
        if nx < -0.15 and ny < -0.1:
            return c("yellow", 5) if (nx > -0.45 and ny > -0.45) else c("orange", 5)
        return c("brick", 5) if (nx < 0.25 and ny < 0.35) else (c("brick", 4 if nx < 0.4 else 3) if ny < 0.55 else c("brick", 2))

    cv.fill_ellipse(28.5, 22.0, 5.0, 4.3, _kettle_shader)
    cv.hline(26, 31, 18, c("orange", 4))
    cv.hline(27, 30, 17, c("orange", 5))
    cv.px(28, 16, c("yellow", 5))
    cv.px(29, 16, c("orange", 3))
    cv.line(24, 22, 22, 19, c("brick", 0))
    cv.line(24, 21, 22, 18, c("orange", 5))
    cv.px(21, 18, c("brick", 5))
    cv.px(21, 17, c("yellow", 5))

    for scx, scy, srx, sry in ((19.0, 15.0, 1.6, 1.3), (15.5, 12.0, 2.3, 1.8), (13.5, 7.5, 2.8, 2.1)):
        cv.fill_ellipse(
            scx,
            scy,
            srx,
            sry,
            lambda x, y, nx, ny: c("coolwhite", 3)
            if nx * nx + ny * ny > 0.76
            else (c("white", 6) if (nx < 0.1 and ny < 0.15) else c("white", 5 if ny < 0.35 else 4)),
        )

    # 2E. Woven Iron/Willow Firewood Basket with Split White-Birch Logs (x=34..45, y=39..57)
    # Arched iron basket carry hoop
    cv.hline(37, 42, 39, c("kuro", 0))
    cv.hline(38, 41, 39, c("steel", 3))
    cv.vline(36, 40, 44, c("kuro", 1))
    cv.vline(43, 40, 44, c("kuro", 0))

    # Stacked split white-birch logs inside basket (x=35..44, y=42..50)
    birch_logs = ((37, 44), (41, 43), (36, 47), (40, 47), (43, 46))
    for lx, ly in birch_logs:
        # White birch bark body extending back-right + warm golden split end-grain face
        cv.rect(lx, ly - 1, lx + 3, ly + 1, c("white", 5))
        cv.hline(lx, lx + 3, ly - 2, c("kuro", 1))
        cv.px(lx + 2, ly, c("kuro", 2))  # dark birch bark lenticel
        cv.px(lx + 3, ly - 1, c("white", 6))
        # Cut golden end-grain disc on front-left of log
        cv.rect(lx - 1, ly - 1, lx, ly + 1, c("cha", 6))
        cv.px(lx - 1, ly - 1, c("yellow", 4))
        cv.px(lx, ly, c("cha", 4))
        cv.px(lx - 2, ly, c("soil", 1))

    # Woven dark-spruce/wrought-iron basket cradle front (x=34..45, y=48..57)
    cv.rect(34, 48, 45, 56, c("soil", 0))
    cv.hline(34, 45, 48, c("kuro", 3))
    for y in range(49, 56):
        for x in range(35, 45):
            if x in (35, 44):
                col = c("kuro", 2 if x == 35 else 1)
            elif ((x + y) & 1) == 0:
                col = c("cha", 4 if x < 40 else 3)
            else:
                col = c("soil", 2 if x < 40 else 1)
            cv.px(x, y, col)
    cv.hline(35, 44, 56, c("kuro", 0))
    cv.px(35, 57, c("kuro", 0))
    cv.px(44, 57, c("kuro", 0))


def build_cast_iron_woodstove(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_hearth_and_stovepipe(cv, pal)
    _draw_parlor_stove_kettle_and_wood_basket(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. sn-f18-in-furrier-tailor-table.png (64x48, 4x3, furniture)
#    Northern Furrier Workbench:
#    - Heavy 3/4 honey-spruce workbench + tool drawer + lower hide-roll shelf
#    - Plush Arctic snow-wolf pelt (draping slightly over front apron!)
#    - Spotted silver harbor-seal pelt pinned with brass tacks
#    - Open steel furrier shears, bone awl, crimson/blue/green wool spools
#    - Pair of fur-cuffed reindeer-leather winter boots on right corner
# ===========================================================================


def _draw_furrier_workbench_frame(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 3A. Grounded 2-Tone Contact Shadow (x=5..60, y=41..46)
    cv.rect(6, 42, 60, 45, c("ink", 1))
    cv.rect(7, 41, 58, 44, c("ink", 0))
    cv.px(6, 45, CLEAR)
    cv.px(60, 45, CLEAR)

    # Rear legs & Lower Stretcher Shelf (x=9..54, y=31..41)
    cv.rect(11, 31, 14, 41, c("soil", 0))
    cv.rect(12, 31, 13, 40, c("soil", 2))
    cv.rect(49, 31, 52, 41, c("soil", 0))
    cv.rect(50, 31, 51, 40, c("soil", 1))

    # Slatted lower spruce shelf (x=9..54, y=35..40)
    cv.rect(9, 35, 54, 40, c("soil", 0))
    for y in range(36, 39):
        for x in range(10, 54):
            col = c("cha", 4 if y == 36 else 3) if (x % 6 != 0) else c("soil", 1)
            cv.px(x, y, col)
    cv.hline(10, 53, 39, c("soil", 1))

    # Rolled tanned hides & folded grey wool felt stored on lower shelf
    for rx in (16, 25):
        cv.rect(rx, 33, rx + 7, 37, c("soil", 0))
        cv.rect(rx + 1, rx * 0 + 34, rx + 6, 36, c("earth", 3))
        cv.hline(rx + 1, rx + 6, 34, c("cha", 6))
        cv.px(rx + 1, 35, c("cha", 4))
        cv.vline(rx + 4, 34, 36, c("red", 3))  # red leather tie cord
    # Folded glacier-grey wool felt stack on right of lower shelf (x=36..46, y=33..37)
    cv.rect(36, 33, 46, 37, c("ibushi", 0))
    cv.hline(37, 45, 34, c("ibushi", 5))
    cv.hline(37, 45, 35, c("ibushi", 3))
    cv.hline(37, 45, 36, c("ibushi", 4))

    # Front Heavy Chamfered Spruce Legs (x=6..10 & x=53..57, y=28..44)
    for lx in (6, 53):
        cv.rect(lx, 28, lx + 4, 44, c("darkwood", 0))
        cv.vline(lx + 1, 29, 43, c("cha", 5))
        cv.vline(lx + 2, 29, 43, c("cha", 4))
        cv.vline(lx + 3, 29, 43, c("soil", 2))
        cv.hline(lx + 1, lx + 3, 43, c("soil", 1))

    # Front Workbench Apron & Furrier Tool Drawer (x=5..58, y=27..33)
    cv.rect(5, 27, 58, 33, c("darkwood", 0))
    cv.rect(6, 28, 57, 32, c("soil", 2))
    cv.hline(6, 57, 28, c("cha", 4))
    # Left tool drawer (x=11..28, y=28..32) with forged iron cup pull
    cv.rect(11, 28, 28, 32, c("soil", 0))
    cv.rect(12, 29, 27, 31, c("cha", 4))
    cv.hline(12, 27, 29, c("cha", 5))
    cv.rect(18, 30, 21, 31, c("kuro", 0))
    cv.hline(19, 20, 30, c("steel", 4))
    # Wooden joinery pegs on right apron
    for px_peg in (34, 48):
        cv.px(px_peg, 30, c("cha", 6))
        cv.px(px_peg + 1, 30, c("soil", 0))

    # 3B. Broad 3/4 Oiled Honey-Spruce Tabletop (x=3..60, y=9..27, 19px deep!)
    cv.rect(3, 9, 60, 27, c("darkwood", 0))
    cv.hline(4, 59, 10, c("cha", 6))
    cv.vline(4, 10, 25, c("cha", 6))
    cv.vline(59, 10, 25, c("soil", 2))
    for y in range(11, 26):
        plank_seam = y in (15, 20)
        for x in range(5, 59):
            h = dhash(x // 4, y, 4220)
            if plank_seam:
                col = c("soil", 2 if (h & 3) else 1)
            elif y == 11 or y == 16 or y == 21:
                col = c("cha", 5 if h > 90 else 6)
            else:
                col = c("cha", 4 if h > 75 else 5) if ((x + y) % 9 != 0) else c("earth", 3)
            cv.px(x, y, col)
    # Front bevel lip with carved tailor measuring tick marks (pure ticks, zero text!)
    cv.hline(4, 59, 25, c("cha", 6))
    cv.hline(4, 59, 26, c("cha", 3))
    for tx in range(30, 45, 2):
        cv.px(tx, 25, c("soil", 1))


def _draw_pelts_tools_spools_and_boots(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 3C. Plush Arctic Snow-Wolf Pelt (x=6..29, y=8..31, tail draping over front edge!)
    # Sculpted wolf silhouette: pointed ears & snout at top-left, splayed paws, draping tail
    wolf_rows = [
        (8, 11, 13),
        (9, 10, 16),
        (10, 9, 21),
        (11, 7, 25),
        (12, 6, 27),
        (13, 7, 28),
        (14, 9, 27),
        (15, 10, 26),
        (16, 9, 27),
        (17, 8, 28),
        (18, 7, 29),
        (19, 8, 28),
        (20, 10, 27),
        (21, 11, 26),
        (22, 10, 27),
        (23, 8, 28),
        (24, 9, 26),
        (25, 12, 24),
        (26, 15, 22),
        (27, 16, 21),
        (28, 16, 21),
        (29, 17, 20),
        (30, 17, 19),
    ]
    cv.hline(11, 13, 7, c("white", 0))
    cv.hline(17, 19, 31, c("white", 0))
    for y, x0, x1 in wolf_rows:
        # Soft cool-grey fur contour + drop shadow on tabletop/apron
        cv.px(x0 - 1, y, c("white", 0))
        cv.px(x1 + 1, y, c("white", 0))
        if y >= 27:
            cv.px(x1 + 2, y, c("darkwood", 0))
        mid = 0.5 * (x0 + x1)
        for x in range(x0, x1 + 1):
            d_spine = abs(x - mid)
            h = dhash(x, y, 4221)
            if y >= 27:
                # Fluffy white-tipped wolf tail hanging down front apron
                col = c("white", 6 if y >= 29 else (5 if x <= mid else 3))
            elif d_spine < 1.8 and 12 <= y <= 23:
                # Pale silver-frost dorsal guard hairs along wolf spine
                col = c("ibushi", 5 if (h & 1) else 6)
            elif x <= x0 + 1 or y <= 10:
                col = c("white", 6)
            elif x >= x1 - 1:
                col = c("coolwhite", 3 if (h & 1) else 2)
            else:
                col = c("white", 6 if h > 110 else 5)
            cv.px(x, y, col)
    # Wolf nose tip & ear inner shadow at top-left
    cv.px(10, 9, c("kuro", 2))
    cv.px(12, 9, c("coolwhite", 2))
    cv.px(15, 9, c("coolwhite", 2))

    # 3D. Spotted Silver Harbor-Seal Pelt Pinned Flat (x=29..44, y=10..20)
    for y in range(10, 21):
        ny = (y - 15.0) / 5.3
        rx = 7.4 * math.sqrt(max(0.0, 1.0 - ny * ny * 0.78))
        x0 = max(29, int(round(36.8 - rx)))
        x1 = min(44, int(round(36.8 + rx)))
        for x in range(x0, x1 + 1):
            h = dhash(x, y, 4222)
            on_edge = (x == x0 or x == x1 or y in (10, 20))
            if on_edge:
                col = c("ibushi", 0 if x >= 37 or y == 20 else 2)
            elif h < 42:
                col = c("kuro", 1)  # dark harbor-seal ring spot
            elif h > 210 and x < 39:
                col = c("ibushi", 6)  # sleek glossy fur sheen
            else:
                col = c("ibushi", 4 if x < 38 else 3)
            cv.px(x, y, col)
    # Four tiny gleaming brass tack pins at pelt corners
    for px_t, py_t in ((31, 11), (42, 11), (31, 19), (42, 19)):
        cv.px(px_t, py_t, c("orange", 5))

    # 3E. Open Forged-Steel Furrier Shears & Bone Awl (x=25..43, y=20..25)
    # Dark wrought-iron finger bows (left)
    cv.rect(25, 21, 27, 22, c("kuro", 0))
    cv.px(26, 21, c("cha", 5))  # wood showing inside finger loop
    cv.rect(25, 23, 27, 24, c("kuro", 0))
    cv.px(26, 24, c("cha", 4))
    # Crossed open steel blades + brass pivot screw
    cv.line(28, 22, 35, 20, c("steel", 6))
    cv.line(28, 23, 35, 21, c("steel", 2))
    cv.line(28, 22, 35, 24, c("steel", 5))
    cv.line(28, 23, 34, 24, c("kuro", 1))
    cv.px(29, 22, c("orange", 5))  # brass pivot rivet

    # Carved reindeer-bone awl beside shears (x=37..43, y=21..24)
    cv.line(37, 21, 40, 22, c("yellow", 5))
    cv.line(37, 22, 40, 23, c("straw", 2))
    cv.px(36, 21, c("soil", 0))
    cv.line(41, 23, 43, 24, c("steel", 6))

    # 3F. Three Upright Spools of Nordic Wool Thread (x=46..58, y=9..15)
    spools = ((46, 10, "red"), (50, 9, "blue"), (54, 10, "green"))
    for sx, sy, yarn_ramp in spools:
        # Top & bottom turned birch flanges + wound colored yarn middle
        cv.hline(sx, sx + 2, sy, c("cha", 6))
        cv.px(sx + 1, sy, c("soil", 2))  # spindle hole
        for wy in range(sy + 1, sy + 4):
            cv.px(sx, wy, c(yarn_ramp, 4))
            cv.px(sx + 1, wy, c(yarn_ramp, 3))
            cv.px(sx + 2, wy, c(yarn_ramp, 1))
        cv.hline(sx, sx + 2, sy + 4, c("cha", 4))
        cv.hline(sx, sx + 2, sy + 5, c("soil", 0))

    # 3G. Pair of Fur-Trimmed Reindeer-Leather Winter Boots (x=45..58, y=16..25)
    for bx, by in ((45, 17), (51, 16)):
        # Plush snowy-white sheep/wolf fleece ankle cuff (3px tall)
        cv.rect(bx + 1, by, bx + 5, by + 2, c("white", 0))
        cv.hline(bx + 1, bx + 5, by, c("white", 6))
        cv.hline(bx + 1, bx + 5, by + 1, c("white", 5))
        cv.px(bx + 5, by + 1, c("coolwhite", 3))
        cv.hline(bx + 1, bx + 5, by + 2, c("cream", 4))
        # Oiled russet reindeer-leather boot shaft & moccasin toe vamp pointing left-front
        cv.rect(bx + 2, by + 3, bx + 5, by + 6, c("soil", 0))
        cv.rect(bx + 2, by + 3, bx + 4, by + 5, c("brick", 4))
        cv.px(bx + 3, by + 4, c("yellow", 5))  # rawhide cross-lacing
        cv.px(bx + 3, by + 5, c("yellow", 4))
        # Rounded toe box extending forward-left
        cv.rect(bx, by + 5, bx + 5, by + 7, c("darkwood", 0))
        cv.hline(bx, bx + 3, by + 5, c("cha", 5))
        cv.hline(bx, bx + 4, by + 6, c("brick", 3))
        cv.px(bx + 1, by + 5, c("white", 5))  # stitched cream moccasin seam
        # Thick dark leather winter sole
        cv.hline(bx, bx + 5, by + 7, c("darkwood", 0))


def build_furrier_tailor_table(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_furrier_workbench_frame(cv, pal)
    _draw_pelts_tools_spools_and_boots(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. sn-f18-in-expedition-map-table.png (64x48, 4x3, furniture)
#    Arctic Explorer's Spruce Map Table:
#    - Iron-bound dark oiled spruce table + cubbies stuffed with chart scrolls
#    - Unrolled vellum fjord sea-chart (jagged island silhouettes, snowy peaks,
#      dotted red route, 4-point star rose — 100% ZERO text/letters!)
#    - Brass mariner's compass, brass-and-leather spyglass & lit oil lantern
# ===========================================================================


def _draw_expedition_table_and_cubbies(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 4A. Grounded 2-Tone Shadow, Chamfered Legs & H-Stretcher (x=5..60, y=29..46)
    cv.rect(6, 42, 60, 45, c("ink", 1))
    cv.rect(7, 41, 58, 44, c("ink", 0))
    cv.px(6, 45, CLEAR)
    cv.px(60, 45, CLEAR)

    # Rear legs & heavy timber stretcher rail (y=32..41)
    cv.rect(12, 33, 15, 41, c("darkwood", 0))
    cv.vline(13, 34, 40, c("wood", 3))
    cv.rect(48, 33, 51, 41, c("darkwood", 0))
    cv.vline(49, 34, 40, c("wood", 2))
    cv.rect(9, 38, 54, 40, c("darkwood", 0))
    cv.hline(10, 53, 38, c("cha", 3))
    cv.hline(10, 53, 39, c("soil", 1))

    # Front chamfered dark-spruce legs with iron foot ferrules (x=6..10 & x=53..57)
    for lx in (6, 53):
        cv.rect(lx, 29, lx + 4, 44, c("darkwood", 0))
        cv.vline(lx + 1, 30, 41, c("cha", 4))
        cv.vline(lx + 2, 30, 41, c("soil", 3))
        cv.vline(lx + 3, 30, 41, c("soil", 1))
        cv.rect(lx + 1, 42, lx + 3, 43, c("kuro", 2))
        cv.px(lx + 1, 42, c("steel", 4))

    # Front Map-Scroll Cubby Apron (x=5..58, y=28..34)
    cv.rect(5, 28, 58, 34, c("darkwood", 0))
    cv.rect(6, 29, 57, 33, c("soil", 2))
    # Two recessed pigeonhole cubbies packed with rolled vellum sea-charts
    for cx0, cx1 in ((10, 29), (34, 53)):
        cv.rect(cx0, 29, cx1, 33, c("darkwood", 0))
        cv.rect(cx0 + 1, 30, cx1 - 1, 32, c("darkwood", 1))
        for sx in (cx0 + 2, cx0 + 7, cx0 + 12):
            cv.rect(sx, 30, sx + 3, 32, c("yellow", 4))
            cv.px(sx, 30, c("yellow", 5))
            cv.px(sx + 1, 31, c("soil", 1))  # hollow scroll spiral center
            cv.px(sx + 3, 31, c("red", 3))   # crimson ribbon seal

    # 4B. Broad 3/4 Iron-Bound Dark Spruce Tabletop (x=3..60, y=9..28) + Lantern Glow
    cv.rect(3, 9, 60, 28, c("darkwood", 0))
    lan_cx, lan_cy = 52.0, 18.0
    for y in range(10, 28):
        seam = y in (15, 21)
        for x in range(4, 60):
            dist = math.hypot((x - lan_cx) * 0.9, (y - lan_cy) * 1.2)
            warm = 2 if dist < 8.5 else (1 if dist < 15.0 else 0)
            h = dhash(x // 4, y, 4230)
            if y == 10 or x == 4:
                col = c("cha", min(6, 4 + warm))
            elif y == 26:
                col = c("cha", min(6, 5 + warm))
            elif y == 27:
                col = c("soil", min(4, 2 + warm))
            elif seam:
                col = c("darkwood", 1 if warm == 0 else 2)
            else:
                col = c("soil", min(5, 2 + warm + (1 if h > 130 else 0)))
            cv.px(x, y, col)

    # Four riveted wrought-iron corner L-brackets on tabletop
    for bx, by, sx, sy in ((3, 9, 1, 1), (60, 9, -1, 1), (3, 27, 1, -1), (60, 27, -1, -1)):
        for i in range(5):
            cv.px(bx + sx * i, by, c("kuro", 2))
            cv.px(bx + sx * i, by + sy, c("kuro", 3 if i in (1, 3) else 1))
        for j in range(4):
            cv.px(bx, by + sy * j, c("kuro", 2))
            cv.px(bx + sx, by + sy * j, c("kuro", 3 if j == 2 else 1))
        cv.px(bx + sx * 2, by + sy, c("steel", 5))


def _draw_fjord_chart_compass_spyglass_and_lantern(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 4C. Unrolled Fjord Sea-Chart on Tabletop (x=13..46, y=10..25 — ZERO TEXT!)
    # Subtle drop shadow on right & bottom of vellum parchment
    cv.hline(14, 47, 26, c("darkwood", 1))
    cv.vline(47, 11, 25, c("darkwood", 1))

    # Aged vellum parchment sheet with curled top-left & bottom-right rolls
    cv.rect(13, 10, 46, 25, c("yellow", 1))
    for y in range(11, 25):
        for x in range(14, 46):
            if x in (14, 45) or y in (11, 24):
                col = c("yellow", 4 if (x + y) & 1 else 3)
            else:
                # Icy blue-teal Arctic sea area inside chart border (x=15..44, y=12..23)
                col = c("glass", 5 if (y % 3 == 0 and (x + y * 2) % 6 in (0, 1)) else 4)
            cv.px(x, y, col)

    # Curled parchment roll lip along left & right edges
    cv.vline(13, 10, 24, c("yellow", 5))
    cv.vline(14, 10, 24, c("yellow", 3))
    cv.vline(46, 11, 25, c("yellow", 5))

    # Sculpted Fjord Peninsula & Jagged Arctic Island Silhouettes (pure terrain shapes!)
    # 1) Northern fjord mainland cape (top-left of chart, x=15..28, y=12..19)
    mainland_spans = [
        (12, 15, 28),
        (13, 15, 27),
        (14, 15, 24),
        (15, 15, 26),
        (16, 15, 22),
        (17, 15, 19),
        (18, 15, 17),
    ]
    for y, x0, x1 in mainland_spans:
        cv.hline(x0, x1, y, c("earth", 3))
        cv.px(x1, y, c("earth", 0))  # crisp sepia ink coastline
        if x1 + 1 <= 44:
            cv.px(x1 + 1, y, c("glass", 6))  # pale coastal shoal water ring
    # Tiny snow-capped mountain peaks on mainland (pure geometric triangles)
    for mx, my in ((18, 14), (22, 13)):
        cv.px(mx, my - 1, c("white", 6))
        cv.hline(mx - 1, mx + 1, my, c("white", 5))
        cv.px(mx + 1, my, c("earth", 1))

    # 2) Three jagged fjord archipelago islands (center & right of chart: (y, x0, x1))
    islands = (
        ((13, 32, 37), (14, 31, 38), (15, 32, 39), (16, 34, 37)),
        ((19, 26, 30), (20, 25, 31), (21, 27, 30)),
        ((18, 38, 42), (19, 37, 43), (20, 39, 42)),
    )
    for isl in islands:
        for y, x0, x1 in isl:
            for x in range(x0, x1 + 1):
                on_coast = x in (x0, x1)
                cv.px(x, y, c("earth", 0 if on_coast else 3))
            if x0 - 1 >= 15:
                cv.px(x0 - 1, y, c("glass", 6))
            if x1 + 1 <= 44:
                cv.px(x1 + 1, y, c("glass", 6))
    # Snowy volcanic/glacier peak on largest island
    cv.px(35, 13, c("white", 6))
    cv.hline(34, 36, 14, c("white", 5))

    # Dotted crimson expedition ship course snaking through the fjord channel
    for wx, wy in ((21, 22), (23, 20), (25, 18), (28, 17), (30, 16), (34, 18), (36, 21), (41, 22)):
        cv.px(wx, wy, c("red", 3))

    # Pure geometric 4-point star rose at bottom-left of chart (zero letters!)
    rcx, rcy = 18, 21
    cv.hline(rcx - 2, rcx + 2, rcy, c("orange", 3))
    cv.vline(rcx, rcy - 2, rcy + 2, c("red", 3))
    cv.px(rcx, rcy, c("yellow", 5))

    # 4D. Gleaming Brass Mariner's Compass on Left Tabletop (x=5..11, y=18..24)
    def _compass_sh(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.72:
            return c("orange", 1 if (nx > 0 or ny > 0) else 4)
        if r2 > 0.45:
            return c("yellow", 5) if (nx < 0 and ny < 0) else c("orange", 3)
        return c("white", 6)

    cv.fill_ellipse(8.0, 21.0, 3.2, 2.8, _compass_sh)
    cv.px(8, 20, c("red", 3))   # north needle tip
    cv.px(8, 22, c("blue", 3))  # south needle tip
    cv.px(8, 18, c("yellow", 5))  # brass ring loop

    # 4E. Extended Brass & Leather Spyglass Across Lower Chart Edge (x=27..44, y=23..26)
    # Dark stitched leather main barrel (x=27..34, y=23..25)
    cv.rect(27, 23, 34, 25, c("darkwood", 0))
    cv.hline(28, 33, 23, c("cha", 4))
    cv.hline(28, 33, 24, c("soil", 2))
    # Brass objective collar + glinting cyan glass lens on left end (x=26..27)
    cv.vline(27, 23, 25, c("orange", 4))
    cv.px(27, 23, c("yellow", 5))
    cv.px(26, 23, c("white", 6))
    cv.px(26, 24, c("glass", 5))
    cv.px(26, 25, c("kuro", 1))
    # Three stepped polished brass drawtubes tapering toward right eyepiece (x=35..44)
    cv.rect(35, 23, 38, 25, c("orange", 2))
    cv.hline(35, 38, 23, c("yellow", 5))
    cv.hline(35, 38, 24, c("orange", 4))
    cv.rect(39, 24, 42, 25, c("orange", 3))
    cv.hline(39, 42, 24, c("yellow", 5))
    cv.rect(43, 24, 44, 25, c("orange", 1))
    cv.px(44, 24, c("orange", 5))

    # 4F. Lit Brass Expedition Storm Lantern on Top-Right Corner (x=48..57, y=5..23)
    # Wire carry bail & brass vent cap rising above rear table rim (y=5..11)
    cv.hline(51, 54, 5, c("kuro", 2))
    cv.vline(50, 6, 9, c("kuro", 2))
    cv.vline(55, 6, 9, c("kuro", 1))
    cv.hline(51, 54, 8, c("yellow", 5))
    cv.rect(49, 9, 56, 11, c("orange", 2))
    cv.hline(49, 56, 9, c("orange", 4))
    cv.hline(50, 55, 10, c("yellow", 5))

    # Glass globe, brass guard wires & radiant warm oil flame (x=50..55, y=12..18)
    cv.rect(50, 12, 55, 18, c("glass", 3))
    cv.vline(50, 12, 18, c("glass", 6))
    cv.vline(55, 12, 18, c("orange", 2))
    # Bright flame core
    cv.hline(52, 53, 13, c("orange", 4))
    cv.rect(51, 14, 54, 17, c("orange", 5))
    cv.rect(52, 14, 53, 16, c("yellow", 5))
    cv.px(52, 15, c("white", 6))
    cv.px(53, 16, c("white", 6))
    cv.hline(52, 53, 17, c("red", 3))
    # Guard bars flanking globe
    cv.vline(49, 11, 19, c("orange", 3))
    cv.vline(56, 11, 19, c("orange", 1))

    # Wide weighted brass oil base sitting on tabletop (x=48..57, y=19..23)
    cv.rect(49, 19, 56, 20, c("orange", 4))
    cv.hline(50, 53, 19, c("yellow", 5))
    cv.rect(48, 20, 57, 22, c("orange", 2))
    cv.hline(49, 55, 21, c("orange", 5))
    cv.hline(48, 57, 22, c("orange", 0))
    cv.hline(49, 57, 23, c("darkwood", 0))


def build_expedition_map_table(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_expedition_table_and_cubbies(cv, pal)
    _draw_fjord_chart_compass_spyglass_and_lantern(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. sn-f18-in-nordic-carved-wardrobe.png (48x64, 3x4, furniture)
#    Tall Carved Dark-Spruce Double Armoire (Skap):
#    - 3/4 top deck with 3 stacked folded wool blankets (fjord-blue, crimson, cream)
#    - Overhanging stepped dark-spruce cornice + carved Nordic dentil frieze
#    - Double recessed slate-blue panels painted with crisp 8-point geometric
#      frost-rosettes (Selburose, zero text!) + lower carved diamond lozenges
#    - 4 forged wrought-iron strap hinges, brass lockplate & base linen drawer
# ===========================================================================


def _draw_wardrobe_blankets_and_carcase(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 5A. Grounded Floor Contact Shadow (x=5..44, y=58..62)
    cv.rect(6, 59, 44, 62, c("ink", 1))
    cv.rect(7, 58, 42, 61, c("ink", 0))
    cv.px(6, 62, CLEAR)
    cv.px(44, 62, CLEAR)

    # 5B. 3/4 Dark-Spruce Top Deck & Overhanging Crown Cornice (x=4..43, y=9..21)
    cv.rect(5, 9, 42, 15, c("darkwood", 0))
    for y in range(10, 15):
        for x in range(6, 42):
            if y == 10 or x == 6:
                col = c("wood", 5)
            else:
                col = c("darkwood", 4 if ((x + y) % 5 != 0) else 3)
            cv.px(x, y, col)

    # Stacked Folded Nordic Wool Blankets on Top Plane (x=10..37, y=2..14)
    # 1) Bottom blanket: deep fjord-blue woven wool with cream zigzag trim (x=10..37, y=9..14)
    cv.rect(10, 9, 37, 14, c("navy", 0))
    cv.rect(11, 10, 36, 13, c("navy", 3))
    cv.hline(11, 36, 10, c("blue", 4))
    for x in range(12, 36):
        if (x % 2) == 0:
            cv.px(x, 11, c("cream", 5))
        else:
            cv.px(x, 12, c("blue", 5))
    cv.hline(11, 36, 13, c("navy", 2))
    # Rounded folded U-turn end on left (x=10..12)
    cv.vline(11, 10, 13, c("blue", 5))

    # 2) Middle blanket: Nordic madder-crimson wool with snow-white stripe (x=11..35, y=5..9)
    cv.rect(11, 5, 35, 9, c("red", 0))
    cv.hline(12, 34, 6, c("red", 4))
    cv.hline(12, 34, 7, c("white", 5))
    for x in range(13, 34, 3):
        cv.px(x, 7, c("red", 3))
    cv.hline(12, 34, 8, c("red", 2))
    cv.vline(34, 6, 8, c("red", 3))

    # 3) Top blanket: plump natural sheep's-cream fleece throw (x=13..32, y=1..5)
    cv.rect(13, 1, 32, 5, c("cream", 0))
    cv.hline(14, 31, 2, c("white", 6))
    cv.hline(14, 31, 3, c("cream", 6))
    for x in range(14, 32):
        cv.px(x, 4, c("cream", 4 if (x & 1) else 3))

    # Stepped Overhanging Crown Cornice & Carved Sawtooth Frieze (x=4..43, y=15..21)
    cv.rect(4, 15, 43, 18, c("darkwood", 0))
    cv.hline(5, 42, 15, c("cha", 5))
    cv.hline(5, 42, 16, c("wood", 4))
    cv.hline(5, 42, 17, c("darkwood", 2))
    # Recessed carved Nordic dentil/sawtooth frieze (x=5..42, y=18..21)
    cv.rect(5, 18, 42, 21, c("darkwood", 0))
    for x in range(6, 42):
        tooth = (x % 3) == 0
        cv.px(x, 19, c("cha", 5) if tooth else c("darkwood", 2))
        cv.px(x, 20, c("cha", 3) if tooth else c("darkwood", 1))
    cv.hline(6, 41, 21, c("wood", 3))

    # 5C. Main Dark-Spruce Double Door Carcase, Stiles & Base Linen Drawer (x=6..41, y=22..61)
    cv.rect(6, 22, 41, 53, c("darkwood", 0))
    # Outer fluted dark-spruce corner stiles (x=7..8 & x=39..40) and center astragal (x=23..24)
    for y in range(22, 54):
        cv.px(7, y, c("wood", 4 if y % 4 else 3))
        cv.px(8, y, c("darkwood", 3))
        cv.px(23, y, c("wood", 3))
        cv.px(24, y, c("darkwood", 1))
        cv.px(39, y, c("darkwood", 3))
        cv.px(40, y, c("darkwood", 2))

    # Base Waist Molding, Wide Linen Drawer & Scalloped Bracket Feet (x=5..42, y=54..61)
    cv.rect(5, 54, 42, 58, c("darkwood", 0))
    cv.hline(6, 41, 54, c("cha", 4))
    cv.rect(8, 55, 39, 57, c("darkwood", 3))
    cv.hline(8, 39, 55, c("wood", 4))
    # Twin forged iron drawer pulls
    for px_pull in (14, 31):
        cv.rect(px_pull, 56, px_pull + 2, 57, c("kuro", 0))
        cv.hline(px_pull, px_pull + 2, 56, c("steel", 4))

    # Scalloped Nordic apron & sturdy corner bracket feet (y=58..61)
    cv.rect(5, 58, 10, 61, c("darkwood", 0))
    cv.rect(6, 58, 9, 60, c("darkwood", 3))
    cv.rect(37, 58, 42, 61, c("darkwood", 0))
    cv.rect(38, 58, 41, 60, c("darkwood", 2))
    cv.hline(11, 36, 58, c("darkwood", 2))
    cv.hline(11, 19, 59, c("darkwood", 0))
    cv.hline(28, 36, 59, c("darkwood", 0))


def _draw_wardrobe_rosettes_and_ironwork(cv: PixelCanvas, pal: PaletteBank) -> None:
    c = pal.c

    # 5D. Left & Right Recessed Painted Folk-Art Panels (x=9..22 & x=25..38)
    door_xs = ((9, 22, 15, 16), (25, 38, 31, 32))
    for x0, x1, cx_l, cx_r in door_xs:
        # Door wood rails (top, mid, bottom)
        for ry in (22, 23, 41, 42, 52, 53):
            cv.hline(x0, x1, ry, c("darkwood", 3 if ry in (22, 41, 52) else 2))

        # --- Upper Tall Painted Rosette Panel (y=24..40) ---
        cv.rect(x0, 24, x1, 40, c("cha", 2))
        cv.hline(x0, x1, 24, c("darkwood", 1))
        cv.vline(x0, 24, 40, c("darkwood", 1))
        cv.hline(x0 + 1, x1, 40, c("cha", 4))
        cv.vline(x1, 25, 40, c("cha", 4))
        # Deep Nordic slate-indigo painted field (x0+1..x1-1, y=25..39)
        for y in range(25, 40):
            for x in range(x0 + 1, x1):
                cv.px(x, y, c("tile", 1 if ((x + y) % 4 == 0) else 2))

        # Crisp symmetrical 8-point Nordic Selburose Frost-Rosette (centered at y=32)
        cy = 32
        # Cardinal ice-blue tips & diagonal snow-white petals
        for dy in range(-5, 6):
            for dx_half in range(0, 6):
                xl = cx_l - dx_half
                xr = cx_r + dx_half
                adx, ady = dx_half, abs(dy)
                col: RGBA | None = None
                if adx == 0 and ady == 0:
                    col = c("orange", 5)  # warm amber-gold heart jewel
                elif adx + ady == 1:
                    col = c("red", 4)
                elif adx == ady and 1 <= adx <= 3:
                    col = c("white", 6)  # 4 diagonal Selburose snowflake arms
                elif (adx == 0 and 2 <= ady <= 5) or (ady == 0 and 2 <= adx <= 4):
                    col = c("glass", 6 if (adx + ady) <= 3 else 5)  # 4 cardinal frost spikes
                elif (adx == 1 and ady in (2, 3)) or (ady == 1 and adx in (2, 3)):
                    col = c("white", 5)  # full 8-petal star body
                if col is not None:
                    cv.px(xl, cy + dy, col)
                    cv.px(xr, cy + dy, col)

        # Tiny folk-art crimson & sage corner buds in upper & lower panel corners
        for by_c in (26, 38):
            cv.px(x0 + 2, by_c, c("red", 4))
            cv.px(x0 + 3, by_c, c("midori", 5))
            cv.px(x1 - 2, by_c, c("red", 4))
            cv.px(x1 - 3, by_c, c("midori", 5))

        # --- Lower Carved Diamond Lozenge Panel (y=43..51) ---
        cv.rect(x0, 43, x1, 51, c("cha", 2))
        cv.hline(x0, x1, 43, c("darkwood", 1))
        cv.rect(x0 + 1, 44, x1 - 1, 50, c("tile", 1))
        lcy = 47
        for dy in range(-2, 3):
            span = 3 - abs(dy)
            cv.hline(cx_l - span, cx_r + span, lcy + dy, c("cha", 5 if dy <= 0 else 3))
        cv.hline(cx_l, cx_r, lcy, c("white", 5))

    # 5E. Four Forged Wrought-Iron Strap Hinges & Central Brass Lock Escutcheons
    for hy in (26, 48):
        # Left strap hinge with trefoil tip (x=7..14)
        cv.hline(7, 13, hy, c("kuro", 1))
        cv.hline(7, 12, hy + 1, c("kuro", 0))
        cv.px(8, hy, c("steel", 5))
        cv.px(11, hy, c("steel", 4))
        cv.px(13, hy - 1, c("kuro", 2))
        cv.px(14, hy, c("kuro", 2))
        cv.px(13, hy + 1, c("kuro", 1))
        # Right strap hinge with trefoil tip (x=33..40)
        cv.hline(34, 40, hy, c("kuro", 1))
        cv.hline(35, 40, hy + 1, c("kuro", 0))
        cv.px(39, hy, c("steel", 4))
        cv.px(36, hy, c("steel", 4))
        cv.px(34, hy - 1, c("kuro", 2))
        cv.px(33, hy, c("kuro", 2))
        cv.px(34, hy + 1, c("kuro", 1))

    # Central polished brass lock escutcheons & ring pulls (x=20..27, y=35..39)
    for bx in (21, 25):
        cv.rect(bx, 35, bx + 1, 39, c("orange", 2))
        cv.px(bx, 35, c("yellow", 5))
        cv.px(bx, 36, c("orange", 5))
        cv.px(bx + 1, 37, c("darkwood", 0))  # keyhole slot
        cv.px(bx, 38, c("yellow", 5))


def build_nordic_carved_wardrobe(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_wardrobe_blankets_and_carcase(cv, pal)
    _draw_wardrobe_rosettes_and_ironwork(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. sn-f18-in-antler-iron-chandelier.png (48x48, 3x3, furniture, hang: true)
#    Hanging Reindeer-Antler & Wrought-Iron Ring Chandelier:
#    - Suspended ceiling fixture (hang: true, zero floor shadow!)
#    - Forged iron ceiling rose + 3 taut 3/4 linked suspension chains
#    - 3/4 foreshortened riveted wrought-iron ring hoop + central iron finial
#    - Interlocking crown of palmate reindeer antlers lashed with rawhide
#    - 6 lit warm tallow candles in scalloped iron drip saucers
# ===========================================================================


def _draw_tallow_candle(cv: PixelCanvas, pal: PaletteBank, cx: int, cup_y: int, *, foreground: bool) -> None:
    """Draw one scalloped iron bobeche saucer, creamy tallow wax pillar & bright flame."""
    c = pal.c
    h_wax = 6 if foreground else 5

    # Scalloped wrought-iron drip saucer (bobeche)
    cv.hline(cx - 3, cx + 3, cup_y, c("kuro", 3))
    cv.hline(cx - 2, cx + 2, cup_y + 1, c("kuro", 0))
    cv.px(cx - 2, cup_y, c("steel", 4))
    cv.px(cx + 2, cup_y, c("orange", 3))  # warm candle glint on iron saucer

    # Creamy tallow candle body + tiny melted wax drip
    wax_top = cup_y - h_wax
    for y in range(wax_top, cup_y):
        cv.px(cx - 2, y, c("wood", 0))
        cv.px(cx - 1, y, c("cream", 6 if y <= wax_top + 1 else 5))
        cv.px(cx, y, c("yellow", 4 if (y & 1) else 5))
        cv.px(cx + 1, y, c("cream", 3))
        cv.px(cx + 2, y, c("wood", 0))
    # Tiny wax drip bead on left side
    cv.px(cx - 1, wax_top + 2, c("white", 6))
    # Singed wick pixel
    cv.px(cx, wax_top - 1, c("kuro", 0))

    # Crisp pixel-art teardrop tallow flame (binary alpha 255!)
    fy = wax_top - 1
    cv.px(cx, fy - 4, c("orange", 3))
    cv.hline(cx - 1, cx + 1, fy - 3, c("orange", 4))
    cv.px(cx, fy - 3, c("orange", 5))
    cv.hline(cx - 1, cx + 1, fy - 2, c("orange", 5))
    cv.px(cx, fy - 2, c("yellow", 5))
    cv.hline(cx - 1, cx + 1, fy - 1, c("yellow", 5))
    cv.px(cx, fy - 1, c("white", 6))
    cv.px(cx - 1, fy, c("orange", 4))
    cv.px(cx, fy, c("white", 6))
    cv.px(cx + 1, fy, c("red", 3))


def _draw_antler_branch(
    cv: PixelCanvas,
    pal: PaletteBank,
    pts: list[tuple[int, int]],
    *,
    thick: bool = True,
    bright: bool = True,
) -> None:
    """Draw a curved organic reindeer antler beam or tine with bone contour."""
    c = pal.c
    top_col = c("yellow", 5) if bright else c("straw", 4)
    mid_col = c("straw", 3 if bright else 2)
    con_col = c("wood", 0)

    # Pass 1: dark bone contour
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, con_col)
            if thick:
                cv.line(x0 + ox, y0 + 1 + oy, x1 + ox, y1 + 1 + oy, con_col)
    # Pass 2: sunlit ivory-bone ridge & warm antler underside
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if thick:
            cv.line(x0, y0 + 1, x1, y1 + 1, mid_col)
        cv.line(x0, y0, x1, y1, top_col)
    # Bright polished ivory tip at distal tine end
    tx, ty = pts[-1]
    cv.px(tx, ty, c("white", 5) if bright else c("yellow", 4))


def build_antler_iron_chandelier(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    c = pal.c
    rcx, rcy, rx, ry = 23.5, 28.0, 15.5, 7.5

    # 6A. Ceiling Forged Iron Rose, Swivel Hook & 3 Linked Suspension Chains (y=0..25)
    cv.rect(19, 0, 28, 2, c("kuro", 0))
    cv.hline(20, 27, 0, c("steel", 4))
    cv.hline(20, 27, 1, c("kuro", 3))
    cv.px(21, 1, c("steel", 5))
    cv.px(26, 1, c("steel", 4))
    cv.rect(22, 3, 25, 6, c("kuro", 0))
    cv.vline(23, 3, 6, c("steel", 4))
    # Central iron chain distributor hub (x=21..26, y=7..10)
    cv.rect(21, 7, 26, 10, c("kuro", 0))
    cv.hline(22, 25, 8, c("orange", 4))  # brass distributor collar
    cv.px(22, 8, c("yellow", 5))
    cv.hline(22, 25, 9, c("kuro", 3))

    # Rear suspension chain down to back of hoop (23..24, y=11..20)
    for y in range(11, 21):
        cv.px(23, y, c("kuro", 3 if (y & 1) else 1))
        cv.px(24, y, c("kuro", 0 if (y & 1) else 2))

    # Left & Right diagonal wrought-iron chains out to side hoop mounts
    for step in range(16):
        t = step / 15.0
        lx = int(round(22.0 - t * 13.0))
        rx_p = int(round(25.0 + t * 13.0))
        cy = int(round(10.0 + t * 15.0))
        link_hi = (step % 2) == 0
        cv.px(lx, cy, c("steel", 4) if link_hi else c("kuro", 2))
        cv.px(lx + 1, cy, c("kuro", 0))
        cv.px(rx_p, cy, c("steel", 3) if link_hi else c("kuro", 2))
        cv.px(rx_p - 1, cy, c("kuro", 0))

    # 6B. Back Half of 3/4 Wrought-Iron Ring, Rear Antlers & 2 Back Candles
    for deg in range(180, 361, 2):
        rad = math.radians(deg)
        hx = int(round(rcx + rx * math.cos(rad)))
        hy = int(round(rcy + ry * math.sin(rad)))
        cv.px(hx, hy - 1, c("kuro", 0))
        cv.px(hx, hy, c("kuro", 3 if (deg % 20 != 0) else 5))
        cv.px(hx, hy + 1, c("kuro", 1))
        cv.px(hx, hy + 2, c("kuro", 0))

    # Rear curving reindeer antler tines behind the back candles
    _draw_antler_branch(cv, pal, [(20, 20), (17, 18), (12, 16), (9, 14)], thick=False, bright=False)
    _draw_antler_branch(cv, pal, [(27, 20), (30, 18), (35, 16), (38, 14)], thick=False, bright=False)
    _draw_antler_branch(cv, pal, [(23, 20), (21, 16), (19, 13)], thick=False, bright=False)
    _draw_antler_branch(cv, pal, [(24, 20), (26, 16), (28, 13)], thick=False, bright=False)

    # 2 Back-row tallow candles on rear arc
    _draw_tallow_candle(cv, pal, 15, 21, foreground=False)
    _draw_tallow_candle(cv, pal, 32, 21, foreground=False)

    # 6C. Interior Wrought-Iron Cross-Spokes & Central Hanging Pinecone Finial
    cv.line(9, 28, 38, 28, c("kuro", 1))
    cv.line(16, 22, 31, 34, c("kuro", 1))
    cv.line(31, 22, 16, 34, c("kuro", 1))
    # Central iron hub & forged pinecone drop finial (x=22..25, y=26..34)
    cv.rect(22, 26, 25, 31, c("kuro", 0))
    cv.rect(23, 27, 24, 30, c("orange", 3))
    cv.px(23, 27, c("yellow", 5))
    cv.hline(23, 24, 32, c("kuro", 2))
    cv.hline(23, 24, 33, c("kuro", 0))

    # 6D. Sweeping Outer & Foreground Reindeer Antler Crown (x=2..45, y=22..45)
    # Left sweeping palmate reindeer antler beam + 3 upward/outward tines
    _draw_antler_branch(cv, pal, [(13, 33), (8, 31), (4, 28), (2, 24)], thick=True, bright=True)
    _draw_antler_branch(cv, pal, [(6, 29), (3, 32), (2, 35)], thick=False, bright=True)
    _draw_antler_branch(cv, pal, [(10, 32), (8, 36), (6, 40)], thick=False, bright=True)

    # Right sweeping palmate reindeer antler beam + 3 upward/outward tines
    _draw_antler_branch(cv, pal, [(34, 33), (39, 31), (43, 28), (45, 24)], thick=True, bright=True)
    _draw_antler_branch(cv, pal, [(41, 29), (44, 32), (45, 35)], thick=False, bright=False)
    _draw_antler_branch(cv, pal, [(37, 32), (39, 36), (41, 40)], thick=False, bright=False)

    # Front Half of 3/4 Riveted Wrought-Iron Ring Hoop (deg 0..180)
    for deg in range(0, 181, 2):
        rad = math.radians(deg)
        hx = int(round(rcx + rx * math.cos(rad)))
        hy = int(round(rcy + ry * math.sin(rad)))
        is_rivet = (deg % 24 == 0)
        cv.px(hx, hy - 1, c("kuro", 0))
        cv.px(hx, hy, c("steel", 5) if is_rivet else c("orange", 3 if deg in (40, 140) else 2) if deg % 18 == 0 else c("kuro", 4))
        cv.px(hx, hy + 1, c("kuro", 2))
        cv.px(hx, hy + 2, c("kuro", 0))

    # Interlocking front reindeer antler brow-beams & lashed rawhide bindings (y=34..45)
    _draw_antler_branch(cv, pal, [(13, 35), (18, 38), (23, 39), (27, 42), (30, 45)], thick=True, bright=True)
    _draw_antler_branch(cv, pal, [(34, 35), (29, 38), (24, 39), (20, 42), (17, 45)], thick=True, bright=True)
    _draw_antler_branch(cv, pal, [(18, 38), (14, 41), (12, 44)], thick=False, bright=True)
    _draw_antler_branch(cv, pal, [(29, 38), (33, 41), (35, 44)], thick=False, bright=False)

    # Rawhide & wrought-iron lashing collars tying antlers to the iron ring
    for lx in (11, 19, 28, 36):
        ly = 34 if lx in (11, 36) else 36
        cv.rect(lx, ly - 1, lx + 1, ly + 2, c("cha", 3))
        cv.px(lx, ly, c("cha", 5))
        cv.px(lx + 1, ly + 1, c("soil", 0))

    # 6E. 2 Wide Side Candles & 2 Prominent Foreground Tallow Candles (= 6 total!)
    _draw_tallow_candle(cv, pal, 7, 28, foreground=False)
    _draw_tallow_candle(cv, pal, 40, 28, foreground=False)
    _draw_tallow_candle(cv, pal, 15, 35, foreground=True)
    _draw_tallow_candle(cv, pal, 32, 35, foreground=True)

    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("sn-f18-in-wall-log-cabin.png", (64, 48), build_wall_log_cabin),
    ("sn-f18-in-cast-iron-woodstove.png", (48, 64), build_cast_iron_woodstove),
    ("sn-f18-in-furrier-tailor-table.png", (64, 48), build_furrier_tailor_table),
    ("sn-f18-in-expedition-map-table.png", (64, 48), build_expedition_map_table),
    ("sn-f18-in-nordic-carved-wardrobe.png", (48, 64), build_nordic_carved_wardrobe),
    ("sn-f18-in-antler-iron-chandelier.png", (48, 48), build_antler_iron_chandelier),
]


def _verify_wall_seamless_and_opaque(img: Image.Image) -> None:
    """Assert 100% opacity and crisp mod-64 horizontal wrap continuity on the cabin wall."""
    w, h = img.size
    px = img.load()
    assert px is not None
    for y in range(h):
        for x in range(w):
            if px[x, y][3] != 255:
                raise AssertionError(f"Wall not 100% opaque at ({x}, {y})")
        # Ensure left-edge x=0 and right-edge x=63 belong to the continuous saddle-notch post
        r0, g0, b0, _ = px[0, y]
        r1, g1, b1, _ = px[w - 1, y]
        if abs(r0 - r1) + abs(g0 - g1) + abs(b0 - b1) > 180:
            raise AssertionError(f"Harsh mod-64 seam jump at y={y}: {px[w - 1, y]} -> {px[0, y]}")


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f42_snow_interiors_c_") as tmp:
        stage_dir = Path(tmp)
        failed = 0
        staged_files: list[Path] = []

        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            if filename == "sn-f18-in-wall-log-cabin.png":
                _verify_wall_seamless_and_opaque(img)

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
            print(f"F42 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F42 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F42 Snow-North Indoor Cabin, Furrier & Guild Furniture C (6 PNGs)"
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
        help="Locked JSON palette path (snow-north.json)",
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
