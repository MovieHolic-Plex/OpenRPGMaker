#!/usr/bin/env python3
"""F53 — Authentic object-gen-v2 Gold Standard Murim-Wuxia Indoor Chamber, Alchemy & Armory Furniture B.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `murim-wuxia`:
  1. mu-f18-in-canopy-luohan-bed.png          (4x4 = 64x64px, type: "furniture")
     Carved Rosewood Moon-Gate Canopy Bed (월문 발보상) hung with celadon/crimson
     silk curtains, embroidered peony quilt & porcelain headrest pillow.
  2. mu-f18-in-secret-manual-bookcase.png     (4x3 = 64x48px, type: "furniture")
     Multi-Tiered Rosewood Bogujia Curio & Martial Manual Shelf (박고책장) holding
     blue-bound martial codices, scroll tubes, celadon vase & jade seal.
  3. mu-f18-in-indoor-sword-display-stand.png (3x3 = 48x48px, type: "furniture")
     Three-Tier Carved Rosewood & Gold-Dragon Sword Rack displaying 3 prized
     Jianghu jian/dao blades with crimson tassels.
  4. mu-f18-in-poison-alchemy-workbench.png   (4x3 = 64x48px, type: "furniture")
     Tang-Clan / Apothecary Pill-Refining Workbench with copper/jade distillation
     gourd, mortar, emerald/crimson elixir vials & herb tray.
  5. mu-f18-in-meditation-taiji-cushion.png   (3x3 = 48x48px, type: "furniture")
     Raised Jade-Stone & Woven Rush Qi-Cultivation Cushion (운기조식 포단) flanked
     by mini crane incense burner & glowing pearl.
  6. mu-f18-in-money-house-abacus-counter.png (5x3 = 80x48px, type: "furniture")
     Jianghu Bank / Pawnshop High Rosewood Counter (전장 계산대) with iron spindle
     grille, wooden abacus, silver sycee ingots, scale & account ledger.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/murim-wuxia.json`
    (pv=0, av=0, #000000=0).
  - ZERO Hanja/Hangul/English text anywhere (pure geometric stitching, peony/lotus
    motifs, coin-eye medallions, and clean ruled lines only).
  - Material-colored [0] ramp contours (`darkwood[0]`, `wood[0]`, `teal[0]`,
    `red[0]`, `kuro[0]`, `steel[0]`, `navy[0]`, `stone[0]`).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/stone/silk texture."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around murim-wuxia.json returning exact opaque RGBA colors."""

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

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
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
        self, cx: float, cy: float, rx: float, ry: float, color: RGBA, *, only_empty: bool = False
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def drop_shadow(self, x0: int, y0: int, x1: int, y1: int, pal: PaletteBank) -> None:
        """Grounded 2-tone cool Jiangnan slate contact shadow with rounded corners."""
        c_deep = pal.c("pavement", 0)
        c_soft = pal.c("pavement", 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                dy = min(y - y0, y1 - y)
                if dx == 0 and dy == 0:
                    continue
                if dx + dy <= 1:
                    continue
                is_inner = dx >= 2 and y <= y1 - 1
                self.px(x, y, c_deep if is_inner else c_soft, only_empty=True)

    def rosewood_plank_fill(
        self, x0: int, y0: int, x1: int, y1: int, pal: PaletteBank, *, bright: int = 0, seed: int = 11
    ) -> None:
        """Rich oiled rosewood (`자단목`) plank surface with subtle warm grain streaks."""
        for y in range(y0, y1 + 1):
            plank_seam = ((y - y0) % 4) == 3
            for x in range(x0, x1 + 1):
                h = dhash(x // 3, y, seed)
                if plank_seam:
                    col = pal.c("darkwood", max(1, 1 + bright))
                elif h < 48:
                    col = pal.c("darkwood", min(5, 2 + bright))
                elif h < 155:
                    col = pal.c("darkwood", min(5, 3 + bright))
                elif h < 220:
                    col = pal.c("cha", min(6, 2 + bright))
                else:
                    col = pal.c("cha", min(6, 3 + bright))
                self.px(x, y, col)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. mu-f18-in-canopy-luohan-bed.png (4x4 = 64x64px, type: "furniture")
#    Carved Rosewood Moon-Gate Canopy Bed (월문 발보상) hung with celadon/crimson
#    silk curtains, embroidered peony quilt & porcelain headrest pillow.
# ===========================================================================


def _draw_canopy_bed_roof_and_interior(cv: PixelCanvas, pal: PaletteBank) -> None:
    # Grounded 2-tone contact shadow beneath main bed frame & front footstool
    cv.drop_shadow(4, 52, 60, 61, pal)
    cv.drop_shadow(18, 57, 46, 62, pal)

    # --- 3/4 Upper Rosewood Canopy Roof Deck (y=2..15, x=4..59) ---
    # Stepped bevelled top cornice so 3/4 roof plane is unmistakably visible (24% roof + 30% mattress = >50% top!)
    cv.rect(6, 2, 57, 13, pal.c("darkwood", 0))
    cv.rect(4, 4, 59, 15, pal.c("darkwood", 0))
    cv.rosewood_plank_fill(6, 3, 57, 12, pal, bright=1, seed=31)

    # Coffered rosewood ceiling grid inside the 3/4 roof top plane
    cv.outline_rect(8, 4, 55, 11, pal.c("cha", 4))
    for gx in (19, 31, 43):
        cv.vline(gx, 4, 11, pal.c("darkwood", 1))
        cv.vline(gx + 1, 4, 11, pal.c("cha", 4))
    cv.hline(8, 55, 7, pal.c("darkwood", 1))
    cv.hline(8, 55, 8, pal.c("cha", 3))
    # Sunlit top-left edge highlight on canopy roof
    cv.hline(6, 56, 3, pal.c("cha", 5))
    cv.vline(5, 4, 13, pal.c("cha", 4))

    # Gilded corner lotus finials on the four canopy corners
    for fx, fy in ((5, 2), (58, 2), (4, 13), (59, 13)):
        cv.rect(fx - 1, fy, fx + 1, fy + 1, pal.c("orange", 3))
        cv.px(fx, fy, pal.c("orange", 5))

    # Carved front cornice frieze with geometric thunder-fret (`뇌문`) gold trim (y=13..16)
    cv.rect(4, 13, 59, 16, pal.c("darkwood", 1))
    cv.hline(4, 59, 13, pal.c("cha", 4))
    cv.hline(4, 59, 16, pal.c("darkwood", 0))
    for x in range(7, 56, 4):
        cv.px(x, 14, pal.c("orange", 4))
        cv.px(x + 1, 14, pal.c("orange", 3))
        cv.px(x + 1, 15, pal.c("orange", 4))
        cv.px(x + 2, 15, pal.c("cha", 5))

    # --- Interior Chamber Backdrop & Rear Lattice Screen (y=17..32, x=8..55) ---
    cv.rect(8, 17, 55, 31, pal.c("darkwood", 1))
    # Rear celadon-silk screen panels framed in rosewood stiles
    cv.rect(11, 19, 52, 29, pal.c("teal", 1))
    for x in range(12, 52):
        for y in range(20, 29):
            sh = 2 if (x + y) % 5 != 0 else 3
            if y < 23:
                sh = min(4, sh + 1)
            cv.px(x, y, pal.c("teal", sh))
    for sx in (24, 39):
        cv.vline(sx, 18, 29, pal.c("darkwood", 2))
        cv.vline(sx + 1, 18, 29, pal.c("cha", 3))

    # --- Generous 3/4 Interior Bed Deck: Woven Mat, Porcelain Pillow & Peony Quilt (y=28..45) ---
    cv.rect(7, 28, 56, 45, pal.c("darkwood", 0))
    # Pale celadon-ivory woven bamboo/silk sleeping mat (`침석`) on left head section
    for y in range(29, 45):
        for x in range(8, 55):
            weave = 4 if ((x + y) % 2 == 0) else 5
            if y >= 42:
                weave = 3
            cv.px(x, y, pal.c("cream", weave))
            if (x % 4 == 0) and (y % 2 == 0):
                cv.px(x, y, pal.c("teal", 5))
    # Celadon silk mattress piping border
    cv.hline(8, 55, 29, pal.c("teal", 3))
    cv.hline(8, 55, 44, pal.c("teal", 2))

    # --- Blue-and-White Porcelain Headrest Pillow (`청화백자 경침`, x=10..19, y=31..39) ---
    cv.rect(10, 31, 19, 39, pal.c("blue", 0))
    # Waisted concave top porcelain plane (3/4 top + front glazed face)
    cv.rect(11, 32, 18, 35, pal.c("coolwhite", 5))
    cv.hline(12, 17, 32, pal.c("white", 6))  # glossy ceramic specular ridge
    cv.rect(11, 36, 18, 38, pal.c("coolwhite", 3))
    # Cobalt-blue floral diamond motif on porcelain pillow (pure geometry, ZERO text)
    cv.px(14, 33, pal.c("blue", 3))
    cv.px(15, 33, pal.c("blue", 4))
    cv.px(13, 34, pal.c("blue", 2))
    cv.px(16, 34, pal.c("blue", 2))
    cv.hline(12, 17, 37, pal.c("blue", 2))
    cv.px(14, 37, pal.c("white", 5))
    cv.px(15, 37, pal.c("white", 5))

    # --- Embroidered Peony Crimson Silk Quilt (`모란 자수 금침`, x=22..54, y=29..44) ---
    cv.rect(22, 29, 54, 44, pal.c("red", 0))
    # Folded celadon-jade silk turnback collar on left edge of quilt (x=22..26)
    for y in range(30, 44):
        cv.px(23, y, pal.c("teal", 5 if y < 38 else 4))
        cv.px(24, y, pal.c("teal", 4 if y < 40 else 3))
        cv.px(25, y, pal.c("teal", 3))
        cv.px(26, y, pal.c("red", 1))
    # Plush crimson silk quilt body with soft 3/4 drape folds
    for y in range(30, 44):
        for x in range(27, 54):
            fold = math.sin((x - 27) * 0.45 + (y - 30) * 0.22)
            idx = 3 if fold > 0.25 else (2 if fold > -0.35 else 1)
            if y <= 32 and idx < 4:
                idx += 1
            if y >= 42:
                idx = max(1, idx - 1)
            cv.px(x, y, pal.c("red", idx))

    # Two blooming embroidered pink/gold Peony blossoms (`모란꽃`) + jade leaves on quilt
    for pcx, pcy in ((35, 35), (45, 38)):
        # Jade-emerald leaves flanking flower
        for lx, ly in ((-3, 0), (3, 0), (-2, 2), (2, -2)):
            cv.px(pcx + lx, pcy + ly, pal.c("foliage", 4))
        cv.px(pcx - 3, pcy - 1, pal.c("teal", 4))
        cv.px(pcx + 3, pcy + 1, pal.c("teal", 4))
        # Multi-layered peony petals
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            cv.px(pcx + dx, pcy + dy, pal.c("pink", 3 if dy > 0 else 4))
        cv.px(pcx - 1, pcy, pal.c("pink", 5))
        cv.px(pcx, pcy - 1, pal.c("pink", 5))
        cv.px(pcx, pcy, pal.c("orange", 5))  # golden stamen heart
        cv.px(pcx + 1, pcy, pal.c("orange", 4))


def _draw_canopy_moongate_curtains_and_base(cv: PixelCanvas, pal: PaletteBank) -> None:
    # --- Iconic Carved Rosewood Moon-Gate (`월문`) Front Frame & Spandrels (y=17..45) ---
    # Outer vertical front corner posts (`x=5..7`, `x=56..58`)
    for px0 in (5, 56):
        cv.rect(px0, 16, px0 + 2, 55, pal.c("darkwood", 0))
        cv.vline(px0 + 1, 17, 54, pal.c("cha", 3))
        cv.vline(px0, 17, 50, pal.c("darkwood", 3))

    # Circular Moon-Gate aperture centered at (31.5, 32.0) with rx=18.5, ry=15.0:
    # Upper-left & upper-right openwork lattice rosewood spandrels outside the moon-circle
    mcx, mcy, mrx, mry = 31.5, 32.5, 18.0, 14.8
    for y in range(17, 45):
        for x in range(8, 56):
            nx = (x - mcx) / mrx
            ny = (y - mcy) / mry
            r2 = nx * nx + ny * ny
            if r2 >= 1.08:
                # Openwork rosewood fretwork spandrel
                if (x + y) % 3 == 0 or x in (8, 55) or y == 17:
                    cv.px(x, y, pal.c("darkwood", 2 if y > 30 else 3))
                elif (x - y) % 4 == 0 and y < 28:
                    cv.px(x, y, pal.c("cha", 4))
                else:
                    cv.px(x, y, pal.c("darkwood", 0))
            elif 0.94 <= r2 < 1.08:
                # Carved circular moon-gate rosewood & gold bead rim!
                is_lit = (nx + ny) < 0.1
                cv.px(x, y, pal.c("orange", 4) if is_lit else pal.c("cha", 3))
            elif 0.87 <= r2 < 0.94:
                cv.px(x, y, pal.c("darkwood", 0))

    # --- Draped Celadon Valance & Tied-Back Crimson Silk Curtains (`휘장`, y=17..44) ---
    # Scalloped celadon-jade silk top valance across moon-gate crown (y=17..22)
    for x in range(12, 52):
        dip = int(1.8 * math.sin((x - 12) * 0.35))
        vy1 = 20 + max(0, dip)
        for y in range(17, vy1 + 1):
            sh = 5 if y == 17 else (4 if y == 18 else 3)
            cv.px(x, y, pal.c("teal", sh))
        cv.px(x, vy1 + 1, pal.c("orange", 4))  # gold fringe trim

    # Left & right gathered crimson brocade curtains tied back with golden silk cords & tassels
    for side in (-1, 1):
        cx_post = 11 if side < 0 else 52
        for y in range(18, 45):
            t = (y - 18) / 26.0
            # Curtain sweeps inward near top, gathers tight at waist y=33, flares slightly below
            waist = abs(t - 0.58)
            span = int(2.2 + 5.2 * waist)
            x_start = cx_post - (2 if side < 0 else span)
            x_end = cx_post + (span if side < 0 else 2)
            for x in range(x_start, x_end + 1):
                fold = (x - x_start) % 3
                tone = 4 if fold == 0 else (3 if fold == 1 else 2)
                if y > 38:
                    tone = max(1, tone - 1)
                cv.px(x, y, pal.c("red", tone))
            # Dark crimson contour on inner curtain edge
            inner_x = x_end if side < 0 else x_start
            cv.px(inner_x, y, pal.c("red", 0))

        # Golden tie-back sash at y=33 + hanging gold/crimson silk tassel (y=34..41)
        tx = 12 if side < 0 else 51
        cv.hline(tx - 3, tx + 3, 33, pal.c("orange", 4))
        cv.px(tx, 33, pal.c("orange", 5))
        cv.px(tx, 34, pal.c("orange", 5))
        cv.vline(tx, 35, 40, pal.c("orange", 4))
        cv.vline(tx - 1, 37, 40, pal.c("red", 3))
        cv.vline(tx + 1, 37, 40, pal.c("orange", 3))

    # --- Carved Rosewood Platform Bed Apron, Cabriole Legs & Stepped Footstool (y=45..60) ---
    # Bed deck front edge & recessed waist (`속요`)
    cv.hline(5, 58, 45, pal.c("cha", 4))
    cv.hline(5, 58, 46, pal.c("darkwood", 3))
    cv.hline(6, 57, 47, pal.c("darkwood", 0))
    # Carved rosewood front apron (`아판`, y=48..52) with gilded scrollwork & jade cabochon
    cv.rect(5, 48, 58, 52, pal.c("darkwood", 2))
    cv.hline(6, 57, 48, pal.c("cha", 3))
    cv.hline(5, 58, 52, pal.c("darkwood", 0))
    for ax in (13, 22, 41, 50):
        cv.hline(ax - 2, ax + 2, 50, pal.c("cha", 4))
        cv.px(ax, 49, pal.c("orange", 3))
    # Central gilded lotus medallion on apron
    cv.rect(29, 49, 34, 51, pal.c("orange", 3))
    cv.rect(30, 49, 33, 50, pal.c("orange", 5))
    cv.px(31, 50, pal.c("teal", 4))
    cv.px(32, 50, pal.c("teal", 4))

    # Heavy curved corner cabriole legs (`호족`, y=52..58)
    for lx in (5, 55):
        cv.rect(lx, 52, lx + 3, 57, pal.c("darkwood", 0))
        cv.vline(lx + 1, 52, 57, pal.c("cha", 3))
        cv.vline(lx + 2, 52, 56, pal.c("darkwood", 2))
        cv.hline(lx, lx + 3, 58, pal.c("orange", 3))  # brass foot shoe

    # Low 3/4 Rosewood Stepping Footstool (`답상`, x=19..44, y=53..60) centered in front
    cv.rect(19, 53, 44, 60, pal.c("darkwood", 0))
    cv.rosewood_plank_fill(20, 54, 43, 56, pal, bright=2, seed=77)
    cv.hline(20, 43, 54, pal.c("cha", 5))
    cv.hline(20, 43, 57, pal.c("darkwood", 1))
    cv.rect(20, 58, 43, 59, pal.c("darkwood", 2))
    # Carved arch cutout under footstool revealing shadow
    cv.rect(25, 59, 38, 60, pal.c("pavement", 0))
    # Neat pair of embroidered silk indoor slippers resting on the footstool top!
    for sx in (27, 34):
        cv.rect(sx, 54, sx + 2, 56, pal.c("teal", 4))
        cv.px(sx + 1, 54, pal.c("white", 5))
        cv.px(sx + 1, 56, pal.c("red", 3))


def build_canopy_luohan_bed(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 64)
    _draw_canopy_bed_roof_and_interior(cv, pal)
    _draw_canopy_moongate_curtains_and_base(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. mu-f18-in-secret-manual-bookcase.png (4x3 = 64x48px, type: "furniture")
#    Multi-Tiered Rosewood Bogujia Curio & Martial Manual Shelf (박고책장) holding
#    blue-bound martial codices, scroll tubes, celadon vase & jade seal.
# ===========================================================================


def _draw_bogujia_frame_and_cabinet(cv: PixelCanvas, pal: PaletteBank) -> None:
    # Grounded 2-tone contact shadow
    cv.drop_shadow(4, 41, 60, 46, pal)

    # --- Stepped Asymmetric 3/4 Bogujia Rosewood Frame ---
    # Left/Center High Crown Wing (`x=5..42, y=2..35`) + Stepped Right Curio Wing (`x=41..58, y=7..35`)
    # 3/4 Top Bevel Planes (polished rosewood top decks clearly visible from above!)
    cv.rect(5, 2, 42, 8, pal.c("darkwood", 0))
    cv.rosewood_plank_fill(6, 3, 41, 7, pal, bright=2, seed=19)
    cv.hline(6, 41, 3, pal.c("cha", 5))
    cv.hline(5, 42, 8, pal.c("cha", 4))
    # Upturned scroll-ear finials (`권초`) at ends of high top crown
    cv.rect(4, 2, 5, 4, pal.c("cha", 4))
    cv.px(4, 2, pal.c("orange", 4))
    cv.rect(42, 2, 43, 4, pal.c("cha", 4))
    cv.px(43, 2, pal.c("orange", 4))

    # Stepped right wing 3/4 top deck (`x=42..58, y=7..12`)
    cv.rect(42, 7, 58, 12, pal.c("darkwood", 0))
    cv.rosewood_plank_fill(43, 8, 57, 11, pal, bright=2, seed=23)
    cv.hline(43, 57, 8, pal.c("cha", 5))
    cv.hline(42, 58, 12, pal.c("cha", 4))
    cv.rect(58, 7, 59, 9, pal.c("cha", 4))

    # Deep shadowed interior backing behind open curio niches (warm dark lacquer & pale silk backing)
    cv.rect(6, 9, 41, 34, pal.c("darkwood", 1))
    cv.rect(42, 13, 57, 34, pal.c("darkwood", 1))
    # Pale Jiangnan silk wall-showings inside cubbies so blue codices & celadon pop crisply!
    cv.rect(8, 10, 24, 20, pal.c("wood", 2))      # Cubby A1: upright martial codices
    cv.rect(27, 10, 39, 18, pal.c("wood", 2))     # Cubby A2: upper curio / scroll stand
    cv.rect(8, 23, 21, 33, pal.c("wood", 2))      # Cubby C: bamboo/brocade scroll tubes
    cv.rect(24, 21, 39, 33, pal.c("wood", 2))     # Cubby D: imperial jade sect seal
    cv.rect(43, 14, 56, 25, pal.c("wood", 2))     # Cubby B: Longquan celadon plum vase
    cv.rect(43, 28, 56, 33, pal.c("wood", 2))     # Cubby E: flat stacked manuals

    # --- Staggered Bogujia Rosewood Uprights & Horizontal Shelf Decks (with 2px 3/4 depth) ---
    # Outer vertical stiles (`x=5..7`, `x=40..42`, `x=56..58`)
    for sx in (5, 40, 56):
        top_y = 8 if sx < 50 else 12
        cv.rect(sx, top_y, sx + 2, 35, pal.c("darkwood", 0))
        cv.vline(sx + 1, top_y, 34, pal.c("cha", 3))

    # Internal staggered dividers creating authentic `박고가` stepped labyrinth geometry
    cv.rect(25, 9, 26, 21, pal.c("darkwood", 0))
    cv.vline(25, 9, 21, pal.c("cha", 3))
    cv.rect(22, 21, 23, 34, pal.c("darkwood", 0))
    cv.vline(22, 21, 34, pal.c("cha", 3))

    # Staggered horizontal shelves (each with lit 1px top lip + dark bottom thickness)
    for x0, x1, sy in ((7, 26, 21), (25, 40, 19), (42, 56, 26)):
        cv.hline(x0, x1, sy, pal.c("cha", 4))
        cv.hline(x0, x1, sy + 1, pal.c("darkwood", 0))
        # Decorative corner fret brackets (`아자문` corner ticks)
        cv.px(x0 + 1, sy + 2, pal.c("cha", 3))
        cv.px(x1 - 1, sy + 2, pal.c("cha", 3))

    # --- Lower Rosewood Double-Door Base Cabinet & Drawers (y=34..44, x=5..58) ---
    cv.rect(5, 34, 58, 43, pal.c("darkwood", 0))
    cv.hline(5, 58, 34, pal.c("cha", 5))  # waist counter ledge
    cv.hline(6, 57, 35, pal.c("darkwood", 3))

    # Three recessed rosewood cabinet bays (`x=8..22`, `x=25..39`, `x=42..55`, y=36..41)
    for bx0, bx1 in ((8, 22), (25, 39), (42, 55)):
        cv.rect(bx0, 36, bx1, 41, pal.c("darkwood", 2))
        cv.outline_rect(bx0, 36, bx1, 41, pal.c("darkwood", 1))
        cv.hline(bx0 + 1, bx1 - 1, 36, pal.c("cha", 3))
        mid_x = (bx0 + bx1) // 2
        cv.vline(mid_x, 36, 41, pal.c("darkwood", 0))
        # Circular gilded brass moon-escutcheon (`면엽` round lockplate) in center!
        cv.rect(mid_x - 1, 38, mid_x + 1, 39, pal.c("orange", 4))
        cv.px(mid_x, 38, pal.c("orange", 5))

    # Carved base corner feet (`y=43..45`)
    for fx in (5, 22, 39, 55):
        cv.rect(fx, 43, fx + 3, 44, pal.c("darkwood", 0))
        cv.hline(fx + 1, fx + 2, 43, pal.c("cha", 3))
        cv.hline(fx, fx + 3, 45, pal.c("darkwood", 1))


def _draw_bogujia_manuals_scrolls_and_curios(cv: PixelCanvas, pal: PaletteBank) -> None:
    # --- 1. Top Roof Curio: Small Cinnabar Incense Jar on Left Crown (`x=12..17, y=1..6`) ---
    cv.rect(12, 2, 17, 6, pal.c("red", 0))
    cv.rect(13, 3, 16, 5, pal.c("red", 3))
    cv.px(13, 3, pal.c("pink", 4))
    cv.hline(13, 16, 2, pal.c("orange", 4))  # brass lid

    # --- 2. Cubby A1 (`x=8..24, y=10..20`): Blue-Bound Thread-Stitched Martial Codices (`선장본 비급`) ---
    # 5 upright indigo/cobalt martial manuals with crisp white 4-stitch spine bindings (ZERO text!)
    book_specs = [
        (9, 11, 2, "navy", 2),
        (12, 10, 3, "blue", 2),
        (15, 11, 2, "blue", 3),
        (18, 10, 3, "navy", 3),
    ]
    for bx, by0, bw, bramp, bidx in book_specs:
        cv.rect(bx, by0, bx + bw - 1, 20, pal.c(bramp, bidx))
        cv.vline(bx, by0, 20, pal.c(bramp, bidx + 1))
        cv.hline(bx, bx + bw - 1, by0, pal.c("cream", 5))  # top page block visible in 3/4!
        # Traditional Chinese/Wuxia `선장본` white silk spine stitches (pure 1px horizontal ticks)
        for sy in (by0 + 2, by0 + 5, by0 + 8):
            if sy <= 19:
                cv.px(bx, sy, pal.c("white", 6))
    # Slightly leaning 5th manual (`x=21..24, y=12..20`)
    cv.line(21, 12, 23, 20, pal.c("blue", 4))
    cv.line(22, 12, 24, 20, pal.c("blue", 2))
    cv.px(21, 14, pal.c("white", 6))
    cv.px(22, 17, pal.c("white", 6))

    # --- 3. Cubby A2 (`x=27..39, y=10..18`): Open Secret Manual on Slanted Lectern ---
    cv.rect(28, 12, 38, 18, pal.c("blue", 1))
    cv.rect(29, 12, 33, 17, pal.c("cream", 6))  # left leaf
    cv.rect(34, 12, 37, 17, pal.c("cream", 5))  # right leaf
    cv.vline(33, 12, 17, pal.c("cream", 2))     # center gutter
    # Pure geometric meridian diagram dots (acupoint circles connected by hairlines, zero letters!)
    cv.px(30, 14, pal.c("red", 3))
    cv.px(31, 15, pal.c("blue", 3))
    cv.px(31, 16, pal.c("red", 3))
    cv.vline(35, 13, 16, pal.c("concrete", 3))
    cv.vline(36, 13, 15, pal.c("concrete", 3))

    # --- 4. Cubby B (`x=43..56, y=14..25`): Longquan Celadon Meiping Vase (`청자 매병`) ---
    # Plum blossom sprig arching from mouth
    cv.line(49, 15, 46, 13, pal.c("darkwood", 2))
    cv.line(49, 15, 53, 13, pal.c("darkwood", 2))
    for px_x, px_y in ((46, 12), (48, 13), (52, 12), (54, 14)):
        cv.px(px_x, px_y, pal.c("pink", 4))
    cv.px(47, 12, pal.c("white", 6))
    cv.px(53, 12, pal.c("pink", 5))
    # Sculpted celadon vase body (`x=46..53, y=16..25`)
    cv.hline(48, 51, 16, pal.c("teal", 4))      # flared lip
    cv.hline(49, 50, 17, pal.c("teal", 2))      # narrow neck
    cv.fill_ellipse(49.5, 21.0, 3.6, 3.8, pal.c("teal", 0))
    for y in range(18, 25):
        span = 3 if 19 <= y <= 22 else 2
        for x in range(50 - span, 50 + span):
            sh = 4 if x <= 48 else (3 if x <= 50 else 2)
            if y == 19 and x <= 49:
                sh = 5
            cv.px(x, y, pal.c("teal", sh))
    cv.px(48, 19, pal.c("white", 6))            # glossy celadon specular highlight!
    cv.hline(48, 51, 25, pal.c("darkwood", 3))  # carved rosewood vase stand

    # --- 5. Cubby C (`x=8..21, y=23..33`): Cylindrical Scroll Tubes & Rolled Scrolls (`두루마리통`) ---
    # Upright celadon/rosewood cylindrical scroll pot (`필통/화통`, `x=9..14, y=25..33`) with 3 protruding scrolls
    cv.rect(9, 27, 14, 33, pal.c("teal", 0))
    cv.rect(10, 28, 13, 32, pal.c("teal", 3))
    cv.vline(10, 28, 32, pal.c("teal", 4))
    cv.hline(10, 13, 27, pal.c("darkwood", 1))
    # Protruding rolled parchment scrolls with crimson ribbons & jade roller knobs
    for sx, sy in ((10, 24), (12, 23), (13, 25)):
        cv.vline(sx, sy, 27, pal.c("cream", 5))
        cv.px(sx, sy, pal.c("orange", 4))
        cv.px(sx, sy + 2, pal.c("red", 3))
    # Pyramid of 3 horizontal rolled scrolls stacked beside pot (`x=16..21, y=29..33`)
    for cx, cy in ((17, 32), (20, 32), (18, 30)):
        cv.rect(cx - 1, cy - 1, cx + 1, cy, pal.c("cha", 6))
        cv.px(cx, cy - 1, pal.c("cream", 6))
        cv.px(cx, cy, pal.c("red", 3))

    # --- 6. Cubby D (`x=24..39, y=21..33`): Imperial Jade Sect Seal (`비취 옥새`) on Silk Cushion ---
    # Crimson & gold brocade cushion (`x=26..37, y=30..33`)
    cv.rect(26, 30, 37, 33, pal.c("red", 0))
    cv.rect(27, 30, 36, 32, pal.c("red", 3))
    cv.hline(27, 36, 30, pal.c("orange", 4))
    # Luminous Emerald-Jade Square Seal Block (`x=28..34, y=26..30`) + sculpted dragon knob (`y=23..25`)
    cv.rect(28, 26, 34, 30, pal.c("foliage", 0))
    cv.rect(29, 26, 33, 27, pal.c("foliage", 6))  # 3/4 jade top face
    cv.rect(29, 28, 33, 29, pal.c("foliage", 4))  # jade front face
    cv.px(29, 26, pal.c("white", 6))              # translucent jade gleam
    # Sculpted arched jade dragon/lion handle + trailing red tassel
    cv.rect(30, 24, 32, 25, pal.c("foliage", 5))
    cv.px(31, 23, pal.c("foliage", 6))
    cv.line(33, 26, 36, 29, pal.c("red", 3))      # crimson silk seal cord
    # Round cinnabar inkpad box (`인주함`, `x=35..38, y=28..30`)
    cv.rect(35, 28, 38, 30, pal.c("coolwhite", 4))
    cv.hline(36, 37, 28, pal.c("red", 4))

    # --- 7. Cubby E (`x=43..56, y=28..33`): Flat Horizontal Stack of Secret Manuals ---
    cv.rect(44, 31, 55, 33, pal.c("navy", 2))
    cv.hline(45, 54, 32, pal.c("cream", 5))
    cv.rect(45, 29, 54, 30, pal.c("red", 2))
    cv.hline(46, 53, 30, pal.c("cream", 6))
    cv.px(49, 29, pal.c("orange", 4))  # brass clasp


def build_secret_manual_bookcase(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_bogujia_frame_and_cabinet(cv, pal)
    _draw_bogujia_manuals_scrolls_and_curios(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. mu-f18-in-indoor-sword-display-stand.png (3x3 = 48x48px, type: "furniture")
#    Three-Tier Carved Rosewood & Gold-Dragon Sword Rack displaying 3 prized
#    Jianghu jian/dao blades with crimson tassels.
# ===========================================================================


def _draw_sword_rack_frame_and_dragons(cv: PixelCanvas, pal: PaletteBank) -> None:
    # Grounded 2-tone contact shadow beneath heavy carved rosewood stand
    cv.drop_shadow(5, 40, 43, 46, pal)

    # --- Heavy 3/4 Carved Rosewood Plinth Base (`x=6..41, y=34..44`) ---
    cv.rect(6, 34, 41, 43, pal.c("darkwood", 0))
    # 3/4 Top Deck of Plinth (`y=34..38`) inlaid with crimson brocade pad & gold border
    cv.rosewood_plank_fill(7, 35, 40, 38, pal, bright=2, seed=41)
    cv.hline(7, 40, 34, pal.c("cha", 5))
    cv.rect(13, 35, 34, 37, pal.c("maple", 2))
    cv.hline(14, 33, 35, pal.c("red", 3))
    cv.px(13, 36, pal.c("orange", 4))
    cv.px(34, 36, pal.c("orange", 4))

    # Carved front apron (`y=39..42`) with gilded cloud-scroll & lion-paw corner feet (`y=42..44`)
    cv.hline(7, 40, 39, pal.c("cha", 4))
    cv.rect(7, 40, 40, 42, pal.c("darkwood", 2))
    # Central gilded lotus/cloud boss on base apron
    cv.rect(21, 40, 26, 41, pal.c("orange", 4))
    cv.px(23, 40, pal.c("orange", 5))
    cv.px(24, 40, pal.c("orange", 5))
    # Open cutout arch under apron
    cv.rect(14, 42, 33, 43, pal.c("pavement", 0))
    # Corner gilded cloud feet
    for fx in (6, 38):
        cv.rect(fx, 41, fx + 3, 44, pal.c("darkwood", 0))
        cv.rect(fx + 1, 42, fx + 2, 43, pal.c("orange", 4))
        cv.px(fx + 1, 42, pal.c("orange", 5))

    # --- Twin 3/4 Rosewood Upright Pillars (`x=11..14` and `x=33..36`, `y=7..36`) ---
    for ux in (11, 33):
        cv.rect(ux, 7, ux + 3, 36, pal.c("darkwood", 0))
        cv.vline(ux + 1, 8, 35, pal.c("cha", 4))       # sunlit left bevel
        cv.vline(ux + 2, 8, 35, pal.c("darkwood", 3))  # 3/4 side face
        # Carved U-notch cradles at 3 tiers (`y=14, 22, 30`) lined with crimson felt
        for ny in (14, 22, 30):
            cv.rect(ux - 1, ny, ux + 4, ny + 2, pal.c("darkwood", 0))
            cv.hline(ux, ux + 3, ny + 1, pal.c("cha", 4))
            cv.px(ux + 1, ny, pal.c("red", 3))
            cv.px(ux + 2, ny, pal.c("red", 3))

    # --- Lower & Mid Stretcher Crossbars behind blades for structural solidarity ---
    cv.rect(14, 25, 33, 26, pal.c("darkwood", 1))
    cv.hline(14, 33, 25, pal.c("cha", 2))

    # --- Sculpted Gold-Dragon Top Crest Rail (`쌍룡희주`, `x=8..39, y=3..10`) ---
    # Rosewood crossbar backing
    cv.rect(9, 6, 38, 9, pal.c("darkwood", 0))
    cv.hline(10, 37, 6, pal.c("cha", 4))
    cv.hline(10, 37, 7, pal.c("darkwood", 3))

    # Central Flaming Jade-Pearl (`화주/야명주`, `cx=23.5, cy=5.5`)
    cv.rect(22, 4, 25, 7, pal.c("teal", 0))
    cv.rect(22, 4, 25, 6, pal.c("teal", 4))
    cv.px(23, 4, pal.c("white", 6))
    cv.px(24, 5, pal.c("teal", 5))
    cv.px(23, 2, pal.c("orange", 5))  # golden flame wisp atop pearl
    cv.px(24, 3, pal.c("orange", 4))

    # Twin Inward-Facing Golden Dragons sculpted along the top crest (`x=8..20` & `x=27..39`)
    for side in (-1, 1):
        # Dragon body undulating in gleaming gold (`orange[2..5]`)
        hx = 19 if side < 0 else 28
        tx = 9 if side < 0 else 38
        step = -1 if side < 0 else 1
        # Sculpted dragon head jaws facing pearl + horns sweeping back
        cv.rect(min(hx, hx + step * 2), 4, max(hx, hx + step * 2), 7, pal.c("orange", 3))
        cv.px(hx, 4, pal.c("orange", 5))
        cv.px(hx + step, 3, pal.c("orange", 5))   # swept horn
        cv.px(hx + step * 2, 3, pal.c("cha", 6))
        cv.px(hx, 6, pal.c("red", 3))             # open crimson mouth
        # Undulating golden dragon spine & tail coil over upright post
        for i in range(3, 10):
            dx = hx + step * i
            dy = 5 + (1 if (i % 3 == 1) else 0)
            cv.px(dx, dy, pal.c("orange", 5 if i % 2 == 0 else 4))
            cv.px(dx, dy + 1, pal.c("orange", 2))
        cv.px(tx, 4, pal.c("orange", 5))          # upturned tail fin


def _draw_three_prized_jianghu_blades(cv: PixelCanvas, pal: PaletteBank) -> None:
    # --- TIER 1 (Top, y=12..16): Master's Unsheathed Jade-Hilted Orthodox Jian (`청옥 정파 보검`) ---
    # Hilt on right (`x=34..43`), gleaming double-edged silver blade extending left (`x=4..33`)
    # Tapered diamond-section jian blade (`x=4..33, y=12..15`)
    cv.px(3, 13, pal.c("white", 6))  # razor-sharp needle tip!
    cv.px(4, 13, pal.c("white", 6))
    cv.px(4, 14, pal.c("steel", 3))
    for x in range(5, 34):
        cv.px(x, 12, pal.c("steel", 1))                          # top dark bevel contour
        cv.px(x, 13, pal.c("white", 6 if x % 5 != 0 else 5))     # sunlit upper fuller facet!
        cv.px(x, 14, pal.c("steel", 4 if x % 4 != 0 else 5))     # lower steel bevel
        cv.px(x, 15, pal.c("steel", 0))                          # crisp bottom edge contour
    # Ornate winged golden cross-guard (`검격`, `x=33..35, y=11..16`)
    cv.vline(34, 11, 16, pal.c("orange", 5))
    cv.vline(33, 12, 15, pal.c("orange", 3))
    cv.px(34, 13, pal.c("teal", 4))  # jade heart stone
    # Celadon-jade cord-wrapped grip (`x=35..40, y=13..14`) + gold pommel (`x=41..42`)
    for x in range(35, 41):
        cv.px(x, 13, pal.c("teal", 4 if x % 2 == 0 else 2))
        cv.px(x, 14, pal.c("teal", 2 if x % 2 == 0 else 1))
    cv.rect(41, 12, 42, 15, pal.c("orange", 4))
    cv.px(41, 13, pal.c("orange", 5))
    # Flowing Crimson Silk Sword Tassel (`진홍 검수`) draping from right pommel (`x=43..46, y=14..20`)
    cv.line(42, 14, 45, 16, pal.c("red", 3))
    cv.px(45, 16, pal.c("orange", 4))  # gold bead knot
    cv.vline(44, 17, 20, pal.c("red", 3))
    cv.vline(45, 17, 21, pal.c("red", 4))
    cv.vline(46, 18, 20, pal.c("red", 1))

    # --- TIER 2 (Middle, y=19..24): Broad Nine-Ring Curved Jianghu Saber (`구환보도`) ---
    # Hilt on left (`x=5..12`), broad sweeping single-edged saber blade curving up-right (`x=13..42`)
    # Crimson-cord saber grip (`x=5..10, y=21..22`) + ring pommel + crimson tassel on left!
    cv.rect(5, 20, 6, 23, pal.c("orange", 4))
    for x in range(7, 12):
        cv.px(x, 21, pal.c("red", 3 if x % 2 == 0 else 1))
        cv.px(x, 22, pal.c("red", 1 if x % 2 == 0 else 0))
    # Left Crimson Tassel (`x=2..4, y=22..30`)
    cv.line(5, 22, 3, 25, pal.c("red", 3))
    cv.px(3, 25, pal.c("orange", 4))
    cv.vline(3, 26, 30, pal.c("red", 4))
    cv.vline(4, 26, 30, pal.c("red", 2))
    cv.vline(2, 27, 29, pal.c("red", 1))
    # Golden disc guard (`원형 코등이`, `x=12..13, y=19..24`)
    cv.vline(12, 19, 24, pal.c("orange", 5))
    cv.vline(13, 20, 23, pal.c("orange", 3))
    # Broad heavy saber blade widening toward clipped upswept tip (`x=14..42`, clear of top tassel!)
    for x in range(14, 40):
        curve = -1 if x >= 32 else 0
        widen = 1 if x >= 26 else 0
        yt = 20 + curve
        yb = 23 + curve + widen
        cv.px(x, yt, pal.c("steel", 1))             # crisp dark spine contour
        cv.px(x, yt + 1, pal.c("steel", 5))         # upper steel plane
        for y in range(yt + 2, yb):
            cv.px(x, y, pal.c("steel", 4))
        cv.px(x, yb, pal.c("white", 6))             # gleaming honed cutting belly!
        cv.px(x, yb + 1, pal.c("steel", 0))         # bottom shadow edge
    # Upswept clipped saber point (`x=40..42, y=18..23`)
    cv.line(39, 19, 41, 18, pal.c("steel", 1))
    cv.line(40, 20, 42, 19, pal.c("steel", 5))
    cv.line(40, 23, 42, 20, pal.c("white", 6))
    cv.line(40, 24, 42, 21, pal.c("steel", 0))
    # Golden brass spine rings (`구환`) glinting along saber back!
    for rx in (18, 23, 28, 33, 38):
        ry = 18 if rx >= 32 else 19
        cv.px(rx, ry, pal.c("orange", 5))

    # --- TIER 3 (Bottom, y=28..32): Scabbarded Ebony & Gold Imperial Jian (`흑칠 금장 보검`) ---
    # Scabbard on left-to-center (`x=5..34, y=29..32`), hilt on right (`x=35..42`)
    cv.rect(6, 29, 34, 31, pal.c("navy", 1))
    cv.hline(6, 34, 29, pal.c("navy", 3))  # lacquered indigo-ebony top sheen
    cv.hline(6, 34, 32, pal.c("ink", 0))
    # Gilded scabbard fittings: chape (`검초`, `x=5..8`), mid-locket (`x=19..22`), throat (`x=32..34`)
    for gx0, gx1 in ((5, 8), (19, 22), (32, 34)):
        cv.rect(gx0, 29, gx1, 31, pal.c("orange", 4))
        cv.hline(gx0, gx1, 29, pal.c("orange", 5))
    cv.px(20, 30, pal.c("foliage", 5))  # inlaid emerald cabochon on scabbard locket
    # Lotus gold guard + darkwood grip + third crimson silk tassel (`x=35..43`)
    cv.vline(35, 28, 32, pal.c("orange", 5))
    cv.rect(36, 29, 40, 31, pal.c("cha", 3))
    cv.hline(36, 40, 29, pal.c("cha", 5))
    cv.rect(41, 29, 42, 31, pal.c("orange", 5))
    cv.vline(42, 32, 36, pal.c("red", 3))
    cv.vline(43, 33, 36, pal.c("red", 1))


def build_indoor_sword_display_stand(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_sword_rack_frame_and_dragons(cv, pal)
    _draw_three_prized_jianghu_blades(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. mu-f18-in-poison-alchemy-workbench.png (4x3 = 64x48px, type: "furniture")
#    Tang-Clan / Apothecary Pill-Refining Workbench with copper/jade distillation
#    gourd, mortar, emerald/crimson elixir vials & herb tray.
# ===========================================================================


def _draw_alchemy_table_and_drawers(cv: PixelCanvas, pal: PaletteBank) -> None:
    # Grounded 2-tone contact shadow
    cv.drop_shadow(3, 40, 61, 46, pal)

    # --- Heavy 3/4 Rosewood & Heatproof Slate Alchemy Workbench (`x=3..60, y=9..44`) ---
    # Raised rear gallery lip (`y=9..11`) preventing vials from rolling off
    cv.rect(4, 9, 59, 11, pal.c("darkwood", 0))
    cv.hline(5, 58, 9, pal.c("cha", 4))
    cv.hline(5, 58, 10, pal.c("darkwood", 3))

    # Generous 3/4 Tabletop Plane (`y=11..26`, `x=3..60` — 16px deep top surface!)
    cv.rect(3, 11, 60, 27, pal.c("darkwood", 0))
    # Left half (`x=5..26, y=12..25`): Inlaid heatproof Jiangnan blue-slate slab under furnace
    for y in range(12, 26):
        for x in range(5, 26):
            h = dhash(x, y, 53)
            sh = 2 if h < 70 else (3 if h < 190 else 4)
            if y >= 24:
                sh = 1
            cv.px(x, y, pal.c("kawara", sh))
    cv.hline(5, 25, 12, pal.c("kawara", 5))
    cv.vline(26, 12, 25, pal.c("darkwood", 0))

    # Right half (`x=27..58, y=12..25`): Oiled dark rosewood apothecary work surface
    cv.rosewood_plank_fill(27, 12, 58, 25, pal, bright=1, seed=61)
    # Sunlit front counter bevel (`y=26..27`)
    cv.hline(4, 59, 26, pal.c("cha", 4))
    cv.hline(4, 59, 27, pal.c("darkwood", 1))

    # --- Front Cabinet Body: Left Furnace Charcoal Alcove + Right 6-Drawer Herb Chest (`y=28..44`) ---
    cv.rect(4, 28, 59, 43, pal.c("darkwood", 0))
    # Sturdy corner & center vertical rosewood legs (`x=4..6`, `x=25..27`, `x=57..59`)
    for lx in (4, 25, 57):
        cv.rect(lx, 28, lx + 2, 44, pal.c("darkwood", 0))
        cv.vline(lx + 1, 28, 43, pal.c("cha", 3))

    # Left lower open alcove (`x=7..24, y=29..41`) storing sealed poison jar & iron tongs
    cv.rect(7, 29, 24, 40, pal.c("ink", 0))
    cv.hline(7, 24, 41, pal.c("darkwood", 3))
    cv.hline(7, 24, 42, pal.c("darkwood", 0))
    # Glazed brown stoneware venom/wine crock with crimson cloth tie (`x=9..16, y=32..40`)
    cv.fill_ellipse(12.5, 36.5, 3.6, 3.8, pal.c("brick", 0))
    cv.fill_ellipse(12.5, 36.5, 2.8, 3.0, pal.c("brick", 3))
    cv.px(11, 35, pal.c("brick", 5))
    cv.rect(11, 32, 14, 33, pal.c("red", 3))   # crimson cloth seal cap!
    cv.hline(10, 15, 33, pal.c("orange", 4))   # hemp cord
    # Stacked glowing charcoal briquettes & iron tongs (`x=18..23, y=36..40`)
    cv.rect(18, 37, 23, 40, pal.c("kuro", 1))
    cv.px(19, 38, pal.c("orange", 4))
    cv.px(21, 39, pal.c("red", 3))
    cv.line(18, 35, 23, 33, pal.c("steel", 4))

    # Right 3x2 Grid of Apothecary Herb Drawers (`약재 서랍`, `x=28..56, y=29..41` — ZERO text!)
    drawer_cols = ((28, 36), (38, 46), (48, 56))
    drawer_rows = ((29, 34), (36, 41))
    for dy0, dy1 in drawer_rows:
        for dx0, dx1 in drawer_cols:
            cv.rect(dx0, dy0, dx1, dy1, pal.c("darkwood", 3))
            cv.hline(dx0, dx1, dy0, pal.c("cha", 4))
            cv.hline(dx0, dx1, dy1, pal.c("darkwood", 1))
            mx = (dx0 + dx1) // 2
            my = (dy0 + dy1) // 2
            # Brass ring pull + tiny blank white porcelain square tag (pure 2x1 solid pixel, zero strokes)
            cv.px(mx, my + 1, pal.c("orange", 5))
            cv.px(mx + 1, my + 1, pal.c("orange", 3))
            cv.px(dx0 + 1, dy0 + 1, pal.c("coolwhite", 4))


def _draw_alchemy_distiller_vials_and_herbs(cv: PixelCanvas, pal: PaletteBank) -> None:
    # --- 1. Copper & Jade Pill-Distillation Gourd (`적동·비취 연단 호리병`, `x=7..24, y=2..24`) ---
    # Cast-iron tripod brazier base (`x=8..19, y=19..24`) glowing with live pill-fire embers!
    cv.rect(8, 20, 19, 23, pal.c("kuro", 0))
    cv.rect(9, 20, 18, 22, pal.c("kuro", 2))
    # Glowing orange-gold fire vents along brazier belly
    for fx in (10, 13, 16):
        cv.px(fx, 21, pal.c("orange", 5))
        cv.px(fx + 1, 21, pal.c("red", 3))
        cv.px(fx, 22, pal.c("orange", 4))
    cv.vline(9, 22, 24, pal.c("kuro", 0))
    cv.vline(18, 22, 24, pal.c("kuro", 0))

    # Lower Burnished Red-Copper Gourd Belly (`x=7..20, y=11..20`)
    cv.fill_ellipse(13.5, 15.8, 6.2, 4.6, pal.c("aka", 0))
    for y in range(12, 20):
        for x in range(8, 20):
            nx = (x - 13.5) / 5.4
            ny = (y - 15.8) / 3.8
            if nx * nx + ny * ny <= 1.0:
                dist_hl = math.hypot(x - 11.2, y - 14.0)
                sh = 6 if dist_hl < 1.8 else (5 if dist_hl < 3.4 else (4 if x < 15 else 2))
                cv.px(x, y, pal.c("aka", sh))
    cv.px(11, 14, pal.c("orange", 5))  # bright copper specular glint!

    # Golden brass waist collar (`x=11..16, y=10..11`)
    cv.rect(11, 10, 16, 11, pal.c("orange", 4))
    cv.px(12, 10, pal.c("orange", 5))

    # Upper Celadon-Jade Condensation Gourd Bulb (`x=9..18, y=4..10`)
    cv.fill_ellipse(13.5, 7.2, 4.2, 3.2, pal.c("teal", 0))
    for y in range(5, 10):
        for x in range(10, 18):
            nx = (x - 13.5) / 3.4
            ny = (y - 7.2) / 2.5
            if nx * nx + ny * ny <= 1.0:
                sh = 5 if (x <= 12 and y <= 7) else (4 if x <= 14 else 2)
                cv.px(x, y, pal.c("teal", sh))
    cv.px(12, 6, pal.c("white", 6))
    # Top stopper knob
    cv.rect(13, 2, 14, 4, pal.c("orange", 4))
    cv.px(13, 2, pal.c("orange", 5))

    # Curved Copper Swan-Neck Condenser Pipe (`x=15..23, y=3..18`) dripping emerald venom into cup!
    cv.line(15, 4, 20, 4, pal.c("aka", 5))
    cv.line(20, 4, 22, 8, pal.c("aka", 4))
    cv.vline(22, 8, 15, pal.c("aka", 4))
    cv.vline(23, 9, 15, pal.c("aka", 1))
    # Glowing emerald droplet mid-air + white porcelain receiver cup (`x=20..24, y=18..23`)
    cv.px(22, 17, pal.c("foliage", 6))
    cv.rect(20, 19, 24, 23, pal.c("stone", 0))
    cv.rect(21, 20, 23, 22, pal.c("coolwhite", 5))
    cv.hline(21, 23, 19, pal.c("foliage", 5))  # glowing green distillate pool!

    # --- 2. Stone/Jade Mortar & Pestle (`약절구`, `x=27..35, y=15..24`) ---
    # Angled stone pestle rod sticking up-right
    cv.line(31, 18, 35, 14, pal.c("stone", 5))
    cv.line(32, 18, 35, 15, pal.c("stone", 2))
    # Thick octagonal dark-granite mortar bowl
    cv.fill_ellipse(30.5, 20.8, 4.2, 3.0, pal.c("stone", 0))
    cv.fill_ellipse(30.5, 20.5, 3.3, 2.2, pal.c("stone", 3))
    cv.hline(28, 33, 18, pal.c("stone", 5))
    # Crushed toxic emerald & purple nightshade herbs inside mortar cavity
    cv.rect(29, 19, 32, 20, pal.c("foliage", 4))
    cv.px(30, 19, pal.c("foliage", 6))
    cv.px(31, 20, pal.c("maple", 4))

    # --- 3. Stepped Rosewood Rack of Emerald & Crimson Elixir Vials (`x=36..48, y=7..21`) ---
    cv.rect(36, 15, 48, 20, pal.c("darkwood", 0))
    cv.hline(37, 47, 15, pal.c("cha", 4))
    cv.hline(37, 47, 18, pal.c("cha", 3))
    # 4 Glowing Glass Elixir Vials: 2 Tang-Clan Emerald Poison Vials + 2 Crimson Qi-Pill Bottles
    vial_defs = [
        (37, 9, "foliage", "red"),      # tall emerald venom phial with red cork
        (40, 10, "foliage", "orange"),  # emerald jade-dew phial
        (43, 9, "red", "orange"),       # crimson dragon-blood elixir bottle
        (46, 11, "red", "coolwhite"),   # small crimson cinnabar vial
    ]
    for vx, vy, vramp, cramp in vial_defs:
        cv.px(vx + 1, vy, pal.c(cramp, 4))                    # stopper cork
        cv.rect(vx, vy + 1, vx + 2, 17, pal.c(vramp, 0))      # bottle silhouette
        cv.vline(vx + 1, vy + 2, 16, pal.c(vramp, 4))         # luminous liquid core
        cv.px(vx + 1, vy + 3, pal.c("white", 6))              # crisp glass specular highlight!
        cv.px(vx + 1, 16, pal.c(vramp, 5))                    # glowing bottom meniscus

    # --- 4. Woven Bamboo Herb Tray (`약초 채반`, `x=49..58, y=14..24`) ---
    cv.rect(49, 15, 58, 24, pal.c("darkwood", 0))
    for y in range(16, 24):
        for x in range(50, 58):
            sh = 5 if (x + y) % 2 == 0 else 4
            cv.px(x, y, pal.c("cedar", sh))
    cv.hline(50, 57, 15, pal.c("cha", 6))  # bamboo rim
    # Sorted red Ganoderma (`영지버섯`) cap, pale ginseng root & emerald herb leaves on tray
    cv.rect(51, 17, 53, 19, pal.c("red", 3))
    cv.px(52, 17, pal.c("pink", 4))
    cv.line(55, 17, 56, 21, pal.c("cha", 7))   # pale ginseng root
    cv.rect(51, 21, 54, 22, pal.c("foliage", 4))
    cv.px(52, 21, pal.c("foliage", 6))


def build_poison_alchemy_workbench(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_alchemy_table_and_drawers(cv, pal)
    _draw_alchemy_distiller_vials_and_herbs(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. mu-f18-in-meditation-taiji-cushion.png (3x3 = 48x48px, type: "furniture")
#    Raised Jade-Stone & Woven Rush Qi-Cultivation Cushion (운기조식 포단) flanked
#    by mini crane incense burner & glowing pearl.
# ===========================================================================


def _draw_jade_lotus_dais_and_taiji_cushion(cv: PixelCanvas, pal: PaletteBank) -> None:
    # Grounded 2-tone contact shadow under octagonal jade dais & side stands
    cv.drop_shadow(4, 36, 44, 45, pal)

    # --- Raised Octagonal Carved Celadon-Jade Lotus Dais (`청백옥 연화 좌대`, `x=6..41, y=14..43`) ---
    # 3/4 Octagonal Jade Top Deck (`cy=26.5, rx=17.5, ry=11.0`) + 6px carved front lotus plinth (`y=30..42`)
    dcx, dcy, drx, dry = 23.5, 26.0, 17.2, 10.6

    # Lower carved jade front skirt & lotus-petal waist (`y=27..42`)
    for y in range(27, 43):
        # Follow elliptical front curve shifted down by plinth thickness
        best_dy = max(0.0, (y - 5.5) - dcy)
        ratio = best_dy / dry
        if ratio > 1.04:
            continue
        half_w = int(drx * math.sqrt(max(0.0, 1.04 - ratio * ratio)))
        x0, x1 = int(dcx - half_w), int(dcx + half_w)
        for x in range(x0, x1 + 1):
            is_border = (x == x0 or x == x1 or y >= 41)
            if is_border:
                cv.px(x, y, pal.c("teal", 0))
            elif y >= 39:
                # Stepped bottom stone plinth rim
                cv.px(x, y, pal.c("teal", 2 if x < 24 else 1))
            elif y == 37:
                # Deep recessed shadow waist (`속요`)
                cv.px(x, y, pal.c("teal", 1))
            else:
                # Carved vertical lotus petals (`앙련/복련`) around jade dais skirt!
                petal = (x - 8) % 4
                if petal == 0:
                    cv.px(x, y, pal.c("teal", 1))
                elif petal in (1, 2):
                    cv.px(x, y, pal.c("teal", 4 if x < 26 else 3))
                else:
                    cv.px(x, y, pal.c("teal", 2))

    # Luminous 3/4 Celadon-White Jade Top Platform (`cx=23.5, cy=25.5`)
    for y in range(14, 37):
        for x in range(5, 43):
            nx = (x - dcx) / drx
            ny = (y - dcy) / dry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.90:
                    # Crisp material-colored outer jade contour so top edge reads on any floor!
                    col = pal.c("teal", 1 if (nx + ny < 0.2) else 0)
                elif r2 >= 0.78:
                    # Sunlit bevelled jade inner rim
                    col = pal.c("white", 6) if (nx + ny < -0.15) else pal.c("teal", 4)
                elif r2 >= 0.68:
                    # Subtle engraved geometric ring on jade deck
                    col = pal.c("teal", 3)
                else:
                    # Smooth cool pale celadon-jade stone surface
                    h = dhash(x // 2, y // 2, 91)
                    col = pal.c("teal", 5) if (nx + ny < -0.2 and h > 90) else (
                        pal.c("moss", 5) if h > 110 else pal.c("coolwhite", 4)
                    )
                cv.px(x, y, col)

    # --- Plump Woven Rush & Taiji Qi-Cultivation Cushion (`운기조식 태극 포단`, `cx=23.5, cy=24.0`) ---
    ccx, ccy, crx, cry = 23.5, 23.5, 11.8, 7.4
    # Cushion 3/4 cylindrical plump front thickness (`y=25..33`) bound in crimson-indigo silk brocade
    for y in range(25, 34):
        dy = max(0.0, (y - 3.2) - ccy)
        ratio = dy / cry
        if ratio > 1.02:
            continue
        hw = int(crx * math.sqrt(max(0.0, 1.02 - ratio * ratio)))
        x0, x1 = int(ccx - hw), int(ccx + hw)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 33:
                cv.px(x, y, pal.c("darkwood", 0))
            elif y >= 31:
                # Crimson silk lower piping band
                cv.px(x, y, pal.c("red", 3 if x < 24 else 2))
            else:
                # Vertical woven golden rush pleats along plump cushion side
                pleat = (x % 3 == 0)
                cv.px(x, y, pal.c("cha", 3 if pleat else (5 if x < 25 else 4)))

    # Woven Golden Rush Outer Ring + Central Swirling Taiji (`태극`) Medallion on Cushion Top!
    trx, try_ = 6.8, 4.4
    for y in range(15, 32):
        for x in range(11, 37):
            nx = (x - ccx) / crx
            ny = (y - ccy) / cry
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            if r2 >= 0.86:
                # Crimson & darkwood silk piping border around cushion top
                cv.px(x, y, pal.c("red", 2 if (nx + ny < 0.2) else 0))
                continue
            tnx = (x - ccx) / trx
            tny = (y - ccy) / try_
            tr2 = tnx * tnx + tny * tny
            if tr2 > 1.0:
                # Concentric coiled golden cattail-rush (`부들/왕골`) braid rings (2px organic runs!)
                ring_band = int(math.sqrt(r2) * 7.5)
                spoke = ((x // 2) + y) % 3 == 0
                sh = 7 if (ring_band % 2 == 0 and nx + ny < -0.15) else (
                    6 if not spoke else 5
                )
                cv.px(x, y, pal.c("cha", sh))
            else:
                # Crisp Yin-Yang (`태극`) S-curve division (pure geometric circle, ZERO text!)
                left_lobe = ((tnx + 0.48) ** 2 + tny ** 2) <= 0.24
                right_lobe = ((tnx - 0.48) ** 2 + tny ** 2) <= 0.24
                left_eye = ((tnx + 0.48) ** 2 + tny ** 2) <= 0.045
                right_eye = ((tnx - 0.48) ** 2 + tny ** 2) <= 0.045
                if left_eye:
                    is_yang = False
                elif right_eye:
                    is_yang = True
                elif left_lobe:
                    is_yang = True
                elif right_lobe:
                    is_yang = False
                else:
                    is_yang = tny < 0.0

                if is_yang:
                    col = pal.c("white", 6) if (tnx + tny < 0.0) else pal.c("coolwhite", 5)
                else:
                    col = pal.c("navy", 2) if (tnx + tny < 0.2) else pal.c("navy", 1)
                cv.px(x, y, col)


def _draw_crane_incense_and_night_pearl(cv: PixelCanvas, pal: PaletteBank) -> None:
    # --- Left Flanking Prop (`x=2..10, y=10..38`): Gilded Crane Incense Burner (`학향로`) ---
    # Small round dark-rosewood & bronze lotus pedestal (`x=3..9, y=33..38`)
    cv.rect(3, 35, 9, 38, pal.c("darkwood", 0))
    cv.rect(4, 35, 8, 37, pal.c("orange", 3))
    cv.hline(4, 8, 34, pal.c("orange", 4))
    # Standing bronze/white-enamel immortal crane (`선학`, `x=3..9, y=21..34`) with dark contour!
    cv.vline(6, 31, 34, pal.c("orange", 4))
    cv.vline(5, 31, 33, pal.c("darkwood", 1))
    cv.fill_ellipse(6.0, 29.0, 2.7, 2.2, pal.c("stone", 1))   # crisp crane body contour
    cv.fill_ellipse(6.0, 28.8, 1.9, 1.4, pal.c("white", 6))   # white plumed wing!
    cv.px(4, 29, pal.c("kuro", 0))                            # black tail feather tip
    # Outlined S-curved crane neck & upturned head holding incense ember (`x=6..9, y=21..27`)
    cv.line(6, 27, 7, 23, pal.c("stone", 1))
    cv.line(7, 27, 8, 24, pal.c("white", 6))
    cv.px(7, 23, pal.c("white", 6))
    cv.px(7, 22, pal.c("red", 2))                             # red crown (`단정학` crest!)
    cv.px(6, 22, pal.c("stone", 1))
    cv.px(9, 23, pal.c("orange", 5))                          # golden beak + glowing incense tip
    cv.px(8, 23, pal.c("orange", 3))
    # Delicate S-curl of fragrant celadon-silver qi smoke (`향연`, `y=11..21`)
    for sx, sy, cidx in (
        (9, 21, 3), (10, 19, 2), (9, 17, 3), (8, 15, 2), (9, 13, 3), (10, 11, 2)
    ):
        cv.px(sx, sy, pal.c("coolwhite", cidx))
    cv.px(9, 16, pal.c("teal", 3))
    cv.px(9, 12, pal.c("teal", 4))

    # --- Right Flanking Prop (`x=38..45, y=23..38`): Glowing Night-Pearl (`야명주 좌대`) ---
    # Carved rosewood & gilded lotus-petal cup stand (`x=38..45, y=31..38`)
    cv.rect(39, 34, 44, 38, pal.c("darkwood", 0))
    cv.rect(40, 35, 43, 37, pal.c("darkwood", 3))
    cv.hline(38, 45, 32, pal.c("orange", 4))         # golden lotus-petal cradle
    cv.hline(39, 44, 33, pal.c("orange", 3))
    cv.px(39, 32, pal.c("orange", 5))
    cv.px(41, 32, pal.c("orange", 5))
    cv.px(44, 32, pal.c("orange", 5))

    # Radiant Celadon-Jade Night-Luminance Pearl (`야명주`, `cx=41.5, cy=28.5, r=3.4`)
    cv.fill_ellipse(41.5, 28.5, 3.5, 3.5, pal.c("teal", 1))
    cv.fill_ellipse(41.5, 28.5, 2.7, 2.7, pal.c("teal", 4))
    cv.fill_ellipse(41.0, 28.0, 1.8, 1.8, pal.c("teal", 5))
    cv.rect(40, 27, 41, 28, pal.c("white", 6))       # brilliant moonlit core!
    # Subtle luminous qi-motes hovering around night-pearl
    cv.px(38, 25, pal.c("teal", 5))
    cv.px(45, 26, pal.c("white", 6))
    cv.px(42, 23, pal.c("teal", 5))


def build_meditation_taiji_cushion(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_jade_lotus_dais_and_taiji_cushion(cv, pal)
    _draw_crane_incense_and_night_pearl(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. mu-f18-in-money-house-abacus-counter.png (5x3 = 80x48px, type: "furniture")
#    Jianghu Bank / Pawnshop High Rosewood Counter (전장 계산대) with iron spindle
#    grille, wooden abacus, silver sycee ingots, scale & account ledger.
# ===========================================================================


def _draw_money_counter_grille_and_cabinet(cv: PixelCanvas, pal: PaletteBank) -> None:
    # Grounded 2-tone contact shadow across full 5-tile bank counter width
    cv.drop_shadow(3, 41, 77, 46, pal)

    # --- Upper Forged-Iron Security Spindle Grille & Rosewood Frame (`x=5..74, y=2..19`) ---
    # 3/4 Moulded Rosewood Top Crown Beam (`x=4..75, y=2..6`)
    cv.rect(4, 2, 75, 6, pal.c("darkwood", 0))
    cv.rosewood_plank_fill(5, 3, 74, 5, pal, bright=2, seed=83)
    cv.hline(5, 74, 3, pal.c("cha", 5))
    # Gilded brass corner & center reinforcement brackets on top beam
    for bx in (5, 38, 72):
        cv.rect(bx, 2, bx + 2, 5, pal.c("orange", 4))
        cv.px(bx + 1, 3, pal.c("orange", 5))

    # Heavy Rosewood Vertical Security Posts (`x=5..7`, `x=38..40`, `x=72..74`, `y=6..19`)
    for px0 in (5, 38, 72):
        cv.rect(px0, 6, px0 + 2, 19, pal.c("darkwood", 0))
        cv.vline(px0 + 1, 6, 18, pal.c("cha", 4))

    # Horizontal iron transom bar (`y=9..10`) with decorative geometric diamond/coin frieze (`y=7..8`)
    cv.hline(8, 37, 9, pal.c("kuro", 0))
    cv.hline(41, 71, 9, pal.c("kuro", 0))
    cv.hline(8, 37, 10, pal.c("steel", 3))
    cv.hline(41, 71, 10, pal.c("steel", 3))
    for fx in range(10, 36, 4):
        cv.px(fx, 7, pal.c("steel", 4))
        cv.px(fx + 1, 8, pal.c("orange", 4))
    for fx in range(43, 70, 4):
        cv.px(fx, 7, pal.c("steel", 4))
        cv.px(fx + 1, 8, pal.c("orange", 4))

    # Forged Iron Vertical Spindle Bars (`철창살`) with cylindrical steel glints
    # Left bay (`x=10..35`), leaving central teller pass-through arch (`출납 창구`, `x=25..37, y=13..19`) open!
    for ix in range(10, 36, 3):
        y_end = 12 if ix >= 25 else 18
        cv.vline(ix, 6, y_end, pal.c("kuro", 0))
        cv.vline(ix + 1, 6, y_end, pal.c("steel", 3))
        cv.px(ix + 1, 11 if y_end > 12 else 8, pal.c("steel", 5))
    # Framed rosewood pass-through teller arch (`x=24..37, y=12..19`)
    cv.hline(24, 37, 12, pal.c("cha", 4))
    cv.hline(24, 37, 13, pal.c("darkwood", 0))
    cv.vline(24, 12, 18, pal.c("cha", 3))
    cv.vline(25, 13, 18, pal.c("darkwood", 0))

    # Right bay iron spindles (`x=43..70, y=6..18`)
    for ix in range(43, 71, 3):
        cv.vline(ix, 6, 18, pal.c("kuro", 0))
        cv.vline(ix + 1, 6, 18, pal.c("steel", 3))
        cv.px(ix + 1, 12, pal.c("steel", 5))

    # --- Generous 3/4 Polished Rosewood Teller Countertop (`x=3..76, y=18..30` — 13px deep!) ---
    cv.rect(3, 18, 76, 30, pal.c("darkwood", 0))
    cv.rosewood_plank_fill(4, 19, 75, 28, pal, bright=1, seed=97)
    cv.hline(4, 75, 19, pal.c("cha", 4))
    # Overhanging bullnose counter lip (`y=29..30`)
    cv.hline(3, 76, 29, pal.c("cha", 5))
    cv.hline(3, 76, 30, pal.c("darkwood", 0))

    # --- Carved Rosewood Coffered Front Panels & Brass Coin Medallions (`x=4..75, y=31..44`) ---
    cv.rect(4, 31, 75, 43, pal.c("darkwood", 0))
    # Stepped granite kick-plinth at base (`y=42..44`) resistant to mud & iron boots
    cv.rect(4, 42, 75, 44, pal.c("stone", 0))
    cv.hline(5, 74, 42, pal.c("stone", 4))
    cv.hline(5, 74, 43, pal.c("stone", 2))

    # Three symmetrical coffered rosewood & vermilion-lacquer bays (`x=7..26`, `x=30..49`, `x=53..72`)
    for bx0, bx1 in ((7, 26), (30, 49), (53, 72)):
        cv.outline_rect(bx0, 32, bx1, 40, pal.c("aka", 3))       # vermilion lacquer trim
        cv.rect(bx0 + 1, 33, bx1 - 1, 39, pal.c("darkwood", 2))
        cv.hline(bx0 + 1, bx1 - 1, 33, pal.c("cha", 3))
        # Pure geometric Brass Coin-Medallion (`원방 엽전 문양`: round gold disc + square center hole, ZERO text!)
        mcx = (bx0 + bx1) // 2
        cv.fill_ellipse(mcx + 0.5, 36.0, 3.2, 2.8, pal.c("orange", 3))
        cv.fill_ellipse(mcx + 0.5, 36.0, 2.4, 2.0, pal.c("orange", 4))
        cv.px(mcx, 34, pal.c("orange", 5))
        cv.rect(mcx, 35, mcx + 1, 37, pal.c("darkwood", 0))     # crisp square coin hole!


def _draw_abacus_sycee_scale_and_ledger(cv: PixelCanvas, pal: PaletteBank) -> None:
    # --- 1. Traditional Rosewood & Golden-Bead Abacus (`산판/주판`, `x=7..22, y=20..27`) ---
    cv.rect(7, 20, 22, 27, pal.c("darkwood", 0))
    cv.outline_rect(7, 20, 22, 27, pal.c("cha", 4))
    cv.rect(8, 21, 21, 26, pal.c("darkwood", 1))
    # Horizontal heaven/earth divider bar (`양`, `y=22`)
    cv.hline(8, 21, 22, pal.c("cha", 4))
    # 6 vertical bamboo rods with crisp golden-amber beads (`주판알`) in active calculation positions!
    bead_patterns = [
        (9, True, (24, 25)),
        (11, False, (23, 24)),
        (13, True, (23, 25)),
        (15, True, (24, 26)),
        (17, False, (23, 24, 25)),
        (19, True, (25, 26)),
    ]
    for rx, top_bead, lower_ys in bead_patterns:
        cv.vline(rx, 21, 26, pal.c("wood", 3))
        if top_bead:
            cv.px(rx, 21, pal.c("orange", 5))
        for ly in lower_ys:
            cv.px(rx, ly, pal.c("orange", 5 if ly <= 24 else 4))
    # Brass corner reinforcements on abacus frame
    for cx, cy in ((7, 20), (22, 20), (7, 27), (22, 27)):
        cv.px(cx, cy, pal.c("orange", 5))

    # --- 2. Gleaming Silver Sycee Boat Ingots (`은원보`, `x=25..39, y=19..27`) at Teller Window ---
    # 3 stacked boat-shaped Jianghu silver sycees (`원보`: upturned side wings + central oval boss!)
    sycee_positions = [(26, 23), (33, 23), (29, 20)]
    for sx, sy in sycee_positions:
        # Boat hull shadow & rim (`w=6, h=4`)
        cv.rect(sx, sy + 1, sx + 5, sy + 3, pal.c("steel", 1))
        cv.rect(sx + 1, sy + 1, sx + 4, sy + 2, pal.c("steel", 5))
        # Upturned silver boat wings (`양익`)
        cv.px(sx, sy, pal.c("white", 6))
        cv.px(sx + 5, sy, pal.c("coolwhite", 5))
        cv.px(sx, sy + 1, pal.c("coolwhite", 5))
        cv.px(sx + 5, sy + 1, pal.c("steel", 4))
        # Raised central silver dome (`원보 배꼽`)
        cv.rect(sx + 2, sy, sx + 3, sy + 1, pal.c("white", 6))
    # Small stack of round brass cash coins beside ingots (`x=39..41, y=24..27`)
    cv.vline(40, 24, 27, pal.c("orange", 4))
    cv.vline(41, 24, 27, pal.c("orange", 3))
    cv.px(40, 24, pal.c("orange", 5))

    # --- 3. Precision Brass Balance Scale (`천평 은저울`, `x=44..56, y=12..27`) ---
    # Stepped brass base on countertop (`x=48..52, y=25..27`) + vertical column (`x=50, y=12..25`)
    cv.rect(48, 25, 52, 27, pal.c("orange", 2))
    cv.hline(49, 51, 25, pal.c("orange", 5))
    cv.vline(50, 12, 25, pal.c("orange", 4))
    cv.px(50, 12, pal.c("orange", 5))
    # Horizontal balance beam (`x=45..55, y=14`)
    cv.hline(45, 55, 14, pal.c("orange", 5))
    cv.px(45, 15, pal.c("orange", 3))
    cv.px(55, 15, pal.c("orange", 3))
    # Left & right suspension cords + shallow brass weighing pans (`y=21..23`)
    for px_c, item_col in ((45, pal.c("white", 6)), (55, pal.c("orange", 4))):
        cv.line(px_c, 15, px_c - 1, 21, pal.c("steel", 4))
        cv.line(px_c, 15, px_c + 1, 21, pal.c("steel", 4))
        cv.hline(px_c - 2, px_c + 2, 22, pal.c("orange", 5))
        cv.hline(px_c - 1, px_c + 1, 23, pal.c("orange", 3))
        cv.px(px_c, 21, item_col)  # silver piece on left pan, brass weight on right pan!

    # --- 4. Indigo Thread-Bound Account Ledger, Inkstone & Cinnabar Seal (`x=58..74, y=19..27`) ---
    # Open / thick indigo ledger (`전장 장부`, `x=59..69, y=20..27`)
    cv.rect(59, 20, 69, 27, pal.c("navy", 1))
    # Exposed cream paper pages on left (`x=60..66, y=21..26`) + indigo stitched cover border on right (`x=67..69`)
    cv.rect(60, 21, 66, 26, pal.c("cream", 6))
    cv.hline(60, 66, 26, pal.c("cream", 3))  # thick lower page block edge!
    # Clean red-ruled vertical accounting grid lines (pure straight rules, ZERO characters!)
    cv.hline(61, 65, 22, pal.c("red", 3))
    for lx in (61, 63, 65):
        cv.vline(lx, 22, 25, pal.c("cream", 3))
    # Indigo spine on right with 3 crisp white thread binding ticks (`선장본`)
    cv.rect(67, 20, 69, 26, pal.c("navy", 3))
    for sy in (21, 23, 25):
        cv.px(68, sy, pal.c("white", 6))

    # Mini dark-slate inkstone (`벼루`) with brush + crimson square tally seal (`x=71..74, y=20..27`)
    cv.rect(71, 23, 74, 27, pal.c("kuro", 1))
    cv.rect(72, 24, 73, 25, pal.c("ink", 0))  # wet black ink pool
    cv.line(70, 22, 74, 19, pal.c("cha", 5))  # bamboo calligraphy brush resting diagonally
    cv.px(70, 22, pal.c("kuro", 0))           # inked brush tip
    # Small red cinnabar tally block (`x=71..72, y=20..21`)
    cv.rect(71, 20, 72, 21, pal.c("red", 3))
    cv.px(71, 20, pal.c("pink", 4))


def build_money_house_abacus_counter(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 48)
    _draw_money_counter_grille_and_cabinet(cv, pal)
    _draw_abacus_sycee_scale_and_ledger(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("mu-f18-in-canopy-luohan-bed.png", (64, 64), build_canopy_luohan_bed),
    ("mu-f18-in-secret-manual-bookcase.png", (64, 48), build_secret_manual_bookcase),
    ("mu-f18-in-indoor-sword-display-stand.png", (48, 48), build_indoor_sword_display_stand),
    ("mu-f18-in-poison-alchemy-workbench.png", (64, 48), build_poison_alchemy_workbench),
    ("mu-f18-in-meditation-taiji-cushion.png", (48, 48), build_meditation_taiji_cushion),
    ("mu-f18-in-money-house-abacus-counter.png", (80, 48), build_money_house_abacus_counter),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f53_murim_interiors_b_") as tmp:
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
            print(f"F53 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F53 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F53 Murim-Wuxia Indoor Chamber, Alchemy & Armory Furniture B (6 PNGs)"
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
