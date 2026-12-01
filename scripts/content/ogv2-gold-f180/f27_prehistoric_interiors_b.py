#!/usr/bin/env python3
"""F27 — Authentic object-gen-v2 Gold Standard Prehistoric Indoor Shaman, Herbalist & Craft Furniture B.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `prehistoric`:
  1. pr-f18-in-shaman-totem-altar.png     (4x3 = 64x48px, type: "furniture")
     Indoor Shaman Bone-and-Basalt Spirit Altar topped with glowing turquoise &
     amber crystals, horned beast skull offering bowl & burning sage smoke.
  2. pr-f18-in-herbal-mortar-bench.png    (4x3 = 64x48px, type: "furniture")
     Medicine-Woman Split-Log Workbench with basalt mortar & pestle, colorful
     crushed red/ochre/emerald pigment bowls & dried herb sheaves.
  3. pr-f18-in-clay-jar-storage-rack.png  (4x3 = 64x48px, type: "furniture")
     Lashed-Bamboo Two-Tier Shelf packed with red-ochre painted storage
     amphoras, woven reed baskets & cured gourds.
  4. pr-f18-in-bone-weapon-workbench.png  (4x3 = 64x48px, type: "furniture")
     Flint-Smith's Hewn Timber Bench with glossy obsidian spearheads, sinew
     spools, branched antler drills & wet slate whetstone slab.
  5. pr-f18-in-dino-egg-incubator.png     (3x3 = 48x48px, type: "furniture")
     Warm Geothermal Ember-Sand Stone Basin cradling 3 mottled dinosaur eggs
     tucked under plush cave-bear fur wraps.
  6. pr-f18-in-saber-pelt-floor-rug.png   (4x3 = 64x48px, type: "furniture")
     Flat 3/4 Striped Saber-Tooth Tiger Full Pelt Floor Rug with curved
     bleached ivory fangs, splayed claws & stitched hide backing (hang: false).

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/prehistoric.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric tribal motifs only).
  - Material-colored [0] ramp contours (`stone[0]`, `wood[0]`, `kuro[0]`,
    `cream[0]`, `aka[0]`, `cha[0]`, `straw[0]`, `midori[0]`).
  - Generous 3/4 top planes (30-45% top visibility) + grounded 2-tone shadows.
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
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/stone/fur texture."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around prehistoric.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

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
        color: RGBA,
        *,
        only_empty: bool = False,
    ) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        color: RGBA,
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
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, color, only_empty=only_empty)

    def contact_shadow(
        self,
        x0: int,
        x1: int,
        y_center: int,
        half_h: int,
        outer_col: RGBA,
        inner_col: RGBA,
    ) -> None:
        """Grounded 2-tone elliptical/stadium contact shadow shifted +1px SE."""
        cx = (x0 + x1) / 2.0 + 0.5
        rx = (x1 - x0) / 2.0
        self.fill_ellipse(cx, y_center, rx, half_h, outer_col, only_empty=True)
        self.fill_ellipse(cx, y_center, max(2.0, rx - 3.0), max(1.0, half_h - 1.0), inner_col, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# Sprite 1: pr-f18-in-shaman-totem-altar.png (4x3 = 64x48px, furniture)
# Indoor Shaman Bone-and-Basalt Spirit Altar topped with glowing turquoise &
# amber crystals, horned skull bowl & burning sage smoke.
# ===========================================================================


def _draw_altar_basalt_plinth_and_runner(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the stepped basalt plinth, petroglyph front face, 3/4 slab & ochre hide runner."""
    cv.contact_shadow(4, 60, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Stepped lower basalt foundation (y=39..44, x=6..57)
    cv.rect(6, 39, 57, 43, pal.c("stone", 1))
    cv.hline(7, 56, 39, pal.c("stone", 3))
    cv.hline(6, 57, 44, pal.c("stone", 0))
    cv.vline(6, 39, 43, pal.c("stone", 0))
    cv.vline(57, 39, 43, pal.c("stone", 0))
    for bx in (16, 26, 37, 47):
        cv.vline(bx, 39, 43, pal.c("stone", 0))
        cv.px(bx + 1, 40, pal.c("stone", 3))

    # Main vertical basalt altar body (y=25..38, x=8..55)
    for y in range(25, 39):
        for x in range(8, 56):
            h = dhash(x, y, 11)
            sh = 2 if y < 31 else 1
            if h < 42 and y < 35:
                sh += 1
            elif h > 218:
                sh = max(1, sh - 1)
            if x < 14:
                sh = min(4, sh + 1)
            elif x > 49:
                sh = max(1, sh - 1)
            cv.px(x, y, pal.c("stone", sh))

    # Vertical columnar basalt joint seams + recessed spirit niches on left/right faces
    for seam_x in (19, 44):
        cv.vline(seam_x, 25, 38, pal.c("stone", 0))
        cv.vline(seam_x + 1, 26, 37, pal.c("stone", 3))
    cv.vline(8, 25, 38, pal.c("stone", 0))
    cv.vline(55, 25, 38, pal.c("stone", 0))

    # Left & right carved petroglyph sun-spiral medallions in red-ochre & cream
    for cx in (14, 49):
        cv.rect(cx - 3, 28, cx + 3, 35, pal.c("pavement", 0))
        cv.hline(cx - 2, cx + 2, 28, pal.c("stone", 0))
        cv.hline(cx - 2, cx + 2, 35, pal.c("stone", 3))
        cv.fill_ellipse(cx, 31.5, 2.4, 2.4, pal.c("aka", 3))
        cv.px(cx, 31, pal.c("teal", 4))
        cv.px(cx - 1, 31, pal.c("cream", 4))
        cv.px(cx + 1, 32, pal.c("orange", 4))
        cv.px(cx, 29, pal.c("aka", 5))
        cv.px(cx, 34, pal.c("aka", 4))

    # Overhanging 3/4 horizontal basalt slab top (y=14..24, 11px deep!)
    slab_pts = [(9, 14), (54, 14), (58, 22), (5, 22)]
    cv.fill_polygon(slab_pts, pal.c("stone", 3))
    for y in range(15, 22):
        x_left = int(9 - (y - 14) * 0.5)
        x_right = int(54 + (y - 14) * 0.5)
        for x in range(x_left + 1, x_right):
            h = dhash(x, y, 17)
            tone = 4 if (x + y < 56 and h < 165) else 3
            if y == 15 and x < 48:
                tone = 5
            elif h > 235:
                tone = 2
            cv.px(x, y, pal.c("stone", tone))

    # Slab front bevel & stone contour (y=22..25)
    cv.hline(9, 54, 14, pal.c("stone", 0))
    cv.line(9, 14, 5, 22, pal.c("stone", 0))
    cv.line(54, 14, 58, 22, pal.c("stone", 0))
    cv.hline(6, 57, 22, pal.c("stone", 5))
    cv.rect(5, 23, 58, 24, pal.c("stone", 2))
    cv.hline(5, 58, 25, pal.c("stone", 0))
    cv.vline(5, 22, 25, pal.c("stone", 0))
    cv.vline(58, 22, 25, pal.c("stone", 0))
    for chip_x in (15, 28, 41, 51):
        cv.px(chip_x, 23, pal.c("stone", 0))
        cv.px(chip_x + 1, 23, pal.c("stone", 4))

    # Ceremonial Red-Ochre & Mammoth-Hide Altar Runner draped across center (x=22..41, y=15..42)
    for y in range(15, 23):
        cv.hline(23, 40, y, pal.c("aka", 4 if y < 20 else 3))
        cv.px(23, y, pal.c("aka", 1))
        cv.px(40, y, pal.c("aka", 1))
        cv.px(24, y, pal.c("cream", 4))
        cv.px(39, y, pal.c("cream", 3))
    for y in range(23, 41):
        sh = 3 if y < 32 else 2
        if y in (23, 24):
            sh = 4
        cv.hline(22, 41, y, pal.c("aka", sh))
        cv.px(22, y, pal.c("aka", 0))
        cv.px(41, y, pal.c("aka", 0))
        cv.px(23, y, pal.c("cream", 4 if y % 2 == 0 else 3))
        cv.px(40, y, pal.c("cream", 3 if y % 2 == 0 else 2))

    # Geometric diamond spirit-eye motif woven on front runner (zero letters!)
    cx, cy = 31, 32
    for dy in range(-4, 5):
        span = 4 - abs(dy)
        cv.hline(cx - span, cx + span, cy + dy, pal.c("cream", 4))
    for dy in range(-2, 3):
        span = 2 - abs(dy)
        cv.hline(cx - span, cx + span, cy + dy, pal.c("teal", 3))
    cv.px(cx, cy, pal.c("teal", 5))
    cv.px(cx - 1, cy, pal.c("orange", 4))
    cv.px(cx + 1, cy, pal.c("orange", 4))

    # Tassel fringe & bone beads at bottom of runner (y=41..43)
    for x in range(23, 41):
        if x % 2 == 1:
            cv.px(x, 41, pal.c("cream", 5))
            cv.px(x, 42, pal.c("orange", 4))
            cv.px(x, 43, pal.c("aka", 0))
        else:
            cv.px(x, 41, pal.c("aka", 1))


def _draw_altar_bone_totems_crystals_and_skull(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Adds flanking mammoth-tusk totems, glowing turquoise/amber crystals & horned skull sage bowl."""
    # Flanking sweeping Mammoth Tusk / Rib Totem Pillars on left & right corners
    for side, base_x, dir_s in (("L", 8, -1), ("R", 55, 1)):
        for dy in range(0, 31):
            y = 41 - dy
            curve = int(round(math.sin(dy / 30.0 * math.pi * 0.85) * 2.6)) * dir_s
            tx = base_x + curve
            w = 3 if dy < 18 else (2 if dy < 26 else 1)
            x0 = tx - (w // 2)
            x1 = x0 + w - 1
            cv.px(x0 - 1, y, pal.c("cream", 0))
            cv.px(x1 + 1, y, pal.c("cream", 0))
            for x in range(x0, x1 + 1):
                tone = 5 if (x == x0 and side == "L") or dy > 22 else (4 if x == x0 else 3)
                if dy < 5:
                    tone = max(2, tone - 1)
                cv.px(x, y, pal.c("cream", tone))
            # Sinew lashings & ochre stripes on tusks
            if dy in (7, 8, 16, 17, 24):
                cv.hline(x0, x1, y, pal.c("cha", 2 if dy % 2 == 0 else 4))
            elif dy in (12, 21):
                cv.hline(x0, x1, y, pal.c("aka", 4))
        # Tip contour & hanging turquoise feather fetish under tusk curve
        tip_x = base_x + int(round(math.sin(0.85 * math.pi) * 2.6)) * dir_s
        cv.px(tip_x, 10, pal.c("cream", 6))
        cv.px(tip_x, 9, pal.c("cream", 0))
        fx = base_x + 2 * dir_s
        cv.vline(fx, 19, 25, pal.c("cha", 1))
        cv.px(fx, 23, pal.c("teal", 4))
        cv.px(fx, 24, pal.c("teal", 5))
        cv.px(fx, 26, pal.c("orange", 4))
        cv.px(fx, 27, pal.c("aka", 3))

    # Left Top Prop: Cluster of Glowing Turquoise Spirit Crystals (x=11..21, y=5..20)
    cv.fill_ellipse(16, 19, 5.2, 2.2, pal.c("stone", 1))
    turq_shards = [
        # (x0, x1, y_top, y_bot, slant)
        (11, 14, 10, 19, 0),
        (14, 18, 5, 20, 0),
        (18, 21, 9, 19, 0),
    ]
    for x0, x1, yt, yb, slant in turq_shards:
        xm = (x0 + x1) // 2
        pts = [(xm + slant, yt), (x1, yt + 2), (x1, yb), (x0, yb), (x0, yt + 2)]
        cv.fill_polygon(pts, pal.c("teal", 3))
        for y in range(yt + 2, yb):
            cv.px(x0, y, pal.c("teal", 0))
            cv.px(x1, y, pal.c("teal", 0))
            if x0 + 1 <= xm:
                cv.px(x0 + 1, y, pal.c("foliage", 6 if y < yt + 6 else 5))
            if xm < x1:
                cv.px(x1 - 1, y, pal.c("teal", 2 if y > yt + 5 else 4))
        cv.hline(xm, xm + (1 if x1 - x0 >= 4 else 0), yt, pal.c("teal", 0))
        cv.px(xm, yt + 1, pal.c("white", 6))
        cv.px(xm, yt + 2, pal.c("teal", 5))
        cv.hline(x0 + 1, x1 - 1, yb, pal.c("teal", 1))

    # Right Top Prop: Cluster of Glowing Warm Amber Crystals + Tallow Skull-Cup (x=42..52, y=6..20)
    cv.fill_ellipse(47, 19, 5.0, 2.0, pal.c("stone", 1))
    amber_shards = [
        (43, 46, 10, 19, 0),
        (46, 50, 6, 20, 0),
        (49, 52, 11, 19, 0),
    ]
    for x0, x1, yt, yb, slant in amber_shards:
        xm = (x0 + x1) // 2
        pts = [(xm + slant, yt), (x1, yt + 2), (x1, yb), (x0, yb), (x0, yt + 2)]
        cv.fill_polygon(pts, pal.c("orange", 3))
        for y in range(yt + 2, yb):
            cv.px(x0, y, pal.c("orange", 0))
            cv.px(x1, y, pal.c("orange", 0))
            if x0 + 1 <= xm:
                cv.px(x0 + 1, y, pal.c("orange", 5 if y < yt + 6 else 4))
            if xm < x1:
                cv.px(x1 - 1, y, pal.c("orange", 2))
        cv.hline(xm, xm + (1 if x1 - x0 >= 4 else 0), yt, pal.c("orange", 0))
        cv.px(xm, yt + 1, pal.c("yellow", 5))
        cv.px(xm, yt + 2, pal.c("rooftile", 6))
        cv.hline(x0 + 1, x1 - 1, yb, pal.c("orange", 1))

    # Center Top Prop: Horned Beast Skull Offering Bowl (x=21..42, y=8..21)
    cv.fill_ellipse(31.5, 20.5, 6.5, 2.2, pal.c("aka", 1))
    # Sweeping curved ram/aurochs horns left & right of skull
    for sgn in (-1, 1):
        for step in range(9):
            hx = int(round(31.5 + sgn * (5 + step * 0.95)))
            hy = int(round(14 - math.sin(step / 8.0 * math.pi) * 4.2))
            cv.px(hx, hy - 1, pal.c("cha", 0))
            cv.px(hx, hy, pal.c("cha", 5 if step % 2 == 0 else 3))
            cv.px(hx, hy + 1, pal.c("cha", 2))
            cv.px(hx, hy + 2, pal.c("cha", 0))
        tip_hx = int(round(31.5 + sgn * 13.5))
        cv.px(tip_hx, 12, pal.c("cream", 5))
        cv.px(tip_hx + sgn, 11, pal.c("cha", 0))

    # Bleached cranium bowl & snout
    cv.fill_ellipse(31.5, 16.0, 5.8, 4.2, pal.c("cream", 4))
    cv.fill_ellipse(31.5, 15.2, 4.8, 3.2, pal.c("cream", 5))
    # Skull contour & nasal/zygomatic bone sculpting
    for a_deg in range(0, 360, 12):
        rad = math.radians(a_deg)
        ox = int(round(31.5 + math.cos(rad) * 6.0))
        oy = int(round(16.0 + math.sin(rad) * 4.4))
        cv.px(ox, oy, pal.c("cream", 0))
    # Snout & upper teeth resting forward over runner edge
    cv.rect(29, 19, 34, 21, pal.c("cream", 4))
    cv.px(28, 20, pal.c("cream", 0))
    cv.px(35, 20, pal.c("cream", 0))
    for tx in (29, 31, 33, 34):
        cv.px(tx, 21, pal.c("cream", 6))
        cv.px(tx, 22, pal.c("cream", 0))
    # Hollow dark eye sockets with mystic turquoise inner glint
    cv.rect(27, 16, 29, 17, pal.c("ink", 0))
    cv.rect(34, 16, 36, 17, pal.c("ink", 0))
    cv.px(28, 16, pal.c("teal", 4))
    cv.px(35, 16, pal.c("teal", 4))
    cv.vline(31, 17, 19, pal.c("straw", 2))

    # Open skull-cap offering bowl filled with burning sacred sage bundle & embers
    cv.fill_ellipse(31.5, 13.0, 4.2, 2.0, pal.c("soil", 0))
    cv.fill_ellipse(31.5, 13.0, 3.3, 1.4, pal.c("moss", 2))
    cv.px(29, 13, pal.c("moss", 4))
    cv.px(30, 12, pal.c("foliage", 5))
    cv.px(33, 13, pal.c("moss", 4))
    # Glowing sage ember heart
    cv.px(31, 13, pal.c("red", 4))
    cv.px(32, 13, pal.c("orange", 5))
    cv.px(31, 12, pal.c("yellow", 5))

    # Curling aromatic sage smoke ribbon rising smoothly above bowl (y=1..11)
    smoke_pts = [
        (31, 11, "moss", 4), (32, 11, "coolwhite", 4),
        (30, 10, "moss", 4), (31, 10, "coolwhite", 5),
        (30, 9, "coolwhite", 5), (31, 9, "moss", 4),
        (31, 8, "coolwhite", 4), (32, 8, "teal", 4),
        (32, 7, "coolwhite", 5), (33, 7, "moss", 4),
        (31, 6, "moss", 4), (32, 6, "coolwhite", 4),
        (30, 5, "coolwhite", 5), (31, 5, "teal", 5),
        (30, 4, "moss", 4), (31, 4, "coolwhite", 4),
        (31, 3, "coolwhite", 5), (32, 3, "moss", 3),
        (32, 2, "coolwhite", 4), (31, 1, "coolwhite", 3),
    ]
    for sx, sy, sr, si in smoke_pts:
        cv.px(sx, sy, pal.c(sr, si))


def build_shaman_totem_altar(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_altar_basalt_plinth_and_runner(cv, pal)
    _draw_altar_bone_totems_crystals_and_skull(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 2: pr-f18-in-herbal-mortar-bench.png (4x3 = 64x48px, furniture)
# Medicine-Woman Log Workbench with basalt mortar & pestle, colorful crushed
# red/ochre/emerald pigment bowls & dried herb sheaves.
# ===========================================================================


def _draw_herbal_log_bench_and_undershelf(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the split-log medicine bench, bark legs, lashed apron & herb under-shelf."""
    cv.contact_shadow(4, 60, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Rear rustic sapling herb-rail posts & crossbar (y=6..16, x=9..54)
    for px_post in (10, 53):
        cv.rect(px_post, 6, px_post + 2, 16, pal.c("wood", 2))
        cv.vline(px_post - 1, 7, 16, pal.c("wood", 0))
        cv.vline(px_post + 3, 7, 16, pal.c("wood", 0))
        cv.vline(px_post + 1, 7, 15, pal.c("wood", 4))
        cv.hline(px_post, px_post + 2, 6, pal.c("wood", 0))
    cv.rect(9, 8, 54, 10, pal.c("cedar", 3))
    cv.hline(9, 54, 8, pal.c("wood", 0))
    cv.hline(9, 54, 9, pal.c("cedar", 5))
    cv.hline(9, 54, 10, pal.c("wood", 1))
    # Sinew lashings on rail joints
    for lx in (10, 11, 53, 54):
        cv.px(lx, 8, pal.c("straw", 4))
        cv.px(lx, 9, pal.c("straw", 3))
        cv.px(lx, 10, pal.c("straw", 2))

    # Hanging inverted herb bundles & mini medicine gourd on left/right of back rail
    for hx, leaf_r, tip_r in ((16, "midori", "pink"), (22, "foliage", "orange"), (47, "green", "yellow")):
        cv.px(hx, 10, pal.c("straw", 4))
        cv.px(hx, 11, pal.c("straw", 3))
        for dy in range(12, 16):
            cv.px(hx - 1, dy, pal.c(leaf_r, 2))
            cv.px(hx, dy, pal.c(leaf_r, 4))
            cv.px(hx + 1, dy, pal.c(leaf_r, 3))
        cv.px(hx - 1, 15, pal.c(tip_r, 4))
        cv.px(hx + 1, 15, pal.c(tip_r, 5))

    # Under-bench dark recess & woven bark stretcher shelf (y=28..42, x=11..52)
    cv.rect(12, 28, 51, 40, pal.c("darkwood", 1))
    cv.rect(12, 36, 51, 39, pal.c("wood", 2))
    cv.hline(12, 51, 36, pal.c("cedar", 4))
    cv.hline(12, 51, 40, pal.c("wood", 0))

    # Dried herb sheaves & stoppered clay medicine pots stored on lower shelf
    # Left lower: 2 stoppered clay medicine jars
    for jx, jcol in ((16, "aka"), (23, "rooftile")):
        cv.fill_ellipse(jx, 34.5, 2.8, 3.0, pal.c(jcol, 3))
        cv.px(jx - 1, 33, pal.c(jcol, 5))
        cv.hline(jx - 1, jx + 1, 31, pal.c("straw", 4))
        cv.hline(jx - 2, jx + 2, 37, pal.c(jcol, 0))
    # Right lower: stacked dried herb sheaves tied with twine
    for sy, hr in ((33, "moss"), (35, "midori")):
        cv.hline(30, 46, sy, pal.c(hr, 3))
        cv.hline(31, 44, sy - 1, pal.c(hr, 4))
    cv.vline(37, 32, 36, pal.c("straw", 4))
    cv.vline(38, 32, 36, pal.c("straw", 2))
    for fx in (45, 47, 48):
        cv.px(fx, 33, pal.c("pink", 4))
        cv.px(fx, 35, pal.c("orange", 4))

    # Thick barked split-log front & rear legs (x=7..13 and x=50..56, y=27..44)
    for lx in (7, 50):
        cv.rect(lx, 27, lx + 6, 43, pal.c("wood", 2))
        cv.vline(lx, 27, 43, pal.c("wood", 0))
        cv.vline(lx + 6, 27, 43, pal.c("wood", 0))
        cv.hline(lx, lx + 6, 44, pal.c("wood", 0))
        for y in range(28, 43):
            cv.px(lx + 1, y, pal.c("wood", 4 if y % 3 != 0 else 3))
            cv.px(lx + 2, y, pal.c("cedar", 4 if (y + lx) % 4 != 0 else 2))
            cv.px(lx + 4, y, pal.c("wood", 1))
            cv.px(lx + 5, y, pal.c("darkwood", 2))
        # Rawhide cross-lashing around leg top
        cv.hline(lx + 1, lx + 5, 29, pal.c("straw", 3))
        cv.hline(lx + 1, lx + 5, 30, pal.c("cha", 4))

    # Generous 3/4 Split-Log Slab Tabletop (y=14..27, x=5..58 — 13px top plane + rounded bark edge)
    top_pts = [(8, 14), (55, 14), (59, 24), (4, 24)]
    cv.fill_polygon(top_pts, pal.c("cedar", 4))
    for y in range(15, 24):
        xl = int(8 - (y - 14) * 0.4)
        xr = int(55 + (y - 14) * 0.4)
        for x in range(xl + 1, xr):
            h = dhash(x // 3, y, 29)
            sh = 4
            if y in (15, 16) and x < 50:
                sh = 5
            elif (y in (18, 21) and h < 95) or h < 35:
                sh = 3
            elif h > 215:
                sh = 5
            cv.px(x, y, pal.c("cedar", sh))

    # Rounded split-log bark front apron & heartwood end-grain highlights (y=24..27)
    cv.hline(8, 55, 14, pal.c("wood", 0))
    cv.line(8, 14, 4, 24, pal.c("wood", 0))
    cv.line(55, 14, 59, 24, pal.c("wood", 0))
    cv.hline(5, 58, 24, pal.c("cedar", 6))
    cv.rect(5, 25, 58, 26, pal.c("wood", 3))
    for x in range(6, 58):
        if dhash(x, 25, 31) < 90:
            cv.px(x, 25, pal.c("wood", 4))
            cv.px(x, 26, pal.c("wood", 1))
    cv.hline(5, 58, 27, pal.c("wood", 0))
    cv.vline(4, 24, 26, pal.c("wood", 0))
    cv.vline(59, 24, 26, pal.c("wood", 0))


def _draw_mortar_pigment_bowls_and_sheaves(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draws heavy basalt mortar & pestle, 3 vivid crushed pigment bowls & fresh herb sheaf."""
    # 1) Left-Center: Heavy Carved Basalt Mortar & Angled Pestle (x=9..23, y=10..23)
    cv.fill_ellipse(15.5, 22.0, 6.2, 2.2, pal.c("wood", 1))
    # Mortar stone body
    cv.fill_ellipse(15.0, 19.5, 5.8, 3.8, pal.c("stone", 2))
    cv.fill_ellipse(15.0, 17.2, 5.8, 2.8, pal.c("stone", 4))
    for a_deg in range(0, 360, 10):
        rad = math.radians(a_deg)
        ox = int(round(15.0 + math.cos(rad) * 6.0))
        oy = int(round(18.6 + math.sin(rad) * 4.2))
        if oy >= 15:
            cv.px(ox, oy, pal.c("stone", 0))
    # Mortar inner basin & crushed bright emerald herbal paste
    cv.fill_ellipse(15.0, 17.0, 4.0, 1.8, pal.c("stone", 1))
    cv.fill_ellipse(15.0, 17.3, 3.2, 1.2, pal.c("foliage", 4))
    cv.px(14, 17, pal.c("foliage", 6))
    cv.px(16, 17, pal.c("green", 4))
    cv.hline(12, 18, 21, pal.c("stone", 1))
    cv.px(11, 18, pal.c("stone", 5))
    cv.px(12, 19, pal.c("stone", 4))

    # Heavy basalt/bone pestle leaning diagonally out to upper-right (15,17 -> 21,10)
    cv.line(14, 17, 20, 10, pal.c("stone", 0))
    cv.line(16, 17, 22, 11, pal.c("stone", 0))
    cv.line(15, 17, 21, 10, pal.c("stone", 5))
    cv.line(15, 18, 21, 11, pal.c("stone", 3))
    cv.px(21, 10, pal.c("stone", 6))
    cv.px(20, 9, pal.c("stone", 0))
    cv.px(22, 10, pal.c("stone", 0))

    # 2) Center Trio of Shallow Earthenware Bowls with Vivid Crushed Pigments
    # (cx, cy, powder_ramp, hi_ramp)
    bowls = [
        (28.5, 17.5, "red", "aka"),        # Crushed Cinnabar / Red-Ochre
        (38.5, 17.0, "orange", "yellow"),  # Golden Ochre / Amber Turmeric
        (33.5, 22.0, "foliage", "green"),  # Crushed Malachite / Emerald Fern
    ]
    for bcx, bcy, p_ramp, hi_ramp in bowls:
        cv.fill_ellipse(bcx + 0.5, bcy + 1.8, 4.4, 1.8, pal.c("wood", 1))
        # Terracotta/wood bowl rim & exterior
        cv.fill_ellipse(bcx, bcy + 0.7, 4.2, 2.1, pal.c("cha", 2))
        cv.fill_ellipse(bcx, bcy, 4.2, 1.8, pal.c("cha", 5))
        for dx in range(-4, 5):
            cv.px(int(round(bcx + dx)), int(round(bcy + 2.2)), pal.c("wood", 0))
        cv.px(int(round(bcx - 4)), int(round(bcy)), pal.c("wood", 0))
        cv.px(int(round(bcx + 4)), int(round(bcy)), pal.c("wood", 0))
        # Conical heap of vivid crushed pigment rising above bowl rim
        cv.fill_ellipse(bcx, bcy - 0.2, 3.1, 1.3, pal.c(p_ramp, 3))
        cv.fill_ellipse(bcx - 0.3, bcy - 0.8, 2.2, 1.1, pal.c(p_ramp, 4))
        cv.px(int(round(bcx - 1)), int(round(bcy - 1)), pal.c(hi_ramp, 5))
        cv.px(int(round(bcx)), int(round(bcy - 2)), pal.c(p_ramp, 5))
        cv.px(int(round(bcx + 1)), int(round(bcy - 1)), pal.c(p_ramp, 4))

    # Tiny carved bone pigment scoop resting beside emerald bowl
    cv.line(38, 22, 42, 23, pal.c("cream", 5))
    cv.px(38, 23, pal.c("cream", 0))
    cv.px(42, 24, pal.c("cream", 0))

    # 3) Right: Birch-Bark Cutting Pad, Dried Herb Sheaf & Obsidian Herb Knife (x=44..56, y=15..23)
    bark_pts = [(45, 16), (55, 16), (57, 23), (44, 23)]
    cv.fill_polygon(bark_pts, pal.c("cream", 3))
    cv.hline(45, 55, 16, pal.c("wood", 1))
    cv.hline(44, 57, 23, pal.c("wood", 1))
    cv.hline(45, 56, 17, pal.c("cream", 5))

    # Bundled herb sheaf laid diagonally across birch-bark pad
    for step in range(9):
        hx = 46 + step
        hy = 21 - (step // 2)
        cv.px(hx, hy, pal.c("midori", 4))
        cv.px(hx, hy - 1, pal.c("green", 4 if step % 2 == 0 else 3))
        cv.px(hx + 1, hy + 1, pal.c("moss", 2))
    # Wildflower & berry tips at upper-right of sheaf + straw twine wrap in middle
    cv.px(54, 16, pal.c("pink", 5))
    cv.px(55, 17, pal.c("pink", 4))
    cv.px(53, 15, pal.c("orange", 5))
    cv.px(55, 15, pal.c("green", 5))
    # Twine tie around stems
    cv.line(48, 19, 50, 21, pal.c("straw", 5))
    cv.px(49, 21, pal.c("cha", 2))

    # Small obsidian crescent herb-cutting blade at lower-right corner of mat
    cv.line(51, 22, 54, 21, pal.c("kuro", 1))
    cv.px(52, 21, pal.c("kuro", 6))
    cv.line(54, 21, 56, 22, pal.c("cream", 4))


def build_herbal_mortar_bench(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_herbal_log_bench_and_undershelf(cv, pal)
    _draw_mortar_pigment_bowls_and_sheaves(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 3: pr-f18-in-clay-jar-storage-rack.png (4x3 = 64x48px, furniture)
# Lashed-Bamboo Two-Tier Shelf packed with red-ochre painted storage amphoras,
# woven reed baskets & cured gourds.
# ===========================================================================


def _draw_bamboo_culm_post(cv: PixelCanvas, pal: PaletteBank, x0: int, y0: int, y1: int, bright: bool) -> None:
    """Draws a vertical giant cured bamboo pole with periodic culm nodes & material contours."""
    base_hi = 6 if bright else 4
    base_mid = 4 if bright else 3
    base_lo = 2 if bright else 1
    cv.vline(x0 - 1, y0, y1, pal.c("midori", 0))
    cv.vline(x0 + 3, y0, y1, pal.c("midori", 0))
    for y in range(y0, y1 + 1):
        if (y - y0) % 8 == 4:
            # Bamboo culm node ring
            cv.px(x0, y, pal.c("yellow", 4))
            cv.px(x0 + 1, y, pal.c("yellow", 5))
            cv.px(x0 + 2, y, pal.c("midori", 2))
            if y + 1 <= y1:
                cv.hline(x0, x0 + 2, y + 1, pal.c("midori", 1))
        else:
            cv.px(x0, y, pal.c("midori", base_hi))
            cv.px(x0 + 1, y, pal.c("yellow", base_mid))
            cv.px(x0 + 2, y, pal.c("midori", base_lo))
    cv.hline(x0, x0 + 2, y0, pal.c("yellow", 5))
    cv.hline(x0 - 1, x0 + 3, y0 - 1, pal.c("midori", 0))
    cv.hline(x0 - 1, x0 + 3, y1 + 1, pal.c("midori", 0))


def _draw_bamboo_shelf_deck(cv: PixelCanvas, pal: PaletteBank, y_back: int, y_front: int) -> None:
    """Draws a 3/4 horizontal lashed bamboo-slat shelf deck + front horizontal bamboo rail."""
    pts = [(9, y_back), (54, y_back), (57, y_front), (6, y_front)]
    cv.fill_polygon(pts, pal.c("yellow", 2))
    # Individual horizontal bamboo slats across the 3/4 deck
    for y in range(y_back + 1, y_front):
        xl = int(9 - (y - y_back) * 0.45)
        xr = int(54 + (y - y_back) * 0.45)
        is_gap = (y - y_back) % 2 == 0
        for x in range(xl, xr + 1):
            if is_gap:
                cv.px(x, y, pal.c("wood", 1 if x % 5 != 0 else 2))
            else:
                sh = 4 if x < 46 else 3
                cv.px(x, y, pal.c("yellow" if (x + y) % 3 != 0 else "midori", sh))
    cv.hline(9, 54, y_back, pal.c("midori", 0))
    # Front horizontal bamboo pole rail (3px tall)
    cv.hline(6, 57, y_front, pal.c("yellow", 5))
    cv.hline(6, 57, y_front + 1, pal.c("midori", 4))
    cv.hline(6, 57, y_front + 2, pal.c("midori", 0))


def _draw_amphora(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    y_bot: int,
    rx: float,
    h: int,
    ramp: str,
    stripe_col: RGBA,
    handles: bool = True,
) -> None:
    """Sculpts a 3/4 painted prehistoric red-ochre clay amphora with geometric belly motif & lid."""
    y_mid = y_bot - int(h * 0.48)
    y_neck = y_bot - h + 2
    # Shadow on bamboo deck
    cv.fill_ellipse(cx + 0.5, y_bot, rx + 0.8, 1.6, pal.c("wood", 0))

    # Belly & shoulder
    for y in range(y_neck + 2, y_bot + 1):
        t = (y - (y_neck + 2)) / max(1.0, float(y_bot - (y_neck + 2)))
        belly = math.sin(t * math.pi * 0.88 + 0.18)
        cur_rx = max(1.8, rx * (0.55 + 0.48 * belly))
        x0 = int(round(cx - cur_rx))
        x1 = int(round(cx + cur_rx))
        cv.px(x0 - 1, y, pal.c(ramp, 0))
        cv.px(x1 + 1, y, pal.c(ramp, 0))
        for x in range(x0, x1 + 1):
            rel = (x - cx) / max(1.0, cur_rx)
            if rel < -0.35:
                sh = 6 if y < y_mid else 5
            elif rel < 0.25:
                sh = 5 if y < y_mid else 4
            elif rel < 0.65:
                sh = 3
            else:
                sh = 2
            # Painted geometric chevron/zigzag band around amphora belly
            if abs(y - y_mid) <= 1:
                if (x + y) % 2 == 0:
                    cv.px(x, y, stripe_col)
                else:
                    cv.px(x, y, pal.c("ink", 1))
            else:
                cv.px(x, y, pal.c(ramp, sh))
    cv.hline(cx - int(rx * 0.6), cx + int(rx * 0.6), y_bot + 1, pal.c(ramp, 0))

    # Flared neck & rawhide-tied stopper lid
    nr = max(2, int(round(rx * 0.58)))
    cv.hline(cx - nr, cx + nr, y_neck + 1, pal.c(ramp, 5))
    cv.px(cx - nr - 1, y_neck + 1, pal.c(ramp, 0))
    cv.px(cx + nr + 1, y_neck + 1, pal.c(ramp, 0))
    cv.hline(cx - nr, cx + nr, y_neck, pal.c("straw", 4))
    cv.hline(cx - nr + 1, cx + nr - 1, y_neck - 1, pal.c("straw", 5))
    cv.hline(cx - nr + 1, cx + nr - 1, y_neck - 2, pal.c("wood", 0))

    # Twin loop handles
    if handles:
        hx_l = cx - int(round(rx)) - 1
        hx_r = cx + int(round(rx)) + 1
        for hy in range(y_neck + 2, y_mid):
            cv.px(hx_l, hy, pal.c(ramp, 4))
            cv.px(hx_l - 1, hy, pal.c(ramp, 0))
            cv.px(hx_r, hy, pal.c(ramp, 2))
            cv.px(hx_r + 1, hy, pal.c(ramp, 0))


def _draw_woven_reed_basket(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    x1: int,
    y_top: int,
    y_bot: int,
    with_grain: bool,
) -> None:
    """Draws a herringbone-woven reed storage basket (either lidded or brimming with golden grain)."""
    cv.hline(x0, x1, y_bot + 1, pal.c("wood", 0))
    for y in range(y_top + 2, y_bot + 1):
        cv.px(x0 - 1, y, pal.c("straw", 0))
        cv.px(x1 + 1, y, pal.c("straw", 0))
        for x in range(x0, x1 + 1):
            weave = ((x + y) % 2 == 0)
            sh = 4 if weave else 2
            if x > (x0 + x1) // 2 + 1:
                sh = max(1, sh - 1)
            elif x == x0:
                sh = min(5, sh + 1)
            if y == y_top + 3:
                cv.px(x, y, pal.c("aka", 4 if weave else 2))
            else:
                cv.px(x, y, pal.c("straw" if weave else "yellow", sh))
    if with_grain:
        # 3/4 rim + heaped golden grain/seeds
        cv.hline(x0, x1, y_top + 1, pal.c("straw", 4))
        cv.hline(x0 + 1, x1 - 1, y_top, pal.c("orange", 4))
        cv.hline(x0 + 2, x1 - 2, y_top - 1, pal.c("yellow", 5))
        cv.px((x0 + x1) // 2, y_top, pal.c("yellow", 5))
        cv.hline(x0 + 1, x1 - 1, y_top - 2, pal.c("straw", 0))
    else:
        # Domed woven basket lid + loop knob
        cv.hline(x0 - 1, x1 + 1, y_top + 1, pal.c("straw", 4))
        cv.hline(x0, x1, y_top, pal.c("yellow", 4))
        cv.hline(x0, x1, y_top - 1, pal.c("straw", 0))
        xm = (x0 + x1) // 2
        cv.px(xm, y_top - 1, pal.c("aka", 4))
        cv.px(xm, y_top - 2, pal.c("straw", 0))


def _draw_cured_gourd(cv: PixelCanvas, pal: PaletteBank, cx: int, y_bot: int, scale: int) -> None:
    """Draws a figure-8 bottle gourd with cordage sling and wooden cork stopper."""
    r_lo = 2.6 if scale == 1 else 3.2
    r_hi = 1.8 if scale == 1 else 2.2
    y_lo = y_bot - 2
    y_hi = y_bot - (6 if scale == 1 else 7)
    cv.fill_ellipse(cx, y_lo, r_lo + 0.8, 2.8, pal.c("orange", 0))
    cv.fill_ellipse(cx, y_hi, r_hi + 0.8, 2.2, pal.c("orange", 0))
    cv.fill_ellipse(cx, y_lo, r_lo, 2.1, pal.c("orange", 4))
    cv.fill_ellipse(cx - 0.6, y_lo - 0.4, r_lo * 0.55, 1.3, pal.c("yellow", 4))
    cv.fill_ellipse(cx, y_hi, r_hi, 1.6, pal.c("orange", 4))
    cv.px(cx - 1, y_hi, pal.c("yellow", 5))
    # Cordage waist tie + cork
    y_waist = (y_lo + y_hi) // 2
    cv.hline(cx - 2, cx + 2, y_waist, pal.c("aka", 3))
    cv.px(cx, y_hi - 2, pal.c("wood", 4))
    cv.px(cx, y_hi - 3, pal.c("wood", 0))


def build_clay_jar_storage_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    cv.contact_shadow(4, 60, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Rear bamboo posts + dark interior back shadow framing the two shelf bays
    for rx_post in (10, 31, 51):
        _draw_bamboo_culm_post(cv, pal, rx_post, 6, 41, bright=False)
    # Rear cross-braces
    cv.hline(12, 51, 9, pal.c("midori", 2))
    cv.hline(12, 51, 10, pal.c("midori", 0))
    cv.hline(12, 51, 25, pal.c("midori", 2))
    cv.hline(12, 51, 26, pal.c("midori", 0))

    # Lower 3/4 Bamboo Shelf Deck (y=32..38) + packed Lower Storage Vessels
    _draw_bamboo_shelf_deck(cv, pal, 32, 37)
    _draw_woven_reed_basket(cv, pal, 12, 20, 28, 35, with_grain=True)
    _draw_amphora(cv, pal, 26, 35, 3.4, 9, "red", pal.c("cream", 5), handles=False)
    _draw_amphora(cv, pal, 39, 35, 4.0, 10, "aka", pal.c("yellow", 5), handles=True)
    _draw_cured_gourd(cv, pal, 48, 35, scale=2)

    # Upper 3/4 Bamboo Shelf Deck (y=16..22) + packed Upper Storage Vessels
    _draw_bamboo_shelf_deck(cv, pal, 16, 21)
    _draw_amphora(cv, pal, 16, 19, 4.2, 12, "aka", pal.c("cream", 5), handles=True)
    _draw_cured_gourd(cv, pal, 26, 19, scale=2)
    _draw_woven_reed_basket(cv, pal, 34, 43, 12, 19, with_grain=False)
    _draw_amphora(cv, pal, 48, 19, 3.3, 10, "rooftile", pal.c("teal", 4), handles=False)

    # Front left, center & right giant bamboo upright posts (drawn in front of shelf side edges)
    for fx_post in (7, 30, 54):
        _draw_bamboo_culm_post(cv, pal, fx_post, 8, 43, bright=True)
        # Rawhide X-lashings at upper (y=20..23) and lower (y=36..39) shelf joints
        for jy in (20, 36):
            cv.hline(fx_post - 1, fx_post + 3, jy, pal.c("cha", 1))
            cv.line(fx_post, jy, fx_post + 2, jy + 2, pal.c("straw", 4))
            cv.line(fx_post + 2, jy, fx_post, jy + 2, pal.c("cha", 4))
            cv.hline(fx_post - 1, fx_post + 3, jy + 3, pal.c("cha", 1))

    return cv.to_image()


# ===========================================================================
# Sprite 4: pr-f18-in-bone-weapon-workbench.png (4x3 = 64x48px, furniture)
# Flint-Smith's Hewn Timber Bench with obsidian spearheads, sinew spools,
# antler drills & whetstone slab.
# ===========================================================================


def _draw_flint_smith_timber_bench(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the adze-hewn hardwood bench, tusk-braced legs, rawhide core sling & back tool rack."""
    cv.contact_shadow(4, 60, 44, 3, pal.c("pavement", 0), pal.c("ink", 0))

    # Rear low bone-peg tool rack along north edge (y=7..14, x=11..52)
    for px_up in (12, 50):
        cv.rect(px_up, 7, px_up + 2, 14, pal.c("wood", 2))
        cv.vline(px_up - 1, 7, 14, pal.c("wood", 0))
        cv.vline(px_up + 3, 7, 14, pal.c("wood", 0))
        cv.hline(px_up, px_up + 2, 7, pal.c("cream", 4))
    cv.rect(11, 9, 52, 11, pal.c("wood", 3))
    cv.hline(11, 52, 8, pal.c("wood", 0))
    cv.hline(11, 52, 9, pal.c("cedar", 5))
    cv.hline(11, 52, 11, pal.c("wood", 1))
    # Bone pegs & small bow-drill arch hanging on back bar
    for peg_x in (18, 25, 38, 45):
        cv.px(peg_x, 10, pal.c("cream", 5))
        cv.vline(peg_x, 11, 13, pal.c("cream", 3))
    # Curved bone bow-drill arch hanging center-left on rack
    cv.line(28, 8, 32, 6, pal.c("cream", 5))
    cv.line(32, 6, 36, 8, pal.c("cream", 4))
    cv.hline(29, 35, 8, pal.c("straw", 4))
    cv.hline(30, 34, 5, pal.c("cream", 0))

    # Under-bench recess & rawhide sling/crate packed with raw obsidian nodules & bone shafts
    cv.rect(13, 28, 50, 40, pal.c("darkwood", 1))
    # Stretcher beam & rawhide basket tray (y=34..41, x=16..47)
    cv.hline(13, 50, 38, pal.c("wood", 2))
    cv.hline(13, 50, 39, pal.c("wood", 0))
    cv.rect(18, 33, 33, 39, pal.c("cha", 2))
    cv.hline(18, 33, 33, pal.c("cha", 5))
    cv.hline(18, 33, 40, pal.c("wood", 0))
    # Glossy black obsidian cores inside under-crate
    for ox, oy in ((21, 32), (25, 31), (29, 32)):
        cv.fill_ellipse(ox, oy + 1, 2.3, 1.8, pal.c("kuro", 1))
        cv.px(ox - 1, oy, pal.c("kuro", 6))
        cv.px(ox, oy, pal.c("glass", 5))
    # Bundle of bleached bone spear shafts resting on right side of stretcher
    cv.line(36, 37, 46, 34, pal.c("cream", 4))
    cv.line(36, 38, 47, 35, pal.c("cream", 3))
    cv.vline(41, 35, 37, pal.c("aka", 4))

    # Heavy hewn timber trestle legs braced with curved mammoth-bone struts
    for lx, sgn in ((7, 1), (50, -1)):
        cv.rect(lx, 27, lx + 6, 43, pal.c("wood", 2))
        cv.vline(lx, 27, 43, pal.c("wood", 0))
        cv.vline(lx + 6, 27, 43, pal.c("wood", 0))
        cv.hline(lx, lx + 6, 44, pal.c("wood", 0))
        for y in range(28, 43):
            cv.px(lx + 1, y, pal.c("cedar", 4))
            cv.px(lx + 2, y, pal.c("wood", 3))
            cv.px(lx + 4, y, pal.c("wood", 1))
        # Diagonal bone brace from leg to underside of bench
        bx0 = lx + (6 if sgn == 1 else 0)
        cv.line(bx0, 35, bx0 + 5 * sgn, 28, pal.c("cream", 4))
        cv.line(bx0, 36, bx0 + 5 * sgn, 29, pal.c("cream", 2))
        cv.hline(lx + 1, lx + 5, 30, pal.c("straw", 4))

    # Massive Adze-Hewn Hardwood Slab Top (y=14..27, x=5..58 — 13px 3/4 top surface)
    slab_pts = [(8, 14), (55, 14), (59, 24), (4, 24)]
    cv.fill_polygon(slab_pts, pal.c("wood", 4))
    for y in range(15, 24):
        xl = int(8 - (y - 14) * 0.4)
        xr = int(55 + (y - 14) * 0.4)
        plank_seam = y in (19,)
        for x in range(xl + 1, xr):
            if plank_seam:
                cv.px(x, y, pal.c("wood", 2 if x % 7 != 0 else 1))
            else:
                h = dhash(x // 4, y, 43)
                sh = 5 if (y <= 16 and x < 48) else (4 if h < 165 else 3)
                if h > 232:
                    sh = 6
                cv.px(x, y, pal.c("wood" if (y < 19) else "cedar", sh))

    # Front thickness bevel with wooden mortise tenon pegs & adze marks (y=24..27)
    cv.hline(8, 55, 14, pal.c("wood", 0))
    cv.line(8, 14, 4, 24, pal.c("wood", 0))
    cv.line(55, 14, 59, 24, pal.c("wood", 0))
    cv.hline(5, 58, 24, pal.c("cedar", 5))
    cv.rect(5, 25, 58, 26, pal.c("wood", 2))
    for peg_x in (11, 22, 41, 52):
        cv.rect(peg_x, 25, peg_x + 1, 26, pal.c("cream", 4))
    cv.hline(5, 58, 27, pal.c("wood", 0))
    cv.vline(4, 24, 26, pal.c("wood", 0))
    cv.vline(59, 24, 26, pal.c("wood", 0))


def _draw_whetstone_obsidian_spearheads_sinew_and_antlers(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Populates the workbench top with slate whetstone, glossy obsidian spearheads, sinew & antler drills."""
    # 1) Left (x=8..21, y=16..23): Wet Rectangular Slate Whetstone Slab + Water Horn Cup
    whet_pts = [(10, 16), (20, 16), (21, 22), (8, 22)]
    cv.fill_polygon(whet_pts, pal.c("stone", 3))
    cv.hline(10, 20, 16, pal.c("stone", 0))
    cv.hline(8, 21, 23, pal.c("stone", 0))
    cv.vline(8, 20, 22, pal.c("stone", 0))
    cv.vline(21, 18, 22, pal.c("stone", 0))
    cv.hline(9, 20, 22, pal.c("stone", 1))
    # Wet blue-slate sharpening trough in middle of whetstone
    cv.rect(11, 18, 18, 20, pal.c("tile", 3))
    cv.hline(12, 16, 18, pal.c("tile", 5))
    cv.px(13, 19, pal.c("glass", 6))
    # Bone harpoon point being honed diagonally across whetstone
    cv.line(12, 21, 18, 16, pal.c("cream", 5))
    cv.px(18, 16, pal.c("cream", 6))
    cv.px(14, 20, pal.c("cream", 3))

    # 2) Center (x=23..40, y=15..23): Buckskin Knapping Pad + 3 Crisp Glossy Obsidian Spearheads
    pad_pts = [(24, 15), (39, 15), (40, 23), (23, 23)]
    cv.fill_polygon(pad_pts, pal.c("cha", 5))
    cv.hline(24, 39, 15, pal.c("cha", 2))
    cv.hline(23, 40, 23, pal.c("cha", 1))
    cv.hline(24, 39, 16, pal.c("cha", 6))

    # Spearhead A (left lanceolate obsidian blade pointing up-left, x=25..30, y=16..22)
    cv.fill_polygon([(26, 16), (29, 17), (30, 20), (28, 22), (25, 19)], pal.c("kuro", 0))
    cv.line(26, 17, 29, 20, pal.c("kuro", 2))
    cv.px(26, 17, pal.c("kuro", 7))
    cv.px(27, 18, pal.c("glass", 5))
    cv.px(28, 19, pal.c("kuro", 5))
    cv.px(29, 21, pal.c("straw", 5))

    # Spearhead B (center-right large barbed obsidian spearhead pointing north, x=32..37, y=15..22)
    cv.fill_polygon([(34, 15), (37, 19), (36, 21), (32, 21), (31, 19)], pal.c("kuro", 0))
    cv.vline(34, 16, 20, pal.c("kuro", 5))
    cv.vline(33, 17, 20, pal.c("kuro", 2))
    cv.px(34, 16, pal.c("kuro", 7))
    cv.px(33, 18, pal.c("glass", 5))
    cv.hline(33, 35, 21, pal.c("aka", 4))
    cv.px(34, 22, pal.c("straw", 4))

    # Spearhead C (small finished obsidian arrowhead at bottom-left of pad)
    cv.px(25, 21, pal.c("kuro", 6))
    cv.px(26, 21, pal.c("kuro", 1))
    cv.px(26, 22, pal.c("kuro", 0))

    # 3) Center-Right (x=41..47, y=14..21): Twin Bone-Flange Sinew Spools
    for sx, sy in ((42, 16), (45, 19)):
        cv.hline(sx - 1, sx + 2, sy + 2, pal.c("wood", 0))
        cv.hline(sx - 1, sx + 2, sy + 1, pal.c("cream", 4))
        cv.rect(sx - 1, sy - 1, sx + 2, sy, pal.c("yellow", 3))
        cv.px(sx, sy - 1, pal.c("yellow", 5))
        cv.px(sx + 1, sy, pal.c("straw", 4))
        cv.hline(sx - 1, sx + 2, sy - 2, pal.c("cream", 5))
        cv.hline(sx - 1, sx + 2, sy - 3, pal.c("cream", 0))
    cv.line(41, 20, 38, 21, pal.c("yellow", 4))

    # 4) Right (x=48..57, y=15..23): Branched Deer-Antler Hand Drill & Bone Flaker
    cv.line(49, 22, 55, 16, pal.c("cream", 0))
    cv.line(49, 21, 54, 16, pal.c("cream", 5))
    cv.line(50, 22, 55, 17, pal.c("cream", 4))
    # Antler crown fork branching north-west
    cv.line(52, 18, 50, 15, pal.c("cream", 5))
    cv.px(50, 14, pal.c("cream", 0))
    cv.px(55, 15, pal.c("cream", 0))
    # Pitch-bound sharp dark flint drill tip at bottom-left
    cv.px(49, 22, pal.c("aka", 4))
    cv.px(48, 22, pal.c("kuro", 6))
    cv.px(48, 23, pal.c("kuro", 0))
    # Leather palm-socket block beside antler drill
    cv.rect(53, 20, 56, 22, pal.c("cha", 3))
    cv.px(54, 21, pal.c("stone", 1))
    cv.hline(53, 56, 23, pal.c("wood", 0))


def build_bone_weapon_workbench(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_flint_smith_timber_bench(cv, pal)
    _draw_whetstone_obsidian_spearheads_sinew_and_antlers(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 5: pr-f18-in-dino-egg-incubator.png (3x3 = 48x48px, furniture)
# Warm Geothermal Ember-Sand Stone Basin cradling 3 mottled dinosaur eggs
# under fur wraps.
# ===========================================================================


def _draw_geothermal_basalt_basin(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the 3/4 octagonal/elliptical basalt stone basin, heat vents & glowing ember-sand."""
    cv.contact_shadow(5, 42, 42, 3, pal.c("pavement", 0), pal.c("ink", 0))

    cx, cy_top = 23.5, 22.5
    rx_out, ry_out = 19.0, 10.5

    # Front vertical carved basalt stone skirt (y=22..41)
    for y in range(22, 42):
        dy_skirt = y - 22
        taper = dy_skirt * 0.14
        cur_rx = rx_out - taper
        for x in range(4, 44):
            nx = (x - cx) / cur_rx
            if abs(nx) <= 1.0:
                rim_y = cy_top + math.sqrt(max(0.0, 1.0 - nx * nx)) * ry_out
                bot_y = 32.5 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 8.6
                if rim_y - 0.5 <= y <= bot_y:
                    if y >= bot_y - 1.0 or abs(nx) > 0.93:
                        cv.px(x, y, pal.c("stone", 0))
                        continue
                    is_seam = abs(((nx + 1.0) * 4.5) - round((nx + 1.0) * 4.5)) < 0.09
                    if is_seam:
                        cv.px(x, y, pal.c("stone", 0))
                    else:
                        sh = 3 if nx < -0.2 else (2 if nx < 0.35 else 1)
                        if y < rim_y + 2.2:
                            sh = min(5, sh + 1)
                        if dhash(x, y, 53) < 40:
                            sh = min(4, sh + 1)
                        cv.px(x, y, pal.c("stone", sh))

    # Glowing geothermal heat-vent slits carved around lower front stone wall + ochre warmth chevrons
    for vx in (13, 23, 34):
        cv.rect(vx - 1, 34, vx + 1, 37, pal.c("ink", 0))
        cv.vline(vx, 34, 37, pal.c("red", 4))
        cv.px(vx, 35, pal.c("orange", 5))
        cv.px(vx, 36, pal.c("yellow", 5))
        cv.px(vx, 31, pal.c("aka", 5))
        cv.px(vx - 1, 32, pal.c("aka", 4))
        cv.px(vx + 1, 32, pal.c("aka", 4))

    # 3/4 Top Chiseled Basalt Basin Rim (outer rx=19.0, ry=10.5; wide inner pit rx=15.6, ry=8.3)
    for y in range(11, 35):
        for x in range(4, 44):
            nx_o = (x - cx) / rx_out
            ny_o = (y - cy_top) / ry_out
            d_o = nx_o * nx_o + ny_o * ny_o
            if d_o <= 1.0:
                nx_i = (x - cx) / 15.6
                ny_i = (y - cy_top) / 8.3
                d_i = nx_i * nx_i + ny_i * ny_i
                if d_o >= 0.89:
                    cv.px(x, y, pal.c("stone", 0))
                elif d_i > 1.0:
                    sh = 5 if (nx_o + ny_o < -0.15) else (4 if nx_o < 0.35 else 3)
                    if abs(math.atan2(ny_o, nx_o) * 4.0 % math.pi) < 0.14:
                        sh = 1
                    cv.px(x, y, pal.c("stone", sh))
                elif d_i >= 0.87:
                    cv.px(x, y, pal.c("stone", 1))
                else:
                    # Warm dark volcanic ember-sand bed inside basin
                    h = dhash(x, y, 59)
                    sand_sh = 1 if h < 110 else (2 if h < 195 else 0)
                    cv.px(x, y, pal.c("soil", sand_sh))

    # Glowing Geothermal Ember Ring & Veins visibly radiating around the inner sand basin!
    ember_veins = [
        (10, 21, 2), (11, 22, 3), (11, 24, 1), (12, 25, 3), (13, 26, 2),
        (15, 27, 1), (17, 28, 3), (20, 29, 2), (23, 29, 3), (26, 29, 1),
        (29, 28, 3), (32, 27, 2), (34, 26, 3), (35, 24, 1), (36, 22, 2),
        (35, 20, 3), (12, 19, 1), (14, 18, 2), (33, 18, 2),
    ]
    for ex, ey, ek in ember_veins:
        if ek == 3:
            cv.px(ex, ey, pal.c("yellow", 5))
        elif ek == 2:
            cv.px(ex, ey, pal.c("orange", 5))
        else:
            cv.px(ex, ey, pal.c("red", 4))


def _draw_mottled_dino_egg(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    shell_ramp: str,
    spot_col1: RGBA,
    spot_col2: RGBA,
    spots: list[tuple[int, int, int]],
) -> None:
    """Sculpts a plump 3/4 ovoid dinosaur egg (narrower crown, plump base) with mottled spots."""
    x0 = int(math.floor(cx - rx - 2))
    x1 = int(math.ceil(cx + rx + 2))
    y0 = int(math.floor(cy - ry - 2))
    y1 = int(math.ceil(cy + ry + 2))

    for y in range(y0, y1 + 1):
        ny = (y - cy) / ry
        if abs(ny) > 1.08:
            continue
        # Egg ovoid taper: narrower toward crown (ny < 0), plumper toward base (ny > 0)
        egg_w_scale = 1.0 - 0.22 * ny * (-1.0 if ny < 0 else 0.45)
        if ny < 0:
            egg_w_scale = 1.0 + 0.24 * ny  # narrower at top
        else:
            egg_w_scale = 1.0 + 0.06 * (1.0 - ny * ny)
        cur_rx = max(1.2, rx * egg_w_scale)
        for x in range(x0, x1 + 1):
            nx = (x - cx) / cur_rx
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.80:
                    cv.px(x, y, pal.c(shell_ramp, 0))
                else:
                    # 3/4 spherical top-left illumination
                    lx = nx + 0.35
                    ly = ny + 0.40
                    ld = math.sqrt(lx * lx + ly * ly)
                    if ld < 0.36:
                        sh = 6
                    elif ld < 0.72:
                        sh = 5
                    elif ld < 1.08:
                        sh = 4
                    elif ld < 1.38:
                        sh = 3
                    else:
                        sh = 2
                    cv.px(x, y, pal.c(shell_ramp, sh))

    # Paint distinct organic mottled speckles/blotches on shell interior
    for dx, dy, kind in spots:
        sx, sy = int(round(cx + dx)), int(round(cy + dy))
        col = spot_col1 if kind == 1 else spot_col2
        cv.px(sx, sy, col)
        if kind == 1:
            cv.px(sx + 1, sy, col)
            cv.px(sx, sy + 1, col)


def build_dino_egg_incubator(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_geothermal_basalt_basin(cv, pal)

    # Snug Fur Wrap Collar tucked tightly around the 3 eggs so glowing ember-sand shows around it!
    fur_tufts_back = [
        (13, 19, 2.4), (16, 16, 2.6), (20, 15, 2.6),
        (27, 15, 2.6), (31, 16, 2.6), (34, 19, 2.4),
    ]
    for fx, fy, fr in fur_tufts_back:
        cv.fill_ellipse(fx, fy, fr + 0.6, fr * 0.72 + 0.5, pal.c("cha", 0))
    for fx, fy, fr in fur_tufts_back:
        cv.fill_ellipse(fx, fy, fr, fr * 0.72, pal.c("cha", 4))
        cv.px(int(fx - 1), int(fy - 1), pal.c("cha", 6))
        cv.px(int(fx), int(fy), pal.c("cream", 4))

    # Egg 1 (Back-Left): Emerald-Jungle Raptor Egg with cream & amber speckles
    _draw_mottled_dino_egg(
        cv, pal, 17.5, 16.0, 4.5, 5.8, "midori",
        pal.c("cream", 5), pal.c("orange", 4),
        [(-1, -2, 1), (1, 0, 2), (-2, 1, 2), (1, 2, 1), (0, -3, 2)],
    )

    # Egg 2 (Back-Right): Ivory-Cream Carnotaur Egg with crimson-ochre blotches
    _draw_mottled_dino_egg(
        cv, pal, 29.5, 16.0, 4.5, 5.8, "cream",
        pal.c("aka", 4), pal.c("red", 3),
        [(-1, -2, 1), (2, 0, 2), (-2, 1, 1), (1, 2, 2), (0, -4, 2)],
    )

    # Egg 3 (Front-Center, largest): Warm Golden-Amber Sauropod Egg with teal-jade spots
    _draw_mottled_dino_egg(
        cv, pal, 23.5, 18.8, 5.2, 6.5, "orange",
        pal.c("teal", 3), pal.c("aka", 2),
        [(-2, -2, 1), (1, -1, 1), (-1, 2, 2), (2, 2, 1), (0, -4, 2)],
    )
    cv.px(22, 14, pal.c("yellow", 5))
    cv.px(23, 14, pal.c("yellow", 5))
    cv.px(22, 15, pal.c("yellow", 4))

    # Front Plush Fur Wrap Swaddle tucked cozily across bottom of eggs (y=21..26, x=14..33)
    fur_tufts_front = [
        (15, 22, 2.3, "cha"), (19, 24, 2.5, "cedar"), (23.5, 25, 2.7, "cha"),
        (28, 24, 2.5, "cedar"), (32, 22, 2.3, "cha"),
    ]
    for fx, fy, fr, _ in fur_tufts_front:
        cv.fill_ellipse(fx, fy, fr + 0.6, fr * 0.62 + 0.5, pal.c("wood", 0))
    for fx, fy, fr, rname in fur_tufts_front:
        cv.fill_ellipse(fx, fy, fr, fr * 0.62, pal.c(rname, 4))
        cv.px(int(fx - 1), int(fy - 1), pal.c("cream", 5))
        cv.px(int(fx), int(fy - 1), pal.c(rname, 6))
        cv.px(int(fx + 1), int(fy), pal.c(rname, 2))

    return cv.to_image()


# ===========================================================================
# Sprite 6: pr-f18-in-saber-pelt-floor-rug.png (4x3 = 64x48px, furniture)
# Flat 3/4 Striped Saber-Tooth Tiger / Cave-Bear Full Pelt Floor Rug with
# bleached fangs & claws (hang: false).
# ===========================================================================


def _draw_pelt_backing_and_tiger_body(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draws the flat 3/4 dark cave-bear backing trim, splayed clawed legs, striped torso & tail."""
    # 1) Outstretched 4 Splayed Legs + Scalloped Torso Silhouette
    # Head on RIGHT (x=45..60, y=15..33), ringed tail on LEFT (x=3..14, y=21..27),
    # 4 splayed paws reaching toward the 4 diagonal corners in crisp 3/4 foreshortening!
    torso_pts = [
        (14, 15), (23, 12), (32, 13), (41, 12), (48, 16),
        (50, 24), (48, 32), (41, 36), (32, 35), (23, 36),
        (14, 33), (12, 24),
    ]
    legs_pts = [
        # Rear-Left Paw (top-left)
        [(18, 16), (10, 7), (6, 9), (7, 13), (15, 19)],
        # Rear-Right Paw (bottom-left)
        [(18, 32), (10, 41), (6, 39), (7, 35), (15, 29)],
        # Front-Left Paw (top-right)
        [(41, 15), (49, 6), (54, 8), (53, 12), (45, 18)],
        # Front-Right Paw (bottom-right)
        [(41, 33), (49, 42), (54, 40), (53, 36), (45, 30)],
    ]

    # Subtle 1px bottom-right floor contact shadow + dark cave-bear stitched hide backing
    def _stamp_pelt_layer(dx: int, dy: int, col: RGBA) -> None:
        cv.fill_polygon([(x + dx, y + dy) for x, y in torso_pts], col)
        for lp in legs_pts:
            cv.fill_polygon([(x + dx, y + dy) for x, y in lp], col)

    # Floor contact shadow (+1, +2)
    _stamp_pelt_layer(1, 2, pal.c("pavement", 0))
    # Dark cave-bear fur / stitched hide backing border (expanded 1px around pelt)
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (0, 2)):
        _stamp_pelt_layer(ox, oy, pal.c("darkwood", 0))
    _stamp_pelt_layer(0, 1, pal.c("darkwood", 3))

    # Main Golden-Amber Saber-Tooth Pelt Fill
    _stamp_pelt_layer(0, 0, pal.c("orange", 4))

    # Shade the 3/4 flat pelt: creamy belly trim near outer edges, rich cave-bear dark spine,
    # and bold transverse dark charcoal/mahogany saber-tiger stripes!
    for y in range(5, 43):
        for x in range(5, 56):
            cur = cv.get(x, y)
            if cur != pal.c("orange", 4):
                continue
            # Check if near boundary for cream-ivory belly fur trim
            near_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                nc = cv.get(nx, ny)
                if nc in (CLEAR, pal.c("darkwood", 0), pal.c("darkwood", 3), pal.c("pavement", 0)):
                    near_edge = True
                    break
            dy_spine = abs(y - 24.0)
            if near_edge and 13 <= x <= 46 and dy_spine > 7.5:
                cv.px(x, y, pal.c("cream", 4 if (x + y) % 2 == 0 else 5))
                continue

            # Dark dorsal cave-bear ridge along y=22..26
            if dy_spine <= 1.8 and 13 <= x <= 47:
                cv.px(x, y, pal.c("darkwood", 2 if (x + y) % 3 != 0 else 1))
                continue

            # Bold curved transverse saber-tiger stripes across torso & legs
            stripe_wave = math.sin((x + dy_spine * 0.42) * 0.92)
            h = dhash(x, y, 71)
            if stripe_wave > 0.56 and 13 <= x <= 46 and dy_spine < 10.5:
                cv.px(x, y, pal.c("darkwood", 1 if stripe_wave > 0.78 else 2))
            elif dy_spine < 5.0:
                cv.px(x, y, pal.c("cha", 5 if h < 140 else 4))
            elif y < 24:
                cv.px(x, y, pal.c("orange", 5 if h < 95 else 4))
            else:
                cv.px(x, y, pal.c("orange", 4 if h < 150 else 3))

    # Striped leg bands & 4 bleached ivory claws on each of the 4 outstretched paws!
    paw_tips = [
        # (paw_cx, paw_cy, claw_offsets)
        (8, 10, [(-3, -2), (-2, -3), (-3, 0), (-2, 2)]),   # Top-Left rear paw
        (8, 38, [(-3, 2), (-2, 3), (-3, 0), (-2, -2)]),    # Bottom-Left rear paw
        (52, 9, [(2, -3), (3, -1), (3, 1), (1, -3)]),      # Top-Right front paw
        (52, 39, [(2, 3), (3, 1), (3, -1), (1, 3)]),       # Bottom-Right front paw
    ]
    for pcx, pcy, claws in paw_tips:
        cv.fill_ellipse(pcx, pcy, 2.5, 2.2, pal.c("orange", 4))
        cv.px(pcx, pcy, pal.c("cha", 2))
        for cdx, cdy in claws:
            kx, ky = pcx + cdx, pcy + cdy
            cv.px(kx, ky, pal.c("cream", 6))
            cv.px(kx + (1 if cdx > 0 else -1), ky, pal.c("cream", 0))

    # Curling Ringed Saber-Cat Tail on the Left (x=3..14, y=19..28)
    tail_pts = [(13, 24), (11, 24), (9, 25), (7, 25), (5, 24), (4, 22), (5, 20), (6, 19)]
    for idx, (tx, ty) in enumerate(tail_pts):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(tx + ox, ty + oy, pal.c("darkwood", 0), only_empty=True)
    for idx, (tx, ty) in enumerate(tail_pts):
        is_ring = idx % 2 == 1 or idx >= len(tail_pts) - 2
        col = pal.c("darkwood", 1) if is_ring else pal.c("orange", 4)
        cv.px(tx, ty, col)
        cv.px(tx, ty - 1, pal.c("orange", 5) if not is_ring else pal.c("darkwood", 2))


def _draw_saber_tooth_head_and_fangs(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpts the fierce 3/4 flattened Saber-Tooth Tiger head & twin curved bleached saber fangs."""
    # Red-ochre stitched hide lacing accents along the scalloped torso backing border
    for sx in range(18, 44, 4):
        if cv.get(sx, 12) != CLEAR:
            cv.px(sx, 12, pal.c("aka", 4))
        if cv.get(sx, 36) != CLEAR:
            cv.px(sx, 36, pal.c("aka", 3))

    # Tightly fitted 1px SE floor shadow under head (x=47..59, y=19..30)
    cv.fill_ellipse(52.5, 25.2, 6.2, 5.4, pal.c("pavement", 0), only_empty=True)

    # Rounded tiger ears set back on skull (top ear y=15..18, bottom ear y=29..32)
    for ey0, ey1, inner_y in ((15, 18, 17), (30, 33, 31)):
        cv.rect(47, ey0, 50, ey1, pal.c("darkwood", 0))
        cv.rect(48, ey0 + 1, 49, ey1 - 1, pal.c("darkwood", 2))
        cv.px(49, inner_y, pal.c("cream", 5))

    # Broad Saber-Cat Skull & Tawny Cheek Ruffs (cx=51.5, cy=24.0)
    cv.fill_ellipse(51.5, 24.0, 6.0, 5.8, pal.c("darkwood", 0))
    cv.fill_ellipse(51.3, 24.0, 5.0, 4.8, pal.c("orange", 4))
    # Cream-white cheek fur tufts along upper/lower cheek edges (clear of eyes!)
    cv.hline(49, 53, 19, pal.c("cream", 5))
    cv.hline(50, 53, 20, pal.c("orange", 5))
    cv.hline(49, 53, 29, pal.c("cream", 4))
    cv.hline(50, 53, 28, pal.c("orange", 3))

    # Forehead dark M-stripes & brow ridge
    cv.hline(46, 51, 24, pal.c("darkwood", 1))
    cv.line(47, 22, 50, 23, pal.c("darkwood", 1))
    cv.line(47, 26, 50, 25, pal.c("darkwood", 1))

    # Broad Snout & Muzzle Pads projecting right (x=53..59, y=21..27)
    cv.fill_ellipse(56.0, 24.0, 3.5, 3.4, pal.c("darkwood", 0))
    cv.fill_ellipse(55.6, 24.0, 2.7, 2.5, pal.c("orange", 5))
    cv.hline(55, 57, 22, pal.c("cream", 5))
    cv.hline(55, 57, 26, pal.c("cream", 4))
    # Terracotta-crimson feline nose triangle
    cv.rect(57, 23, 58, 25, pal.c("aka", 3))
    cv.px(58, 23, pal.c("pink", 4))

    # Fierce slanted golden-amber eyes
    cv.px(51, 21, pal.c("darkwood", 0))
    cv.px(52, 21, pal.c("yellow", 5))
    cv.px(53, 21, pal.c("darkwood", 0))
    cv.px(51, 27, pal.c("darkwood", 0))
    cv.px(52, 27, pal.c("yellow", 5))
    cv.px(53, 27, pal.c("darkwood", 0))

    # Twin Iconic Curved Bleached Ivory Saber-Tooth Fangs (2px thick root -> razor tip, crisp dark contour)!
    # Upper-Right Saber Canine curving out & north-east (x=56..61, y=17..21)
    fang_n_core = [(56, 21), (57, 20), (58, 19), (59, 18), (60, 18), (61, 19)]
    fang_n_root = [(56, 20), (57, 19), (58, 18)]
    for fx, fy in fang_n_core + fang_n_root:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(fx + ox, fy + oy, pal.c("darkwood", 0), only_empty=True)
    for fx, fy in fang_n_root:
        cv.px(fx, fy, pal.c("cream", 4))
    for idx, (fx, fy) in enumerate(fang_n_core):
        cv.px(fx, fy, pal.c("cream", 6 if idx >= 2 else 5))

    # Foreground Lower-Right Saber Canine curving boldly out & south-east (x=56..61, y=27..32)
    fang_s_core = [(56, 27), (57, 28), (58, 29), (59, 30), (60, 31), (61, 30)]
    fang_s_root = [(56, 28), (57, 29), (58, 30)]
    for fx, fy in fang_s_core + fang_s_root:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(fx + ox, fy + oy, pal.c("darkwood", 0), only_empty=True)
    for fx, fy in fang_s_root:
        cv.px(fx, fy, pal.c("cream", 4))
    for idx, (fx, fy) in enumerate(fang_s_core):
        cv.px(fx, fy, pal.c("cream", 6 if idx >= 2 else 5))


def build_saber_pelt_floor_rug(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_pelt_backing_and_tiger_body(cv, pal)
    _draw_saber_tooth_head_and_fangs(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("pr-f18-in-shaman-totem-altar.png", (64, 48), build_shaman_totem_altar),
    ("pr-f18-in-herbal-mortar-bench.png", (64, 48), build_herbal_mortar_bench),
    ("pr-f18-in-clay-jar-storage-rack.png", (64, 48), build_clay_jar_storage_rack),
    ("pr-f18-in-bone-weapon-workbench.png", (64, 48), build_bone_weapon_workbench),
    ("pr-f18-in-dino-egg-incubator.png", (48, 48), build_dino_egg_incubator),
    ("pr-f18-in-saber-pelt-floor-rug.png", (64, 48), build_saber_pelt_floor_rug),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f27_prehistoric_interiors_b_") as tmp:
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
            print(f"F27 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F27 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F27 Prehistoric Indoor Shaman, Herbalist & Craft Furniture B (6 PNGs)"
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
