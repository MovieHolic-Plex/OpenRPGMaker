#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard F180 — Worker F12 (Sky-Island Indoor Furniture B)
=============================================================================
Generates the 6 assigned `sky-island` Indoor Furniture B Gold Standard 1x
pixel-art sprites anchored to `references/mc-c-campus-aid-counter.png` and
`references/mc-c-campus-carrel.png`, locked 100% to `palettes/sky-island.json`:

  1. si-f18-in-cloud-canopy-bed.png        (3x4 = 48x64px)
  2. si-f18-in-crew-hammock-bunk.png       (3x3 = 48x48px)
  3. si-f18-in-scroll-bookshelf.png        (4x3 = 64x48px)
  4. si-f18-in-alchemist-crystal-bench.png (4x3 = 64x48px)
  5. si-f18-in-guild-reception-desk.png    (5x3 = 80x48px)
  6. si-f18-in-celestial-rug.png           (4x3 = 64x48px)

All sprites enforce:
  - palette_violations == 0 against palettes/sky-island.json
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black (#000000) == 0
  - Zero text glyphs
  - Material-colored soft contours (no harsh rectangular black boxes)
  - Crisp 35-45% visible horizontal 3/4 top surfaces & rich micro-props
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

        # Semantic aliases built strictly from existing sky-island.json RGB entries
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
        self.ramps["ash"] = [
            self.ramps["coolwhite"][0],
            self.ramps["coolwhite"][1],
            self.ramps["white"][2],
            self.ramps["white"][3],
            self.ramps["white"][4],
            self.ramps["white"][5],
            self.ramps["white"][6],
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

    def ramp(self, name: str) -> List[RGBA]:
        return self.ramps[name]


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for subtle organic grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# Pixel Canvas & Reusable Bespoke 3/4 Sky-Island Primitives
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
        """2-step soft slate-indigo floor grounding shadow on empty pixels."""
        outer = self.pal.c("pavement", 1)
        core = self.pal.c("ink", 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                is_rim = x in (x0, x1) or y in (y0, y1)
                self.p_if_clear(x, y, outer if is_rim else core)

    def wood_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        base_idx: int,
        horizontal: bool = True,
        seed: int = 11,
    ) -> None:
        """Subtle directional woodplank grain without harsh stripes."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if horizontal:
                    h = dhash(x // 4, y, seed)
                    plank_seam = ((y - y0) % 4 == 3) and (dhash(x, y, seed + 3) < 90)
                else:
                    h = dhash(x, y // 4, seed)
                    plank_seam = ((x - x0) % 4 == 3) and (dhash(x, y, seed + 3) < 90)
                delta = -1 if (plank_seam or h < 42) else (1 if h > 214 else 0)
                self.rc(x, y, ramp, base_idx + delta)

    def marble_fill(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        base_idx: int = 5,
        seed: int = 29,
    ) -> None:
        """Pearlescent celeste-veined sky-marble surface."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                vein = (x + y * 2 + (dhash(x // 2, y // 2, seed) % 5)) % 13
                h = dhash(x, y, seed + 7)
                if vein == 0 and h < 175:
                    self.rc(x, y, "coolwhite", max(1, base_idx - 2))
                elif vein == 1 and h < 110:
                    self.rc(x, y, "coolwhite", max(2, base_idx - 1))
                elif h > 222:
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


def draw_feather_finial(c: PixelCanvas, cx: int, top_y: int) -> None:
    """Sculpted gilded skybird feather finial crowning a bedpost."""
    # Plume tip curving slightly right with sunlit left vane
    c.rc(cx, top_y, "gold", 7)
    c.rc(cx + 1, top_y, "gold", 5)
    c.rc(cx - 1, top_y + 1, "gold", 6)
    c.rc(cx, top_y + 1, "gold", 7)
    c.rc(cx + 1, top_y + 1, "gold", 4)
    c.rc(cx - 1, top_y + 2, "gold", 5)
    c.rc(cx, top_y + 2, "gold", 6)
    c.rc(cx + 1, top_y + 2, "gold", 3)
    # collared orb base
    c.rc(cx - 1, top_y + 3, "gold", 4)
    c.rc(cx, top_y + 3, "gold", 6)
    c.rc(cx + 1, top_y + 3, "gold", 2)
    c.rc(cx, top_y + 4, "gold", 3)


def draw_book_run(
    c: PixelCanvas,
    x0: int,
    x1: int,
    shelf_y: int,
    max_h: int,
    seed: int,
) -> None:
    """Pack a bookcase bay with varied azure, crimson, teal & vellum tomes showing 3/4 page tops."""
    ramps = ["blue", "red", "navy", "maple", "teal", "cha"]
    x = x0
    idx = 0
    while x <= x1:
        bw = 2 if (dhash(idx, seed, 5) % 3 != 0) else 3
        if x + bw - 1 > x1:
            bw = x1 - x + 1
        bh = max_h - (dhash(idx, seed, 19) % 3)
        ramp = ramps[(idx + seed) % len(ramps)]
        y_top = shelf_y - bh + 1

        # Leave a deliberate 2px leaning/gap pocket once per shelf for naturalism
        if idx == 4 and x + 2 <= x1:
            # Tilted azure tome
            for dy in range(bh - 1):
                yy = shelf_y - dy
                xx = x + (dy // 3)
                if xx <= x1:
                    c.rc(xx, yy, "blue", 4)
                    if xx + 1 <= x1:
                        c.rc(xx + 1, yy, "blue", 2)
            x += 3
            idx += 1
            continue

        # 3/4 visible top white/cream page block (1px recessed top edge)
        for bx in range(x, x + bw):
            c.rc(bx, y_top, "cream", 5 if bx == x else 4)
        # Vertical leather spine with sunlit left & shadow right + gold spine band
        for yy in range(y_top + 1, shelf_y + 1):
            for bx in range(x, x + bw):
                shade = 4 if bx == x else (3 if bx < x + bw - 1 else 1)
                if yy == shelf_y:
                    shade = max(0, shade - 1)
                c.rc(bx, yy, ramp, shade)
            # Gold foil spine bands
            if yy in (y_top + 2, shelf_y - 2):
                c.rc(x, yy, "gold", 6)
                if bw >= 2:
                    c.rc(x + 1, yy, "gold", 4)
        x += bw
        idx += 1


# ---------------------------------------------------------------------------
# 1. si-f18-in-cloud-canopy-bed.png (3x4 tiles = 48x64px)
# ---------------------------------------------------------------------------


def build_cloud_canopy_bed(pal: PaletteBank) -> PixelCanvas:
    """
    Plush Celeste-Silk & Carved White-Ash Four-Poster Bed (48x64px)
    - 3/4 celeste-silk canopy roof (y=5..18) + lower 3/4 mattress plane (y=29..49)
      yielding >42% crisp horizontal top surfaces
    - 4 carved white-ash posts crowned with gilded skybird feather finials
    - Arched winged-cloud headboard & two plump celeste-piped pillows
    - Billowy white cloud-tufted quilt with soft celeste-periwinkle dimples
    - Carved white-ash footboard with golden sun-wing medallion & silk drapes
    """
    c = PixelCanvas(48, 64, pal)

    # 1. Soft 2-step floor contact shadow beneath bed frame & posts
    c.contact_shadow_rect(4, 55, 44, 62)

    # 2. Rear White-Ash Posts (x=6..8, x=39..41) & Rear Canopy Back Curtain
    for px0 in (6, 39):
        for y in range(5, 42):
            c.rc(px0, y, "ash", 5)
            c.rc(px0 + 1, y, "ash", 3)
            c.rc(px0 + 2, y, "ash", 1)

    # Sheer celeste-silk rear backdrop curtain behind headboard (y=16..30)
    for y in range(16, 31):
        for x in range(9, 39):
            pleat = (x - 9) % 4
            shade = 3 if pleat == 0 else (2 if pleat in (1, 2) else 1)
            if y < 19:
                shade = max(0, shade - 1)
            c.rc(x, y, "blue", shade)

    # 3. Carved White-Ash Arched Winged Headboard (x=9..38, y=19..33)
    for x in range(9, 39):
        dx = abs(x - 23.5)
        arch_top = int(20 + (dx * dx) / 46.0)
        # Outer white-ash carved arch rail + gold bead trim
        c.rc(x, arch_top - 1, "ash", 1)
        c.rc(x, arch_top, "ash", 6 if x < 26 else 5)
        c.rc(x, arch_top + 1, "gold", 5 if x < 26 else 4)
        for y in range(arch_top + 2, 33):
            panel_sh = 5 if (x + y) % 7 != 0 else 4
            if x in (9, 38):
                panel_sh = 2
            c.rc(x, y, "ash", panel_sh)

    # Winged cloud & golden sun crest carved into headboard center (x=18..29, y=22..27)
    c.hline(19, 28, 25, pal.c("gold", 5))
    c.hline(20, 27, 24, pal.c("gold", 6))
    c.hline(17, 20, 23, pal.c("ash", 6))
    c.hline(27, 30, 23, pal.c("ash", 6))
    c.fill_rect(22, 23, 25, 26, pal.c("gold", 6))
    c.rc(23, 24, "gold", 7)
    c.rc(24, 24, "blue", 4)

    # 4. Top 3/4 Celeste-Silk Canopy Roof Plane (y=5..17, x=6..41)
    # Recessed perspective trapezoid/rectangle: rear y=5 (x=7..40) -> front y=16 (x=5..42)
    for y in range(5, 17):
        t = (y - 5) / 11.0
        xl = int(round(7 - 2 * t))
        xr = int(round(40 + 2 * t))
        # Outer white-ash & gold canopy frame bars
        c.rc(xl, y, "ash", 1)
        c.rc(xr, y, "ash", 0)
        c.rc(xl + 1, y, "ash", 6 if y < 12 else 5)
        c.rc(xr - 1, y, "ash", 3)
        # Silk canopy top fabric with subtle vaulted ribs & sunlit top-left sheen
        for x in range(xl + 2, xr - 1):
            if y == 5:
                c.rc(x, y, "ash", 1)
            elif y == 6:
                c.rc(x, y, "ash", 5)
            elif y == 16:
                c.rc(x, y, "gold", 5 if x < 28 else 4)
            else:
                rib = (x - 24) in (-8, 0, 8)
                dist = math.hypot((x - 23.5) / 8.0, (y - 11.0) / 3.5)
                if dist <= 1.0:
                    # Embroidered golden sky-sun medallion on canopy top
                    c.rc(x, y, "gold", 7 if dist < 0.45 else 5)
                elif dist <= 1.35:
                    c.rc(x, y, "blue", 5)
                elif rib:
                    c.rc(x, y, "gold", 4 if y > 11 else 5)
                else:
                    silk = 5 if (x + y < 34) else (4 if x < 32 else 3)
                    if dhash(x, y, 41) < 35:
                        silk = max(2, silk - 1)
                    c.rc(x, y, "blue", silk)

    # Scalloped Celeste-Silk Front Valance & Gold Tassels (y=17..22, x=5..42)
    for x in range(5, 43):
        lobe = abs(((x - 5) % 6) - 3)
        val_bot = 21 if lobe <= 1 else 20
        for y in range(17, val_bot + 1):
            if y == val_bot:
                c.rc(x, y, "gold", 6 if lobe == 0 else 4)
            else:
                pleat = 4 if ((x - 5) % 6 in (1, 2)) else (3 if (x - 5) % 6 < 4 else 2)
                c.rc(x, y, "blue", pleat)
        if (x - 5) % 6 == 3:
            c.rc(x, 22, "gold", 5)

    # Rear Gilded Feather Finials (above rear posts at x=7, x=40)
    draw_feather_finial(c, 7, 1)
    draw_feather_finial(c, 40, 1)

    # 5. Broad 3/4 Mattress & Billowy Cloud-Tufted Quilt Plane (y=29..50, x=7..40)
    # Base celeste-silk sheet & mattress edge
    for y in range(29, 51):
        for x in range(7, 41):
            if x in (7, 40):
                c.rc(x, y, "ash", 1)
            else:
                c.rc(x, y, "blue", 4 if x < 25 else 3)

    # Two Plump Feather Pillows resting at head of bed (y=28..34)
    for px0, px1 in ((10, 22), (25, 37)):
        for y in range(28, 35):
            for x in range(px0, px1 + 1):
                on_edge = x in (px0, px1) or y in (28, 34)
                if on_edge and (x in (px0, px1) and y in (28, 34)):
                    continue
                if y == 28 or (x == px0 and y < 33):
                    c.rc(x, y, "coolwhite", 2)
                elif y == 34 or x == px1:
                    c.rc(x, y, "coolwhite", 1)
                elif y in (29, 30) and px0 + 2 <= x <= px1 - 2:
                    c.rc(x, y, "white", 6)
                else:
                    c.rc(x, y, "white", 5 if y < 33 else 3)
        # Gold & celeste pillow piping accent
        c.hline(px0 + 2, px1 - 2, 32, pal.c("blue", 4))
        c.rc((px0 + px1) // 2, 32, "gold", 5)

    # Folded Celeste-Silk Turn-Down Sheet Band (y=34..37, x=8..39)
    for y in range(34, 38):
        for x in range(8, 40):
            if y == 34:
                c.rc(x, y, "blue", 2)
            elif y == 35:
                c.rc(x, y, "blue", 5 if x < 30 else 4)
            elif y == 36:
                c.rc(x, y, "blue", 4 if x < 28 else 3)
            else:
                c.rc(x, y, "gold", 6 if (x % 2 == 0) else 4)

    # Billowy White Cloud-Tufted Quilt (y=38..50, x=7..40) + Side Overhangs
    cloud_centers = [
        (13, 41), (21, 41), (29, 41), (35, 41),
        (11, 46), (19, 46), (27, 46), (35, 46),
    ]
    for y in range(38, 52):
        for x in range(7, 41):
            # Scalloped bottom drape edge at y=50..51
            lobe_d = min(
                math.hypot((x - cx) / 4.6, (y - cy) / 3.2)
                for cx, cy in cloud_centers
            )
            if y == 51 and lobe_d > 1.08:
                continue
            if x in (7, 40):
                c.rc(x, y, "coolwhite", 1)
            elif y >= 50:
                c.rc(x, y, "coolwhite", 2 if lobe_d < 0.95 else 1)
            else:
                # Cloud puff shading: sunlit top-left of each puff, soft periwinkle tuft valleys
                best_cx, best_cy, best_d = 24, 43, 99.0
                for cx, cy in cloud_centers:
                    d = math.hypot((x - cx) / 4.5, (y - cy) / 3.0)
                    if d < best_d:
                        best_cx, best_cy, best_d = cx, cy, d
                if best_d > 0.98:
                    c.rc(x, y, "coolwhite", 3)
                elif (x <= best_cx and y <= best_cy) and best_d < 0.68:
                    c.rc(x, y, "white", 6)
                elif best_d < 0.82:
                    c.rc(x, y, "white", 5)
                else:
                    c.rc(x, y, "white", 4)

    # Subtle golden star-tuft buttons in quilt dimples
    for tx, ty in ((17, 43), (25, 43), (32, 43), (15, 48), (23, 48), (31, 48)):
        c.rc(tx, ty, "gold", 5)
        c.rc(tx, ty + 1, "coolwhite", 2)

    # 6. Carved White-Ash Footboard & Turned Legs (y=50..60, x=8..39)
    c.hline(8, 39, 50, pal.c("ash", 1))
    c.hline(8, 39, 51, pal.c("ash", 6))
    c.hline(8, 39, 52, pal.c("gold", 5))
    for y in range(53, 58):
        for x in range(8, 40):
            if x in (8, 39):
                c.rc(x, y, "ash", 1)
            elif 11 <= x <= 21 or 26 <= x <= 36:
                # Recessed carved cloud-panel
                on_frame = x in (11, 21, 26, 36) or y in (53, 57)
                c.rc(x, y, "ash", 3 if on_frame else (5 if y < 56 else 4))
            else:
                c.rc(x, y, "ash", 4)

    # Central Golden Winged Medallion on Footboard (x=22..25, y=53..56)
    c.fill_rect(22, 53, 25, 56, pal.c("gold", 5))
    c.rc(23, 54, "gold", 7)
    c.rc(24, 54, "blue", 4)
    c.rc(21, 54, "gold", 6)
    c.rc(26, 54, "gold", 4)
    c.hline(8, 39, 58, pal.c("ash", 0))

    # 7. Front Four-Poster Columns + Tied-Back Celeste-Silk Curtains (x=4..8, x=39..43)
    for is_left, px in ((True, 5), (False, 40)):
        # Turned white-ash front column (y=15..61)
        for y in range(15, 62):
            if y in (16, 36, 50, 58):
                c.rc(px, y, "gold", 6)
                c.rc(px + 1, y, "gold", 5)
                c.rc(px + 2, y, "gold", 3)
            else:
                c.rc(px, y, "ash", 6 if is_left else 5)
                c.rc(px + 1, y, "ash", 4)
                c.rc(px + 2, y, "ash", 1)
        c.hline(px, px + 2, 61, pal.c("ash", 0))

        # Tied-back celeste-silk curtain billowing inward above waist (y=21..46)
        for y in range(21, 47):
            pinch = abs(y - 35)
            w_curt = 1 if pinch <= 2 else (3 if pinch >= 8 else 2)
            for dx in range(w_curt):
                cx = (px + 2 + dx) if is_left else (px - dx)
                sh = 5 if dx == 0 and is_left else (4 if dx < w_curt - 1 else 2)
                c.rc(cx, y, "blue", sh)
        # Golden silk tie-back cord & tassel at y=35
        tie_x = (px + 1) if is_left else px
        c.hline(tie_x, tie_x + 2, 35, pal.c("gold", 6))
        c.rc(tie_x + 1, 36, "gold", 7)
        c.rc(tie_x + 1, 37, "gold", 4)

    # Front Gilded Skybird Feather Finials crowning front posts (y=11..15)
    draw_feather_finial(c, 6, 11)
    draw_feather_finial(c, 41, 11)

    return c


# ---------------------------------------------------------------------------
# 2. si-f18-in-crew-hammock-bunk.png (3x3 tiles = 48x48px)
# ---------------------------------------------------------------------------


def build_crew_hammock_bunk(pal: PaletteBank) -> PixelCanvas:
    """
    Airship Crew Double Teak Bunk Bed (48x48px)
    - Sturdy golden teak cabin bunk frame with riveted brass corner brackets
    - Expansive 3/4 upper bunk mattress plane (y=6..18) + visible lower hammock-bunk
      plane (y=24..33) -> ~40% visible 3/4 horizontal surfaces
    - Riveted brass porthole safety rail on upper bunk, folded navy/azure crew blanket
    - Brass-rung boarding ladder on right, brass-bound sea-chest & coiled rope underneath
    """
    c = PixelCanvas(48, 48, pal)

    # 1. Soft floor contact shadow
    c.contact_shadow_rect(3, 41, 45, 46)

    # 2. Rear Left & Right Teak Bunk Posts (x=5..7, x=40..42, y=3..39)
    for px in (5, 40):
        for y in range(3, 40):
            c.rc(px, y, "teak", 5)
            c.rc(px + 1, y, "teak", 3)
            c.rc(px + 2, y, "teak", 1)
        # Brass ball-cap finials on rear posts
        c.rc(px + 1, 1, "gold", 7)
        c.hline(px, px + 2, 2, pal.c("gold", 5))

    # Rear Teak Cabin Railings (upper y=4..6, lower y=22..24)
    c.wood_fill(7, 4, 40, 6, "teak", 4, horizontal=True, seed=17)
    c.hline(7, 40, 3, pal.c("teak", 1))
    c.wood_fill(7, 22, 40, 24, "teak", 3, horizontal=True, seed=23)

    # 3. Upper Bunk 3/4 Mattress Top Plane (y=6..18, x=7..40)
    for y in range(6, 19):
        for x in range(7, 41):
            # Striped creamsail canvas mattress ticking
            tick = 5 if ((x + y) % 5 != 0) else 4
            if y >= 17:
                tick -= 1
            c.rc(x, y, "cream", tick)
    c.hline(7, 40, 6, pal.c("cream", 2))

    # Plump Crew Bolster Pillow on Left of Upper Bunk (x=8..16, y=7..15)
    for y in range(7, 16):
        for x in range(8, 17):
            if (x in (8, 16)) and (y in (7, 15)):
                continue
            if y == 7 or x == 8:
                c.rc(x, y, "coolwhite", 2)
            elif y == 15 or x == 16:
                c.rc(x, y, "coolwhite", 1)
            elif y <= 10 and 10 <= x <= 14:
                c.rc(x, y, "white", 6)
            else:
                c.rc(x, y, "white", 5)
    c.vline(12, 8, 14, pal.c("blue", 4))

    # Crisp Folded Sky-Blue & Navy Wool Blanket on Upper Bunk (x=23..39, y=6..18)
    for y in range(6, 19):
        for x in range(23, 40):
            if x == 23:
                c.rc(x, y, "navy", 1)
            elif x in (26, 27, 36, 37):
                # Woven gold-and-white skyfarer stripe bands
                c.rc(x, y, "gold" if x in (26, 36) else "white", 5)
            else:
                sh = 5 if y < 11 else (4 if y < 16 else 3)
                if x > 34:
                    sh = max(2, sh - 1)
                c.rc(x, y, "blue", sh)
    # Layered folded blanket thickness visible on front overhang (y=18..19, x=23..39)
    c.hline(23, 39, 18, pal.c("navy", 3))
    c.hline(23, 39, 19, pal.c("navy", 1))

    # 4. Upper Bunk Teak Side Rail & Brass Porthole Guard Rail (y=15..21)
    # Teak front rail beam (y=18..21, x=6..41)
    c.wood_fill(6, 18, 41, 20, "teak", 5, horizontal=True, seed=31)
    c.hline(6, 41, 18, pal.c("teak", 6))
    c.hline(6, 41, 21, pal.c("teak", 0))
    # Re-expose folded blanket overhang fold across x=25..34? Keep porthole rail crisp in front!
    # Brass Porthole Guard Rail (x=9..34, y=12..18): top brass bar + 3 round brass portholes
    c.hline(9, 34, 12, pal.c("brass", 1))
    c.hline(9, 34, 13, pal.c("gold", 6))
    c.hline(9, 34, 14, pal.c("brass", 2))
    for sx in (9, 17, 26, 34):
        c.vline(sx, 13, 18, pal.c("gold", 5))
        c.rc(sx, 13, "gold", 7)
    for pcx in (13, 21, 30):
        # Round riveted brass porthole ring (5x5) with dark bevel & cyan glass glint
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                if abs(dx) == 2 or abs(dy) == 2:
                    c.rc(pcx + dx, 15 + dy, "gold", 6 if (dx + dy < 0) else 4)
                else:
                    c.rc(pcx + dx, 15 + dy, "glass", 2)
        c.rc(pcx - 1, 14, "white", 6)
        c.rc(pcx, 14, "glass", 5)
        c.rc(pcx, 15, "glass", 4)
        c.rc(pcx + 1, 16, "glass", 1)

    # 5. Lower Crew Hammock-Slung Bunk Niche (y=24..34, x=7..39)
    # Recessed shadow under upper bunk deck
    c.fill_rect(7, 22, 39, 24, pal.c("ink", 1))
    # Slung canvas hammock-mattress in 3/4 with rope grommet lacing on front lip
    for y in range(25, 33):
        for x in range(8, 39):
            sag = 1 if 16 <= x <= 30 and y >= 31 else 0
            sh = 4 if y < 28 else (3 if y < 31 else 2)
            if x < 12 or x > 35:
                sh = max(1, sh - 1)
            c.rc(x, y + sag, "kinari", sh)

    # Second Pillow (x=9..15, y=25..30) & Rolled Azure Blanket (x=27..35, y=25..31)
    c.fill_rect(9, 25, 15, 30, pal.c("white", 4))
    c.hline(10, 14, 26, pal.c("white", 6))
    c.hline(9, 15, 30, pal.c("coolwhite", 1))
    for y in range(25, 31):
        for x in range(27, 35):
            c.rc(x, y, "blue", 4 if y < 28 else 2)
        c.rc(29, y, "gold", 5)
        c.rc(32, y, "gold", 5)

    # Warm glowing mini brass bulkhead lantern inside left post (x=7..9, y=24..27)
    c.rc(7, 24, "brass", 4)
    c.rc(8, 25, "gold", 7)
    c.rc(8, 26, "orange", 5)
    c.rc(9, 25, "yellow", 4)

    # Lower Teak Rail with Rope-Laced Hammock Grommets (y=32..35, x=6..41)
    c.wood_fill(6, 33, 41, 34, "teak", 4, horizontal=True, seed=43)
    c.hline(6, 41, 32, pal.c("teak", 2))
    c.hline(6, 41, 35, pal.c("teak", 0))
    for gx in range(9, 36, 4):
        c.rc(gx, 32, "straw", 5)
        c.rc(gx + 1, 33, "brass", 5)

    # 6. Under-Bunk Stowage: Brass-Bound Sea-Chest (x=10..27, y=35..43) & Rope Coil
    # 3/4 Top Lid of Sea-Chest (y=35..38)
    c.wood_fill(11, 35, 26, 38, "mahogany", 4, horizontal=True, seed=55)
    c.hline(10, 27, 35, pal.c("mahogany", 1))
    c.hline(11, 26, 36, pal.c("mahogany", 5))
    # Brass straps over chest lid
    for bx in (13, 24):
        c.vline(bx, 35, 43, pal.c("gold", 5))
        c.vline(bx + 1, 35, 43, pal.c("brass", 2))
    # Chest front face (y=39..43) + central brass padlock hasp & corner rivets
    c.wood_fill(11, 39, 26, 42, "mahogany", 3, horizontal=True, seed=61)
    c.hline(10, 27, 38, pal.c("gold", 5))
    c.stroke_rect(10, 35, 27, 43, pal.c("mahogany", 0))
    c.fill_rect(18, 38, 20, 41, pal.c("gold", 6))
    c.rc(19, 40, "mahogany", 0)
    c.rc(11, 39, "gold", 6)
    c.rc(26, 39, "gold", 5)
    c.rc(11, 42, "brass", 3)
    c.rc(26, 42, "brass", 3)

    # Coiled Hemp Mooring Rope & Brass Spyglass Case next to sea-chest (x=29..35, y=36..43)
    c.hline(29, 34, 36, pal.c("gold", 5))
    c.hline(30, 33, 37, pal.c("brass", 2))
    c.fill_ellipse(32, 40, 3.2, 2.3, pal.c("straw", 3))
    c.fill_ellipse(32, 39.5, 2.3, 1.5, pal.c("straw", 5))
    c.rc(32, 39, "ink", 1)
    c.hline(30, 34, 42, pal.c("straw", 1))

    # 7. Front Teak Corner Posts with Riveted Brass Corner Plates (x=4..6, x=41..43)
    for px in (4, 41):
        for y in range(6, 45):
            c.rc(px, y, "teak", 6)
            c.rc(px + 1, y, "teak", 4)
            c.rc(px + 2, y, "teak", 1)
        c.hline(px, px + 2, 44, pal.c("teak", 0))
        # Brass L-brackets at upper & lower bunk joints
        for jy in (18, 33):
            c.fill_rect(px, jy, px + 2, jy + 2, pal.c("gold", 5))
            c.rc(px, jy, "gold", 7)
            c.rc(px + 2, jy + 2, "brass", 1)
        # Front brass post cap finials
        c.rc(px + 1, 4, "gold", 7)
        c.hline(px, px + 2, 5, pal.c("gold", 5))

    # 8. Brass-Rung Boarding Ladder clamped on Right Front (x=35..40, y=14..44)
    for lx in (35, 40):
        for y in range(15, 45):
            c.rc(lx, y, "teak", 5 if lx == 35 else 3)
        c.rc(lx, 14, "gold", 6)
        c.rc(lx, 44, "teak", 0)
    for ry in (19, 24, 29, 34, 39):
        c.hline(36, 39, ry, pal.c("gold", 6))
        c.hline(36, 39, ry + 1, pal.c("brass", 2))

    return c


# ---------------------------------------------------------------------------
# 3. si-f18-in-scroll-bookshelf.png (4x3 tiles = 64x48px)
# ---------------------------------------------------------------------------


def build_scroll_bookshelf(pal: PaletteBank) -> PixelCanvas:
    """
    Tall Arched Sky-Academy Bookcase (64x48px)
    - Wide 3/4 walnut-and-ash top cornice board (y=9..18, 10px deep + miniature
      planetarium & flat celestial atlas rising to y=1 -> ~36% top zone)
    - Miniature Brass Planetarium (concentric brass rings, golden sun, cyan moon,
      azure planet) + flat oversized atlas & tied scroll on top board
    - Twin arched bookcase bays packed with azure/crimson/teal leather tomes
    - Central 3x3 diamond/pigeonhole cubbies stuffed with protruding rolled scrolls
    """
    c = PixelCanvas(64, 48, pal)

    # 1. Soft 2-step floor contact shadow
    c.contact_shadow_rect(4, 43, 60, 46)

    # 2. Wide 3/4 Top Board Slab (y=9..17, x=4..59)
    for y in range(9, 18):
        t = (y - 9) / 8.0
        xl = int(round(6 - 2 * t))
        xr = int(round(57 + 2 * t))
        for x in range(xl, xr + 1):
            if y == 9 or x in (xl, xr):
                c.rc(x, y, "mahogany", 1)
            elif y == 10:
                c.rc(x, y, "teak", 6)
            elif y == 16:
                c.rc(x, y, "gold", 5 if x < 42 else 4)
            elif y == 17:
                c.rc(x, y, "mahogany", 1)
            else:
                # Polished teak/walnut top board with inlaid gold border line
                if x in (xl + 2, xr - 2) or y == 11:
                    c.rc(x, y, "gold", 4)
                else:
                    h = dhash(x // 4, y, 71)
                    c.rc(x, y, "teak", 5 if h > 70 else 4)

    # Small Arched Pediment Crest at Rear Center of Top Board (x=24..38, y=5..10)
    for x in range(24, 39):
        dx = abs(x - 31)
        top_y = 5 + (dx * dx) // 14
        c.rc(x, top_y, "mahogany", 1)
        for y in range(top_y + 1, 10):
            c.rc(x, y, "teak", 5 if x < 32 else 4)
    c.fill_rect(30, 7, 32, 9, pal.c("gold", 6))
    c.rc(31, 7, "aether", 5)

    # 3. Top-Board Prop A: Flat Celestial Atlas Tome & Scroll on Left (x=9..23, y=7..15)
    # Bottom crimson tome in 3/4
    c.fill_rect(9, 11, 21, 14, pal.c("red", 3))
    c.hline(9, 21, 11, pal.c("red", 4))
    c.hline(10, 20, 14, pal.c("cream", 5))
    c.hline(9, 21, 15, pal.c("red", 1))
    # Upper azure atlas angled slightly with gold corners & compass emblem
    c.fill_rect(10, 8, 20, 11, pal.c("blue", 4))
    c.hline(10, 20, 8, pal.c("blue", 5))
    c.hline(11, 19, 12, pal.c("white", 5))
    c.rc(10, 8, "gold", 6)
    c.rc(20, 8, "gold", 5)
    c.rc(15, 9, "gold", 7)
    c.rc(15, 10, "gold", 5)
    # Rolled star-scroll beside atlas (x=19..25, y=12..14)
    c.hline(19, 25, 12, pal.c("cream", 6))
    c.hline(19, 25, 13, pal.c("yellow", 4))
    c.rc(22, 12, "red", 4)
    c.rc(22, 13, "red", 2)
    c.rc(25, 13, "cha", 2)

    # 4. Top-Board Prop B: Miniature Brass Planetarium / Orrery (x=37..54, y=1..15)
    # Stepped circular brass base on top board (cx=45, cy=14)
    c.fill_ellipse(45, 14, 5.2, 2.0, pal.c("brass", 1))
    c.fill_ellipse(45, 13, 4.2, 1.5, pal.c("gold", 5))
    c.rc(43, 13, "gold", 7)
    # Midnight celestial armillary backdrop & axis rod so brass rings pop on light backgrounds
    c.fill_ellipse(45, 7.0, 6.2, 4.6, pal.c("navy", 0))
    c.fill_ellipse(45, 7.0, 5.0, 3.6, pal.c("navy", 1))
    c.line(41, 10, 49, 4, pal.c("brass", 3))
    c.vline(45, 3, 13, pal.c("gold", 5))
    c.vline(46, 8, 13, pal.c("brass", 1))

    # Outer tilted brass armillary meridian ring (cx=45, cy=7, rx=7, ry=5.2)
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        ox = int(round(45 + 7.0 * math.cos(rad)))
        oy = int(round(7.2 + 5.2 * math.sin(rad)))
        if 1 <= oy <= 13:
            c.rc(ox, oy, "gold", 6 if (oy < 7 and ox <= 46) else 4)
        # Inner tilted ecliptic ring
        ix = int(round(45 + 4.8 * math.cos(rad)))
        iy = int(round(7.0 + 2.4 * math.sin(rad) - 0.35 * (ix - 45)))
        if 2 <= iy <= 12:
            c.rc(ix, iy, "gold", 7 if ix < 45 else 5)

    # Brass cradle forks supporting meridian ring at x=38 & x=52
    c.vline(38, 8, 11, pal.c("brass", 3))
    c.vline(52, 8, 11, pal.c("brass", 2))
    c.hline(39, 51, 11, pal.c("brass", 3))

    # Central Golden Sun Sphere (x=44..46, y=6..8)
    c.fill_rect(44, 6, 46, 8, pal.c("gold", 6))
    c.rc(44, 6, "gold", 7)
    c.rc(45, 7, "orange", 5)
    # Orbiting Cyan Aether Moon (x=39..40, y=5..6) & Azure Sky-Planet (x=50..51, y=8..9)
    c.fill_rect(39, 5, 40, 6, pal.c("aether", 5))
    c.rc(39, 5, "white", 6)
    c.fill_rect(50, 8, 51, 9, pal.c("blue", 5))
    c.rc(50, 8, "white", 6)

    # 5. Bookcase Main Carcass & Arched Pilasters (y=18..43, x=5..58)
    # Deep recessed interior shadow backing
    c.fill_rect(6, 18, 57, 42, pal.c("mahogany", 0))

    # Horizontal shelves (mid shelf y=30..31, bottom deck y=41..42)
    for sy in (30, 41):
        c.hline(7, 56, sy, pal.c("teak", 5))
        c.hline(7, 56, sy + 1, pal.c("mahogany", 2))

    # Pack Left Bay (x=9..23) & Right Bay (x=40..54) with Azure & Crimson Leather Tomes
    draw_book_run(c, 9, 23, 29, 8, seed=13)
    draw_book_run(c, 9, 23, 40, 8, seed=29)
    draw_book_run(c, 40, 54, 29, 8, seed=47)
    draw_book_run(c, 40, 54, 40, 8, seed=61)

    # Arched Sky-Academy Spandrels framing top of Left & Right Bays (y=18..22)
    for bx0, bx1 in ((9, 23), (40, 54)):
        bcx = (bx0 + bx1) / 2.0
        for x in range(bx0, bx1 + 1):
            dx = abs(x - bcx)
            arch_h = 18 + int((dx * dx) / 15.0)
            for y in range(18, arch_h + 1):
                c.rc(x, y, "mahogany", 4 if y < arch_h else 2)
            if arch_h >= 19:
                c.rc(x, arch_h, "gold", 5)

    # 6. Central Scroll Cubbies (x=27..36, y=19..40): 3x3 Pigeonholes with Protruding Scrolls
    # Cubby grid dividers
    for gx in (29, 33):
        c.vline(gx, 19, 40, pal.c("teak", 3))
    for gy in (25, 33):
        c.hline(27, 36, gy, pal.c("teak", 4))

    cubby_boxes = [
        (27, 20), (30, 20), (34, 20),
        (27, 27), (30, 27), (34, 27),
        (27, 35), (30, 35), (34, 35),
    ]
    for idx, (cx0, cy0) in enumerate(cubby_boxes):
        # Protruding 3/4 parchment scroll roll: cream cylinder top + dark spiral end
        c.rc(cx0, cy0, "cream", 6)
        c.rc(cx0 + 1, cy0, "cream", 5)
        c.rc(cx0, cy0 + 1, "yellow", 4)
        c.rc(cx0 + 1, cy0 + 1, "cha", 1)  # spiral hollow core
        c.rc(cx0, cy0 + 2, "yellow", 3)
        c.rc(cx0 + 1, cy0 + 2, "yellow", 2)
        # Hanging crimson or celeste wax seal ribbon on alternating scrolls
        if idx in (0, 2, 4, 7):
            c.rc(cx0 + 1, cy0 + 3, "red" if idx % 2 == 0 else "blue", 4)

    # 7. Four Fluted Pilasters with Gilded Capitals (x=5..8, 24..26, 37..39, 55..58)
    pilasters = [(5, 8), (24, 26), (37, 39), (55, 58)]
    for px0, px1 in pilasters:
        for y in range(18, 43):
            for x in range(px0, px1 + 1):
                if x == px0:
                    sh = 5
                elif x == px1:
                    sh = 1
                else:
                    sh = 4 if (y % 2 == 0) else 3
                c.rc(x, y, "mahogany", sh)
        # Gilded Sky-Academy capital & base collar
        c.hline(px0, px1, 18, pal.c("gold", 6))
        c.hline(px0, px1, 19, pal.c("brass", 3))
        c.hline(px0, px1, 42, pal.c("gold", 4))

    # 8. Carved Plinth Apron & Bracket Feet (y=43..45, x=5..58)
    c.hline(5, 58, 43, pal.c("mahogany", 3))
    c.hline(5, 58, 44, pal.c("mahogany", 0))
    for fx0, fx1 in ((5, 10), (24, 28), (35, 39), (53, 58)):
        c.hline(fx0, fx1, 44, pal.c("mahogany", 3))
        c.hline(fx0, fx1, 45, pal.c("mahogany", 0))
        c.rc(fx0 + 1, 44, "gold", 5)

    return c


# ---------------------------------------------------------------------------
# 4. si-f18-in-alchemist-crystal-bench.png (4x3 tiles = 64x48px)
# ---------------------------------------------------------------------------


def build_alchemist_crystal_bench(pal: PaletteBank) -> PixelCanvas:
    """
    Aether-Artificer Workbench (64x48px)
    - Low slotted oak-and-brass tool rack (y=3..13) behind a broad, unmistakable
      3/4 heavy-duty oak & slate workbench top (y=13..30, 18px deep = 38% top!)
    - Glass distillation retort + spirit burner + condenser beaker on left slate mat
    - Glowing cyan aether-crystal clamped in a heavy steel-and-brass vise at center
    - Articulated brass magnifying loupe angled over crystal + schematic & drawers below
    """
    c = PixelCanvas(64, 48, pal)

    # 1. Soft 2-step floor contact shadow
    c.contact_shadow_rect(4, 42, 60, 46)

    # 2. Rear Oak-and-Brass Artificer Tool Rack (x=7..56, y=3..14)
    # Upright posts
    for px in (7, 55):
        c.vline(px, 3, 14, pal.c("teak", 5))
        c.vline(px + 1, 3, 14, pal.c("teak", 2))
        c.rc(px, 2, "gold", 6)
        c.rc(px + 1, 2, "brass", 3)

    # Narrow 3/4 Upper Reagent Shelf (y=3..6, x=8..55)
    c.hline(8, 55, 3, pal.c("teak", 1))
    c.hline(8, 55, 4, pal.c("teak", 6))
    c.hline(8, 55, 5, pal.c("teak", 4))
    c.hline(8, 55, 6, pal.c("teak", 1))

    # Tiny corked reagent phials sitting on upper shelf (y=1..4)
    for vx, vramp in ((13, "aether"), (17, "blue"), (21, "red"), (48, "aether"), (52, "gold")):
        c.rc(vx, 1, "cha", 4)  # cork
        c.rc(vx, 2, "glass", 6)
        c.rc(vx + 1, 2, vramp, 4)
        c.rc(vx, 3, vramp, 5)
        c.rc(vx + 1, 3, vramp, 3)

    # Hanging Brass Tool Rail (y=8..13, x=9..54) with Calipers, Wrench, Tuning Fork
    c.hline(9, 54, 8, pal.c("brass", 5))
    c.hline(9, 54, 9, pal.c("teak", 2))
    # Brass calipers (x=25..27)
    c.rc(26, 9, "gold", 6)
    c.vline(25, 10, 12, pal.c("gold", 5))
    c.vline(27, 10, 12, pal.c("brass", 3))
    # Steel spanner wrench (x=31..32)
    c.vline(31, 9, 13, pal.c("steel", 5))
    c.rc(30, 10, "steel", 4)
    c.rc(32, 10, "steel", 3)
    # Aether tuning fork (x=36..38)
    c.vline(37, 9, 11, pal.c("aether", 5))
    c.rc(36, 12, "aether", 6)
    c.rc(38, 12, "aether", 4)
    # Small brass hammer (x=42..44)
    c.hline(41, 43, 10, pal.c("gold", 5))
    c.vline(42, 10, 13, pal.c("teak", 4))

    # 3. Broad 3/4 Workbench Top Slab (y=13..30, x=4..59)
    for y in range(13, 31):
        t = (y - 13) / 17.0
        xl = int(round(6 - 2 * t))
        xr = int(round(57 + 2 * t))
        for x in range(xl, xr + 1):
            if y == 13 or x in (xl, xr):
                c.rc(x, y, "teak", 0)
            elif y == 14:
                c.rc(x, y, "teak", 6)
            elif y == 29:
                c.rc(x, y, "teak", 6 if x < 42 else 5)
            elif y == 30:
                c.rc(x, y, "teak", 1)
            else:
                plank = ((y - 14) % 4 == 0) and (dhash(x, y, 83) < 95)
                h = dhash(x // 3, y, 89)
                sh = 4 if plank else (6 if h > 205 else 5)
                # Subtle cyan glow pool around crystal vise (cx=35, cy=21)
                gd = math.hypot((x - 35) / 8.0, (y - 21) / 5.0)
                if gd < 1.0:
                    c.rc(x, y, "aether" if gd < 0.65 else "coolwhite", 4 if gd < 0.65 else 5)
                else:
                    c.rc(x, y, "teak", sh)

    # Riveted Brass Corner Plates on Front & Rear Bench Corners
    for bx0, bx1 in ((4, 7), (56, 59)):
        c.fill_rect(bx0, 27, bx1, 29, pal.c("gold", 5))
        c.rc(bx0 + 1, 28, "gold", 7)

    # Heat-Proof Slate Alchemy Mat on Left Half of Bench Top (x=8..27, y=16..27)
    for y in range(16, 28):
        for x in range(8, 28):
            if x in (8, 27) or y in (16, 27):
                c.rc(x, y, "tile", 1)
            else:
                c.rc(x, y, "tile", 3 if (x + y) % 5 != 0 else 2)

    # 4. Left Top Prop: Glass Distillation Retort, Burner & Receiving Beaker (x=9..26, y=8..26)
    # Brass tripod stand & glowing spirit flame (x=10..16, y=21..26)
    c.vline(10, 21, 26, pal.c("brass", 3))
    c.vline(16, 21, 26, pal.c("brass", 2))
    c.hline(10, 16, 21, pal.c("gold", 5))
    c.fill_rect(12, 24, 14, 26, pal.c("gold", 4))
    c.rc(13, 22, "orange", 5)
    c.rc(13, 23, "orange", 4)
    c.rc(12, 23, "yellow", 5)

    # Round-bottom Glass Boiling Retort Flask (cx=13, cy=17, rx=3.5, ry=3.5)
    c.fill_ellipse(13, 17, 3.4, 3.4, pal.c("glass", 3))
    # Bubbling cyan-emerald distillate in lower half of bulb
    for y in range(17, 21):
        for x in range(10, 17):
            if math.hypot(x - 13, y - 17) <= 2.7:
                c.rc(x, y, "aether", 5 if y == 17 else 4)
    c.rc(11, 15, "white", 6)  # crisp specular glass glint
    c.rc(12, 14, "glass", 6)
    c.rc(13, 13, "glass", 5)

    # Arching Swan-Neck Glass Condenser Tube (from (13,12) over to receiving beaker at x=23)
    condenser_pts = [
        (13, 12), (14, 11), (15, 11), (16, 11), (17, 12),
        (18, 13), (19, 14), (20, 15), (21, 16), (22, 18), (23, 19),
    ]
    for gx, gy in condenser_pts:
        c.rc(gx, gy, "glass", 6)
        c.rc(gx, gy + 1, "aether", 4)

    # Receiving Glass Beaker (x=21..25, y=19..25)
    c.stroke_rect(21, 19, 25, 25, pal.c("glass", 5))
    c.hline(20, 26, 19, pal.c("glass", 6))
    c.fill_rect(22, 22, 24, 24, pal.c("aether", 5))
    c.rc(22, 21, "white", 6)

    # 5. Center Top Prop: Heavy Vise Clamping Glowing Cyan Aether Crystal (x=29..41, y=10..27)
    # Cast-steel & brass vise jaws on bench top
    c.fill_rect(29, 21, 32, 26, pal.c("steel", 3))
    c.hline(29, 32, 21, pal.c("steel", 5))
    c.fill_rect(38, 21, 41, 26, pal.c("steel", 2))
    c.hline(38, 41, 21, pal.c("steel", 4))
    # Brass vise lead-screw & T-handle projecting forward (x=34..36, y=24..29)
    c.vline(35, 24, 29, pal.c("gold", 6))
    c.hline(32, 38, 28, pal.c("gold", 5))
    c.rc(32, 28, "gold", 7)
    c.rc(38, 28, "brass", 2)

    # Faceted Luminous Cyan Aether Crystal Shard rising from jaws (x=31..39, y=9..24)
    c.rc(35, 9, "aether", 2)
    for y in range(10, 25):
        half_w = 1 if y <= 11 else (2 if y <= 14 else (3 if y <= 21 else 2))
        for dx in range(-half_w, half_w + 1):
            cx = 35 + dx
            if abs(dx) == half_w:
                # Crisp dark-teal refractive crystal edge
                c.rc(cx, y, "aether", 2 if dx < 0 else 1)
            elif dx < 0:
                c.rc(cx, y, "aether", 6 if y < 16 else 5)
            elif dx == 0:
                c.rc(cx, y, "white" if y < 19 else "aether", 6)
            else:
                c.rc(cx, y, "aether", 4 if y < 18 else 3)
    # Secondary side crystal cluster point with dark refraction contour
    c.rc(31, 16, "aether", 2)
    c.rc(30, 17, "aether", 2)
    c.rc(31, 17, "aether", 6)
    c.rc(31, 18, "aether", 5)
    c.rc(30, 18, "aether", 2)

    # 6. Right Top Prop: Articulated Brass Magnifying Loupe & Blueprint (x=43..57, y=9..28)
    # Blueprint parchment corner & brass calipers on front-right (x=46..56, y=22..27)
    c.fill_rect(46, 22, 56, 27, pal.c("blue", 3))
    c.stroke_rect(46, 22, 56, 27, pal.c("white", 5))
    c.line(48, 24, 53, 24, pal.c("white", 6))
    c.line(49, 26, 54, 25, pal.c("aether", 5))

    # Weighted brass loupe base at (x=51..55, y=18..21) & hinged arm arching to lens
    c.fill_ellipse(53, 19.5, 2.5, 1.5, pal.c("gold", 5))
    c.line(53, 18, 55, 13, pal.c("gold", 6))
    c.rc(55, 13, "gold", 7)  # brass pivot screw
    c.line(55, 13, 47, 12, pal.c("gold", 6))

    # Tilted Brass-Rimmed Magnifying Lens hovering at (cx=44, cy=14, rx=3.5, ry=2.6)
    c.fill_ellipse(44, 14, 3.6, 2.7, pal.c("gold", 5))
    c.fill_ellipse(44, 14, 2.5, 1.8, pal.c("glass", 5))
    c.rc(43, 13, "white", 6)
    c.rc(44, 13, "glass", 6)
    c.rc(45, 15, "aether", 5)

    # 7. Front Apron, Dual Tool-Drawer Pedestals & Geode Crate Below (y=31..44)
    # Left & Right 2-drawer oak pedestals (x=6..23, x=40..57)
    for px0, px1 in ((6, 23), (40, 57)):
        c.wood_fill(px0, 31, px1, 42, "teak", 3, horizontal=True, seed=97)
        c.stroke_rect(px0, 31, px1, 42, pal.c("teak", 0))
        # Two recessed drawers with brass cup pulls
        for dy0, dy1 in ((32, 36), (37, 41)):
            c.stroke_rect(px0 + 2, dy0, px1 - 2, dy1, pal.c("teak", 1))
            c.hline(px0 + 3, px1 - 3, dy0 + 1, pal.c("teak", 4))
            mx = (px0 + px1) // 2
            c.hline(mx - 1, mx + 1, dy0 + 2, pal.c("gold", 6))
            c.rc(mx, dy0 + 3, "brass", 1)
        # Sturdy feet
        c.fill_rect(px0, 43, px0 + 3, 44, pal.c("teak", 1))
        c.fill_rect(px1 - 3, 43, px1, 44, pal.c("teak", 1))

    # Central Knee-Space Under-Shelf with Raw Cyan Crystal Geode Box (x=24..39, y=31..42)
    c.fill_rect(24, 31, 39, 41, pal.c("ink", 1))
    c.hline(24, 39, 39, pal.c("teak", 3))
    c.hline(24, 39, 40, pal.c("teak", 0))
    # Wooden geode box (x=26..37, y=34..39) brimming with glowing cyan shards
    c.fill_rect(26, 36, 37, 39, pal.c("mahogany", 3))
    c.stroke_rect(26, 36, 37, 39, pal.c("mahogany", 0))
    for gx, gh in ((28, 34), (30, 33), (32, 34), (34, 33), (35, 35)):
        c.vline(gx, gh, 36, pal.c("aether", 5))
        c.rc(gx, gh, "white", 6)

    return c


# ---------------------------------------------------------------------------
# 5. si-f18-in-guild-reception-desk.png (5x3 tiles = 80x48px)
# ---------------------------------------------------------------------------


def build_guild_reception_desk(pal: PaletteBank) -> PixelCanvas:
    """
    Curved White-Marble & Mahogany Skyfarer Guild Counter (80x48px)
    - Sweeping bowed U-curve white-marble 3/4 countertop (y=8..27, 20px deep =
      42% horizontal top plane!) with recessed clerk desk well at rear center
    - Open crimson-bound Guild Ledger Book, white-and-celeste Feather Quill in
      brass inkpot, golden Service Call-Bell, glowing Cyan Crystal Lamp, and
      left brass charter/compass stand
    - Curved fielded-mahogany front facade with central gilded Winged-Compass Crest
    """
    c = PixelCanvas(80, 48, pal)

    def front_curve_y(x: int) -> int:
        """Convex forward sweep of front marble lip (y=23 at wings -> y=27 at center)."""
        dx = (x - 39.5) / 35.5
        return int(round(27.0 - 4.2 * dx * dx))

    def rear_outer_y(x: int) -> int:
        """Rear silhouette of curved counter wings & center rim."""
        dx = (x - 39.5) / 35.5
        return int(round(12.0 - 4.0 * dx * dx))

    # 1. Curved Floor Contact Shadow following the convex plinth
    for x in range(4, 76):
        fy = front_curve_y(x) + 17
        c.p_if_clear(x, fy, pal.c("ink", 1))
        c.p_if_clear(x, fy + 1, pal.c("pavement", 1))

    # 2. Recessed Clerk Inner Desk Well at Rear Center (x=18..61, y=10..17)
    for y in range(10, 18):
        for x in range(18, 62):
            if y == 10:
                c.rc(x, y, "mahogany", 0)
            elif y <= 13:
                # Clerk's mahogany pigeonhole organizer under inner counter lip
                slot = (x - 18) % 6 == 0
                c.rc(x, y, "mahogany", 3 if slot else 1)
            else:
                c.rc(x, y, "teak", 3 if y < 16 else 2)
    # Small rolled scrolls tucked into clerk pigeonholes
    for sx in (21, 27, 51, 57):
        c.rc(sx, 12, "cream", 5)
        c.rc(sx + 1, 12, "yellow", 4)

    # 3. Curved Mahogany Front Facade & Veined Marble Plinth (x=5..74, y=front_y..front_y+16)
    panel_dividers = {5, 16, 28, 51, 63, 74}
    for x in range(5, 75):
        fy = front_curve_y(x)
        plinth_y = fy + 14
        shade_bias = -1 if x > 58 else (1 if 12 <= x <= 34 else 0)

        # Gilded brass bullnose trim directly beneath white marble slab
        c.rc(x, fy, "gold", max(3, min(7, 6 + shade_bias)))
        c.rc(x, fy + 1, "brass", max(1, min(5, 3 + shade_bias)))

        # Mahogany fielded vertical wall (fy+2 .. plinth_y-1)
        for y in range(fy + 2, plinth_y):
            if x in (5, 74):
                c.rc(x, y, "mahogany", 0)
            elif x in panel_dividers or (x - 1) in panel_dividers:
                # Fluted pilaster stiles with brass capital dot
                if y == fy + 2:
                    c.rc(x, y, "gold", 5)
                else:
                    c.rc(x, y, "mahogany", 4 if x in panel_dividers else 2)
            elif y in (fy + 2, plinth_y - 1):
                c.rc(x, y, "mahogany", 2)
            elif y == fy + 3:
                c.rc(x, y, "mahogany", 1)
            else:
                sh = max(2, min(5, 4 + shade_bias - (1 if y > plinth_y - 4 else 0)))
                if dhash(x // 3, y, 107) < 48:
                    sh = max(1, sh - 1)
                c.rc(x, y, "mahogany", sh)

        # Stepped White-Marble & Gold Kick-Plinth at Base (plinth_y .. plinth_y+2)
        c.rc(x, plinth_y, "gold", max(2, 4 + shade_bias))
        c.rc(x, plinth_y + 1, "ash", max(3, 5 + shade_bias))
        c.rc(x, plinth_y + 2, "ash", 1)

    # Central Gilded Skyfarer Winged-Compass Emblem on Front Panel (x=31..48, y=31..40)
    # Sweeping golden wings left & right of central sapphire-and-gold compass shield
    for dx in range(1, 9):
        wy = 35 - (dx // 3)
        c.hline(39 - dx, 39 - dx, wy, pal.c("gold", 6))
        c.rc(39 - dx, wy + 1, "gold", 4)
        c.hline(40 + dx, 40 + dx, wy, pal.c("gold", 5))
        c.rc(40 + dx, wy + 1, "brass", 2)
        if dx <= 6:
            c.rc(39 - dx, wy + 2, "gold", 5)
            c.rc(40 + dx, wy + 2, "gold", 3)
    c.fill_ellipse(39.5, 35.5, 3.6, 3.6, pal.c("gold", 6))
    c.fill_ellipse(39.5, 35.5, 2.2, 2.2, pal.c("blue", 3))
    c.rc(39, 34, "gold", 7)
    c.rc(40, 35, "white", 6)
    c.rc(39, 36, "gold", 5)

    # 4. Sweeping 3/4 Pearlescent White-Marble Countertop Slab (x=4..75)
    for x in range(4, 76):
        fy = front_curve_y(x)
        # Left & right wings extend deep to y=8..23; center bridge spans y=14..27
        if x < 18 or x > 61:
            ry = rear_outer_y(x)
        else:
            ry = 14
        for y in range(ry, fy):
            if x in (4, 75) or y == ry:
                c.rc(x, y, "ash", 1)
            elif y == fy - 1:
                c.rc(x, y, "white", 6 if x < 55 else 5)
            elif y == ry + 1:
                c.rc(x, y, "white", 6)
            else:
                # Celeste-veined sky-marble grain
                vein = (x + y * 2 + (dhash(x // 2, y // 2, 113) % 5)) % 14
                if vein == 0:
                    c.rc(x, y, "coolwhite", 3)
                elif vein == 1:
                    c.rc(x, y, "coolwhite", 4)
                else:
                    c.rc(x, y, "white", 6 if (x + y < 62 and dhash(x, y, 19) > 120) else 5)

    # Subtle inlaid golden pinstripe following the curved marble perimeter
    for x in range(7, 73):
        c.rc(x, front_curve_y(x) - 2, "gold", 5 if x < 52 else 4)

    # 5. Countertop Prop A (Left Wing): Brass Flight-Charter Rack & Sky-Compass (x=8..17, y=8..20)
    c.fill_rect(9, 13, 16, 18, pal.c("mahogany", 3))
    c.stroke_rect(9, 13, 16, 18, pal.c("gold", 5))
    # Rolled flight charters standing upright
    for cx0 in (10, 12, 14):
        c.vline(cx0, 9, 14, pal.c("cream", 6))
        c.vline(cx0 + 1, 10, 14, pal.c("yellow", 4))
        c.rc(cx0, 11, "blue", 4)
    # Pocket brass compass beside rack (x=11..15, y=18..20)
    c.fill_ellipse(13, 19, 2.2, 1.4, pal.c("gold", 6))
    c.rc(13, 19, "aether", 5)

    # 6. Countertop Prop B (Center-Left): Polished Brass Call-Bell (x=21..27, y=17..22)
    c.hline(21, 27, 22, pal.c("mahogany", 1))
    c.fill_ellipse(24, 20.2, 2.8, 1.8, pal.c("gold", 5))
    c.rc(23, 19, "gold", 7)
    c.rc(24, 19, "gold", 6)
    c.rc(25, 20, "brass", 2)
    c.rc(24, 17, "gold", 7)  # top striker button
    c.rc(24, 18, "brass", 4)

    # 7. Countertop Prop C (Center): Open Skyfarer Guild Ledger Book (x=30..47, y=16..24)
    # Crimson leather cover overhang
    c.fill_rect(30, 16, 47, 24, pal.c("red", 2))
    c.hline(30, 47, 24, pal.c("mahogany", 0))
    # Left & Right cream parchment pages in 3/4
    c.fill_rect(31, 16, 38, 22, pal.c("cream", 6))
    c.fill_rect(39, 16, 46, 22, pal.c("cream", 5))
    c.vline(38, 16, 23, pal.c("yellow", 2))  # center spine gutter
    c.hline(31, 46, 23, pal.c("yellow", 4))  # page fore-edge thickness
    # Ruled ledger micro-lines (strictly horizontal strokes, zero glyphs)
    for ly in (18, 20):
        c.hline(32, 36, ly, pal.c("stone", 3))
        c.hline(40, 44, ly, pal.c("stone", 3))
    # Celeste silk bookmark ribbon draping over front lip
    c.vline(36, 17, 25, pal.c("blue", 4))
    c.rc(36, 25, "gold", 6)

    # 8. Countertop Prop D (Center-Right): Brass Inkwell & Sweeping Feather Quill (x=49..58, y=8..22)
    c.fill_rect(49, 19, 52, 22, pal.c("gold", 5))
    c.stroke_rect(49, 19, 52, 22, pal.c("brass", 2))
    c.rc(50, 19, "ink", 0)
    c.rc(51, 19, "gold", 7)
    # Continuous golden quill shaft & lush white-celeste plume rising (51,18 -> 57,9)
    for step in range(10):
        qy = 18 - step
        qx = 51 + (step * 2) // 3
        if step >= 2:
            # Plume barbs filled continuously around golden central rachis
            c.rc(qx - 2, qy, "blue", 3)
            c.rc(qx - 1, qy, "white", 6)
            c.rc(qx + 1, qy, "white", 5 if step < 7 else 6)
            c.rc(qx + 2, qy, "blue", 4 if step < 7 else 3)
        c.rc(qx, qy, "gold" if step < 4 else "white", 6)
    c.rc(57, 8, "white", 6)
    c.rc(58, 8, "blue", 4)

    # 9. Countertop Prop E (Right Wing): Glowing Cyan Aether-Crystal Lamp (x=63..71, y=3..20)
    # Soft cyan illumination halo on right marble surface
    for y in range(15, 22):
        for x in range(62, 73):
            if math.hypot((x - 67) / 5.0, (y - 18.5) / 2.8) <= 1.0:
                c.rc(x, y, "aether", 5 if x < 68 else 4)
    # Fluted brass pedestal base & stem
    c.fill_ellipse(67, 18.5, 3.0, 1.5, pal.c("gold", 5))
    c.vline(67, 12, 18, pal.c("gold", 6))
    c.vline(68, 13, 18, pal.c("brass", 2))
    c.hline(64, 70, 12, pal.c("gold", 5))
    # Faceted glowing cyan crystal lantern globe (x=64..70, y=5..11) + brass spire cap
    for y in range(5, 12):
        hw = 2 if y in (5, 11) else 3
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw:
                c.rc(67 + dx, y, "aether", 2 if dx > 0 else 3)
            elif dx <= 0 and 6 <= y <= 9:
                c.rc(67 + dx, y, "white", 6)
            else:
                c.rc(67 + dx, y, "aether", 6 if y < 9 else 5)
    c.vline(67, 5, 11, pal.c("gold", 5))  # delicate brass lantern rib
    c.hline(65, 69, 4, pal.c("gold", 6))
    c.rc(67, 3, "gold", 7)

    return c


# ---------------------------------------------------------------------------
# 6. si-f18-in-celestial-rug.png (4x3 tiles = 64x48px, hang: false)
# ---------------------------------------------------------------------------


def build_celestial_rug(pal: PaletteBank) -> PixelCanvas:
    """
    Woven Royal-Sapphire & Gold-Trimmed Sun-and-Compass Medallion Floor Carpet (64x48px)
    - Flat 3/4 rectangular floor carpet (x=5..58, y=4..43 -> 100% horizontal top plane,
      zero isometric tilt, foreshortened 4:3 elliptical central medallion)
    - Knotted cream-and-gold silk tassel fringes along left & right ends
    - Crimson & gold Greek-scroll outer border with corner star rosettes
    - Woven royal-sapphire field with golden astrolabe arcs & radiant 8-point
      Sun-and-Compass centerpiece (zero text, subtle pile weave grain)
    """
    c = PixelCanvas(64, 48, pal)

    # 1. Subtle 1px Bottom/Right Pile Shadow so carpet grounds naturally on floor
    c.hline(5, 59, 44, pal.c("ink", 1))
    c.vline(59, 6, 43, pal.c("pavement", 1))

    # 2. Knotted Cream-and-Gold Silk Tassel Fringes on Left (x=2..4) & Right (x=59..61)
    for y in range(5, 43):
        if (y - 5) % 2 == 0:
            # Cream & gold knotted tassel strands
            c.rc(2, y, "cream", 5)
            c.rc(3, y, "gold", 6)
            c.rc(4, y, "gold", 4)

            c.rc(59, y, "gold", 4)
            c.rc(60, y, "cream", 5)
            c.rc(61, y, "cream", 3)
        else:
            # Soft gap strand every alternate row for crisp individual tassels
            c.rc(4, y, "cream", 3)
            c.rc(59, y, "cream", 2)

    # 3. Outer Carpet Binding & Gold-Crimson Celestial Scroll Border (x=5..58, y=4..43)
    for y in range(4, 44):
        for x in range(5, 59):
            # Subtle woven pile grain hash
            weave = 1 if ((x + y) % 2 == 0 and dhash(x, y, 131) > 150) else 0

            # 1px dark sapphire binding edge + 1px front pile thickness at y=43
            if y == 43:
                c.rc(x, y, "navy", 0)
                continue
            if x in (5, 58) or y == 4:
                c.rc(x, y, "navy", 1 if y == 4 or x == 5 else 0)
                continue

            # Outer & Inner Gold Guard Stripes
            in_outer_gold = x in (6, 57) or y in (5, 42)
            in_inner_gold = (10 <= x <= 53 and y in (9, 38)) or (
                9 <= y <= 38 and x in (10, 53)
            )
            if in_outer_gold:
                c.rc(x, y, "gold", 6 - weave if (x + y < 56) else 5 - weave)
                continue
            if in_inner_gold:
                c.rc(x, y, "gold", 5 - weave)
                continue

            # Crimson-Burgundy & Gold Greek-Wave Border Band (between outer & inner gold)
            if x < 10 or x > 53 or y < 9 or y > 38:
                motif = ((x // 2) + (y // 2)) % 3 == 0
                if motif:
                    c.rc(x, y, "gold", 5 - weave)
                else:
                    c.rc(x, y, "maple", 3 + weave)
                continue

            # Main Woven Royal-Sapphire Field (x=11..52, y=10..37)
            base_sapphire = 2 if (14 <= x <= 49 and 12 <= y <= 35) else 1
            if (x + y * 3) % 7 == 0 and dhash(x, y, 149) > 165:
                c.rc(x, y, "blue", 2)
            else:
                c.rc(x, y, "navy", base_sapphire + weave)

    # 4. Corner Star Rosettes (4 border corners) & Inner Astrolabe Quadrant Arcs
    corner_centers = [(8, 7), (55, 7), (8, 40), (55, 40)]
    for ccx, ccy in corner_centers:
        c.fill_rect(ccx - 1, ccy - 1, ccx + 1, ccy + 1, pal.c("blue", 3))
        c.rc(ccx, ccy, "gold", 7)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.rc(ccx + dx, ccy + dy, "gold", 5)

    # Delicate golden astrolabe corner arcs & twinkling stars in sapphire field
    field_corners = [(11, 10), (52, 10), (11, 37), (52, 37)]
    for fcx, fcy in field_corners:
        for y in range(11, 37):
            for x in range(12, 52):
                d = math.hypot((x - fcx) / 7.5, (y - fcy) / 5.5)
                if 0.88 <= d <= 1.06:
                    c.rc(x, y, "gold", 5)
                elif d < 0.88 and (x + y) % 3 == 0:
                    c.rc(x, y, "blue", 3)

    # Constellation star twinkles on royal-sapphire field
    stars = [
        (17, 15), (21, 12), (42, 12), (46, 15),
        (15, 23), (48, 24), (17, 32), (22, 35), (41, 35), (46, 32),
    ]
    for sx, sy in stars:
        c.rc(sx, sy, "gold", 7)
        c.rc(sx - 1, sy, "blue", 4)
        c.rc(sx + 1, sy, "blue", 4)

    # 5. Foreshortened 3/4 Sun-and-Compass Central Medallion (cx=31.5, cy=23.5, rx=15, ry=11)
    cx, cy = 31.5, 23.5
    for y in range(11, 37):
        for x in range(15, 49):
            nx = (x - cx) / 15.0
            ny = (y - cy) / 10.8
            r = math.hypot(nx, ny)
            if r > 1.04:
                continue
            if r >= 0.93:
                # Outer burnished gold compass bezel ring with degree ticks
                deg_tick = (int(math.degrees(math.atan2(ny, nx))) % 30) < 8
                c.rc(x, y, "gold", 7 if deg_tick else 5)
            elif r >= 0.78:
                # Celeste-azure zodiac/degree band
                c.rc(x, y, "blue", 4 if (x + y) % 2 == 0 else 3)
            elif r >= 0.68:
                # Ivory-cream inner ring
                c.rc(x, y, "cream", 5)
            else:
                # Deep midnight-sapphire compass rose backdrop
                c.rc(x, y, "navy", 1 if (x + y) % 2 == 0 else 2)

    # 4 Intercardinal Celeste-Silver Compass Points (NE, NW, SE, SW)
    for sx_dir in (-1, 1):
        for sy_dir in (-1, 1):
            for step in range(1, 8):
                px = int(round(cx + sx_dir * step * 1.15))
                py = int(round(cy + sy_dir * step * 0.82))
                c.rc(px, py, "white", 6 if step < 5 else 4)
                c.rc(px - sx_dir, py, "blue", 5)

    # 4 Split-Shaded Golden Cardinal Compass Points (N, S, E, W — unbroken integer steps)
    # North & South vertical cardinal needles (y=13..34 around x=31..32)
    for dy in range(1, 11):
        half_w = 2 if dy <= 4 else (1 if dy <= 8 else 0)
        ny_up = 23 - dy
        ny_dn = 24 + dy
        for dx in range(-half_w, half_w + 1):
            c.rc(31 + dx, ny_up, "gold", 7 if dx <= 0 else 4)
            c.rc(32 + dx, ny_dn, "gold", 6 if dx < 0 else 3)

    # West & East horizontal cardinal needles (x=17..46 around y=23..24)
    for dx_step in range(1, 15):
        half_h = 2 if dx_step <= 5 else (1 if dx_step <= 11 else 0)
        wx = 31 - dx_step
        ex = 32 + dx_step
        for dy in range(-half_h, half_h + 1):
            c.rc(wx, 23 + dy, "gold", 7 if dy <= 0 else 4)
            c.rc(ex, 24 + dy, "gold", 6 if dy < 0 else 3)

    # 8 Golden Sunburst Flame Rays radiating around central Sun Core
    sun_rays = [
        (26, 20), (37, 20), (26, 27), (37, 27),
        (25, 22), (38, 22), (25, 25), (38, 25),
    ]
    for rx_pt, ry_pt in sun_rays:
        c.rc(rx_pt, ry_pt, "orange", 5)

    # Central Radiant Golden Sunburst Core (foreshortened rx=4.4, ry=3.4)
    for y in range(20, 28):
        for x in range(27, 37):
            sr = math.hypot((x - cx) / 4.4, (y - cy) / 3.4)
            if sr <= 1.0:
                if sr < 0.42:
                    c.rc(x, y, "white", 6)
                elif sr < 0.72:
                    c.rc(x, y, "gold", 7)
                else:
                    c.rc(x, y, "orange", 4 if (x > cx and y > cy) else 5)

    # Subtle outer celeste-silk binding corner stitches & cardinal collar gems
    for bx, by in ((6, 5), (57, 5), (6, 42), (57, 42)):
        c.rc(bx, by, "gold", 7)

    # Four celeste-cyan aether jewel pips marking N/S/E/W bezel tips
    for gx, gy in ((31, 12), (32, 35), (16, 23), (47, 24)):
        c.rc(gx, gy, "aether", 5)
        if gx in (31, 32):
            c.rc(gx + 1 if gx == 31 else gx - 1, gy, "gold", 6)
        else:
            c.rc(gx, gy + 1 if gy == 23 else gy - 1, "gold", 6)

    return c


# ---------------------------------------------------------------------------
# Strict Verification & Batch Runner
# ---------------------------------------------------------------------------

SPRITE_BUILDERS: Sequence[
    Tuple[str, Tuple[int, int], Callable[[PaletteBank], PixelCanvas]]
] = [
    ("si-f18-in-cloud-canopy-bed.png", (48, 64), build_cloud_canopy_bed),
    ("si-f18-in-crew-hammock-bunk.png", (48, 48), build_crew_hammock_bunk),
    ("si-f18-in-scroll-bookshelf.png", (64, 48), build_scroll_bookshelf),
    ("si-f18-in-alchemist-crystal-bench.png", (64, 48), build_alchemist_crystal_bench),
    ("si-f18-in-guild-reception-desk.png", (80, 48), build_guild_reception_desk),
    ("si-f18-in-celestial-rug.png", (64, 48), build_celestial_rug),
]


def verify_image_strict(img: Image.Image, pal: PaletteBank, name: str) -> None:
    if img.mode != "RGBA":
        raise AssertionError(f"{name}: expected RGBA mode, got {img.mode}")
    w, h = img.size
    if w % 16 != 0 or h % 16 != 0:
        raise AssertionError(f"{name}: dimensions {w}x{h} not multiples of 16")

    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    raw_bytes = img.tobytes()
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
            f"{name} failed strict check: pv={pv}, av={av}, "
            f"pure_black={pure_black}, opaque={opaque}"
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
            img_x4 = img.resize(
                (img.width * 4, img.height * 4), Image.Resampling.NEAREST
            )
            x4_name = (
                f"{Path(filename).stem}-x4.png"
                if x4_dir.resolve() == out_dir.resolve()
                else filename
            )
            img_x4.save(x4_dir / x4_name, format="PNG")

        print(f"[F12 OK] {filename:38s} {img.width:2d}x{img.height:2d} -> {dest}")

    return written


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate F12 Sky-Island Indoor Furniture B (6 Gold Standard sprites)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Output directory for 1x PNGs",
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
