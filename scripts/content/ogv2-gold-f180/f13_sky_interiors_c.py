#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard F180 — Worker F13 (Sky-Island Indoor Furniture C)
=============================================================================
Generates the 6 assigned `sky-island` Indoor Tavern, Forge & Observatory
Furniture C Gold Standard 1x pixel-art sprites locked 100% to
`harness/object-gen-v2/palettes/sky-island.json`:

  1. si-f18-in-tavern-bar-counter.png     (5x3 = 80x48px)
  2. si-f18-in-tavern-round-table.png     (3x3 = 48x48px)
  3. si-f18-in-aether-forge-anvil.png     (4x3 = 64x48px)
  4. si-f18-in-brass-orrery-stand.png     (3x3 = 48x48px)
  5. si-f18-in-wind-organ-pipes.png       (4x4 = 64x64px)
  6. si-f18-in-relic-display-pedestal.png (3x3 = 48x48px)

All sprites enforce:
  - palette_violations == 0 against palettes/sky-island.json
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black (#000000) == 0
  - Zero text/letters anywhere
  - Material-colored soft contours (darkest shade of each material ramp)
  - Crisp 35-45% visible horizontal 3/4 top planes & bespoke micro-props
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = (
    REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
)
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"


# ---------------------------------------------------------------------------
# Locked Palette Bank & Deterministic Texture Hash
# ---------------------------------------------------------------------------


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Strict locked palette accessor with semantic Sky-Island ramp aliases."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: set[Tuple[int, int, int]] = set()
        for name, hex_list in raw["ramps"].items():
            cols = [hex_to_rgba(h) for h in hex_list]
            self.ramps[name] = cols
            for r, g, b, _ in cols:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black detected in palette ramp {name}")
                self.allowed_rgb.add((r, g, b))

        # Semantic aliases composed strictly from existing sky-island.json RGB entries
        self.ramps["gold"] = [
            self.ramps["cha"][0],
            self.ramps["orange"][0],
            self.ramps["orange"][1],
            self.ramps["orange"][2],
            self.ramps["orange"][3],
            self.ramps["orange"][4],
            self.ramps["orange"][5],
            self.ramps["yellow"][5],
        ]
        self.ramps["brass"] = [
            self.ramps["yellow"][0],
            self.ramps["yellow"][1],
            self.ramps["orange"][2],
            self.ramps["yellow"][2],
            self.ramps["orange"][4],
            self.ramps["yellow"][4],
            self.ramps["yellow"][5],
        ]
        self.ramps["teak"] = [
            self.ramps["cha"][0],
            self.ramps["soil"][1],
            self.ramps["soil"][2],
            self.ramps["cha"][3],
            self.ramps["cha"][4],
            self.ramps["cha"][5],
            self.ramps["cha"][6],
            self.ramps["cha"][7],
        ]
        self.ramps["mahogany"] = [
            self.ramps["darkwood"][0],
            self.ramps["brick"][0],
            self.ramps["brick"][1],
            self.ramps["brick"][2],
            self.ramps["aka"][3],
            self.ramps["aka"][4],
            self.ramps["aka"][5],
        ]
        self.ramps["aether"] = [
            self.ramps["teal"][0],
            self.ramps["teal"][1],
            self.ramps["teal"][2],
            self.ramps["teal"][3],
            self.ramps["foliage"][5],
            self.ramps["foliage"][6],
            self.ramps["white"][6],
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/stone grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# Pixel Canvas & Reusable 3/4 Sky-Island Primitives
# ---------------------------------------------------------------------------


class PixelCanvas:
    """Exact integer RGBA buffer enforcing locked palette & binary alpha."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: List[List[RGBA]] = [
            [CLEAR for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y][x]

    def p(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def rc(self, x: int, y: int, ramp: str, idx: int) -> None:
        self.p(x, y, self.pal.c(ramp, idx))

    def p_if_clear(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y][x][3] == 0:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, col)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, col: RGBA
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, col)

    def contact_shadow_rect(
        self, x0: int, y0: int, x1: int, y1: int
    ) -> None:
        """2-step soft slate-indigo floor grounding shadow on clear pixels."""
        outer = self.pal.c("pavement", 1)
        core = self.pal.c("ink", 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                is_rim = x in (x0, x1) or y in (y0, y1)
                self.p_if_clear(x, y, outer if is_rim else core)

    def contact_shadow_ellipse(
        self, cx: float, cy: float, rx: float, ry: float
    ) -> None:
        outer = self.pal.c("pavement", 1)
        core = self.pal.c("ink", 1)
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                d = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
                if d <= 0.78:
                    self.p_if_clear(x, y, core)
                elif d <= 1.0:
                    self.p_if_clear(x, y, outer)

    def wood_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        base_idx: int,
        horizontal: bool = True,
        seed: int = 17,
    ) -> None:
        """Subtle directional woodplank grain without harsh scanlines."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if horizontal:
                    h = dhash(x // 4, y, seed)
                    seam = ((y - y0) % 4 == 3) and (dhash(x, y, seed + 5) < 92)
                else:
                    h = dhash(x, y // 4, seed)
                    seam = ((x - x0) % 4 == 3) and (dhash(x, y, seed + 5) < 92)
                delta = -1 if (seam or h < 42) else (1 if h > 214 else 0)
                self.rc(x, y, ramp, base_idx + delta)

    def marble_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        base_idx: int = 5,
        seed: int = 31,
    ) -> None:
        """Pearlescent celeste-veined sky-marble surface."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                vein = (x + y * 2 + (dhash(x // 2, y // 2, seed) % 5)) % 13
                h = dhash(x, y, seed + 9)
                if vein == 0 and h < 175:
                    self.rc(x, y, "coolwhite", max(1, base_idx - 2))
                elif vein == 1 and h < 110:
                    self.rc(x, y, "coolwhite", max(2, base_idx - 1))
                elif h > 220:
                    self.rc(x, y, "white", min(6, base_idx + 1))
                else:
                    self.rc(x, y, "white", base_idx)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: List[RGBA] = []
        for row in self.buf:
            flat.extend(row)
        img.putdata(flat)
        return img


# ---------------------------------------------------------------------------
# 1. si-f18-in-tavern-bar-counter.png (5x3 tiles = 80x48px)
# ---------------------------------------------------------------------------


def build_tavern_bar_counter(pal: PaletteBank) -> PixelCanvas:
    """
    Sky-Harbor Cloud Tavern Counter (80x48px):
      - Raised oak/mahogany back-bar credenza (x=5..55, y=3..22) with a crisp
        3/4 horizontal top shelf holding twin iron-strapped sky-ale barrels on
        cradles plus celeste & sapphire liquor bottles.
      - Foreground L-shaped polished honey-cedar bar counter: right return wing
        (x=57..75, y=11..35) + wide front bar slab (x=4..75, y=21..44) with a
        broad 11px 3/4 top plane (~41% horizontal top visibility overall).
      - Triple swan-neck brass beer taps over a perforated brass drip grate,
        foaming tavern mugs, celeste decanters, coffered wainscot front panels,
        and a polished brass foot-rail.
    """
    c = PixelCanvas(80, 48, pal)

    # 1. Grounding floor contact shadows for L-return and main bar apron
    c.contact_shadow_rect(6, 43, 76, 46)
    c.contact_shadow_rect(58, 33, 77, 45)

    # 2. Back-Bar Credenza & Barrel Rack (x=6..54, y=4..22)
    c.stroke_rect(6, 5, 54, 22, pal.c("mahogany", 0))
    # 3/4 top plane of back-bar shelf (y=5..10, 6px deep horizontal plane)
    c.wood_fill(7, 6, 53, 9, "teak", 5, horizontal=True, seed=101)
    c.hline(7, 53, 5, pal.c("mahogany", 1))
    c.hline(7, 53, 6, pal.c("teak", 6))
    c.hline(7, 53, 10, pal.c("mahogany", 3))
    # Recessed dark bottle-niche back wall (y=11..21)
    c.wood_fill(7, 11, 53, 21, "darkwood", 2, horizontal=True, seed=103)
    for post_x in (6, 23, 39, 54):
        c.vline(post_x, 6, 21, pal.c("mahogany", 1))
        if post_x < 54:
            c.vline(post_x + 1, 10, 21, pal.c("mahogany", 4))

    # Twin horizontal sky-ale oak casks on the back-bar rack (x=8..21 & x=25..38)
    for bx in (8, 25):
        # Timber cradle chocks
        c.fill_rect(bx + 1, 13, bx + 3, 16, pal.c("darkwood", 1))
        c.fill_rect(bx + 10, 13, bx + 12, 16, pal.c("darkwood", 1))
        # Rounded 3/4 horizontal barrel body (y=3..14, width 14)
        for y in range(3, 15):
            dy = y - 8.5
            inset = 2 if abs(dy) > 4.6 else (1 if abs(dy) > 3.2 else 0)
            shade = 6 if dy < -2.2 else (5 if dy < 0.5 else (4 if dy < 2.8 else 2))
            for x in range(bx + inset, bx + 14 - inset):
                if x in (bx + inset, bx + 13 - inset) or y in (3, 14):
                    c.rc(x, y, "wood", 0)
                else:
                    c.rc(x, y, "teak", shade)
        # Riveted steel/brass barrel hoops
        for hx in (bx + 3, bx + 10):
            c.vline(hx, 4, 13, pal.c("steel", 2))
            c.rc(hx, 5, "steel", 5)
            c.rc(hx, 8, "brass", 5)
        # Front elliptical cask head & brass spigot tap on right end
        for y in range(5, 13):
            c.rc(bx + 12, y, "floorwood", 3)
        c.rc(bx + 6, 9, "brass", 5)
        c.rc(bx + 6, 10, "brass", 6)
        c.rc(bx + 6, 11, "gold", 4)

    # Celeste, sapphire & emerald liquor bottles in right back-bar bay (x=41..52)
    back_bottles = [
        (41, 4, 15, "teal", 4, "gold", 6),
        (45, 5, 15, "blue", 4, "brass", 5),
        (49, 3, 15, "foliage", 5, "gold", 6),
    ]
    for bx, top_y, bot_y, bramp, bidx, cramp, cidx in back_bottles:
        # Crisp dark bottle neck contour + gilded cork stopper
        c.rc(bx + 1, top_y - 1, "wood", 1)
        c.rc(bx + 1, top_y, cramp, cidx)
        c.rc(bx, top_y + 1, bramp, 1)
        c.rc(bx + 1, top_y + 1, "glass", 5)
        c.rc(bx + 2, top_y + 1, bramp, 1)
        c.rc(bx + 1, top_y + 2, bramp, bidx)
        # Bottle shoulders & faceted body
        for y in range(top_y + 3, bot_y + 1):
            c.rc(bx, y, bramp, max(1, bidx - 1))
            c.rc(bx + 1, y, bramp, min(len(pal.ramps[bramp]) - 1, bidx + 1))
            c.rc(bx + 2, y, bramp, max(0, bidx - 2))
        c.rc(bx + 1, top_y + 4, "white", 6)
        # Golden band ring (pictorial band, zero text)
        c.hline(bx, bx + 2, bot_y - 3, pal.c("gold", 5))
    # Back-bar middle shelf ledge under bottles
    c.hline(40, 53, 16, pal.c("teak", 5))
    c.hline(40, 53, 17, pal.c("mahogany", 2))

    # 3. Right Wing 3/4 L-Return Counter (x=57..75, y=11..35)
    # L-return horizontal top slab (x=57..75, y=11..22)
    c.wood_fill(58, 12, 74, 21, "teak", 5, horizontal=False, seed=205)
    c.hline(57, 74, 11, pal.c("wood", 0))
    c.vline(57, 11, 21, pal.c("wood", 0))
    c.vline(75, 12, 34, pal.c("wood", 0))
    c.hline(58, 74, 12, pal.c("teak", 7))
    c.vline(58, 12, 21, pal.c("teak", 6))
    c.vline(74, 12, 22, pal.c("teak", 4))
    # Right side vertical return apron (x=72..74, y=22..34) & back corner
    c.fill_rect(58, 22, 74, 34, pal.c("mahogany", 2))
    c.stroke_rect(60, 24, 72, 32, pal.c("mahogany", 0))
    c.fill_rect(61, 25, 71, 31, pal.c("cedar", 2))
    c.hline(61, 71, 25, pal.c("cedar", 4))

    # 4. Main Wide Foreground 3/4 Bar Counter (x=4..75, y=21..44)
    # Broad 11px polished 3/4 cedar-teak counter top plane (x=4..75, y=21..31)
    c.wood_fill(5, 22, 74, 29, "teak", 5, horizontal=True, seed=307)
    # Seamless L-corner blend where return joins main slab (x=58..73, y=19..24)
    c.wood_fill(59, 19, 73, 24, "teak", 5, horizontal=True, seed=309)
    # Outer material-colored wood contour & sunlit top-left bevel
    c.hline(5, 57, 21, pal.c("wood", 0))
    c.vline(4, 22, 31, pal.c("wood", 0))
    c.vline(75, 21, 31, pal.c("wood", 0))
    c.hline(5, 58, 22, pal.c("teak", 7))
    c.vline(5, 22, 29, pal.c("teak", 6))
    #Diagonal specular polish streaks across polished cedar bar top
    for sx in (14, 27, 48, 63):
        c.line(sx, 23, sx + 4, 27, pal.c("teak", 6))
        c.rc(sx + 1, 23, "teak", 7)

    # Thick sculpted bullnose front edge of bar top (y=30..32) + brass corner caps
    c.hline(5, 74, 30, pal.c("teak", 7))
    c.hline(5, 74, 31, pal.c("teak", 4))
    c.hline(5, 74, 32, pal.c("mahogany", 1))
    for cx_cap in (5, 73):
        c.fill_rect(cx_cap, 29, cx_cap + 1, 31, pal.c("brass", 5))
        c.rc(cx_cap, 29, "gold", 7)

    # 5. Front Vertical Wainscot Apron & Brass Foot-Rail (x=5..74, y=33..44)
    c.vline(5, 33, 43, pal.c("darkwood", 0))
    c.vline(74, 33, 43, pal.c("darkwood", 0))
    c.wood_fill(6, 33, 73, 42, "mahogany", 2, horizontal=True, seed=401)
    c.hline(6, 73, 33, pal.c("darkwood", 1))  # deep under-counter overhang shadow
    c.hline(5, 74, 43, pal.c("darkwood", 1))
    c.hline(5, 74, 44, pal.c("darkwood", 0))

    # Four coffered cedar panels with gilded sky-diamond medallions
    panel_spans = [(8, 21), (24, 38), (41, 55), (58, 71)]
    for px0, px1 in panel_spans:
        c.stroke_rect(px0, 34, px1, 40, pal.c("darkwood", 0))
        c.wood_fill(px0 + 1, 35, px1 - 1, 39, "cedar", 3, horizontal=True, seed=px0)
        c.hline(px0 + 1, px1 - 1, 35, pal.c("cedar", 5))
        c.vline(px0 + 1, 35, 39, pal.c("cedar", 4))
        mid_x = (px0 + px1) // 2
        c.rc(mid_x, 36, "brass", 5)
        c.hline(mid_x - 1, mid_x + 1, 37, pal.c("gold", 6))
        c.rc(mid_x, 38, "brass", 3)

    # Gleaming full-width brass foot-rail on iron brackets (y=41..43)
    for brk_x in (9, 23, 39, 56, 70):
        c.fill_rect(brk_x, 40, brk_x + 1, 43, pal.c("steel", 1))
    c.hline(7, 72, 41, pal.c("gold", 6))
    c.hline(7, 72, 42, pal.c("brass", 3))
    for gx in (12, 28, 45, 62):
        c.rc(gx, 41, "white", 6)

    # 6. Bar-Top Micro-Props: Brass Drip Grate, Triple Beer Taps, Foaming Mugs & Celeste Decanters
    # Recessed perforated brass drip tray (x=29..44, y=24..28)
    c.stroke_rect(29, 24, 44, 28, pal.c("wood", 1))
    c.fill_rect(30, 25, 43, 27, pal.c("brass", 3))
    for gx in range(31, 43, 2):
        c.rc(gx, 25, "gold", 6)
        c.rc(gx, 26, "ink", 1)
        c.rc(gx + 1, 27, "brass", 5)

    # Triple Swan-Neck Brass Draft Beer Tower (x=31..42, y=14..25)
    c.fill_rect(35, 20, 38, 25, pal.c("brass", 4))
    c.vline(35, 20, 25, pal.c("gold", 6))
    c.vline(38, 20, 25, pal.c("brass", 1))
    c.hline(31, 42, 18, pal.c("gold", 6))
    c.hline(31, 42, 19, pal.c("brass", 4))
    c.hline(32, 41, 20, pal.c("brass", 1))
    for tx, handle_ramp in ((32, "aether"), (36, "white"), (40, "orange")):
        # Tall tap lever pull
        c.vline(tx, 13, 17, pal.c(handle_ramp, 5))
        c.rc(tx + 1, 14, handle_ramp, 3)
        c.rc(tx, 13, "white", 6)
        # Downward brass spout nozzle
        c.vline(tx, 20, 22, pal.c("brass", 5))
        c.rc(tx, 23, "gold", 7)

    # Three Foaming Oak & Brass Ale Tankards on Counter
    mug_positions = [(10, 19), (18, 22), (49, 20)]
    for mx, my in mug_positions:
        # Mug shadow on bar top
        c.hline(mx + 1, mx + 5, my + 7, pal.c("mahogany", 2))
        # Oak & amber-ale body (5x6) + right handle
        c.stroke_rect(mx, my + 2, mx + 4, my + 6, pal.c("wood", 0))
        c.fill_rect(mx + 1, my + 3, mx + 3, my + 5, pal.c("orange", 4))
        c.vline(mx + 1, my + 3, my + 5, pal.c("orange", 5))
        c.hline(mx + 1, mx + 3, my + 5, pal.c("brass", 5))
        # Mug D-handle
        c.rc(mx + 5, my + 3, "brass", 4)
        c.rc(mx + 5, my + 4, "brass", 2)
        # Fluffy overflowing cloud-foam head
        c.hline(mx, mx + 4, my + 1, pal.c("white", 5))
        c.hline(mx + 1, mx + 3, my, pal.c("white", 6))
        c.rc(mx + 1, my + 2, "white", 6)
        c.rc(mx + 3, my + 2, "cream", 4)

    # Celeste Crystal Liquor Decanter & Sky-Glass Goblets on L-Return (x=60..72, y=8..20)
    # Tall faceted cyan-celeste decanter at (63..67, y=8..18) with crisp teal contour
    c.rc(65, 8, "teal", 1)
    c.hline(64, 66, 9, pal.c("teal", 2))
    c.rc(65, 9, "white", 6)
    c.hline(64, 66, 10, pal.c("aether", 5))
    c.rc(64, 11, "teal", 1)
    c.vline(65, 11, 12, pal.c("glass", 6))
    c.rc(66, 11, "teal", 1)
    for y in range(13, 19):
        w_off = 2 if 14 <= y <= 17 else 1
        for x in range(65 - w_off, 65 + w_off + 1):
            if x == 65 - w_off or x == 65 + w_off or y == 18:
                c.rc(x, y, "teal", 1)
            elif x <= 65:
                c.rc(x, y, "aether", 5 if x < 65 else 4)
            else:
                c.rc(x, y, "teal", 3)
    c.rc(64, 14, "white", 6)
    c.hline(64, 66, 16, pal.c("gold", 6))

    # Two delicate crystal shot glasses beside decanter (60, 16) and (69, 17)
    for gx, gy, lcol in ((60, 15, "aether"), (69, 16, "blue")):
        c.stroke_rect(gx, gy, gx + 2, gy + 3, pal.c("glass", 3))
        c.rc(gx + 1, gy + 1, "white", 6)
        c.rc(gx + 1, gy + 2, lcol, 4)

    return c


# ---------------------------------------------------------------------------
# 2. si-f18-in-tavern-round-table.png (3x3 tiles = 48x48px)
# ---------------------------------------------------------------------------


def build_tavern_round_table(pal: PaletteBank) -> PixelCanvas:
    """
    3/4 Sky-Cedar Round Dining Table & 2 Stools (48x48px):
      - Broad 3/4 foreshortened circular polished sky-cedar tabletop (cx=24,
        cy=20, rx=15.5, ry=10.0 -> 21px horizontal top plane = ~44% of height!)
        with inlaid brass compass ring & 3px sculpted bullnose edge.
      - Flanking left & right 3/4 padded celeste-leather stools on splayed oak legs.
      - Central turned pedestal column & quadruped claw-capped feet.
      - Tabletop feast: pewter platter with golden glazed roast & herb garnish,
        woven trencher of snowy cloud-bread rolls, brass goblet, and a radiant
        cyan aether table lantern.
    """
    c = PixelCanvas(48, 48, pal)

    # 1. Grounding floor shadows under stools & central quadruped base
    c.contact_shadow_ellipse(8.5, 39.5, 6.5, 3.0)
    c.contact_shadow_ellipse(39.5, 39.5, 6.5, 3.0)
    c.contact_shadow_ellipse(24.0, 42.0, 12.5, 4.2)

    # 2. Left & Right Flanking 3/4 Sky-Tavern Stools (cx=8 and cx=40)
    for scx in (8, 40):
        # Three splayed turned cedar legs + brass footrest ring (y=29..40)
        c.line(scx - 3, 29, scx - 5, 39, pal.c("wood", 0))
        c.line(scx - 2, 29, scx - 4, 39, pal.c("teak", 4))
        c.line(scx, 30, scx, 40, pal.c("teak", 3))
        c.line(scx + 1, 30, scx + 1, 40, pal.c("wood", 1))
        c.line(scx + 2, 29, scx + 4, 39, pal.c("teak", 2))
        c.line(scx + 3, 29, scx + 5, 39, pal.c("wood", 0))
        # Brass stretcher hoop
        c.hline(scx - 4, scx + 4, 35, pal.c("brass", 4))
        c.hline(scx - 3, scx + 3, 36, pal.c("brass", 2))
        c.rc(scx - 2, 35, "gold", 6)

        # Stool wood rim apron (y=27..29)
        for y in range(27, 30):
            for x in range(scx - 6, scx + 7):
                d = math.hypot((x - scx) / 5.8, (y - 27.5) / 2.6)
                if d <= 1.0:
                    c.rc(x, y, "mahogany", 1 if x > scx + 2 else 3)

        # Tufted 3/4 oval celeste-blue seat cushion top (cy=25.5, rx=5.8, ry=3.3)
        for y in range(22, 29):
            for x in range(scx - 6, scx + 7):
                d = math.hypot((x - scx) / 5.8, (y - 25.5) / 3.3)
                if d <= 1.0:
                    if d > 0.84:
                        c.rc(x, y, "navy", 1)
                    elif x < scx - 1 and y < 26:
                        c.rc(x, y, "blue", 5)
                    elif x > scx + 2 or y > 27:
                        c.rc(x, y, "blue", 2)
                    else:
                        c.rc(x, y, "blue", 4)
        # Center upholstery button & brass tack studs
        c.rc(scx, 25, "navy", 2)
        c.rc(scx - 1, 24, "white", 5)
        for tx in (scx - 4, scx, scx + 4):
            c.rc(tx, 28, "gold", 6)

    # 3. Central Turned Cedar Pedestal & Quadruped Base (x=13..35, y=30..44)
    # Four curved splayed legs with brass foot caps
    # Rear-left & rear-right subtle feet
    c.line(21, 37, 15, 40, pal.c("mahogany", 1))
    c.line(27, 37, 33, 40, pal.c("mahogany", 0))
    # Front-left & front-right sculpted cabriole feet
    for sgn in (-1, 1):
        for step in range(8):
            lx = 24 + sgn * (2 + step)
            ly = 37 + (step * 6) // 7
            c.rc(lx, ly - 1, "teak", 5 if sgn < 0 else 3)
            c.rc(lx, ly, "mahogany", 2 if sgn < 0 else 1)
            c.rc(lx, ly + 1, "wood", 0)
        foot_x = 24 + sgn * 9
        c.fill_rect(foot_x - 1, 42, foot_x + 1, 43, pal.c("brass", 5 if sgn < 0 else 3))
        c.rc(foot_x, 42, "gold", 7)

    # Thick turned central column (x=21..27, y=30..39)
    for y in range(30, 40):
        bulge = 1 if y in (34, 35, 38) else 0
        for x in range(21 - bulge, 28 + bulge):
            if x in (21 - bulge, 27 + bulge):
                c.rc(x, y, "wood", 0)
            elif x <= 23:
                c.rc(x, y, "teak", 5 if y > 32 else 3)
            elif x == 24:
                c.rc(x, y, "teak", 4 if y > 32 else 2)
            else:
                c.rc(x, y, "mahogany", 2 if y > 32 else 1)
    # Turned brass collar band on pedestal
    c.hline(20, 28, 35, pal.c("gold", 6))
    c.hline(20, 28, 36, pal.c("brass", 2))

    # 4. Broad 3/4 Foreshortened Round Sky-Cedar Tabletop (cx=24, cy=20, rx=16.0, ry=10.2)
    tcx, tcy, trx, try_ = 24.0, 20.0, 16.0, 10.2
    # Vertical 3px bullnose table edge (shifted down by 1..3px)
    for dy_edge in (3, 2, 1):
        for y in range(11, 34):
            for x in range(7, 41):
                d = math.hypot((x - tcx) / trx, (y - (tcy + dy_edge)) / try_)
                if d <= 1.0:
                    if dy_edge == 3:
                        c.rc(x, y, "wood", 0)
                    elif dy_edge == 2:
                        c.rc(x, y, "mahogany", 2 if x < 24 else 1)
                    else:
                        c.rc(x, y, "teak", 5 if x < 22 else 3)

    # Horizontal 3/4 polished cedar tabletop plane with inlaid brass ring
    for y in range(9, 31):
        for x in range(7, 41):
            d = math.hypot((x - tcx) / trx, (y - tcy) / try_)
            if d <= 1.0:
                if d > 0.92:
                    # Top contour: sunlit warm rim on top-left, deep wood on bottom-right
                    if x + y < 42:
                        c.rc(x, y, "mahogany", 2)
                    else:
                        c.rc(x, y, "wood", 0)
                elif 0.80 <= d <= 0.85:
                    # Inlaid brass sky-mariner ring
                    c.rc(x, y, "gold" if (x + y < 44) else "brass", 6 if (x + y < 44) else 3)
                else:
                    # Warm directional plank grain + cyan lantern pool glow near (25, 14)
                    h = dhash(x // 3, y, 511)
                    plank_seam = (y % 4 == 0) and (dhash(x, y, 517) < 85)
                    base_t = 6 if (x + y < 40) else (5 if (x + y < 48) else 4)
                    if plank_seam or h < 36:
                        base_t -= 1
                    elif h > 220:
                        base_t += 1
                    # Subtle luminous highlight around rear-center lantern
                    ld = math.hypot(x - 25.0, (y - 14.5) * 1.3)
                    if ld < 6.2 and base_t < 7:
                        base_t += 1
                    c.rc(x, y, "teak", base_t)

    # 5. Tabletop Feast Props (Zero text, crisp 1x silhouettes!)
    # (A) Rear-Center Glowing Cyan Aether Table Lantern (x=22..28, y=6..17)
    # Lantern shadow on tabletop
    c.hline(23, 28, 17, pal.c("mahogany", 2))
    # Brass base foot (y=15..16)
    c.hline(22, 28, 16, pal.c("brass", 2))
    c.hline(23, 27, 15, pal.c("gold", 6))
    # Glowing cyan-white glass globe (x=23..27, y=10..14)
    for y in range(10, 15):
        for x in range(23, 28):
            if x in (23, 27):
                c.rc(x, y, "teal", 2)
            elif x == 25 and 11 <= y <= 13:
                c.rc(x, y, "white", 6)
            elif 24 <= x <= 26 and 11 <= y <= 13:
                c.rc(x, y, "aether", 5)
            else:
                c.rc(x, y, "aether", 3)
    # Domed brass lantern hood & hanging ring finial (y=5..9) with crisp brass contour
    c.hline(22, 28, 9, pal.c("brass", 1))
    c.hline(22, 28, 8, pal.c("brass", 4))
    c.hline(23, 27, 7, pal.c("gold", 6))
    c.hline(24, 26, 6, pal.c("brass", 2))
    c.rc(25, 6, "gold", 7)
    c.rc(25, 5, "brass", 1)

    # (B) Front-Left Pewter Platter with Glazed Golden Roast Fowl (cx=18, cy=22)
    # Oval silver-steel platter (x=12..24, y=19..26)
    for y in range(19, 27):
        for x in range(12, 25):
            pd = math.hypot((x - 18.0) / 6.3, (y - 22.8) / 3.6)
            if pd <= 1.0:
                if pd > 0.80:
                    c.rc(x, y, "steel", 6 if (x + y < 40) else 2)
                else:
                    c.rc(x, y, "steel", 4)
    c.hline(14, 23, 26, pal.c("mahogany", 2))
    # Plump glazed golden-brown roast body (x=14..21, y=18..24) + white bone frill
    for y in range(18, 25):
        for x in range(14, 22):
            rd = math.hypot((x - 17.5) / 3.9, (y - 21.2) / 2.8)
            if rd <= 1.0:
                if x < 17 and y < 21:
                    c.rc(x, y, "orange", 5)
                elif y > 22 or x > 19:
                    c.rc(x, y, "red", 2)
                else:
                    c.rc(x, y, "orange", 3)
    c.rc(16, 19, "yellow", 5)  # crispy skin glint
    # Drumstick & paper frill on right + emerald herb garnish at rim
    c.hline(20, 21, 21, pal.c("orange", 4))
    c.hline(22, 23, 21, pal.c("white", 6))
    c.rc(14, 23, "foliage", 5)
    c.rc(15, 24, "foliage", 4)
    c.rc(19, 24, "foliage", 5)

    # (C) Front-Right Wooden Trencher of Fluffy Cloud-Bread Rolls & Brass Goblet
    # Wooden trencher plate (x=27..35, y=22..27)
    for y in range(22, 28):
        for x in range(27, 36):
            bd = math.hypot((x - 31.0) / 4.3, (y - 24.8) / 2.6)
            if bd <= 1.0:
                c.rc(x, y, "wood" if bd > 0.78 else "floorwood", 1 if bd > 0.78 else 4)
    # Two puffed cloud-white & golden-crust sky-buns with distinct baked crust rims
    for bcx, bcy in ((29.2, 23.8), (32.8, 24.4)):
        for y in range(int(bcy - 2), int(bcy + 3)):
            for x in range(int(bcx - 2), int(bcx + 3)):
                dist_b = math.hypot(x - bcx, y - bcy)
                if dist_b <= 2.0:
                    if dist_b > 1.45:
                        c.rc(x, y, "teak", 3 if y > bcy else 5)
                    elif y <= bcy:
                        c.rc(x, y, "white", 6)
                    else:
                        c.rc(x, y, "yellow", 4)
    # Small gleaming brass wine goblet at (33..35, y=16..20)
    c.hline(33, 35, 16, pal.c("gold", 6))
    c.rc(34, 16, "red", 3)  # ruby skyberry wine top
    c.hline(33, 35, 17, pal.c("brass", 4))
    c.rc(34, 18, "brass", 5)
    c.hline(33, 35, 19, pal.c("brass", 3))

    return c


# ---------------------------------------------------------------------------
# 3. si-f18-in-aether-forge-anvil.png (4x3 tiles = 64x48px)
# ---------------------------------------------------------------------------


def build_aether_forge_anvil(pal: PaletteBank) -> PixelCanvas:
    """
    Indoor Sky-Smithy Aether Furnace & Horned Steel Anvil (64x48px):
      - Left-rear Stone & Brass Aether Hearth Furnace (x=3..35, y=3..42) with
        a wide 13px 3/4 stepped stone & brass chimney-hood deck, circular vented
        flue collar, protruding horizontal 3/4 firebox coal bed filled with
        incandescent cyan-and-gold aether coals, and blacksmith tongs gripping
        a glowing blade blank.
      - Right-rear Coopered Oak Quench Barrel (x=48..61, y=10..34) with a crisp
        3/4 elliptical celeste-water top & riveted steel hoops.
      - Foreground Horned Sky-Steel Anvil (x=33..54, y=18..45) mounted on an
        iron-strapped 3/4 oak stump block with a blacksmith hammer resting nearby.
    """
    c = PixelCanvas(64, 48, pal)

    # 1. Grounding Floor Contact Shadows
    c.contact_shadow_rect(4, 39, 36, 43)
    c.contact_shadow_ellipse(54.5, 33.0, 7.2, 3.2)
    c.contact_shadow_ellipse(44.5, 43.5, 8.8, 3.4)

    # 2. Right-Rear Coopered Oak Quench Barrel (x=48..60, y=10..33)
    # Cylindrical oak staves + curvature shading
    for y in range(13, 33):
        bulge = 1 if 18 <= y <= 28 else 0
        x0, x1 = 49 - bulge, 60 + bulge
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 32:
                c.rc(x, y, "wood", 0)
            else:
                rel = (x - x0) / max(1, x1 - x0)
                plank = ((x - 49) % 3 == 0)
                idx = 5 if rel < 0.35 else (4 if rel < 0.7 else 2)
                if plank:
                    idx = max(1, idx - 1)
                c.rc(x, y, "teak", idx)
    # Double riveted steel barrel hoops (y=18..19 and y=27..28)
    for hy in (18, 27):
        c.hline(48, 61, hy, pal.c("steel", 4))
        c.hline(48, 61, hy + 1, pal.c("steel", 1))
        for rx_riv in (50, 54, 58):
            c.rc(rx_riv, hy, "steel", 6)
    # Crisp 3/4 elliptical open top rim & shimmering celeste quench water (cy=13.5)
    for y in range(10, 18):
        for x in range(48, 62):
            d = math.hypot((x - 54.5) / 6.3, (y - 13.5) / 3.4)
            if d <= 1.0:
                if d > 0.78:
                    c.rc(x, y, "teak" if y > 13 else "wood", 5 if y > 13 else 1)
                elif 0.42 <= d <= 0.56 and y <= 14:
                    c.rc(x, y, "white", 5)  # cool water ripple glint
                else:
                    c.rc(x, y, "glass", 5 if x < 55 else 3)
    c.rc(53, 13, "aether", 5)

    # 3. Left-Rear Stone & Brass Aether Furnace (x=3..35, y=3..42)
    # Side iron blast-pipe / bellows duct on far left (x=2..5, y=24..36)
    c.fill_rect(2, 25, 5, 35, pal.c("steel", 2))
    c.vline(2, 25, 35, pal.c("steel", 0))
    c.vline(3, 25, 35, pal.c("steel", 5))
    c.hline(2, 5, 29, pal.c("brass", 4))

    # Lower furnace ashlar stone base & protruding hearth bed (x=5..35, y=18..41)
    for y in range(18, 42):
        for x in range(5, 36):
            if x in (5, 35) or y == 41:
                c.rc(x, y, "stone", 0)
            else:
                course = (y - 18) // 4
                mortar_y = ((y - 18) % 4 == 0)
                mortar_x = ((x + (course % 2) * 4) % 7 == 0)
                base_s = 4 if x < 14 else (3 if x < 28 else 2)
                if mortar_y or mortar_x:
                    base_s = max(1, base_s - 1)
                c.rc(x, y, "stone", base_s)

    # Arched lower ash-pit niche under hearth (x=15..25, y=35..41)
    for y in range(35, 41):
        inset = 1 if y == 35 else 0
        for x in range(15 + inset, 26 - inset):
            c.rc(x, y, "ink", 0 if y < 39 else 1)
    c.hline(16, 24, 40, pal.c("aether", 2))  # faint fallen cyan ember glow

    # Protruding 3/4 horizontal hearth coal-tray top plane (x=6..34, y=23..32)
    c.stroke_rect(6, 23, 34, 33, pal.c("stone", 0))
    c.hline(7, 33, 31, pal.c("stone", 5))  # sunlit stone curb lip
    c.hline(7, 33, 32, pal.c("stone", 2))
    # Brass corner brackets on hearth lip
    for hbx in (6, 33):
        c.fill_rect(hbx, 30, hbx + 1, 32, pal.c("brass", 5))

    # Arched cast-iron firebox hood opening (x=10..30, y=17..25)
    for y in range(17, 26):
        arch_in = max(0, (20 - y))
        for x in range(10 + arch_in, 31 - arch_in):
            if x in (10 + arch_in, 30 - arch_in) or y == 17:
                c.rc(x, y, "brass", 4 if y < 20 else 2)
            else:
                c.rc(x, y, "ink", 0)

    # Incandescent Cyan-and-Gold Aether Coals across the 3/4 Hearth Bed (x=8..32, y=21..30)
    for y in range(21, 31):
        for x in range(8, 33):
            cd = math.hypot((x - 20.0) / 11.8, (y - 25.8) / 4.8)
            if cd <= 1.0:
                n = dhash(x, y, 733)
                if cd < 0.34:
                    c.rc(x, y, "white", 6)
                elif cd < 0.56:
                    c.rc(x, y, "aether" if (n % 3 != 0) else "yellow", 5)
                elif cd < 0.78:
                    c.rc(x, y, "teal" if (n % 2 == 0) else "orange", 4)
                else:
                    c.rc(x, y, "steel" if n < 110 else "teal", 1 if n < 110 else 2)

    # Dancing cyan-gold aether flames licking up inside firebox (x=15..25, y=18..22)
    flame_tips = [(16, 20), (18, 19), (20, 18), (22, 19), (24, 20)]
    for fx, fy in flame_tips:
        c.vline(fx, fy, 22, pal.c("aether", 5))
        c.rc(fx, fy, "orange", 5)
        c.rc(fx, fy + 1, "white", 6)

    # Blacksmith Tongs & White-Hot Blade Blank resting on right hearth lip (x=22..35)
    c.line(21, 25, 26, 27, pal.c("white", 6))
    c.line(22, 26, 26, 28, pal.c("orange", 5))
    c.line(27, 27, 34, 30, pal.c("steel", 2))
    c.line(27, 28, 35, 29, pal.c("steel", 4))

    # Wide 3/4 Furnace Top Hood Platform & Circular Brass Exhaust Collar (x=5..35, y=4..17)
    # 13px deep stepped horizontal 3/4 masonry & brass hood top!
    for y in range(5, 17):
        step_in = (16 - y) // 4
        x0, x1 = 5 + step_in, 35 - step_in
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (5, 16):
                c.rc(x, y, "stone", 0)
            elif y == 6 or x == x0 + 1:
                c.rc(x, y, "stone", 6)
            else:
                h = dhash(x // 3, y // 2, 751)
                c.rc(x, y, "rooftile", 5 if h > 160 else (4 if h > 60 else 3))
    # Riveted brass trim band along front cornice of hood (y=16..17)
    c.hline(5, 35, 16, pal.c("gold", 6))
    c.hline(5, 35, 17, pal.c("brass", 2))
    for rx_h in range(7, 35, 4):
        c.rc(rx_h, 16, "white", 6)

    # Circular 3/4 Brass Flue Collar on top of hood (cx=19, cy=9, rx=6.0, ry=3.2)
    for y in range(4, 13):
        for x in range(13, 26):
            fd = math.hypot((x - 19.0) / 6.0, (y - 8.5) / 3.2)
            if fd <= 1.0:
                if fd > 0.72:
                    c.rc(x, y, "gold" if (x + y < 27) else "brass", 6 if (x + y < 27) else 2)
                elif fd > 0.45:
                    c.rc(x, y, "ink", 1)
                else:
                    c.rc(x, y, "aether", 4 if (x + y) % 2 == 0 else 2)
    # Two raw cyan sky-iron ingots warming on right hood corner (x=27..32, y=12..14)
    c.fill_rect(27, 12, 31, 14, pal.c("aether", 4))
    c.hline(27, 30, 12, pal.c("white", 6))
    c.hline(27, 31, 14, pal.c("teal", 2))

    # 4. Foreground Horned Sky-Steel Anvil on Iron-Bound Oak Block (x=33..54, y=18..44)
    # (A) Sturdy 3/4 Cylindrical Oak Stump Block (x=38..51, y=29..44)
    for y in range(31, 44):
        for x in range(38, 52):
            if x in (38, 51) or y == 43:
                c.rc(x, y, "wood", 0)
            else:
                rel = (x - 38) / 13.0
                grain = (dhash(x, y // 3, 777) < 65)
                idx = 5 if rel < 0.35 else (4 if rel < 0.72 else 2)
                if grain:
                    idx = max(1, idx - 1)
                c.rc(x, y, "teak", idx)
    # 3/4 End-grain top ellipse of oak block (y=28..32)
    for y in range(28, 33):
        for x in range(38, 52):
            sd = math.hypot((x - 44.5) / 6.8, (y - 30.2) / 2.4)
            if sd <= 1.0:
                c.rc(x, y, "teak", 7 if sd < 0.55 else (5 if y < 31 else 3))
    # Forged iron strap band + base anchor brackets on stump
    c.hline(38, 51, 37, pal.c("steel", 4))
    c.hline(38, 51, 38, pal.c("steel", 1))
    c.rc(41, 37, "steel", 6)
    c.rc(48, 37, "steel", 6)
    c.fill_rect(39, 42, 40, 44, pal.c("steel", 2))
    c.fill_rect(49, 42, 50, 44, pal.c("steel", 1))

    # (B) London-Pattern Horned Sky-Steel Anvil (x=33..54, y=18..31)
    # Splayed anvil feet (x=39..50, y=28..30) & concave waist (x=41..48, y=24..28)
    c.fill_rect(39, 28, 50, 30, pal.c("steel", 2))
    c.hline(39, 50, 28, pal.c("steel", 4))
    c.hline(39, 50, 30, pal.c("steel", 0))
    for y in range(24, 28):
        c.hline(41, 48, y, pal.c("steel", 3 if y < 26 else 2))
        c.rc(41, y, "steel", 0)
        c.rc(42, y, "steel", 5)
        c.rc(48, y, "steel", 0)

    # Tapering conical anvil horn pointing left (x=33..39, y=19..24)
    for x in range(33, 40):
        span = (x - 32) // 2
        y_top = 21 - span // 2
        y_bot = 21 + (span + 1) // 2
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                c.rc(x, y, "steel", 6 if x > 34 else 5)
            elif y == y_bot:
                c.rc(x, y, "steel", 0)
            else:
                c.rc(x, y, "steel", 4)

    # Crisp 3/4 Flat Polished Steel Anvil Face & Right Heel (x=39..54, y=18..24)
    c.stroke_rect(39, 18, 54, 23, pal.c("steel", 0))
    # Horizontal 3/4 top working plane (y=19..21) — mirror-bright sky-steel!
    c.fill_rect(40, 19, 53, 21, pal.c("steel", 6))
    c.hline(40, 51, 19, pal.c("white", 6))
    c.rc(51, 20, "ink", 1)  # square hardy hole on heel!
    c.rc(53, 20, "ink", 1)  # round pritchel hole!
    # Vertical side cheek of anvil top block (y=22..23)
    c.hline(40, 53, 22, pal.c("steel", 4))
    c.hline(40, 53, 23, pal.c("steel", 1))

    # Cross-peen Blacksmith Hammer resting diagonally on anvil & stump
    c.line(45, 22, 50, 27, pal.c("teak", 6))
    c.line(45, 23, 50, 28, pal.c("mahogany", 2))
    c.fill_rect(43, 20, 46, 22, pal.c("steel", 3))
    c.hline(43, 46, 20, pal.c("white", 6))

    return c


# ---------------------------------------------------------------------------
# 4. si-f18-in-brass-orrery-stand.png (3x3 tiles = 48x48px)
# ---------------------------------------------------------------------------


def build_brass_orrery_stand(pal: PaletteBank) -> PixelCanvas:
    """
    Clockwork Celestial Orrery (48x48px):
      - Lower Octagonal Sky-Marble Plinth & Wide 3/4 Brass Clockwork Gear-Deck
        (x=6..41, y=22..45): broad 12px horizontal 3/4 octagonal top plane with
        a recessed midnight star-dial & three interlocking brass spur gears,
        combined with foreshortened horizontal ecliptic rings (~41% 3/4 top area).
      - Upper Geared Brass Armillary & Planetary Orrery (x=5..42, y=2..27):
        horizontal ecliptic degree band, tilted meridian ring, golden finial,
        central blazing sun, ringed sapphire gas-giant, glowing cyan aether-moon,
        ruby inner world, and verdant sky-planet on stepped brass crank arms.
    """
    c = PixelCanvas(48, 48, pal)

    # 1. Grounding Octagonal Floor Contact Shadow
    c.contact_shadow_ellipse(24.0, 43.2, 18.2, 4.0)

    # 2. Octagonal Pearlescent Sky-Marble Plinth Base (x=7..40, y=32..44)
    # Molded stepped marble foot (y=41..44)
    for y in range(41, 45):
        cut = 3 if y < 43 else 2
        x0, x1 = 6 + cut, 41 - cut
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 44:
                c.rc(x, y, "coolwhite", 0)
            elif y == 41:
                c.rc(x, y, "white", 6 if x < 24 else 4)
            else:
                c.rc(x, y, "coolwhite", 4 if x < 20 else (3 if x < 30 else 2))

    # Three visible 3/4 front facets of the octagonal marble shaft (x=9..38, y=32..41)
    # Left sunlit facet (x=9..16), Center front facet (x=17..30), Right shaded facet (x=31..38)
    for y in range(32, 41):
        for x in range(9, 39):
            if x in (9, 38):
                c.rc(x, y, "coolwhite", 0)
            elif x == 16 or x == 31:
                c.rc(x, y, "coolwhite", 2)
            elif x < 16:
                c.rc(x, y, "white", 6 if (x + y) % 5 != 0 else 5)
            elif x <= 30:
                vein = ((x + y * 2) % 11 == 0)
                c.rc(x, y, "coolwhite" if vein else "white", 3 if vein else 5)
            else:
                c.rc(x, y, "coolwhite", 2 if x > 34 else 3)

    # Inlaid brass astrolabe rosette on front center marble facet (x=20..27, y=34..39)
    c.stroke_rect(20, 34, 27, 39, pal.c("brass", 3))
    c.fill_rect(21, 35, 26, 38, pal.c("navy", 1))
    c.hline(22, 25, 36, pal.c("gold", 6))
    c.hline(22, 25, 37, pal.c("brass", 4))
    c.rc(23, 36, "aether", 5)

    # 3. Broad 3/4 Horizontal Octagonal Marble & Clockwork Gear-Deck (x=6..41, y=21..33)
    # Front bevel lip of octagonal table cornice (y=31..33)
    c.hline(8, 39, 32, pal.c("coolwhite", 2))
    c.hline(9, 38, 33, pal.c("coolwhite", 0))
    c.hline(8, 39, 31, pal.c("gold", 6))

    # 11px deep 3/4 octagonal horizontal deck plane (y=21..30)
    for y in range(21, 31):
        dy_oct = abs(y - 25.5)
        cut = int(max(0.0, (dy_oct - 2.0) * 1.8))
        x0, x1 = 7 + cut, 40 - cut
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (21, 30):
                c.rc(x, y, "coolwhite", 0 if y == 30 else 1)
            elif x <= x0 + 2 or x >= x1 - 2 or y == 22 or y == 29:
                c.rc(x, y, "white", 6 if (x + y < 48) else 4)
            else:
                # Recessed midnight-navy celestial gear basin
                c.rc(x, y, "navy", 0 if ((x + y) % 4 != 0) else 1)

    # Three Interlocking 3/4 Horizontal Brass Clockwork Spur Gears inside basin!
    gears = [
        (16.0, 26.2, 4.2, 2.2, "brass", 5),
        (31.5, 25.5, 4.0, 2.1, "brass", 4),
        (24.0, 26.0, 5.4, 2.8, "gold", 6),
    ]
    for gcx, gcy, grx, gry, gramp, gidx in gears:
        # 8 gear teeth around perimeter
        for deg in range(0, 360, 45):
            rad = math.radians(deg)
            tx = int(round(gcx + math.cos(rad) * (grx + 0.8)))
            ty = int(round(gcy + math.sin(rad) * (gry + 0.5)))
            c.rc(tx, ty, gramp, gidx)
        for y in range(int(gcy - 3), int(gcy + 4)):
            for x in range(int(gcx - 6), int(gcx + 7)):
                gd = math.hypot((x - gcx) / grx, (y - gcy) / gry)
                if gd <= 1.0:
                    if gd < 0.35:
                        c.rc(x, y, "steel", 5)
                    elif 0.52 <= gd <= 0.72:
                        c.rc(x, y, "navy", 0)
                    else:
                        c.rc(x, y, gramp, gidx if y <= gcy else max(2, gidx - 2))

    # 4. Upper Clockwork Armillary Rings & Central Drive Spindle (x=5..42, y=2..26)
    # Back half of tilted meridian ring (cy=14.5, rx=13.5, ry=11.0, y <= 15)
    for deg in range(180, 360, 2):
        rad = math.radians(deg)
        mx = int(round(24.0 + math.cos(rad) * 13.5))
        my = int(round(14.5 + math.sin(rad) * 11.0))
        c.rc(mx, my, "brass", 3 if mx > 24 else 5)

    # Back half of wide 3/4 horizontal ecliptic degree ring (cy=15.5, rx=17.5, ry=7.2)
    for deg in range(180, 360, 2):
        rad = math.radians(deg)
        ex = int(round(24.0 + math.cos(rad) * 17.5))
        ey = int(round(15.5 + math.sin(rad) * 7.2))
        c.rc(ex, ey, "brass", 4)
        c.rc(ex, ey + 1, "brass", 2)

    # Central vertical brass drive axle & stepped crank arms to planets
    c.vline(24, 5, 26, pal.c("gold", 6))
    c.vline(23, 14, 26, pal.c("brass", 3))
    # Stepped horizontal brass planet-carrier arms
    c.line(24, 17, 12, 15, pal.c("brass", 5))
    c.line(24, 16, 35, 13, pal.c("gold", 5))
    c.line(24, 19, 30, 20, pal.c("brass", 4))
    c.line(24, 19, 16, 20, pal.c("brass", 4))

    # 5. Celestial Spheres: Blazing Sun & 4 Orbiting Sky-Worlds
    # (A) Central Radiant Golden-Aether Sun (cx=24, cy=14.5, r=3.8)
    for y in range(10, 19):
        for x in range(20, 29):
            sd = math.hypot(x - 24.0, y - 14.5)
            if sd <= 3.8:
                if sd < 1.5:
                    c.rc(x, y, "white", 6)
                elif sd < 2.6:
                    c.rc(x, y, "yellow", 5)
                elif sd < 3.3:
                    c.rc(x, y, "orange", 5 if (x + y < 39) else 4)
                else:
                    c.rc(x, y, "orange", 2)
    # Four solar corona points
    for sx, sy in ((24, 9), (24, 19), (19, 14), (29, 14)):
        c.rc(sx, sy, "gold", 7)

    # (B) Ringed Sapphire Gas-Giant on left (cx=12, cy=14, r=3.0)
    c.line(8, 16, 16, 12, pal.c("gold", 6))  # back ring tip
    for y in range(11, 18):
        for x in range(9, 16):
            pd = math.hypot(x - 12.0, y - 14.0)
            if pd <= 3.0:
                if x <= 11 and y <= 13:
                    c.rc(x, y, "blue", 5)
                elif pd > 2.3:
                    c.rc(x, y, "navy", 1)
                else:
                    c.rc(x, y, "blue", 3 if y > 14 else 4)
    c.rc(11, 12, "white", 6)
    c.line(8, 15, 16, 13, pal.c("yellow", 5))  # front ring arc across planet!

    # (C) Glowing Cyan Aether-Ice Planet on upper right (cx=35, cy=12.5, r=2.6)
    for y in range(10, 16):
        for x in range(32, 38):
            qd = math.hypot(x - 35.0, y - 12.5)
            if qd <= 2.6:
                if qd < 1.1:
                    c.rc(x, y, "white", 6)
                elif x <= 35 and y <= 12:
                    c.rc(x, y, "aether", 5)
                else:
                    c.rc(x, y, "teal", 3 if qd < 2.1 else 1)

    # (D) Verdant Emerald World at (16, 20) & Crimson-Gold World + Moonlet at (30, 20)
    for px, py, pramp in ((16, 20, "foliage"), (30, 20, "red")):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 4:
                    idx = 5 if (dx <= 0 and dy <= 0) else (3 if dx + dy < 2 else 1)
                    c.rc(px + dx, py + dy, pramp, idx)
        c.rc(px - 1, py - 1, "white", 6)
    c.rc(33, 18, "white", 5)  # tiny silver moonlet orbiting red planet

    # 6. Front Halves of Ecliptic & Meridian Brass Rings + Zenith Finial
    for deg in range(0, 181, 2):
        rad = math.radians(deg)
        ex = int(round(24.0 + math.cos(rad) * 17.5))
        ey = int(round(15.5 + math.sin(rad) * 7.2))
        c.rc(ex, ey, "gold", 6 if deg % 20 == 0 else 5)
        c.rc(ex, ey + 1, "brass", 2)
    for deg in range(15, 166, 3):
        rad = math.radians(deg)
        mx = int(round(24.0 + math.cos(rad) * 13.5))
        my = int(round(14.5 + math.sin(rad) * 11.0))
        c.rc(mx, my, "gold" if mx < 25 else "brass", 5 if mx < 25 else 3)

    # Side trunnion brackets anchoring ecliptic ring to marble deck (x=6 & x=41)
    for bx_s in (6, 41):
        c.vline(bx_s, 16, 24, pal.c("brass", 4 if bx_s < 24 else 2))
        c.rc(bx_s, 15, "gold", 7)

    # Zenith Celestial Star Finial at (24, 2..4)
    c.rc(24, 2, "white", 6)
    c.hline(23, 25, 3, pal.c("gold", 7))
    c.rc(24, 4, "brass", 5)

    return c


# ---------------------------------------------------------------------------
# 5. si-f18-in-wind-organ-pipes.png (4x4 tiles = 64x64px)
# ---------------------------------------------------------------------------


def build_wind_organ_pipes(pal: PaletteBank) -> PixelCanvas:
    """
    Sanctum Aether-Wind Pipe Organ (64x64px):
      - Stepped 3/4 Cathedral Architecture with crisp horizontal 3/4 top planes
        (~39% vertical depth across pipe-tower cornices, wide windchest deck,
        mahogany console top, double ivory manual terrace & foreground bench!).
      - Graduated 3-tower organ pipe facade: flanking gilded-brass bass towers
        (5 pipes each) + soaring central silver-steel & cyan-aether principal
        rank (7 pipes) with glowing V-cut French mouths and twin pressurized
        cyan aether-glass wind reservoirs.
      - Protruding 3/4 rich mahogany console with parchment music rack (zero
        text), double ivory/darkwood manuals, stop jambs, radial foot pedals,
        and a matching 3/4 mahogany & velvet organist bench.
    """
    c = PixelCanvas(64, 64, pal)

    # 1. Grounding Floor Contact Shadows for Organ Case, Console & Bench
    c.contact_shadow_rect(7, 54, 57, 58)
    c.contact_shadow_rect(17, 58, 47, 62)

    # 2. Upper Mahogany Case Backboard & Twin Brass Tower Top Cornices
    c.fill_rect(7, 9, 56, 33, pal.c("darkwood", 1))
    c.stroke_rect(7, 9, 56, 33, pal.c("mahogany", 0))
    # Left & Right Tower 3/4 Horizontal Top Caps (y=6..10, 5px 3/4 top plane)
    for tx0, tx1 in ((6, 20), (43, 57)):
        c.wood_fill(tx0 + 1, 6, tx1 - 1, 9, "mahogany", 5, horizontal=True, seed=tx0)
        c.stroke_rect(tx0, 5, tx1, 10, pal.c("mahogany", 0))
        c.hline(tx0 + 1, tx1 - 1, 6, pal.c("gold", 6))
        c.hline(tx0 + 1, tx1 - 1, 10, pal.c("brass", 3))
        # Gilded finial acorns at outer tower corners
        c.rc(tx0 + 1, 4, "gold", 7)
        c.rc(tx1 - 1, 4, "gold", 7)

    # Central Cathedral Arch Crest behind tall silver rank (x=20..43, y=4..12)
    for y in range(4, 12):
        inset = max(0, (8 - y) * 2)
        c.hline(21 + inset, 42 - inset, y, pal.c("mahogany", 3 if y > 6 else 5))
        c.rc(21 + inset, y, "gold", 6)
        c.rc(42 - inset, y, "brass", 3)

    # 3. Graduated Gleaming Brass & Silver-Steel Organ Pipes (17 Pipes Total!)
    # Left & Right Bass Towers: 5 cylindrical gilded-brass pipes per tower
    for tower_x in (8, 45):
        pipe_tops = [10, 8, 7, 8, 10]
        for idx_p, ptop in enumerate(pipe_tops):
            px = tower_x + idx_p * 2 + (idx_p // 2)
            # Cylindrical 2px brass pipe body + mouth at y=27..29 + conical foot y=30..32
            for y in range(ptop, 30):
                if y == ptop:
                    c.rc(px, y, "ink", 1)
                    c.rc(px + 1, y, "gold", 6)
                elif y == 27:
                    c.rc(px, y, "ink", 0)
                    c.rc(px + 1, y, "aether", 5)  # subtle aether wind glint in mouth
                elif y == 28:
                    c.rc(px, y, "gold", 7)
                    c.rc(px + 1, y, "brass", 4)
                else:
                    c.rc(px, y, "gold", 6 if (y % 7 != 0) else 7)
                    c.rc(px + 1, y, "brass", 3)
            # Tapered pipe foot resting in windchest
            c.rc(px, 30, "brass", 5)
            c.rc(px + 1, 30, "brass", 2)
            c.rc(px, 31, "gold", 6)

    # Central Principal Rank: 7 soaring silver-steel pipes (x=21..41, y=2..32)
    silver_tops = [9, 6, 4, 2, 4, 6, 9]
    for idx_s, stop in enumerate(silver_tops):
        sx = 21 + idx_s * 3
        mouth_y = 26 - (1 if idx_s in (2, 3, 4) else 0)
        for y in range(stop, 30):
            if y == stop:
                c.rc(sx, y, "steel", 2)
                c.rc(sx + 1, y, "white", 6)
                c.rc(sx + 2, y, "steel", 4)
            elif y == mouth_y:
                c.rc(sx, y, "steel", 1)
                c.rc(sx + 1, y, "aether", 6)  # radiant cyan-white resonant mouth!
                c.rc(sx + 2, y, "teal", 3)
            elif y == mouth_y + 1:
                c.rc(sx, y, "white", 6)
                c.rc(sx + 1, y, "aether", 4)
                c.rc(sx + 2, y, "steel", 2)
            else:
                c.rc(sx, y, "steel", 5)
                c.rc(sx + 1, y, "white", 6 if idx_s == 3 else 5)
                c.rc(sx + 2, y, "steel", 2)
        # Conical pipe foot + brass collar at y=30..32
        c.hline(sx, sx + 2, 30, pal.c("steel", 4))
        c.rc(sx + 1, 31, "gold", 6)

    # Decorative Gilded Horizontal Pipe-Clamps across all 3 ranks (y=17)
    c.hline(8, 19, 17, pal.c("brass", 4))
    c.hline(21, 41, 16, pal.c("gold", 6))
    c.hline(45, 56, 17, pal.c("brass", 4))

    # 4. Wide 3/4 Horizontal Windchest Deck & Twin Cyan Aether Cylinders (y=31..38)
    c.wood_fill(6, 31, 57, 36, "teak", 5, horizontal=True, seed=811)
    c.stroke_rect(5, 31, 58, 37, pal.c("mahogany", 0))
    c.hline(6, 57, 31, pal.c("teak", 7))
    c.hline(6, 57, 36, pal.c("mahogany", 4))
    c.hline(6, 57, 37, pal.c("mahogany", 1))
    # Pipe-foot socket dots along 3/4 windchest top plane
    for sock_x in range(9, 56, 3):
        c.rc(sock_x, 32, "brass", 4)

    # Twin Pressurized Cyan Aether-Wind Glass Reservoirs on left & right ledges
    for ax in (6, 54):
        c.hline(ax, ax + 3, 24, pal.c("gold", 6))
        for y in range(25, 33):
            c.rc(ax, y, "teal", 2)
            c.rc(ax + 1, y, "white" if y % 3 == 0 else "aether", 6 if y % 3 == 0 else 5)
            c.rc(ax + 2, y, "aether", 4)
            c.rc(ax + 3, y, "glass", 2)
        c.hline(ax, ax + 3, 33, pal.c("brass", 4))

    # 5. Protruding 3/4 Mahogany Console, Music Rack & Double Ivory Manuals (y=37..56)
    # 3/4 Horizontal Console Top Lid (x=9..54, y=37..42, 6px deep horizontal plane)
    c.wood_fill(10, 38, 53, 41, "mahogany", 5, horizontal=True, seed=823)
    c.stroke_rect(9, 37, 54, 42, pal.c("mahogany", 0))
    c.hline(10, 53, 38, pal.c("mahogany", 6))

    # Brass Music Rack & Open Cream Sheet-Music Pages (x=25..38, y=34..40 — NO LETTERS!)
    c.stroke_rect(25, 34, 38, 40, pal.c("gold", 5))
    c.fill_rect(26, 35, 31, 39, pal.c("white", 6))
    c.fill_rect(32, 35, 37, 39, pal.c("cream", 5))
    c.vline(31, 35, 39, pal.c("coolwhite", 2))  # center spine fold
    # Purely pictorial horizontal musical stave dots (1px bar lines, zero glyphs)
    for my_s in (36, 38):
        c.hline(27, 30, my_s, pal.c("coolwhite", 2))
        c.hline(33, 36, my_s, pal.c("coolwhite", 2))

    # Console Cheek Blocks & Ivory Drawknob Stop Jambs (x=9..54, y=42..50)
    c.fill_rect(9, 42, 54, 51, pal.c("mahogany", 2))
    c.vline(9, 42, 55, pal.c("mahogany", 0))
    c.vline(54, 42, 55, pal.c("mahogany", 0))
    for jx in (11, 13, 50, 52):
        for jy in (43, 46, 49):
            c.rc(jx, jy, "white", 6)
            c.rc(jx, jy + 1, "brass", 3)

    # Stepped Double Ivory & Ebony Manuals (Swell y=42..45, Great y=46..49, x=15..48)
    for ky_top in (42, 46):
        # Ivory natural keys (4px deep horizontal 3/4 keybed!)
        for x in range(15, 49):
            is_gap = ((x - 15) % 2 == 1)
            c.rc(x, ky_top, "white", 5)
            c.rc(x, ky_top + 1, "white", 6)
            c.rc(x, ky_top + 2, "cream" if is_gap else "white", 4 if is_gap else 6)
            c.rc(x, ky_top + 3, "coolwhite", 2)  # front lip of ivory keys
        # Raised darkwood sharp/flat accidentals in musical 2-3 pattern
        for x in range(16, 47):
            mod7 = (x - 16) % 7
            if mod7 in (0, 2, 4, 5):
                c.vline(x, ky_top, ky_top + 1, pal.c("darkwood", 0))

    # Lower Console Knee-Panel & Radiating Wooden Pedalboard (x=10..53, y=51..56)
    c.fill_rect(10, 51, 53, 56, pal.c("darkwood", 1))
    for px_ped in range(19, 45, 2):
        c.vline(px_ped, 52, 55, pal.c("teak", 4))
    # Brass swell shoes in center
    c.fill_rect(30, 51, 33, 53, pal.c("gold", 5))

    # 6. Foreground 3/4 Mahogany & Celeste-Velvet Organist Bench (x=18..45, y=53..61)
    # Bench horizontal 3/4 padded top plane (x=18..45, y=53..57, 5px deep!)
    c.stroke_rect(18, 53, 45, 57, pal.c("mahogany", 0))
    c.wood_fill(19, 54, 44, 56, "mahogany", 5, horizontal=True, seed=859)
    # Plush celeste-blue velvet seat runner across bench top
    c.fill_rect(21, 54, 42, 55, pal.c("blue", 4))
    c.hline(21, 42, 54, pal.c("blue", 5))
    # Bench side trestle legs & stretcher bar (y=58..61)
    c.fill_rect(19, 58, 21, 61, pal.c("mahogany", 3))
    c.vline(18, 58, 61, pal.c("mahogany", 0))
    c.fill_rect(42, 58, 44, 61, pal.c("mahogany", 2))
    c.vline(45, 58, 61, pal.c("mahogany", 0))
    c.hline(22, 41, 59, pal.c("mahogany", 2))
    c.hline(19, 21, 61, pal.c("brass", 5))
    c.hline(42, 44, 61, pal.c("brass", 4))

    return c


# ---------------------------------------------------------------------------
# 6. si-f18-in-relic-display-pedestal.png (3x3 tiles = 48x48px)
# ---------------------------------------------------------------------------


def build_relic_display_pedestal(pal: PaletteBank) -> PixelCanvas:
    """
    Twin Fluted Marble Museum Pedestals (48x48px):
      - Shared 3/4 Beveled Sky-Marble Museum Platform Dais (x=3..44, y=33..45)
        with an 8px horizontal veined marble floor deck, inlaid gold border, and
        low corner brass stanchions with draped crimson velvet cord (zero text!).
      - Twin Fluted 3/4 Cloud-Marble Pedestals (Left x=6..21, Right x=26..41,
        y=19..39), each with a crisp 16x8px 3/4 horizontal marble capital top
        (~39% combined horizontal 3/4 top visibility).
      - Left Relic: Glass-domed golden winged crown on a royal crimson cushion.
      - Right Relic: Levitating faceted cyan sky-shard hovering in mid-air with
        spark motes & brass gyro-stabilizer arcs above an aether rune cradle.
    """
    c = PixelCanvas(48, 48, pal)

    # 1. Grounding Floor Contact Shadow under Museum Dais
    c.contact_shadow_rect(4, 43, 45, 46)

    # 2. Shared 3/4 Beveled Sky-Marble Museum Platform Dais (x=3..44, y=33..44)
    # 8px horizontal 3/4 veined marble platform top (y=33..40)
    c.marble_fill(4, 34, 43, 40, base_idx=5, seed=907)
    c.stroke_rect(3, 33, 44, 41, pal.c("coolwhite", 1))
    c.hline(4, 43, 34, pal.c("white", 6))
    c.vline(4, 34, 40, pal.c("white", 6))
    # Subtle inlaid gold museum border rectangle on dais top
    c.stroke_rect(5, 35, 42, 39, pal.c("brass", 5))

    # Molded front 3px vertical marble step & shadow (y=41..44)
    c.hline(3, 44, 41, pal.c("white", 6))
    c.hline(3, 44, 42, pal.c("coolwhite", 3))
    c.hline(3, 44, 43, pal.c("coolwhite", 1))
    c.hline(4, 43, 44, pal.c("ink", 1))

    # Contact shadows of the two pedestals onto the marble dais top
    c.fill_rect(7, 37, 22, 39, pal.c("coolwhite", 2))
    c.fill_rect(27, 37, 42, 39, pal.c("coolwhite", 2))

    # 3. Twin Fluted 3/4 Cloud-Marble Pedestals (Left x=6..21, Right x=26..41)
    for px0 in (6, 26):
        px1 = px0 + 15
        # Molded marble torus foot (y=36..38)
        c.stroke_rect(px0, 36, px1, 38, pal.c("coolwhite", 0))
        c.hline(px0 + 1, px1 - 1, 36, pal.c("white", 6))
        c.hline(px0 + 1, px1 - 1, 37, pal.c("coolwhite", 3))

        # Fluted vertical column shaft (x=px0+1..px1-1, y=27..35)
        for y in range(27, 36):
            c.rc(px0 + 1, y, "coolwhite", 0)
            c.rc(px1 - 1, y, "coolwhite", 0)
            for dx in range(2, 14):
                x = px0 + dx
                # Alternating sunlit arris ridges and cool-shadow vertical flutes
                is_flute = (dx in (4, 7, 10, 12))
                if y == 27:
                    c.rc(x, y, "coolwhite", 1)  # capital overhang shadow
                elif is_flute:
                    c.rc(x, y, "coolwhite", 2 if dx < 9 else 1)
                else:
                    c.rc(x, y, "white", 6 if dx < 8 else (5 if dx < 12 else 4))

        # Crisp 16x8px 3/4 Horizontal Marble Capital Top Plane (y=19..26)
        c.marble_fill(px0 + 1, 20, px1 - 1, 24, base_idx=6, seed=px0 + 19)
        c.stroke_rect(px0, 19, px1, 26, pal.c("coolwhite", 0))
        c.hline(px0 + 1, px1 - 1, 20, pal.c("white", 6))
        c.hline(px0 + 1, px1 - 1, 25, pal.c("coolwhite", 3))  # front cornice lip
        # Small brass plaque plate on front shaft (purely metallic bevel, zero text!)
        c.fill_rect(px0 + 6, 30, px0 + 9, 32, pal.c("gold", 5))
        c.hline(px0 + 6, px0 + 9, 32, pal.c("brass", 2))

    # Foreground low brass corner stanchions & crimson velvet cord cues
    for sx in (5, 23, 24, 42):
        c.vline(sx, 38, 41, pal.c("brass", 4))
        c.rc(sx, 37, "gold", 7)
    c.line(6, 39, 13, 41, pal.c("red", 3))
    c.line(13, 41, 22, 39, pal.c("red", 2))
    c.line(25, 39, 33, 41, pal.c("red", 3))
    c.line(33, 41, 41, 39, pal.c("red", 2))

    # 4. Left Relic (x=7..20, y=4..24): Glass-Domed Golden Winged Sky-Crown
    # Brass bell-jar base ring on left capital (x=7..20, y=22..24)
    c.hline(7, 20, 23, pal.c("gold", 6))
    c.hline(8, 19, 24, pal.c("brass", 2))
    # Plush crimson velvet cushion inside dome (x=9..18, y=19..22)
    c.fill_rect(9, 19, 18, 22, pal.c("red", 3))
    c.hline(10, 17, 19, pal.c("red", 4))
    c.hline(9, 18, 22, pal.c("red", 1))
    c.rc(8, 22, "gold", 6)   # left gold tassel
    c.rc(19, 22, "gold", 6)  # right gold tassel

    # Arched Crystal Glass Bell Dome (x=7..20, y=5..22)
    for y in range(6, 23):
        arch = 0
        if y < 11:
            arch = int(round(math.sqrt(max(0.0, 25.0 - (11 - y) * (11 - y)))))
            x0, x1 = 13 - arch, 14 + arch
        else:
            x0, x1 = 7, 20
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 6:
                c.rc(x, y, "glass", 5 if x < 14 else 3)
            else:
                # Subtle cool celeste glass interior backing
                c.rc(x, y, "glass", 2 if (x + y < 28) else 1)

    # Golden Winged Sky-Crown gleaming inside the glass dome (x=9..18, y=12..20)
    # Upswept snowy-gold left & right wings (x=9..11 and x=16..18, y=12..18)
    for wy, wx_off in ((12, 0), (13, 0), (14, 1), (15, 1), (16, 2)):
        c.rc(9 + wx_off // 2, wy, "white", 6)
        c.rc(10 + wx_off // 2, wy + 1, "gold", 6)
        c.rc(18 - wx_off // 2, wy, "white", 5)
        c.rc(17 - wx_off // 2, wy + 1, "brass", 5)
    # Golden crown circlet & spires (x=11..16, y=14..19)
    c.fill_rect(11, 17, 16, 19, pal.c("gold", 6))
    c.hline(11, 16, 19, pal.c("brass", 3))
    c.rc(11, 15, "gold", 7)
    c.rc(13, 14, "white", 6)
    c.rc(14, 14, "gold", 7)
    c.rc(16, 15, "gold", 5)
    # Central cyan sky-sapphire & flanking ruby gems in crown band
    c.rc(13, 18, "aether", 5)
    c.rc(14, 18, "teal", 4)
    c.rc(11, 18, "red", 4)
    c.rc(16, 18, "red", 3)

    # Crisp front glass dome specular reflection streak & brass top finial
    c.line(9, 9, 9, 16, pal.c("white", 6))
    c.rc(10, 8, "white", 6)
    c.rc(11, 7, "glass", 6)
    c.hline(13, 14, 5, pal.c("gold", 7))
    c.rc(13, 4, "white", 6)

    # 5. Right Relic (x=27..40, y=3..24): Levitating Radiant Cyan Sky-Shard
    # Concentric brass & glowing cyan aether containment rune cradle on right top (y=20..24)
    for y in range(20, 25):
        for x in range(28, 40):
            rd = math.hypot((x - 33.5) / 5.5, (y - 22.0) / 2.2)
            if rd <= 1.0:
                if rd > 0.72:
                    c.rc(x, y, "gold" if y < 22 else "brass", 6 if y < 22 else 3)
                elif rd > 0.42:
                    c.rc(x, y, "aether", 4)
                else:
                    c.rc(x, y, "white", 6)

    # Clear levitation air-gap at y=18..19 with upward cyan energy motes!
    for mx, my, mcol in ((29, 17, 5), (38, 16, 4), (28, 9, 5), (39, 7, 4), (31, 19, 5)):
        c.rc(mx, my, "aether", mcol)

    # Orbiting miniature brass gyro-stabilizer ring around crystal waist (y=10..14)
    for deg in range(190, 355, 12):
        rad = math.radians(deg)
        gx = int(round(33.5 + math.cos(rad) * 6.0))
        gy = int(round(11.5 + math.sin(rad) * 2.3))
        c.rc(gx, gy, "brass", 3)

    # Faceted Hexagonal Bipyramid Cyan Sky-Shard hovering at (x=30..37, y=3..17)
    for y in range(3, 18):
        # Diamond-bipyramid width profile peaking at y=10..11
        half_w = min((y - 2) // 2 + 1, (18 - y) // 2 + 1, 4)
        if y in (3, 17):
            half_w = 1
        x_left = 34 - half_w
        x_right = 33 + half_w
        for x in range(x_left, x_right + 1):
            if x == x_left and y <= 11:
                c.rc(x, y, "white", 6)  # razor-bright top-left crystal edge
            elif x == x_right or y == 17:
                c.rc(x, y, "teal", 1 if y > 12 else 2)  # deep teal-sapphire contour
            elif x == 33:
                c.rc(x, y, "white" if 7 <= y <= 13 else "aether", 6 if 7 <= y <= 13 else 5)
            elif x < 33:
                c.rc(x, y, "aether", 5 if y < 12 else 4)
            else:
                c.rc(x, y, "teal", 4 if y < 11 else 3)

    # Front half of brass gyro-stabilizer ring crossing in front of crystal (y=12..14)
    for deg in range(15, 166, 10):
        rad = math.radians(deg)
        gx = int(round(33.5 + math.cos(rad) * 6.0))
        gy = int(round(11.5 + math.sin(rad) * 2.3))
        c.rc(gx, gy, "gold", 6 if gx < 34 else 4)
    c.rc(33, 3, "white", 6)

    return c


# ---------------------------------------------------------------------------
# Strict Verification & Staging Batch Runner
# ---------------------------------------------------------------------------

SPRITE_BUILDERS: Sequence[
    Tuple[str, Tuple[int, int], Callable[[PaletteBank], PixelCanvas]]
] = [
    ("si-f18-in-tavern-bar-counter.png", (80, 48), build_tavern_bar_counter),
    ("si-f18-in-tavern-round-table.png", (48, 48), build_tavern_round_table),
    ("si-f18-in-aether-forge-anvil.png", (64, 48), build_aether_forge_anvil),
    ("si-f18-in-brass-orrery-stand.png", (48, 48), build_brass_orrery_stand),
    ("si-f18-in-wind-organ-pipes.png", (64, 64), build_wind_organ_pipes),
    ("si-f18-in-relic-display-pedestal.png", (48, 48), build_relic_display_pedestal),
]


def verify_png_strict(png_path: Path, pal: PaletteBank) -> Dict[str, int]:
    with Image.open(png_path) as im:
        if im.mode != "RGBA":
            raise AssertionError(f"{png_path.name}: expected RGBA mode, got {im.mode}")
        w, h = im.size
        raw_bytes = im.tobytes()

    if w % 16 != 0 or h % 16 != 0:
        raise AssertionError(f"{png_path.name}: dimensions {w}x{h} not multiples of 16")

    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for i in range(0, len(raw_bytes), 4):
        r = raw_bytes[i]
        g = raw_bytes[i + 1]
        b = raw_bytes[i + 2]
        a = raw_bytes[i + 3]
        if a not in (0, 255):
            av += 1
        if a == 255:
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in pal.allowed_rgb:
                pv += 1

    if pv != 0 or av != 0 or pure_black != 0 or opaque == 0:
        raise AssertionError(
            f"{png_path.name} failed strict check: pv={pv}, av={av}, "
            f"pure_black={pure_black}, opaque={opaque}"
        )
    return {
        "w": w,
        "h": h,
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
        "opaque": opaque,
    }


def generate_all(
    out_dir: Path = DEFAULT_OUT_DIR,
    palette_path: Path = DEFAULT_PALETTE_PATH,
    x4_dir: Optional[Path] = None,
) -> List[Path]:
    pal = PaletteBank(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    if x4_dir is not None:
        x4_dir.mkdir(parents=True, exist_ok=True)

    written: List[Path] = []
    with tempfile.TemporaryDirectory(prefix="ogv2_f13_sky_") as tmp:
        stage_dir = Path(tmp)
        for filename, expected_size, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            img = canvas.to_image()
            if img.size != expected_size:
                raise AssertionError(
                    f"{filename}: size mismatch {img.size} != expected {expected_size}"
                )
            staged_png = stage_dir / filename
            img.save(staged_png, format="PNG")
            stats = verify_png_strict(staged_png, pal)

            dest = out_dir / filename
            shutil.copy2(staged_png, dest)
            written.append(dest)

            if x4_dir is not None:
                img_x4 = img.resize(
                    (img.width * 4, img.height * 4), Image.Resampling.NEAREST
                )
                x4_name = (
                    f"{Path(filename).stem}-x4.png"
                    if x4_dir.resolve() == out_dir.resolve()
                    else filename
                )
                img_x4.save(x4_dir / x4_name, format="PNG")

            print(
                f"[F13 OK] {filename:38s} {stats['w']:2d}x{stats['h']:2d} "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['pure_black']} "
                f"opaque={stats['opaque']} -> {dest}"
            )

    return written


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate F13 Sky-Island Indoor Tavern, Forge & Observatory Furniture C (6 Gold sprites)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE_PATH,
        help="Path to locked sky-island.json palette",
    )
    parser.add_argument(
        "--x4-dir",
        type=Path,
        default=None,
        help="Optional directory for 4x NEAREST preview PNGs",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main() -> None:
    args = parse_args()
    generate_all(out_dir=args.out_dir, palette_path=args.palette, x4_dir=args.x4_dir)


if __name__ == "__main__":
    main()
