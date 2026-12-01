#!/usr/bin/env python3
"""Gold Standard G03 generator for farm-valley Wave 1+2 Signature Buildings B, Creek Bridge & Sign Overlay.

Produces ONLY these 5 handcrafted 3/4 pixel-art sprites locked to farm-valley.json:
  1. fm-bld-glass-greenhouse.png    (7x6 = 112x96 px)
  2. fm-bld-farmers-market-hall.png (7x6 = 112x96 px — universal Harvest Pictogram Trio fascia sign)
  3. fm-bld-winery-brewery.png      (7x6 = 112x96 px)
  4. fm-str-creek-wood-bridge.png   (5x3 =  80x48 px)
  5. fm-sign-ko-farmers-market.png  (5x1 =  80x16 px — modular Korean '직판장' signboard overlay)

Art standards:
  - Material-colored [0] ramp contours (zero pure-black rectangular boxes)
  - Binary alpha (0 or 255), zero palette violations against palettes/farm-valley.json
  - True 3/4 roof planes (30-40% height), sculpted eave shadows, centered bottom entrances,
    and rich interior botanicals / farm produce visible through glass & display bays.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Iterable, Mapping, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _hex_to_rgba(h: str) -> Color:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Locked ramp lookup backed by farm-valley.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {
            name: [_hex_to_rgba(hx) for hx in cols]
            for name, cols in raw["ramps"].items()
        }

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        if idx < 0:
            return arr[0]
        if idx >= len(arr):
            return arr[-1]
        return arr[idx]


class PixelCanvas:
    """Deterministic binary-alpha pixel canvas with crisp 3/4 drawing helpers."""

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
        xa = max(0, xa)
        xb = min(self.w - 1, xb)
        for x in range(xa, xb + 1):
            self.px_access[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        ya = max(0, ya)
        yb = min(self.h - 1, yb)
        for y in range(ya, yb + 1):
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
                if ch == "." or ch == " ":
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.px(ox + dx, y, col)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


def _hash2(x: int, y: int, seed: int = 0) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return (n ^ (n >> 16)) & 0xFFFF


# ==============================================================================
# 1. fm-bld-glass-greenhouse.png (7x6 = 112x96 px)
#    Authentic 3/4 Victorian white-painted iron & sky-glass conservatory
# ==============================================================================


def _draw_greenhouse_pot_plant(
    cv: PixelCanvas,
    ox: int,
    oy: int,
    variant: str,
) -> None:
    """Handcrafted interior botanical vignette visible behind conservatory glass."""
    cmap = {
        "p": cv.c("brick", 1),
        "P": cv.c("brick", 3),
        "q": cv.c("brick", 4),
        "s": cv.c("cedar", 3),
        "S": cv.c("cedar", 5),
        "d": cv.c("foliage", 1),
        "f": cv.c("foliage", 2),
        "F": cv.c("foliage", 3),
        "g": cv.c("foliage", 4),
        "G": cv.c("foliage", 5),
        "l": cv.c("foliage", 6),
        "m": cv.c("green", 3),
        "M": cv.c("green", 4),
        "r": cv.c("red", 2),
        "R": cv.c("red", 4),
        "h": cv.c("red", 5),
        "o": cv.c("orange", 4),
        "y": cv.c("yellow", 3),
        "Y": cv.c("yellow", 5),
        "k": cv.c("pink", 3),
        "K": cv.c("pink", 5),
    }
    if variant == "tomato_tall":
        rows = [
            "...sS..",
            "..fgGs.",
            ".fGRhf.",
            ".dgRsgd",
            "..fFsGf",
            ".fgsoRf",
            "dfRhsGd",
            ".fFsfg.",
            "..dfFd.",
            ".qPPPp.",
            "..PPp..",
            "..PPp..",
        ]
    elif variant == "fern_marigold":
        rows = [
            "..mM...m..",
            ".mGMf.fMm.",
            "fGmFfdfMGf",
            ".dfyYfgYd.",
            "fGgFYfdYgf",
            ".dfFfgFfd.",
            "..fGggFf..",
            "..qPPPPp..",
            "...PPPp...",
            "...PPPp...",
        ]
    elif variant == "orchid_rose":
        rows = [
            "...kK.kK..",
            "..kKfkKk..",
            ".fgFkkFgf.",
            "..dkKfgd..",
            ".fGYfFkKf.",
            "dfgFfdfgfd",
            ".dfFggFfd.",
            "..qPPPPp..",
            "...PPPp...",
            "...PPPp...",
        ]
    elif variant == "pepper_tomato":
        rows = [
            "...sfG...",
            "..fGYsGf.",
            ".dgYsfRhd",
            ".fFsofgRf",
            "dgRhsFfgd",
            ".dfFsgFd.",
            "..fGsfGf.",
            "..qPPPPp.",
            "...PPPp..",
            "...PPPp..",
        ]
    elif variant == "emerald_fern":
        rows = [
            "..Mm..mM..",
            ".mGMffMGm.",
            "mGmfFFfmGm",
            ".dfGllGfd.",
            "fGmFffFmGf",
            "dfFgmMmgfd",
            "..dfFFfd..",
            "..qPPPPp..",
            "...PPPp...",
            "...PPPp...",
        ]
    else:  # sunflower_lupine
        rows = [
            "..yY..Yy.",
            ".yYoyyYoy",
            "..fGffGf.",
            ".fGYffGYf",
            ".dgFffFgd",
            "..fGggGf.",
            ".dfFggFfd",
            "..qPPPPp.",
            "...PPPp..",
            "...PPPp..",
        ]
    cv.stamp(ox, oy, rows, cmap)


def _draw_hanging_fern_basket(cv: PixelCanvas, cx: int, ty: int) -> None:
    """Suspended wire-and-cedar basket with trailing fronds under glass rafters."""
    cv.vline(cx, ty, ty + 2, cv.c("steel", 2))
    cv.px(cx - 1, ty + 2, cv.c("steel", 3))
    cv.px(cx + 1, ty + 2, cv.c("steel", 3))
    cmap = {
        "c": cv.c("cedar", 2),
        "C": cv.c("cedar", 4),
        "d": cv.c("foliage", 1),
        "f": cv.c("foliage", 3),
        "g": cv.c("foliage", 4),
        "G": cv.c("foliage", 5),
        "r": cv.c("red", 4),
        "y": cv.c("yellow", 5),
    }
    rows = [
        ".fGgGf.",
        "fgGrGgf",
        "dfyfgfd",
        ".CCcCC.",
        "..ccc..",
        ".f...f.",
    ]
    cv.stamp(cx - 3, ty + 3, rows, cmap)


def build_glass_greenhouse(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(112, 96, pal)

    # ------------------------------------------------------------------
    # Ground contact shadow (material-toned pavement/asphalt, no #000000)
    # ------------------------------------------------------------------
    cv.rect(2, 90, 109, 93, cv.c("pavement", 0))
    cv.rect(4, 93, 107, 94, cv.c("asphalt", 0))
    cv.rect(35, 92, 76, 95, cv.c("asphalt", 0))

    # ------------------------------------------------------------------
    # 1. Victorian Wrought-Iron Roof Ridge & Filigree Cresting (y=3..11)
    #    Spans x=7..104 so cells (0,0) and (6,0) contain crisp finials!
    # ------------------------------------------------------------------
    # End spire finials at x=8 and x=103
    for sx in (8, 103):
        cv.vline(sx, 2, 9, cv.c("coolwhite", 0))
        cv.vline(sx, 3, 8, cv.c("white", 6))
        cv.px(sx - 1, 5, cv.c("coolwhite", 4))
        cv.px(sx + 1, 5, cv.c("coolwhite", 2))
        cv.px(sx - 1, 8, cv.c("coolwhite", 1))
        cv.px(sx + 1, 8, cv.c("coolwhite", 1))

    # Repeating Victorian iron cresting loops along ridge (x=10..101)
    cv.hline(8, 103, 9, cv.c("coolwhite", 0))
    for x in range(11, 101, 6):
        # Trefoil finial
        cv.px(x + 2, 4, cv.c("coolwhite", 1))
        cv.px(x + 2, 5, cv.c("white", 6))
        cv.px(x + 1, 6, cv.c("white", 5))
        cv.px(x + 2, 6, cv.c("coolwhite", 4))
        cv.px(x + 3, 6, cv.c("coolwhite", 2))
        cv.px(x, 7, cv.c("coolwhite", 3))
        cv.px(x + 4, 7, cv.c("coolwhite", 1))
        cv.vline(x + 2, 7, 8, cv.c("white", 5))
        cv.px(x + 5, 8, cv.c("coolwhite", 2))

    # Molded iron ridge beam (y=9..11)
    cv.hline(7, 104, 9, cv.c("coolwhite", 0))
    cv.hline(8, 103, 10, cv.c("white", 6))
    cv.hline(8, 103, 11, cv.c("coolwhite", 3))
    cv.px(7, 10, cv.c("coolwhite", 0))
    cv.px(104, 10, cv.c("coolwhite", 0))
    cv.px(7, 11, cv.c("coolwhite", 0))
    cv.px(104, 11, cv.c("coolwhite", 0))

    # ------------------------------------------------------------------
    # 2. Sloped 3/4 Sky-Glass Conservatory Roof (y=12..46, 36% height)
    #    Tapers gracefully from x=8..103 at y=12 out to x=3..108 at y=45
    # ------------------------------------------------------------------
    def roof_bounds(y: int) -> tuple[int, int]:
        t = (y - 12) / 33.0
        inset = int(round(5 * (1.0 - t)))
        return (3 + inset, 108 - inset)

    # Base sky-glass & greenhouse foliage canopy visible through roof glass
    for y in range(12, 46):
        lx, rx = roof_bounds(y)
        # Outer iron edge contours
        cv.px(lx - 1, y, cv.c("coolwhite", 0))
        cv.px(rx + 1, y, cv.c("coolwhite", 0))
        cv.px(lx, y, cv.c("white", 5))
        cv.px(lx + 1, y, cv.c("coolwhite", 3))
        cv.px(rx - 1, y, cv.c("white", 4))
        cv.px(rx, y, cv.c("coolwhite", 1))

        for x in range(lx + 2, rx - 1):
            # Upper roof reflects cool morning sky; mid/lower reveals lush indoor plants
            if y < 20:
                base = cv.c("glass", 4 if (x + y) % 7 < 4 else 3)
            elif y < 27:
                base = cv.c("teal", 3 if (x * 3 + y) % 5 < 3 else 2)
            else:
                # Soft glass-filtered botanical canopy mounds (no vertical barcode stripes!)
                canopy_wave = int(
                    3.0 * math.sin(x * 0.24) + 2.0 * math.cos(x * 0.53)
                )
                if y >= 30 + canopy_wave:
                    h = _hash2(x // 2, y // 2, 17) % 12
                    if h == 0 and y >= 34:
                        # Ripening tomato / blossom glint seen dimly under glass
                        base = cv.c("red", 3) if (x % 19 < 9) else cv.c("yellow", 4)
                    elif h < 4:
                        base = cv.c("midori", 4)
                    elif h < 8:
                        base = cv.c("teal", 2)
                    else:
                        base = cv.c("midori", 3)
                else:
                    base = cv.c("glass", 3 if y < 31 else 2)
            cv.px(x, y, base)

    # Distinct greenhouse plant crowns seen under the lower roof panes (y=26..44)
    roof_crowns = [
        (13, 33, "tomato"),
        (24, 31, "fern"),
        (35, 34, "flower"),
        (76, 34, "flower"),
        (87, 31, "tomato"),
        (98, 33, "fern"),
    ]
    for cx, cy, kind in roof_crowns:
        for dy in range(-5, 7):
            for dx in range(-5, 6):
                if dx * dx + dy * dy * 2 <= 28:
                    px_x, px_y = cx + dx, cy + dy
                    if 14 <= px_y <= 44:
                        shade = 5 if (dx + dy < -3) else (4 if (dx + dy < 0) else (3 if dx + dy < 3 else 2))
                        col = cv.c("midori", shade)
                        if kind == "tomato" and (dx, dy) in ((-2, 1), (-1, 1), (2, 0), (0, 3), (1, 3)):
                            col = cv.c("red", 4 if dx <= 0 else 3)
                        elif kind == "flower" and (dx, dy) in ((-2, -1), (2, 1), (-1, 2), (1, -2)):
                            col = cv.c("yellow", 5 if dy < 0 else 4)
                        elif kind == "fern" and (dx + dy) < -2:
                            col = cv.c("teal", 4)
                        cv.px(px_x, px_y, col)

    # Diagonal sky specular reflections across glass panes (broken organically)
    specular_bands = [
        (18, 13, 12, 2),
        (38, 13, 16, 2),
        (66, 14, 15, 2),
        (90, 13, 14, 2),
        (29, 25, 11, 1),
        (83, 24, 12, 1),
    ]
    for sx, sy, length, width in specular_bands:
        for step in range(length):
            rx_p = sx - step
            ry_p = sy + step
            lx_b, rx_b = roof_bounds(ry_p)
            if lx_b + 3 <= rx_p <= rx_b - 3 and 12 <= ry_p <= 44:
                cv.px(rx_p, ry_p, cv.c("glass", 6))
                if width > 1 and rx_p + 1 <= rx_b - 3:
                    cv.px(rx_p + 1, ry_p, cv.c("glass", 5))

    # Horizontal purlin glazing bars across the 3/4 roof (y=22, y=33)
    for py in (22, 33):
        lx, rx = roof_bounds(py)
        cv.hline(lx + 1, rx - 1, py, cv.c("white", 5))
        cv.hline(lx + 1, rx - 1, py + 1, cv.c("coolwhite", 2))
        cv.hline(lx + 2, rx - 2, py + 2, cv.c("glass", 1))

    # Sloped vertical rafters (perspective-fanned from ridge to eaves)
    rafter_tops = [21, 35, 49, 62, 76, 90]
    rafter_bots = [18, 33, 48, 63, 78, 93]
    for xt, xb in zip(rafter_tops, rafter_bots):
        for y in range(12, 46):
            t = (y - 12) / 33.0
            rx_f = int(round(xt + (xb - xt) * t))
            cv.px(rx_f - 1, y, cv.c("coolwhite", 1))
            cv.px(rx_f, y, cv.c("white", 6 if y < 28 else 5))
            cv.px(rx_f + 1, y, cv.c("coolwhite", 2))

    # Propped-open Victorian roof vent skylights in Bays 1 and 4 (y=13..21)
    for vx0, vx1 in ((22, 33), (78, 89)):
        # Cast shadow under open vent flap
        cv.rect(vx0, 20, vx1, 22, cv.c("glass", 0))
        cv.rect(vx0, 13, vx1, 19, cv.c("glass", 5))
        cv.rect(vx0 + 2, 15, vx1 - 2, 18, cv.c("glass", 4))
        cv.hline(vx0 + 2, vx1 - 3, 15, cv.c("glass", 6))
        cv.frame(vx0, 13, vx1, 19, cv.c("white", 6))
        cv.hline(vx0, vx1, 19, cv.c("coolwhite", 2))
        cv.px(vx0, 20, cv.c("coolwhite", 0))
        cv.px(vx1, 20, cv.c("coolwhite", 0))

    # ------------------------------------------------------------------
    # 3. Central Projecting Victorian Gable Pediment (x=34..77, y=21..48)
    # ------------------------------------------------------------------
    apex_x, apex_y = 55, 21
    for y in range(apex_y, 47):
        dy = y - apex_y
        half = int(round(dy * 0.84))
        gx0 = apex_x - half
        gx1 = apex_x + 1 + half
        # Outer dark iron contour + bright painted bargeboard
        cv.px(gx0 - 2, y, cv.c("coolwhite", 0))
        cv.px(gx0 - 1, y, cv.c("white", 6))
        cv.px(gx0, y, cv.c("coolwhite", 3))
        cv.px(gx1, y, cv.c("coolwhite", 3))
        cv.px(gx1 + 1, y, cv.c("white", 5))
        cv.px(gx1 + 2, y, cv.c("coolwhite", 0))
        # Cast shadow on main roof immediately beside pediment
        if y >= 25:
            cv.px(gx1 + 3, y, cv.c("glass", 1))
        # Pediment glass interior
        for x in range(gx0 + 1, gx1):
            col = cv.c("glass", 3 if (x + y) % 6 else 4)
            if (x + y) in (84, 85, 92):
                col = cv.c("glass", 6)
            cv.px(x, y, col)
        # Central vertical king-mullion inside gable
        if y >= apex_y + 2:
            cv.px(apex_x, y, cv.c("white", 6))
            cv.px(apex_x + 1, y, cv.c("coolwhite", 3))

    # Ornate finial atop central gable apex + crisp symmetric rose-window medallion
    cv.vline(apex_x, 16, 21, cv.c("white", 6))
    cv.vline(apex_x + 1, 17, 21, cv.c("coolwhite", 2))
    cv.px(apex_x - 1, 18, cv.c("white", 5))
    cv.px(apex_x + 2, 18, cv.c("coolwhite", 2))
    cv.px(apex_x, 15, cv.c("coolwhite", 0))
    rose_cmap = {
        "W": cv.c("white", 6),
        "w": cv.c("coolwhite", 3),
        "g": cv.c("glass", 5),
        "t": cv.c("teal", 3),
    }
    cv.stamp(
        51,
        32,
        [
            "...WWWW...",
            ".WWgtggWW.",
            "WgtWWWWtgW",
            "WgWttttWgW",
            "WwWtWWtWwW",
            "WwWtWWtWwW",
            "WgWttttWgW",
            "WgtWWWWtgW",
            ".WWwttwWW.",
            "...wwww...",
        ],
        rose_cmap,
    )

    # ------------------------------------------------------------------
    # 4. Eave Gutter Cornice & Deep Eave Shadow (y=46..50)
    # ------------------------------------------------------------------
    cv.hline(2, 109, 46, cv.c("coolwhite", 0))
    cv.hline(2, 109, 47, cv.c("white", 6))
    cv.hline(2, 109, 48, cv.c("coolwhite", 3))
    # Dentil molding accents every 4px
    for x in range(4, 108, 4):
        cv.px(x, 48, cv.c("white", 5))
        cv.px(x + 2, 48, cv.c("coolwhite", 1))
    cv.hline(3, 108, 49, cv.c("coolwhite", 0))
    cv.px(2, 47, cv.c("coolwhite", 0))
    cv.px(109, 47, cv.c("coolwhite", 0))
    cv.px(2, 48, cv.c("coolwhite", 0))
    cv.px(109, 48, cv.c("coolwhite", 0))

    # ------------------------------------------------------------------
    # 5. Front Glass Curtain Wall & Rich Interior Botanicals (y=50..78)
    #    Left wing: x=4..36, Center Vestibule: x=37..74, Right wing: x=75..107
    # ------------------------------------------------------------------
    # Deep greenhouse interior backdrop behind left and right glass bays
    for wx0, wx1 in ((7, 36), (75, 104)):
        cv.rect(wx0, 50, wx1, 78, cv.c("glass", 0))
        # Eave shadow band at top + subtle backlit glass-house depth
        cv.rect(wx0, 52, wx1, 61, cv.c("glass", 1))
        cv.rect(wx0, 62, wx1, 69, cv.c("teal", 0))
        # Distant warm cedar greenhouse shelving / trellises inside
        cv.hline(wx0, wx1, 58, cv.c("glass", 2))
        # Foreground cedar potting bench visible through glass (y=70..73)
        cv.hline(wx0, wx1, 70, cv.c("cedar", 5))
        cv.hline(wx0, wx1, 71, cv.c("cedar", 3))
        cv.hline(wx0, wx1, 72, cv.c("wood", 2))
        cv.hline(wx0, wx1, 73, cv.c("wood", 0))
        # Under-bench terracotta pot storage silhouettes
        for px_pot in range(wx0 + 3, wx1 - 3, 9):
            cv.rect(px_pot, 75, px_pot + 3, 78, cv.c("brick", 2))
            cv.hline(px_pot, px_pot + 3, 75, cv.c("brick", 3))

    # Hanging fern baskets & tall staked greenhouse vines in upper window bays
    _draw_hanging_fern_basket(cv, 21, 50)
    _draw_hanging_fern_basket(cv, 90, 50)
    for tx_v, has_red in ((11, True), (31, False), (80, True), (100, False)):
        cv.vline(tx_v, 52, 62, cv.c("cedar", 3))
        for vy_l in (54, 57, 60):
            cv.px(tx_v - 1, vy_l, cv.c("foliage", 4))
            cv.px(tx_v + 1, vy_l + 1, cv.c("foliage", 3))
            cv.px(tx_v - 2, vy_l + 1, cv.c("foliage", 2))
        if has_red:
            cv.px(tx_v + 1, 55, cv.c("red", 4))
            cv.px(tx_v - 1, 58, cv.c("red", 5))
        else:
            cv.px(tx_v + 1, 55, cv.c("yellow", 5))
            cv.px(tx_v - 1, 58, cv.c("pink", 4))

    # Lush potted tomatoes, ferns, orchids, peppers & flowers on benches!
    _draw_greenhouse_pot_plant(cv, 8, 59, "tomato_tall")
    _draw_greenhouse_pot_plant(cv, 17, 61, "fern_marigold")
    _draw_greenhouse_pot_plant(cv, 27, 61, "orchid_rose")
    _draw_greenhouse_pot_plant(cv, 76, 61, "pepper_tomato")
    _draw_greenhouse_pot_plant(cv, 86, 61, "emerald_fern")
    _draw_greenhouse_pot_plant(cv, 96, 61, "sunflower_lupine")

    # Subtle glass specular reflections across front panes (drawn OVER plants!)
    front_glints = [
        (13, 53, 5),
        (24, 54, 6),
        (34, 53, 5),
        (82, 53, 6),
        (93, 54, 5),
        (102, 53, 5),
    ]
    for gx, gy, glen in front_glints:
        for i in range(glen):
            cv.px(gx - i, gy + i, cv.c("glass", 6 if i < 3 else 5))

    # Horizontal Victorian window muntin bar (y=63..64) + arched spandrel corners
    for wx0, wx1 in ((7, 36), (75, 104)):
        cv.hline(wx0, wx1, 63, cv.c("white", 5))
        cv.hline(wx0, wx1, 64, cv.c("coolwhite", 2))
        cv.hline(wx0, wx1, 50, cv.c("coolwhite", 1))
        cv.hline(wx0, wx1, 51, cv.c("white", 5))

    # Fluted cast-iron corner pilasters (x=4..6 and x=105..107)
    for px0 in (4, 105):
        cv.vline(px0, 50, 79, cv.c("coolwhite", 0))
        cv.vline(px0 + 1, 50, 79, cv.c("white", 6))
        cv.vline(px0 + 2, 50, 79, cv.c("coolwhite", 3))
    cv.vline(3, 50, 91, cv.c("coolwhite", 0))
    cv.vline(108, 50, 91, cv.c("coolwhite", 0))

    # Intermediate cast-iron mullions + delicate Victorian corner brackets
    for mx in (16, 26, 85, 95):
        cv.vline(mx, 50, 78, cv.c("white", 6))
        cv.vline(mx + 1, 50, 78, cv.c("coolwhite", 2))
        # Arched Victorian iron spandrels at top of bays
        cv.px(mx - 1, 52, cv.c("coolwhite", 4))
        cv.px(mx - 2, 52, cv.c("coolwhite", 3))
        cv.px(mx - 1, 53, cv.c("coolwhite", 3))
        cv.px(mx + 2, 52, cv.c("coolwhite", 4))
        cv.px(mx + 3, 52, cv.c("coolwhite", 3))
        cv.px(mx + 2, 53, cv.c("coolwhite", 3))

    # ------------------------------------------------------------------
    # 6. Low Red-Brick Knee-Wall Base (y=79..91, left & right wings)
    # ------------------------------------------------------------------
    for wx0, wx1 in ((4, 36), (75, 107)):
        # Molded limestone sill cap (y=79..80)
        cv.hline(wx0, wx1, 79, cv.c("white", 6))
        cv.hline(wx0, wx1, 80, cv.c("coolwhite", 3))
        cv.hline(wx0, wx1, 81, cv.c("brick", 0))
        # Staggered Flemish-bond clay brick courses (y=82..90)
        for by_i, y in enumerate(range(82, 91)):
            course = by_i // 3
            row_in_course = by_i % 3
            offset = 3 if (course % 2 == 1) else 0
            for x in range(wx0, wx1 + 1):
                if row_in_course == 2:
                    # Subtle horizontal mortar shadow
                    col = cv.c("brick", 1 if (x + course) % 5 else 2)
                else:
                    joint = ((x + offset) % 6 == 0)
                    if joint:
                        col = cv.c("stone", 2 if row_in_course == 0 else 1)
                    else:
                        h = _hash2(x // 6, course, 31) % 5
                        shade = 4 if row_in_course == 0 else 3
                        if h == 0:
                            shade += 1
                        elif h == 4:
                            shade -= 1
                        col = cv.c("brick", shade)
                cv.px(x, y, col)
        cv.hline(wx0, wx1, 91, cv.c("brick", 0))

    # ------------------------------------------------------------------
    # 7. Central Double Glass Conservatory Door (x=37..74, y=49..93)
    #    Covers dx=2..3 (x=32..63) AND exact visual centerline (x=55..56)
    # ------------------------------------------------------------------
    # Outer fluted door-portal pilasters
    cv.rect(37, 49, 74, 90, cv.c("coolwhite", 0))
    for px0 in (38, 72):
        cv.vline(px0, 49, 90, cv.c("white", 6))
        cv.vline(px0 + 1, 49, 90, cv.c("coolwhite", 3))
    cv.hline(38, 73, 49, cv.c("white", 6))
    cv.hline(38, 73, 50, cv.c("coolwhite", 3))

    # Transom fanlight window above double doors (x=41..70, y=51..56)
    cv.rect(41, 51, 70, 56, cv.c("glass", 2))
    cv.rect(42, 52, 69, 55, cv.c("glass", 4))
    cv.hline(42, 69, 52, cv.c("glass", 5))
    for tx in (48, 55, 56, 63):
        cv.vline(tx, 51, 56, cv.c("white", 5))
    cv.hline(40, 71, 57, cv.c("white", 6))
    cv.hline(40, 71, 58, cv.c("coolwhite", 2))

    # Left door leaf (x=41..55) & Right door leaf (x=56..70), y=59..89
    cv.vline(55, 59, 89, cv.c("coolwhite", 1))
    cv.vline(56, 59, 89, cv.c("coolwhite", 0))
    for lx0, lx1, is_left in ((41, 54, True), (57, 70, False)):
        # Painted white door stiles & rails
        cv.rect(lx0, 59, lx1, 89, cv.c("white", 5))
        cv.vline(lx1, 59, 89, cv.c("coolwhite", 3))
        cv.hline(lx0, lx1, 89, cv.c("coolwhite", 2))

        # Upper glass panel (y=61..73) showing lush foliage & red blooms inside
        gx0, gx1 = lx0 + 2, lx1 - 2
        cv.frame(gx0 - 1, 60, gx1 + 1, 74, cv.c("coolwhite", 2))
        cv.rect(gx0, 61, gx1, 73, cv.c("glass", 1))
        cv.rect(gx0, 66, gx1, 73, cv.c("foliage", 2))
        cv.rect(gx0 + 1, 68, gx1 - 1, 73, cv.c("foliage", 3))
        cv.px(gx0 + 2, 67, cv.c("foliage", 4))
        cv.px(gx0 + 5, 69, cv.c("red", 4))
        cv.px(gx0 + 6, 70, cv.c("red", 3))
        cv.px(gx0 + 3, 71, cv.c("yellow", 5))
        # Diagonal glass reflection
        for s in range(5):
            cv.px(gx0 + 1 + s, 66 - s, cv.c("glass", 5 if s else 6))
        # Mid horizontal glazing muntin
        cv.hline(gx0, gx1, 67, cv.c("white", 5))

        # Lower raised wooden kick-panel (y=78..87)
        cv.frame(gx0, 78, gx1, 87, cv.c("coolwhite", 3))
        cv.rect(gx0 + 1, 79, gx1 - 1, 86, cv.c("coolwhite", 4))
        cv.hline(gx0 + 1, gx1 - 1, 79, cv.c("white", 6))

        # Brass lever handle
        hx = lx1 - 1 if is_left else lx0 + 1
        cv.px(hx, 75, cv.c("yellow", 5))
        cv.px(hx, 76, cv.c("yellow", 3))
        cv.px(hx + (-1 if is_left else 1), 75, cv.c("yellow", 4))

    # Wide 2-step dressed stone entrance threshold (x=36..75, y=90..94)
    cv.rect(36, 90, 75, 91, cv.c("stone", 5))
    cv.hline(36, 75, 90, cv.c("stone", 6))
    cv.rect(35, 92, 76, 93, cv.c("stone", 4))
    cv.hline(35, 76, 94, cv.c("stone", 0))
    for sx in (45, 55, 65):
        cv.vline(sx, 90, 91, cv.c("stone", 3))
        cv.vline(sx + 2, 92, 93, cv.c("stone", 2))

    # ------------------------------------------------------------------
    # 8. Foreground Garden Accents (flowerpots left, mint watering can right)
    # ------------------------------------------------------------------
    fg_cmap = {
        "o": cv.c("brick", 0),
        "p": cv.c("brick", 2),
        "P": cv.c("brick", 4),
        "q": cv.c("brick", 5),
        "d": cv.c("foliage", 1),
        "f": cv.c("foliage", 3),
        "G": cv.c("foliage", 5),
        "y": cv.c("yellow", 5),
        "k": cv.c("pink", 4),
        "r": cv.c("red", 4),
        "t": cv.c("teal", 1),
        "T": cv.c("teal", 3),
        "u": cv.c("teal", 5),
        "s": cv.c("steel", 4),
        "w": cv.c("straw", 2),
        "W": cv.c("straw", 4),
        "z": cv.c("straw", 5),
    }
    # Left terracotta pots with blooms
    cv.stamp(
        8,
        83,
        [
            ".fGf...fGf.",
            "fGyGf.fGkGf",
            ".dfd...drd.",
            "qPPPo.qPPPo",
            ".PPp...PPp.",
            ".ooo...ooo.",
        ],
        fg_cmap,
    )
    # Right mint-teal watering can + burlap potting sack
    cv.stamp(
        82,
        83,
        [
            "..ttt.....wWWw.",
            ".t...t...wWzzWw",
            "stuuTt..sWzzzzW",
            ".tTTTts..WWWWWW",
            ".tTTTt...wWWWWw",
            "..ttt.....wwww.",
        ],
        fg_cmap,
    )

    return cv.img


# ==============================================================================
# 2. fm-bld-farmers-market-hall.png (7x6 = 112x96 px)
#    Timber-framed country market hall with green shingle roof, 직판장 sign,
#    red-and-cream striped awning, and bountiful crates of farm produce
# ==============================================================================


HANGUL_JIK_PAN_JANG: dict[str, list[str]] = {
    "직": [
        "######.##",
        "..##...##",
        ".####..##",
        "##..##.##",
        "#....#.##",
        ".........",
        ".########",
        ".......##",
        ".......##",
        ".......##",
    ],
    "판": [
        "#####.##.",
        ".#.#..##.",
        ".#.#..###",
        ".#.#..##.",
        "#####.##.",
        ".........",
        ".##......",
        ".##......",
        ".##......",
        ".########",
    ],
    "장": [
        "#####.##.",
        "..#...##.",
        ".###..###",
        "#...#.##.",
        "#...#.##.",
        ".........",
        "..#####..",
        ".##...##.",
        ".##...##.",
        "..#####..",
    ],
}


def _draw_hangul_glyph(
    cv: PixelCanvas,
    ox: int,
    oy: int,
    rows: Sequence[str],
    fg: Color,
    shadow: Color,
) -> None:
    """Render crisp 9x10 Hangul glyph with 1px bottom-right drop shadow."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == "#":
                cv.px(ox + dx + 1, oy + dy + 1, shadow)
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == "#":
                cv.px(ox + dx, oy + dy, fg)


