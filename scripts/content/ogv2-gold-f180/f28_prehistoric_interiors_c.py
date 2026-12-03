#!/usr/bin/env python3
"""F28 — Authentic object-gen-v2 Gold Standard Prehistoric Indoor Furniture C.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `prehistoric`
(Indoor Pottery, Weaving & Cave Dwelling Furniture C):
  1. pr-f18-in-hide-backstrap-loom.png   (3x3 = 48x48px, type: "furniture")
     Vertical Driftwood & Antler-Weight Weaving Loom strung with ochre/cream
     plant-fiber cloth & bone shuttle.
  2. pr-f18-in-pottery-shaping-bench.png (4x3 = 64x48px, type: "furniture")
     Clay-Worker's Stone Turntable Table with wet red-clay amphora, coil rolls,
     shell scrapers & pigment pots.
  3. pr-f18-in-skull-chandelier-rack.png (3x3 = 48x48px, type: "furniture", hang: true)
     Hanging Ring of Lashed Elk-Antlers & Glowing Tallow-Cup Skull Lamps
     suspended by braided sinew.
  4. pr-f18-in-bone-cradle-crib.png      (3x2 = 48x32px, type: "furniture")
     Woven Reed & Curved Rib-Bone Rocking Cradle lined with soft white
     rabbit/sheep fleece & shell rattle.
  5. pr-f18-in-trophy-shield-mount.png   (3x2 = 48x32px, type: "furniture", hang: true)
     Wall-Mounted Giant Triceratops Frill-Bone Shield & Crossed Obsidian Axes
     trophy plaque.
  6. pr-f18-in-amber-treasure-coffer.png (3x2 = 48x32px, type: "furniture")
     Ironwood & Mammoth-Ivory Banded Clan Hoard Chest overflowing with golden
     amber, pearls & shark-tooth necklaces.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/prehistoric.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric tribal motifs only).
  - Material-colored [0] ramp contours (`wood[0]`, `darkwood[0]`, `stone[0]`,
    `kuro[0]`, `cream[0]`, `cha[0]`, `aka[0]`, `straw[0]`).
  - Crisp 3/4 top-down perspective (25-45% visible top planes on floor pieces,
    grounded 2-tone shadows on floor furniture, realistic suspension/wall depth
    on `hang: true` pieces).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "prehistoric" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank, Deterministic Hash & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/stone/bone grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around prehistoric.json returning exact opaque RGBA colors."""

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

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 geometry helpers."""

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

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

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

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        """Crisp integer Bresenham line."""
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
        color_fn: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            ny = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                if nx * nx + ny * ny <= 1.0:
                    c = color_fn(x, y, nx, ny)
                    if c is not None:
                        self.px(x, y, c, only_empty=only_empty)

    def fill_poly(
        self,
        pts: list[tuple[float, float]],
        color_fn: Callable[[int, int], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    c = color_fn(x, y)
                    if c is not None:
                        self.px(x, y, c, only_empty=only_empty)

    def ground_shadow(self, cx: float, cy: float, rx: float, ry: float, pal: PaletteBank) -> None:
        """2-tone grounded cave-floor contact shadow (soft asphalt outer + deep core)."""
        outer = pal.c("asphalt", 1)
        inner = pal.c("asphalt", 0)

        def _sh(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            d2 = nx * nx + ny * ny
            return inner if d2 < 0.52 else outer

        self.fill_ellipse(cx, cy, rx, ry, _sh, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. pr-f18-in-hide-backstrap-loom.png (3x3 = 48x48px, type: "furniture")
#    Vertical Driftwood & Antler-Weight Weaving Loom strung with ochre/cream
#    plant-fiber cloth & bone shuttle.
# ===========================================================================


def _draw_loom_skids_and_uprights(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Grounded 3/4 driftwood skid runners, back stretcher, and forked A-frame posts."""
    cv.ground_shadow(23.5, 42.5, 19.5, 3.8, pal)
    cv.ground_shadow(39.0, 42.0, 6.2, 3.2, pal)

    # Rear horizontal driftwood stabilizer pole (3/4 back depth y=34..37)
    for y in range(34, 38):
        for x in range(8, 38):
            c = (
                pal.c("wood", 0)
                if y in (34, 37)
                else pal.c("wood", (5 if (dhash(x, y, 11) & 3) == 0 else 4) if y == 35 else 2)
            )
            cv.px(x, y, c)

    # Left & right 3/4 driftwood base skids extending forward (back y=33 -> front y=43)
    for side, sx_back, sx_front in ((-1, 9, 5), (1, 35, 33)):
        pts = [(sx_back - 2, 33), (sx_back + 3, 33), (sx_front + 4, 43), (sx_front - 2, 43)]

        def _skid_col(x: int, y: int, sb=sx_back, sf=sx_front, sd=side) -> RGBA:
            xc = sb + ((y - 33) / 10.0) * (sf - sb) + 0.8
            dx = x - xc
            if y in (33, 43) or abs(dx) > 2.4:
                return pal.c("wood", 0)
            if dx < -0.6:
                return pal.c("wood", 5 if (dhash(x, y, 17) % 3 == 0) else 4)
            return pal.c("cedar", 4 if y < 39 else 3) if dx < 1.0 else pal.c("wood", 2 if sd < 0 else 1)

        cv.fill_poly(pts, _skid_col)
        fx = sx_front + 1
        for dy in range(-1, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and dy in (-1, 2):
                    continue
                if abs(dx) == 2 or dy in (-1, 2):
                    cv.px(fx + dx, 42 + dy, pal.c("wood", 0))
                else:
                    cv.px(fx + dx, 42 + dy, pal.c("cedar", 3 if (dx == 0 and dy == 0) else (5 if dx <= 0 else 4)))

    # Gnarled vertical driftwood uprights with forked Y-cradle tops & sinew base wraps
    for is_right, x_bot, x_top in ((False, 8, 9), (True, 35, 34)):
        for y in range(4, 41):
            cx = x_bot + ((40 - y) / 36.0) * (x_top - x_bot) + 0.35 * math.sin(y * 0.28)
            x0, x1 = int(round(cx - 2.0)), int(round(cx + 2.0))
            for x in range(x0, x1 + 1):
                if x in (x0, x1):
                    cv.px(x, y, pal.c("wood", 0))
                elif x == x0 + 1:
                    cv.px(x, y, pal.c("cedar", 5 if dhash(x, y, 23) > 170 else 4))
                elif x == x0 + 2:
                    cv.px(x, y, pal.c("wood", 4 if dhash(x, y, 29) > 120 else 3))
                else:
                    cv.px(x, y, pal.c("wood", 2 if not is_right else 1))
        tx = int(round(x_top))
        for dy, lx, rx in ((0, -3, 3), (1, -3, 3), (2, -2, 2), (3, -2, 2)):
            yy = 2 + dy
            cv.px(tx + lx, yy, pal.c("wood", 0))
            cv.px(tx + lx + 1, yy, pal.c("cedar", 5 if dy < 2 else 4))
            cv.px(tx + rx - 1, yy, pal.c("wood", 3 if dy < 2 else 2))
            cv.px(tx + rx, yy, pal.c("wood", 0))
        bx = int(round(x_bot))
        for yy in range(36, 40):
            cv.hline(bx - 2, bx + 2, yy, pal.c("cha", 1 if yy == 39 else 4))
            cv.px(bx - 1 + ((yy - 36) & 1), yy, pal.c("cha", 6))
            cv.px(bx - 2, yy, pal.c("cha", 0))
            cv.px(bx + 2, yy, pal.c("cha", 0))


def _draw_loom_cloth_warp_and_weights(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Top roller beam, geometric ochre/cream textile, warp threads, bone shuttle & antler weights."""
    for y in range(5, 10):
        for x in range(3, 42):
            if x in (3, 41) or y in (5, 9):
                cv.px(x, y, pal.c("wood", 0))
            elif y == 6:
                cv.px(x, y, pal.c("cedar", 6 if (x % 5 == 0) else 5))
            elif y == 7:
                cv.px(x, y, pal.c("wood", 4 if (dhash(x, y, 41) & 1) else 5))
            else:
                cv.px(x, y, pal.c("wood", 2))

    # Criss-cross rawhide sinew lashings binding top roller to forked uprights
    for lx in (9, 34):
        for dy in range(5, 10):
            for dx in range(-2, 3):
                c = pal.c("cha", 0) if abs(dx) == 2 else pal.c("cha", (6 if dx <= 0 else 5) if (dx + dy) % 2 == 0 else 3)
                cv.px(lx + dx, dy, c)

    # Rolled cloth wrap wound around central span of top beam (x=12..31, y=5..9)
    for y in range(5, 10):
        for x in range(12, 32):
            if y in (5, 9):
                cv.px(x, y, pal.c("straw", 0 if y == 5 else 1))
            elif y == 6:
                cv.px(x, y, pal.c("cream", 6 if (x % 3 != 0) else 5))
            elif y == 7:
                cv.px(x, y, pal.c("aka", 5) if (x % 4 in (1, 2)) else pal.c("cream", 4))
            else:
                cv.px(x, y, pal.c("straw", 3))

    # Upper woven ochre & cream plant-fiber cloth panel (x=12..31, y=9..24)
    for y in range(9, 25):
        for x in range(12, 32):
            if x in (12, 31):
                cv.px(x, y, pal.c("straw", 1 if x == 31 else 2))
                continue
            shade = -1 if x > 27 else (1 if x < 17 and y < 16 else 0)
            if y in (10, 11):
                c = pal.c("aka", max(2, min(6, 5 + shade - (y - 10))))
            elif 12 <= y <= 16:
                zig = abs(((x - 13) % 6) - 3)
                ry = y - 12
                if ry in (zig, 4 - zig):
                    c = pal.c("aka", max(2, min(6, 4 + shade)))
                elif ry == 2 and zig == 1:
                    c = pal.c("orange", max(3, min(5, 4 + shade)))
                else:
                    c = pal.c("cream", max(3, min(6, (5 if ((x + y) & 1) else 4) + shade)))
            elif y in (17, 18):
                c = pal.c("yellow", max(2, min(5, 4 + shade))) if ((x + y) % 2 == 0) else pal.c("orange", 3)
            elif 19 <= y <= 22:
                c = pal.c("straw", max(2, min(5, (5 if ((x + y) & 1) else 4) + shade)))
            else:
                c = pal.c("aka", max(2, min(6, 4 + shade))) if ((x - 12 + y) % 4 < 2) else pal.c("cream", 5)
            cv.px(x, y, c)

    # Horizontal wooden heddle / shed rod lashed across warp (x=6..37, y=20..21)
    cv.hline(7, 36, 20, pal.c("cedar", 5))
    cv.hline(7, 36, 21, pal.c("wood", 1))
    for ex in (6, 37):
        cv.vline(ex, 20, 21, pal.c("wood", 0))
    for x in range(13, 31, 2):
        cv.px(x, 20, pal.c("cream", 6))
        cv.px(x, 21, pal.c("cha", 4))

    # Lower taut vertical plant-fiber warp threads (x=13..30, y=25..36)
    for x in range(13, 31):
        if (x - 13) % 2 == 0:
            for y in range(25, 37):
                cv.px(x, y, pal.c("straw", 5 if (y < 31 and x < 24) else (4 if y < 34 else 3)))
        else:
            for y in range(26, 36, 2):
                cv.px(x, y, pal.c("straw", 2))

    # Crisp boat-shaped carved BONE SHUTTLE with wound red-ochre yarn bobbin (x=15..29, y=24..28)
    cv.line(12, 25, 16, 26, pal.c("aka", 5))
    for dx in range(15):
        sx = 15 + dx
        sy = 26
        if dx in (0, 14):
            cv.px(sx, sy, pal.c("cream", 6))
            cv.px(sx, sy - 1, pal.c("wood", 0))
            cv.px(sx, sy + 1, pal.c("wood", 0))
        elif 4 <= dx <= 10:
            cv.px(sx, sy - 2, pal.c("wood", 0))
            cv.px(sx, sy - 1, pal.c("cream", 6))
            cv.px(sx, sy, pal.c("aka", 6 if dx < 8 else 4))
            cv.px(sx, sy + 1, pal.c("cream", 4))
            cv.px(sx, sy + 2, pal.c("wood", 0))
        else:
            cv.px(sx, sy - 1, pal.c("wood", 0))
            cv.px(sx, sy, pal.c("cream", 6 if dx < 5 else 5))
            cv.px(sx, sy + 1, pal.c("wood", 0))

    # Row of 5 dangling antler-tine & pierced-stone loom weights at bottom of warp (y=36..43)
    for idx, wx in enumerate((14, 18, 22, 26, 30)):
        cv.px(wx, 36, pal.c("cha", 5))
        cv.px(wx, 37, pal.c("cha", 2))
        if idx % 2 == 0:
            for wy in range(38, 43):
                sh = 1 if wy >= 41 else 0
                cv.px(wx + sh - 1, wy, pal.c("cream", 0))
                cv.px(wx + sh, wy, pal.c("cream", 6 if wy < 40 else 4))
                cv.px(wx + sh + 1, wy, pal.c("cedar", 2 if wy < 41 else 0))
            cv.px(wx + 1, 43, pal.c("cream", 0))
        else:
            for wy in range(38, 42):
                for dx in range(-1, 3):
                    if wy == 38 and dx in (-1, 2):
                        continue
                    c = (
                        pal.c("stone", 0)
                        if (dx in (-1, 2) or wy == 41)
                        else pal.c("stone", 1 if (wy == 39 and dx == 0) else (5 if dx <= 0 else 3))
                    )
                    cv.px(wx + dx, wy, c)

    # Front-right woven reed basket overflowing with ochre, gold & cream yarn balls (x=34..45, y=33..43)
    for y in range(36, 44):
        ins = 1 if y >= 42 else 0
        for x in range(34 + ins, 46 - ins):
            if x in (34 + ins, 45 - ins) or y == 43:
                cv.px(x, y, pal.c("straw", 0))
            elif y == 36:
                cv.px(x, y, pal.c("cha", 6 if (x & 1) else 4))
            else:
                cv.px(x, y, pal.c("straw", max(1, (4 if (x + y) % 3 == 0 else 3) - (1 if x > 41 else 0))))
    for bx, by, rn, hi, mid, lo in (
        (37.0, 35.0, "aka", 6, 4, 2),
        (41.5, 35.0, "cream", 6, 4, 2),
        (39.5, 33.5, "orange", 5, 3, 1),
    ):
        cv.fill_ellipse(
            bx,
            by,
            2.7,
            2.3,
            lambda _x, _y, nx, ny, r=rn, h=hi, m=mid, l=lo: pal.c(r, 0)
            if nx * nx + ny * ny > 0.78
            else pal.c(r, h if (nx < -0.15 and ny < 0.0) else (m if nx + ny < 0.35 else l)),
        )


def build_hide_backstrap_loom(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_loom_skids_and_uprights(cv, pal)
    _draw_loom_cloth_warp_and_weights(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. pr-f18-in-pottery-shaping-bench.png (4x3 = 64x48px, type: "furniture")
#    Clay-Worker's Stone Turntable Table with wet red-clay amphora, coil rolls,
#    shell scrapers & pigment pots.
# ===========================================================================


def _draw_pottery_bench_structure(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Grounded 3/4 heavy timber-and-limestone workbench with lower unfired-pot drying rack."""
    cv.ground_shadow(31.5, 42.5, 28.5, 4.2, pal)

    # Back trestle legs + lower slatted drying shelf (y=31..40)
    for lx in (9, 31, 52):
        for y in range(31, 41):
            for dx in range(-2, 2):
                cv.px(lx + dx, y, pal.c("stone", 0 if (dx in (-2, 1) or y == 40) else (2 if dx == -1 else 1)))
    for y in range(34, 40):
        for x in range(8, 56):
            if y in (34, 39) or x in (8, 55):
                cv.px(x, y, pal.c("wood", 0))
            else:
                cv.px(x, y, pal.c("wood", (4 if x % 4 != 0 else 1) if y in (35, 36) else 2))

    # Two unfired grey-buff clay bowls drying on the lower shelf
    for bcx in (20.0, 42.0):
        cv.fill_ellipse(
            bcx,
            34.5,
            4.2,
            2.8,
            lambda _x, _y, nx, ny: pal.c("soil", 0)
            if nx * nx + ny * ny > 0.80
            else (
                pal.c("soil", 1)
                if (ny < -0.25 and abs(nx) < 0.55)
                else (pal.c("straw", 4) if nx < -0.1 else pal.c("soil", 4 if ny < 0.2 else 2))
            ),
        )

    # Three massive rough-hewn limestone front block pillars (x=6..11, 29..34, 52..57, y=30..44)
    for lx in (6, 29, 52):
        for y in range(30, 45):
            for dx in range(6):
                x = lx + dx
                if dx in (0, 5) or y == 44:
                    cv.px(x, y, pal.c("stone", 0))
                elif y == 36:
                    cv.px(x, y, pal.c("stone", 1))
                elif dx == 1:
                    cv.px(x, y, pal.c("stone", 5 if y < 38 else 4))
                elif dx in (2, 3):
                    cv.px(x, y, pal.c("stone", 4 if dhash(x, y, 53) > 140 else 3))
                else:
                    cv.px(x, y, pal.c("stone", 2))
        for dx in range(6):
            cv.px(lx + dx, 32, pal.c("cha", 0 if dx in (0, 5) else (5 if dx < 3 else 3)))
            cv.px(lx + dx, 33, pal.c("cha", 0 if dx in (0, 5) else 2))

    # Generous 3/4 Horizontal Workbench Top Slab (14px top plane y=15..28 + 4px front fascia y=29..32)
    def _bench_top(x: int, y: int) -> RGBA:
        if y == 15:
            return pal.c("wood", 0)
        t = (y - 15) / 13.0
        if x <= 7.0 - 4.0 * t + 0.8 or x >= 56.0 + 4.0 * t - 0.8:
            return pal.c("wood", 0)
        if y in (19, 24):
            return pal.c("wood", 2 if (x % 7 != 0) else 3)
        h = dhash(x, y, 61)
        dist_w = math.hypot((x - 27.0) * 0.7, (y - 22.0) * 1.2)
        if 7.5 < dist_w < 12.0 and (h % 5 == 0):
            return pal.c("aka", 6 if h > 180 else 5)
        base = 5 if (x + y < 52 and h > 95) else (4 if h > 55 else 3)
        return pal.c("cedar", max(3, base - (1 if x > 48 and h < 120 else 0)))

    cv.fill_poly([(7, 15), (56, 15), (60, 28), (3, 28)], _bench_top)

    for y in range(28, 33):
        for x in range(3, 61):
            if x in (3, 60) or y == 32:
                cv.px(x, y, pal.c("wood", 0))
            elif y == 28:
                cv.px(x, y, pal.c("cedar", 6 if x < 42 else 5))
            elif y == 29:
                cv.px(x, y, pal.c("wood", 4 if (dhash(x, y, 67) & 1) else 3))
            elif y == 30:
                cv.px(x, y, pal.c("cream", 5) if x in (10, 22, 41, 53) else pal.c("wood", 2))
            else:
                cv.px(x, y, pal.c("wood", 1))


def _draw_turntable_amphora_and_tools(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Carved stone turntable wheel, wet red-clay coil amphora, clay rolls, shells & pigment pots."""
    # Damp rawhide work-pad + 3 stacked wet red-clay coil rolls on left (x=7..18, y=18..26)
    cv.fill_poly(
        [(9, 18), (17, 18), (18, 26), (7, 26)],
        lambda x, y: pal.c("straw", 0)
        if (y in (18, 26) or x in (7, 18))
        else pal.c("straw", 4 if (x + y) % 2 == 0 else 3),
    )
    for row_i, cy in enumerate((20, 22, 24)):
        xs, xe = 9 + (1 if row_i == 0 else 0), 16 - (1 if row_i == 0 else 0)
        for x in range(xs, xe + 1):
            if x in (xs, xe):
                cv.px(x, cy, pal.c("aka", 1))
            else:
                cv.px(x, cy - 1, pal.c("aka", 6 if x < 13 else 5))
                cv.px(x, cy, pal.c("aka", 3 if x < 14 else 2))

    # Carved basalt/limestone hand-turntable wheel (cx=28, cy=21.5, rx=9.5, ry=4.3)
    cv.ground_shadow(28.5, 24.5, 10.2, 4.8, pal)
    for dy in (2, 1):
        cv.fill_ellipse(
            28.0,
            22.0 + dy,
            9.6,
            4.4,
            lambda x, _y, nx, ny: pal.c("stone", 0)
            if nx * nx + ny * ny > 0.84
            else pal.c("stone", 1 if (int(x) % 3 == 0 and ny > 0.2) else (3 if nx < 0.0 else 2)),
        )
    cv.fill_ellipse(
        28.0,
        21.5,
        9.5,
        4.3,
        lambda _x, _y, nx, ny: pal.c("stone", 0)
        if nx * nx + ny * ny > 0.84
        else (
            pal.c("stone", 3)
            if 0.42 < nx * nx + ny * ny < 0.54
            else pal.c("stone", 6 if (nx < -0.15 and ny < 0.15) else (5 if nx + ny < 0.35 else 4))
        ),
    )

    # Wet red-clay coil-built Amphora rising on turntable center (cx=28, y=4..21)
    profile = [
        (4, 4.2), (5, 3.8), (6, 3.2), (7, 3.0), (8, 3.8), (9, 5.0),
        (10, 6.0), (11, 6.6), (12, 7.0), (13, 7.0), (14, 6.8), (15, 6.3),
        (16, 5.7), (17, 5.0), (18, 4.4), (19, 4.0), (20, 4.2), (21, 4.5),
    ]
    for y, hw in profile:
        x0, x1 = int(round(28.0 - hw)), int(round(28.0 + hw))
        for x in range(x0, x1 + 1):
            nx = (x - 28.0) / max(1.0, hw)
            if x in (x0, x1) or y == 21:
                cv.px(x, y, pal.c("aka", 0))
            elif y in (6, 8) and abs(nx) < 0.82:
                cv.px(x, y, pal.c("aka", 3 if nx < 0.0 else 2))
            elif ((x + y) % 4 == 0) and (13 <= y <= 15):
                cv.px(x, y, pal.c("aka", 2 if nx > 0.1 else 3))
            elif -0.62 <= nx <= -0.22 and 9 <= y <= 14:
                cv.px(x, y, pal.c("aka", 7 if (y in (10, 11) and -0.48 <= nx <= -0.30) else 6))
            else:
                cv.px(x, y, pal.c("aka", 5 if nx < -0.05 else (4 if nx < 0.38 else (3 if nx < 0.72 else 1))))

    # Open 3/4 elliptical mouth + twin terracotta loop handles
    cv.fill_ellipse(
        28.0,
        4.2,
        4.4,
        2.0,
        lambda _x, _y, nx, ny: pal.c("aka", 0 if ny < 0 else 6)
        if nx * nx + ny * ny > 0.76
        else (pal.c("aka", 6 if ny > 0 else 4) if nx * nx + ny * ny > 0.45 else pal.c("aka", 1 if ny < 0 else 2)),
    )
    for side in (-1, 1):
        pts = [(28 + side * 3, 7), (28 + side * 6, 8), (28 + side * 8, 10), (28 + side * 8, 12), (28 + side * 6, 13)]
        for i in range(len(pts) - 1):
            cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], pal.c("aka", 6 if side < 0 else 4))
            cv.px(pts[i][0] + side, pts[i][1], pal.c("aka", 0))
        cv.px(28 + side * 9, 11, pal.c("aka", 0))

    # Pearlescent scallop-shell clay scrapers & pointed bone stylus (x=39..46, y=18..26)
    for scx, scy in ((41.5, 24.5), (44.5, 22.0)):
        cv.fill_ellipse(
            scx,
            scy,
            2.4,
            1.9,
            lambda x, y, nx, ny: pal.c("kinari", 0)
            if nx * nx + ny * ny > 0.76
            else (
                pal.c("white", 6 if ((x + y) & 1) else 5)
                if (nx < 0.0 and ny < 0.1)
                else pal.c("kinari", 4 if ((x + y) & 1) else 3)
            ),
        )
    cv.line(39, 20, 44, 18, pal.c("cream", 6))
    cv.line(39, 21, 44, 19, pal.c("cream", 0))

    # Three crisp round 3/4 stone pinch-pots filled with red ochre, golden ochre & kaolin slip
    for pcx, pcy, pig_ramp, p_hi, p_lo in (
        (49.5, 18.5, "red", 5, 3),
        (55.5, 20.5, "orange", 5, 3),
        (51.0, 24.5, "cream", 6, 4),
    ):
        cv.fill_ellipse(
            pcx,
            pcy + 1.4,
            3.5,
            2.5,
            lambda _x, _y, nx, ny: pal.c("stone", 0)
            if nx * nx + ny * ny > 0.76
            else pal.c("stone", 4 if nx < 0.0 else 2),
        )
        cv.fill_ellipse(
            pcx,
            pcy,
            3.3,
            2.1,
            lambda _x, _y, nx, ny, pr=pig_ramp, hi=p_hi, lo=p_lo: pal.c("stone", 0)
            if nx * nx + ny * ny > 0.78
            else (pal.c("stone", 5 if ny > 0 else 3) if nx * nx + ny * ny > 0.42 else pal.c(pr, hi if nx < 0.1 else lo)),
        )
    cv.line(53, 19, 58, 16, pal.c("cha", 6))
    cv.line(53, 20, 58, 17, pal.c("wood", 0))
    cv.px(52, 19, pal.c("red", 5))


def build_pottery_shaping_bench(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_pottery_bench_structure(cv, pal)
    _draw_turntable_amphora_and_tools(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. pr-f18-in-skull-chandelier-rack.png (3x3 = 48x48px, type: "furniture", hang: true)
#    Hanging Ring of Lashed Elk-Antlers & Glowing Tallow-Cup Skull Lamps
#    suspended by braided sinew.
# ===========================================================================


def _draw_skull_lamp(cv: PixelCanvas, pal: PaletteBank, cx: int, cy: int, *, front: bool) -> None:
    """Hollowed small horned-beast skull tallow bowl with glowing flickering flame."""
    # Warm subtle amber glow halo on surrounding antler/air pixels (binary opaque lamp body)
    # Inverted/cupped beast cranium bowl (width ~7-9px, height ~6-7px)
    rx = 4.2 if front else 3.6
    ry = 3.2 if front else 2.8

    # Short curved horn buds flanking the skull temple
    for side in (-1, 1):
        hx = int(round(cx + side * (rx + 0.5)))
        cv.px(hx, cy - 1, pal.c("cream", 5 if side < 0 else 4))
        cv.px(hx + side, cy - 2, pal.c("cream", 6))
        cv.px(hx + side, cy - 1, pal.c("cream", 0))
        cv.px(hx, cy, pal.c("cream", 0))

    def _cranium(x: int, y: int, nx: float, ny: float) -> RGBA:
        if nx * nx + ny * ny > 0.82:
            return pal.c("cream", 0)
        # Warm firelight illuminating the top rim of the skull cup from the tallow flame!
        if ny < -0.25:
            return pal.c("yellow", 4 if abs(nx) < 0.5 else 3)
        if nx < -0.15:
            return pal.c("cream", 5 if ny < 0.25 else 4)
        if nx < 0.35:
            return pal.c("cream", 4 if ny < 0.25 else 3)
        return pal.c("cream", 2)

    cv.fill_ellipse(cx, cy + 1.0, rx, ry, _cranium)

    # Nasal ridge & dark eye-socket hollows on front of skull cup
    cv.px(cx - 2, cy + 2, pal.c("wood", 0))
    cv.px(cx + 2, cy + 2, pal.c("wood", 0))
    cv.px(cx, cy + 2, pal.c("cream", 5))
    cv.px(cx, cy + 3, pal.c("wood", 1))
    if front:
        # Notched upper jaw / teeth rim at bottom of front skull lamp
        for dx in (-2, 0, 2):
            cv.px(cx + dx, cy + 4, pal.c("cream", 5))
            cv.px(cx + dx, cy + 5, pal.c("cream", 0))
        for dx in (-1, 1):
            cv.px(cx + dx, cy + 4, pal.c("cream", 1))

    # Open 3/4 golden melted tallow wax pool in top of skull bowl
    for dx in range(-2, 3):
        cv.px(cx + dx, cy - 1, pal.c("orange", 4 if abs(dx) == 2 else 5))
        cv.px(cx + dx, cy, pal.c("yellow", 4 if abs(dx) <= 1 else 3))

    # Flickering teardrop tallow flame rising above the skull cup (height 6-7px)
    flame_h = 6 if front else 5
    # Charred fiber wick base
    cv.px(cx, cy - 1, pal.c("wood", 1))
    for fy in range(1, flame_h + 1):
        yy = cy - 1 - fy
        if fy == 1:
            cv.px(cx - 2, yy, pal.c("red", 3))
            cv.px(cx - 1, yy, pal.c("orange", 5))
            cv.px(cx, yy, pal.c("cream", 6))
            cv.px(cx + 1, yy, pal.c("yellow", 5))
            cv.px(cx + 2, yy, pal.c("red", 2))
        elif fy == 2:
            cv.px(cx - 2, yy, pal.c("red", 4))
            cv.px(cx - 1, yy, pal.c("yellow", 5))
            cv.px(cx, yy, pal.c("cream", 6))
            cv.px(cx + 1, yy, pal.c("orange", 5))
            cv.px(cx + 2, yy, pal.c("red", 3))
        elif fy == 3:
            cv.px(cx - 1, yy, pal.c("orange", 4))
            cv.px(cx, yy, pal.c("yellow", 5))
            cv.px(cx + 1, yy, pal.c("orange", 4))
        elif fy == 4:
            cv.px(cx - 1, yy, pal.c("red", 4))
            cv.px(cx, yy, pal.c("orange", 5))
            cv.px(cx + 1, yy, pal.c("red", 3))
        elif fy == 5:
            cv.px(cx, yy, pal.c("orange", 4))
            cv.px(cx + 1, yy, pal.c("red", 3))
        else:
            cv.px(cx + 1, yy, pal.c("red", 4))


def _draw_antler_ring_and_sinew_rig(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Braided ceiling sinew rig, interlocking 3/4 elk-antler wheel, lamps & bone pendants."""
    # 1. Ceiling ironwood-and-bone suspension boss at top-center (x=20..27, y=0..5)
    for y in range(0, 6):
        for x in range(20, 28):
            if y == 0 or x in (20, 27) or y == 5:
                cv.px(x, y, pal.c("wood", 0))
            elif y in (1, 2):
                # Carved bone toggle bar through ceiling loop
                cv.px(x, y, pal.c("cream", 5 if x < 25 else 3))
            else:
                cv.px(x, y, pal.c("cha", 5 if (x + y) % 2 == 0 else 3))

    # 2. Rear suspension cords (going to back-left & back-right of antler ring) drawn BEFORE back arc
    rear_targets = [(12, 18), (35, 18)]
    for tx, ty in rear_targets:
        steps = max(abs(tx - 24), abs(ty - 4))
        for s in range(steps + 1):
            t = s / float(steps)
            rx = int(round(23.5 + t * (tx - 23.5)))
            ry = int(round(4.0 + t * (ty - 4.0)))
            braid = (s % 2 == 0)
            cv.px(rx, ry, pal.c("cha", 4 if braid else 2))
            cv.px(rx + 1, ry, pal.c("cha", 0))

    # 3. Back half of the 3/4 horizontal elk-antler wheel (angles pi..2*pi, cy=25, rx=18.0, ry=8.2)
    cx_ring, cy_ring = 23.5, 25.5
    rx_ring, ry_ring = 18.0, 8.2
    for deg in range(180, 361, 2):
        rad = math.radians(deg)
        ax = cx_ring + rx_ring * math.cos(rad)
        ay = cy_ring + ry_ring * math.sin(rad)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy > 4:
                    continue
                px_x, px_y = int(round(ax + dx)), int(round(ay + dy))
                if abs(dy) == 2:
                    cv.px(px_x, px_y, pal.c("cream", 0), only_empty=True)
                elif dy == -1:
                    cv.px(px_x, px_y, pal.c("cream", 5))
                elif dy == 0:
                    cv.px(px_x, px_y, pal.c("cream", 4))
                else:
                    cv.px(px_x, px_y, pal.c("cedar", 3))

    # Sweeping upward antler tines on the back/outer flanks
    back_tines = [
        [(8, 21), (5, 18), (3, 14)],
        [(16, 17), (15, 13), (17, 11)],
        [(31, 17), (32, 13), (30, 11)],
        [(39, 21), (42, 18), (44, 14)],
    ]
    for pts in back_tines:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            cv.line(x0 - 1, y0, x1 - 1, y1, pal.c("cream", 0), only_empty=True)
            cv.line(x0 + 1, y0, x1 + 1, y1, pal.c("cream", 0), only_empty=True)
            cv.line(x0, y0, x1, y1, pal.c("cream", 5 if i == 1 else 4))
        cv.px(pts[-1][0], pts[-1][1] - 1, pal.c("cream", 6))

    # Back two tallow-cup skull lamps (back-left & back-right)
    _draw_skull_lamp(cv, pal, 11, 16, front=False)
    _draw_skull_lamp(cv, pal, 36, 16, front=False)

    # 4. Front half of the 3/4 horizontal elk-antler wheel (angles 0..180, gleaming bleached bone!)
    # Two-pass render (outer dark contour first, then bright ivory core) so adjacent stamps never overwrite ivory!
    for deg in range(0, 181, 2):
        rad = math.radians(deg)
        ax = cx_ring + rx_ring * math.cos(rad)
        ay = cy_ring + ry_ring * math.sin(rad)
        for dy in range(-2, 4):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5 and (dy in (-2, 3) or abs(dx) == 2):
                    cv.px(int(round(ax + dx)), int(round(ay + dy)), pal.c("cream", 0))
    for deg in range(0, 181, 2):
        rad = math.radians(deg)
        ax = cx_ring + rx_ring * math.cos(rad)
        ay = cy_ring + ry_ring * math.sin(rad)
        for dy in (-1, 0, 1, 2):
            for dx in (-1, 0, 1):
                px_x, px_y = int(round(ax + dx)), int(round(ay + dy))
                if dy == -1:
                    warm = abs(px_x - 24) < 9 or abs(px_x - 6) < 5 or abs(px_x - 41) < 5
                    cv.px(px_x, px_y, pal.c("yellow", 5) if warm else pal.c("cream", 6))
                elif dy == 0:
                    cv.px(px_x, px_y, pal.c("cream", 5))
                elif dy == 1:
                    cv.px(px_x, px_y, pal.c("cream", 4))
                else:
                    cv.px(px_x, px_y, pal.c("cedar", 3))

    # Rawhide sinew cross-lashings at antler beam joints around the ring
    for jx, jy in ((24, 17), (7, 27), (40, 27), (16, 33), (31, 33)):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 or abs(dy) == 2:
                    cv.px(jx + dx, jy + dy, pal.c("cha", 0))
                elif (dx + dy) % 2 == 0:
                    cv.px(jx + dx, jy + dy, pal.c("cha", 6))
                else:
                    cv.px(jx + dx, jy + dy, pal.c("aka", 3))

    # Front outward antler tines curving dramatically off the front beam
    front_tines = [
        [(10, 31), (6, 34), (3, 32)],
        [(18, 34), (15, 38), (13, 37)],
        [(29, 34), (32, 38), (34, 37)],
        [(37, 31), (41, 34), (44, 32)],
    ]
    for pts in front_tines:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            cv.line(x0, y0 + 1, x1, y1 + 1, pal.c("cream", 0), only_empty=True)
            cv.line(x0, y0 - 1, x1, y1 - 1, pal.c("cream", 0), only_empty=True)
            cv.line(x0, y0, x1, y1, pal.c("cream", 6 if i == 1 else 5))
        cv.px(pts[-1][0], pts[-1][1], pal.c("cream", 6))

    # 5. Front braided sinew suspension cords descending from ceiling boss to front ring
    front_targets = [(8, 26), (39, 26)]
    for tx, ty in front_targets:
        steps = max(abs(tx - 24), abs(ty - 5))
        for s in range(steps + 1):
            t = s / float(steps)
            rx = int(round(23.5 + t * (tx - 23.5)))
            ry = int(round(5.0 + t * (ty - 5.0)))
            braid = (s % 2 == 0)
            cv.px(rx - 1, ry, pal.c("cha", 0))
            cv.px(rx, ry, pal.c("cha", 6 if braid else 4))
            cv.px(rx + 1, ry, pal.c("cha", 1))

    # 6. Mid-flank & prominent front-center glowing tallow-cup skull lamps!
    _draw_skull_lamp(cv, pal, 6, 23, front=False)
    _draw_skull_lamp(cv, pal, 41, 23, front=False)
    _draw_skull_lamp(cv, pal, 24, 32, front=True)

    # 7. Dangling amber-bead & shark-tooth fetish pendants below the chandelier ring (y=36..46)
    pendants = [(16, 36, 43), (24, 38, 46), (31, 36, 43)]
    for px_c, y_top, y_bot in pendants:
        for y in range(y_top, y_bot - 2):
            cv.px(px_c, y, pal.c("cha", 4 if (y & 1) else 2))
        cv.px(px_c - 1, y_bot - 3, pal.c("orange", 0))
        cv.px(px_c, y_bot - 3, pal.c("orange", 5))
        cv.px(px_c + 1, y_bot - 3, pal.c("orange", 2))
        cv.px(px_c - 1, y_bot - 2, pal.c("cream", 5))
        cv.px(px_c, y_bot - 2, pal.c("cream", 6))
        cv.px(px_c + 1, y_bot - 2, pal.c("cream", 3))
        cv.px(px_c, y_bot - 1, pal.c("cream", 5))
        cv.px(px_c, y_bot, pal.c("cream", 0))


def build_skull_chandelier_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_antler_ring_and_sinew_rig(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. pr-f18-in-bone-cradle-crib.png (3x2 = 48x32px, type: "furniture")
#    Woven Reed & Curved Rib-Bone Rocking Cradle lined with soft white
#    rabbit/sheep fleece & shell rattle.
# ===========================================================================


def _draw_cradle_rockers_and_basket(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Grounded crescent rib-bone rockers, woven-reed boat basket, and carved bone foot handle."""
    # Grounded soft elliptical floor shadow beneath curved rockers
    cv.ground_shadow(24.0, 27.2, 19.5, 3.4, pal)

    # Rear curved rib-bone rocker peeking in 3/4 depth (x=9..38, y=20..25)
    for x in range(9, 39):
        nx = (x - 23.5) / 15.0
        ry = int(round(23.2 - 2.6 * (nx * nx)))
        cv.px(x, ry - 1, pal.c("cream", 0))
        cv.px(x, ry, pal.c("cream", 3))
        cv.px(x, ry + 1, pal.c("cream", 0))

    # Lashed driftwood cross-stretchers connecting back & front rockers (left x=13, right x=34)
    for sx in (13, 34):
        cv.line(sx, 22, sx - 1, 26, pal.c("wood", 4))
        cv.line(sx + 1, 22, sx, 26, pal.c("wood", 2))
        cv.line(sx - 1, 22, sx - 2, 26, pal.c("wood", 0))

    # Boat-shaped woven reed basketry cradle side wall (x=6..41, y=12..24)
    for y in range(12, 25):
        t = max(0.0, (y - 12) / 12.0)
        x_left = int(round(6 + 3.2 * (t * t)))
        x_right = int(round(41 - 3.2 * (t * t)))
        for x in range(x_left, x_right + 1):
            if x in (x_left, x_right) or y == 24:
                cv.px(x, y, pal.c("straw", 0))
                continue
            sh = -1 if (x > 33 or y > 21) else (1 if (x < 18 and y < 18) else 0)
            pat = (x + (y if (y // 2) % 2 == 0 else -y)) % 4
            if pat == 0:
                c = pal.c("cha", max(3, min(7, 6 + sh)))
            elif pat == 2:
                c = pal.c("straw", max(1, min(5, 2 + sh)))
            else:
                c = pal.c("straw", max(2, min(5, 4 + sh)))
            cv.px(x, y, c)

    # Vertical curved mammoth/bison rib-bone exterior ribs embracing the basket (x=14, 23, 32)
    for rx_base in (14, 23, 32):
        for y in range(15, 25):
            shift = 1 if y >= 21 else 0
            rx = rx_base + (shift if rx_base < 23 else (-shift if rx_base > 23 else 0))
            cv.px(rx - 1, y, pal.c("cream", 0))
            cv.px(rx, y, pal.c("cream", 5 if y < 20 else 4))
            cv.px(rx + 1, y, pal.c("cedar", 3 if y < 21 else 2))
            cv.px(rx + 2, y, pal.c("cream", 0))

    # Carved bone rocking-handle finial on the foot end of the cradle (x=40..44, y=10..15)
    for y in range(10, 16):
        for x in range(40, 44):
            if y in (10, 15) or x == 43:
                cv.px(x, y, pal.c("cream", 0))
            elif y == 11:
                cv.px(x, y, pal.c("cream", 6))
            else:
                cv.px(x, y, pal.c("cream", 4 if x < 42 else 3))

    # Prominent front crescent rib-bone rocker sweeping across x=6..41, y=22..29
    for x in range(6, 42):
        nx = (x - 23.5) / 17.5
        ry = int(round(27.8 - 4.8 * (nx * nx)))
        cv.px(x, ry - 2, pal.c("cream", 0))
        cv.px(x, ry - 1, pal.c("cream", 6 if x < 28 else 5))
        cv.px(x, ry, pal.c("cream", 4 if x < 31 else 3))
        cv.px(x, ry + 1, pal.c("cream", 0))
    # Upturned carved bone curls at rocker tips (x=5..6 and x=41..42)
    for tip_x, side in ((5, -1), (42, 1)):
        cv.px(tip_x, 22, pal.c("cream", 6 if side < 0 else 5))
        cv.px(tip_x, 21, pal.c("cream", 0))
        cv.px(tip_x + side, 22, pal.c("cream", 0))
    # Sinew cross-wraps binding basket ribs onto front bone rocker
    for lx in (15, 23, 31):
        ly = int(round(27.8 - 4.8 * (((lx - 23.5) / 17.5) ** 2))) - 1
        for dx in (-1, 0, 1):
            cv.px(lx + dx, ly, pal.c("cha", 5 if dx <= 0 else 3))
            cv.px(lx + dx, ly + 1, pal.c("cha", 2))


def _draw_fleece_hood_and_shell_rattle(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Open 3/4 plush white rabbit/sheep fleece bed, ochre baby blanket, rib hood & shell rattle."""
    # 1. Open 3/4 oval cradle interior rim & plush white fleece lining (cx=24.5, cy=13.2, rx=16.8, ry=5.0)
    def _fleece_bed(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        if r2 > 0.86:
            return pal.c("straw", 0)
        if r2 > 0.64:
            twist = (x + y) % 3 == 0
            if twist:
                return pal.c("cha", 6 if ny < 0 else 4)
            return pal.c("straw", 5 if nx < 0.2 else 3)
        if x >= 25 and ny > -0.45:
            if x == 25:
                return pal.c("aka", 2)
            zig = ((x + y) % 4 == 0)
            if x in (26, 27):
                return pal.c("cream", 6 if not zig else 4)
            return pal.c("aka", (6 if ny < 0.1 else 5) if not zig else 3)
        tuft = dhash(x // 2, y // 2, 91)
        if x < 19 and ny < 0.15:
            return pal.c("white", 6 if tuft > 90 else 5)
        if tuft > 165:
            return pal.c("white", 6)
        if tuft > 85:
            return pal.c("white", 5)
        return pal.c("kinari", 4 if ny < 0.2 else 3)

    cv.fill_ellipse(24.5, 13.2, 16.8, 5.0, _fleece_bed)

    # Extra fluffy white fleece tufts billowing over front gunwale lip (y=16..18, x=14..25)
    for fx in (15, 18, 21, 24):
        cv.px(fx, 17, pal.c("white", 6))
        cv.px(fx + 1, 17, pal.c("kinari", 4))
        cv.px(fx, 18, pal.c("kinari", 2))

    # 2. Arched woven-reed & curved rib-bone canopy hood on left head of cradle (x=5..22, y=2..15)
    hood_pts = [(6, 14), (5, 9), (8, 4), (14, 2), (20, 4), (22, 9), (20, 13), (14, 12)]

    def _hood_col(x: int, y: int) -> RGBA:
        # Cozy shaded interior alcove under the front bone arch (x >= 15, y >= 6)
        if x >= 15 and y >= 6:
            return pal.c("wood", 2 if y < 9 else 1)
        if y <= 3 or x <= 6:
            return pal.c("straw", 0)
        weave = (x + y) % 2 == 0
        if y < 7 and x < 16:
            return pal.c("straw", 5 if weave else 4)
        if y < 11:
            return pal.c("cha", 6) if ((x + y) % 4 == 0) else pal.c("straw", 4 if weave else 3)
        return pal.c("straw", 3 if weave else 2)

    cv.fill_poly(hood_pts, _hood_col)

    # Clean exterior rib-bone arch ribs (contour drawn only_empty=True, then crisp bright bone core!)
    back_arch = [(6, 13), (6, 9), (9, 4), (14, 2), (19, 4)]
    front_arch = [(13, 14), (13, 9), (15, 5), (20, 4), (22, 9), (21, 13)]
    for arch, hi_idx in ((back_arch, 5), (front_arch, 6)):
        for i in range(len(arch) - 1):
            x0, y0 = arch[i]
            x1, y1 = arch[i + 1]
            cv.line(x0 - 1, y0, x1 - 1, y1, pal.c("cream", 0), only_empty=True)
            cv.line(x0, y0 - 1, x1, y1 - 1, pal.c("cream", 0), only_empty=True)
        for i in range(len(arch) - 1):
            x0, y0 = arch[i]
            x1, y1 = arch[i + 1]
            cv.line(x0, y0, x1, y1, pal.c("cream", hi_idx))
            cv.line(x0 + 1, y0, x1 + 1, y1, pal.c("cream", hi_idx - 2))

    # 3. Charming dangling shell & golden-amber baby rattle hanging inside hood opening (x=16..21, y=5..12)
    cv.vline(18, 5, 8, pal.c("cha", 6))
    cv.px(18, 8, pal.c("orange", 5))
    cv.px(19, 8, pal.c("orange", 3))
    for sx, sy, ramp_n, idx_hi in ((16, 10, "pink", 5), (18, 11, "white", 6), (20, 10, "kinari", 5)):
        cv.px(sx, sy, pal.c(ramp_n, idx_hi))
        cv.px(sx + 1, sy, pal.c(ramp_n, idx_hi - 2))
        cv.px(sx, sy + 1, pal.c(ramp_n, 1))


def build_bone_cradle_crib(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_cradle_rockers_and_basket(cv, pal)
    _draw_fleece_hood_and_shell_rattle(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. pr-f18-in-trophy-shield-mount.png (3x2 = 48x32px, type: "furniture", hang: true)
#    Wall-Mounted Giant Triceratops Frill-Bone Shield & Crossed Obsidian Axes
#    trophy plaque.
# ===========================================================================


def _draw_plaque_and_crossed_obsidian_axes(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Wall-mounted ironwood plaque with cast wall drop-shadow and crossed obsidian war-axes."""
    # Hanging braided sinew loop & bone wall-peg at top center (x=21..26, y=0..4)
    cv.px(23, 0, pal.c("cream", 5))
    cv.px(24, 0, pal.c("cream", 3))
    cv.px(23, 1, pal.c("cream", 1))
    cv.px(24, 1, pal.c("cream", 0))
    cv.line(23, 1, 20, 5, pal.c("cha", 5))
    cv.line(24, 1, 27, 5, pal.c("cha", 4))

    # Wall cast shadow (1-2px bottom-right offset behind octagonal ironwood plaque)
    shadow_pts = [(13, 6), (37, 6), (41, 11), (41, 22), (36, 28), (13, 28), (9, 22), (9, 11)]
    cv.fill_poly(shadow_pts, lambda _x, _y: pal.c("kuro", 0))

    # Octagonal beveled dark-ironwood wall trophy plaque (x=8..39, y=4..26)
    plaque_pts = [(12, 4), (35, 4), (39, 9), (39, 21), (35, 26), (12, 26), (8, 21), (8, 9)]

    def _plaque_col(x: int, y: int) -> RGBA:
        if y in (4, 26) or x in (8, 39):
            return pal.c("darkwood", 0)
        if y == 5:
            return pal.c("wood", 5 if x < 31 else 4)
        if y == 6:
            return pal.c("wood", 3)
        if y in (12, 19):
            return pal.c("darkwood", 1)
        h = dhash(x, y, 107)
        return pal.c("darkwood", 4 if (x < 24 and h > 130) else (3 if h > 70 else 2))

    cv.fill_poly(plaque_pts, _plaque_col)
    for px_p, py_p in ((13, 7), (34, 7), (13, 23), (34, 23)):
        cv.px(px_p, py_p, pal.c("cream", 5))
        cv.px(px_p + 1, py_p, pal.c("cream", 2))

    # Crossed stout hickory/ash war-axe shafts extending diagonally from upper corners to lower pommels
    for side in (-1, 1):
        x_hi, y_hi = (7 if side < 0 else 40), 4
        x_lo, y_lo = (39 if side < 0 else 8), 29
        for s in range(35):
            t = s / 34.0
            sx = int(round(x_hi + t * (x_lo - x_hi)))
            sy = int(round(y_hi + t * (y_lo - y_hi)))
            cv.px(sx - 1, sy, pal.c("wood", 0))
            cv.px(sx, sy - 1, pal.c("cha", 6))
            cv.px(sx, sy, pal.c("cha", 4))
            cv.px(sx + 1, sy, pal.c("wood", 1))
            cv.px(sx, sy + 1, pal.c("wood", 0))
        cv.rect(x_lo - 1, y_lo - 1, x_lo + 1, y_lo + 1, pal.c("cream", 0))
        cv.px(x_lo, y_lo - 1, pal.c("cream", 6))
        cv.px(x_lo, y_lo, pal.c("cream", 4))

    # Knapped glossy black volcanic OBSIDIAN crescent bearded war-axe blades at upper corners!
    for side in (-1, 1):
        if side < 0:
            blade_pts = [(10, 4), (4, 1), (1, 5), (1, 11), (5, 15), (9, 10)]
        else:
            blade_pts = [(37, 4), (43, 1), (46, 5), (46, 11), (42, 15), (38, 10)]

        def _obsidian_col(x: int, y: int, s=side) -> RGBA:
            outer_edge = (x <= 2) if s < 0 else (x >= 45)
            if y in (1, 15):
                return pal.c("kuro", 0)
            if outer_edge:
                return pal.c("glass", 6 if y < 9 else 4)
            flake = (x + y * 2) % 5
            if flake == 0 and y < 10:
                return pal.c("glass", 5)
            if flake == 1:
                return pal.c("kuro", 5)
            return pal.c("kuro", 3 if flake == 2 else (1 if y > 8 else 2))

        cv.fill_poly(blade_pts, _obsidian_col)
        lx = 9 if side < 0 else 38
        for dy in range(5, 9):
            cv.px(lx, dy, pal.c("aka", 5 if (dy & 1) else 3))
            cv.px(lx - side, dy, pal.c("cha", 5))
        fx = 6 if side < 0 else 41
        cv.vline(fx, 15, 18, pal.c("aka", 5))
        cv.px(fx - side, 17, pal.c("cream", 5))
        cv.px(fx, 19, pal.c("aka", 0))


def _draw_triceratops_frill_shield(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Centerpiece 3/4 Giant Triceratops scalloped bone frill-shield, 3 bold horns & hooked beak."""
    frill_pts = [
        (23.5, 3),
        (31, 4),
        (36, 8),
        (36, 14),
        (32, 19),
        (23.5, 20),
        (15, 19),
        (11, 14),
        (11, 8),
        (16, 4),
    ]

    def _frill_col(x: int, y: int) -> RGBA:
        dx = x - 23.5
        if y <= 3 or x in (11, 36):
            return pal.c("cream", 0)
        in_left_fen = (-8.5 <= dx <= -2.5) and (7 <= y <= 13)
        in_right_fen = (2.5 <= dx <= 8.5) and (7 <= y <= 13)
        if in_left_fen or in_right_fen:
            if y in (7, 13) or abs(dx) in (2.5, 8.5):
                return pal.c("cream", 2)
            return pal.c("yellow", 4) if ((x + y) % 3 == 0) else pal.c("aka", 5 if y < 11 else 3)
        if abs(dx) <= 1.0 and 5 <= y <= 16:
            return pal.c("cream", 6 if y < 13 else 5)
        if dx < -1.0 and y < 13:
            return pal.c("cream", 5 if (dhash(x, y, 121) & 1) else 6)
        if dx < 4.0 and y < 15:
            return pal.c("cream", 4)
        return pal.c("cedar", 4 if y < 16 else 3)

    cv.fill_poly(frill_pts, _frill_col)

    # 9 triangular epoccipital border ossifications/spikes around the scalloped frill crest
    for sx, sy, ox, oy in (
        (11, 12, -2, 0), (12, 8, -2, -1), (15, 5, -1, -2), (19, 3, 0, -2),
        (24, 3, 0, -2), (28, 3, 0, -2), (32, 5, 1, -2), (35, 8, 2, -1), (36, 12, 2, 0),
    ):
        cv.px(sx + ox, sy + oy, pal.c("cream", 6 if sx <= 28 else 5))
        cv.px(sx + ox, sy + oy + 1, pal.c("cream", 0))
        cv.px(sx + (1 if ox >= 0 else -1), sy, pal.c("cream", 4))

    # Projecting Triceratops facial skull, deep eye sockets & hooked rostral beak (y=14..30)
    snout_pts = [(16, 14), (31, 14), (29, 22), (26, 28), (23.5, 30), (21, 28), (18, 22)]

    def _snout_col(x: int, y: int) -> RGBA:
        dx = x - 23.5
        if y >= 29 or (y >= 22 and abs(dx) >= (30.5 - y) * 0.85):
            return pal.c("cream", 0)
        if y >= 24:
            return pal.c("cream", 5 if y < 27 else 4) if abs(dx) <= 1.2 else pal.c("cedar", 3 if dx < 0 else 2)
        if abs(dx) <= 1.5:
            return pal.c("cream", 6 if y < 20 else 5)
        return pal.c("cream", 4 if dx < 0 else 3)

    cv.fill_poly(snout_pts, _snout_col)

    for ex in (18, 28):
        cv.rect(ex, 16, ex + 1, 18, pal.c("kuro", 1))
        cv.px(ex, 15, pal.c("cream", 5))

    # TWO MASSIVE PROJECTING BROW HORNS arcing boldly up & outward from brow (y=15 -> y=2)!
    for side in (-1, 1):
        if side < 0:
            h_poly = [(17, 15), (20, 14), (14, 7), (10, 2), (9, 3), (13, 9)]
        else:
            h_poly = [(30, 15), (27, 14), (33, 7), (37, 2), (38, 3), (34, 9)]

        def _brow_horn(x: int, y: int, s=side) -> RGBA:
            if y <= 3:
                return pal.c("white", 6)
            return pal.c("cream", 6 if (y < 9 or s < 0) else 5)

        # Dark 1px drop contour around the horn so it pops sharply off the frill & axe!
        cv.fill_poly([(px, py + 1) for px, py in h_poly], lambda _x, _y: pal.c("wood", 0))
        cv.fill_poly([(px - side, py) for px, py in h_poly], lambda _x, _y: pal.c("wood", 0))
        cv.fill_poly(h_poly, _brow_horn)

    # Stout central projecting NASAL HORN with crisp dark shadow collar (x=21..26, y=17..24)
    cv.fill_poly([(21, 24), (26, 24), (25, 17), (22, 17)], lambda _x, _y: pal.c("wood", 0))
    cv.fill_poly(
        [(22, 23), (25, 23), (24, 18), (23, 18)],
        lambda x, y: pal.c("white", 6) if y <= 19 else pal.c("cream", 6 if x <= 23 else 4),
    )


def build_trophy_shield_mount(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_plaque_and_crossed_obsidian_axes(cv, pal)
    _draw_triceratops_frill_shield(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. pr-f18-in-amber-treasure-coffer.png (3x2 = 48x32px, type: "furniture")
#    Ironwood & Mammoth-Ivory Banded Clan Hoard Chest overflowing with golden
#    amber, pearls & shark-tooth necklaces.
# ===========================================================================


def _draw_coffer_body_and_open_lid(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Grounded carved tusk-foot ironwood chest body and raised mammoth-ivory banded lid."""
    # Grounded 2-step floor contact shadow under coffer + spilled floor gems
    cv.ground_shadow(23.5, 27.5, 19.5, 3.4, pal)
    cv.ground_shadow(39.0, 27.5, 5.0, 2.2, pal)

    # 1. Raised arched open lid at back (x=7..39, y=2..13) tilted open ~65 deg in 3/4 view
    lid_pts = [(9, 2), (37, 2), (39, 7), (39, 13), (7, 13), (7, 7)]

    def _lid_col(x: int, y: int) -> RGBA:
        if y == 2 or x in (7, 39):
            return pal.c("darkwood", 0)
        # Exterior curved top of open lid visible along y=3..6
        if y <= 6:
            # 3 mammoth-ivory arched ribs across lid exterior (x=8..10, 22..24, 36..38)
            if x in (8, 9, 22, 23, 24, 36, 37):
                return pal.c("cream", 6 if y <= 4 else 4)
            return pal.c("wood", 4 if y <= 4 else 3)
        # Crimson-ochre rawhide-lined recessed interior underside of lid (y=7..12)
        if y == 7:
            return pal.c("cream", 4)  # inner ivory rim molding
        if x in (8, 9, 37, 38):
            return pal.c("cream", 3)
        return pal.c("brick", 2 if y < 10 else 1)

    cv.fill_poly(lid_pts, _lid_col)
    # Bone rivets along top lid ribs
    for rx in (9, 23, 37):
        cv.px(rx, 3, pal.c("white", 6))
        cv.px(rx, 5, pal.c("cream", 2))

    # 2. Main lower chest box front & 3/4 rim (x=6..40, y=13..27)
    for y in range(13, 28):
        for x in range(6, 41):
            if x in (6, 40) or y == 27:
                cv.px(x, y, pal.c("darkwood", 0))
                continue
            # Mammoth-ivory vertical strapping bands on left (7..9), center (22..24), right (37..39)
            in_band = (7 <= x <= 9) or (22 <= x <= 24) or (37 <= x <= 39)
            if y in (15, 16):
                # Thick bleached mammoth-ivory front lip molding of lower chest!
                cv.px(x, y, pal.c("cream", 6 if (y == 15 and x < 33) else 4))
            elif in_band and y >= 16:
                # Incised geometric chevron notches on ivory strapping
                if y in (19, 23) and x in (8, 23, 38):
                    cv.px(x, y, pal.c("cedar", 2))
                elif x in (7, 22, 37):
                    cv.px(x, y, pal.c("cream", 5 if y < 23 else 4))
                else:
                    cv.px(x, y, pal.c("cream", 4 if y < 22 else 3))
            elif y in (20, 24):
                # Horizontal ironwood plank seams
                cv.px(x, y, pal.c("darkwood", 1))
            else:
                h = dhash(x, y, 149)
                sh = -1 if x > 31 else (1 if x < 18 and y < 21 else 0)
                cv.px(x, y, pal.c("darkwood", max(1, min(5, 3 + sh + (1 if h > 160 else 0)))))

    # Carved beast-skull / ivory hasp lock plate on center front of chest (x=20..26, y=16..22)
    for y in range(16, 23):
        for x in range(20, 27):
            if x in (20, 26) or y == 22:
                cv.px(x, y, pal.c("cream", 0))
            elif y == 18 and x in (21, 25):
                cv.px(x, y, pal.c("darkwood", 0))  # carved skull eye holes
            elif y == 20 and x == 23:
                cv.px(x, y, pal.c("darkwood", 1))  # keyhole notch
            else:
                cv.px(x, y, pal.c("cream", 6 if y <= 17 else 4))

    # Four stout carved mammoth-tusk claw feet lifting chest corners (y=26..29)
    for fx in (7, 36):
        for dy in range(26, 30):
            for dx in range(4):
                if dx in (0, 3) or dy == 29:
                    cv.px(fx + dx, dy, pal.c("cream", 0))
                else:
                    cv.px(fx + dx, dy, pal.c("cream", 5 if dx == 1 else 3))


def _draw_overflowing_amber_pearls_and_necklace(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Glowing primeval amber mound, lustrous pearls, turquoise beads & draped shark-tooth necklace."""
    # 1. Base treasure bed filling the open 3/4 chest cavity (x=8..38, y=9..15)
    for y in range(10, 16):
        for x in range(8, 39):
            h = dhash(x, y, 173)
            if h > 175:
                cv.px(x, y, pal.c("orange", 5))
            elif h > 95:
                cv.px(x, y, pal.c("orange", 4))
            elif h > 40:
                cv.px(x, y, pal.c("rooftile", 4))
            else:
                cv.px(x, y, pal.c("orange", 2))

    # 2. Sculpted individual glowing golden-orange primeval AMBER nodules heaped in 3/4 mound!
    amber_nodules = [
        (12.0, 12.5, 2.8, 2.2),
        (17.0, 11.0, 3.2, 2.5),
        (23.0, 10.2, 3.6, 2.7),
        (29.0, 11.2, 3.3, 2.5),
        (34.5, 12.5, 2.9, 2.2),
        (15.0, 13.8, 2.6, 2.0),
        (21.0, 13.5, 3.0, 2.2),
        (27.0, 13.8, 2.9, 2.1),
        (32.0, 14.0, 2.5, 1.9),
    ]
    for acx, acy, arx, ary in amber_nodules:
        def _amber_col(x: int, y: int, nx: float, ny: float) -> RGBA:
            r2 = nx * nx + ny * ny
            if r2 > 0.82:
                return pal.c("orange", 1)
            # Translucent honey-gold core + crisp upper-left gem specular glint!
            if -0.55 <= nx <= -0.15 and -0.55 <= ny <= -0.15:
                return pal.c("cream", 6)
            if nx + ny < -0.15:
                return pal.c("orange", 5)
            if nx + ny < 0.35:
                return pal.c("rooftile", 5)
            return pal.c("orange", 3)

        cv.fill_ellipse(acx, acy, arx, ary, _amber_col)

    # 3. Giant lustrous river/sea PEARLS & turquoise-jadeite trade beads nestled in the amber
    pearls = [(10, 13), (14, 11), (19, 12), (25, 11), (31, 12), (36, 13), (24, 14)]
    for px_p, py_p in pearls:
        cv.rect(px_p - 1, py_p - 1, px_p + 1, py_p + 1, pal.c("kinari", 3))
        cv.px(px_p - 1, py_p - 1, pal.c("white", 6))
        cv.px(px_p, py_p - 1, pal.c("white", 5))
        cv.px(px_p, py_p, pal.c("kinari", 5))
        cv.px(px_p + 1, py_p + 1, pal.c("kinari", 1))

    # Turquoise-emerald trade beads for prehistoric color richness
    for tx, ty in ((16, 14), (28, 12), (33, 11)):
        cv.px(tx, ty, pal.c("foliage", 6))
        cv.px(tx + 1, ty, pal.c("teal", 4))
        cv.px(tx, ty + 1, pal.c("teal", 2))

    # 4. Dramatic SHARK-TOOTH & AMBER NECKLACE draped out over the front-left ivory rim (x=10..21, y=14..24)!
    cord_pts = [(11, 14), (11, 17), (13, 20), (16, 21), (19, 19), (20, 15)]
    for i in range(len(cord_pts) - 1):
        x0, y0 = cord_pts[i]
        x1, y1 = cord_pts[i + 1]
        cv.line(x0, y0, x1, y1 + 1, pal.c("darkwood", 0))  # cast shadow on chest planks
        cv.line(x0, y0, x1, y1, pal.c("red", 4))

    # 4 sharp white triangular fossil/shark teeth hanging along the draped red-sinew necklace
    teeth = [(11, 18), (13, 21), (16, 22), (19, 20)]
    for tx, ty in teeth:
        cv.px(tx, ty - 1, pal.c("orange", 5))  # golden amber spacer bead
        cv.px(tx - 1, ty, pal.c("white", 6))
        cv.px(tx, ty, pal.c("cream", 5))
        cv.px(tx + 1, ty, pal.c("cream", 3))
        cv.px(tx, ty + 1, pal.c("white", 6))
        cv.px(tx, ty + 2, pal.c("darkwood", 0))

    # 5. Spilled treasure cluster on cave floor at front-right (x=36..43, y=24..29)
    def _spilled_amber(x: int, y: int, nx: float, ny: float) -> RGBA:
        if nx * nx + ny * ny > 0.80:
            return pal.c("orange", 0)
        if nx < -0.15 and ny < 0.0:
            return pal.c("cream", 6)
        return pal.c("orange", 5 if nx < 0.2 else 3)

    cv.fill_ellipse(39.0, 26.5, 2.6, 1.9, _spilled_amber)
    # Two spilled white pearls beside the amber nugget
    for spx, spy in ((36, 27), (42, 27)):
        cv.px(spx, spy - 1, pal.c("white", 6))
        cv.px(spx + 1, spy - 1, pal.c("kinari", 4))
        cv.px(spx, spy, pal.c("kinari", 2))
        cv.px(spx + 1, spy, pal.c("kinari", 0))


def build_amber_treasure_coffer(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_coffer_body_and_open_lid(cv, pal)
    _draw_overflowing_amber_pearls_and_necklace(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pr-f18-in-hide-backstrap-loom.png", (48, 48), build_hide_backstrap_loom),
    ("pr-f18-in-pottery-shaping-bench.png", (64, 48), build_pottery_shaping_bench),
    ("pr-f18-in-skull-chandelier-rack.png", (48, 48), build_skull_chandelier_rack),
    ("pr-f18-in-bone-cradle-crib.png", (48, 32), build_bone_cradle_crib),
    ("pr-f18-in-trophy-shield-mount.png", (48, 32), build_trophy_shield_mount),
    ("pr-f18-in-amber-treasure-coffer.png", (48, 32), build_amber_treasure_coffer),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f28_prehistoric_interiors_c_") as tmp:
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
            print(f"F28 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F28 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F28 Prehistoric Indoor Pottery, Weaving & Cave Dwelling Furniture C (6 PNGs)"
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
        help="Locked JSON palette path (prehistoric.json)",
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
