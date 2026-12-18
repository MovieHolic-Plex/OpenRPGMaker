#!/usr/bin/env python3
"""Gold Standard F18 generator for Prehistoric Signature Buildings B (ogv2-f180).

Produces ONLY these 4 handcrafted 3/4 pixel-art hero buildings locked 100% to prehistoric.json:
  1. pr-f18-bld-dino-tamer-corral-lodge.png (8x6 tiles = 128x96 px) — signSlot (2, 3, 4, 1)
  2. pr-f18-bld-amber-shell-trader.png      (6x6 tiles =  96x96 px) — signSlot (1, 2, 4, 1)
  3. pr-f18-bld-herbalist-medicine-hut.png  (6x6 tiles =  96x96 px) — signSlot (1, 3, 4, 1)
  4. pr-f18-bld-hide-round-yurt.png         (5x5 tiles =  80x80 px) — residential family yurt

Art & Engineering Standards:
  - Strict 3/4 top-down perspective (38-55% visible roof/dome/awning top planes)
  - Material-colored [0] ramp contours (ZERO #000000 pixels anywhere)
  - Strict palette lock (pv=0) & binary alpha 0/255 (av=0) against palettes/prehistoric.json
  - Signboard Rule (방식 1): ZERO text/letters anywhere; crisp high-contrast primeval
    pictogram plaques aligned cleanly to tile-grid signSlots.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Locked ramp lookup backed strictly by prehistoric.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {
            name: [_hex_to_rgba(hx) for hx in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (c[0], c[1], c[2]) for cols in self.ramps.values() for c in cols
        }

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0:
            return arr[0]
        if idx >= len(arr):
            return arr[-1]
        return arr[idx]


class PixelCanvas:
    """Deterministic binary-alpha pixel canvas with crisp 3/4 architectural helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px_access = self.img.load()

    def c(self, ramp: str, idx: int) -> Color:
        return self.pal.c(ramp, idx)

    def px(self, x: int, y: int, col: Color | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.px_access[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.px_access[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.px_access[x, y] = col

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: Color,
        top_left: Color,
        bot_right: Color,
        outline: Color | None = None,
    ) -> None:
        if outline is not None:
            self.rect(x0, y0, x1, y1, outline)
            ix0, iy0, ix1, iy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
        else:
            ix0, iy0, ix1, iy1 = x0, y0, x1, y1
        if ix0 <= ix1 and iy0 <= iy1:
            self.rect(ix0, iy0, ix1, iy1, fill)
            self.hline(ix0, ix1, iy0, top_left)
            self.vline(ix0, iy0, iy1, top_left)
            self.hline(ix0, ix1, iy1, bot_right)
            self.vline(ix1, iy0, iy1, bot_right)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def disc(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px_access[x, y] = col

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: Mapping[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(row):
                if ch in (".", " "):
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(ox + dx, y, col)

    def outline_transparent(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        col: Color,
    ) -> None:
        """Add a crisp 4-neighbor material contour around opaque pixels in [x0..x1, y0..y1]."""
        to_paint: list[tuple[int, int]] = []
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if self.px_access[x, y][3] != 0:
                    continue
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.px_access[nx, ny][3] == 255:
                        to_paint.append((x, y))
                        break
        for x, y in to_paint:
            self.px_access[x, y] = col

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


def _paint_fieldstone_ring(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y_top: int,
    y_bot: int,
    seed: int,
    mossy: bool = False,
) -> None:
    """Sculpt irregular prehistoric basalt & river-cobble foundation stones."""
    c = cv.c
    cv.rect(x0, y_top, x1, y_bot, c("stone", 0))
    cur_x = x0 + 1
    row_h = max(3, (y_bot - y_top) // 2)
    for tier in range(2):
        ty0 = y_top + 1 + tier * row_h
        ty1 = min(y_bot - 1, ty0 + row_h - 1)
        if ty0 > ty1:
            continue
        cur_x = x0 + 1 + (tier * 3)
        if tier == 1:
            cv.rect(x0 + 1, ty0, cur_x - 1, ty1, c("stone", 3))
        while cur_x <= x1 - 1:
            bw = 5 + (_hash2(cur_x, tier, seed) % 5)
            bx1 = min(x1 - 1, cur_x + bw - 1)
            sunlit = cur_x < (x0 + x1) // 2
            shade_shift = 1 if sunlit else 0
            base_idx = 3 + shade_shift - tier
            cv.rect(cur_x, ty0, bx1, ty1, c("stone", max(1, base_idx)))
            cv.hline(cur_x, bx1, ty0, c("stone", min(6, base_idx + 2)))
            cv.vline(cur_x, ty0, ty1, c("stone", min(5, base_idx + 1)))
            cv.hline(cur_x, bx1, ty1, c("stone", max(1, base_idx - 1)))
            if bx1 < x1 - 1:
                cv.vline(bx1, ty0, ty1, c("stone", 1))
            if mossy and (_hash2(cur_x, ty0, seed + 19) % 3 == 0):
                cv.px(cur_x + 1, ty0, c("moss", 4 if sunlit else 3))
                if cur_x + 2 <= bx1:
                    cv.px(cur_x + 2, ty0, c("foliage", 4 if sunlit else 2))
            cur_x = bx1 + 2


# ==============================================================================
# 1. pr-f18-bld-dino-tamer-corral-lodge.png (8x6 tiles = 128x96 px)
#    Raptor/Dino Tamer Barn & Hatchery Lodge — stout log-and-bone roof with
#    mossy fern thatch, feed trough & leather harness rack, and crisp
#    Dino Footprint & Speckled Egg Pictogram Plaque in signSlot (2, 3, 4, 1).
# ==============================================================================
def build_dino_tamer_corral_lodge(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(128, 96, pal)
    c = cv.c

    # --- A. Grounded Contact Shadow & Basalt Foundation Plinth (y=83..95) ---
    cv.rect(12, 91, 121, 94, c("kuro", 1))
    cv.hline(15, 122, 95, c("kuro", 2))
    cv.rect(9, 89, 119, 92, c("kuro", 0))
    _paint_fieldstone_ring(cv, 9, 118, 82, 90, seed=101, mossy=True)

    # --- B. Stout Saddle-Notched Horizontal Log Barn Walls (x=10..117, y=47..83) ---
    cv.rect(10, 47, 117, 83, c("wood", 0))
    for ly in range(48, 83):
        course = (ly - 48) // 5
        in_course = (ly - 48) % 5
        for lx in range(12, 116):
            sun_bias = 1 if lx < 64 else 0
            grain = _hash2(lx // 4, course, 17) % 3
            if in_course == 0:
                col = c("cedar", 4 + sun_bias if grain > 0 else 3 + sun_bias)
            elif in_course in (1, 2):
                col = c("cha", 4 + sun_bias if grain == 0 else 3 + sun_bias)
            elif in_course == 3:
                col = c("wood", 3 + sun_bias if grain > 0 else 2 + sun_bias)
            else:
                col = c("darkwood", 2)
            # Subtle bark knot every few logs
            if in_course == 2 and (lx + course * 19) % 27 == 0:
                col = c("wood", 1)
            cv.px(lx, ly, col)

    # Protruding Saddle-Notched Round Log Ends on West (x=6..13) & East (x=114..121) Corners
    for cy_log in range(49, 82, 5):
        # West sunlit log butts
        cv.bevel_box(6, cy_log, 12, cy_log + 4, c("cedar", 5), c("cream", 5), c("wood", 2), c("wood", 0))
        cv.px(9, cy_log + 2, c("wood", 3))
        cv.px(8, cy_log + 2, c("cedar", 6))
        # East shaded log butts
        cv.bevel_box(115, cy_log, 121, cy_log + 4, c("cedar", 3), c("cedar", 4), c("wood", 1), c("wood", 0))
        cv.px(118, cy_log + 2, c("wood", 2))

    # Vertical Timber & Lashed Bone Support Pillars framing Center Portal & Wings
    for px0, sunlit in [(38, True), (85, False)]:
        cv.bevel_box(px0, 47, px0 + 4, 84, c("wood", 4 if sunlit else 3), c("cedar", 5), c("wood", 1), c("darkwood", 0))
        for ry_tie in (52, 63, 74):
            cv.hline(px0, px0 + 4, ry_tie, c("floorwood", 4 if sunlit else 3))
            cv.hline(px0, px0 + 4, ry_tie + 1, c("floorwood", 1))

    # --- C. 3/4 Log-and-Bone Barn Roof with Layered Mossy Fern Thatch (y=3..48) ---
    # Deep 3/4 pitched trapezoid from ridge (y=9, x=18..109) down to wide eaves (y=46, x=4..123)
    for y in range(9, 47):
        t = (y - 9) / 37.0
        half_span = int(round(45.5 + t * 14.0))
        rx0 = 64 - half_span
        rx1 = 63 + half_span
        tier_row = (y - 9) % 7
        tier_idx = (y - 9) // 7
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.px(x, y, c("foliage", 0) if y % 2 == 0 else c("wood", 0))
                continue
            sunlit = (x < 68) and (y < 36)
            tuft = _hash2(x // 2, y, 203) % 7
            fern_patch = ((_hash2(x // 5, tier_idx, 311) + (1 if y < 28 else 0)) % 5) < 3

            if tier_row == 6:
                # Crisp scalloped frond-and-thatch tier shadow lip
                jag = (x + tier_idx * 3) % 4
                if jag == 0:
                    col = c("foliage", 1) if fern_patch else c("straw", 1)
                else:
                    col = c("foliage", 0) if fern_patch else c("wood", 1)
            elif fern_patch:
                # Lush emerald mossy fern thatch bundles
                if tier_row <= 1:
                    col = c("green", 5 if (sunlit and tuft < 3) else 4) if sunlit else c("midori", 4)
                elif tier_row <= 3:
                    col = c("foliage", 5 if (sunlit and tuft < 4) else 4) if sunlit else c("foliage", 3)
                else:
                    col = c("moss", 3 if sunlit else 2) if tuft < 3 else c("foliage", 2)
            else:
                # Golden cured cycad-straw & reed thatch underlayer
                if tier_row <= 1:
                    col = c("straw", 5 if (sunlit and tuft < 4) else 4)
                elif tier_row <= 3:
                    col = c("straw", 4 if sunlit else 3) if tuft < 5 else c("yellow", 3)
                else:
                    col = c("straw", 2 if sunlit else 1)
            cv.px(x, y, col)

    # Heavy Stout Ridge Log + Rawhide Lashings (x=15..112, y=6..11)
    cv.bevel_box(15, 6, 112, 11, c("wood", 4), c("cedar", 6), c("wood", 1), c("darkwood", 0))
    for lx_lash in range(24, 106, 14):
        cv.rect(lx_lash, 6, lx_lash + 2, 11, c("floorwood", 4 if lx_lash < 68 else 3))
        cv.vline(lx_lash - 1, 6, 11, c("wood", 1))
        cv.px(lx_lash + 1, 7, c("cream", 5))

    # Curved Bleached Sauropod/Mammoth Rib Rafters Hugging the 3/4 Roof Slope
    for rib_top_x, rib_bot_x in [(25, 16), (44, 38), (64, 64), (83, 89), (102, 111)]:
        sun_rib = rib_top_x <= 64
        for y in range(8, 46):
            rt = (y - 8) / 37.0
            curve = math.sin(rt * math.pi) * (-1.6 if rib_top_x < 64 else (1.6 if rib_top_x > 64 else 0.0))
            cx_r = int(round(rib_top_x + (rib_bot_x - rib_top_x) * rt + curve))
            cv.px(cx_r - 2, y, c("wood", 1))
            cv.px(cx_r - 1, y, c("cream", 6 if (sun_rib and y < 28) else 5))
            cv.px(cx_r, y, c("cream", 4 if sun_rib else 3))
            cv.px(cx_r + 1, y, c("straw", 2))
            if y in (16, 28, 40):
                # Sinew cross-lashing tying rib to roof purlins
                cv.hline(cx_r - 2, cx_r + 1, y, c("floorwood", 3))
        # Protruding carved rib tip at roof eave (y=46..48)
        cv.rect(rib_bot_x - 1, 45, rib_bot_x, 48, c("cream", 5 if sun_rib else 3))
        cv.px(rib_bot_x - 2, 46, c("wood", 0))
        cv.px(rib_bot_x + 1, 46, c("wood", 0))

    # Crossed Dino-Horn Gable Finials at West & East Ridge Ends (y=1..9)
    left_finial = [
        ".DD....DD.",
        "DWWDDDDWWD",
        ".DWWCCWWD.",
        "..DCCCCD..",
        "...DOOD...",
    ]
    cmap_finial = {
        "D": c("wood", 0),
        "W": c("cream", 6),
        "C": c("cream", 4),
        "O": c("aka", 4),
    }
    cv.stamp(13, 2, left_finial, cmap_finial)
    cv.stamp(105, 2, left_finial, {**cmap_finial, "W": c("cream", 5), "C": c("cream", 3)})

    # Woven Hatchery Warm-Air Roof Dormer Vent on Upper-Left Slope (x=27..40, y=13..24)
    cv.bevel_box(27, 14, 40, 20, c("wood", 4), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    cv.hline(28, 39, 13, c("moss", 4))
    cv.rect(29, 19, 38, 23, c("darkwood", 0))
    for vx in range(30, 38, 2):
        cv.vline(vx, 20, 22, c("orange", 4 if vx < 34 else 3))
    cv.hline(28, 39, 24, c("cedar", 3))

    # Projecting Notched Log Eave Fascia & Drip Shadow (y=45..49)
    cv.hline(4, 123, 46, c("wood", 3))
    cv.hline(4, 123, 47, c("darkwood", 1))
    cv.hline(10, 117, 48, c("darkwood", 0))
    for ex in range(10, 119, 8):
        cv.rect(ex, 45, ex + 2, 47, c("cedar", 5 if ex < 64 else 3))
        cv.px(ex + 1, 46, c("wood", 2))

    # --- D. Signboard Plaque: signSlot = {"dx": 2, "dy": 3, "w": 4, "h": 1} (x=32..95, y=48..63) ---
    # Heavy Charred-Driftwood & Mammoth-Bone Plaque with Raptor Footprint + Speckled Egg in Nest
    cv.rect(33, 49, 94, 62, c("darkwood", 0))
    cv.bevel_box(34, 50, 93, 61, c("kuro", 0), c("cedar", 5), c("wood", 2))
    cv.rect(36, 51, 91, 60, c("kuro", 0))
    cv.hline(36, 91, 51, c("kuro", 1))
    # Rawhide corner lashings + ivory bone pins
    for bx_p in (34, 91):
        cv.rect(bx_p, 50, bx_p + 2, 52, c("floorwood", 4))
        cv.rect(bx_p, 59, bx_p + 2, 61, c("floorwood", 3))
    for px_pin, py_pin in [(36, 51), (91, 51), (36, 60), (91, 60)]:
        cv.px(px_pin, py_pin, c("cream", 6))

    # Pure Pictogram (ZERO TEXT): Left = 3-Toed Raptor Footprint, Right = Speckled Dino Egg in Nest
    dino_lodge_pictogram = [
        "..W.....W.....W....................WWWW.....",
        ".YY....YYY....YY..................WWCCWW....",
        ".YYO...YYO...YYO.......C.........WWCGGCCW...",
        "..YYO..YYO..YYO.......CCC........WCCCCCCW...",
        "...YYYYYYYYYYY........CCC........WCGCCGGCW..",
        "....YYYYYYYYY..........C.........WCCCCCCW...",
        ".....OYYYYYO...................NNNOOOOOONNN.",
        "......OOOOO.....................NNNNNNNNNN..",
    ]
    cv.stamp(
        41,
        52,
        dino_lodge_pictogram,
        {
            "W": c("cream", 6),
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "C": c("cream", 5),
            "G": c("foliage", 5),
            "N": c("floorwood", 4),
        },
    )

    # --- E. Center Tamer Barn Double Portal & Warm Hatchery Threshold (x=43..84, y=63..92) ---
    # Stout Bone-Tusk & Timber Portal Arch/Frame
    cv.bevel_box(43, 63, 84, 90, c("wood", 3), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    cv.rect(45, 63, 82, 66, c("cedar", 4))
    cv.hline(45, 82, 63, c("cream", 5))
    # Bleached mammoth-tusk jamb braces flanking doorway
    for tx_j, sunlit in [(45, True), (79, False)]:
        cv.rect(tx_j, 66, tx_j + 2, 89, c("cream", 5 if sunlit else 3))
        cv.vline(tx_j, 66, 89, c("cream", 6 if sunlit else 4))
        cv.vline(tx_j + 2, 66, 89, c("straw", 2))
        for ty_b in (70, 78, 85):
            cv.hline(tx_j, tx_j + 2, ty_b, c("aka", 4))

    # Open Barn Interior: warm brazier light on left, golden nest straw + partial egg silhouette inside
    cv.rect(48, 67, 78, 88, c("darkwood", 0))
    cv.rect(49, 68, 62, 87, c("darkwood", 1))
    # Hanging interior bone lantern glow
    cv.disc(54.0, 72.0, 3.2, 2.8, c("orange", 2))
    cv.disc(54.0, 72.0, 1.8, 1.6, c("orange", 4))
    cv.px(54, 72, c("yellow", 5))
    # Interior hatchery straw nest + warm egg glint on right half of doorway
    cv.rect(61, 83, 76, 87, c("straw", 3))
    cv.hline(62, 75, 83, c("yellow", 4))
    cv.disc(69.0, 81.0, 3.0, 3.5, c("cream", 5))
    cv.px(68, 80, c("cream", 6))
    cv.px(70, 81, c("foliage", 5))

    # Flagstone Barn Threshold Ramp (x=45..82, y=88..92)
    cv.bevel_box(46, 88, 81, 90, c("stone", 4), c("stone", 5), c("stone", 2), c("stone", 0))
    cv.bevel_box(44, 90, 83, 92, c("stone", 3), c("stone", 4), c("stone", 1), c("stone", 0))

    # --- F. Left Wing: Warm Hatchery Window + Cycad & Meat Feed Trough (x=11..38, y=52..90) ---
    cv.bevel_box(16, 52, 33, 65, c("darkwood", 1), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    for wy in range(54, 64):
        for wx in range(18, 32):
            if wx in (22, 27):
                cv.px(wx, wy, c("cream", 4))  # vertical bone bars
            elif wy >= 60:
                cv.px(wx, wy, c("orange", 5 if (wx + wy) % 2 == 0 else 4))
            else:
                cv.px(wx, wy, c("orange", 3 if wy > 56 else 2))
    cv.px(24, 61, c("yellow", 5))
    cv.px(25, 61, c("cream", 6))
    cv.rect(15, 65, 34, 66, c("cedar", 4))

    # Hollowed Log Feed Trough overflowing with fresh cycad leaves & primeval meat haunch (x=11..39, y=72..90)
    cv.bevel_box(11, 76, 39, 87, c("wood", 3), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    cv.rect(13, 77, 37, 81, c("darkwood", 1))
    # Clustered overlapping green cycad fronds & fern tufts on left of trough
    cycad_fodder = [
        "..DD..DDD..DD..",
        ".DLLDDGGGDDLLD.",
        "DLGGLGGLLGGLGGD",
        "DGGGGGGGGGGGGGD",
        ".DGGGGGGGGGGGD.",
    ]
    cv.stamp(
        12,
        72,
        cycad_fodder,
        {
            "D": c("foliage", 0),
            "L": c("green", 5),
            "G": c("foliage", 5),
        },
    )
    # Cured red dino-meat ribs & outlined marrow bone on right of trough
    meat_rib = [
        ".....DDDDD.",
        ".DDDDDWWWD.",
        "DRRRRMWWDD.",
        "DMMMMMRRRD.",
        ".DRRRRRRD..",
    ]
    cv.stamp(
        28,
        72,
        meat_rib,
        {
            "D": c("red", 0),
            "M": c("red", 5),
            "R": c("red", 4),
            "W": c("cream", 6),
        },
    )
    # Stone trough chocks
    cv.bevel_box(12, 86, 17, 90, c("stone", 4), c("stone", 5), c("stone", 2), c("stone", 0))
    cv.bevel_box(33, 86, 38, 90, c("stone", 3), c("stone", 4), c("stone", 1), c("stone", 0))

    # --- G. Right Wing: Leather Raptor-Saddle, Coiled Taming Rope & Bone-Hook Rack (x=90..118, y=52..90) ---
    # Wall-mounted timber peg bar (x=91..114, y=53..56)
    cv.bevel_box(91, 53, 114, 56, c("cedar", 4), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    # Coiled rawhide taming lasso hanging on left peg (x=92..100, y=56..67)
    cv.disc(96.0, 61.5, 4.2, 4.8, c("wood", 0))
    cv.disc(96.0, 61.5, 3.2, 3.8, c("straw", 4))
    cv.disc(96.0, 61.5, 1.5, 1.8, c("wood", 2))
    cv.px(95, 59, c("straw", 5))

    # Red-ochre & tanned-leather Raptor Harness / Collar hanging on right peg (x=103..113, y=56..69)
    cv.bevel_box(103, 56, 113, 67, c("floorwood", 3), c("floorwood", 5), c("floorwood", 1), c("darkwood", 0))
    cv.rect(105, 58, 111, 64, c("aka", 4))
    cv.frame(106, 59, 110, 63, c("cream", 5))
    cv.vline(105, 67, 70, c("floorwood", 3))
    cv.vline(111, 67, 70, c("floorwood", 2))

    # Freestanding A-Frame Raptor Saddle Trestle & Bone Herding Pole at Bottom-Right (x=91..117, y=73..90)
    cv.bevel_box(92, 75, 113, 83, c("floorwood", 3), c("floorwood", 5), c("floorwood", 1), c("darkwood", 0))
    cv.rect(95, 76, 110, 80, c("aka", 3))
    cv.hline(96, 109, 77, c("red", 5))
    cv.px(102, 78, c("cream", 6))
    cv.px(103, 78, c("cream", 5))
    # Trestle legs
    cv.vline(94, 83, 89, c("wood", 2))
    cv.vline(95, 83, 89, c("wood", 0))
    cv.vline(110, 83, 89, c("wood", 2))
    cv.vline(111, 83, 89, c("wood", 0))
    # Outlined bone-hook herding staff on far right (x=113..119, y=65..89)
    hook_head = [
        "..DDDD.",
        ".DWWWWD",
        "DWWDDWD",
        ".DD.DWD",
    ]
    cv.stamp(113, 65, hook_head, {"D": c("darkwood", 0), "W": c("cream", 6)})
    cv.vline(114, 69, 89, c("darkwood", 0))
    cv.vline(115, 69, 89, c("wood", 4))
    cv.vline(116, 69, 89, c("darkwood", 0))

    return cv


# ==============================================================================
# 2. pr-f18-bld-amber-shell-trader.png (6x6 tiles = 96x96 px)
#    Primeval Amber, Shell & Hide Trading Hut — colorful red-ochre patterned
#    hide awning over log frame, strung amber beads & giant ammonite shells,
#    and Glowing Amber Gem & Spiral Ammonite Pictogram in signSlot (1, 2, 4, 1).
# ==============================================================================
def build_amber_shell_trader(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # --- A. Contact Shadow & Coastal Basalt / Shell-Mortar Plinth (y=83..95) ---
    cv.rect(10, 91, 88, 94, c("kuro", 1))
    cv.hline(13, 89, 95, c("kuro", 2))
    cv.rect(8, 88, 86, 92, c("kuro", 0))
    _paint_fieldstone_ring(cv, 8, 87, 82, 90, seed=202, mossy=False)

    # --- B. Upper 3/4 Bundled-Reed & Driftwood Hip Roof + Trade Bundle Rack (y=3..33) ---
    for y in range(8, 33):
        t = (y - 8) / 24.0
        half_w = int(round(27.0 + t * 14.0))
        rx0 = 48 - half_w
        rx1 = 47 + half_w
        band = (y - 8) % 6
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.px(x, y, c("wood", 0))
                continue
            sunlit = x < 50
            grain = _hash2(x // 2, y, 409) % 5
            if band == 5:
                col = c("wood", 1) if (x + y) % 3 != 0 else c("straw", 1)
            elif band <= 1:
                col = c("straw", 5 if (sunlit and grain < 3) else 4)
            elif band <= 3:
                col = c("straw", 4 if sunlit else 3) if grain < 4 else c("yellow", 3)
            else:
                col = c("straw", 2 if sunlit else 1)
            # Diagonal sinew roof-net binding lines
            if (x + y) % 13 == 0 or (x - y) % 13 == 0:
                col = c("floorwood", 3 if sunlit else 2)
            cv.px(x, y, col)

    # Driftwood Ridge Pole + Mammoth-Ivory Trade Tusk Finials (x=17..78, y=4..10)
    cv.bevel_box(19, 5, 76, 9, c("wood", 4), c("cedar", 6), c("wood", 1), c("darkwood", 0))
    for lx in range(26, 72, 11):
        cv.rect(lx, 5, lx + 1, 9, c("aka", 4))
    # Upcurved ivory trade tusks at ridge ends
    for tx0, flip in [(14, False), (76, True)]:
        tusk_rows = [
            "DW..." if not flip else "...WD",
            "DWW.." if not flip else "..WWD",
            ".DWWD" if not flip else "DWWD.",
            "..DDD" if not flip else "DDD..",
        ]
        cv.stamp(tx0, 3, tusk_rows, {"D": c("wood", 0), "W": c("cream", 6 if not flip else 4)})

    # Bundled Rolled Spotted-Pelt & Nacre Shell Cargo lashed atop Left Roof Slope (x=24..41, y=12..21)
    cv.bevel_box(24, 13, 40, 20, c("cha", 5), c("cha", 7), c("cha", 3), c("wood", 0))
    for sx_spot, sy_spot in [(27, 15), (31, 17), (35, 15), (37, 18)]:
        cv.px(sx_spot, sy_spot, c("wood", 1))
    cv.vline(29, 13, 20, c("aka", 4))
    cv.vline(35, 13, 20, c("aka", 4))

    # --- C. Upper Timber Frieze & Signboard Slot: signSlot = (1, 2, 4, 1) -> x=16..79, y=32..47 ---
    cv.bevel_box(10, 32, 85, 47, c("wood", 3), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    # Corner bone-medallion bosses on outer pillars (x=11..15 and x=80..84)
    for mx in (12, 81):
        cv.bevel_box(mx, 36, mx + 2, 43, c("cream", 5), c("cream", 6), c("straw", 2), c("wood", 0))

    # Framed Obsidian & Driftwood Signboard Plaque inside x=16..79, y=32..47
    cv.rect(17, 33, 78, 46, c("darkwood", 0))
    cv.bevel_box(18, 34, 77, 45, c("kuro", 0), c("floorwood", 5), c("floorwood", 2))
    cv.rect(20, 35, 75, 44, c("kuro", 0))
    cv.hline(20, 75, 35, c("kuro", 1))
    for rx_p, ry_p in [(19, 35), (76, 35), (19, 44), (76, 44)]:
        cv.px(rx_p, ry_p, c("cream", 6))

    # Pure Pictogram (ZERO TEXT): Left = Glowing Faceted Amber Gem, Right = Spiral Ammonite Shell
    amber_shell_pictogram = [
        "...YYYYYY...............WWWWWWW...",
        "..YYWWWWYY.............WWCCCCCWW..",
        ".YYWWOOYYYY...GG......WWCC...CCWW.",
        ".YWWOOOOYRY...GG......WCC.WWW.CCGG",
        ".YYOOOOORRY...........WCC.W..CCCGG",
        "..YYOOORRY............WWCCCCCCCW..",
        "...YYRRRY..............WWCCCCCBB..",
        "....YYYY................BBBBBBB...",
    ]
    cv.stamp(
        23,
        36,
        amber_shell_pictogram,
        {
            "W": c("white", 6),
            "Y": c("yellow", 5),
            "O": c("orange", 5),
            "R": c("orange", 3),
            "G": c("glass", 5),
            "C": c("cream", 5),
            "B": c("cha", 5),
        },
    )
    # Tiny amber sparkle rays beside the gem
    for rx_s, ry_s in [(21, 37), (21, 42), (35, 37), (35, 42)]:
        cv.px(rx_s, ry_s, c("yellow", 5))

    # --- D. Projecting 3/4 Red-Ochre Geometric-Patterned Hide Awning (x=5..90, y=47..62) ---
    for y in range(47, 61):
        t = (y - 47) / 13.0
        ax0 = int(round(9 - t * 4.0))
        ax1 = int(round(86 + t * 4.0))
        for x in range(ax0, ax1 + 1):
            if x in (ax0, ax1):
                cv.px(x, y, c("aka", 0))
                continue
            sunlit = x < 50
            # Primeval red-ochre & cream step-chevron tribal pattern on cured hide!
            zig = abs(((x - 8) % 12) - 6)
            dy_rel = y - 47
            if dy_rel in (0, 1):
                col = c("aka", 4 if sunlit else 3)
            elif dy_rel in (12, 13):
                col = c("aka", 3 if sunlit else 2)
            elif abs(dy_rel - 3 - (zig // 2)) == 0:
                col = c("cream", 6 if sunlit else 5)
            elif abs(dy_rel - 6 - (zig // 2)) <= 1:
                col = c("red", 4 if sunlit else 3) if (x + y) % 2 == 0 else c("aka", 5 if sunlit else 4)
            elif abs(dy_rel - 9 - (zig // 2)) == 0:
                col = c("yellow", 5 if sunlit else 4)
            else:
                col = c("cha", 6 if (sunlit and dy_rel < 6) else (5 if sunlit else 4))
            # Stretched hide pole ribs every 19px
            if x in (26, 47, 69):
                col = c("wood", 3 if sunlit else 2)
            cv.px(x, y, col)

    # Scalloped Hide Valance Fringe + Bone Tassel Beads at y=61..63
    for x in range(5, 91):
        mod = x % 6
        if mod in (0, 5):
            cv.px(x, 61, c("aka", 0))
        else:
            cv.px(x, 61, c("aka", 4 if x < 48 else 3))
            cv.px(x, 62, c("aka", 2))
            if mod in (2, 3):
                cv.px(x, 63, c("cream", 5))

    # --- E. Open Timber Bazaar Interior, Hanging Amber Beads & Center Doorway (y=62..91) ---
    # Lower hut timber frame (x=10..85, y=62..83)
    cv.rect(10, 62, 85, 83, c("wood", 2))
    for px_post, sunlit in [(10, True), (33, True), (60, False), (82, False)]:
        cv.bevel_box(px_post, 62, px_post + 3, 84, c("wood", 4 if sunlit else 3), c("cedar", 5), c("wood", 1), c("darkwood", 0))

    # Strings of Glowing Golden Amber Beads & Iridescent Shells draped across bays (y=63..71)
    for bx_start, bx_end in [(14, 32), (64, 81)]:
        mid = (bx_start + bx_end) / 2.0
        for x in range(bx_start, bx_end + 1):
            sag = int(round(3.2 * (1.0 - ((x - mid) / 9.5) ** 2)))
            by = 64 + max(0, sag)
            if x % 3 == 0:
                cv.px(x, by, c("orange", 5))
                cv.px(x, by + 1, c("yellow", 5))
            elif x % 3 == 1:
                cv.px(x, by, c("glass", 6))
                cv.px(x, by + 1, c("teal", 4))
            else:
                cv.px(x, by, c("straw", 3))

    # Center Walk-In Trader Entrance (`dx=2..3` -> x=32..63, portal x=35..59, y=63..90)
    cv.rect(36, 63, 59, 88, c("darkwood", 0))
    cv.rect(37, 64, 58, 70, c("darkwood", 1))
    # Warm interior amber-resin lamp + back-wall shell display shelf inside doorway
    cv.hline(39, 56, 72, c("wood", 4))
    for sx in (41, 46, 51, 55):
        cv.px(sx, 70, c("yellow", 5) if sx % 2 == 1 else c("glass", 6))
        cv.px(sx, 71, c("orange", 4) if sx % 2 == 1 else c("pink", 4))
    cv.disc(43.0, 67.0, 2.2, 2.0, c("orange", 4))
    cv.px(43, 67, c("yellow", 5))
    # Stone & shell-inlaid entrance step (x=34..61, y=88..92)
    cv.bevel_box(35, 88, 60, 90, c("cream", 4), c("cream", 6), c("stone", 2), c("stone", 0))
    cv.bevel_box(33, 90, 62, 92, c("stone", 4), c("stone", 5), c("stone", 1), c("stone", 0))

    # --- F. Left Bazaar Display Counter: Glowing Raw Amber Chunks & Giant Ammonite (x=10..33, y=71..89) ---
    cv.rect(14, 65, 32, 73, c("darkwood", 1))
    cv.bevel_box(10, 74, 33, 86, c("wood", 4), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    cv.hline(11, 32, 75, c("aka", 4))  # red-ochre trade cloth runner
    cv.hline(11, 32, 76, c("red", 5))
    # Glowing Golden Amber Cluster on left side of counter (x=12..20, y=68..75)
    amber_cluster = [
        "...DDD...",
        "..DWYYD..",
        ".DWYYYYD.",
        "DWYOOOOYD",
        "DYYOOOORD",
        ".DRRRRRD.",
    ]
    cv.stamp(
        12,
        69,
        amber_cluster,
        {
            "D": c("orange", 0),
            "W": c("white", 6),
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "R": c("rooftile", 3),
        },
    )
    # Giant Spiral Ammonite Shell standing on wooden cradle (x=22..32, y=66..75)
    ammonite_prop = [
        "..DDDDDD..",
        ".DWWWWCCD.",
        "DWCcDDcCCD",
        "DWCDWWDCCD",
        "DCCDWcDCCD",
        ".DCCCCCCD.",
        "..DDDDDD..",
    ]
    cv.stamp(
        22,
        68,
        ammonite_prop,
        {
            "D": c("wood", 0),
            "W": c("cream", 6),
            "C": c("cream", 4),
            "c": c("cha", 4),
        },
    )

    # --- G. Right Bazaar Display: Stretched Spotted Pelt + Basket of Nacre Conch Shells (x=62..87, y=65..90) ---
    # Stretched Sabertooth/Leopard Pelt Rack on Right Facade (x=64..82, y=66..81)
    cv.bevel_box(64, 66, 82, 81, c("wood", 3), c("cedar", 4), c("wood", 1), c("darkwood", 0))
    cv.rect(66, 68, 80, 79, c("floorwood", 4))
    cv.rect(67, 69, 78, 77, c("floorwood", 5))
    for px_s, py_s in [(68, 70), (72, 71), (76, 70), (70, 74), (74, 75), (77, 73), (69, 77)]:
        cv.px(px_s, py_s, c("darkwood", 1))
        cv.px(px_s + 1, py_s, c("orange", 3))

    # Woven Reed Basket overflowing with Pink & Cyan Nacre Shells in front-right (x=66..86, y=79..90)
    cv.bevel_box(67, 81, 85, 89, c("straw", 3), c("straw", 5), c("straw", 1), c("wood", 0))
    for by_w in (83, 86):
        for bx_w in range(68, 85, 2):
            cv.px(bx_w, by_w, c("floorwood", 3))
    # Pearlescent pink conch + turquoise shells heaped on top (y=77..81)
    conch_heap = [
        "..DDDD..DDDD...",
        ".DPPPDDGGGGWD..",
        "DPPpPPDGGWWGGDD",
        "DPPPPPDGGGGGGYD",
    ]
    cv.stamp(
        69,
        77,
        conch_heap,
        {
            "D": c("wood", 0),
            "P": c("pink", 4),
            "p": c("pink", 5),
            "G": c("glass", 5),
            "W": c("white", 6),
            "Y": c("yellow", 5),
        },
    )

    # --- H. Strung Amber-Bead & Iridescent Nacre-Shell Garlands Draped Under Awning (y=62..69) ---
    # Painted LAST so garlands hang cleanly in front of left/right upper bays and portal!
    for bx_start, bx_end in [(14, 32), (37, 58), (64, 81)]:
        mid = (bx_start + bx_end) / 2.0
        half_span = max(4.0, (bx_end - bx_start) / 2.0)
        for x in range(bx_start, bx_end + 1):
            norm = (x - mid) / half_span
            sag = int(round(3.0 * (1.0 - norm * norm)))
            by = 63 + max(0, sag)
            if x % 4 == 0:
                cv.px(x, by, c("yellow", 5))
                cv.px(x, by + 1, c("orange", 4))
            elif x % 4 == 2:
                cv.px(x, by, c("glass", 6))
                cv.px(x, by + 1, c("pink", 4))
            else:
                cv.px(x, by, c("straw", 4))

    return cv


# ==============================================================================
# 3. pr-f18-bld-herbalist-medicine-hut.png (6x6 tiles = 96x96 px)
#    Jungle Medicine-Woman Apothecary Hut — woven cycad-frond conical/gable 3/4
#    roof, hanging dried herb bundles & gourd flasks, and crisp Stone Mortar-Pestle
#    & Fern Leaf Pictogram in signSlot (1, 3, 4, 1).
# ==============================================================================
def build_herbalist_medicine_hut(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(96, 96, pal)
    c = cv.c

    # --- A. Contact Shadow & Mossy River-Cobble Apothecary Base (y=83..95) ---
    cv.rect(12, 91, 86, 94, c("kuro", 1))
    cv.hline(15, 87, 95, c("kuro", 2))
    cv.rect(10, 88, 84, 92, c("kuro", 0))
    _paint_fieldstone_ring(cv, 11, 84, 82, 90, seed=303, mossy=True)

    # --- B. Rounded Wattle-and-Daub Clay & Jungle-Timber Apothecary Wall (x=13..82, y=49..83) ---
    for y in range(49, 83):
        for x in range(13, 83):
            if x in (13, 82):
                cv.px(x, y, c("wood", 0))
                continue
            # Cylindrical 3/4 shading across the warm clay-daub wall
            nx = (x - 47.5) / 34.5
            grain = _hash2(x // 2, y // 2, 512) % 6
            if nx < -0.55:
                col = c("cream", 4 if grain > 1 else 3)
            elif nx < 0.15:
                col = c("cream", 5 if grain < 4 else 4)
            elif nx < 0.58:
                col = c("cream", 3 if grain < 4 else 2)
            else:
                col = c("straw", 2 if grain < 4 else 1)
            # Subtle woven wattle reed horizontal courses peeking through clay daub
            if y % 9 == 0 and (x + y) % 5 in (0, 1):
                col = c("straw", 3 if nx < 0.2 else 2)
            cv.px(x, y, col)

    # Stout Bamboo/Jungle-Hardwood Vertical Frame Posts (x=14, 32, 61, 79)
    for px_p, sunlit in [(14, True), (32, True), (61, False), (79, False)]:
        cv.bevel_box(px_p, 49, px_p + 2, 83, c("wood", 4 if sunlit else 3), c("cedar", 5), c("wood", 1), c("darkwood", 0))
        for ny_node in (56, 65, 74):
            cv.hline(px_p, px_p + 2, ny_node, c("straw", 4 if sunlit else 3))

    # --- C. 3/4 Woven Cycad-Frond Conical/Gable Botanical Roof (y=3..49) ---
    # Sculpted rounded-cone/bell 3/4 silhouette from crown (y=8, x=36..59) to wide frond eaves (y=48, x=5..90)
    for y in range(8, 49):
        t = (y - 8) / 40.0
        half_w = int(round(11.5 + (t ** 0.82) * 31.0))
        rx0 = 48 - half_w
        rx1 = 47 + half_w
        frond_tier = (y - 8) // 8
        in_tier = (y - 8) % 8
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.px(x, y, c("foliage", 0))
                continue
            nx = (x - 47.5) / max(1.0, float(half_w))
            sunlit = (nx < 0.18) and (y < 40)
            vein = (x + frond_tier * 3) % 5
            leaf_var = _hash2(x, frond_tier, 613) % 5

            if in_tier == 7:
                # Serrated cycad frond tips overlapping the course below!
                if vein in (0, 4):
                    col = c("foliage", 0)
                elif sunlit:
                    col = c("green", 4) if vein == 2 else c("foliage", 2)
                else:
                    col = c("foliage", 2 if vein == 2 else 1)
            elif in_tier == 0:
                # Woven rattan/bamboo binding band across top of frond course
                if x % 3 == 0:
                    col = c("straw", 5 if sunlit else 3)
                else:
                    col = c("yellow", 4 if sunlit else 2)
            else:
                # Pinnate cycad palm leaflet ribs!
                if vein == 2:
                    # Bright central frond rachis stem
                    col = c("lawn", 5) if sunlit else c("midori", 5 if nx < 0.5 else 3)
                elif sunlit:
                    if in_tier <= 3:
                        col = c("foliage", 6 if leaf_var == 0 else 5) if nx < -0.15 else c("green", 4)
                    else:
                        col = c("foliage", 4 if leaf_var < 3 else 3)
                else:
                    if nx < 0.55:
                        col = c("foliage", 3 if in_tier <= 3 else 2)
                    else:
                        col = c("foliage", 2 if in_tier <= 2 else 1)
            cv.px(x, y, col)

    # Carved Antler & Unfurling Fern-Crozier Medicine Totem Crown (x=39..56, y=1..10)
    totem_crown = [
        "..DD..DDDD..DD..",
        ".DWWDDGGGGDDWWD.",
        "..DWWGGLLGGWWD..",
        "...DDGLLLLGDD...",
        "....DDGGGGDD....",
        "...DSSSSSSSSSD..",
        "...DWWWWWWWWWD..",
    ]
    cv.stamp(
        40,
        2,
        totem_crown,
        {
            "D": c("foliage", 0),
            "W": c("cream", 6),
            "G": c("foliage", 5),
            "L": c("green", 5),
            "S": c("floorwood", 4),
        },
    )

    # Terracotta Herbal-Brew Vent Chimney on Right Roof Slope + Wispy Sage Steam (x=65..75, y=6..23)
    cv.bevel_box(66, 12, 74, 22, c("aka", 3), c("aka", 5), c("aka", 1), c("wood", 0))
    cv.bevel_box(65, 10, 75, 13, c("aka", 4), c("aka", 6), c("aka", 2), c("wood", 0))
    cv.hline(67, 73, 11, c("darkwood", 0))
    # Tiny binary-alpha aromatic herbal steam puffs above chimney
    for sx_p, sy_p, scol in [(70, 8, c("moss", 5)), (71, 7, c("white", 5)), (72, 5, c("moss", 4)), (73, 4, c("moss", 5))]:
        cv.px(sx_p, sy_p, scol)
        cv.px(sx_p + 1, sy_p, c("moss", 3))

    # --- D. Signboard Plaque: signSlot = {"dx": 1, "dy": 3, "w": 4, "h": 1} (x=16..79, y=48..63) ---
    # Lashed Cedar & Rattan Apothecary Signboard with Stone Mortar-Pestle + Pinnate Fern Leaf
    cv.rect(17, 49, 78, 62, c("foliage", 0))
    cv.bevel_box(18, 50, 77, 61, c("kuro", 0), c("straw", 5), c("wood", 2))
    cv.rect(20, 51, 75, 60, c("foliage", 0))
    cv.hline(20, 75, 51, c("kuro", 0))
    for bx_lash in (18, 75):
        cv.rect(bx_lash, 50, bx_lash + 2, 52, c("straw", 5))
        cv.rect(bx_lash, 59, bx_lash + 2, 61, c("straw", 4))

    # Pure Pictogram (ZERO TEXT): Left = Stone Mortar & Bone Pestle, Right = Pinnate Jungle Fern Frond
    herbalist_pictogram = [
        "...........PP.......................GGG.....",
        "..........PP.....................LLLGGLLL...",
        "...GGG...PP........................GG.......",
        ".WWWWWWWWWWWW.......YY..........LLLGGLLL....",
        ".WSSSSSSSSSSW.......OO............GG........",
        "..WSSSSSSSSW...................LLLGGLLL.....",
        "...WSSSSSSW......................GG.........",
        "...SSSSSSSS....................GGG..........",
    ]
    cv.stamp(
        24,
        52,
        [r.rstrip() for r in herbalist_pictogram],
        {
            "P": c("cream", 6),
            "G": c("foliage", 6),
            "W": c("stone", 6),
            "S": c("stone", 4),
            "Y": c("yellow", 5),
            "O": c("orange", 4),
            "L": c("green", 5),
        },
    )

    # --- E. Hanging Dried Herb Bundles & Calabash Gourd Flasks under Eaves (y=49..67) ---
    # Left eave overhang: crimson blossom bundle + emerald herb sprig (x=6..14, y=49..63)
    cv.vline(9, 49, 53, c("straw", 4))
    herb_bundle_left = [
        "..DDD..",
        ".DGGGD.",
        "DRRRRRD",
        "DRMMMRD",
        ".DPPPD.",
        "..DDD..",
    ]
    cv.stamp(
        6,
        53,
        herb_bundle_left,
        {
            "D": c("foliage", 0),
            "G": c("foliage", 5),
            "R": c("red", 4),
            "M": c("red", 5),
            "P": c("pink", 5),
        },
    )
    # Stoppered calabash gourd on right eave overhang (x=82..89, y=49..63)
    cv.vline(85, 49, 53, c("straw", 4))
    gourd_rows = [
        "..DDD..",
        ".DYYYD.",
        ".DOOOD.",
        "DYYYYOD",
        "DYYYYOD",
        ".DOOOD.",
        "..DDD..",
    ]
    cv.stamp(82, 53, gourd_rows, {"D": c("wood", 0), "Y": c("yellow", 5), "O": c("orange", 4)})

    # Additional Herb & Gourd Swags flanking Center Doorway (x=21..30 and x=65..74, y=63..71)
    for hx0, blossom_col in [(22, c("pink", 4)), (66, c("orange", 5))]:
        cv.hline(hx0, hx0 + 6, 63, c("straw", 4))
        for dx_h in (1, 3, 5):
            cv.vline(hx0 + dx_h, 64, 68, c("foliage", 4 if dx_h != 3 else 5))
            cv.px(hx0 + dx_h, 69, blossom_col)
        cv.outline_transparent(hx0 - 1, 63, hx0 + 7, 70, c("foliage", 0))

    # --- F. South Apothecary Doorway & Luminous Herbal Cauldron Interior (x=35..60, y=64..92) ---
    cv.bevel_box(35, 63, 60, 89, c("wood", 4), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    # Vine-draped arched timber lintel
    cv.hline(36, 59, 64, c("foliage", 4))
    cv.px(38, 65, c("green", 5))
    cv.px(56, 65, c("green", 5))
    cv.rect(38, 66, 57, 88, c("darkwood", 0))
    # Glowing emerald-cyan herbal cauldron & hearth embers visible inside hut!
    cv.disc(47.5, 82.0, 5.2, 3.5, c("kuro", 2))
    cv.hline(44, 51, 79, c("teal", 5))
    cv.hline(45, 50, 78, c("foliage", 6))
    cv.px(47, 76, c("lawn", 5))
    cv.px(49, 75, c("white", 6))
    cv.hline(45, 50, 86, c("orange", 4))
    cv.px(47, 86, c("yellow", 5))

    # Moss-edged River Flagstone Threshold Steps (x=34..61, y=88..92)
    cv.bevel_box(36, 88, 59, 90, c("stone", 4), c("stone", 6), c("stone", 2), c("stone", 0))
    cv.bevel_box(34, 90, 61, 92, c("stone", 3), c("stone", 5), c("stone", 1), c("stone", 0))

    # --- G. Exterior Apothecary Workbenches: Grinding Mortar Table & Drying Rack (y=72..90) ---
    # Left stone & timber grinding bench with basalt mortar + colorful pigment/herb bowls (x=9..33, y=74..90)
    cv.bevel_box(10, 77, 33, 86, c("wood", 3), c("cedar", 5), c("wood", 1), c("darkwood", 0))
    # Basalt mortar + outlined bone pestle on left of bench
    cv.bevel_box(12, 72, 19, 77, c("stone", 4), c("stone", 6), c("stone", 2), c("stone", 0))
    cv.hline(14, 17, 72, c("green", 5))
    pestle_stamp = [
        "..DDD",
        ".DWWD",
        "DWWD.",
    ]
    cv.stamp(16, 69, pestle_stamp, {"D": c("wood", 0), "W": c("cream", 6)})
    # Two small clay bowls of ground red-ochre & golden pollen on right of bench
    cv.bevel_box(21, 74, 26, 77, c("aka", 3), c("aka", 5), c("aka", 1), c("wood", 0))
    cv.hline(22, 25, 74, c("red", 5))
    cv.bevel_box(27, 74, 32, 77, c("cha", 4), c("cha", 6), c("cha", 2), c("wood", 0))
    cv.hline(28, 31, 74, c("yellow", 5))

    # Right woven reed herb-drying rack + stoppered clay medicine amphora (x=63..86, y=71..90)
    cv.bevel_box(63, 73, 77, 86, c("straw", 3), c("straw", 5), c("wood", 2), c("wood", 0))
    cv.rect(65, 75, 75, 78, c("foliage", 4))
    cv.hline(66, 74, 76, c("green", 5))
    cv.rect(65, 80, 75, 83, c("aka", 4))
    cv.hline(66, 74, 81, c("orange", 5))
    # Tall clay apothecary jar beside rack (x=78..86, y=76..89)
    amphora = [
        "..DDDD..",
        "..DYYD..",
        ".DAAAAD.",
        "DAAAAAAD",
        "DAAaaAAD",
        "DAAAAAAd",
        ".DddddD.",
        "..DDDD..",
    ]
    cv.stamp(
        78,
        78,
        amphora,
        {
            "D": c("wood", 0),
            "Y": c("straw", 5),
            "A": c("aka", 5),
            "a": c("cream", 5),
            "d": c("aka", 2),
        },
    )

    return cv


# ==============================================================================
# 4. pr-f18-bld-hide-round-yurt.png (5x5 tiles = 80x80 px)
#    Stitched Mammoth-Hide & Driftwood Family Dwelling — warm cured-pelt
#    dome/cone roof with smoke hole & bone pins, red-ochre geometric trim,
#    and parted hide-flap south entrance.
# ==============================================================================
def build_hide_round_yurt(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(80, 80, pal)
    c = cv.c

    # --- A. Circular Contact Shadow & Basalt Anchor-Stone Ring (y=65..78) ---
    cv.disc(41.5, 71.5, 34.5, 6.2, c("kuro", 1))
    cv.disc(42.5, 72.5, 33.5, 5.5, c("kuro", 2))
    cv.disc(40.0, 70.0, 33.5, 6.0, c("kuro", 0))

    # --- B. Cylindrical Driftwood-Lattice & Cured-Hide Lower Wall (x=9..70, y=44..72) ---
    for y in range(44, 72):
        # Curved elliptical bottom edge for genuine 3/4 round yurt cylinder!
        for x in range(9, 71):
            nx = (x - 39.5) / 30.5
            y_floor = 67.5 + 4.2 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y > int(round(y_floor)):
                continue
            if x in (9, 70) or y == int(round(y_floor)):
                cv.px(x, y, c("cha", 0))
                continue
            pelt_grain = _hash2(x // 2, y // 2, 707) % 6
            if nx < -0.52:
                col = c("cha", 5 if pelt_grain < 4 else 4)
            elif nx < 0.12:
                col = c("cha", 6 if pelt_grain < 4 else 5)
            elif nx < 0.55:
                col = c("cha", 4 if pelt_grain < 4 else 3)
            else:
                col = c("cha", 3 if pelt_grain < 3 else 2)
            # Vertical stitched hide panel seams on cylinder wall
            if x in (20, 59):
                col = c("wood", 1) if y % 2 == 0 else c("cream", 4)
            cv.px(x, y, col)

    # Ring of Heavy River-Cobble & Basalt Anchor Stones along Curved Base (y=66..75)
    for deg in range(185, 356, 14):
        rad = math.radians(deg)
        sx = int(round(39.5 + 30.5 * math.cos(rad)))
        sy = int(round(67.5 - 5.2 * math.sin(rad)))
        if 30 <= sx <= 49:
            continue  # leave doorway clear
        sun_s = sx < 40
        cv.disc(sx, sy, 3.1, 2.2, c("stone", 0))
        cv.disc(sx, sy - 0.3, 2.2, 1.4, c("stone", 4 if sun_s else 3))
        cv.px(sx - 1, sy - 1, c("stone", 5 if sun_s else 4))

    # --- C. Red-Ochre & Bone-Cream Geometric Tribal Frieze Belly Band (y=42..49) ---
    for x in range(8, 72):
        nx = (x - 39.5) / 31.5
        if abs(nx) > 1.0:
            continue
        arc_drop = int(round(2.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        by0 = 42 + arc_drop
        sun_b = nx < 0.15
        zig = abs(((x - 8) % 8) - 4)
        for dy_b in range(7):
            yy = by0 + dy_b
            if x in (8, 71) or dy_b in (0, 6):
                cv.px(x, yy, c("aka", 0))
            elif dy_b in (1, 5):
                cv.px(x, yy, c("cream", 5 if sun_b else 4))
            elif dy_b == 1 + zig:
                cv.px(x, yy, c("yellow", 5 if sun_b else 4))
            else:
                cv.px(x, yy, c("aka", 4 if sun_b else 3) if (x + dy_b) % 2 == 0 else c("red", 3 if sun_b else 2))

    # --- D. 3/4 Stitched Mammoth-Hide Dome/Cone Roof + Smoke Hole & Bone Pins (y=3..45) ---
    dome_cx = 39.5
    dome_cy = 44.0
    dome_rx = 32.5
    dome_ry = 35.5
    for y in range(8, 45):
        for x in range(7, 73):
            nx = (x - dome_cx) / dome_rx
            ny = (y - dome_cy) / dome_ry
            # Conical-dome hybrid profile (slightly peaked at smoke ring, full 3/4 volume)
            r_horiz = abs(nx)
            r_target = 0.28 + 0.72 * ((max(0.0, 1.0 + ny)) ** 0.76)
            if r_horiz > r_target:
                continue
            if r_horiz >= r_target - 0.042:
                cv.px(x, y, c("cha", 0))
                continue

            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny * 0.7)))
            ndotl = max(0.0, -0.50 * nx - 0.52 * ny + 0.69 * nz)
            fur_tex = _hash2(x // 2, y // 2, 811) % 7
            tier_seam = y in (20, 32)

            if tier_seam:
                # Stitched horizontal hide overlap seam with dark sinew & raised pelt lip
                col = c("wood", 1) if x % 3 == 0 else c("cha", 6 if ndotl > 0.48 else 4)
            else:
                if ndotl > 0.82:
                    col = c("cha", 7 if fur_tex < 4 else 6)
                elif ndotl > 0.64:
                    col = c("cha", 6 if fur_tex < 5 else 5)
                elif ndotl > 0.45:
                    col = c("cha", 5 if fur_tex < 5 else 4)
                elif ndotl > 0.26:
                    col = c("cha", 4 if fur_tex < 4 else 3)
                else:
                    col = c("cha", 2 if ndotl > 0.12 else 1)
            cv.px(x, y, col)

    # Curved Driftwood & Mammoth-Rib External Wind-Braces + Ivory Bone Toggle Pins!
    for top_x, bot_x in [(31, 13), (36, 25), (43, 54), (48, 66)]:
        sun_rib = top_x < 40
        for y in range(11, 44):
            rt = (y - 11) / 32.0
            bend = math.sin(rt * math.pi) * (-1.8 if top_x < 40 else 1.8)
            rx_p = int(round(top_x + (bot_x - top_x) * rt + bend))
            cv.px(rx_p, y, c("wood", 1) if y % 3 == 0 else c("cedar", 5 if sun_rib else 3))
            cv.px(rx_p + 1, y, c("wood", 2 if sun_rib else 1))
            if y in (20, 32):
                # Crisp carved ivory bone toggle pin with sinew loop!
                cv.hline(rx_p - 1, rx_p + 2, y - 1, c("wood", 1))
                cv.hline(rx_p - 1, rx_p + 2, y, c("cream", 6 if sun_rib else 5))
                cv.hline(rx_p - 1, rx_p + 2, y + 1, c("wood", 1))
                cv.px(rx_p, y, c("aka", 4))

    # Central Driftwood Compression Hoop Smoke Hole + Protruding Lodgepole Tips (x=29..50, y=1..17)
    lodgepole_crown = [
        "..DD...DD..DD...DD..",
        "..DWD..DWD.DWD..DWD.",
        "...DWD.DWD.DWD.DWD..",
        "...DWD.DWD.DWD.DWD..",
        "....DWDDWDDDWDDWD...",
        "....DWWWWWWWWWWWD...",
    ]
    cv.stamp(
        30,
        3,
        lodgepole_crown,
        {
            "D": c("wood", 0),
            "W": c("cedar", 5),
        },
    )
    # Soft curling hearth-smoke puffs rising from smoke hole (x=40..44, y=1..5)
    cv.px(40, 2, c("cream", 5))
    cv.px(41, 1, c("white", 5))
    cv.px(43, 0, c("stone", 4))

    # Oval 3/4 Smoke Hole Rim & Warm Central Hearth Glow Inside (cx=39.5, cy=12.5)
    cv.disc(39.5, 12.5, 9.5, 4.5, c("wood", 0))
    cv.disc(39.5, 12.5, 8.2, 3.6, c("cedar", 5))
    cv.disc(39.5, 12.8, 6.6, 2.6, c("darkwood", 0))
    cv.hline(36, 43, 14, c("orange", 3))
    cv.hline(38, 41, 14, c("orange", 4))
    # Bone lashing knots on smoke-hole hoop
    for kx in (32, 39, 47):
        cv.rect(kx, 11, kx + 1, 13, c("cream", 6 if kx <= 39 else 4))

    # Sunlit Bone-Framed Round Vent Window on Left Wall (x=14..23, y=52..61)
    cv.disc(18.5, 56.5, 4.5, 4.5, c("wood", 0))
    cv.disc(18.5, 56.5, 3.5, 3.5, c("cream", 5))
    cv.disc(18.5, 56.5, 2.2, 2.2, c("orange", 4))
    cv.px(18, 56, c("yellow", 5))
    cv.hline(16, 21, 56, c("wood", 2))

    # Painted Red-Ochre Clan Sun-Wheel Medallion on Shaded Right Hide Wall (x=59..66, y=52..59)
    clan_sun_motif = [
        "..RRRR..",
        ".RYYYYR.",
        "RYRRRRYR",
        "RYRWWWRY",
        "RYRRRRYR",
        ".RYYYYR.",
        "..RRRR..",
    ]
    cv.stamp(
        59,
        52,
        clan_sun_motif,
        {
            "R": c("aka", 3),
            "Y": c("yellow", 4),
            "W": c("cream", 4),
        },
    )

    # --- F. South Entrance (`dx=2`, x=32..47) with Parted Mammoth-Hide Door Flaps (x=28..51, y=46..76) ---
    # Stout Driftwood & Curved Bone A-Frame Door Hood
    for y in range(47, 74):
        cv.vline(29, y, y, c("darkwood", 0))
        cv.vline(30, y, y, c("cedar", 5))
        cv.vline(31, y, y, c("wood", 3))
        cv.vline(48, y, y, c("wood", 3))
        cv.vline(49, y, y, c("cedar", 3))
        cv.vline(50, y, y, c("darkwood", 0))
    cv.bevel_box(28, 46, 51, 50, c("wood", 4), c("cedar", 6), c("wood", 1), c("darkwood", 0))

    # Small Carved Mammoth-Skull / Horn Protective Family Charm at Lintel Crown (x=35..44, y=43..48)
    skull_charm = [
        "DD......DD",
        "DWWDDDDWWD",
        ".DWWWWWWd.",
        "..DWdWdD..",
        "...DWWd...",
    ]
    cv.stamp(35, 43, skull_charm, {"D": c("wood", 0), "W": c("cream", 6), "d": c("straw", 2)})

    # Warm Hearth-Lit Yurt Interior + Tied-Back Furry Mammoth-Pelt Door Flaps
    cv.rect(32, 51, 47, 73, c("darkwood", 0))
    cv.rect(35, 67, 44, 72, c("darkwood", 1))
    # Glowing family firepit visible inside doorway
    cv.hline(37, 42, 70, c("orange", 4))
    cv.hline(38, 41, 69, c("yellow", 5))
    cv.px(39, 68, c("orange", 5))

    # Left & Right Rolled/Draped Fur-Trimmed Hide Flaps tied to doorposts!
    for y in range(51, 72):
        t_flap = (y - 51) / 20.0
        w_left = max(1, int(round(5.2 * (1.0 - 0.65 * t_flap))))
        w_right = max(1, int(round(5.2 * (1.0 - 0.65 * t_flap))))
        # Left sunlit hide flap + pale fur edge
        for dx_f in range(w_left):
            cv.px(32 + dx_f, y, c("cream", 5) if dx_f == w_left - 1 else c("cha", 6 if dx_f < 2 else 4))
        # Right shaded hide flap + pale fur edge
        for dx_f in range(w_right):
            cv.px(47 - dx_f, y, c("cream", 4) if dx_f == w_right - 1 else c("cha", 4 if dx_f < 2 else 3))
        if y == 60:
            # Red-ochre tieback cords cinching the hide flaps!
            cv.hline(31, 34, y, c("aka", 5))
            cv.hline(45, 48, y, c("aka", 4))

    # Flat River-Flagstone Doorstep Slab (x=30..49, y=72..76)
    cv.bevel_box(31, 72, 48, 74, c("stone", 5), c("cream", 5), c("stone", 2), c("stone", 0))
    cv.bevel_box(29, 74, 50, 76, c("stone", 4), c("stone", 5), c("stone", 1), c("stone", 0))

    # --- G. Cozy Exterior Family Dwelling Props: Split Firewood + Flint Axe & Clay Jar + Woven Basket ---
    # Left stacked driftwood logs + stone-headed splitting axe (x=5..17, y=61..73)
    for lx_log, ly_log in [(6, 69), (11, 69), (8, 66)]:
        cv.bevel_box(lx_log, ly_log, lx_log + 4, ly_log + 3, c("wood", 4), c("cedar", 5), c("wood", 1), c("darkwood", 0))
        cv.px(lx_log + 1, ly_log + 1, c("cream", 5))
    flint_axe = [
        ".DDDD.",
        "DSSSSd",
        ".DDWD.",
        "..DWD.",
    ]
    cv.stamp(9, 62, flint_axe, {"D": c("darkwood", 0), "S": c("stone", 5), "d": c("stone", 2), "W": c("wood", 4)})

    # Right stoppered terracotta water jar + woven grain/berry basket (x=62..75, y=62..74)
    cv.bevel_box(62, 65, 69, 73, c("aka", 4), c("aka", 6), c("aka", 2), c("wood", 0))
    cv.hline(63, 68, 64, c("straw", 5))
    cv.hline(63, 68, 68, c("cream", 5))
    cv.bevel_box(68, 68, 75, 74, c("straw", 4), c("straw", 5), c("straw", 2), c("wood", 0))
    for bx_b in range(69, 75, 2):
        cv.px(bx_b, 70, c("floorwood", 3))
        cv.px(bx_b, 72, c("floorwood", 3))
    cv.hline(70, 73, 67, c("red", 4))
    cv.outline_transparent(69, 66, 74, 68, c("wood", 0))

    return cv


# ==============================================================================
# Strict Programmatic Validation & Staged Batch Runner
# ==============================================================================
SPRITE_BUILDERS = [
    ("pr-f18-bld-dino-tamer-corral-lodge.png", (128, 96), build_dino_tamer_corral_lodge),
    ("pr-f18-bld-amber-shell-trader.png", (96, 96), build_amber_shell_trader),
    ("pr-f18-bld-herbalist-medicine-hut.png", (96, 96), build_herbalist_medicine_hut),
    ("pr-f18-bld-hide-round-yurt.png", (80, 80), build_hide_round_yurt),
]


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], pal: PaletteBank) -> dict[str, int]:
    if img.size != expected_size:
        raise ValueError(f"Size mismatch: got {img.size}, expected {expected_size}")
    px = img.load()
    w, h = img.size
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
    return {
        "w": w,
        "h": h,
        "opaque": opaque,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F18 Prehistoric Hero Buildings B")
    parser.add_argument(
        "--palette",
        type=Path,
        default=Path("harness/object-gen-v2/palettes/prehistoric.json"),
        help="Path to locked prehistoric.json palette",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("tiledata/prehistoric/ogv2-f180/pieces"),
        help="Directory to copy verified 1x PNGs into after staging",
    )
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    with tempfile.TemporaryDirectory(prefix="ogv2-f18-stage-") as tmp_root:
        stage_dir = Path(tmp_root)
        for fname, expected_sz, fn in SPRITE_BUILDERS:
            canvas = fn(pal)
            staged_path = stage_dir / fname
            canvas.save(staged_path)

            reloaded = Image.open(staged_path).convert("RGBA")
            stats = verify_sprite(reloaded, expected_sz, pal)
            if stats["pv"] != 0 or stats["av"] != 0 or stats["pure_black"] != 0:
                raise RuntimeError(f"Validation failed for {fname}: {stats}")

            shutil.copy2(staged_path, args.out_dir / fname)
            if args.preview_dir is not None:
                up = reloaded.resize((expected_sz[0] * 4, expected_sz[1] * 4), Image.Resampling.NEAREST)
                up.save(args.preview_dir / fname, format="PNG")
            summary.append({"file": fname, **stats})

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