def _draw_farmers_market_sign_plate(
    cv: PixelCanvas,
    ox: int,
    oy: int,
    mode: str = "pictogram",
) -> None:
    """Draw the 5x1-tile (80x16px) Farmers' Market fascia signboard at slot (ox, oy).

    Board spans (ox+5 .. ox+74, oy+1 .. oy+15) with wrought-iron eave straps at oy+0,
    so every pixel fits 100% inside the 80x16 `signSlot` (`dx=1, dy=2, w=5, h=1`).
      - mode="pictogram": 100% language-universal Harvest Pictogram Trio
        (Glossy Red Apple + Brass Balance Scale + Golden Wheat Sheaf).
      - mode="ko": Modular Korean overlay ('직판장') + twin golden wheat flanking motifs.
    """
    # Forged iron eave suspension brackets at top of sign (oy+0 .. oy+1)
    for bx in (ox + 13, ox + 65):
        cv.px(bx, oy, cv.c("steel", 1))
        cv.px(bx + 1, oy, cv.c("steel", 4))

    # Outer dark walnut contour & warm sunlit cedar beveled molding (ox+5..ox+74, oy+1..oy+15)
    cv.rect(ox + 5, oy + 1, ox + 74, oy + 15, cv.c("wood", 0))
    cv.frame(ox + 6, oy + 2, ox + 73, oy + 14, cv.c("cedar", 5))
    cv.hline(ox + 6, ox + 73, oy + 14, cv.c("cedar", 3))
    cv.vline(ox + 73, oy + 2, oy + 14, cv.c("cedar", 3))

    # Recessed dark walnut sign board interior (ox+7..ox+72, oy+3..oy+13 -> 66x11 px)
    cv.rect(ox + 7, oy + 3, ox + 72, oy + 13, cv.c("darkwood", 0))
    cv.frame(ox + 7, oy + 3, ox + 72, oy + 13, cv.c("darkwood", 2))
    cv.hline(ox + 7, ox + 72, oy + 3, cv.c("darkwood", 1))

    # Brass corner rivets
    for rx_p, ry_p in (
        (ox + 8, oy + 4),
        (ox + 71, oy + 4),
        (ox + 8, oy + 12),
        (ox + 71, oy + 12),
    ):
        cv.px(rx_p, ry_p, cv.c("yellow", 5))

    cmap = {
        "k": cv.c("wood", 0),
        "s": cv.c("cedar", 4),
        "d": cv.c("foliage", 2),
        "g": cv.c("foliage", 4),
        "G": cv.c("foliage", 5),
        "q": cv.c("red", 1),
        "r": cv.c("red", 2),
        "R": cv.c("red", 4),
        "h": cv.c("red", 5),
        "z": cv.c("cream", 6),
        "c": cv.c("cream", 5),
        "o": cv.c("orange", 2),
        "O": cv.c("orange", 3),
        "y": cv.c("yellow", 3),
        "B": cv.c("yellow", 4),
        "Y": cv.c("yellow", 5),
        "w": cv.c("straw", 4),
        "W": cv.c("straw", 5),
        "m": cv.c("steel", 4),
    }

    if mode == "pictogram":
        # 1. Left Emblem (ox+11..ox+21, oy+4..oy+12): Glossy Red Harvest Apple
        cv.stamp(
            ox + 11,
            oy + 4,
            [
                "....sGG....",
                "...sGgd....",
                ".hhRRrRRq..",
                "hRzzRRRRrq.",
                "hRRRRRRRRqk",
                "rRRRRRRRRqk",
                ".rRRRRRRqk.",
                "..qrRrrqk..",
                "...kk.kk...",
            ],
            cmap,
        )

        # Ornamental brass diamond dividers flanking the center scale
        for dx_div in (ox + 25, ox + 54):
            cv.px(dx_div, oy + 7, cv.c("yellow", 3))
            cv.px(dx_div - 1, oy + 8, cv.c("yellow", 3))
            cv.px(dx_div, oy + 8, cv.c("yellow", 5))
            cv.px(dx_div + 1, oy + 8, cv.c("orange", 3))
            cv.px(dx_div, oy + 9, cv.c("yellow", 2))

        # 2. Center Emblem (ox+30..ox+49, oy+3..oy+12 -> 20x10 px): Brass Balance Scale
        cv.stamp(
            ox + 30,
            oy + 3,
            [
                ".........zY.........",
                "..Y.....BYOB.....Y..",
                ".YBYBBBBYzYBBBBBYBY.",
                "..o..m...YO...m..o..",
                "..m..m...YO...m..m..",
                ".m....m..YO..m....m.",
                ".m.hR.m..YO..m.YW.m.",
                "YBBBBBBY.YO.YBBBBBBY",
                ".oOOOOo.BYOB.oOOOOo.",
                ".......YBBBBY.......",
            ],
            cmap,
        )

        # 3. Right Emblem (ox+58..ox+68, oy+4..oy+12): Golden Wheat Sheaf
        cv.stamp(
            ox + 58,
            oy + 4,
            [
                "..Y..Y..Y..",
                ".WYy.Yy.yYW",
                ".YyB.YB.ByY",
                "..yYYBYYy..",
                "...hRRRq...",
                "...rRRRk...",
                "..yYWwwYy..",
                "..yw.ww.wy.",
                ".yw......wy",
            ],
            cmap,
        )
    elif mode == "ko":
        # Left & right tiny golden wheat flanking motifs (ox+10..ox+16 and ox+63..ox+69, oy+4..oy+11)
        wheat_mini = [
            ".Y.Y.Y.",
            "Yy.Y.yY",
            ".yYYYB.",
            "..hRr..",
            "..rRk..",
            ".yYwYy.",
            ".yw.wy.",
            "yw...wy",
        ]
        cv.stamp(ox + 10, oy + 4, wheat_mini, cmap)
        cv.stamp(ox + 63, oy + 4, wheat_mini, cmap)

        # Crisp 9x10 Hangul syllables '직판장' centered across ox+21..ox+57, oy+3..oy+12
        _draw_hangul_glyph(
            cv, ox + 21, oy + 3, HANGUL_JIK_PAN_JANG["직"], cv.c("cream", 6), cv.c("wood", 0)
        )
        _draw_hangul_glyph(
            cv, ox + 35, oy + 3, HANGUL_JIK_PAN_JANG["판"], cv.c("cream", 6), cv.c("wood", 0)
        )
        _draw_hangul_glyph(
            cv, ox + 49, oy + 3, HANGUL_JIK_PAN_JANG["장"], cv.c("cream", 6), cv.c("wood", 0)
        )
    else:
        raise ValueError(f"Unknown signboard mode: {mode}")


