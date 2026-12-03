#!/usr/bin/env python3
"""F43 — Authentic object-gen-v2 Gold Standard Snow-North Indoor Tavern, Kennel & Treasury Furniture D.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `snow-north`
(completing +71 for `snow-north` -> 180 exact!):
  1. sn-f18-in-nordic-ale-bar-counter.png  (5x3 = 80x48px, type: "furniture")
     Mead-Hall Carved Spruce Tavern Counter with foaming horn-tankards,
     oak mead keg on tap, cured ham & warm candle sconce.
  2. sn-f18-in-wool-spinning-loom.png      (3x3 = 48x48px, type: "furniture")
     Nordic Upright Warp-Weighted Wool Loom (`Oppstadvev`) with stone loom-weights,
     crimson/blue frost-patterned wool tapestry & yarn basket.
  3. sn-f18-in-apothecary-frost-shelf.png  (4x3 = 64x48px, type: "furniture")
     Spruce Apothecary Cabinet packed with glowing cyan frost-lotus jars,
     amber whale-oil flasks, dried pine bundles & brass scales.
  4. sn-f18-in-expedition-bunk-bed.png     (3x3 = 48x48px, type: "furniture")
     Double Spruce Timber Outpost Bunk Bed with plaid wool blankets,
     fur pelts, climbing ladder & stowed backpack below.
  5. sn-f18-in-onsen-cedar-soaking-tub.png (3x3 = 48x48px, type: "furniture")
     Indoor Iron-Hooped Round Cedar Hot-Tub brimming with steaming celeste
     hot-spring water, wooden step-stool & floating tray.
  6. sn-f18-in-viking-iron-strongbox.png   (3x2 = 48x32px, type: "furniture")
     Heavy Iron-Banded Oak Viking Sea-Chest (`Mastermyr` style) overflowing
     with silver arm-rings, gold coins & sapphire goblet.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/snow-north.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure Nordic geometric motifs only).
  - Material-colored [0] ramp contours (`darkwood[0]`, `wood[0]`, `kuro[0]`,
    `steel[0]`, `stone[0]`, `cha[0]`, `aka[0]`, `glass[0]`, `navy[0]`).
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows.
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
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around snow-north.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        if rgb == (0, 0, 0):
            raise ValueError("Pure black #000000 is forbidden!")
        return (rgb[0], rgb[1], rgb[2], 255)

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

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        shader: Callable[[int, int], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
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
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    col = shader(x, y)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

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
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def contact_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        def _shade(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            return inner if math.hypot(nx, ny) < 0.72 else outer

        self.fill_ellipse(cx, cy, rx, ry, _shade, only_empty=True)

    def contact_shadow_band(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        """Rounded 2-tone rectangular floor contact shadow behind grounded furniture."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                edge_dist = min(x - x0, x1 - x, y - y0, y1 - y)
                corner_cut = (x in (x0, x1) and y in (y0, y1))
                if corner_cut:
                    continue
                self.px(x, y, outer if edge_dist == 0 else inner, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# Sprite 1: sn-f18-in-nordic-ale-bar-counter.png (5x3 = 80x48px, furniture)
# Mead-Hall Carved Spruce Tavern Counter with foaming horn-tankards,
# oak mead keg on tap, cured ham & warm candle sconce.
# ===========================================================================


def _draw_ale_counter_body_and_carvings(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone contact shadow around base & front foot-rail (x=3..77, y=42..46)
    cv.contact_shadow_band(3, 42, 77, 46, asphalt[0], pave[0])

    # 2. Recessed dark spruce base plinth (x=5..74, y=40..43)
    for y in range(40, 44):
        for x in range(5, 75):
            if x in (5, 74) or y == 43:
                cv.px(x, y, dwood[0])
            elif y == 40:
                cv.px(x, y, dwood[1])
            else:
                cv.px(x, y, wood[1] if (x // 6) % 2 == 0 else dwood[2])

    # 3. Carved Nordic Spruce Front Facade (x=5..74, y=24..40)
    # 5 carved stiles at x=5..8, 22..24, 39..41, 56..58, 71..74 framing 4 recessed knotwork bays!
    stiles = [(5, 8), (22, 24), (39, 41), (56, 58), (71, 74)]
    bays = [(9, 21), (25, 38), (42, 55), (59, 70)]

    # Top overhang shadow directly beneath bullnose bar lip (y=24..25)
    cv.rect(5, 24, 74, 25, dwood[1])
    cv.vline(5, 24, 42, dwood[0])
    cv.vline(74, 24, 42, dwood[0])

    # Recessed carved spruce panels with Nordic chevron/diamond relief & iron studs
    for bx0, bx1 in bays:
        mid_x = (bx0 + bx1) / 2.0
        for y in range(26, 40):
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1) or y in (26, 39):
                    cv.px(x, y, dwood[2] if y == 39 else dwood[1])
                elif x == bx0 + 1 or y == 27:
                    cv.px(x, y, wood[1])
                elif x == bx1 - 1 or y == 38:
                    cv.px(x, y, wood[3])
                else:
                    # Carved Nordic lozenge/knotwork medallion in center of each bay
                    dx = abs(x - mid_x)
                    dy = abs(y - 32.5)
                    manh = dx * 0.92 + dy
                    if 2.2 <= manh <= 3.25:
                        cv.px(x, y, cha[5] if (x + y < mid_x + 32.5) else cha[3])
                    elif manh < 1.3:
                        cv.px(x, y, yellow[3] if y <= 32 else cha[4])
                    else:
                        plank_tone = wood[2] if ((x - bx0) % 3 != 0) else wood[1]
                        if y < 31 and x < mid_x:
                            plank_tone = wood[3] if ((x - bx0) % 3 != 0) else wood[2]
                        cv.px(x, y, plank_tone)

    # Vertical Carved Pilasters with wrought-iron corner brackets & rivets
    for sx0, sx1 in stiles:
        for y in range(24, 42):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1):
                    cv.px(x, y, dwood[0] if x in (5, 74) else dwood[2])
                elif y in (25, 26, 39, 40):
                    # Wrought-iron strap collar across pilaster
                    cv.px(x, y, kuro[3] if y in (25, 39) else kuro[1])
                else:
                    # Dragon-scale carved notch every 3px
                    is_notch = (y % 3 == 0)
                    cv.px(x, y, fwood[3] if (not is_notch and x == sx0 + 1) else wood[3 if not is_notch else 1])
        # Bright iron rivet on top & bottom iron strap collars
        mid_s = (sx0 + sx1) // 2
        cv.px(mid_s, 25, steel[5])
        cv.px(mid_s, 39, steel[4])

    # 4. Raised Tavern Foot-Rail in front of plinth (x=7..72, y=41..43)
    # Brackets projecting forward from each pilaster + gleaming warm brass/bronze rail bar
    for bx in (8, 23, 40, 57, 71):
        cv.rect(bx - 1, 40, bx + 1, 43, kuro[1])
        cv.px(bx, 41, steel[4])
    for x in range(7, 73):
        # Warm burnished brass rail on top (y=41) + dark underside (y=42)
        hi = orange[4] if x < 50 else orange[3]
        if x % 9 == 0:
            hi = yellow[4]
        cv.px(x, 41, hi)
        cv.px(x, 42, cha[1])

    # 5. Generous 3/4 Polished Spruce & Golden-Oak Countertop (x=3..76, y=11..23)
    # 11px visible horizontal top plane (y=11..21) + 2px bullnose front edge molding (y=22..23)
    for y in range(11, 22):
        # Slight 3/4 perspective bevel at left & right ends
        inset = 1 if y <= 12 else 0
        lx = 3 + inset
        rx = 76 - inset
        for x in range(lx, rx + 1):
            if y == 11 or x in (lx, rx):
                cv.px(x, y, dwood[0])
            elif y == 12:
                # Raised back rail rim of tavern bar
                cv.px(x, y, cha[6] if x < 58 else cha[5])
            elif y == 21:
                # Sunlit front bevel highlight along bullnose edge
                cv.px(x, y, cha[7] if x < 52 else cha[6])
            else:
                # Rich horizontal oak/spruce planks (3px board courses) with subtle end-joints
                board = (y - 13) // 3
                joint = ((x + board * 17) % 23 == 0)
                grain = ((x * 5 + y * 3) % 11 == 0)
                if joint:
                    col = cha[3]
                elif math.hypot(x - 69.5, (y - 16.5) * 1.55) < 5.2:
                    # Smooth warm candlelight glow pool near right candle sconce (no checkerboard!)
                    col = cha[7]
                elif math.hypot(x - 69.5, (y - 16.5) * 1.55) < 9.0:
                    col = cha[6] if not grain else cha[5]
                elif board == 0:
                    col = cha[5] if not grain else cha[4]
                elif board == 1:
                    col = cha[6] if not grain else cha[5]
                else:
                    col = cha[5] if x > 45 else (cha[6] if not grain else cha[5])
                cv.px(x, y, col)

    # Bullnose front molding (y=22..23) with iron corner caps
    for x in range(3, 77):
        if x in (3, 76):
            cv.px(x, 22, kuro[0])
            cv.px(x, 23, kuro[0])
        elif x in (4, 5, 74, 75):
            cv.px(x, 22, steel[4] if x < 10 else steel[3])
            cv.px(x, 23, kuro[2])
        else:
            cv.px(x, 22, cha[4] if x < 55 else cha[3])
            cv.px(x, 23, dwood[0])


def _draw_ale_counter_props(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    brick = pal.ramp("brick")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    stone = pal.ramp("stone")

    # --- Prop A: Horizontal Oak Mead Keg on Cradle Stand + Tap & Drip Tray (x=7..25, y=3..20) ---
    # Slate drip tray recessed on countertop beneath tap (x=12..21, y=16..20)
    cv.rect(12, 16, 21, 20, kuro[0])
    cv.rect(13, 17, 20, 19, stone[1])
    # Amber mead puddle & white foam dots in drip tray
    cv.hline(15, 18, 18, orange[3])
    cv.px(16, 18, white[6])
    cv.px(17, 17, yellow[4])

    # Dark timber cradle chocks under keg (x=8..23, y=13..16)
    cv.rect(8, 13, 11, 16, dwood[0])
    cv.rect(9, 13, 10, 15, wood[2])
    cv.rect(20, 13, 23, 16, dwood[0])
    cv.rect(21, 13, 22, 15, wood[2])

    # Sculpted 3/4 Horizontal Oak Keg Body (x=7..24, y=3..14)
    for y in range(3, 15):
        dy = (y - 8.5) / 5.8
        bulge = 1 if abs(dy) < 0.55 else 0
        kx0 = 8 - bulge
        kx1 = 23 + bulge
        for x in range(kx0, kx1 + 1):
            if x in (kx0, kx1) or y in (3, 14):
                cv.px(x, y, cha[0])
            elif x in (10, 11, 20, 21):
                # Forged wrought-iron barrel hoops
                cv.px(x, y, steel[5] if y <= 6 else (steel[3] if y <= 10 else kuro[1]))
            else:
                # Curved horizontal oak staves
                stave_line = (y in (6, 9, 12))
                if stave_line:
                    cv.px(x, y, cha[2] if y > 9 else cha[3])
                elif y <= 5:
                    cv.px(x, y, cha[6] if x < 18 else cha[5])
                elif y <= 8:
                    cv.px(x, y, cha[5] if x < 19 else cha[4])
                elif y <= 11:
                    cv.px(x, y, cha[4] if x < 18 else cha[3])
                else:
                    cv.px(x, y, cha[2])

    # Front circular head of keg slightly angled forward-right + brass tap spigot
    cv.fill_ellipse(16.0, 9.5, 3.8, 3.8, lambda x, y, nx, ny: (
        cha[0] if math.hypot(nx, ny) > 0.82 else (
            cha[5] if nx + ny < -0.15 else (cha[4] if nx + ny < 0.35 else cha[2])
        )
    ))
    # Wooden bung cork on top of keg (x=15..16, y=3..4)
    cv.rect(15, 3, 16, 4, yellow[3])
    cv.px(15, 2, dwood[0])
    cv.px(16, 2, dwood[0])
    # Brass T-handle tap spigot projecting down over drip tray (x=15..17, y=11..16)
    cv.hline(14, 18, 11, orange[4])
    cv.px(16, 11, yellow[5])
    cv.vline(16, 12, 15, orange[3])
    cv.px(17, 13, cha[1])
    cv.px(16, 16, white[6])  # fresh foam drop on tap nozzle!

    # --- Prop B: Foaming Horn-Tankard on Stand & Oak Ale Stein (x=27..45, y=7..20) ---
    # 1) Chunky Iron-Bound Oak Stein on left-center (x=27..35, y=9..19)
    cv.contact_shadow_ellipse(31.5, 19.2, 4.2, 1.4, dwood[2], cha[3])
    for y in range(10, 19):
        for x in range(28, 34):
            if x in (28, 33) or y == 18:
                cv.px(x, y, dwood[0])
            elif y in (12, 16):
                cv.px(x, y, steel[4] if x < 31 else kuro[2])
            else:
                cv.px(x, y, cha[5] if x == 29 else (cha[4] if x == 30 else cha[2]))
    # Stein handle on right (x=34..35, y=12..16)
    cv.hline(33, 35, 12, dwood[0])
    cv.vline(35, 12, 16, dwood[0])
    cv.hline(33, 35, 16, dwood[0])
    cv.vline(34, 13, 15, cha[4])
    # Overflowing creamy white ale foam head + drip down side!
    cv.rect(28, 8, 33, 10, white[6])
    cv.px(29, 7, white[6])
    cv.px(30, 7, white[6])
    cv.px(31, 7, cream[5])
    cv.px(27, 9, cream[4])
    cv.px(33, 9, cream[5])
    cv.vline(30, 10, 12, white[5])  # foam trail dripping down stein front

    # 2) Curved Viking Ox-Horn Tankard cradled on brass stand (x=37..46, y=7..19)
    # Brass ring stand legs at y=16..19
    cv.line(38, 19, 40, 15, orange[3])
    cv.line(43, 19, 41, 15, orange[2])
    cv.hline(38, 43, 19, cha[0])
    # Curved polished horn body sweeping from wide rim (x=37..42, y=9) to pointed tip (x=45, y=16)
    horn_pts = [
        (39.5, 9.5, 2.6),
        (40.0, 11.2, 2.4),
        (41.0, 13.0, 2.1),
        (42.5, 14.5, 1.7),
        (44.2, 15.3, 1.3),
        (45.5, 15.0, 1.0),
    ]
    for cx, cy, r in horn_pts:
        cv.fill_ellipse(cx, cy, r + 0.6, r + 0.5, lambda _x, _y, _nx, _ny: dwood[0])
    for idx, (cx, cy, r) in enumerate(horn_pts):
        def _horn_shade(_x: int, _y: int, nx: float, ny: float, i: int = idx) -> RGBA:
            if i == 1:
                return orange[4] if nx < 0.1 else orange[2]  # brass collar band
            if i >= 4:
                return wood[2]  # dark horn tip
            return yellow[5] if (nx + ny < -0.1) else (yellow[3] if nx < 0.25 else yellow[2])
        cv.fill_ellipse(cx, cy, r - 0.3, r - 0.3, _horn_shade)
    # Foaming golden mead head crowning the horn mouth (x=37..42, y=7..9)
    cv.rect(38, 7, 41, 9, white[6])
    cv.px(37, 8, cream[5])
    cv.px(42, 8, cream[4])
    cv.px(39, 9, orange[4])  # golden mead glimpse at rim

    # --- Prop C: Glazed Cured Smoked Ham on Carved Trencher Platter (x=48..64, y=9..20) ---
    # Oval wooden trencher board on countertop (cx=56.0, cy=16.5, rx=8.2, ry=3.3)
    cv.fill_ellipse(56.0, 16.8, 8.2, 3.2, lambda _x, _y, nx, ny: (
        dwood[0] if math.hypot(nx, ny) > 0.84 else (
            wood[2] if math.hypot(nx, ny) > 0.65 else fwood[2]
        )
    ))
    # Protruding white ham hock bone on left (x=48..52, y=13..15)
    cv.hline(48, 52, 14, white[6])
    cv.hline(48, 52, 15, cream[3])
    cv.px(47, 13, white[6])
    cv.px(47, 15, cream[4])
    cv.px(47, 14, cream[5])
    cv.box_outline(47, 13, 48, 15, wood[0])
    cv.px(47, 13, white[6])
    cv.px(48, 14, white[6])

    # Plump Glazed Smoked Ham Haunch (cx=56.2, cy=13.5, rx=5.4, ry=3.8)
    def _ham_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return aka[0]
        # Sliced juicy pink-red flat cut face on the right end (nx > 0.32)
        if nx > 0.32:
            if d > 0.68:
                return cream[5]  # white fat rind rim around cut face
            if abs(nx - 0.55) < 0.12 and abs(ny) < 0.18:
                return white[6]  # center marrow bone dot!
            return red[4] if ny < 0.1 else red[3]
        # Honey-glazed mahogany smoked rind with scored diamond grid
        diamond = ((x + y) % 3 == 0) or ((x - y) % 3 == 0)
        if ny < -0.25 and nx < 0.1:
            return aka[7] if not diamond else aka[5]
        if ny < 0.25:
            return aka[5] if not diamond else brick[3]
        return aka[3] if not diamond else brick[1]

    cv.fill_ellipse(56.2, 13.5, 5.4, 3.8, _ham_shader)
    # Small steel carving knife resting on front-right of trencher (x=57..63, y=18..19)
    cv.hline(57, 60, 18, steel[6])
    cv.hline(57, 60, 19, steel[3])
    cv.hline(61, 63, 18, dwood[1])
    cv.px(62, 18, cha[4])

    # --- Prop D: Wrought-Iron Countertop Candle Sconce / Pillar Stand (x=66..74, y=2..18) ---
    # Heavy forged iron tripod dish base on right end of bar (x=66..73, y=15..18)
    cv.fill_ellipse(69.5, 16.8, 3.8, 1.8, lambda _x, _y, nx, ny: (
        kuro[0] if math.hypot(nx, ny) > 0.78 else (kuro[4] if nx + ny < 0 else kuro[2])
    ))
    # Iron stem + wax drip saucer at y=11..15
    cv.vline(69, 11, 16, kuro[1])
    cv.vline(70, 11, 16, steel[4])
    cv.hline(67, 72, 11, kuro[3])
    cv.hline(68, 71, 12, kuro[0])
    # Thick tallow pillar candle with melted wax drips (x=68..71, y=6..10)
    cv.rect(68, 6, 71, 10, cream[5])
    cv.vline(68, 6, 10, white[6])
    cv.vline(71, 6, 10, cream[3])
    cv.px(68, 11, white[5])  # wax drip overhanging saucer!
    cv.px(70, 11, cream[4])
    # Dark wick + bright teardrop golden-amber candle flame (x=68..71, y=1..5)
    cv.px(69, 5, dwood[0])
    cv.px(69, 1, orange[3])
    cv.hline(69, 70, 2, orange[4])
    cv.rect(68, 3, 71, 4, orange[4])
    cv.rect(69, 3, 70, 4, orange[5])
    cv.px(69, 4, yellow[5])
    cv.px(68, 2, orange[2])


def build_nordic_ale_bar_counter(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 48)
    _draw_ale_counter_body_and_carvings(cv, pal)
    _draw_ale_counter_props(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 2: sn-f18-in-wool-spinning-loom.png (3x3 = 48x48px, furniture)
# Nordic Upright Warp-Weighted Wool Loom (`Oppstadvev`) with stone loom-weights,
# crimson/blue frost-patterned wool tapestry & yarn basket.
# ===========================================================================


def _draw_oppstadvev_frame_and_tapestry(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    brick = pal.ramp("brick")
    blue = pal.ramp("blue")
    navy = pal.ramp("navy")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    stone = pal.ramp("stone")
    kuro = pal.ramp("kuro")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone floor contact shadow under trestle sleds & yarn basket
    cv.contact_shadow_band(4, 39, 45, 46, asphalt[0], pave[0])

    # 2. 3/4 Timber Trestle Sled Feet & Lower Cross-Brace (gives unmistakable 3/4 depth!)
    # Back-to-front angled spruce floor skids on left (x=5..13, y=36..44) and right (x=29..37, y=36..44)
    for sx in (5, 29):
        # Diagonal 3/4 skid running from back-top (sx+3, 36) to front-bottom (sx, 44)
        for step in range(9):
            y = 36 + step
            x0 = sx + (8 - step) // 2
            cv.rect(x0, y, x0 + 4, y, dwood[0])
            if 0 < step < 8:
                cv.px(x0 + 1, y, cha[5])
                cv.px(x0 + 2, y, cha[4])
                cv.px(x0 + 3, y, wood[2])
        # Diagonal rear brace strut from upright post to back of skid
        cv.line(sx + 5, 30, sx + 7, 37, wood[2])
        cv.line(sx + 6, 30, sx + 8, 37, dwood[0])

    # Lower horizontal stretcher rail behind hanging loom weights (x=9..34, y=36..38)
    cv.hline(9, 34, 36, dwood[0])
    cv.hline(9, 34, 37, wood[3])
    cv.hline(9, 34, 38, dwood[1])

    # 3. Left & Right Inclined Spruce Upright Posts (`Oppstadvev` uprights: x=7..11 & x=31..35, y=3..42)
    for px0 in (7, 31):
        for y in range(3, 43):
            for dx in range(5):
                x = px0 + dx
                if dx in (0, 4) or y in (3, 42):
                    cv.px(x, y, dwood[0])
                elif dx == 1:
                    cv.px(x, y, cha[6] if y < 24 else cha[5])
                elif dx == 2:
                    cv.px(x, y, cha[5] if (y % 6 != 0) else cha[4])
                else:
                    cv.px(x, y, wood[2])
            # Peg holes along upright post for adjusting heddle height
            if y in (15, 24, 32):
                cv.px(px0 + 2, y, dwood[0])

    # 4. Top Cylindrical Cloth Beam + Rolled Tapestry Header + Winding Handle (x=4..41, y=3..8)
    # Forked horn brackets at top of uprights (y=2..5)
    for px0 in (7, 31):
        cv.px(px0 + 1, 2, cha[5])
        cv.px(px0, 2, dwood[0])
        cv.px(px0 + 4, 2, dwood[0])
        cv.px(px0 + 3, 2, wood[3])

    # Heavy horizontal cloth roller beam across top (x=4..39, y=4..8)
    for y in range(4, 9):
        for x in range(4, 40):
            if y in (4, 8) or x in (4, 39):
                cv.px(x, y, dwood[0])
            elif 11 <= x <= 31:
                # Rolled crimson/cream finished cloth wrapped around center of top beam!
                stripe = ((x - 11) % 4 == 0)
                if y == 5:
                    cv.px(x, y, white[5] if stripe else red[4])
                elif y == 6:
                    cv.px(x, y, cream[4] if stripe else red[3])
                else:
                    cv.px(x, y, red[1])
            else:
                cv.px(x, y, cedar[5] if y == 5 else (cedar[4] if y == 6 else wood[2]))

    # Wooden tension crank spoke & pin on right end of cloth beam (x=38..42, y=3..10)
    cv.vline(40, 3, 10, dwood[0])
    cv.vline(41, 4, 9, cedar[4])
    cv.hline(39, 42, 6, cha[5])

    # 5. Woven Crimson & Frost-Blue Nordic Geometric Tapestry (x=12..30, y=8..27)
    # 19px wide x 20px tall crisp geometric bands — zero letters, pure Nordic snowflake/diamond art!
    for y in range(8, 28):
        for x in range(12, 31):
            rx = x - 12  # 0..18 (center = 9)
            if x in (12, 30):
                # Cream wool selvedge edge cords
                cv.px(x, y, cream[5] if (y % 2 == 0) else cream[3])
                continue

            if y in (8, 9):
                # Band 1: Frost-blue & white zigzag border
                zig = ((rx + y) % 2 == 0)
                cv.px(x, y, white[6] if zig else blue[3])
            elif y == 10:
                cv.px(x, y, navy[1])
            elif 11 <= y <= 17:
                # Band 2: Main Crimson Field with three 8-point Nordic Frost-Star / Diamond Motifs
                cy_d = 14
                # Centers at rx = 4, 9, 14
                dist_star = min(abs(rx - 4) + abs(y - cy_d), abs(rx - 9) + abs(y - cy_d), abs(rx - 14) + abs(y - cy_d))
                on_center = (rx in (4, 9, 14) and y == cy_d)
                if on_center:
                    col = blue[5]
                elif dist_star == 1:
                    col = white[6]
                elif dist_star == 2:
                    col = cream[4] if (rx + y) % 2 == 0 else blue[3]
                else:
                    weft = ((rx + y) % 3 == 0)
                    col = brick[2] if (y >= 16 or x >= 28 or weft) else red[3]
                cv.px(x, y, col)
            elif y == 18:
                cv.px(x, y, navy[1])
            elif 19 <= y <= 23:
                # Band 3: Deep Nordic Blue Band with cream & crimson chevrons
                chev = ((rx + (y - 19)) % 4 == 0) or ((rx - (y - 19)) % 4 == 0)
                if chev:
                    col = white[5] if y <= 21 else cream[4]
                elif (rx % 4 == 2) and y == 21:
                    col = red[4]
                else:
                    col = blue[3] if x < 23 else blue[2]
                cv.px(x, y, col)
            elif y in (24, 25):
                # Band 4: Crimson & golden-ochre woven stripe
                cv.px(x, y, cha[7] if (rx % 2 == (y % 2)) else red[3])
            else:
                # Active fell-line (bottom edge of woven cloth at y=26..27)
                cv.px(x, y, white[6] if y == 26 else cream[3])

    # 6. Projecting Heddle Rod Support Forks + Heddle Bar (y=19..21) & Shed Rod (y=29..30)
    # Forked brackets sticking forward-left from posts (x=4..9 and x=30..35, y=19..21)
    cv.rect(4, 19, 8, 21, dwood[0])
    cv.hline(5, 8, 20, cha[5])
    cv.rect(31, 19, 36, 21, dwood[0])
    cv.hline(32, 35, 20, cha[4])
    # Horizontal birch heddle bar with white string heddle loops across tapestry (x=5..36, y=20)
    for x in range(5, 37):
        if 12 <= x <= 30 and x % 2 == 1:
            cv.px(x, 20, white[6])  # heddle leash tie
            cv.px(x, 21, cream[3])
        else:
            cv.px(x, 20, cedar[6] if x < 26 else cedar[4])
            cv.px(x, 21, wood[1])

    # Lower shed rod across warp threads (x=8..34, y=30)
    cv.hline(8, 34, 30, cedar[5])
    cv.hline(8, 34, 31, dwood[1])

    # 7. Taut Vertical Warp Threads & 6 Hanging Pierced Stone Loom-Weights (`Kljasteinar`, y=28..41)
    weight_xs = [13, 16, 19, 22, 25, 28]
    for wx in weight_xs:
        # Paired vertical cream/grey wool warp threads descending from cloth fell-line (y=28..35)
        for wy in range(28, 36):
            if wy not in (30, 31):
                cv.px(wx, wy, cream[5] if wy % 2 == 0 else cream[3])
                cv.px(wx + 1, wy, cream[2] if wy % 2 == 0 else stone[3])

        # Pierced oval fjord-granite donut loom-weight hanging at bottom of warp bundle (y=35..41)
        stagger = 1 if (wx // 3) % 2 == 0 else 0
        wy0 = 35 + stagger
        cv.rect(wx - 1, wy0, wx + 2, wy0 + 4, kuro[0])
        cv.px(wx, wy0 + 1, stone[5])
        cv.px(wx + 1, wy0 + 1, stone[3])
        cv.px(wx, wy0 + 2, kuro[0])  # central suspension hole pierced through stone!
        cv.px(wx + 1, wy0 + 2, stone[4])
        cv.px(wx, wy0 + 3, stone[3])
        cv.px(wx + 1, wy0 + 3, stone[2])
        # Knot of cream cord through top of stone weight
        cv.px(wx, wy0, cream[5])

    # Wooden weaving sword-beater (`Skeid`) resting diagonally across lower right upright (x=26..36, y=24..28)
    cv.line(25, 27, 36, 24, dwood[0])
    cv.line(25, 26, 36, 23, cha[6])
    cv.px(37, 23, cha[4])


def _draw_nordic_yarn_basket(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    blue = pal.ramp("blue")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    cedar = pal.ramp("cedar")

    # Foreground right woven birch-bark & willow basket overflowing with dyed wool skeins (x=33..45, y=29..45)
    # 1. Plump dyed wool balls heaped in basket mouth (y=30..36)
    # Crimson wool ball (left, cx=36.5, cy=33.5)
    cv.fill_ellipse(36.5, 33.5, 3.0, 2.5, lambda x, y, nx, ny: (
        red[0] if math.hypot(nx, ny) > 0.82 else (
            red[5] if (nx + ny < -0.2) else (red[4] if (x + y) % 2 == 0 else red[2])
        )
    ))
    # Frost-blue wool ball (right, cx=41.2, cy=33.8)
    cv.fill_ellipse(41.2, 33.8, 2.9, 2.5, lambda x, y, nx, ny: (
        blue[0] if math.hypot(nx, ny) > 0.82 else (
            blue[5] if (nx + ny < -0.2) else (blue[4] if (x - y) % 2 == 0 else blue[2])
        )
    ))
    # Creamy natural sheep's wool skein nestled on top-center (cx=39.0, cy=31.5)
    cv.fill_ellipse(39.0, 31.5, 2.8, 2.1, lambda x, y, nx, ny: (
        cream[0] if math.hypot(nx, ny) > 0.82 else (
            white[6] if (nx + ny < 0.0) else (cream[5] if (x + y) % 2 == 0 else cream[3])
        )
    ))
    # Wooden drop-spindle with whorl sticking diagonally out of wool basket (x=41..45, y=26..32)
    cv.line(40, 32, 44, 26, dwood[0])
    cv.line(40, 31, 44, 25, cedar[5])
    cv.hline(41, 43, 28, cha[6])  # spindle whorl disc

    # 2. Woven Birch-Strip Basket Body (x=33..45, y=35..44)
    # Braided rim collar at y=35..36
    for x in range(33, 46):
        if x in (33, 45):
            cv.px(x, 35, dwood[0])
            cv.px(x, 36, dwood[0])
        else:
            cv.px(x, 35, cha[7] if x % 2 == 0 else cha[5])
            cv.px(x, 36, cha[3] if x % 2 == 0 else dwood[2])

    # Tapered woven checker basket wall (y=37..44)
    for y in range(37, 45):
        taper = 1 if y >= 42 else 0
        bx0 = 34 + taper
        bx1 = 44 - taper
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1) or y == 44:
                cv.px(x, y, dwood[0])
            else:
                weave = ((x + y) % 2 == 0)
                if x < 39:
                    cv.px(x, y, cha[6] if weave else cha[4])
                else:
                    cv.px(x, y, cha[4] if weave else cha[2])


def build_wool_spinning_loom(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_oppstadvev_frame_and_tapestry(cv, pal)
    _draw_nordic_yarn_basket(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 3: sn-f18-in-apothecary-frost-shelf.png (4x3 = 64x48px, furniture)
# Spruce Apothecary Cabinet packed with glowing cyan frost-lotus jars,
# amber whale-oil flasks, dried pine bundles & brass scales.
# ===========================================================================


def _draw_apothecary_cabinet_architecture(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    teal = pal.ramp("teal")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone contact shadow (x=2..61, y=42..46)
    cv.contact_shadow_band(2, 42, 61, 46, asphalt[0], pave[0])

    # 2. Upper Hutch 3/4 Cornice Top Plane (x=5..58, y=2..8, 7px visible 3/4 top depth!)
    for y in range(2, 9):
        inset = 1 if y <= 3 else 0
        lx, rx = 5 + inset, 58 - inset
        for x in range(lx, rx + 1):
            if y == 2 or x in (lx, rx):
                cv.px(x, y, dwood[0])
            elif y == 8:
                # Molded front cornice edge highlight
                cv.px(x, y, fwood[4] if x < 44 else fwood[3])
            else:
                plank = ((y - 3) // 2)
                grain = ((x * 3 + y * 5) % 13 == 0)
                cv.px(x, y, fwood[3] if (plank == 1 and not grain) else wood[5 if not grain else 4])
    cv.hline(5, 58, 9, dwood[0])

    # 3. Upper Hutch Frame, Dark Recessed Backboard & Two Shelf Bays (x=6..57, y=10..26)
    # Outer vertical stiles (x=6..8 & x=55..57) + central divider stile (x=31..32) + mid-shelf (y=18)
    cv.rect(6, 10, 57, 26, dwood[1])  # deep dark interior shadow pocket
    for y in range(10, 27):
        # Subtle vertical tongue-and-groove backboard lines inside shelves
        for x in range(9, 55):
            if x % 5 == 0:
                cv.px(x, y, dwood[0])
            elif y in (10, 19):
                cv.px(x, y, dwood[0])  # under-shelf cast shadow

    # Left, Center, Right vertical hutch stiles
    for sx0, sx1 in [(6, 8), (31, 32), (55, 57)]:
        for y in range(10, 27):
            for x in range(sx0, sx1 + 1):
                if x in (6, 57):
                    cv.px(x, y, dwood[0])
                elif x == sx0:
                    cv.px(x, y, fwood[3])
                else:
                    cv.px(x, y, wood[3] if x < sx1 else dwood[2])

    # Middle shelf plank across hutch (x=8..55, y=17..18)
    cv.hline(8, 55, 17, fwood[4])
    cv.hline(8, 55, 18, dwood[0])

    # 4. Stepped-Forward 3/4 Lower Worktop Counter Plane (x=3..60, y=26..31)
    # Steps 3px forward in 3/4 view so brass scales & vials sit on a real horizontal surface!
    for y in range(26, 32):
        inset = 1 if y == 26 else 0
        lx, rx = 3 + inset, 60 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 31:
                cv.px(x, y, dwood[0])
            elif y == 26:
                cv.px(x, y, dwood[1])
            elif y == 30:
                cv.px(x, y, cha[6] if x < 46 else cha[5])
            else:
                cv.px(x, y, cha[5] if ((x + y) % 7 != 0 and x < 48) else cha[4])

    # 5. Lower Apothecary Herb-Drawer Bank & Double Cupboard Base (x=4..59, y=32..44)
    cv.rect(4, 32, 59, 44, dwood[0])
    cv.rect(5, 32, 58, 42, wood[2])

    # Left & center: 3x2 grid of 6 small apothecary herb drawers (x=6..39, y=33..41)
    drawer_cols = [(6, 16), (18, 28), (30, 40)]
    drawer_rows = [(33, 36), (38, 41)]
    for r_idx, (dy0, dy1) in enumerate(drawer_rows):
        for c_idx, (dx0, dx1) in enumerate(drawer_cols):
            for y in range(dy0, dy1 + 1):
                for x in range(dx0, dx1 + 1):
                    if y == dy1 or x == dx1:
                        cv.px(x, y, dwood[1])
                    elif y == dy0 or x == dx0:
                        cv.px(x, y, fwood[3])
                    else:
                        cv.px(x, y, wood[3] if r_idx == 0 else wood[2])
            # Tiny brass pull knob + color-coded Nordic inlaid diamond tag (zero text!)
            mx = (dx0 + dx1) // 2
            cv.px(mx, dy0 + 2, orange[4])
            cv.px(mx + 1, dy0 + 2, cha[1])
            inlay = teal[4] if c_idx == 0 else (yellow[4] if c_idx == 1 else orange[3])
            cv.px(dx0 + 2, dy0 + 1, inlay)

    # Right lower cupboard doors (x=42..57, y=33..41) for whale-oil casks
    for dx0, dx1 in [(42, 49), (50, 57)]:
        cv.box_outline(dx0, 33, dx1, 41, dwood[1])
        cv.rect(dx0 + 1, 34, dx1 - 1, 40, wood[3])
        cv.rect(dx0 + 2, 35, dx1 - 2, 39, wood[2])
    cv.px(48, 37, orange[4])
    cv.px(51, 37, orange[4])

    # Carved bracket feet at bottom corners & center (y=43..45)
    for fx0, fx1 in [(4, 9), (29, 34), (54, 59)]:
        cv.rect(fx0, 43, fx1, 44, wood[2])
        cv.hline(fx0, fx1, 45, dwood[0])


def _draw_apothecary_jars_herbs_and_scales(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    glass = pal.ramp("glass")
    cwhite = pal.ramp("coolwhite")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    midori = pal.ramp("midori")
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    stone = pal.ramp("stone")
    blue = pal.ramp("blue")
    navy = pal.ramp("navy")

    # --- Top Cornice Roof Props: Dried Pine Bough Bundle & Granite Mortar/Pestle (y=1..6) ---
    # Lush clustered evergreen pine-bough sheaf tied with crimson twine on top-left cornice (x=9..23, y=1..6)
    cv.fill_polygon([(9, 4), (13, 1), (19, 2), (20, 6), (11, 6)], lambda x, y: (
        foliage[0] if (y == 1 or x == 9 or y == 6) else (
            midori[6] if (x + y) % 4 == 0 else (foliage[4] if y <= 3 else foliage[2])
        )
    ))
    # Woody cut stems protruding right + bright crimson twine binding wrap
    cv.rect(19, 4, 23, 5, cha[5])
    cv.hline(19, 23, 6, dwood[0])
    cv.rect(18, 2, 19, 6, red[4])
    cv.px(19, 5, red[2])

    # Small stone mortar & outlined bone pestle on top-right cornice (x=45..52, y=0..6)
    cv.line(50, 0, 48, 3, stone[1])
    cv.line(51, 1, 49, 3, stone[1])
    cv.line(50, 1, 48, 3, white[6])  # crisp outlined bone pestle!
    cv.rect(45, 3, 51, 6, stone[0])
    cv.hline(46, 50, 3, teal[5])  # crushed frost-lotus powder inside mortar!
    cv.rect(46, 4, 50, 5, stone[4])
    cv.vline(50, 4, 5, stone[2])

    # --- Shelf 1 Left (x=9..30, y=10..16): 3 Glowing Cyan Frost-Lotus Jars ---
    jar_xs = [10, 17, 24]
    for idx, jx in enumerate(jar_xs):
        top_y = 10 if idx != 1 else 9
        # Cork / red-wax stopper (jx+1..jx+3, top_y)
        cv.hline(jx + 1, jx + 3, top_y, red[3] if idx == 1 else cha[5])
        # Glowing cyan-celeste glass jar body (5px wide: jx..jx+4, y=top_y+1..16)
        for y in range(top_y + 1, 17):
            for x in range(jx, jx + 5):
                if x in (jx, jx + 4) or y == 16:
                    cv.px(x, y, glass[1])
                elif x == jx + 1 and y <= top_y + 3:
                    cv.px(x, y, white[6])  # crisp glass highlight!
                elif x == jx + 2 and top_y + 2 <= y <= 14:
                    # Luminous cyan frost-lotus blossom suspended in cryo-brine!
                    cv.px(x, y, cwhite[5] if y == top_y + 3 else foliage[6])
                elif x == jx + 3 and y == top_y + 3:
                    cv.px(x, y, teal[5])
                else:
                    cv.px(x, y, glass[5] if y < 14 else glass[3])
        # Subtle cyan bioluminescent reflection on shelf plank right beneath jar
        cv.hline(jx + 1, jx + 3, 17, cwhite[4])

    # --- Shelf 1 Right (x=33..54, y=10..16): 3 Amber Whale-Oil Flasks ---
    flask_specs = [(34, 6), (42, 5), (49, 5)]
    for fx, fw in flask_specs:
        mid = fx + fw // 2
        # Narrow glass neck + cork stopper (y=10..11)
        cv.px(mid, 10, cha[6])
        cv.hline(mid - 1, mid + 1, 11, glass[4])
        # Round-bellied golden-amber whale-oil bulb (y=12..16)
        for y in range(12, 17):
            inset = 1 if y in (12, 16) else 0
            for x in range(fx + inset, fx + fw - inset):
                if x in (fx + inset, fx + fw - 1 - inset) or y == 16:
                    cv.px(x, y, orange[0])
                elif x == fx + inset + 1 and y in (13, 14):
                    cv.px(x, y, white[6])  # bright specular flask glint
                elif y <= 14:
                    cv.px(x, y, orange[5] if x <= mid else orange[4])
                else:
                    cv.px(x, y, orange[3] if x <= mid else orange[2])

    # --- Shelf 2 Left (x=9..30, y=19..25): Dried Pine/Herb Bundles & Delfts Salve Pots ---
    # Two inverted hanging dried pine & frost-sage bundles (x=10..19, y=19..25)
    for hx in (11, 16):
        cv.px(hx + 1, 19, red[4])  # red string tie at top hook
        cv.hline(hx, hx + 2, 20, cha[4])
        for hy in range(21, 26):
            spread = 1 if hy >= 23 else 0
            for x in range(hx - spread, hx + 3 + spread):
                if (x + hy) % 3 == 0:
                    cv.px(x, hy, midori[6] if hx == 11 else teal[4])
                else:
                    cv.px(x, hy, foliage[3] if x <= hx + 1 else foliage[1])

    # Two porcelain Nordic blue-striped salve jars on right half of Shelf 2 Left (x=21..29, y=21..25)
    for px0 in (21, 26):
        cv.hline(px0 + 1, px0 + 2, 20, cha[5])
        for y in range(21, 26):
            for x in range(px0, px0 + 4):
                if x in (px0, px0 + 3) or y == 25:
                    cv.px(x, y, cream[1])
                elif y == 23:
                    cv.px(x, y, blue[3])
                else:
                    cv.px(x, y, white[6] if x == px0 + 1 else cream[4])

    # --- Shelf 2 Right & Stepped Worktop (x=33..56, y=18..30): Twin-Pan Brass Apothecary Scales ---
    # Background leather-bound herbalist codex spines tucked in back of Shelf 2 Right (x=34..41, y=20..25)
    for bx, col_top, col_bot in [(34, red[3], red[1]), (36, blue[3], navy[1]), (38, midori[4], foliage[1])]:
        cv.rect(bx, 20, bx + 1, 25, col_top)
        cv.hline(bx, bx + 1, 22, yellow[4])
        cv.hline(bx, bx + 1, 25, col_bot)

    # Prominent Precision Brass Balance Scales sitting forward on stepped right counter (cx=48, y=18..30)
    # Stepped brass pedestal base on worktop (x=45..51, y=28..30)
    cv.hline(45, 51, 30, cha[0])
    cv.hline(46, 50, 29, orange[4])
    cv.px(48, 28, yellow[5])
    # Central vertical brass pillar rising to balance beam pivot (x=48, y=19..28)
    cv.vline(48, 19, 28, orange[4])
    cv.vline(49, 20, 28, cha[1])
    cv.px(48, 18, yellow[5])  # top finial!
    # Horizontal balance beam (x=42..54, y=20)
    cv.hline(42, 54, 20, yellow[5])
    cv.hline(43, 53, 21, orange[2])

    # Left weighing pan (cx=43, y=21..26) holding glowing cyan frost-crystal powder!
    cv.line(43, 21, 41, 25, yellow[3])
    cv.line(43, 21, 45, 25, yellow[2])
    cv.hline(41, 45, 26, orange[4])
    cv.hline(42, 44, 27, cha[1])
    cv.hline(42, 44, 25, cwhite[5])  # cyan frost powder mound in left pan!
    cv.px(43, 24, white[6])

    # Right weighing pan (cx=53, y=21..26) holding solid brass counterweights!
    cv.line(53, 21, 51, 25, yellow[3])
    cv.line(53, 21, 55, 25, yellow[2])
    cv.hline(51, 55, 26, orange[4])
    cv.hline(52, 54, 27, cha[1])
    cv.rect(52, 24, 54, 25, orange[5])  # brass weight cylinders

    # Small glowing frost-lotus sample vial & parchment recipe scroll on left front worktop (x=8..24, y=25..29)
    cv.rect(10, 25, 12, 29, glass[1])
    cv.vline(11, 26, 28, cwhite[5])
    cv.px(11, 24, cha[5])
    # Rolled cream parchment scroll with red wax seal on worktop (x=15..23, y=27..29)
    cv.hline(15, 22, 27, white[6])
    cv.hline(15, 22, 28, yellow[4])
    cv.hline(16, 23, 29, dwood[1])
    cv.px(19, 28, red[4])  # wax seal


def build_apothecary_frost_shelf(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_apothecary_cabinet_architecture(cv, pal)
    _draw_apothecary_jars_herbs_and_scales(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 4: sn-f18-in-expedition-bunk-bed.png (3x3 = 48x48px, furniture)
# Double Spruce Timber Outpost Bunk Bed with plaid wool blankets,
# fur pelts, climbing ladder & stowed backpack below.
# ===========================================================================


def _draw_bunk_bed_lower_tier_and_gear(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    soil = pal.ramp("soil")
    midori = pal.ramp("midori")
    foliage = pal.ramp("foliage")
    teal = pal.ramp("teal")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    orange = pal.ramp("orange")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone floor contact shadow beneath posts, stowed pack & ladder (x=3..45, y=40..46)
    cv.contact_shadow_band(3, 40, 45, 46, asphalt[0], pave[0])

    # 2. Rear Timber Posts & Headboard/Footboard Slats (drawn first behind mattresses!)
    # Rear-left post (x=7..9, y=2..39) & Rear-right post (x=37..39, y=2..39)
    for rx0 in (7, 37):
        cv.rect(rx0, 2, rx0 + 2, 39, dwood[0])
        cv.vline(rx0 + 1, 3, 38, wood[3])
    # Upper & lower headboard slats on left (x=5..8) and right (x=38..41)
    for hy in (6, 9, 23, 26):
        cv.rect(5, hy, 9, hy + 1, wood[2])
        cv.rect(38, hy, 42, hy + 1, wood[2])

    # Under-bunk dark recess shadow (x=8..39, y=35..43)
    cv.rect(8, 35, 39, 42, dwood[0])

    # 3. Stowed Expedition Backpack & Crampon Boots Under Lower Bunk (x=9..29, y=36..45)
    # Rolled teal wool bedroll strapped atop leather expedition pack (x=11..20, y=36..38)
    cv.rect(11, 36, 20, 38, foliage[0])
    cv.hline(12, 19, 37, teal[4])
    cv.px(11, 37, cream[4])  # spiral end of rolled mat!
    # Bulging chestnut leather expedition rucksack (x=10..21, y=38..45)
    for y in range(38, 46):
        for x in range(10, 22):
            if x in (10, 21) or y == 45:
                cv.px(x, y, dwood[0])
            elif x in (13, 18) and y <= 43:
                # Vertical leather buckle straps + golden brass buckles at y=41
                cv.px(x, y, orange[4] if y == 41 else cream[3])
            else:
                cv.px(x, y, soil[4] if (y <= 41 and x < 18) else soil[2])
    # Pair of heavy fur-cuffed winter boots with iron crampon soles beside pack (x=23..29, y=39..45)
    for bx in (23, 27):
        cv.hline(bx, bx + 2, 39, cream[5])  # sheep's wool boot cuff
        cv.rect(bx, 40, bx + 2, 43, dwood[2])
        cv.px(bx + 1, 41, cha[3])
        cv.hline(bx, bx + 3, 44, steel[4])  # iron crampon teeth!
        cv.hline(bx, bx + 3, 45, kuro[0])

    # 4. Lower Bunk Mattress, Pillow & Forest-Plaid Blanket (x=7..40, y=24..36)
    # Shaded 3/4 lower mattress surface (y=24..33)
    for y in range(24, 34):
        for x in range(7, 40):
            if y == 24:
                cv.px(x, y, dwood[0])
            elif x <= 14 and y <= 30:
                # Plump cream wool pillow in lower bunk
                if x in (7, 14) or y in (25, 30):
                    cv.px(x, y, cream[1])
                else:
                    cv.px(x, y, cream[5] if (x + y < 39) else cream[3])
            elif x <= 16:
                # Folded white linen sheet cuff
                cv.px(x, y, white[5] if x == 15 else cream[3])
            elif x >= 30 and y >= 26:
                # Warm tan reindeer-pelt foot throw on lower bunk
                fur = ((x * 3 + y * 5) % 4 == 0)
                cv.px(x, y, cha[6] if fur else cha[4])
            else:
                # Deep forest-pine & ochre plaid wool blanket on lower bunk
                gx = (x - 17) % 4
                gy = (y - 25) % 3
                if gx == 0 and gy == 0:
                    col = cha[6]
                elif gx == 0 or gy == 0:
                    col = foliage[3]
                else:
                    col = midori[3] if y < 29 else midori[2]
                cv.px(x, y, col)

    # Lower spruce side-rail board (x=7..40, y=33..36)
    cv.hline(7, 40, 33, cha[5])
    cv.hline(7, 40, 34, cha[4])
    cv.hline(7, 40, 35, wood[2])
    cv.hline(7, 40, 36, dwood[0])


def _draw_bunk_bed_upper_tier_and_ladder(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    brick = pal.ramp("brick")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    stone = pal.ramp("stone")
    cwhite = pal.ramp("coolwhite")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")

    # 1. Generous 3/4 Upper Bunk Mattress, Pillow, Crimson/Navy Plaid Blanket & Wolf Pelt (x=6..41, y=6..21)
    # Cast shadow beneath upper bunk frame onto lower bunk back (y=21..23)
    cv.rect(7, 21, 40, 22, dwood[0])
    cv.hline(7, 40, 23, dwood[1])

    # Upper bunk 3/4 bedding top plane (y=6..17, 12px deep!)
    for y in range(6, 18):
        for x in range(7, 40):
            if y == 6:
                cv.px(x, y, dwood[0])
            elif 8 <= x <= 15 and 7 <= y <= 14:
                # Plump sunlit wool pillow at head of upper bunk
                if x in (8, 15) or y in (7, 14):
                    cv.px(x, y, cream[2])
                elif x + y <= 20:
                    cv.px(x, y, white[6])
                else:
                    cv.px(x, y, cream[5] if y < 12 else cream[4])
            elif x in (16, 17):
                # Crisp white folded linen sheet turn-down
                cv.px(x, y, white[6] if x == 16 else cream[4])
            else:
                # Classic Nordic Crimson & Navy Tartan Plaid Wool Blanket!
                gx = (x - 18) % 5
                gy = (y - 7) % 4
                if gx == 0 and gy == 0:
                    col = white[5]
                elif gx == 0:
                    col = navy[2] if y < 14 else navy[1]
                elif gy == 0:
                    col = blue[3] if x < 32 else navy[2]
                elif gx == 2 and gy == 2:
                    col = red[5]
                else:
                    col = red[3] if (y < 14 and x < 35) else brick[2]
                cv.px(x, y, col)

    # Upper spruce side-board & safety guard-rail (x=7..40, y=17..20)
    cv.hline(7, 40, 17, cha[6])
    cv.hline(7, 40, 18, cha[5])
    cv.hline(7, 40, 19, cha[3])
    cv.hline(7, 40, 20, dwood[0])
    # Raised safety rail bar along front-left/center of upper bunk (x=14..29, y=14..16)
    cv.rect(14, 14, 29, 16, dwood[0])
    cv.hline(15, 28, 15, cedar[5])

    # Fluffy Silver-Grey Wolf Fur Pelt draped organically over upper bunk & hanging over rail (x=27..38, y=8..21)
    pelt_poly = [(28, 8), (37, 8), (38, 14), (36, 20), (32, 21), (28, 19), (27, 12)]

    def _wolf_pelt(x: int, y: int) -> RGBA:
        border = (x in (27, 38) or y in (8, 21) or (y >= 19 and x in (28, 36)))
        if border:
            return stone[0]
        # Organic V-chevron wolf fur locks radiating from darker dorsal spine (cx=32.5)
        spine_d = abs(x - 32.5)
        v_lock = ((int(spine_d * 1.5) + y) % 3)
        if spine_d < 1.3 and 9 <= y <= 17:
            return stone[2] if v_lock == 0 else stone[3]  # dark silver dorsal guard-hair stripe!
        if y <= 14 and x <= 35:
            return cwhite[5] if v_lock == 0 else (stone[6] if v_lock == 1 else stone[4])
        return stone[5] if v_lock == 0 else (stone[4] if v_lock == 1 else stone[2])

    cv.fill_polygon(pelt_poly, _wolf_pelt)

    # 2. Four Heavy Front Corner Spruce Posts with 3/4 Beveled Caps & Iron Brackets
    # Front-left post (x=4..7, y=4..45) & Front-right post (x=40..43, y=4..45)
    for fx0 in (4, 40):
        # 3/4 post top cap (y=3..5) + rear post top cap (y=2..3)
        rx0 = 7 if fx0 == 4 else 37
        cv.rect(rx0, 2, rx0 + 2, 3, dwood[0])
        cv.px(rx0 + 1, 2, cedar[5])

        cv.rect(fx0, 4, fx0 + 3, 5, dwood[0])
        cv.hline(fx0 + 1, fx0 + 2, 4, cedar[6])
        for y in range(6, 46):
            cv.px(fx0, y, dwood[0])
            cv.px(fx0 + 3, y, dwood[0])
            if y in (18, 19, 34, 35):
                # Wrought-iron joint bracket & rivet at rail intersections
                cv.px(fx0 + 1, y, steel[5] if y in (18, 34) else kuro[2])
                cv.px(fx0 + 2, y, kuro[2])
            else:
                cv.px(fx0 + 1, y, cha[6] if y < 28 else cha[5])
                cv.px(fx0 + 2, y, cha[4] if y < 28 else wood[3])
        cv.hline(fx0, fx0 + 3, 45, dwood[0])

    # 3. Sturdy Spruce Climbing Ladder Hooked onto Front-Right (x=30..38, y=15..45)
    # Iron hooks curving over upper bunk rail at y=15..17
    for lx in (31, 37):
        cv.rect(lx, 15, lx + 1, 17, kuro[1])
        cv.px(lx, 15, steel[5])
        # Vertical spruce ladder stiles descending to floor (y=17..45)
        for y in range(17, 46):
            cv.px(lx - 1, y, dwood[0])
            cv.px(lx, y, cedar[5] if y % 5 != 0 else cha[5])
            cv.px(lx + 1, y, wood[2])
        cv.hline(lx - 1, lx + 1, 45, dwood[0])

    # Four sunlit horizontal rungs across ladder (y=22, 28, 34, 40)
    for ry in (22, 28, 34, 40):
        cv.hline(31, 36, ry - 1, dwood[0])
        cv.hline(31, 36, ry, cedar[6])
        cv.hline(31, 36, ry + 1, wood[1])


def build_expedition_bunk_bed(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_bunk_bed_lower_tier_and_gear(cv, pal)
    _draw_bunk_bed_upper_tier_and_ladder(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 5: sn-f18-in-onsen-cedar-soaking-tub.png (3x3 = 48x48px, furniture)
# Indoor Iron-Hooped Round Cedar Hot-Tub brimming with steaming celeste
# hot-spring water, wooden step-stool & floating tray.
# ===========================================================================


def _draw_cedar_soaking_tub_and_water(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    cwhite = pal.ramp("coolwhite")
    white = pal.ramp("white")
    blue = pal.ramp("blue")
    orange = pal.ramp("orange")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded Wet Slate Puddle & 2-Tone Contact Shadow (y=32..46)
    cv.contact_shadow_ellipse(22.5, 35.5, 19.2, 6.8, asphalt[0], pave[0])
    cv.contact_shadow_ellipse(33.5, 42.0, 10.5, 3.8, asphalt[0], pave[0])

    # 2. Vertical Cylindrical Cedar Stave Wall + Two Heavy Iron Hoops (cx=22.0, rx=17.2)
    cx, top_cy, rx, ry = 22.0, 16.5, 17.2, 9.8
    tub_drop = 15  # vertical front stave wall height below ellipse equator

    for x in range(int(cx - rx), int(cx + rx) + 1):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        front_rim_y = int(round(top_cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
        bot_y = front_rim_y + tub_drop
        is_stave_seam = ((x - 5) % 4 == 0)

        for y in range(int(top_cy), bot_y + 1):
            if abs(nx) > 0.93 or y == bot_y:
                cv.px(x, y, dwood[0])
                continue
            rel_y = y - front_rim_y
            # Two heavy forged iron hoops curving cleanly with the 3/4 barrel contour!
            in_hoop_1 = (3 <= rel_y <= 5)
            in_hoop_2 = (10 <= rel_y <= 12)
            if in_hoop_1 or in_hoop_2:
                hoop_top = (rel_y in (3, 10))
                if abs(x - 19) <= 1:
                    # Forged iron tension lug & bright rivet on front of hoop!
                    cv.px(x, y, steel[6] if hoop_top else kuro[2])
                elif nx < -0.25:
                    cv.px(x, y, steel[4] if hoop_top else kuro[2])
                elif nx < 0.35:
                    cv.px(x, y, steel[5] if hoop_top else kuro[3])
                else:
                    cv.px(x, y, kuro[2] if hoop_top else kuro[0])
            elif is_stave_seam:
                cv.px(x, y, cha[2] if nx < 0.3 else dwood[2])
            else:
                # Warm cylindrical cedar stave shading (sunlit left-center -> deep right shadow)
                if nx < -0.45:
                    col = cha[4]
                elif nx < 0.10:
                    col = cha[6] if rel_y < 8 else cha[5]
                elif nx < 0.55:
                    col = cha[5] if rel_y < 8 else cha[4]
                else:
                    col = cha[3] if rel_y < 8 else wood[2]
                cv.px(x, y, col)

    # 3. Thick Beveled 3/4 Cedar Tub Rim + Steaming Celeste Geothermal Water (cx=22.0, cy=16.5)
    def _tub_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r = math.hypot(nx, ny)
        if r > 0.93:
            return dwood[0]
        if r > 0.78:
            # Thick pale-warm cedar stave rim with radial stave joints
            angle_seg = int((math.atan2(ny, nx) + math.pi) / (math.pi / 8))
            joint = (abs(((math.atan2(ny, nx) + math.pi) * 8 / math.pi) - angle_seg) < 0.08)
            if joint:
                return cha[3]
            return cha[7] if (nx + ny < 0.15) else cedar[4]
        if r > 0.72:
            return dwood[1]  # inner rim lip outline

        # Inside tub: wet cedar inner wall visible along north edge (ny < -0.45) for true 3/4 depth!
        if ny < -0.46 and math.hypot(nx, (ny + 0.16) * 1.05) > 0.66:
            return cha[3] if ((x - 5) % 4 != 0) else dwood[2]

        # Brimming Luminous Celeste Hot-Spring Water!
        wr = math.hypot(nx * 1.1, (ny - 0.05) * 1.15)
        if 0.44 <= wr <= 0.52 and (x + y) % 2 == 0:
            return white[6]  # outer concentric water ripple glint
        if 0.18 <= wr <= 0.24:
            return cwhite[5]  # inner warm ripple ring
        if nx + ny < -0.22:
            return glass[6]
        if nx + ny < 0.22:
            return glass[5] if (x * 3 + y) % 5 != 0 else teal[4]
        return glass[4] if wr < 0.62 else teal[2]

    cv.fill_ellipse(cx, top_cy, rx, ry, _tub_top_shader)

    # 4. Folded White Onsen Bath Towel on Upper-Left Rim with crisp cool-slate contour (x=7..15, y=8..13)
    towel_pts = [(8, 9), (14, 8), (15, 11), (9, 13)]
    cv.fill_polygon([(7, 9), (14, 7), (16, 11), (9, 14)], lambda _x, _y: cwhite[0])
    cv.fill_polygon(towel_pts, lambda x, y: (
        blue[4] if x == 11 else (white[6] if y <= 10 else cwhite[4])
    ))

    # 5. Floating Cedar Sake/Mead Tray Inside Celeste Hot Water (x=22..32, y=14..20)
    # Soft dark water-refraction shadow under tray
    cv.rect(22, 18, 32, 20, teal[1])
    # Cedar raft tray top (x=22..31, y=15..19)
    cv.rect(22, 15, 31, 19, cha[1])
    cv.rect(23, 15, 30, 18, cha[6])
    cv.hline(23, 30, 18, cha[4])
    # Tiny white porcelain carafe + two glowing warm cups on tray!
    cv.rect(24, 13, 26, 16, white[6])
    cv.vline(23, 13, 15, cwhite[1])
    cv.px(25, 12, orange[4])  # wooden stopper
    cv.vline(26, 14, 16, cwhite[3])
    # Cup 1 & Cup 2
    cv.rect(28, 15, 29, 16, white[6])
    cv.px(28, 15, orange[4])
    cv.rect(29, 17, 30, 18, cwhite[5])

    # 6. Crisp Binary-Alpha Rising Steam Wisps Above Hot-Spring Water (visible on both light & dark!)
    steam_wisps = [
        # Left S-curve steam plume
        [(16, 12, cwhite[3]), (15, 11, cwhite[5]), (15, 10, white[6]), (16, 9, cwhite[3]),
         (17, 8, cwhite[4]), (17, 7, cwhite[2]), (16, 6, cwhite[4]), (15, 5, cwhite[2]), (16, 3, cwhite[1])],
        # Center tall steam plume
        [(22, 11, cwhite[4]), (21, 10, white[6]), (21, 9, cwhite[4]), (22, 8, white[6]),
         (23, 7, cwhite[3]), (23, 6, cwhite[4]), (22, 5, cwhite[2]), (21, 4, cwhite[3]),
         (21, 3, cwhite[2]), (22, 1, cwhite[1])],
        # Right gentle curl above sake tray
        [(29, 10, cwhite[3]), (30, 9, white[6]), (30, 8, cwhite[4]), (29, 7, cwhite[3]),
         (28, 6, cwhite[2]), (29, 4, cwhite[1])],
    ]
    for plume in steam_wisps:
        for sx, sy, scol in plume:
            cv.px(sx, sy, scol)


def _draw_tub_step_stool_and_bucket(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    cedar = pal.ramp("cedar")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    glass = pal.ramp("glass")

    # 1. Foreground-Right 3/4 Cedar Step-Stool snug against tub front (x=21..36, y=35..45)
    # Sturdy side leg blocks (left x=22..24, right x=33..35, y=38..45)
    for lx in (22, 33):
        cv.rect(lx, 38, lx + 2, 45, dwood[0])
        cv.vline(lx + 1, 39, 44, cha[4] if lx == 22 else wood[3])
    # Cross stretcher bar under stool (x=24..33, y=42..43)
    cv.hline(24, 33, 42, wood[2])
    cv.hline(24, 33, 43, dwood[0])

    # 3/4 Slatted Cedar Step-Stool Top (two wide planks at y=35..39, x=21..36)
    for y in range(35, 40):
        inset = 1 if y == 35 else 0
        for x in range(21 + inset, 37 - inset):
            if x in (21 + inset, 36 - inset) or y in (35, 39):
                cv.px(x, y, dwood[0])
            elif y == 37:
                cv.px(x, y, dwood[1])  # gap between the two step planks!
            else:
                cv.px(x, y, cha[7] if (y == 36 and x < 31) else (cha[6] if x < 32 else cedar[4]))

    # 2. Companion Iron-Hooped Cedar Bath Bucket (`Oke`) on right (x=38..45, y=29..39)
    for y in range(31, 40):
        for x in range(38, 46):
            if x in (38, 45) or y == 39:
                cv.px(x, y, dwood[0])
            elif y in (33, 37):
                cv.px(x, y, steel[4] if x < 42 else kuro[2])
            else:
                cv.px(x, y, cha[6] if x <= 40 else (cha[4] if x <= 42 else wood[2]))
    # Bucket oval mouth brimming with celeste water (cx=41.5, cy=31.0, rx=3.6, ry=1.8)
    cv.fill_ellipse(41.5, 31.0, 3.6, 1.8, lambda _x, _y, nx, ny: (
        dwood[0] if math.hypot(nx, ny) > 0.80 else (glass[5] if nx < 0.1 else glass[3])
    ))


def build_onsen_cedar_soaking_tub(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_cedar_soaking_tub_and_water(cv, pal)
    _draw_tub_step_stool_and_bucket(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 6: sn-f18-in-viking-iron-strongbox.png (3x2 = 48x32px, furniture)
# Heavy Iron-Banded Oak Viking Sea-Chest (`Mastermyr` style) overflowing
# with silver arm-rings, gold coins & sapphire goblet.
# ===========================================================================


def _draw_mastermyr_sea_chest_body_and_lid(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone floor contact shadow beneath trapezoid Viking sea-chest (x=3..44, y=25..30)
    cv.contact_shadow_band(3, 25, 44, 30, asphalt[0], pave[0])

    # 2. Propped-Open Domed Iron-Banded Lid (tilted back in 3/4 view: x=7..40, y=2..13)
    # Curved exterior oak & wrought-iron top band visible along y=2..6
    for y in range(2, 7):
        arch = 2 if y == 2 else (1 if y == 3 else 0)
        lx, rx = 7 + arch, 40 - arch
        for x in range(lx, rx + 1):
            if y == 2 or x in (lx, rx):
                cv.px(x, y, kuro[0])
            elif x in (8, 9, 17, 18, 29, 30, 38, 39):
                # 4 Wrought-iron lid straps curving over arched Mastermyr lid!
                cv.px(x, y, steel[5] if y <= 4 else steel[3])
            else:
                cv.px(x, y, cha[5] if (y <= 4 and x < 30) else cha[3])

    # Recessed dark underside of open lid (x=7..40, y=6..13) framing the glittering hoard!
    cv.box_outline(7, 6, 40, 13, kuro[0])
    for y in range(7, 13):
        for x in range(8, 40):
            if x in (9, 17, 30, 38):
                # Interior iron hinge straps with bright rivets
                cv.px(x, y, steel[4] if y % 3 == 0 else kuro[2])
            else:
                cv.px(x, y, dwood[1] if y < 10 else dwood[2])

    # 3. Trapezoidal Mastermyr Oak Sea-Chest Body (`x=5..42`, `y=14..28`)
    # Authentic Mastermyr Viking chest tapers slightly inward from bottom (x=5..42) to top rim (x=7..40)!
    for y in range(14, 29):
        taper = 2 if y <= 16 else (1 if y <= 21 else 0)
        lx = 5 + taper
        rx = 42 - taper
        # Extended Mastermyr side stiles form stout feet at y=27..28 (center arch open at y=27..28!)
        for x in range(lx, rx + 1):
            if y >= 27 and 11 <= x <= 36:
                if y == 27:
                    cv.px(x, y, kuro[0])  # crisp bottom edge of chest belly above floor shadow
                continue

            if x in (lx, rx) or y == 28:
                cv.px(x, y, kuro[0])
            elif y in (14, 15):
                # Heavy iron-bound upper chest rim lip
                cv.px(x, y, steel[4] if y == 14 else kuro[2])
            elif x <= lx + 3 or x >= rx - 3:
                # Stout corner oak stiles with iron corner brackets
                is_bracket = y in (17, 18, 24, 25)
                if is_bracket:
                    cv.px(x, y, steel[4] if x < 24 else steel[3])
                else:
                    cv.px(x, y, cha[4] if x < 24 else wood[2])
            elif x in (14, 15, 32, 33):
                # Vertical riveted Mastermyr wrought-iron reinforcing bands across oak chest front!
                rivet = (y in (17, 21, 25) and x in (14, 32))
                cv.px(x, y, steel[6] if rivet else (steel[3] if x in (14, 32) else kuro[1]))
            else:
                # Aged horizontal Nordic oak planks (4px courses)
                seam = (y in (19, 23))
                if seam:
                    cv.px(x, y, dwood[1])
                elif x < 26:
                    cv.px(x, y, cha[4] if y < 22 else cha[3])
                else:
                    cv.px(x, y, cha[3] if y < 22 else wood[2])

    # 4. Central Forged Iron Lock Escutcheon & Hasp Plate (x=21..26, y=15..23)
    cv.rect(21, 15, 26, 22, kuro[0])
    cv.rect(22, 16, 25, 21, steel[3])
    cv.hline(22, 25, 16, steel[5])
    cv.px(22, 16, steel[6])
    cv.px(25, 16, steel[5])
    # Keyhole slot in center of iron lock plate
    cv.px(23, 18, kuro[0])
    cv.px(24, 18, kuro[0])
    cv.vline(23, 19, 20, kuro[0])

    # 5. Forged Iron Sea-Chest Carrying Rings on Left & Right Ends (x=2..5 & x=42..45, y=18..23)
    for rx0, side in [(2, -1), (42, 1)]:
        cv.rect(rx0, 19, rx0 + 3, 23, kuro[0])
        cv.px(rx0 + 1, 20, steel[5] if side < 0 else steel[4])
        cv.px(rx0 + 2, 20, steel[4])
        cv.rect(rx0 + 1, 21, rx0 + 2, 22, asphalt[0])  # ring hole!
        cv.px(rx0 + (3 if side < 0 else 0), 19, steel[5])


def _draw_viking_treasure_hoard(cv: PixelCanvas, pal: PaletteBank) -> None:
    orange = pal.ramp("orange")
    yellow = pal.ramp("yellow")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    blue = pal.ramp("blue")
    navy = pal.ramp("navy")
    red = pal.ramp("red")
    cha = pal.ramp("cha")

    # 1. Overflowing Mound of Glittering Gold Coins & Bullion Inside Chest (x=9..38, y=9..15)
    for y in range(9, 16):
        arch = max(0, 12 - y) * 2
        gx0 = 9 + arch
        gx1 = 38 - arch
        for x in range(gx0, gx1 + 1):
            coin_hash = (x * 7 + y * 13) % 9
            if y == 9 or x in (gx0, gx1):
                cv.px(x, y, orange[2])
            elif coin_hash == 0:
                cv.px(x, y, white[6])  # crisp gold specular sparkle!
            elif coin_hash in (1, 2):
                cv.px(x, y, yellow[5])
            elif coin_hash in (3, 4, 5):
                cv.px(x, y, orange[5] if x < 28 else orange[4])
            elif coin_hash == 6:
                cv.px(x, y, orange[3])
            else:
                cv.px(x, y, cha[6])

    # Crimson garnet/ruby Viking disc brooch gleaming on left mound (x=11..14, y=11..13)
    cv.rect(11, 11, 13, 13, orange[5])
    cv.px(12, 12, red[4])
    cv.px(11, 11, white[6])

    # 2. Twisted Viking Silver Arm-Rings (`Baugr`) & Silver Chain Draping Over Front Chest Rim!
    # Ring 1: Coiled silver torc/arm-ring hanging boldly over left-front iron rim (x=13..20, y=12..19)
    arm_ring_px = [
        (14, 12, white[6]), (15, 12, cwhite[5]), (16, 11, white[6]), (17, 12, steel[5]),
        (18, 13, white[6]), (19, 14, cwhite[4]), (19, 15, steel[5]), (19, 16, white[6]),
        (18, 17, cwhite[5]), (17, 18, steel[4]), (15, 18, white[6]), (14, 17, cwhite[4]),
        (13, 16, steel[5]), (13, 15, white[6]),
    ]
    for ax, ay, acol in arm_ring_px:
        # Dark silver contour drop-shadow 1px below/right so silver pops off gold & oak!
        cv.px(ax + 1, ay + 1, kuro[0])
    for ax, ay, acol in arm_ring_px:
        cv.px(ax, ay, acol)

    # Ring 2: Prominent C-shaped Viking silver oath-ring (`Baugr`) nestled on right hoard (x=33..38, y=10..15)
    ring2_px = [
        (34, 10, white[6]), (35, 10, cwhite[5]), (36, 10, white[6]),
        (37, 11, cwhite[4]), (37, 12, steel[5]), (37, 13, white[6]),
        (36, 14, cwhite[5]), (34, 14, steel[5]), (33, 13, white[6]),
    ]
    for ax, ay, _ in ring2_px:
        cv.px(ax + 1, ay + 1, kuro[1])
    for ax, ay, acol in ring2_px:
        cv.px(ax, ay, acol)

    # 3. Ornate Jeweled Sapphire & Gold Chalice / Goblet in Right-Center Hoard (x=25..31, y=6..15)
    # Tilted slightly right as it nestles deep in gold coins!
    cv.hline(26, 30, 6, cha[1])  # crisp top dark-gold contour
    cv.hline(26, 30, 7, yellow[5])
    cv.px(25, 8, orange[4])
    cv.px(31, 8, orange[3])
    for y in range(8, 12):
        inset = 1 if y == 11 else 0
        for x in range(26 + inset, 31 - inset):
            if x == 26 + inset and y <= 9:
                cv.px(x, y, white[6])  # bright jewel glint on sapphire cup!
            elif x <= 28:
                cv.px(x, y, blue[4] if y <= 9 else blue[3])
            else:
                cv.px(x, y, blue[2] if y <= 9 else navy[1])
    # Gold stem & faceted sapphire boss node rising from coins (x=27..29, y=12..14)
    cv.hline(27, 29, 12, orange[5])
    cv.px(28, 13, blue[4])
    cv.hline(27, 29, 14, yellow[5])

    # 4. Spilled Gold Coins & Silver Hack-Silver Ring on Floor in Front of Chest (y=27..30)
    # Floor coin cluster 1 (front-left, x=11..16, y=28..29)
    cv.rect(12, 28, 14, 29, orange[4])
    cv.px(12, 28, yellow[5])
    cv.px(13, 29, cha[1])
    cv.px(16, 29, orange[5])
    # Floor silver arm-ring & gold coin (front-right, x=31..37, y=28..30)
    cv.hline(32, 34, 28, white[6])
    cv.px(31, 29, cwhite[4])
    cv.px(35, 29, steel[4])
    cv.hline(32, 34, 30, kuro[1])
    cv.px(37, 28, yellow[5])
    cv.px(38, 28, orange[3])


def build_viking_iron_strongbox(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_mastermyr_sea_chest_body_and_lid(cv, pal)
    _draw_viking_treasure_hoard(cv, pal)
    return cv.to_image()


# ===========================================================================
# Staging, Mechanical Palette/Alpha Verification & CLI Entrypoint
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("sn-f18-in-nordic-ale-bar-counter.png", (80, 48), build_nordic_ale_bar_counter),
    ("sn-f18-in-wool-spinning-loom.png", (48, 48), build_wool_spinning_loom),
    ("sn-f18-in-apothecary-frost-shelf.png", (64, 48), build_apothecary_frost_shelf),
    ("sn-f18-in-expedition-bunk-bed.png", (48, 48), build_expedition_bunk_bed),
    ("sn-f18-in-onsen-cedar-soaking-tub.png", (48, 48), build_onsen_cedar_soaking_tub),
    ("sn-f18-in-viking-iron-strongbox.png", (48, 32), build_viking_iron_strongbox),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f43_snow_interiors_d_") as tmp:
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
                f"[{status}] {filename:42s} {rep.width:3d}x{rep.height:<3d} "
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
            print(f"F43 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F43 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F43 Snow-North Indoor Tavern, Kennel & Treasury Furniture D (6 PNGs)"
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
