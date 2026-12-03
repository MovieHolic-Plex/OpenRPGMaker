#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Wave 12 — Worker G40 (Gothic Manor Interiors B)
=============================================================================
Generates ONLY the 6 assigned `gothic-manor` Aristocratic & Horror Interiors B
Gold Standard 1x pixel-art sprites anchored to `references/mc-c-campus-aid-counter.png`
and `references/mc-c-campus-scoreboard.png` using the strict locked
`palettes/gothic-manor.json` palette:

  1. gm-w12-in-alchemy-autopsy-table.png  (4x2 = 64x32px)
  2. gm-w12-in-cursed-mirror-vanity.png   (3x3 = 48x48px)
  3. gm-w12-in-long-banquet-table.png     (6x3 = 96x48px)
  4. gm-w12-in-grandfather-clock.png      (2x3 = 32x48px)
  5. gm-w12-in-canopy-fourposter.png      (4x4 = 64x64px)
  6. gm-w12-in-suit-of-armor-pair.png     (3x3 = 48x48px)

All sprites enforce:
  - palette_violations == 0 against palettes/gothic-manor.json
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black (#000000) == 0
  - Material-colored soft contours (wood[0], red[0], maple[0], steel[0], yellow[0], glass[0])
  - Unmistakable 32-42% visible horizontal 3/4 top surfaces and crisp micro-props
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g40"


# ---------------------------------------------------------------------------
# Locked Palette Bank & Deterministic Texture Hash
# ---------------------------------------------------------------------------


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Strict locked palette accessor with semantic Gothic ramp aliases."""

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

        # Semantic aliases constructed strictly from existing gothic-manor.json colors
        self.ramps["brass"] = list(self.ramps["yellow"])
        self.ramps["copper"] = [
            self.ramps["orange"][0],
            self.ramps["orange"][1],
            self.ramps["rooftile"][3],
            self.ramps["rooftile"][4],
            self.ramps["rooftile"][5],
            self.ramps["yellow"][5],
        ]
        self.ramps["purple"] = [
            self.ramps["ink"][0],
            self.ramps["ink"][1],
            self.ramps["ink"][2],
            self.ramps["pink"][1],
            self.ramps["pink"][2],
            self.ramps["pink"][3],
            self.ramps["pink"][4],
        ]
        self.ramps["slate"] = list(self.ramps["kawara"])

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> List[RGBA]:
        return self.ramps[name]


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/velvet/stone grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# Pixel Canvas & Reusable Bespoke 3/4 Gothic Craft Primitives
# ---------------------------------------------------------------------------


class PixelCanvas:
    """Exact integer RGBA buffer enforcing locked palette & binary alpha."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: List[List[RGBA]] = [[CLEAR for _ in range(width)] for _ in range(height)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y][x]

    def px(self, x: int, y: int, color: RGBA) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            self.buf[y][x] = CLEAR
            return
        rgb = (color[0], color[1], color[2])
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"Off-palette RGB {rgb} at ({x}, {y})")
        self.buf[y][x] = (color[0], color[1], color[2], 255)

    def px_if_empty(self, x: int, y: int, color: RGBA) -> None:
        if self.in_bounds(x, y) and self.buf[y][x][3] == 0:
            self.px(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        """Crisp Bresenham integer pixel line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.px(cx, cy, color)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def fill_oval(self, cx: float, cy: float, rx: float, ry: float, color: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color)

    def ground_shadow(self, x0: int, x1: int, y_core: int, depth: int = 2) -> None:
        """Soft 2-tone grounded contact shadow cast slightly bottom-right."""
        core = self.pal.c("ink", 0)
        penumbra = self.pal.c("asphalt", 1)
        self.hline(x0 + 1, x1, y_core, core)
        if depth >= 2:
            self.hline(x0 + 2, x1 - 1, y_core + 1, penumbra)
            self.px(x0, y_core, penumbra)
            self.px(x1 + 1, y_core, penumbra)

    def wood_top_planks(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str = "wood",
        base_idx: int = 3,
        seam_rows: Sequence[int] = (),
        seed: int = 11,
    ) -> None:
        """Sculpts a 3/4 sunlit wood tabletop with top-left illumination & plank seams."""
        span_x = max(1, x1 - x0)
        span_y = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            ry = (y - y0) / span_y
            for x in range(x0, x1 + 1):
                rx = (x - x0) / span_x
                # Top-left daylight falloff
                light_bias = (1.0 - 0.55 * rx) + (1.0 - 0.65 * ry) - 1.0
                h = dhash(x // 3, y, seed)
                grain = 1 if h > 205 else (-1 if h < 38 else 0)
                idx = base_idx + grain + (1 if light_bias > 0.24 else (-1 if light_bias < -0.28 else 0))
                if y in seam_rows:
                    idx = max(1, base_idx - 1)
                    if (x + y * 7) % 19 == 0:
                        idx = max(0, base_idx - 2)
                self.px(x, y, self.pal.c(ramp, idx))
        # Sunlit north-west inner bevel
        self.hline(x0 + 1, x1 - 1, y0, self.pal.c(ramp, base_idx + 2))
        self.vline(x0, y0 + 1, y1 - 1, self.pal.c(ramp, base_idx + 1))

    def candle_with_flame(
        self,
        x: int,
        y_base: int,
        wax_h: int,
        drip_side: int = 1,
    ) -> None:
        """Draws a miniature tallow taper candle + glowing 3-tone flame."""
        p = self.pal
        y_top = y_base - wax_h + 1
        for y in range(y_top, y_base + 1):
            tone = 6 if y == y_top else (5 if (y - y_top) < wax_h // 2 else 4)
            self.px(x, y, p.c("cream", tone))
        if wax_h >= 3:
            self.px(x + drip_side, y_top + 1, p.c("cream", 5))
            self.px(x + drip_side, y_top + 2, p.c("cream", 3))
        # Wick & teardrop flame
        self.px(x, y_top - 1, p.c("orange", 3))
        self.px(x, y_top - 2, p.c("yellow", 5))
        self.px(x, y_top - 3, p.c("yellow", 4))
        self.px_if_empty(x - 1, y_top - 2, p.c("orange", 4))

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: List[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        return img


# ---------------------------------------------------------------------------
# Sprite 1: gm-w12-in-alchemy-autopsy-table.png (4x2 = 64x32 px)
# 연금술·해부 지하 실험 작업대
# ---------------------------------------------------------------------------


def build_alchemy_autopsy_table(pal: PaletteBank) -> PixelCanvas:
    """
    64x32 heavy Gothic underground oak-and-iron alchemy & autopsy workbench:
      - Unmistakable 3/4 oak plank tabletop (y=6..18, 13px = 40.6% height!)
        reinforced with riveted wrought-iron corner brackets & slate drain pan.
      - Left: polished steel surgical/autopsy tray with crimson gauze, scalpel & saw.
      - Center-left: brass spirit burner heating a bubbling emerald-teal alembic
        connected via arched glass vapor tube to a copper-helix coil condenser
        dripping glowing violet distillate into a receiving flask.
      - Center-right: wooden rack of corked reagent test tubes.
      - Right: open leather-bound anatomical/alchemical grimoire with crimson diagram.
      - Undercarriage: labeled apothecary drawers + dark slatted shelf with carboys.
    """
    c = PixelCanvas(64, 32, pal)
    p = pal

    # 1. Grounded contact shadow beneath the 3 heavy iron-shod legs & stretcher
    c.ground_shadow(3, 60, 30, depth=2)
    c.hline(4, 59, 29, p.c("ink", 0))

    # 2. Recessed dark workbench undercarriage & lower slatted oak shelf (y=20..29)
    c.fill_rect(4, 20, 59, 28, p.c("ink", 0))
    c.fill_rect(6, 25, 57, 27, p.c("darkwood", 1))
    # Slatted oak stretcher boards at y=27..28
    for x in range(6, 58):
        plank_tone = 3 if (x % 6) < 4 else 2
        c.px(x, 27, p.c("darkwood", plank_tone))
        c.px(x, 28, p.c("darkwood", 1))

    # Stowed lower-shelf laboratory carboys, stoneware jar & coiled copper tubing
    # Left stoneware specimen crock (x=10..15, y=24..27)
    c.fill_rect(10, 25, 15, 27, p.c("stone", 2))
    c.hline(11, 14, 24, p.c("stone", 4))
    c.hline(11, 13, 25, p.c("cream", 4))
    c.px(12, 25, p.c("red", 2))
    # Coiled copper tubing on left-center shelf (x=18..24, y=25..27)
    for x in range(18, 25):
        c.px(x, 26, p.c("copper", 3 if x % 2 == 0 else 2))
        if 19 <= x <= 23:
            c.px(x, 25, p.c("copper", 4))
    # Right stowed glowing reagent bottles under bench (x=36..53, y=24..27)
    carboys = [
        (37, "foliage", 4, "foliage", 2),
        (43, "orange", 4, "orange", 2),
        (49, "teal", 4, "teal", 2),
    ]
    for bx, r_hi, i_hi, r_lo, i_lo in carboys:
        c.fill_rect(bx, 25, bx + 3, 27, p.c("glass", 1))
        c.px(bx + 1, 24, p.c("cedar", 4))
        c.px(bx + 2, 24, p.c("glass", 3))
        c.px(bx + 1, 25, p.c("white", 5))
        c.px(bx + 2, 25, p.c(r_hi, i_hi))
        c.px(bx + 1, 26, p.c(r_hi, i_hi))
        c.px(bx + 2, 26, p.c(r_lo, i_lo))

    # 3. Three apothecary / surgical instrument drawers in front apron (y=21..24)
    c.fill_rect(6, 21, 57, 24, p.c("darkwood", 2))
    drawer_spans = [(8, 26), (34, 44), (46, 55)]
    for dx0, dx1 in drawer_spans:
        c.hline(dx0, dx1, 21, p.c("wood", 3))
        c.fill_rect(dx0, 22, dx1, 23, p.c("darkwood", 3))
        c.hline(dx0, dx1, 24, p.c("darkwood", 0))
        c.vline(dx0, 21, 24, p.c("darkwood", 1))
        c.vline(dx1, 21, 24, p.c("darkwood", 0))
        mid = (dx0 + dx1) // 2
        # Brass cup-pull handle
        c.px(mid - 1, 22, p.c("brass", 3))
        c.px(mid, 22, p.c("brass", 5))
        c.px(mid + 1, 22, p.c("brass", 2))
        # Tiny cream apothecary index card on wide left drawer
        if dx1 - dx0 > 12:
            c.px(dx0 + 2, 22, p.c("cream", 5))
            c.px(dx0 + 3, 22, p.c("cream", 4))

    # 4. Three heavy oak legs shod in riveted wrought-iron boots (x=3..6, 29..32, 57..60)
    for lx in (3, 29, 57):
        c.fill_rect(lx, 20, lx + 3, 29, p.c("wood", 1))
        c.vline(lx, 20, 29, p.c("wood", 0))
        c.vline(lx + 1, 20, 26, p.c("wood", 3))
        c.vline(lx + 2, 20, 26, p.c("wood", 2))
        c.vline(lx + 3, 20, 29, p.c("darkwood", 0))
        # Iron boot cuff at bottom of leg
        c.fill_rect(lx, 27, lx + 3, 29, p.c("steel", 1))
        c.px(lx + 1, 27, p.c("steel", 4))
        c.px(lx + 2, 27, p.c("steel", 2))
        c.px(lx + 1, 28, p.c("steel", 3))

    # 5. Unmistakable 3/4 Heavy Oak Plank Tabletop (x=2..61, y=6..18) + Front Lip (y=19..20)
    c.wood_top_planks(
        3, 7, 60, 17, ramp="wood", base_idx=4, seam_rows=(10, 14), seed=401
    )
    # Material-colored [0] soft contour around tabletop (chamfered outer corners)
    c.hline(3, 60, 6, p.c("wood", 1))
    c.hline(4, 59, 7, p.c("cedar", 4))
    c.vline(2, 7, 18, p.c("wood", 0))
    c.vline(61, 7, 18, p.c("wood", 0))
    # Thick front plank thickness lip (y=18..20) with iron tie-bar & rivets
    c.hline(3, 60, 18, p.c("cedar", 4))
    c.hline(3, 60, 19, p.c("wood", 2))
    c.hline(3, 60, 20, p.c("wood", 0))
    # Riveted wrought-iron corner brackets on all 4 tabletop corners
    for cx0, cy0, flip_x, flip_y in [
        (3, 6, 1, 1),
        (60, 6, -1, 1),
        (3, 18, 1, -1),
        (60, 18, -1, -1),
    ]:
        for d in range(4):
            c.px(cx0 + d * flip_x, cy0, p.c("steel", 3 if d < 2 else 2))
        for d in range(3):
            c.px(cx0, cy0 + d * flip_y, p.c("steel", 3 if d == 0 else 2))
        c.px(cx0 + flip_x, cy0 + flip_y, p.c("coolwhite", 4))
    # Front-edge iron rivets
    for rx in (14, 28, 35, 49):
        c.px(rx, 19, p.c("steel", 4))
        c.px(rx + 1, 19, p.c("steel", 1))

    # 6. Recessed Zinc/Slate Autopsy & Spill Drainage Pan on Left-Center (x=5..37, y=8..16)
    c.fill_rect(5, 8, 37, 16, p.c("kuro", 2))
    c.hline(5, 37, 8, p.c("kuro", 1))
    c.vline(5, 8, 16, p.c("kuro", 1))
    c.hline(6, 36, 16, p.c("steel", 4))
    c.vline(37, 9, 16, p.c("steel", 3))
    # Subtle drainage grooves & drain hole at (35, 15)
    for gx in (19, 27):
        c.vline(gx, 9, 15, p.c("kuro", 1))
    c.px(35, 15, p.c("kuro", 0))
    c.px(34, 15, p.c("steel", 1))

    # 7. Prop A — Surgical & Autopsy Instrument Tray (x=7..18, y=9..15)
    # Soft tabletop drop shadow
    c.hline(8, 19, 16, p.c("kuro", 0))
    c.vline(19, 10, 15, p.c("kuro", 1))
    # Silvered 3/4 rimmed tray
    c.fill_rect(7, 9, 18, 15, p.c("steel", 3))
    c.hline(7, 18, 9, p.c("coolwhite", 4))
    c.vline(7, 9, 15, p.c("coolwhite", 3))
    c.hline(7, 18, 15, p.c("steel", 1))
    c.vline(18, 9, 15, p.c("steel", 1))
    c.fill_rect(8, 10, 17, 14, p.c("kuro", 2))
    # Crimson-stained surgical gauze pad (x=8..11, y=11..14)
    c.fill_rect(8, 11, 11, 13, p.c("white", 5))
    c.px(9, 12, p.c("red", 2))
    c.px(10, 12, p.c("maple", 2))
    c.px(10, 13, p.c("red", 3))
    # Gleaming surgical scalpel & bone forceps (x=12..17)
    c.line(12, 13, 15, 10, p.c("coolwhite", 5))
    c.px(12, 14, p.c("brass", 3))
    c.line(14, 14, 17, 11, p.c("steel", 5))
    c.px(16, 13, p.c("red", 2))

    # 8. Prop B — Brass Spirit Burner + Bubbling Emerald Alembic + Coil Condenser (x=20..37)
    # Wrought-iron tripod legs & ring stand (x=20..27, y=9..15)
    c.vline(20, 9, 15, p.c("kuro", 0))
    c.vline(27, 9, 15, p.c("kuro", 0))
    c.hline(20, 27, 9, p.c("steel", 2))
    # Tiny brass spirit burner & alcohol flame underneath flask (x=22..25, y=12..15)
    c.fill_rect(22, 14, 25, 15, p.c("brass", 3))
    c.px(22, 14, p.c("brass", 5))
    c.px(25, 15, p.c("brass", 1))
    c.px(23, 13, p.c("brass", 4))
    c.px(23, 12, p.c("glass", 5))
    c.px(24, 12, p.c("yellow", 5))
    c.px(23, 11, p.c("orange", 4))

    # Round-bottom boiling flask with bubbling emerald-teal elixir (x=20..27, y=4..10)
    c.fill_oval(23.5, 7.5, 3.6, 3.2, p.c("glass", 1))
    c.fill_oval(23.5, 8.2, 2.8, 2.1, p.c("foliage", 3))
    c.hline(22, 25, 7, p.c("teal", 4))
    c.px(22, 8, p.c("foliage", 5))
    c.px(24, 8, p.c("foliage", 6))
    c.px(23, 9, p.c("foliage", 4))
    c.px(25, 9, p.c("foliage", 2))
    # Specular glass reflection & rising vapor bubbles
    c.px(21, 6, p.c("coolwhite", 5))
    c.px(21, 7, p.c("glass", 5))
    c.px(23, 6, p.c("teal", 5))
    # Riveted copper alembic helmet cap & swan-neck dome (x=21..26, y=2..5)
    c.fill_rect(22, 3, 25, 5, p.c("copper", 3))
    c.hline(21, 26, 5, p.c("copper", 2))
    c.px(22, 3, p.c("copper", 5))
    c.px(23, 2, p.c("copper", 4))
    c.px(24, 2, p.c("copper", 3))
    c.px(25, 4, p.c("copper", 1))

    # Arched glass vapor delivery bridge (x=25..33, y=1..4)
    vapor_pts = [(25, 2), (26, 1), (27, 1), (28, 1), (29, 1), (30, 2), (31, 2), (32, 3), (33, 4)]
    for vx, vy in vapor_pts:
        c.px(vx, vy, p.c("glass", 5))
        c.px_if_empty(vx, vy + 1, p.c("glass", 2))
    c.px(27, 1, p.c("coolwhite", 5))
    c.px(29, 2, p.c("teal", 4))

    # Vertical iron clamp stand & glass jacketed copper-spiral coil condenser (x=30..36, y=4..12)
    c.vline(30, 5, 15, p.c("steel", 1))
    c.hline(30, 32, 8, p.c("steel", 3))
    c.fill_rect(32, 4, 35, 11, p.c("glass", 2))
    c.vline(32, 4, 11, p.c("glass", 5))
    c.vline(35, 4, 11, p.c("glass", 0))
    # Visible helical copper/brass inner cooling coil inside glass jacket!
    for cy in (5, 7, 9):
        c.px(33, cy, p.c("copper", 4))
        c.px(34, cy + 1, p.c("brass", 4))
        c.px(33, cy + 1, p.c("copper", 2))
    c.px(32, 5, p.c("coolwhite", 5))

    # Receiving Erlenmeyer flask with glowing eerie violet/amethyst distillate (x=31..36, y=12..15)
    c.px(33, 11, p.c("purple", 5))  # falling violet droplet!
    c.hline(33, 34, 12, p.c("glass", 4))
    c.fill_rect(32, 13, 35, 15, p.c("purple", 2))
    c.hline(31, 36, 15, p.c("purple", 1))
    c.px(31, 14, p.c("glass", 4))
    c.px(36, 14, p.c("glass", 0))
    c.px(33, 13, p.c("purple", 5))
    c.px(34, 14, p.c("purple", 4))
    c.px(32, 14, p.c("white", 6))

    # 9. Prop C — Wooden Test-Tube Rack with 4 Corked Reagent Vials (x=39..46, y=4..14)
    c.hline(40, 47, 14, p.c("wood", 1))
    c.hline(39, 46, 8, p.c("cedar", 3))
    c.hline(39, 46, 13, p.c("wood", 2))
    c.vline(39, 8, 13, p.c("wood", 1))
    c.vline(46, 8, 13, p.c("wood", 0))
    vials = [
        (40, "foliage", 5, "foliage", 3),
        (42, "purple", 5, "purple", 3),
        (44, "teal", 5, "teal", 3),
    ]
    for vx, vr_hi, vi_hi, vr_lo, vi_lo in vials:
        c.px(vx, 4, p.c("cedar", 4))
        c.px(vx, 5, p.c("glass", 5))
        c.px(vx, 6, p.c("coolwhite", 5))
        c.px(vx, 7, p.c(vr_hi, vi_hi))
        for vy in range(9, 13):
            c.px(vx, vy, p.c(vr_hi if vy < 11 else vr_lo, vi_hi if vy < 11 else vi_lo))

    # 10. Prop D — Open Leather-Bound Anatomical / Alchemical Grimoire (x=48..59, y=8..16)
    # Soft tabletop drop shadow
    c.hline(49, 60, 17, p.c("wood", 1))
    c.vline(60, 9, 16, p.c("wood", 1))
    # Crimson-leather binding & brass corner bosses
    c.fill_rect(48, 8, 59, 16, p.c("maple", 1))
    c.hline(48, 59, 16, p.c("maple", 0))
    for bx, by in [(48, 8), (59, 8), (48, 15), (59, 15)]:
        c.px(bx, by, p.c("brass", 4))
    # Arched 3/4 parchment pages (left page x=49..53, spine x=53..54, right page x=54..58)
    c.fill_rect(49, 9, 53, 14, p.c("cream", 5))
    c.fill_rect(54, 9, 58, 14, p.c("cream", 6))
    c.hline(49, 58, 15, p.c("cream", 3))  # page thickness edge!
    c.vline(53, 9, 15, p.c("cream", 2))   # center gutter crease
    # Left page: crimson anatomical ribcage / alchemical circle diagram
    c.px(50, 10, p.c("red", 2))
    c.px(51, 10, p.c("red", 3))
    c.px(50, 11, p.c("red", 3))
    c.px(52, 11, p.c("red", 2))
    c.px(51, 12, p.c("red", 1))
    c.px(50, 13, p.c("ink", 2))
    c.px(52, 13, p.c("ink", 2))
    # Right page: tiny arcane script lines & dangling gold ribbon bookmark
    c.hline(55, 57, 10, p.c("ink", 2))
    c.hline(55, 57, 12, p.c("ink", 1))
    c.hline(55, 56, 13, p.c("red", 2))
    c.px(53, 15, p.c("brass", 4))
    c.px(53, 16, p.c("brass", 5))
    c.px(54, 17, p.c("brass", 3))

    return c


# ---------------------------------------------------------------------------
# Sprite 2: gm-w12-in-cursed-mirror-vanity.png (3x3 = 48x48 px)
# 금 간 금장 거울 저주받은 화장대
# ---------------------------------------------------------------------------


def build_cursed_mirror_vanity(pal: PaletteBank) -> PixelCanvas:
    """
    48x48 ornate Victorian mahogany & gilt-rococo dressing vanity:
      - Tall arched gilded mirror frame (y=2..23) crowned by rococo scrollwork & ruby gem.
      - Beveled dark glass (glass/navy/slate) showing an eerie pale-violet ghostly
        silhouette & sharp spiderweb fracture rays.
      - Clear 3/4 serpentine mahogany tabletop (y=22..31) with lace mat, crimson-lined
        open jewelry casket, crystal perfume atomizer, silver hairbrush & melting candle.
      - Twin carved cabriole drawer pedestals + tufted crimson-velvet stool tucked in front.
    """
    c = PixelCanvas(48, 48, pal)
    p = pal

    # 1. Grounded floor contact shadows under vanity pedestals & foreground velvet stool
    c.ground_shadow(5, 42, 44, depth=2)
    c.ground_shadow(16, 31, 45, depth=2)

    # 2. Lower Vanity Kneehole Shadow, Twin Drawer Pedestals & Carved Cabriole Legs (y=31..44)
    c.fill_rect(14, 31, 33, 42, p.c("ink", 0))
    # Left pedestal (x=5..15) & Right pedestal (x=32..42)
    for px0, px1 in [(5, 15), (32, 42)]:
        c.fill_rect(px0, 31, px1, 37, p.c("darkwood", 2))
        c.vline(px0, 31, 37, p.c("wood", 0))
        c.vline(px1, 31, 37, p.c("darkwood", 0))
        c.hline(px0, px1, 37, p.c("wood", 0))
        # Recessed mahogany drawer face + gilt rococo handle
        c.fill_rect(px0 + 2, 32, px1 - 2, 35, p.c("wood", 2))
        c.hline(px0 + 2, px1 - 2, 32, p.c("wood", 3))
        mid = (px0 + px1) // 2
        c.px(mid - 1, 34, p.c("brass", 3))
        c.px(mid, 34, p.c("brass", 5))
        c.px(mid + 1, 34, p.c("brass", 2))

    # Four graceful S-curved cabriole vanity legs at x=6..7, 13..14, 33..34, 40..41 (y=38..43)
    vanity_legs = [(6, -1), (13, 0), (34, 0), (41, 1)]
    for lx, bend in vanity_legs:
        for ly in range(38, 44):
            sx = lx + (bend if ly in (40, 41) else 0)
            c.px(sx, ly, p.c("wood", 0))
            c.px(sx + 1, ly, p.c("wood", 3 if ly < 42 else 2))
            if ly == 43:
                c.px(sx + 1, ly, p.c("brass", 3))  # gilt brass Sabot foot!

    # 3. Unmistakable 3/4 Serpentine Mahogany Vanity Tabletop (x=4..43, y=22..31)
    c.wood_top_planks(5, 23, 42, 29, ramp="wood", base_idx=4, seam_rows=(26,), seed=402)
    # Soft dark mahogany contour + serpentine recessed center front curve
    c.hline(6, 41, 22, p.c("wood", 1))
    c.vline(4, 23, 30, p.c("wood", 0))
    c.vline(43, 23, 30, p.c("wood", 0))
    for x in range(5, 43):
        is_kneehole = 16 <= x <= 31
        lip_y = 29 if is_kneehole else 30
        c.px(x, lip_y, p.c("cedar", 4))
        c.px(x, lip_y + 1, p.c("brass", 3 if x % 3 != 0 else 4))
        c.px(x, lip_y + 2, p.c("wood", 0))
        if is_kneehole:
            c.px(x, 32, p.c("ink", 0))

    # Scalloped ivory lace vanity runner in center of 3/4 tabletop (x=16..31, y=24..28)
    c.fill_rect(17, 24, 30, 27, p.c("cream", 5))
    c.hline(17, 30, 24, p.c("white", 6))
    for x in range(16, 32):
        if (x % 2) == 0:
            c.px(x, 28, p.c("cream", 4))
        else:
            c.px(x, 27, p.c("cream", 3))

    # 4. Carved Mahogany Mirror Uprights & Gilt Arched Rococo Mirror (x=9..38, y=2..23)
    # Side carved wood stanchions holding the mirror above tabletop (x=9..11 & x=36..38, y=14..23)
    for sx in (9, 36):
        c.fill_rect(sx, 15, sx + 2, 23, p.c("wood", 2))
        c.vline(sx, 15, 23, p.c("wood", 0))
        c.vline(sx + 1, 15, 22, p.c("wood", 4))
        c.vline(sx + 2, 15, 23, p.c("darkwood", 0))
        c.px(sx + 1, 14, p.c("brass", 4))  # turned brass finial

    # Arched gilded rococo outer silhouette & beveled inner molding (cx=23.5, cy=13.5)
    for y in range(3, 24):
        for x in range(11, 37):
            dx = (x - 23.5) / 11.8
            dy = (y - 13.5) / 9.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.06:
                if r2 >= 0.86:
                    # Outer gilded rococo frame contour (yellow[0]/orange[1] instead of black!)
                    shade = 0 if (x > 25 or y > 18) else 2
                    c.px(x, y, p.c("brass", shade))
                elif r2 >= 0.64:
                    # Sculpted gilt frame ring with top-left specular gleam
                    lit = (x - 23.5) * -0.6 + (y - 13.5) * -0.8
                    idx = 5 if lit > 3.2 else (4 if lit > 0.2 else (3 if lit > -3.0 else 2))
                    if (x + y) % 5 == 0 and idx < 5:
                        idx += 1
                    c.px(x, y, p.c("brass", idx))
                else:
                    # Deep nocturnal beveled mirror glass (glass/navy/slate)
                    g_idx = 2 if (x + y) < 35 else (1 if (x + y) < 40 else 0)
                    ramp = "glass" if (x - y) > 6 else ("slate" if y < 10 else "navy")
                    c.px(x, y, p.c(ramp, g_idx))

    # Ornate Rococo Cresting Crown & Cursed Blood-Ruby Cabochon at Apex (x=19..28, y=1..5)
    c.hline(20, 27, 3, p.c("brass", 4))
    c.hline(21, 26, 2, p.c("brass", 5))
    c.px(23, 1, p.c("brass", 5))
    c.px(24, 1, p.c("brass", 4))
    c.px(19, 4, p.c("brass", 4))
    c.px(28, 4, p.c("brass", 3))
    c.px(18, 5, p.c("brass", 3))
    c.px(29, 5, p.c("brass", 2))
    # Glowing crimson cabochon gem set in crown
    c.px(23, 3, p.c("red", 4))
    c.px(24, 3, p.c("maple", 2))
    c.px(23, 4, p.c("maple", 1))
    c.px(24, 4, p.c("red", 2))

    # 5. Eerie Violet / Pale Spectral Silhouette Reflection Inside the Mirror (x=18..25, y=9..20)
    # Ghostly misty aura (purple/slate) + pale hollow-eyed visage looking back
    c.fill_oval(21.5, 17.5, 3.3, 3.0, p.c("purple", 2))
    c.fill_oval(21.5, 18.0, 2.4, 2.2, p.c("slate", 3))
    # Spectral head (x=20..23, y=10..14)
    c.fill_rect(20, 10, 23, 14, p.c("coolwhite", 2))
    c.hline(20, 22, 10, p.c("coolwhite", 4))
    c.vline(19, 11, 15, p.c("purple", 3))
    c.vline(24, 11, 15, p.c("purple", 2))
    # Eerie dark eye hollows with faint violet/pale glint
    c.px(20, 12, p.c("ink", 0))
    c.px(22, 12, p.c("ink", 0))
    c.px(21, 13, p.c("coolwhite", 3))
    c.px(21, 14, p.c("purple", 4))

    # 6. Sharp Spiderweb Glass Crack Radiating from Impact Point (26, 12)
    impact_x, impact_y = 26, 12
    crack_rays = [
        (16, 8),
        (21, 6),
        (30, 8),
        (31, 15),
        (27, 19),
        (18, 19),
        (15, 14),
    ]
    for tx, ty in crack_rays:
        c.line(impact_x, impact_y, tx, ty, p.c("glass", 5))
    # Bright specular highlights near impact core + spiderweb concentric arcs
    c.px(impact_x, impact_y, p.c("white", 6))
    c.px(impact_x - 1, impact_y, p.c("coolwhite", 5))
    c.px(impact_x, impact_y + 1, p.c("coolwhite", 5))
    c.px(impact_x + 1, impact_y + 1, p.c("navy", 0))
    web_links = [
        (23, 9, 28, 10),
        (28, 10, 29, 14),
        (29, 14, 26, 16),
        (26, 16, 22, 15),
        (22, 15, 20, 11),
    ]
    for wx0, wy0, wx1, wy1 in web_links:
        c.line(wx0, wy0, wx1, wy1, p.c("glass", 4))

    # 7. Tabletop Props on the 3/4 Mahogany Surface
    # Prop A (Left, x=6..13, y=20..28): Open Crimson-Lined Hinged Jewelry Box
    c.hline(7, 14, 28, p.c("wood", 1))
    # Open angled lid (y=20..23) showing plush crimson inner velvet
    c.fill_rect(6, 20, 13, 23, p.c("wood", 1))
    c.fill_rect(7, 21, 12, 22, p.c("red", 2))
    c.hline(6, 13, 20, p.c("wood", 4))
    # Lower casket body & plush crimson tray (y=24..27)
    c.fill_rect(6, 24, 13, 27, p.c("wood", 2))
    c.fill_rect(7, 24, 12, 25, p.c("maple", 3))
    c.px(8, 24, p.c("red", 4))
    # Dangling pearl & gold necklace spilling over box lip!
    c.px(9, 24, p.c("white", 6))
    c.px(10, 25, p.c("white", 5))
    c.px(11, 26, p.c("white", 6))
    c.px(9, 26, p.c("brass", 5))
    c.px(6, 24, p.c("brass", 4))
    c.px(13, 24, p.c("brass", 3))

    # Prop B (Center-left on lace runner, x=18..23, y=25..27): Ornate Silver Hairbrush
    c.fill_rect(18, 25, 21, 26, p.c("coolwhite", 4))
    c.px(19, 25, p.c("white", 6))
    c.px(22, 26, p.c("steel", 4))
    c.px(23, 27, p.c("steel", 3))

    # Prop C (Right-center, x=32..36, y=22..28): Faceted Amethyst Perfume Atomizer
    c.hline(33, 37, 28, p.c("wood", 1))
    c.fill_rect(32, 24, 35, 27, p.c("purple", 4))
    c.vline(32, 24, 27, p.c("pink", 4))
    c.vline(35, 24, 27, p.c("purple", 2))
    c.px(33, 25, p.c("white", 6))
    c.px(33, 23, p.c("brass", 5))
    c.px(34, 23, p.c("brass", 3))
    # Squeeze bulb & tassel cord to the right
    c.px(35, 23, p.c("brass", 4))
    c.px(36, 24, p.c("red", 3))
    c.px(36, 25, p.c("maple", 2))

    # Prop D (Far Right, x=38..41, y=19..27): Melting Tallow Candle in Brass Saucer
    c.hline(38, 41, 27, p.c("brass", 3))
    c.px(39, 27, p.c("brass", 5))
    c.px(41, 27, p.c("brass", 1))
    c.candle_with_flame(39, 26, wax_h=5, drip_side=1)

    # 8. Tucked Foreground Tufted Crimson-Velvet Vanity Stool (x=17..30, y=34..45)
    # Unmistakable 3/4 cushioned velvet seat top (y=34..38)
    c.fill_rect(18, 34, 29, 38, p.c("maple", 3))
    c.hline(18, 29, 34, p.c("red", 4))
    c.vline(17, 35, 38, p.c("maple", 1))
    c.vline(30, 35, 38, p.c("maple", 0))
    # Diamond button-tufting dimples + lush velvet highlights on 3/4 seat
    for tx in (20, 24, 27):
        c.px(tx, 36, p.c("maple", 0))
        c.px(tx - 1, 35, p.c("red", 4))
        c.px(tx, 37, p.c("red", 2))
    # Gilded braided stool apron (y=39)
    c.hline(17, 30, 39, p.c("brass", 3))
    for gx in range(18, 30, 2):
        c.px(gx, 39, p.c("brass", 5))
    c.hline(18, 29, 40, p.c("wood", 1))
    # Four carved mahogany stool legs (front legs x=18..19 & 28..29, rear legs x=21 & 26)
    for slx in (18, 28):
        c.vline(slx, 40, 45, p.c("wood", 0))
        c.vline(slx + 1, 40, 45, p.c("wood", 3))
    c.vline(21, 41, 44, p.c("darkwood", 1))
    c.vline(26, 41, 44, p.c("darkwood", 1))

    return c


# ---------------------------------------------------------------------------
# Sprite 3: gm-w12-in-long-banquet-table.png (6x3 = 96x48 px)
# 대식당 만찬 긴 식탁
# ---------------------------------------------------------------------------


def build_long_banquet_table(pal: PaletteBank) -> PixelCanvas:
    """
    96x48 grand aristocratic 6-tile Gothic dining hall feast table:
      - 8 high-backed crimson-velvet chairs (4 north chairs + 2 inward-facing end
        lord/lady chairs + 4 foreground tucked chairs with visible 3/4 velvet seats!).
      - Rich 17px-deep (y=13..29 = 35.4% height) dark walnut 3/4 tabletop draped with
        a crimson-and-gold brocade runner & fringed end drops.
      - 2 tall three-branch silver candelabra with 6 glowing flames, central silver
        cloche roast platter, glazed roasts, crystal wine decanter, 8 white porcelain
        plates & stemmed ruby crystal wine goblets.
    """
    c = PixelCanvas(96, 48, pal)
    p = pal

    # 1. Continuous grounded banquet shadow across chairs & table trestles (y=43..46)
    c.ground_shadow(4, 91, 44, depth=2)
    c.fill_rect(13, 35, 82, 43, p.c("ink", 0))

    # 2. Four North High-Backed Crimson-Velvet Dining Chairs (y=2..13)
    north_chair_xs = [16, 33, 53, 70]
    for cx in north_chair_xs:
        # Carved dark-walnut Gothic stiles & crest rail (width = 10px: cx..cx+9)
        c.fill_rect(cx, 4, cx + 9, 13, p.c("wood", 1))
        c.vline(cx, 3, 13, p.c("wood", 0))
        c.vline(cx + 9, 3, 13, p.c("darkwood", 0))
        c.hline(cx + 1, cx + 8, 3, p.c("wood", 4))
        c.hline(cx + 2, cx + 7, 2, p.c("wood", 3))
        # Twin brass Gothic spire finials on chair posts
        c.px(cx, 2, p.c("brass", 5))
        c.px(cx + 9, 2, p.c("brass", 4))
        # Plush diamond-tufted crimson velvet backrest
        c.fill_rect(cx + 2, 5, cx + 7, 12, p.c("maple", 3))
        c.vline(cx + 2, 5, 11, p.c("red", 3))
        c.hline(cx + 2, cx + 6, 5, p.c("red", 4))
        c.px(cx + 4, 7, p.c("maple", 0))
        c.px(cx + 6, 9, p.c("maple", 0))
        c.px(cx + 3, 9, p.c("red", 3))

    # 3. Two Aristocratic End Chairs (West Head x=2..10 & East Foot x=85..93, y=10..41)
    # Left Lord's Armchair facing East
    c.ground_shadow(2, 11, 41, depth=2)
    c.fill_rect(2, 11, 5, 31, p.c("wood", 2))
    c.vline(2, 10, 40, p.c("wood", 0))
    c.vline(3, 11, 30, p.c("wood", 4))
    c.px(3, 9, p.c("brass", 5))
    c.vline(4, 13, 26, p.c("red", 3))
    c.vline(5, 13, 26, p.c("maple", 2))
    # Clear 3/4 horizontal crimson velvet seat of West chair (x=4..11, y=25..29)
    c.fill_rect(4, 25, 11, 28, p.c("maple", 3))
    c.hline(4, 10, 25, p.c("red", 4))
    c.hline(4, 11, 29, p.c("brass", 3))
    c.hline(3, 10, 30, p.c("wood", 1))
    # Curved walnut armrest & turned legs
    c.hline(4, 9, 21, p.c("wood", 4))
    c.vline(9, 21, 25, p.c("wood", 2))
    c.fill_rect(3, 31, 4, 40, p.c("wood", 1))
    c.fill_rect(8, 31, 9, 40, p.c("wood", 2))

    # Right Lady's Armchair facing West (x=85..93)
    c.ground_shadow(84, 93, 41, depth=2)
    c.fill_rect(90, 11, 93, 31, p.c("wood", 2))
    c.vline(93, 10, 40, p.c("darkwood", 0))
    c.vline(92, 11, 30, p.c("wood", 3))
    c.px(92, 9, p.c("brass", 4))
    c.vline(91, 13, 26, p.c("maple", 2))
    c.vline(90, 13, 26, p.c("red", 3))
    # Clear 3/4 horizontal crimson velvet seat of East chair (x=84..91, y=25..29)
    c.fill_rect(84, 25, 91, 28, p.c("maple", 3))
    c.hline(85, 91, 25, p.c("red", 3))
    c.hline(84, 91, 29, p.c("brass", 3))
    c.hline(85, 92, 30, p.c("wood", 1))
    c.hline(86, 91, 21, p.c("wood", 3))
    c.vline(86, 21, 25, p.c("wood", 2))
    c.fill_rect(86, 31, 87, 40, p.c("wood", 2))
    c.fill_rect(91, 31, 92, 40, p.c("wood", 1))

    # 4. Grand 6-Tile Dark Walnut 3/4 Tabletop (x=10..85, y=13..29) + Carved Apron & Legs
    c.wood_top_planks(
        11, 14, 84, 28, ramp="wood", base_idx=3, seam_rows=(17, 25), seed=403
    )
    c.hline(11, 84, 13, p.c("wood", 1))
    c.hline(11, 84, 14, p.c("cedar", 4))
    c.vline(10, 14, 30, p.c("wood", 0))
    c.vline(85, 14, 30, p.c("darkwood", 0))
    # Molded walnut front edge & gilded apron (y=29..33)
    c.hline(11, 84, 29, p.c("cedar", 3))
    c.hline(11, 84, 30, p.c("wood", 1))
    c.fill_rect(12, 31, 83, 33, p.c("darkwood", 2))
    c.hline(12, 83, 32, p.c("brass", 3))
    c.hline(12, 83, 34, p.c("darkwood", 0))

    # Heavy turned walnut baluster legs & stretcher bar visible between front chairs
    for tlx in (12, 46, 80):
        c.fill_rect(tlx, 34, tlx + 3, 43, p.c("wood", 1))
        c.vline(tlx + 1, 34, 42, p.c("wood", 3))
        c.px(tlx + 1, 37, p.c("cedar", 3))
        c.px(tlx + 2, 37, p.c("wood", 2))
    c.hline(15, 80, 40, p.c("darkwood", 2))
    c.hline(15, 80, 41, p.c("darkwood", 0))

    # 5. Crimson-and-Gold Brocade Table Runner (x=10..85, y=19..23 + Hanging End Drops!)
    c.hline(10, 85, 19, p.c("brass", 4))
    c.fill_rect(10, 20, 85, 22, p.c("maple", 2))
    c.hline(10, 85, 23, p.c("brass", 3))
    for rx in range(12, 84, 4):
        c.px(rx, 20, p.c("red", 3))
        c.px(rx + 1, 21, p.c("brass", 4))
        c.px(rx + 2, 22, p.c("maple", 3))
        c.px(rx, 19, p.c("brass", 5))
    # Hanging brocade runner drops with golden fringe tassels at West (x=10..12) & East (x=83..85)
    for dx0 in (10, 83):
        c.fill_rect(dx0, 24, dx0 + 2, 33, p.c("maple", 2))
        c.vline(dx0 + 1, 24, 32, p.c("red", 3))
        c.hline(dx0, dx0 + 2, 33, p.c("brass", 4))
        c.px(dx0, 34, p.c("brass", 5))
        c.px(dx0 + 2, 34, p.c("brass", 3))

    # 6. Eight White Porcelain Dinner Plates, Silverware & Stemmed Ruby Wine Goblets
    # North 4 place settings (y=15..17) + South 4 place settings (y=25..27)
    for px_c in north_chair_xs:
        mid = px_c + 4
        # 3/4 oval porcelain plate (mid-2 .. mid+2, y=15..17)
        c.hline(mid - 1, mid + 1, 15, p.c("white", 6))
        c.hline(mid - 2, mid + 2, 16, p.c("white", 5))
        c.hline(mid - 1, mid + 1, 17, p.c("coolwhite", 2))
        c.px(mid, 16, p.c("coolwhite", 3))
        # Silver fork & knife flanking plate
        c.vline(mid - 4, 15, 17, p.c("steel", 4))
        c.vline(mid + 4, 15, 17, p.c("steel", 5))
        # Ruby crystal wine goblet at top-right of plate (mid+6, y=14..17)
        gx = mid + 5
        c.px(gx, 14, p.c("red", 4))
        c.px(gx + 1, 14, p.c("maple", 2))
        c.px(gx, 15, p.c("maple", 3))
        c.px(gx + 1, 15, p.c("glass", 5))
        c.px(gx, 16, p.c("glass", 4))
        c.px(gx, 17, p.c("coolwhite", 4))

    for px_c in north_chair_xs:
        mid = px_c + 4
        # South 3/4 oval porcelain plate (y=25..27)
        c.hline(mid - 1, mid + 1, 25, p.c("white", 6))
        c.hline(mid - 2, mid + 2, 26, p.c("white", 5))
        c.hline(mid - 1, mid + 1, 27, p.c("coolwhite", 2))
        c.px(mid, 26, p.c("coolwhite", 3))
        c.vline(mid - 4, 25, 27, p.c("steel", 5))
        # Ruby crystal goblet at (mid-6, y=23..26)
        gx = mid - 5
        c.px(gx, 23, p.c("white", 6))
        c.px(gx + 1, 23, p.c("red", 3))
        c.px(gx, 24, p.c("red", 2))
        c.px(gx + 1, 24, p.c("maple", 1))
        c.px(gx, 25, p.c("glass", 5))
        c.px(gx, 26, p.c("coolwhite", 4))

    # Head & Foot Porcelain Plates (West x=13..16 & East x=79..82, y=20..22)
    for hx in (13, 79):
        c.fill_rect(hx, 20, hx + 3, 22, p.c("white", 5))
        c.hline(hx + 1, hx + 2, 20, p.c("white", 6))
        c.px(hx + 1, 21, p.c("coolwhite", 3))

    # 7. Central Silver Cloche Roast Platter, Secondary Roast & Crystal Decanter
    # Grand domed silver cloche centerpiece (x=42..53, y=16..23)
    c.hline(41, 54, 23, p.c("maple", 0))  # runner shadow
    c.hline(41, 54, 22, p.c("coolwhite", 4))
    c.hline(42, 53, 21, p.c("steel", 3))
    c.fill_oval(47.5, 19.5, 5.2, 3.0, p.c("steel", 4))
    c.fill_oval(46.5, 18.8, 3.5, 2.0, p.c("coolwhite", 4))
    c.px(45, 18, p.c("white", 6))
    c.px(46, 18, p.c("white", 6))
    c.px(47, 15, p.c("brass", 5))
    c.px(48, 15, p.c("brass", 3))
    # Crystal ruby wine decanter left of cloche (x=37..39, y=17..22)
    c.px(38, 17, p.c("glass", 6))
    c.px(38, 18, p.c("glass", 4))
    c.fill_rect(37, 19, 39, 22, p.c("maple", 2))
    c.px(37, 20, p.c("red", 4))
    c.px(37, 19, p.c("white", 6))
    # Golden glazed roast platter right of cloche (x=55..60, y=19..22)
    c.hline(55, 60, 22, p.c("coolwhite", 4))
    c.fill_rect(56, 19, 59, 21, p.c("orange", 3))
    c.px(57, 19, p.c("orange", 5))
    c.px(56, 21, p.c("foliage", 4))
    c.px(59, 21, p.c("foliage", 3))

    # 8. Two Tall Three-Branch Silver Candelabra (x=27..33 & x=62..68, y=5..22)
    for cbx in (30, 65):
        # Stepped silver base on runner (y=20..22)
        c.hline(cbx - 2, cbx + 2, 22, p.c("maple", 0))
        c.hline(cbx - 2, cbx + 2, 21, p.c("steel", 4))
        c.px(cbx - 1, 21, p.c("coolwhite", 5))
        c.hline(cbx - 1, cbx + 1, 20, p.c("coolwhite", 3))
        # Central silver stem & scrolled S-arms
        c.vline(cbx, 12, 20, p.c("coolwhite", 4))
        c.vline(cbx + 1, 14, 19, p.c("steel", 2))
        c.hline(cbx - 3, cbx + 3, 14, p.c("coolwhite", 4))
        c.px(cbx - 3, 13, p.c("coolwhite", 5))
        c.px(cbx + 3, 13, p.c("steel", 4))
        c.px(cbx, 12, p.c("coolwhite", 5))
        # 3 white taper candles + warm golden flames!
        c.candle_with_flame(cbx - 3, 12, wax_h=4, drip_side=1)
        c.candle_with_flame(cbx, 11, wax_h=4, drip_side=-1)
        c.candle_with_flame(cbx + 3, 12, wax_h=4, drip_side=1)

    # 9. Four Foreground Tucked High-Backed Chairs (y=28..45) with Visible 3/4 Velvet Seats!
    for cx in north_chair_xs:
        # Visible 3/4 crimson velvet cushion peeking just in front of chair back (y=28..30)
        c.fill_rect(cx + 1, 28, cx + 8, 29, p.c("red", 3))
        c.hline(cx + 1, cx + 8, 28, p.c("red", 4))
        # Carved dark-walnut chair crest & outer stiles (y=29..45)
        c.fill_rect(cx, 30, cx + 9, 40, p.c("wood", 1))
        c.vline(cx, 29, 45, p.c("wood", 0))
        c.vline(cx + 1, 30, 44, p.c("wood", 3))
        c.vline(cx + 8, 30, 44, p.c("wood", 2))
        c.vline(cx + 9, 29, 45, p.c("darkwood", 0))
        c.hline(cx + 1, cx + 8, 29, p.c("cedar", 4))
        # Brass post finials
        c.px(cx, 28, p.c("brass", 5))
        c.px(cx + 9, 28, p.c("brass", 4))
        # Crimson velvet rear upholstery panel on chair back (x=cx+2..cx+7, y=31..38)
        c.fill_rect(cx + 2, 31, cx + 7, 38, p.c("maple", 2))
        c.hline(cx + 2, cx + 7, 31, p.c("maple", 1))
        c.vline(cx + 2, 32, 37, p.c("red", 2))
        c.px(cx + 4, 34, p.c("brass", 3))
        c.px(cx + 5, 34, p.c("maple", 0))
        c.hline(cx + 1, cx + 8, 39, p.c("brass", 3))
        c.hline(cx + 1, cx + 8, 40, p.c("wood", 0))
        # Clear open space between foreground chair legs (y=41..45)
        c.fill_rect(cx + 2, 41, cx + 7, 43, p.c("ink", 0))
        c.vline(cx + 2, 41, 43, p.c("darkwood", 1))  # tucked front leg peek!
        c.vline(cx + 7, 41, 43, p.c("darkwood", 1))

    return c


# ---------------------------------------------------------------------------
# Sprite 4: gm-w12-in-grandfather-clock.png (2x3 = 32x48 px)
# 마호가니 대형 황동 괘종시계
# ---------------------------------------------------------------------------


def build_grandfather_clock(pal: PaletteBank) -> PixelCanvas:
    """
    32x48 stately Victorian mahogany longcase grandfather clock:
      - Unmistakable 3/4 swan-neck pediment hood top (y=1..9) with visible receding
        horizontal mahogany roof boards, twin S-scroll volutes with gilt rosettes,
        central turned brass spire finial & side corner finials.
      - Fluted hood colonnettes with brass capitals framing an arched brass & ivory
        moon-phase dial (starry midnight sky + golden moon, Roman hour ticks & kuro hands).
      - Glazed arched waist door (glass/kuro + crisp diagonal glass reflection) clearly
        revealing twin suspended cylindrical brass weights & polished swinging pendulum bob.
      - Stepped 3/4 mahogany plinth base with burl panel, bracket feet & grounded shadow.
    """
    c = PixelCanvas(32, 48, pal)
    p = pal

    # 1. Grounded contact shadow beneath mahogany bracket feet (y=45..47)
    c.ground_shadow(5, 26, 46, depth=2)
    c.hline(8, 23, 45, p.c("ink", 0))

    # 2. Stepped Paneled Mahogany Plinth Base (x=5..26, y=36..45)
    # Visible 3/4 horizontal stepped plinth top ledge (y=36..37)
    c.hline(6, 25, 36, p.c("cedar", 4))
    c.hline(5, 26, 37, p.c("wood", 4))
    c.px(5, 37, p.c("wood", 1))
    c.px(26, 37, p.c("darkwood", 0))
    # Main plinth body (x=5..26, y=38..43)
    c.fill_rect(5, 38, 26, 43, p.c("wood", 1))
    c.vline(5, 38, 45, p.c("wood", 0))
    c.vline(6, 38, 44, p.c("wood", 3))
    c.vline(25, 38, 44, p.c("darkwood", 2))
    c.vline(26, 38, 45, p.c("darkwood", 0))
    # Recessed mitered molding & rich burl-mahogany raised panel (x=8..23, y=39..42)
    c.fill_rect(8, 39, 23, 42, p.c("darkwood", 1))
    c.fill_rect(9, 39, 22, 41, p.c("wood", 3))
    c.hline(9, 21, 39, p.c("cedar", 3))
    for bx in range(10, 22, 3):
        c.px(bx, 40, p.c("maple", 1))
        c.px(bx + 1, 40, p.c("wood", 4))
    c.hline(8, 23, 42, p.c("darkwood", 0))
    c.hline(6, 25, 43, p.c("wood", 2))
    # Carved Ogee Bracket Feet at left (x=5..9) & right (x=22..26) with shaped apron
    c.fill_rect(5, 44, 9, 45, p.c("wood", 1))
    c.px(6, 44, p.c("wood", 3))
    c.px(9, 45, p.c("wood", 0))
    c.fill_rect(22, 44, 26, 45, p.c("darkwood", 1))
    c.px(23, 44, p.c("wood", 2))
    c.px(22, 45, p.c("darkwood", 0))
    c.hline(10, 21, 44, p.c("wood", 0))

    # 3. Narrow Molded Throat & Glazed Waist Case (x=7..24, y=20..35)
    # Molded cove throat under clock hood (y=20..21)
    c.hline(6, 25, 20, p.c("darkwood", 0))
    c.hline(7, 24, 21, p.c("wood", 2))
    # Outer mahogany waist stiles (x=7..10 and x=21..24, y=22..35)
    c.fill_rect(7, 22, 24, 35, p.c("wood", 1))
    c.vline(7, 21, 35, p.c("wood", 0))
    c.vline(8, 22, 35, p.c("wood", 4))
    c.vline(9, 22, 35, p.c("wood", 3))
    c.vline(22, 22, 35, p.c("wood", 2))
    c.vline(23, 22, 35, p.c("darkwood", 2))
    c.vline(24, 21, 35, p.c("darkwood", 0))
    # Tiny brass waist-door keyhole escutcheon at right stile (x=21, y=28..29)
    c.px(21, 28, p.c("brass", 5))
    c.px(21, 29, p.c("brass", 3))

    # 4. Glazed Arched Lower Waist Door (x=10..21, y=22..35) Showing Weights & Pendulum
    c.fill_rect(10, 22, 21, 35, p.c("wood", 0))
    c.fill_rect(11, 23, 20, 34, p.c("kuro", 0))
    # Subtle arched top corners of glass window
    c.px(11, 23, p.c("wood", 1))
    c.px(20, 23, p.c("wood", 1))
    # Deep blue-tinted interior glass shadow on upper/right sides
    c.fill_rect(12, 23, 19, 25, p.c("glass", 0))
    c.vline(20, 24, 34, p.c("navy", 0))

    # Steel suspension cables + Twin Cylindrical Brass Weights (crisp separation from bob!)
    # Left weight (x=11..12, y=24..28)
    c.vline(12, 23, 24, p.c("steel", 3))
    for wy in range(24, 29):
        c.px(11, wy, p.c("brass", 4 if wy < 27 else 3))
        c.px(12, wy, p.c("brass", 2 if wy < 27 else 1))
    c.px(11, 24, p.c("brass", 5))
    # Right weight (x=19..20, y=25..29)
    c.vline(19, 23, 25, p.c("steel", 3))
    for wy in range(25, 30):
        c.px(19, wy, p.c("brass", 4 if wy < 28 else 3))
        c.px(20, wy, p.c("brass", 2 if wy < 28 else 1))
    c.px(19, 25, p.c("brass", 5))

    # Central Brass Pendulum Rod & Gleaming Polished Circular Bob (x=14..17, y=23..34)
    c.vline(15, 23, 29, p.c("brass", 4))
    c.vline(16, 23, 29, p.c("brass", 2))
    # Circular pendulum bob centered at (15.5, 31.8) clearly separated by kuro[0] void!
    for py in range(30, 35):
        for px_i in range(13, 19):
            dx = (px_i - 15.5) / 2.35
            dy = (py - 32.0) / 2.35
            if dx * dx + dy * dy <= 1.0:
                lit = (15.5 - px_i) + (32.0 - py)
                b_idx = 5 if lit > 1.1 else (4 if lit > -0.1 else (3 if lit > -1.2 else 2))
                c.px(px_i, py, p.c("brass", b_idx))
    c.px(14, 31, p.c("white", 6))  # razor-sharp specular glint on polished bob!

    # Crisp diagonal beveled glass reflection streak across waist door (glass[4..6])
    glass_glint = [(12, 31), (13, 30), (14, 29), (17, 26), (18, 25)]
    for gx, gy in glass_glint:
        c.px(gx, gy, p.c("glass", 5))
    c.px(12, 32, p.c("glass", 4))
    c.hline(11, 20, 35, p.c("wood", 2))

    # 5. Clock Hood, Fluted Colonnettes & Moon-Phase Dial (x=5..26, y=7..19)
    c.fill_rect(6, 8, 25, 19, p.c("wood", 1))
    c.vline(5, 8, 19, p.c("wood", 0))
    c.vline(26, 8, 19, p.c("darkwood", 0))
    # Left (x=6..7) & Right (x=24..25) Fluted Mahogany Colonnettes with Brass Capitals/Bases
    for col_x, shade_hi, shade_lo in [(6, 4, 2), (24, 3, 1)]:
        c.px(col_x, 8, p.c("brass", 5))
        c.px(col_x + 1, 8, p.c("brass", 3))
        c.vline(col_x, 9, 17, p.c("wood", shade_hi))
        c.vline(col_x + 1, 9, 17, p.c("wood", shade_lo))
        c.px(col_x, 18, p.c("brass", 4))
        c.px(col_x + 1, 18, p.c("brass", 2))
    c.hline(6, 25, 19, p.c("wood", 3))

    # Recessed Brass Dial Plate & Gilded Spandrels (x=9..22, y=8..18)
    c.fill_rect(9, 8, 22, 18, p.c("brass", 2))
    for sx, sy in [(9, 10), (22, 10), (9, 18), (22, 18)]:
        c.px(sx, sy, p.c("brass", 4))
    # Upper Moon-Phase Hemisphere Arch (x=11..20, y=8..10)
    c.fill_rect(11, 8, 20, 10, p.c("navy", 1))
    c.hline(12, 19, 8, p.c("navy", 2))
    # Golden waxing moon + star specks in midnight arch
    c.px(14, 8, p.c("brass", 5))
    c.px(15, 8, p.c("brass", 4))
    c.px(14, 9, p.c("brass", 5))
    c.px(18, 9, p.c("coolwhite", 5))
    c.px(12, 9, p.c("navy", 4))

    # Circular Enameled Ivory Chapter Ring (x=10..21, y=10..18)
    for dy in range(10, 19):
        for dx in range(10, 22):
            nx = (dx - 15.5) / 5.6
            ny = (dy - 14.0) / 4.4
            if nx * nx + ny * ny <= 1.0:
                tone = 6 if (dx + dy) < 29 else 5
                c.px(dx, dy, p.c("cream", tone))
    # Crisp cardinal & intercardinal hour ticks in kuro[1] + hands at 10:10
    c.px(15, 10, p.c("kuro", 1))
    c.px(16, 10, p.c("kuro", 1))  # XII
    c.px(20, 14, p.c("kuro", 1))  # III
    c.px(15, 18, p.c("kuro", 1))  # VI
    c.px(11, 14, p.c("kuro", 1))  # IX
    c.px(12, 11, p.c("cream", 2))
    c.px(19, 11, p.c("cream", 2))
    c.px(12, 17, p.c("cream", 2))
    c.px(19, 17, p.c("cream", 2))
    # Ornate kuro[0] clock hands + red/brass center arbor pin
    c.line(15, 14, 13, 12, p.c("kuro", 0))  # hour hand (~10)
    c.line(16, 14, 18, 11, p.c("kuro", 0))  # minute hand (~2)
    c.px(15, 14, p.c("brass", 4))
    c.px(16, 14, p.c("red", 2))

    # 6. Clear 3/4 Swan-Neck Pediment Hood Top & Brass Spire Finials (x=5..26, y=1..7)
    # Receding horizontal 3/4 mahogany hood roof plane (x=6..25, y=4..7)
    c.wood_top_planks(6, 4, 25, 7, ramp="wood", base_idx=4, seam_rows=(5,), seed=404)
    c.hline(7, 24, 3, p.c("wood", 1))
    c.px(5, 6, p.c("wood", 0))
    c.px(26, 6, p.c("darkwood", 0))
    c.hline(5, 26, 7, p.c("cedar", 4))

    # Twin carved Swan-Neck S-scroll pediment arches at front of hood (y=2..6)
    # Left swan-neck scroll (x=6..13) rising inward to rosette at (12, 4)
    c.hline(7, 11, 5, p.c("wood", 2))
    c.hline(8, 12, 3, p.c("cedar", 4))
    c.hline(9, 12, 2, p.c("wood", 1))
    c.px(12, 4, p.c("brass", 5))
    c.px(11, 4, p.c("brass", 3))
    # Right swan-neck scroll (x=18..25) rising inward to rosette at (19, 4)
    c.hline(20, 24, 5, p.c("wood", 2))
    c.hline(19, 23, 3, p.c("wood", 3))
    c.hline(19, 22, 2, p.c("darkwood", 0))
    c.px(19, 4, p.c("brass", 5))
    c.px(20, 4, p.c("brass", 3))

    # Central turned mahogany pedestal & tall brass spire finial (x=14..17, y=0..5)
    c.fill_rect(14, 4, 17, 6, p.c("wood", 2))
    c.px(15, 3, p.c("brass", 4))
    c.px(16, 3, p.c("brass", 2))
    c.px(15, 2, p.c("brass", 5))
    c.px(16, 2, p.c("brass", 3))
    c.px(15, 1, p.c("brass", 5))
    # Side brass corner finials at front hood corners (x=6 & x=25, y=3..5)
    c.px(6, 4, p.c("brass", 5))
    c.px(6, 5, p.c("brass", 3))
    c.px(25, 4, p.c("brass", 4))
    c.px(25, 5, p.c("brass", 2))

    return c


# ---------------------------------------------------------------------------
# Sprite 5: gm-w12-in-canopy-fourposter.png (4x4 = 64x64 px)
# 진홍 벨벳 천개 4주 침대
# ---------------------------------------------------------------------------


def build_canopy_fourposter(pal: PaletteBank) -> PixelCanvas:
    """
    64x64 luxurious 3/4 Gothic master-bedroom four-poster canopy bed:
      - Full 3/4 horizontal brocade tester canopy roof (y=3..16) framed by mitered
        dark-mahogany cornice rails & 4 corner brass finials (rear y=0..3, front y=13..16!)
        plus scalloped gold-fringed crimson velvet valance (y=18..22).
      - Carved Gothic trefoil-arch mahogany headboard (y=22..31) in deep canopy shade.
      - Plump ivory pillows (cream/white) with crimson & gold trim (y=27..34).
      - Crisp 3/4 horizontal mattress top (y=34..50): folded ivory sheet + diamond-quilted
        burgundy/plum velvet coverlet embroidered with golden baroque medallion & border.
      - Tied-back heavy crimson velvet corner drapes with braided gold tiebacks & tassels.
      - 4 turned dark mahogany posts & carved 3-panel Gothic front footboard (y=49..60).
    """
    c = PixelCanvas(64, 64, pal)
    p = pal

    # 1. Grounded Master-Bed Contact Shadow (x=5..58, y=60..62)
    c.ground_shadow(5, 58, 61, depth=2)
    c.fill_rect(9, 59, 54, 60, p.c("ink", 0))

    # 2. Canopy Interior Shadow Box & Carved Gothic Trefoil Headboard (x=10..53, y=20..33)
    c.fill_rect(9, 20, 54, 34, p.c("ink", 0))
    # Rear mahogany posts peeking behind canopy drapes (x=9..11 & x=52..54, y=20..34)
    c.fill_rect(9, 20, 11, 34, p.c("darkwood", 1))
    c.fill_rect(52, 20, 54, 34, p.c("darkwood", 1))

    # Carved Gothic Mahogany Headboard (x=13..50, y=22..33)
    c.fill_rect(13, 23, 50, 33, p.c("wood", 2))
    c.hline(14, 49, 22, p.c("wood", 4))
    c.hline(25, 38, 21, p.c("cedar", 4))
    # Central carved mahogany & gilt Gothic rose crest (x=30..33, y=23..29)
    c.fill_rect(30, 23, 33, 29, p.c("wood", 3))
    c.px(31, 23, p.c("brass", 5))
    c.px(32, 23, p.c("brass", 4))
    c.px(31, 24, p.c("red", 3))
    c.px(32, 24, p.c("brass", 3))
    c.hline(30, 33, 26, p.c("cedar", 3))
    # Four recessed Gothic pointed-arch headboard panels
    hb_panels = [(15, 21), (23, 28), (35, 40), (42, 48)]
    for hx0, hx1 in hb_panels:
        c.fill_rect(hx0, 24, hx1, 29, p.c("wood", 3))
        c.hline(hx0 + 1, hx1 - 1, 24, p.c("cedar", 4))
        c.vline(hx0, 25, 29, p.c("darkwood", 1))
        c.vline(hx1, 25, 29, p.c("darkwood", 1))
        mid = (hx0 + hx1) // 2
        c.px(mid, 25, p.c("brass", 4))

    # Rear Crimson Velvet Headboard Curtains (x=10..15 & x=48..53, y=21..34)
    for rx0 in (10, 48):
        for x in range(rx0, rx0 + 6):
            fold = (x - rx0) % 2
            for y in range(21, 34):
                c.px(x, y, p.c("maple", 3 if fold == 0 else 1))

    # Soft linen under-sheet across pillow zone (x=14..49, y=30..34) so zero dark hole!
    c.fill_rect(14, 30, 49, 34, p.c("cream", 3))
    c.vline(31, 30, 33, p.c("cream", 2))
    c.vline(32, 30, 33, p.c("cream", 4))

    # 3. Plump Ivory & Cream Pillows on 3/4 Mattress Head (y=27..34)
    pillows = [(15, 30), (33, 48)]
    for px0, px1 in pillows:
        # Soft cast shadow on sheet beneath pillow
        c.hline(px0 + 1, px1 - 1, 34, p.c("cream", 1))
        c.fill_rect(px0 + 1, 28, px1 - 1, 33, p.c("cream", 5))
        c.fill_rect(px0 + 2, 28, px1 - 2, 31, p.c("white", 6))
        c.hline(px0 + 2, px1 - 2, 27, p.c("cream", 4))
        c.vline(px0, 29, 32, p.c("cream", 4))
        c.vline(px1, 29, 32, p.c("cream", 3))
        c.hline(px0 + 1, px1 - 1, 33, p.c("cream", 3))
        # Delicate crimson & gold pillowcase piping
        c.hline(px0 + 4, px1 - 4, 30, p.c("red", 3))
        c.px(px0 + 3, 30, p.c("brass", 4))
        c.px(px1 - 3, 30, p.c("brass", 4))

    # 4. Crisp 3/4 Mattress Top: Folded Ivory Sheet + Embroidered Burgundy Quilt (x=10..53, y=34..50)
    # Folded-back ivory linen top sheet (y=34..37)
    c.fill_rect(11, 34, 52, 36, p.c("white", 6))
    c.hline(11, 52, 34, p.c("cream", 4))
    c.hline(11, 52, 36, p.c("cream", 5))
    c.hline(11, 52, 37, p.c("brass", 4))  # gold brocade sheet cuff!

    # Main 3/4 Horizontal Burgundy & Plum Quilted Blanket Surface (x=10..53, y=38..49)
    for y in range(38, 50):
        for x in range(10, 54):
            # Top-left light bias across plump mattress quilt
            lit = (1.0 - (x - 10) / 44.0) * 0.5 + (1.0 - (y - 38) / 12.0) * 0.5
            # Diamond quilt stitching lattice every 6px
            d_seams = ((x + y) % 6 == 0) or ((x - y) % 6 == 0)
            if d_seams:
                col = p.c("purple", 1 if lit < 0.45 else 2)
            else:
                idx = 4 if lit > 0.66 else (3 if lit > 0.36 else 2)
                ramp = "red" if (lit > 0.62 and (x + y) % 3 == 0) else "maple"
                col = p.c(ramp, idx)
            if (x - 10) % 6 == 3 and (y - 38) % 6 == 3:
                col = p.c("brass", 4)  # gold quilt tuft pearls!
            c.px(x, y, col)

    # Woven Gold Baroque Border & Central Fleur-de-Lis Medallion on 3/4 Quilt Top
    c.hline(13, 50, 39, p.c("brass", 4))
    c.hline(13, 50, 47, p.c("brass", 3))
    c.vline(13, 39, 47, p.c("brass", 4))
    c.vline(50, 39, 47, p.c("brass", 3))
    # Central embroidered royal gold crest at (29..34, 42..45)
    c.hline(30, 33, 42, p.c("brass", 5))
    c.hline(29, 34, 43, p.c("brass", 4))
    c.hline(30, 33, 44, p.c("brass", 4))
    c.px(31, 43, p.c("red", 4))
    c.px(32, 43, p.c("red", 3))
    c.px(31, 41, p.c("brass", 5))
    c.px(32, 45, p.c("brass", 3))

    # 5. Carved 3-Panel Gothic Mahogany Front Footboard (x=10..53, y=49..59)
    # 3/4 horizontal beveled mahogany footboard top rail (y=49..51)
    c.hline(10, 53, 49, p.c("wood", 1))
    c.hline(10, 53, 50, p.c("cedar", 4))
    c.hline(10, 53, 51, p.c("wood", 3))
    c.fill_rect(10, 52, 53, 58, p.c("darkwood", 2))
    # Three recessed Gothic carved panels with brass trim across footboard
    fb_panels = [(13, 23), (26, 37), (40, 50)]
    for fx0, fx1 in fb_panels:
        c.fill_rect(fx0, 53, fx1, 57, p.c("wood", 2))
        c.hline(fx0, fx1, 53, p.c("wood", 4))
        c.hline(fx0, fx1, 57, p.c("darkwood", 0))
        c.vline(fx0, 53, 57, p.c("darkwood", 1))
        c.vline(fx1, 53, 57, p.c("darkwood", 0))
        mid = (fx0 + fx1) // 2
        c.hline(mid - 2, mid + 2, 55, p.c("brass", 3))
        c.px(mid, 54, p.c("brass", 4))
    c.hline(10, 53, 58, p.c("wood", 3))
    c.hline(10, 53, 59, p.c("darkwood", 0))

    # 6. Full 3/4 Top Brocade Tester Canopy Roof & Gold-Fringed Valance (x=6..57, y=1..22)
    # Outer mitered mahogany canopy cornice frame around the 3/4 horizontal roof (y=3..17)
    c.fill_rect(7, 3, 56, 17, p.c("wood", 2))
    c.hline(8, 55, 2, p.c("wood", 0))
    c.hline(8, 55, 3, p.c("cedar", 4))
    c.vline(6, 4, 16, p.c("wood", 0))
    c.vline(7, 4, 16, p.c("wood", 4))
    c.vline(56, 4, 16, p.c("wood", 2))
    c.vline(57, 4, 16, p.c("darkwood", 0))
    c.hline(7, 56, 16, p.c("cedar", 4))
    c.hline(7, 56, 17, p.c("wood", 1))

    # Unmistakable 3/4 Horizontal Crimson-and-Gold Brocade Canopy Top Field (x=9..54, y=5..15)
    c.hline(9, 54, 4, p.c("brass", 4))
    c.hline(9, 54, 15, p.c("brass", 3))
    c.vline(9, 4, 15, p.c("brass", 4))
    c.vline(54, 4, 15, p.c("brass", 3))
    for y in range(5, 15):
        for x in range(10, 54):
            lit = (1.0 - (x - 10) / 44.0) * 0.5 + (1.0 - (y - 5) / 10.0) * 0.5
            lattice = ((x + y) % 8 == 0) or ((x - y) % 8 == 0)
            if lattice:
                col = p.c("red", 3 if lit > 0.45 else 2)
            else:
                col = p.c("maple", 3 if lit > 0.55 else 2)
            if (x - 10) % 8 == 4 and (y - 5) % 5 == 2:
                col = p.c("brass", 5 if lit > 0.4 else 4)
            c.px(x, y, col)

    # Rear Corner Brass Spire Finials (y=0..3) at (8, y) and (55, y)
    for rx_f in (8, 55):
        c.px(rx_f, 0, p.c("brass", 5))
        c.px(rx_f, 1, p.c("brass", 4))
        c.px(rx_f + (1 if rx_f < 30 else -1), 1, p.c("brass", 2))
        c.px(rx_f, 2, p.c("wood", 3))

    # Scalloped Gold-Fringed Crimson Velvet Valance Hanging Beneath Front Cornice (x=10..53, y=18..22)
    for x in range(10, 54):
        wave = 1 if ((x - 10) % 8) in (2, 3, 4, 5) else 0
        v_bot = 20 + wave
        for y in range(18, v_bot + 1):
            shade = 3 if y == 18 else (2 if ((x % 4) != 0) else 1)
            c.px(x, y, p.c("red" if y == 18 else "maple", shade))
        # Golden bullion fringe & drops along scalloped lower edge
        c.px(x, v_bot + 1, p.c("brass", 5 if (x % 2 == 0) else 3))
        if (x - 10) % 8 in (3, 4):
            c.px(x, v_bot + 2, p.c("brass", 4))

    # 7. Turned Dark Mahogany Front Posts & Tied-Back Heavy Crimson Velvet Corner Drapes
    # Gathered foreground crimson velvet curtains (left x=9..14, right x=49..54, y=18..50)
    for side, dx0 in [("L", 9), ("R", 49)]:
        for y in range(18, 50):
            # Pinch inward around gold tieback at y=39..41!
            pinch = 2 if 38 <= y <= 41 else (1 if 36 <= y <= 43 else 0)
            x_start = dx0 + (0 if side == "L" else pinch)
            x_end = dx0 + 5 - (pinch if side == "L" else 0)
            for x in range(x_start, x_end + 1):
                pleat = (x - x_start) % 2
                ramp = "red" if pleat == 0 else "maple"
                idx = 3 if pleat == 0 else 2
                if x == x_end and side == "R":
                    idx = 1
                c.px(x, y, p.c(ramp, idx))
        # Heavy braided gold tieback cord & hanging tassel at y=39..44
        tb_x0 = dx0 if side == "L" else dx0 + 2
        c.hline(tb_x0, tb_x0 + 3, 39, p.c("brass", 5))
        c.hline(tb_x0, tb_x0 + 3, 40, p.c("brass", 3))
        tassel_x = tb_x0 + (2 if side == "L" else 1)
        c.vline(tassel_x, 41, 44, p.c("brass", 4))
        c.px(tassel_x, 42, p.c("brass", 5))

    # Four-poster Front Turned Mahogany Columns (Left x=6..9, Right x=54..57, y=15..61)
    for px_post, is_left in [(6, True), (54, False)]:
        # Front canopy corner brass spire finial at y=12..15 (proves 3D front corners!)
        fin_x = px_post + (1 if is_left else 2)
        c.px(fin_x, 12, p.c("brass", 5))
        c.px(fin_x, 13, p.c("brass", 4))
        c.hline(px_post + 1, px_post + 2, 14, p.c("brass", 3))
        for y in range(15, 61):
            # Turned baluster rings at y=24, 35, 48, 59
            is_ring = y in (17, 25, 36, 48, 59)
            c.px(px_post, y, p.c("wood", 0))
            c.px(px_post + 1, y, p.c("cedar" if is_ring else "wood", 4))
            c.px(px_post + 2, y, p.c("wood", 3 if is_ring else 2))
            c.px(px_post + 3, y, p.c("darkwood", 0))
        # Brass ferrule foot tip at y=60..61
        c.hline(px_post + 1, px_post + 2, 60, p.c("brass", 4))
        c.hline(px_post, px_post + 3, 61, p.c("wood", 0))

    return c


# ---------------------------------------------------------------------------
# Sprite 6: gm-w12-in-suit-of-armor-pair.png (3x3 = 48x48 px)
# 중세 판금 갑옷 전시대 한 쌍
# ---------------------------------------------------------------------------


def _draw_gothic_knight(
    c: PixelCanvas,
    cx: int,
    facing_side: int,
) -> None:
    """
    Sculpts one fluted medieval Gothic full-plate knight centered at `cx`
    (`facing_side = -1` for left knight with halberd on outer left,
     `facing_side = +1` for right knight with halberd on outer right).
    Uses crisp non-metallic-metal (NMM) specular contrasts (kuro/steel/coolwhite/white)
    so the armor gleams like polished steel, NEVER flat grey!
    """
    p = c.pal

    # 1. Flowing Crimson Horsehair Plume atop Sallet Crest (y=4..7)
    c.hline(cx - 1, cx + 1, 5, p.c("red", 4))
    c.hline(cx - 2, cx + 2, 6, p.c("red", 3))
    c.px(cx - facing_side * 2, 7, p.c("maple", 2))
    c.px(cx, 4, p.c("red", 5))

    # 2. Gothic Fluted Sallet / Armet Helmet & Bevor (x=cx-3..cx+3, y=7..14)
    c.hline(cx - 2, cx + 2, 7, p.c("steel", 1))
    c.fill_rect(cx - 3, 8, cx + 3, 13, p.c("steel", 3))
    c.vline(cx - 3, 8, 13, p.c("steel", 0))
    c.vline(cx + 3, 8, 13, p.c("kuro", 0))
    # Bright dome highlight on top-left of helm
    c.hline(cx - 2, cx, 8, p.c("coolwhite", 5))
    c.px(cx - 1, 8, p.c("white", 6))
    c.hline(cx - 2, cx + 1, 9, p.c("steel", 5))
    # Narrow menacing kuro[0] visor eye-slit at y=10 + pointed fluted visor ridge y=11..12
    c.hline(cx - 2, cx + 2, 10, p.c("kuro", 0))
    c.hline(cx - 2, cx + 2, 11, p.c("coolwhite", 4))
    c.px(cx, 11, p.c("white", 6))
    c.hline(cx - 2, cx + 2, 12, p.c("steel", 2))
    c.px(cx - 1, 12, p.c("kuro", 1))
    c.px(cx + 1, 12, p.c("kuro", 1))
    # Articulated steel gorget & gilded rivet collar (y=13..14)
    c.hline(cx - 3, cx + 3, 13, p.c("steel", 1))
    c.hline(cx - 3, cx + 3, 14, p.c("brass", 4))
    c.px(cx - 2, 14, p.c("brass", 5))
    c.px(cx + 2, 14, p.c("brass", 2))

    # 3. Layered Pauldrons, Fluted Globose Breastplate & Vambraces (y=15..23)
    # Left & right articulated shoulder pauldrons (cx-6..cx-4 and cx+4..cx+6, y=15..20)
    for side_s in (-1, 1):
        px0 = cx + side_s * 4
        px1 = cx + side_s * 6
        x_lo, x_hi = min(px0, px1), max(px0, px1)
        c.fill_rect(x_lo, 15, x_hi, 20, p.c("steel", 3))
        c.vline(x_lo if side_s < 0 else x_hi, 15, 20, p.c("steel", 0))
        # Specular ridges across overlapping pauldron lames
        c.hline(x_lo + (1 if side_s < 0 else 0), x_hi - (0 if side_s < 0 else 1), 15, p.c("coolwhite", 5 if side_s < 0 else 4))
        c.hline(x_lo, x_hi, 17, p.c("kuro", 1))
        c.hline(x_lo, x_hi, 18, p.c("steel", 5 if side_s < 0 else 4))
        c.hline(x_lo, x_hi, 20, p.c("steel", 1))
        # Steel couter & gauntlet at y=21..23
        c.fill_rect(x_lo, 21, x_hi - (1 if side_s > 0 else 0) + (1 if side_s < 0 else 0), 23, p.c("steel", 2))
        c.px(px0 + side_s, 21, p.c("coolwhite", 4))

    # Fluted Gothic Cuirass / Breastplate (x=cx-3..cx+3, y=15..21)
    c.fill_rect(cx - 3, 15, cx + 3, 20, p.c("steel", 3))
    # Dramatic V-fluted NMM metallic reflections on chest!
    c.vline(cx - 2, 15, 19, p.c("coolwhite", 4))
    c.vline(cx - 1, 15, 18, p.c("coolwhite", 5))
    c.px(cx - 1, 16, p.c("white", 6))
    c.vline(cx, 15, 20, p.c("steel", 5))
    c.vline(cx + 1, 15, 19, p.c("kuro", 2))
    c.vline(cx + 2, 15, 19, p.c("steel", 4))
    c.vline(cx + 3, 15, 20, p.c("kuro", 0))
    # Dark horizon reflection across waist plackart + gilded knightly belt (y=20..22)
    c.hline(cx - 3, cx + 3, 20, p.c("kuro", 1))
    c.hline(cx - 3, cx + 3, 21, p.c("brass", 4))
    c.px(cx, 21, p.c("brass", 5))
    c.px(cx, 22, p.c("red", 3))  # ruby belt buckle!

    # 4. Fluted Steel Tassets Over Crimson Velvet Arming Skirt (y=22..27)
    for side_t in (-1, 1):
        tx0 = cx - 4 if side_t < 0 else cx + 1
        tx1 = cx - 1 if side_t < 0 else cx + 4
        c.fill_rect(tx0, 22, tx1, 25, p.c("steel", 3))
        c.hline(tx0, tx1, 22, p.c("coolwhite", 4 if side_t < 0 else 3))
        c.hline(tx0, tx1, 24, p.c("kuro", 1))
        c.hline(tx0, tx1, 25, p.c("steel", 4))
    # Deep crimson velvet mail/arming skirt peeking at y=26..27
    c.fill_rect(cx - 3, 26, cx + 3, 27, p.c("maple", 2))
    c.px(cx - 2, 26, p.c("red", 3))
    c.px(cx + 2, 26, p.c("maple", 1))
    c.vline(cx, 25, 27, p.c("brass", 3))

    # 5. Articulated Cuisses, Winged Poleyn Knee-Cops, Greaves & Sabatons (y=28..38)
    for leg_x in (cx - 3, cx + 1):
        # Shadow on velvet plinth under sabaton
        c.hline(leg_x - 1, leg_x + 2, 39, p.c("maple", 0))
        for ly in range(28, 38):
            c.px(leg_x, ly, p.c("steel", 1))
            c.px(leg_x + 1, ly, p.c("coolwhite", 5 if ly in (31, 32, 34) else 4))
            c.px(leg_x + 2, ly, p.c("kuro", 1 if ly != 31 else 2))
        # Winged knee-cop highlight at y=31
        c.px(leg_x, 31, p.c("coolwhite", 4))
        c.px(leg_x + 1, 31, p.c("white", 6))
        # Pointed Gothic steel sabaton foot on 3/4 plinth (y=37..38)
        c.hline(leg_x, leg_x + 2, 37, p.c("coolwhite", 4))
        c.hline(leg_x - (1 if leg_x < cx else 0), leg_x + (2 if leg_x < cx else 3), 38, p.c("steel", 2))
        c.px(leg_x + 1, 38, p.c("white", 6))

    # 6. Tall Steel Halberd (도끼창) Held in Outer Gauntlet with Crimson Tassel (y=1..38)
    hx = cx + facing_side * 7
    # Ash/oak polearm shaft from halberd socket down onto velvet plinth (y=12..38)
    for sy in range(12, 39):
        c.px(hx, sy, p.c("wood", 4 if sy % 5 != 0 else 3))
        c.px_if_empty(hx + (1 if facing_side < 0 else -1), sy, p.c("wood", 1))
    c.px(hx, 38, p.c("brass", 4))  # brass butt cap on plinth
    # Gauntlet gripping shaft at y=20..22
    c.hline(min(hx, cx + facing_side * 5), max(hx, cx + facing_side * 5), 21, p.c("steel", 4))
    c.px(hx, 21, p.c("coolwhite", 5))

    # Gilded socket collar & flowing crimson silk shaft tassel (y=11..15)
    c.px(hx, 11, p.c("brass", 5))
    c.px(hx, 12, p.c("brass", 4))
    tassel_dir = -facing_side
    c.px(hx + tassel_dir, 12, p.c("red", 4))
    c.px(hx + tassel_dir, 13, p.c("red", 3))
    c.px(hx + tassel_dir * 2, 13, p.c("maple", 3))
    c.px(hx + tassel_dir, 14, p.c("maple", 2))

    # Tall Gothic Steel Halberd Blade: Top Spike (y=1..5) + Solid Crescent Axe + Rear Beak!
    out = facing_side
    # Steel spike with crisp dark-steel spine so it reads against both light & dark walls!
    for sy in range(1, 11):
        c.px(hx, sy, p.c("steel", 2 if sy >= 5 else 4))
        if sy >= 2:
            c.px(hx - out, sy, p.c("coolwhite", 5) if sy < 6 else p.c("steel", 1))
    c.px(hx, 1, p.c("steel", 2))
    c.px(hx, 2, p.c("coolwhite", 5))
    # Outward-facing solid Gothic crescent battle-axe blade (y=5..10)
    for by in range(5, 11):
        reach = 3 if by in (5, 6, 9, 10) else 2
        for step in range(1, reach + 1):
            bx = hx + out * step
            is_edge = step == reach
            if is_edge:
                c.px(bx, by, p.c("steel", 1) if by == 10 else p.c("coolwhite", 5))
            else:
                c.px(bx, by, p.c("steel", 4 if by < 8 else 3))
        # Crisp outer bevel contour at axe horns
        if by in (5, 10):
            c.px(hx + out * 3, by, p.c("steel", 2))
            c.px(hx + out * 2, by, p.c("coolwhite", 5))
    # Rear armor-piercing fluke beak facing inward (y=7..8)
    c.px(hx - out, 7, p.c("steel", 3))
    c.px(hx - out * 2, 7, p.c("steel", 2))
    c.px(hx - out * 2, 8, p.c("steel", 1))


def build_suit_of_armor_pair(pal: PaletteBank) -> PixelCanvas:
    """
    48x48 twin medieval Gothic fluted plate-armor suits on a shared gallery plinth:
      - Shared 3/4 dark-oak & crimson-velvet gallery plinth (x=3..44, y=36..46) with
        mitered oak rim, plush crimson velvet top carpet, gold corner studs & brass plaque.
      - Central heraldic heater shield on an oak/steel stand (x=19..28, y=13..37)
        quartered in crimson & midnight-navy with a gleaming golden lion/cross crest.
      - Left & Right fluted Gothic knights in bright NMM specular steel, each gripping
        a tall steel halberd (도끼창) with crimson shaft tassel.
    """
    c = PixelCanvas(48, 48, pal)
    p = pal

    # 1. Grounded Gallery Plinth Contact Shadow (x=3..44, y=45..47)
    c.ground_shadow(3, 44, 45, depth=2)

    # 2. Shared 3/4 Dark-Oak & Crimson-Velvet Gallery Plinth (x=3..44, y=36..44)
    # Mitered 3/4 horizontal oak rim + plush crimson-burgundy velvet platform (y=36..40)
    c.hline(4, 43, 36, p.c("wood", 2))
    c.fill_rect(4, 37, 43, 39, p.c("maple", 2))
    c.hline(5, 42, 37, p.c("red", 3))
    for vx in range(6, 42, 3):
        c.px(vx, 38, p.c("maple", 3))
    # Gold corner carpet studs on the 3/4 velvet top
    for sx, sy in [(5, 37), (42, 37), (5, 39), (42, 39)]:
        c.px(sx, sy, p.c("brass", 5))
    c.vline(3, 37, 44, p.c("wood", 0))
    c.vline(44, 37, 44, p.c("darkwood", 0))

    # Molded dark-oak plinth front face (y=40..44) with recessed panels & brass museum plaque
    c.hline(4, 43, 40, p.c("cedar", 4))
    c.fill_rect(4, 41, 43, 43, p.c("darkwood", 2))
    c.hline(3, 44, 44, p.c("darkwood", 0))
    # Left & Right recessed oak panels
    for px0, px1 in [(6, 16), (31, 41)]:
        c.fill_rect(px0, 41, px1, 43, p.c("wood", 2))
        c.hline(px0, px1, 41, p.c("wood", 3))
        c.hline(px0, px1, 43, p.c("darkwood", 0))
    # Centered engraved brass gallery plaque (x=19..28, y=41..43)
    c.fill_rect(19, 41, 28, 43, p.c("brass", 3))
    c.hline(19, 28, 41, p.c("brass", 5))
    c.hline(19, 28, 43, p.c("brass", 1))
    for tx in (21, 23, 25, 26):
        c.px(tx, 42, p.c("brass", 1))

    # 3. Central Heraldic Stand Post & Quartered Gothic Heater Shield (x=19..28, y=13..38)
    # Turned dark-oak & steel display stand post behind/between the knights
    c.vline(23, 28, 38, p.c("wood", 3))
    c.vline(24, 28, 38, p.c("darkwood", 1))
    c.hline(22, 25, 38, p.c("brass", 3))
    c.px(23, 12, p.c("brass", 5))
    c.px(24, 12, p.c("brass", 3))

    # Gothic heater shield silhouette (x=19..28, y=13..28 tapering to point at y=28)
    for y in range(13, 29):
        taper = 0 if y <= 20 else (y - 20 + 1) // 2
        x0 = 19 + taper
        x1 = 28 - taper
        if x0 > x1:
            continue
        for x in range(x0, x1 + 1):
            is_rim = (y == 13) or (x == x0) or (x == x1) or (y >= 27)
            if is_rim:
                lit_rim = (x <= 23 and y <= 21)
                c.px(x, y, p.c("coolwhite", 4) if lit_rim else p.c("steel", 2))
            else:
                # Quartered heraldic field: NW & SE = crimson, NE & SW = midnight-navy
                is_crimson = ((x <= 23) and (y <= 20)) or ((x >= 24) and (y >= 21))
                if is_crimson:
                    c.px(x, y, p.c("red" if x <= 23 else "maple", 2))
                else:
                    c.px(x, y, p.c("navy", 2 if y <= 20 else 1))

    # Gleaming Golden Cross-Fleuré / Heraldic Charge Centered on Shield (x=21..26, y=15..25)
    c.vline(23, 15, 25, p.c("brass", 5))
    c.vline(24, 15, 25, p.c("brass", 3))
    c.hline(21, 26, 19, p.c("brass", 5))
    c.hline(21, 26, 20, p.c("brass", 3))
    c.px(23, 19, p.c("white", 6))
    c.px(23, 15, p.c("brass", 5))
    c.px(21, 19, p.c("brass", 5))

    # 4. Twin Fluted Gothic Knights Flanking the Central Shield (Left cx=12, Right cx=35)
    _draw_gothic_knight(c, cx=12, facing_side=-1)
    _draw_gothic_knight(c, cx=35, facing_side=1)

    return c


# ---------------------------------------------------------------------------
# Self-Verification & Standalone Batch Generator CLI
# ---------------------------------------------------------------------------

SpriteBuilder = Callable[[PaletteBank], PixelCanvas]

SPRITE_BUILDERS: List[Tuple[str, Tuple[int, int], SpriteBuilder]] = [
    ("gm-w12-in-alchemy-autopsy-table.png", (64, 32), build_alchemy_autopsy_table),
    ("gm-w12-in-cursed-mirror-vanity.png", (48, 48), build_cursed_mirror_vanity),
    ("gm-w12-in-long-banquet-table.png", (96, 48), build_long_banquet_table),
    ("gm-w12-in-grandfather-clock.png", (32, 48), build_grandfather_clock),
    ("gm-w12-in-canopy-fourposter.png", (64, 64), build_canopy_fourposter),
    ("gm-w12-in-suit-of-armor-pair.png", (48, 48), build_suit_of_armor_pair),
]


def verify_image_strict(img: Image.Image, pal: PaletteBank, name: str) -> None:
    """Asserts pv == 0, av == 0, and pure_black == 0 in-memory before writing."""
    rgba_img = img.convert("RGBA")
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    raw_bytes = rgba_img.tobytes()
    for i in range(0, len(raw_bytes), 4):
        r, g, b, a = raw_bytes[i], raw_bytes[i + 1], raw_bytes[i + 2], raw_bytes[i + 3]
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
            f"{name} failed strict check: pv={pv}, av={av}, pure_black={pure_black}, opaque={opaque}"
        )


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
    for filename, expected_size, builder_fn in SPRITE_BUILDERS:
        canvas = builder_fn(pal)
        img = canvas.to_image()
        if img.size != expected_size:
            raise AssertionError(
                f"{filename}: size mismatch {img.size} != expected {expected_size}"
            )
        verify_image_strict(img, pal, filename)
        dest = out_dir / filename
        img.save(dest, format="PNG")
        written.append(dest)

        if x4_dir is not None:
            x4_dir.mkdir(parents=True, exist_ok=True)
            img_x4 = img.resize(
                (img.width * 4, img.height * 4), Image.Resampling.NEAREST
            )
            x4_name = f"{Path(filename).stem}-x4.png" if x4_dir.resolve() == out_dir.resolve() else filename
            img_x4.save(x4_dir / x4_name, format="PNG")

        print(f"[G40 OK] {filename:38s} {img.width:2d}x{img.height:2d} -> {dest}")

    return written


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate G40 Gothic Manor Interiors B (6 Gold Standard sprites)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for 1x PNGs (default: _stage_g40)",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE_PATH,
        help="Path to locked gothic-manor.json palette",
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