def _draw_produce_crate(
    cv: PixelCanvas,
    ox: int,
    oy: int,
    kind: str,
) -> None:
    """Draw a slanted 10x13 wooden market crate brimming with recognizable produce."""
    # Crate outer timber box (ox..ox+9, oy+5..oy+12)
    cv.rect(ox, oy + 5, ox + 9, oy + 12, cv.c("wood", 0))
    cv.rect(ox + 1, oy + 6, ox + 8, oy + 11, cv.c("cedar", 3))
    cv.hline(ox + 1, ox + 8, oy + 6, cv.c("cedar", 5))
    cv.hline(ox + 1, ox + 8, oy + 9, cv.c("wood", 2))
    # Tiny cream price card pinned on front slat
    cv.rect(ox + 3, oy + 10, ox + 6, oy + 11, cv.c("cream", 6))
    cv.px(ox + 4, oy + 10, cv.c("wood", 2))

    cmap = {
        "r": cv.c("red", 1),
        "R": cv.c("red", 3),
        "h": cv.c("red", 5),
        "y": cv.c("yellow", 2),
        "Y": cv.c("yellow", 4),
        "z": cv.c("yellow", 5),
        "o": cv.c("orange", 1),
        "O": cv.c("orange", 3),
        "p": cv.c("orange", 5),
        "d": cv.c("foliage", 1),
        "f": cv.c("foliage", 3),
        "g": cv.c("foliage", 4),
        "G": cv.c("foliage", 5),
        "l": cv.c("foliage", 6),
        "m": cv.c("green", 3),
        "M": cv.c("green", 5),
        "c": cv.c("cream", 4),
        "C": cv.c("cream", 6),
        "w": cv.c("wood", 1),
    }
    if kind == "apples":
        rows = [
            "..g..g....",
            ".hRRhRRh..",
            "hRRrRRhRr.",
            "rRrhRRrRRh",
            ".rRhrRhrRr",
            "hRRrRRhRRr",
        ]
    elif kind == "pumpkins":
        rows = [
            "..f...f...",
            ".pOp.pOp..",
            "pOpOpOpOp.",
            "OoOoOoOoOp",
            ".oOofpOpO.",
            "pOpOpOpOo.",
        ]
    elif kind == "cabbages":
        rows = [
            "..gl..lg..",
            ".gGlfdlGg.",
            "fGlGfGfGlf",
            "dgGdfgdGgd",
            ".fGlfgGlf.",
            "dgGdfdgGdf",
        ]
    elif kind == "cheese":
        rows = [
            "..zYzzYz..",
            ".zYYYYYYz.",
            "OYYYYcCCYO",
            "yYYYcCzCYy",
            ".zYYzYYYY.",
            "OYYYYzYYYO",
        ]
    elif kind == "pears_berries":
        rows = [
            "..f...f...",
            ".mMm.mMm..",
            "mMzMmMzMm.",
            "fMMmrRhMMf",
            ".hRRrRRhR.",
            "rRRhRRrRRh",
        ]
    else:  # squash & golden corn
        rows = [
            "..g...g...",
            ".zYzfpOp..",
            "fYzYgOpOp.",
            "dgYzdfOoOp",
            ".fYzYgpOp.",
            "dgYzdfoOo.",
        ]
    cv.stamp(ox, oy, rows, cmap)


def build_farmers_market_hall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(112, 96, pal)

    # ------------------------------------------------------------------
    # Ground contact shadow & cobblestone market apron (y=89..95)
    # ------------------------------------------------------------------
    cv.rect(3, 91, 108, 94, cv.c("pavement", 0))
    cv.rect(5, 94, 106, 95, cv.c("asphalt", 0))

    # ------------------------------------------------------------------
    # 1. Monitor Clerestory Cupola (x=35..76, y=2..10)
    # ------------------------------------------------------------------
    # Mini green-shingle cupola roof (y=2..6)
    cv.hline(36, 75, 2, cv.c("midori", 0))
    cv.hline(35, 76, 3, cv.c("midori", 6))
    cv.hline(35, 76, 4, cv.c("midori", 4))
    cv.hline(34, 77, 5, cv.c("midori", 3))
    cv.hline(34, 77, 6, cv.c("midori", 0))
    for x in range(37, 75, 5):
        cv.px(x, 4, cv.c("midori", 5))
        cv.px(x + 2, 5, cv.c("midori", 2))
    cv.px(34, 3, cv.c("midori", 0))
    cv.px(77, 3, cv.c("midori", 0))

    # Warm lit clerestory windows in cupola (y=7..10)
    cv.rect(37, 7, 74, 10, cv.c("wood", 1))
    for wx in (40, 49, 58, 67):
        cv.rect(wx, 7, wx + 5, 9, cv.c("yellow", 4))
        cv.hline(wx, wx + 5, 7, cv.c("orange", 3))
        cv.px(wx + 1, 8, cv.c("yellow", 5))

    # ------------------------------------------------------------------
    # 2. Forest-Green Wood-Shingle 3/4 Roof (y=9..35, ~30% height)
    #    Spans x=6..105 at ridge (y=9..11) -> x=3..108 at eaves (y=35)
    #    Ensures cells (0,0) and (6,0) contain rich roof & finial pixels!
    # ------------------------------------------------------------------
    # Cedar ridge beam + end timber finials
    for fx in (7, 104):
        cv.vline(fx, 7, 11, cv.c("wood", 0))
        cv.vline(fx, 8, 10, cv.c("cedar", 5))
    cv.hline(6, 105, 9, cv.c("wood", 0))
    cv.hline(7, 104, 10, cv.c("cedar", 5))
    cv.hline(7, 104, 11, cv.c("wood", 3))

    # Staggered scalloped green wood-shingle courses (y=12..34)
    for y in range(12, 35):
        t = (y - 12) / 22.0
        inset = int(round(3 * (1.0 - t)))
        lx = 3 + inset
        rx = 108 - inset

        # Cedar timber bargeboard trim on left & right roof edges
        cv.px(lx - 1, y, cv.c("wood", 0))
        cv.px(lx, y, cv.c("cedar", 5))
        cv.px(lx + 1, y, cv.c("wood", 3))
        cv.px(rx - 1, y, cv.c("cedar", 4))
        cv.px(rx, y, cv.c("wood", 2))
        cv.px(rx + 1, y, cv.c("wood", 0))

        course = (y - 12) // 4
        ry_in = (y - 12) % 4
        stag = 3 if (course % 2 == 1) else 0
        for x in range(lx + 2, rx - 1):
            shingle_id = (x + stag) // 6
            sx_in = (x + stag) % 6
            h = _hash2(shingle_id, course, 53) % 9

            if ry_in == 3:
                # Scalloped shingle overlap shadow
                if sx_in in (0, 5):
                    col = cv.c("midori", 0)
                else:
                    col = cv.c("midori", 1)
            elif sx_in == 0:
                col = cv.c("midori", 1 if ry_in > 0 else 2)
            else:
                # Top-left daylight across roof + subtle warm moss tufts
                base_idx = 4 if ry_in == 0 else (3 if ry_in == 1 else 2)
                if x < 42 and ry_in < 2:
                    base_idx += 1
                if h == 0:
                    col = cv.c("moss", 4 if ry_in == 0 else 3)
                elif h == 1:
                    col = cv.c("foliage", 3 if ry_in < 2 else 2)
                elif h >= 7:
                    col = cv.c("midori", min(6, base_idx + 1))
                else:
                    col = cv.c("midori", base_idx)
            cv.px(x, y, col)

    # Eave fascia board & shadow (y=35..37)
    cv.hline(3, 108, 35, cv.c("midori", 0))
    cv.hline(4, 107, 36, cv.c("cedar", 4))
    cv.hline(4, 107, 37, cv.c("wood", 1))

    # ------------------------------------------------------------------
    # 3. Half-Timbered Upper Facade & Handcrafted Signboard (y=38..52)
    # ------------------------------------------------------------------
    # Cream plaster wall + heavy oak half-timber framing on left & right
    cv.rect(6, 38, 105, 52, cv.c("cream", 4))
    cv.hline(6, 105, 38, cv.c("cream", 2))
    cv.hline(6, 105, 39, cv.c("cream", 3))
    for tx in (6, 7, 19, 92, 104, 105):
        cv.vline(tx, 38, 52, cv.c("wood", 2 if tx in (7, 104) else 0))
    cv.vline(8, 38, 52, cv.c("wood", 4))
    cv.vline(103, 38, 52, cv.c("wood", 3))

    # Small warm upper transom windows flanking the signboard
    for wx in (10, 94):
        cv.rect(wx, 40, wx + 7, 49, cv.c("wood", 1))
        cv.rect(wx + 1, 41, wx + 6, 48, cv.c("yellow", 4))
        cv.rect(wx + 1, 41, wx + 6, 43, cv.c("orange", 3))
        cv.px(wx + 2, 42, cv.c("yellow", 5))
        cv.vline(wx + 3, 41, 48, cv.c("wood", 2))
        cv.hline(wx + 1, wx + 6, 44, cv.c("wood", 2))
        cv.hline(wx, wx + 7, 50, cv.c("cedar", 4))

    # Eave rafter tails under green shingle fascia (drawn before fascia signboard)
    for rx_tail in range(7, 105, 6):
        cv.rect(rx_tail, 36, rx_tail + 1, 37, cv.c("cedar", 5))
        cv.px(rx_tail + 2, 37, cv.c("wood", 0))

    # Architectural drop shadow cast by signboard onto half-timbered cream wall (y=48..49)
    cv.hline(21, 91, 48, cv.c("wood", 0))
    cv.hline(22, 91, 49, cv.c("cream", 2))

    # Grand Cedar & Dark-Walnut Signboard inside signSlot (dx=1, dy=2, w=5, h=1 -> x=16..95, y=32..47)
    # Base sprite embeds universal Harvest Pictogram Trio: [Apple] + [Brass Balance Scale] + [Wheat Sheaf]
    _draw_farmers_market_sign_plate(cv, ox=16, oy=32, mode="pictogram")

    # Horizontal timber bressummer beam above awning (y=51..52)
    cv.hline(5, 106, 51, cv.c("wood", 2))
    cv.hline(5, 106, 52, cv.c("wood", 0))

    # ------------------------------------------------------------------
    # 4. Striped Red-and-Cream 3/4 Canvas Awning (y=53..65, x=2..109)
    # ------------------------------------------------------------------
    for y in range(53, 66):
        dy = y - 53
        # Slopes outward 3px on each side from y=53..61, then 4px vertical valance y=62..65
        spread = min(3, dy // 3)
        ax0 = 5 - spread
        ax1 = 106 + spread

        if y <= 61:
            cv.px(ax0 - 1, y, cv.c("red", 0))
            cv.px(ax1 + 1, y, cv.c("red", 0))
            for x in range(ax0, ax1 + 1):
                # Slight radial perspective fan from center x=55.5
                rel = (x - 55.5) * (1.0 - 0.012 * (9 - dy))
                stripe = int(math.floor((rel + 60.0) / 6.0))
                is_red = (stripe % 2 == 0)
                if dy == 0:
                    col = cv.c("red", 2) if is_red else cv.c("cream", 3)
                elif dy < 4:
                    col = cv.c("red", 5) if is_red else cv.c("cream", 6)
                elif dy < 7:
                    col = cv.c("red", 4) if is_red else cv.c("cream", 5)
                else:
                    col = cv.c("red", 3) if is_red else cv.c("cream", 4)
                cv.px(x, y, col)
        else:
            # Scalloped valance fringe (y=62..65)
            for x in range(ax0, ax1 + 1):
                rel = x - 55.5
                stripe = int(math.floor((rel + 60.0) / 6.0))
                in_stripe = int(math.floor(rel + 60.0)) % 6
                is_red = (stripe % 2 == 0)
                if y == 62:
                    col = cv.c("red", 1) if is_red else cv.c("cream", 2)
                    cv.px(x, y, col)
                elif y in (63, 64):
                    col = cv.c("red", 2) if is_red else cv.c("cream", 3)
                    cv.px(x, y, col)
                else:
                    # Rounded scallop bottom edge
                    if 1 <= in_stripe <= 4:
                        col = cv.c("red", 0) if is_red else cv.c("cream", 1)
                        cv.px(x, y, col)

    # ------------------------------------------------------------------
    # 5. Open Display Bays + Bountiful Produce + Central Double Entrance
    #    Left Bay: x=7..40, Center Entrance: x=41..70 (dx=2..3!), Right Bay: x=71..104
    # ------------------------------------------------------------------
    # Warm shaded market hall interior backdrop (y=65..90)
    cv.rect(6, 65, 105, 90, cv.c("darkwood", 1))
    cv.rect(6, 65, 105, 67, cv.c("darkwood", 0))  # deep awning cast shadow

    # Back-wall details inside Left Display Bay (x=9..39, y=67..76)
    # 1) Hanging warm farm lantern
    cv.vline(15, 66, 68, cv.c("steel", 2))
    cv.rect(14, 69, 16, 71, cv.c("yellow", 5))
    cv.px(13, 70, cv.c("orange", 4))
    cv.px(17, 70, cv.c("orange", 4))
    # 2) Chalkboard daily harvest board + shelf of honey/jam jars
    cv.rect(21, 68, 30, 74, cv.c("cedar", 3))
    cv.rect(22, 69, 29, 73, cv.c("tarmac", 0))
    cv.hline(23, 27, 70, cv.c("cream", 5))
    cv.hline(23, 28, 72, cv.c("yellow", 4))
    cv.hline(32, 39, 73, cv.c("cedar", 4))
    for jx, jcol in ((33, cv.c("red", 4)), (36, cv.c("yellow", 4))):
        cv.rect(jx, 70, jx + 1, 72, jcol)
        cv.hline(jx, jx + 1, 69, cv.c("white", 5))

    # Back-wall details inside Right Display Bay (x=72..102, y=67..76)
    # 1) Hanging warm farm lantern
    cv.vline(96, 66, 68, cv.c("steel", 2))
    cv.rect(95, 69, 97, 71, cv.c("yellow", 5))
    cv.px(94, 70, cv.c("orange", 4))
    cv.px(98, 70, cv.c("orange", 4))
    # 2) Shelf of berry preserves, honey & hanging braided herb/garlic bundles
    cv.hline(73, 86, 73, cv.c("cedar", 4))
    for jx, jcol in (
        (74, cv.c("orange", 4)),
        (77, cv.c("pink", 3)),
        (80, cv.c("yellow", 5)),
        (83, cv.c("red", 3)),
    ):
        cv.rect(jx, 70, jx + 1, 72, jcol)
        cv.hline(jx, jx + 1, 69, cv.c("white", 5))
    # Hanging herb & garlic braids (x=89..92)
    cv.vline(89, 67, 72, cv.c("foliage", 3))
    cv.px(88, 70, cv.c("foliage", 4))
    cv.vline(92, 67, 72, cv.c("cream", 5))
    cv.px(91, 71, cv.c("cream", 6))

    # Slanted cedar display counters on Left (x=8..39) and Right (x=72..103)
    for bx0, bx1 in ((8, 39), (72, 103)):
        cv.rect(bx0, 77, bx1, 89, cv.c("wood", 2))
        cv.hline(bx0, bx1, 88, cv.c("cedar", 4))
        cv.hline(bx0, bx1, 89, cv.c("wood", 0))

    # Six bountiful wooden produce crates!
    # Left Bay: Red Apples, Ribbed Orange Pumpkins, Leafy Green Cabbages
    _draw_produce_crate(cv, 9, 75, "apples")
    _draw_produce_crate(cv, 19, 75, "pumpkins")
    _draw_produce_crate(cv, 29, 75, "cabbages")

    # Right Bay: Golden Cheese Wheels, Pears & Berries, Squash & Golden Corn
    _draw_produce_crate(cv, 73, 75, "cheese")
    _draw_produce_crate(cv, 83, 75, "pears_berries")
    _draw_produce_crate(cv, 93, 75, "squash_corn")

    # ------------------------------------------------------------------
    # 6. Central Open Double Entrance (x=41..70, y=65..93, dx=2..3!)
    # ------------------------------------------------------------------
    # Warm sunlit pine-board aisle inside open market hall + indoor counter
    cv.rect(43, 66, 68, 89, cv.c("darkwood", 1))
    cv.rect(47, 67, 64, 78, cv.c("darkwood", 2))
    # Hanging brass welcome lamp inside entrance
    cv.vline(55, 66, 68, cv.c("steel", 3))
    cv.rect(54, 69, 57, 71, cv.c("yellow", 5))
    cv.hline(53, 58, 70, cv.c("orange", 4))
    # Distant indoor wooden counter & scale silhouette
    cv.rect(49, 76, 62, 80, cv.c("wood", 3))
    cv.hline(49, 62, 76, cv.c("cedar", 4))
    # Warm pine floorboards leading inward (y=81..89)
    for fy in range(81, 90):
        shade = 3 if fy < 84 else (4 if fy < 87 else 5)
        cv.hline(46, 65, fy, cv.c("floorwood", min(5, shade - 1)))
        for fx in (50, 55, 60):
            cv.px(fx, fy, cv.c("floorwood", max(1, shade - 2)))

    # Pinned-open timber-and-glass double doors folded against inner jambs
    for dx0, dx1 in ((43, 46), (65, 68)):
        cv.rect(dx0, 67, dx1, 89, cv.c("cedar", 3))
        cv.vline(dx0 if dx0 == 43 else dx1, 67, 89, cv.c("wood", 1))
        cv.rect(dx0 + 1, 69, dx1 - 1, 78, cv.c("glass", 4))
        cv.px(dx0 + 1, 71, cv.c("glass", 6))
        cv.px(dx1 - 1 if dx0 == 43 else dx0 + 1, 80, cv.c("yellow", 4))

    # Sturdy vertical oak framing posts (outer corners + entrance jambs)
    for px0 in (5, 40, 69, 104):
        cv.vline(px0, 65, 90, cv.c("wood", 0))
        cv.vline(px0 + 1, 65, 90, cv.c("cedar", 4))
        cv.vline(px0 + 2, 65, 90, cv.c("wood", 2))
        # Dressed stone post plinth bases (y=88..91)
        cv.rect(px0, 88, px0 + 2, 91, cv.c("stone", 3))
        cv.hline(px0, px0 + 2, 88, cv.c("stone", 5))
        cv.hline(px0, px0 + 2, 91, cv.c("stone", 0))

    # Flagstone sidewalk apron & wide central entrance threshold (y=90..93)
    cv.rect(5, 90, 106, 92, cv.c("stone", 3))
    cv.hline(5, 106, 90, cv.c("stone", 4))
    cv.rect(40, 89, 71, 93, cv.c("stone", 4))
    cv.hline(40, 71, 89, cv.c("stone", 6))
    cv.hline(40, 71, 93, cv.c("stone", 0))
    for sx in range(8, 104, 8):
        cv.vline(sx, 90, 92, cv.c("stone", 2))

    # Foreground bushel basket of apples (left) & prize pumpkin + grain sack (right)
    side_cmap = {
        "w": cv.c("wood", 0),
        "b": cv.c("straw", 2),
        "B": cv.c("straw", 4),
        "z": cv.c("straw", 5),
        "r": cv.c("red", 2),
        "R": cv.c("red", 4),
        "h": cv.c("red", 5),
        "o": cv.c("orange", 2),
        "O": cv.c("orange", 4),
        "p": cv.c("orange", 5),
        "g": cv.c("foliage", 4),
    }
    cv.stamp(
        8,
        86,
        [
            ".hRRhR..",
            "rRRhRRr.",
            "bBBBBBb.",
            ".bBBBb..",
            "..www...",
        ],
        side_cmap,
    )
    cv.stamp(
        95,
        85,
        [
            ".......bBBb.",
            "..g...bBzzBb",
            ".pOp..BzzzzB",
            "pOpOp.BBBBBB",
            "oOoOo.bBBBBb",
            ".www...wwww.",
        ],
        side_cmap,
    )

    return cv.img


# ==============================================================================
# 3. fm-bld-winery-brewery.png (7x6 = 112x96 px)
#    Rustic stone-and-dark-oak craft winery with terracotta barrel-tile 3/4 roof,
#    copper distillation dome vent, climbing grapevine with purple/crimson clusters,
#    side oak cask aging rack, and central stone-arched cellar double doors.
#    Note: keeps (5,0) and (6,0) [x=80..111, y=0..15] transparent to match pins!
# ==============================================================================


def _draw_copper_distillation_dome(cv: PixelCanvas, ox: int, oy: int) -> None:
    """Polished 3D copper pot-still onion dome & cupola vent on winery roof."""
    cmap = {
        "k": cv.c("orange", 0),
        "d": cv.c("orange", 1),
        "c": cv.c("orange", 2),
        "C": cv.c("orange", 3),
        "b": cv.c("orange", 4),
        "B": cv.c("orange", 5),
        "y": cv.c("yellow", 4),
        "Y": cv.c("yellow", 5),
        "s": cv.c("steel", 1),
        "S": cv.c("steel", 3),
        "L": cv.c("steel", 5),
        "w": cv.c("darkwood", 1),
    }
    rows = [
        ".......k........",
        "......kYk.......",
        ".....kBYCk......",
        "....kBBYCCdk....",
        ".....ksksk......",
        ".....kBYCk......",
        "....kBYbCCk.....",
        "...kBYbbbCCk....",
        "..kBYYbbbbCCk...",
        ".kBYYbbbbbCCCk..",
        ".kBYbbbbbbCCCdk.",
        "kBYYbbbbbbbCCCdk",
        "ksLSsSLsSLsSsddk",
        "kBYbbbbbbbbCCCdk",
        ".kBbbbbbbbCCCdk.",
        ".kdCbbbbbbCCddk.",
        "..ssLLLLLLSSss..",
        ".sSSLLLLLLSSSss.",
        ".wwwwwwwwwwwwww.",
    ]
    cv.stamp(ox, oy, rows, cmap)


def _draw_oak_wine_cask(
    cv: PixelCanvas,
    ox: int,
    oy: int,
    large: bool = True,
) -> None:
    """Horizontal banded oak wine barrel with iron hoops & brass tasting tap."""
    cmap = {
        "k": cv.c("darkwood", 0),
        "d": cv.c("wood", 1),
        "w": cv.c("wood", 3),
        "c": cv.c("cedar", 3),
        "C": cv.c("cedar", 4),
        "L": cv.c("cedar", 5),
        "s": cv.c("steel", 1),
        "S": cv.c("steel", 3),
        "h": cv.c("steel", 5),
        "Y": cv.c("yellow", 5),
        "y": cv.c("yellow", 3),
        "r": cv.c("maple", 3),
    }
    if large:
        rows = [
            "..kksssskk..",
            ".khLLLLLLsk.",
            "ksCCCCCCCCsk",
            "khCCCYYCCCsk",
            "ksCCCyrCCCsk",
            "kswwwwwwwwsk",
            ".kddddddddk.",
            "..kksssskk..",
        ]
    else:
        rows = [
            "..kssssk..",
            ".khLLLLsk.",
            "ksCCCCCCsk",
            "khCCYYCCsk",
            "kswwwwwwsk",
            ".kddddddk.",
            "..kssssk..",
        ]
    cv.stamp(ox, oy, rows, cmap)


def _draw_grape_cluster(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    crimson: bool = False,
) -> None:
    """Sculpted triangular hanging bunch of ripe purple/crimson wine grapes."""
    if crimson:
        c0 = cv.c("maple", 0)
        c1 = cv.c("maple", 2)
        c2 = cv.c("red", 2)
        hi = cv.c("pink", 4)
    else:
        c0 = cv.c("pink", 0)
        c1 = cv.c("pink", 1)
        c2 = cv.c("pink", 2)
        hi = cv.c("pink", 4)
    # 5x6 grape bunch
    berries = [
        (-2, 0, c1),
        (-1, 0, hi),
        (0, 0, c2),
        (1, 0, c1),
        (2, 0, c0),
        (-2, 1, c0),
        (-1, 1, c2),
        (0, 1, c1),
        (1, 1, hi),
        (2, 1, c0),
        (-1, 2, c1),
        (0, 2, hi),
        (1, 2, c2),
        (2, 2, c0),
        (-1, 3, c0),
        (0, 3, c2),
        (1, 3, c1),
        (0, 4, c1),
        (1, 4, c0),
        (0, 5, c0),
    ]
    for dx, dy, col in berries:
        cv.px(cx + dx, cy + dy, col)


def _draw_leaf_tuft(cv: PixelCanvas, cx: int, cy: int, seed: int) -> None:
    """Multi-lobed serrated grapevine leaf cluster (never a round lollipop ball)."""
    pts = [
        (0, 0, 4),
        (-1, 0, 5),
        (1, 0, 3),
        (0, -1, 5),
        (-2, -1, 4),
        (2, -1, 2),
        (-1, 1, 3),
        (0, 1, 2),
        (1, 1, 2),
        (-2, 1, 1),
        (2, 0, 1),
        (0, 2, 1),
    ]
    for dx, dy, sh in pts:
        jitter = (_hash2(cx + dx, cy + dy, seed) % 3) - 1
        idx = max(1, min(6, sh + (1 if jitter > 0 and dy <= 0 else 0)))
        cv.px(cx + dx, cy + dy, cv.c("foliage", idx))


def build_winery_brewery(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(112, 96, pal)

    # ------------------------------------------------------------------
    # Ground contact shadow (y=91..95)
    # ------------------------------------------------------------------
    cv.rect(3, 91, 109, 94, cv.c("pavement", 0))
    cv.rect(5, 94, 107, 95, cv.c("asphalt", 0))

    # ------------------------------------------------------------------
    # 1. Main Winery 3/4 Terracotta Barrel-Tile Roof (x=3..79, y=9..41)
    #    Strictly keeps x=80..111, y=0..15 transparent!
    # ------------------------------------------------------------------
    # Terracotta ridge tiles along top (x=6..77, y=9..11)
    cv.hline(6, 77, 9, cv.c("rooftile", 0))
    for x in range(7, 77):
        cap = (x - 7) % 5
        if cap == 0:
            cv.px(x, 10, cv.c("rooftile", 3))
            cv.px(x, 11, cv.c("rooftile", 2))
        elif cap in (1, 2):
            cv.px(x, 10, cv.c("rooftile", 5))
            cv.px(x, 11, cv.c("rooftile", 4))
        else:
            cv.px(x, 10, cv.c("rooftile", 4))
            cv.px(x, 11, cv.c("rooftile", 2))
    cv.px(6, 10, cv.c("rooftile", 0))
    cv.px(77, 10, cv.c("rooftile", 0))

    # Sloped Spanish/Mediterranean convex barrel tiles (y=12..40)
    for y in range(12, 41):
        t = (y - 12) / 28.0
        inset = int(round(3 * (1.0 - t)))
        lx = 3 + inset
        rx = 79 - inset

        # Dark-oak gable rake boards
        cv.px(lx - 1, y, cv.c("darkwood", 0))
        cv.px(lx, y, cv.c("darkwood", 4))
        cv.px(lx + 1, y, cv.c("darkwood", 2))
        cv.px(rx - 1, y, cv.c("darkwood", 3))
        cv.px(rx, y, cv.c("darkwood", 1))
        cv.px(rx + 1, y, cv.c("darkwood", 0))

        tier = (y - 12) // 6
        ty_in = (y - 12) % 6
        for x in range(lx + 2, rx - 1):
            col_mod = (x - 5) % 4
            pan_id = (x - 5) // 4
            wobble = _hash2(pan_id, tier, 71) % 5
            if ty_in == 5:
                # Curved barrel-tile overlap lip & shadow
                if col_mod in (1, 2):
                    col = cv.c("rooftile", 1)
                else:
                    col = cv.c("rooftile", 0)
            else:
                if col_mod == 0:
                    # Deep trough between convex cap tiles
                    col = cv.c("brick", 1 if ty_in < 3 else 0)
                elif col_mod == 1:
                    # Sunlit left ridge of convex barrel tile
                    idx = 5 if (ty_in == 0 and x < 50) else 4
                    if wobble == 0:
                        idx = min(6, idx + 1)
                    col = cv.c("rooftile", idx)
                elif col_mod == 2:
                    # Warm terracotta crown
                    idx = 3 if wobble < 3 else 4
                    col = cv.c("rooftile", idx)
                else:
                    # Shadowed right cheek of barrel tile
                    col = cv.c("rooftile", 2 if ty_in < 4 else 1)
            cv.px(x, y, col)

    # Scalloped barrel-tile eave fringe & cast shadow (y=41..43)
    for x in range(3, 80):
        col_mod = (x - 5) % 4
        cv.px(x, 41, cv.c("rooftile", 3 if col_mod in (1, 2) else 0))
        cv.px(x, 42, cv.c("darkwood", 0 if col_mod in (1, 2) else 1))

    # Polished Copper Distillation Dome Vent on left roof (x=13..28, y=3..21)
    _draw_copper_distillation_dome(cv, 13, 3)

    # ------------------------------------------------------------------
    # 2. Rustic Fieldstone & Dark-Oak Timber Facade (x=5..78, y=43..91)
    # ------------------------------------------------------------------
    # Eave beam & outer dark-oak timber framing
    cv.rect(5, 43, 78, 45, cv.c("darkwood", 2))
    cv.hline(5, 78, 43, cv.c("darkwood", 0))
    cv.hline(5, 78, 45, cv.c("darkwood", 0))

    # Irregular coursed fieldstone / ashlar masonry (x=8..75, y=46..89)
    for y in range(46, 90):
        course = (y - 46) // 5
        ry_in = (y - 46) % 5
        stag = (course * 5 + (course % 2) * 3) % 11
        for x in range(8, 76):
            block_w = 8 + (_hash2(course, 0, 99) % 4)
            bx_in = (x + stag) % block_w
            bid = (x + stag) // block_w
            h = _hash2(bid, course, 107) % 8

            if ry_in == 4 or bx_in == 0:
                # Recessed mortar joint (soft warm stone[1..2], never black grid!)
                col = cv.c("stone", 1 if ry_in == 4 else 2)
            else:
                # Varied warm limestone & fieldstone blocks
                use_flag = (h in (1, 6))
                if use_flag:
                    sh = 4 if (ry_in == 0 and bx_in < block_w - 1) else 3
                    if ry_in == 3:
                        sh = 2
                    col = cv.c("flagstone", sh)
                else:
                    sh = 5 if (ry_in == 0 and bx_in < block_w - 2) else 4
                    if h == 0:
                        sh = min(6, sh + 1)
                    elif h == 7:
                        sh = max(3, sh - 1)
                    if ry_in == 3 or bx_in == block_w - 1:
                        sh = max(2, sh - 1)
                    col = cv.c("stone", sh)
            cv.px(x, y, col)

    # Heavy vertical dark-oak structural posts with iron bolt studs
    for px0 in (5, 30, 64, 75):
        cv.vline(px0, 43, 90, cv.c("darkwood", 0))
        cv.vline(px0 + 1, 43, 90, cv.c("darkwood", 4))
        cv.vline(px0 + 2, 43, 90, cv.c("darkwood", 2))
        cv.vline(px0 + 3, 43, 90, cv.c("darkwood", 0))
        for by_bolt in (48, 66, 84):
            cv.px(px0 + 1, by_bolt, cv.c("steel", 4))

    # ------------------------------------------------------------------
    # 3. Left Mullioned Tasting-Room Window (x=11..27, y=54..75)
    #    Shows warm lantern glow & green wine bottles + stemmed glass inside!
    # ------------------------------------------------------------------
    # Stone lintel & sill
    cv.rect(10, 53, 28, 55, cv.c("stone", 5))
    cv.hline(10, 28, 53, cv.c("stone", 6))
    cv.hline(10, 28, 55, cv.c("stone", 2))
    cv.rect(10, 75, 28, 77, cv.c("stone", 5))
    cv.hline(10, 28, 77, cv.c("stone", 1))

    # Dark-oak frame & warm amber tasting-room interior
    cv.rect(11, 56, 27, 74, cv.c("darkwood", 0))
    cv.rect(12, 57, 26, 73, cv.c("orange", 2))
    cv.rect(13, 58, 25, 70, cv.c("orange", 3))
    # Hanging amber lamp glow inside window
    cv.rect(17, 58, 21, 62, cv.c("yellow", 4))
    cv.rect(18, 59, 20, 61, cv.c("yellow", 5))
    # Interior tasting shelf with green wine bottles & stemmed glass
    cv.hline(12, 26, 70, cv.c("darkwood", 2))
    for bx in (14, 17, 23):
        cv.rect(bx, 66, bx + 1, 69, cv.c("foliage", 2))
        cv.px(bx, 65, cv.c("foliage", 3))
        cv.px(bx, 64, cv.c("red", 3))  # crimson wax capsule
    # Stemmed wine glass with ruby wine at x=20..21
    cv.px(20, 67, cv.c("red", 3))
    cv.px(21, 67, cv.c("glass", 5))
    cv.px(20, 68, cv.c("glass", 4))
    cv.px(20, 69, cv.c("glass", 5))
    # Mullion crossbars
    cv.vline(19, 56, 74, cv.c("darkwood", 2))
    cv.hline(12, 26, 64, cv.c("darkwood", 2))

    # ------------------------------------------------------------------
    # 4. Central Stone-Arched Cellar Double Doors (x=34..62, y=49..93)
    #    Centered on main stone winery & squarely covering dx=2..3!
    # ------------------------------------------------------------------
    acx, acy = 48.0, 62.0
    # Radial dressed-stone voussoir arch + heavy oak plank double doors
    for y in range(49, 91):
        for x in range(34, 63):
            dx = x - acx
            dy = y - acy
            if y <= 62:
                r = math.hypot(dx, dy * 1.08)
                if 10.2 <= r <= 14.2:
                    # Stone arch ring with radial mortar joints
                    ang = math.degrees(math.atan2(-dy, dx))
                    if abs(dx) <= 1.6 and y <= 53:
                        # Prominent carved keystone at top of arch
                        col = cv.c("stone", 6 if y < 51 else 5)
                    elif int(ang) % 26 in (0, 1):
                        col = cv.c("stone", 2)
                    else:
                        col = cv.c("stone", 5 if dx < 0 else 4)
                    cv.px(x, y, col)
                elif 14.2 < r <= 15.1:
                    cv.px(x, y, cv.c("stone", 1))
                elif r < 10.2:
                    # Arched recessed oak cellar door head with vertical plank grooves
                    if r > 9.1:
                        col = cv.c("darkwood", 0)
                    elif x == 48:
                        col = cv.c("darkwood", 0)
                    elif y == 61:
                        col = cv.c("darkwood", 4)
                    else:
                        plank_top = (x - 38) % 3
                        if plank_top == 0:
                            col = cv.c("darkwood", 2)
                        elif plank_top == 1:
                            col = cv.c("wood", 3 if x < 48 else 2)
                        else:
                            col = cv.c("darkwood", 3)
                    cv.px(x, y, col)
            else:
                # Vertical stone jambs (x=34..37 and x=59..62)
                if x <= 37 or x >= 59:
                    course_j = (y - 62) // 6
                    if (y - 62) % 6 == 5:
                        col = cv.c("stone", 2)
                    else:
                        col = cv.c("stone", 5 if (x < 48 and course_j % 2 == 0) else 4)
                    cv.px(x, y, col)
                    if x in (34, 62):
                        cv.px(x, y, cv.c("stone", 1))
                else:
                    # Vertical grooved oak door planks (x=38..58, y=63..90)
                    plank = (x - 38) % 3
                    if x == 48:
                        col = cv.c("darkwood", 0)  # center door seam
                    elif plank == 0:
                        col = cv.c("darkwood", 2)
                    elif plank == 1:
                        col = cv.c("wood", 3 if x < 48 else 2)
                    else:
                        col = cv.c("darkwood", 3)
                    cv.px(x, y, col)

    # Wrought-iron strap hinges & brass ring knockers on cellar double doors
    for hy in (65, 81):
        cv.hline(38, 45, hy, cv.c("steel", 1))
        cv.hline(38, 44, hy + 1, cv.c("steel", 3))
        cv.px(45, hy, cv.c("steel", 4))
        cv.hline(51, 58, hy, cv.c("steel", 1))
        cv.hline(52, 58, hy + 1, cv.c("steel", 3))
        cv.px(51, hy, cv.c("steel", 4))
    # Brass ring knockers
    for kx in (45, 51):
        cv.px(kx, 72, cv.c("yellow", 5))
        cv.px(kx - 1, 73, cv.c("yellow", 4))
        cv.px(kx + 1, 73, cv.c("yellow", 3))
        cv.px(kx, 74, cv.c("yellow", 3))

    # Flagstone cellar threshold & main building stone plinth (y=89..94)
    cv.rect(5, 89, 78, 91, cv.c("stone", 3))
    cv.hline(5, 78, 89, cv.c("stone", 4))
    cv.hline(5, 78, 91, cv.c("stone", 0))
    cv.rect(34, 90, 62, 93, cv.c("stone", 4))
    cv.hline(34, 62, 90, cv.c("stone", 6))
    cv.hline(34, 62, 94, cv.c("stone", 0))

    # ------------------------------------------------------------------
    # 5. Side Timber Pergola & Stacked Oak Casks Rack (x=79..109, y=24..92)
    #    Row 0 (y=0..15) in x=80..111 remains 100% transparent!
    # ------------------------------------------------------------------
    # Sloped dark-oak pergola rafters & timber roof (y=25..42, x=79..109)
    for y in range(25, 43):
        cv.hline(79, 108, y, cv.c("darkwood", 2 if (y % 4) else 1))
        for rx_r in range(81, 108, 6):
            cv.px(rx_r, y, cv.c("cedar", 3 if y < 34 else 2))
            cv.px(rx_r + 1, y, cv.c("wood", 2))
    cv.hline(79, 109, 25, cv.c("darkwood", 0))
    cv.hline(79, 109, 42, cv.c("darkwood", 4))
    cv.hline(79, 109, 43, cv.c("darkwood", 0))
    cv.vline(109, 25, 43, cv.c("darkwood", 0))

    # Shaded stone/timber cask shelter interior (x=79..108, y=44..90)
    cv.rect(79, 44, 108, 90, cv.c("darkwood", 1))
    for sy_c in range(47, 88, 6):
        cv.hline(80, 106, sy_c, cv.c("stone", 1))
    # Upper vintage wine-bottle aging cubbies on back wall (y=47..55)
    cv.rect(82, 47, 104, 55, cv.c("darkwood", 0))
    cv.frame(82, 47, 104, 55, cv.c("wood", 3))
    cv.hline(83, 103, 51, cv.c("wood", 2))
    for bx_w in range(84, 103, 3):
        cv.px(bx_w, 49, cv.c("foliage", 3))
        cv.px(bx_w + 1, 49, cv.c("red", 3))
        cv.px(bx_w, 53, cv.c("green", 3))
        cv.px(bx_w + 1, 53, cv.c("yellow", 4))
    cv.vline(106, 44, 90, cv.c("darkwood", 3))
    cv.vline(107, 44, 90, cv.c("darkwood", 1))
    cv.vline(108, 44, 90, cv.c("darkwood", 0))

    # Heavy notched oak cradle beams + 4 horizontal aging oak casks!
    cv.rect(80, 65, 106, 67, cv.c("darkwood", 3))
    cv.hline(80, 106, 65, cv.c("cedar", 3))
    cv.rect(80, 85, 106, 88, cv.c("darkwood", 3))
    cv.hline(80, 106, 85, cv.c("cedar", 3))

    # Upper tier casks
    _draw_oak_wine_cask(cv, 82, 58, large=False)
    _draw_oak_wine_cask(cv, 94, 58, large=False)
    # Bottom tier casks
    _draw_oak_wine_cask(cv, 81, 77, large=True)
    _draw_oak_wine_cask(cv, 94, 77, large=True)

    # Stone apron under cask rack
    cv.rect(79, 89, 108, 91, cv.c("stone", 3))
    cv.hline(79, 108, 91, cv.c("stone", 0))

    # ------------------------------------------------------------------
    # 6. Lush Climbing Grapevine with Purple & Crimson Clusters
    #    Climbs stone wall (x=63..76), arches over cellar portal, & drapes pergola!
    # ------------------------------------------------------------------
    # Gnarled woody vine stem rising up the right stone wall
    vine_pts = [
        (72, 88, 70, 76),
        (70, 76, 72, 62),
        (72, 62, 68, 47),
        (68, 47, 56, 45),
        (56, 45, 39, 47),
        (72, 62, 79, 42),
        (79, 42, 96, 36),
    ]
    for vx0, vy0, vx1, vy1 in vine_pts:
        cv.line(vx0, vy0, vx1, vy1, cv.c("wood", 2))
        cv.line(vx0 + 1, vy0, vx1 + 1, vy1, cv.c("wood", 4))

    # Multi-lobed serrated grapevine leaf tufts along the vine & pergola eave
    leaf_centers = [
        (38, 47),
        (44, 45),
        (51, 45),
        (58, 45),
        (64, 46),
        (70, 49),
        (68, 55),
        (73, 58),
        (69, 65),
        (73, 71),
        (70, 78),
        (77, 41),
        (83, 39),
        (89, 37),
        (95, 39),
        (101, 38),
        (105, 41),
        (86, 26),
        (93, 25),
        (100, 27),
    ]
    for idx_l, (lx_c, ly_c) in enumerate(leaf_centers):
        _draw_leaf_tuft(cv, lx_c, ly_c, idx_l + 11)

    # Ripe purple & crimson wine-grape clusters hanging beneath leaves!
    grape_bunches = [
        (41, 48, False),
        (55, 47, True),
        (68, 51, False),
        (72, 61, True),
        (69, 69, False),
        (84, 42, False),
        (94, 41, True),
        (103, 42, False),
        (91, 28, True),
    ]
    for gx_c, gy_c, is_crim in grape_bunches:
        _draw_grape_cluster(cv, gx_c, gy_c, crimson=is_crim)

    # Foreground wooden crate of green glass wine bottles at left (x=11..23, y=82..91)
    bottle_cmap = {
        "w": cv.c("wood", 0),
        "c": cv.c("cedar", 3),
        "C": cv.c("cedar", 5),
        "g": cv.c("foliage", 2),
        "G": cv.c("green", 4),
        "r": cv.c("red", 4),
    }
    cv.stamp(
        11,
        82,
        [
            "..r..r..r...",
            "..g..g..g...",
            ".gG.gG.gG...",
            ".gg.gg.gg...",
            "wCCCCCCCCCCw",
            "wccccccccccw",
            "wccccccccccw",
            ".wwwwwwwwww.",
        ],
        bottle_cmap,
    )

    return cv.img


# ==============================================================================
# 4. fm-str-creek-wood-bridge.png (5x3 = 80x48 px)
#    Charming 3/4 country timber bridge spanning horizontally:
#      ry=0 (y=0..15):  North log railing & posts
#      ry=1 (y=16..31): Warm weathered cedar plank deck (walkable!)
#      ry=2 (y=32..47): South log railing + stone bank abutments & timber arch
# ==============================================================================


def _bridge_camber(x: int) -> int:
    """Subtle 0..2 px upward arch crown toward the center of the 80px span."""
    norm = (x - 39.5) / 40.0
    val = 1.0 - norm * norm
    if val > 0.68:
        return 2
    if val > 0.25:
        return 1
    return 0


def _draw_bridge_post(
    cv: PixelCanvas,
    x0: int,
    y_top: int,
    y_bot: int,
) -> None:
    """5px-wide chamfered cedar/oak timber bridge post with sunlit end-grain cap."""
    # Post cap (2px tall)
    cv.hline(x0, x0 + 4, y_top, cv.c("wood", 0))
    cv.hline(x0 + 1, x0 + 3, y_top, cv.c("cedar", 6))
    cv.hline(x0, x0 + 4, y_top + 1, cv.c("cedar", 5))
    cv.px(x0, y_top + 1, cv.c("wood", 0))
    cv.px(x0 + 4, y_top + 1, cv.c("wood", 0))

    # Vertical post shaft (soft wood[1] inner edges where rails join, wood[0] outer contour)
    is_end_post = x0 in (3, 72)
    left_edge = cv.c("wood", 0 if x0 == 3 else 1)
    right_edge = cv.c("wood", 0 if x0 == 72 else 1)
    for y in range(y_top + 2, y_bot + 1):
        cv.px(x0, y, left_edge)
        cv.px(x0 + 1, y, cv.c("cedar", 5 if y < y_top + 6 else 4))
        cv.px(x0 + 2, y, cv.c("cedar", 4 if y < y_top + 4 else 3))
        cv.px(x0 + 3, y, cv.c("wood", 3))
        cv.px(x0 + 4, y, right_edge if not is_end_post or x0 == 72 else cv.c("wood", 1))

    # Wrought-iron bolt bracket near post base
    cv.px(x0 + 1, y_bot - 2, cv.c("steel", 4))
    cv.px(x0 + 2, y_bot - 2, cv.c("steel", 2))
    cv.px(x0 + 3, y_bot - 2, cv.c("steel", 1))
    cv.hline(x0, x0 + 4, y_bot, cv.c("wood", 0))


def build_creek_wood_bridge(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 48, pal)

    post_xs = [3, 20, 38, 55, 72]

    # ------------------------------------------------------------------
    # 1. Row ry=2 Underneath Structure FIRST (so South railing overlaps cleanly):
    #    Left & right river-stone bank abutments + heavy curved timber arch
    # ------------------------------------------------------------------
    # Left stone abutment (x=0..17, y=35..47) & Right stone abutment (x=62..79, y=35..47)
    for ax0, ax1, is_left in ((0, 17, True), (62, 79, False)):
        # Contact/waterline dark slate base
        cv.rect(ax0, 45, ax1, 47, cv.c("pavement", 0))
        for y in range(36, 46):
            # Step inward toward creek edge
            if is_left:
                row_x0, row_x1 = ax0, 17 - max(0, (y - 40) // 2)
            else:
                row_x0, row_x1 = 62 + max(0, (y - 40) // 2), ax1

            course = (y - 36) // 4
            ry_in = (y - 36) % 4
            stag = 3 if (course % 2) else 0
            for x in range(row_x0, row_x1 + 1):
                if x in (row_x0, row_x1) and not (
                    (is_left and x == 0) or (not is_left and x == 79)
                ):
                    cv.px(x, y, cv.c("stone", 0))
                    continue
                if ry_in == 3 or ((x + stag) % 6 == 0):
                    col = cv.c("stone", 1 if ry_in == 3 else 2)
                else:
                    # Damp mossy river stones near waterline (y >= 42)
                    h = _hash2(x // 4, course, 131) % 6
                    if y >= 42 and h in (0, 1):
                        col = cv.c("moss", 3 if ry_in == 0 else 2)
                    else:
                        sh = 5 if ry_in == 0 else (4 if ry_in == 1 else 3)
                        if not is_left and x > 70:
                            sh = max(2, sh - 1)
                        col = cv.c("stone", sh)
                cv.px(x, y, col)

    # Heavy curved timber arch rib & diagonal knee-struts underneath (x=12..67, y=37..46)
    for x in range(12, 68):
        norm = (x - 39.5) / 28.0
        arch_top = int(round(39.0 + 5.2 * (norm * norm)))
        arch_bot = arch_top + 3
        for y in range(arch_top, min(47, arch_bot + 1)):
            if y == arch_top:
                col = cv.c("wood", 4 if x < 42 else 3)
            elif y == arch_bot:
                col = cv.c("darkwood", 0)
            else:
                col = cv.c("darkwood", 3 if y == arch_top + 1 else 2)
            cv.px(x, y, col)

    # Diagonal timber spandrel struts bracing deck to stone piers
    for sx0, sy0, sx1, sy1 in ((14, 44, 24, 38), (65, 44, 55, 38)):
        cv.line(sx0, sy0, sx1, sy1, cv.c("wood", 3))
        cv.line(sx0, sy0 + 1, sx1, sy1 + 1, cv.c("darkwood", 1))

    # Longitudinal South deck stringer beam (y=36..39 - camber) showing thick deck edge
    for x in range(0, 80):
        cb = _bridge_camber(x)
        sy = 37 - cb
        cv.px(x, sy, cv.c("cedar", 4))
        cv.px(x, sy + 1, cv.c("wood", 3))
        cv.px(x, sy + 2, cv.c("darkwood", 2))
        cv.px(x, sy + 3, cv.c("darkwood", 0))

    # ------------------------------------------------------------------
    # 2. Row ry=0 (y=0..15): North Log Railing & Posts
    # ------------------------------------------------------------------
    # North horizontal peeled-cedar upper rail & lower rail (with open gaps!)
    for x in range(4, 76):
        cb = _bridge_camber(x)
        # Upper log rail (4px tall)
        uy = 5 - cb
        cv.px(x, uy, cv.c("wood", 0))
        cv.px(x, uy + 1, cv.c("cedar", 5))
        cv.px(x, uy + 2, cv.c("cedar", 3))
        cv.px(x, uy + 3, cv.c("wood", 1))
        # Lower log rail (3px tall)
        ly = 11 - cb
        cv.px(x, ly, cv.c("cedar", 4))
        cv.px(x, ly + 1, cv.c("wood", 3))
        cv.px(x, ly + 2, cv.c("wood", 0))

    # North curb timber beam along top of plank deck
    for x in range(0, 80):
        cb = _bridge_camber(x)
        cy = 15 - cb
        cv.px(x, cy - 1, cv.c("wood", 0))
        cv.px(x, cy, cv.c("cedar", 4))

    # 5 North vertical timber posts
    for px0 in post_xs:
        cb = _bridge_camber(px0 + 2)
        _draw_bridge_post(cv, px0, 3 - cb, 15 - cb)

    # ------------------------------------------------------------------
    # 3. Row ry=1 (y=16..31): Walkable Weathered Cedar Plank Deck!
    #    16 distinct transverse planks (5px module across x=0..79) + nail heads
    # ------------------------------------------------------------------
    for x in range(0, 80):
        cb = _bridge_camber(x)
        y_start = 16 - cb
        y_end = 36 - cb
        plank_id = x // 5
        px_in = x % 5
        p_var = _hash2(plank_id, 0, 211) % 5

        for y in range(y_start, y_end + 1):
            dy_deck = y - y_start
            # End threshold iron/stone transition strips at x=0..1 and x=78..79
            if x in (0, 79):
                cv.px(x, y, cv.c("stone", 3 if 3 <= dy_deck <= 17 else 1))
                continue

            if dy_deck == 0:
                # Subtle 1px shadow cast by North curb onto deck
                col = cv.c("wood", 2 if px_in != 0 else 1)
            elif px_in == 0:
                # Crisp 1px joint between individual cedar planks
                col = cv.c("wood", 2 if (y + plank_id) % 4 else 1)
            else:
                # Warm weathered cedar plank face with subtle foot-traffic wear path
                in_center_walk = 5 <= dy_deck <= 14
                base_sh = 4 if not in_center_walk else 5
                if p_var == 0:
                    base_sh = min(6, base_sh + 1)
                elif p_var == 4:
                    base_sh = max(3, base_sh - 1)
                # Subtle vertical wood grain streak
                if px_in == 3 and ((y + plank_id * 3) % 7 == 0):
                    col = cv.c("cedar", max(2, base_sh - 1))
                elif px_in == 1 and in_center_walk and ((y + plank_id) % 6 == 0):
                    col = cv.c("cedar", min(6, base_sh + 1))
                else:
                    col = cv.c("cedar", base_sh)

                # Wrought-iron nail heads paired near North and South ends of each plank!
                if px_in in (1, 3) and dy_deck in (2, 13):
                    col = cv.c("steel", 1 if px_in == 3 else 2)

            cv.px(x, y, col)

    # ------------------------------------------------------------------
    # 4. Row ry=2 (y=29..41): South Foreground Log Railing & Posts
    #    Positioned low so ry=1 walkable cedar deck stays wide open & unmistakable!
    # ------------------------------------------------------------------
    for x in range(4, 76):
        cb = _bridge_camber(x)
        # South upper peeled-cedar log rail (y=31..34 - cb)
        suy = 31 - cb
        cv.px(x, suy, cv.c("wood", 0))
        cv.px(x, suy + 1, cv.c("cedar", 5))
        cv.px(x, suy + 2, cv.c("cedar", 3))
        cv.px(x, suy + 3, cv.c("wood", 1))

    # 5 South foreground vertical timber posts (anchoring into deck stringer)
    for px0 in post_xs:
        cb = _bridge_camber(px0 + 2)
        _draw_bridge_post(cv, px0, 29 - cb, 40 - cb)

    return cv.img


# ==============================================================================
# 5. fm-sign-ko-farmers-market.png (5x1 = 80x16 px)
#    Modular Korean ('직판장') Signboard Overlay Plate for fm-bld-farmers-market-hall
#    Aligns 1:1 with signSlot: {"dx": 1, "dy": 2, "w": 5, "h": 1}
# ==============================================================================


def build_sign_ko_farmers_market(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 16, pal)
    _draw_farmers_market_sign_plate(cv, ox=0, oy=0, mode="ko")
    return cv.img


# ==============================================================================
# CLI Entrypoint (Stages in tempfile.TemporaryDirectory + Verifies Palette/Alpha)
# ==============================================================================


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate G03 farm-valley Gold Standard sprites")
    ap.add_argument(
        "--palette",
        default=str(REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"),
        help="Path to locked farm-valley.json palette",
    )
    ap.add_argument(
        "--out",
        default=str(REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "pieces"),
        help="Output directory for the 5 verified 1x PNGs",
    )
    args = ap.parse_args()

    pal_path = Path(args.palette)
    pal = PaletteBank(pal_path)
    allowed = load_palette(pal_path)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    jobs = [
        ("fm-bld-glass-greenhouse.png", (112, 96), build_glass_greenhouse),
        ("fm-bld-farmers-market-hall.png", (112, 96), build_farmers_market_hall),
        ("fm-bld-winery-brewery.png", (112, 96), build_winery_brewery),
        ("fm-str-creek-wood-bridge.png", (80, 48), build_creek_wood_bridge),
        ("fm-sign-ko-farmers-market.png", (80, 16), build_sign_ko_farmers_market),
    ]

    with tempfile.TemporaryDirectory(prefix="ogv2_g03_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        for fname, expected_size, builder in jobs:
            img = builder(pal)
            if img.size != expected_size:
                raise RuntimeError(f"{fname}: size {img.size} != expected {expected_size}")
            staged = stage_dir / fname
            img.save(staged, format="PNG")
            rep = verify_sprite(staged, allowed, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(
                    f"{fname} failed verify_sprite: pv={rep.palette_violations}, "
                    f"av={rep.alpha_violations}, errors={rep.errors}"
                )
            dst = out_dir / fname
            shutil.copy2(staged, dst)
            print(
                f"[PASS] {dst} ({img.width}x{img.height}) "
                f"pv={rep.palette_violations} av={rep.alpha_violations} colors={rep.unique_colors}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
