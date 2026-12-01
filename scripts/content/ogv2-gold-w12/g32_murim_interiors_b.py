#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Wave 12 — Worker G32 (Murim Wuxia Interiors B)
==========================================================================
Generates the 5 assigned `murim-wuxia` Gold Standard 1x pixel-art sprites
anchored to `references/mc-c-campus-aid-counter.png` and `references/jp-bldg-c-tabako.png`
using the strict locked `palettes/murim-wuxia.json` palette:

  1. mu-w12-in-escort-strongbox.png      (3x2 = 48x32 px) — 용문표국 철갑 봉인 금고궤
  2. mu-w12-in-hidden-weapon-cabinet.png (3x3 = 48x48 px) — 당문 암기·독약 진열 벽장
  3. mu-w12-in-calligraphy-wall.png      (4x2 = 64x32 px) — 무관 '무(武)' 대자 족자와 쌍검 현판
  4. mu-w12-in-bamboo-bath-tub.png       (3x2 = 48x32 px) — 약탕 목욕 삼나무 통
  5. mu-w12-in-wine-cellar-rack.png      (4x3 = 64x48 px) — 주루 백년가주 대형 술독 선반

All sprites enforce:
  - palette_violations == 0 against palettes/murim-wuxia.json
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black (#000000) == 0
  - Material-colored [0] soft contours (wood[0], cedar[0], steel[0], red[0], brass/yellow[0])
  - Unmistakable 30-45% visible 3/4 top planes and authentic martial-world micro-props
  - Crisp 18x20 px hand-brushed Hanja '武' bitmap on ivory silk scroll (zero fake squiggles)
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "murim-wuxia" / "ogv2-w12" / "_stage_g32"


# ---------------------------------------------------------------------------
# Locked Palette Bank & Deterministic Micro-Grain Hash
# ---------------------------------------------------------------------------


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Strict locked palette accessor guaranteeing zero off-palette RGB values."""

    ALIASES: Dict[str, str] = {
        "brass": "yellow",
        "gold": "yellow",
        "terracotta": "brick",
        "warm": "rooftile",
    }

    def __init__(self, palette_path: Path = DEFAULT_PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: set[Tuple[int, int, int]] = set()
        for name, hex_list in raw["ramps"].items():
            cols = [hex_to_rgba(h) for h in hex_list]
            self.ramps[name] = cols
            for r, g, b, _ in cols:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 detected in ramp {name}")
                self.allowed_rgb.add((r, g, b))

    def ramp(self, name: str) -> List[RGBA]:
        key = self.ALIASES.get(name, name)
        return self.ramps[key]

    def c(self, name: str, idx: int) -> RGBA:
        arr = self.ramp(name)
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/ceramic micro-texture."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ---------------------------------------------------------------------------
# Binary-Alpha 1x Pixel Canvas & Craft Primitives
# ---------------------------------------------------------------------------


class PixelCanvas:
    """Exact 1x RGBA pixel canvas with strictly binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w, self.h = w, h
        self.buf: List[List[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def px(self, x: int, y: int, color: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = CLEAR if color[3] == 0 else (color[0], color[1], color[2], 255)

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, color)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, color)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        dx, sx = abs(x1 - x0), (1 if x0 < x1 else -1)
        dy, sy = -abs(y1 - y0), (1 if y0 < y1 else -1)
        err, x, y = dx + dy, x0, y0
        while True:
            self.px(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def stamp_rows(self, ox: int, oy: int, rows: Sequence[str], legend: Dict[str, Optional[RGBA]]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch not in (" ", ".") and legend.get(ch) is not None:
                    self.px(ox + dx, oy + dy, legend[ch])  # type: ignore[arg-type]

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([px for row in self.buf for px in row])
        return img

    def verify(self, pal: PaletteBank, name: str) -> None:
        pv = av = pure_black = opaque = 0
        for row in self.buf:
            for r, g, b, a in row:
                if a not in (0, 255):
                    av += 1
                elif a == 255:
                    opaque += 1
                    pure_black += int((r, g, b) == (0, 0, 0))
                    pv += int((r, g, b) not in pal.allowed_rgb)
        if pv or av or pure_black or opaque == 0:
            raise AssertionError(f"{name} failed: pv={pv}, av={av}, black={pure_black}, opaque={opaque}")


# ---------------------------------------------------------------------------
# Shared Material Shaders (Rosewood, Cedar, Iron, Sycee, Earthenware)
# ---------------------------------------------------------------------------


def paint_rosewood_plank_top(
    cv: PixelCanvas, pal: PaletteBank, x0: int, y0: int, x1: int, y1: int,
    seed: int = 11, plank_rows: Sequence[int] = (),
) -> None:
    """3/4 top-down polished rosewood board with top-left daylight sheen and plank seams."""
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        vy = (y - y0) / h
        for x in range(x0, x1 + 1):
            vx = (x - x0) / w
            hval = dhash(x // 3, y, seed)
            lum = 1.0 - (0.42 * vx + 0.35 * vy) + (0.12 if hval > 210 else (-0.12 if hval < 42 else 0.0))
            if y == y0:
                col = pal.c("wood", 5 if vx < 0.65 else 4)
            elif y in plank_rows:
                col = pal.c("darkwood", 3 if vx < 0.5 else 2)
            elif lum > 0.78:
                col = pal.c("wood", 5)
            elif lum > 0.56:
                col = pal.c("wood", 4)
            elif lum > 0.34:
                col = pal.c("wood", 3)
            else:
                col = pal.c("darkwood", 4)
            cv.px(x, y, col)


def paint_cedar_plank_top(
    cv: PixelCanvas, pal: PaletteBank, x0: int, y0: int, x1: int, y1: int,
    seed: int = 23, plank_rows: Sequence[int] = (),
) -> None:
    """Warm cedar / hinoki 3/4 horizontal surface with subtle woodgrain streaks."""
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        vy = (y - y0) / h
        for x in range(x0, x1 + 1):
            vx = (x - x0) / w
            hv = dhash(x // 2, y, seed)
            lum = 1.0 - (0.38 * vx + 0.34 * vy) + (0.13 if hv > 205 else (-0.11 if hv < 45 else 0.0))
            if y in plank_rows:
                col = pal.c("cedar", 2 if vx < 0.6 else 1)
            elif lum > 0.80:
                col = pal.c("cedar", 5)
            elif lum > 0.58:
                col = pal.c("cedar", 4)
            elif lum > 0.36:
                col = pal.c("cedar", 3)
            else:
                col = pal.c("cedar", 2)
            cv.px(x, y, col)


def stamp_silver_sycee(cv: PixelCanvas, pal: PaletteBank, ox: int, oy: int, bright: bool = True) -> None:
    """
    Sculpted 6x4 boat-shaped Chinese/Murim silver sycee ingot (마제은 / 원보):
    upturned silver wing tips, central oval dome, cool silver belly, steel[1] soft contour.
    """
    w6 = pal.c("white", 6 if bright else 5)
    w5 = pal.c("white", 5 if bright else 4)
    c4 = pal.c("coolwhite", 4)
    c3 = pal.c("coolwhite", 3)
    c2 = pal.c("coolwhite", 2)
    s1 = pal.c("coolwhite", 0)
    rows = [
        "W.mm.c",
        "WWMMcc",
        "sWccss",
        ".ssss.",
    ]
    cv.stamp_rows(
        ox,
        oy,
        rows,
        {"W": w6, "M": w5, "m": c4, "c": c3, "s": s1, "d": c2},
    )


def stamp_gold_ingot(cv: PixelCanvas, pal: PaletteBank, ox: int, oy: int) -> None:
    """Sculpted 6x4 boat-shaped imperial gold yuanbao / gold bullion ingot (금원보)."""
    y5 = pal.c("yellow", 5)
    y4 = pal.c("yellow", 4)
    y3 = pal.c("yellow", 3)
    o3 = pal.c("orange", 3)
    b0 = pal.c("brass", 1)
    rows = [
        "G.gg.y",
        "GGggyy",
        "bGyyob",
        ".bbbb.",
    ]
    cv.stamp_rows(
        ox,
        oy,
        rows,
        {"G": y5, "g": y4, "y": y3, "o": o3, "b": b0},
    )


# ===========================================================================
# SPRITE 1: mu-w12-in-escort-strongbox.png (3x2 = 48x32 px)
# 용문표국 철갑 봉인 금고궤 (Dragon-Gate Escort Bureau Sealed Trunk & Sycee Box)
# ===========================================================================


def build_escort_strongbox(pal: PaletteBank) -> PixelCanvas:
    """
    48x32 px (3x2 tiles)
    Left-center: Heavy iron-banded rosewood Dragon-Gate Escort Bureau treasure trunk
      - 3/4 lid top plane (y=5..14, ~42% of trunk height) with forged iron straps,
        brass corner rivets, diagonal red-and-gold paper talisman seal strip folding
        over the front lip, red silk ledger book, and triangular crimson-and-gold
        escort pennant flag on a bamboo staff tucked in left-rear iron ring.
      - Front face (y=15..28) with recessed dark rosewood panels, riveted iron bands,
        left iron ring handle, and central sculpted brass turtle/imperial padlock.
    Right-front: Half-open cedar/rosewood smaller strongbox (x=26..46, y=10..30)
      - Tilted-back open lid with crimson silk lining, overflowing boat-shaped silver
        sycee ingots (마제은), gold yuanbao bars, and string of brass cash coins.
    """
    cv = PixelCanvas(48, 32)

    # --- 1. Grounded Soft Contact Shadows (bottom-right daylight offset) ---
    cv.hline(4, 30, 29, pal.c("kuro", 1))
    cv.hline(5, 27, 30, pal.c("asphalt", 1))
    cv.hline(27, 46, 30, pal.c("kuro", 1))
    cv.hline(28, 46, 31, pal.c("asphalt", 1))

    # --- 2. Escort Pennant Staff & Flag behind/left of Main Trunk (x=1..10, y=1..15) ---
    # Angled seasoned bamboo lance-pole held in rear-left iron socket
    pole_pts = [(3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8), (3, 9), (3, 10), (3, 11)]
    for px_x, px_y in pole_pts:
        cv.px(px_x, px_y, pal.c("straw", 4 if px_y % 3 != 0 else 2))
        cv.px(px_x - 1, px_y, pal.c("wood", 1))
    # Brass spear-finial tip at top of escort pennant staff (y=0..1)
    cv.px(3, 0, pal.c("brass", 5))
    cv.px(2, 1, pal.c("brass", 4))
    cv.px(3, 1, pal.c("brass", 3))
    cv.px(4, 1, pal.c("brass", 1))

    # Fluttering crimson-and-gold Dragon-Gate triangular pennant (표기, x=4..12, y=1..7)
    pennant_rows = [
        "yyyyy....",
        "RRRRRyy..",
        "RrGGrrRyy",
        "RRRRrrrRy",
        "mRRRRrr..",
        "mmRRm....",
    ]
    cv.stamp_rows(
        4,
        2,
        pennant_rows,
        {
            "y": pal.c("brass", 4),
            "G": pal.c("brass", 5),
            "R": pal.c("red", 3),
            "r": pal.c("red", 2),
            "m": pal.c("red", 0),
        },
    )

    # --- 3. Main Dragon-Gate Iron-Banded Rosewood Trunk (x=3..30, y=5..28) ---
    # 3A. 3/4 Top Lid Plane (x=4..29, y=5..14 -> 10px visible top depth!)
    paint_rosewood_plank_top(cv, pal, 4, 6, 29, 14, seed=41, plank_rows=(9, 12))

    # Material-colored iron & dark-rosewood lid outer contours (no #000000!)
    cv.hline(4, 29, 5, pal.c("steel", 1))
    cv.vline(3, 6, 14, pal.c("steel", 0))
    cv.vline(30, 6, 14, pal.c("steel", 0))
    # Sunlit bevel just inside top iron rim
    cv.hline(5, 28, 6, pal.c("wood", 6))

    # Heavy forged iron bands wrapping across the 3/4 lid top (left, mid-left, mid-right, right)
    strap_spans = [(4, 5), (10, 11), (21, 22), (28, 29)]
    for sx0, sx1 in strap_spans:
        for y in range(5, 15):
            if y == 5:
                cv.px(sx0, y, pal.c("steel", 3))
                cv.px(sx1, y, pal.c("steel", 2))
            elif y == 6:
                cv.px(sx0, y, pal.c("steel", 5))
                cv.px(sx1, y, pal.c("steel", 4))
            elif y < 13:
                cv.px(sx0, y, pal.c("steel", 4))
                cv.px(sx1, y, pal.c("steel", 2))
            else:
                cv.px(sx0, y, pal.c("steel", 3))
                cv.px(sx1, y, pal.c("steel", 1))
        # Wood drop shadow on right side of interior iron bands
        if sx1 < 28:
            cv.vline(sx1 + 1, 6, 13, pal.c("darkwood", 2))

    # Lid front overhanging iron-reinforced lip (y=14..15)
    cv.hline(3, 30, 14, pal.c("steel", 4))
    cv.hline(3, 30, 15, pal.c("steel", 1))
    # Corner & strap brass dome rivets on lid
    for rx, ry in [(4, 6), (4, 13), (10, 7), (10, 12), (21, 7), (21, 12), (28, 6), (28, 13)]:
        cv.px(rx, ry, pal.c("brass", 5 if rx < 22 else 4))

    # 3B. Trunk Front Vertical Face (x=3..30, y=16..28)
    # Under-lid shadow recess at y=16
    cv.hline(4, 29, 16, pal.c("darkwood", 0))
    for y in range(17, 28):
        for x in range(4, 30):
            hv = dhash(x, y, 77)
            if y == 27:
                col = pal.c("darkwood", 1)
            elif x < 16:
                col = pal.c("wood", 3 if hv > 150 else 2)
            else:
                col = pal.c("darkwood", 4 if hv > 170 else 3)
            cv.px(x, y, col)

    # Recessed panel molding inside the three front bays
    for bx0, bx1 in [(6, 9), (12, 20), (23, 27)]:
        cv.hline(bx0, bx1, 18, pal.c("darkwood", 1))
        cv.vline(bx0, 18, 25, pal.c("darkwood", 1))
        cv.hline(bx0, bx1, 25, pal.c("wood", 3))

    # Vertical forged iron straps continuing down the front face
    for sx0, sx1 in strap_spans:
        for y in range(16, 28):
            if y == 16:
                cv.px(sx0, y, pal.c("steel", 1))
                cv.px(sx1, y, pal.c("steel", 0))
            else:
                cv.px(sx0, y, pal.c("steel", 3 if sx0 < 22 else 2))
                cv.px(sx1, y, pal.c("steel", 1))
        if sx1 < 28:
            cv.vline(sx1 + 1, 17, 26, pal.c("darkwood", 1))

    # Outer front-face vertical contours & heavy iron base rail + corner feet
    cv.vline(3, 16, 28, pal.c("steel", 0))
    cv.vline(30, 16, 27, pal.c("steel", 0))
    cv.hline(4, 29, 27, pal.c("steel", 2))
    cv.hline(3, 28, 28, pal.c("kuro", 0))
    # Corner bracket feet on main trunk
    cv.fill_rect(3, 27, 6, 28, pal.c("steel", 1))
    cv.px(4, 27, pal.c("brass", 4))
    for rx, ry in [(4, 19), (4, 24), (10, 19), (10, 24), (21, 19), (21, 24), (28, 19)]:
        cv.px(rx, ry, pal.c("brass", 4))

    # Forged iron side carrying ring on left wall of trunk (x=1..2, y=18..22)
    cv.px(2, 18, pal.c("steel", 3))
    cv.px(1, 19, pal.c("steel", 4))
    cv.px(1, 20, pal.c("steel", 3))
    cv.px(1, 21, pal.c("steel", 2))
    cv.px(2, 22, pal.c("steel", 1))
    cv.px(2, 19, pal.c("darkwood", 0))

    # 3C. Props on 3/4 Lid: Red Silk Escort Ledger (표국 장부, x=5..10, y=7..12)
    cv.fill_rect(5, 7, 9, 11, pal.c("red", 3))
    cv.hline(5, 9, 7, pal.c("red", 4))
    cv.vline(5, 7, 11, pal.c("red", 1))
    cv.vline(9, 7, 11, pal.c("red", 2))
    # Ivory title label strip on ledger cover + visible cream page edge at y=12
    cv.vline(7, 8, 10, pal.c("cream", 6))
    cv.hline(5, 9, 12, pal.c("cream", 5))
    cv.px(10, 8, pal.c("darkwood", 1))
    cv.px(10, 9, pal.c("darkwood", 1))
    cv.px(10, 12, pal.c("red", 0))

    # 3D. Diagonal Paper Talisman Seal Strip (봉인 부적, x=12..21, y=6..19)
    # Crosses diagonally across the 3/4 lid top and folds down over the lip beside padlock!
    seal_lid_pts = [
        (12, 6), (13, 6), (14, 6),
        (13, 7), (14, 7), (15, 7),
        (14, 8), (15, 8), (16, 8),
        (15, 9), (16, 9), (17, 9),
        (16, 10), (17, 10), (18, 10),
        (16, 11), (17, 11), (18, 11),
        (17, 12), (18, 12), (19, 12),
        (17, 13), (18, 13), (19, 13),
    ]
    for sx, sy in seal_lid_pts:
        cv.px(sx, sy, pal.c("cream", 5 if (sx + sy) % 2 == 0 else 6))
    # Vermilion cinnabar seal runes & red border ticks along talisman strip
    for rx, ry in [(13, 6), (15, 8), (17, 10), (18, 12)]:
        cv.px(rx, ry, pal.c("red", 3))
    for gx, gy in [(14, 7), (16, 9), (17, 11), (18, 13)]:
        cv.px(gx, gy, pal.c("brass", 4))
    # Fold over front lip (x=18..20, y=14..19)
    cv.fill_rect(18, 14, 19, 18, pal.c("cream", 5))
    cv.px(18, 15, pal.c("red", 3))
    cv.px(19, 16, pal.c("red", 2))
    cv.px(18, 17, pal.c("brass", 3))
    cv.px(19, 18, pal.c("red", 3))
    cv.px(18, 19, pal.c("cream", 3))

    # Second short counter-seal strip on left side of hasp (x=12..13, y=13..18)
    cv.fill_rect(12, 13, 13, 17, pal.c("cream", 4))
    cv.px(12, 14, pal.c("red", 3))
    cv.px(13, 16, pal.c("red", 2))
    cv.px(12, 18, pal.c("red", 1))

    # 3E. Heavy Sculpted Brass Turtle Padlock (황동 자물쇠, x=14..18, y=15..24)
    # Iron hasp loop at y=15..17
    cv.vline(15, 15, 17, pal.c("steel", 5))
    cv.vline(17, 15, 17, pal.c("steel", 3))
    # Padlock shadow
    cv.fill_rect(14, 18, 19, 24, pal.c("darkwood", 0))
    # Sculpted brass padlock body (x=14..18, y=17..23)
    cv.fill_rect(14, 17, 18, 23, pal.c("brass", 3))
    cv.hline(14, 18, 17, pal.c("brass", 5))
    cv.vline(14, 17, 22, pal.c("brass", 4))
    cv.vline(18, 18, 23, pal.c("brass", 1))
    cv.hline(14, 18, 23, pal.c("brass", 1))
    # Keyhole T-slot in dark kuro[0]
    cv.px(16, 19, pal.c("kuro", 0))
    cv.px(16, 20, pal.c("kuro", 0))
    cv.px(16, 21, pal.c("brass", 0))
    cv.px(15, 18, pal.c("brass", 5))

    # --- 4. Right-Front Companion: Half-Open Sycee Strongbox (x=25..46, y=9..29) ---
    # 4A. Tilted-Back Open Wooden Lid (x=26..45, y=9..14)
    cv.hline(27, 44, 9, pal.c("wood", 0))
    cv.hline(26, 45, 10, pal.c("cedar", 5))
    cv.vline(26, 10, 14, pal.c("wood", 0))
    cv.vline(45, 10, 14, pal.c("wood", 0))
    # Crimson silk quilted interior of raised lid (x=27..44, y=11..13)
    for y in range(11, 14):
        for x in range(27, 45):
            cv.px(x, y, pal.c("maple", 2 if (x + y) % 3 != 0 else 3))
    # Brass corner reinforcements on raised lid
    cv.fill_rect(26, 10, 27, 11, pal.c("brass", 4))
    cv.fill_rect(44, 10, 45, 11, pal.c("brass", 3))

    # 4B. 3/4 Open Treasure Cavity Overflowing with Sycee & Gold (x=25..46, y=13..20)
    cv.fill_rect(26, 13, 45, 20, pal.c("maple", 1))
    cv.vline(25, 13, 20, pal.c("wood", 0))
    cv.vline(46, 13, 20, pal.c("wood", 0))
    cv.vline(26, 13, 20, pal.c("cedar", 4))
    cv.vline(45, 13, 20, pal.c("cedar", 2))

    # Back row of gleaming boat-shaped silver sycee ingots (마제은)
    stamp_silver_sycee(cv, pal, 27, 12, bright=True)
    stamp_silver_sycee(cv, pal, 33, 12, bright=False)
    stamp_silver_sycee(cv, pal, 39, 12, bright=True)

    # Front row: silver sycee + imperial gold yuanbao ingot in center-right!
    stamp_silver_sycee(cv, pal, 28, 15, bright=True)
    stamp_gold_ingot(cv, pal, 34, 15)
    stamp_silver_sycee(cv, pal, 39, 16, bright=True)
    # Extra gold bullion bar glint tucked at front-left
    cv.hline(32, 34, 18, pal.c("brass", 5))
    cv.hline(32, 34, 19, pal.c("brass", 3))

    # 3/4 Front Wooden Rim of Open Box (x=25..46, y=20..21)
    cv.hline(25, 46, 20, pal.c("cedar", 5))
    cv.hline(25, 46, 21, pal.c("wood", 2))
    cv.px(25, 20, pal.c("steel", 3))
    cv.px(46, 20, pal.c("steel", 2))

    # 4C. Strongbox Front Wall, Iron Corner Straps & Brass Clasp (x=25..46, y=22..29)
    for y in range(22, 29):
        for x in range(26, 46):
            hv = dhash(x, y, 99)
            if y == 25:
                col = pal.c("wood", 2)
            elif x < 37:
                col = pal.c("cedar", 3 if hv > 120 else 2)
            else:
                col = pal.c("wood", 3 if hv > 140 else 2)
            cv.px(x, y, col)

    # Iron corner straps on small strongbox
    for sx0, sx1 in [(25, 27), (44, 46)]:
        for y in range(21, 30):
            if sx0 == 25 and x == 25:
                pass
            cv.px(sx0, y, pal.c("steel", 0 if sx0 == 25 else 2))
            cv.px(sx0 + 1, y, pal.c("steel", 3 if sx0 == 25 else 2))
            cv.px(sx1, y, pal.c("steel", 1 if sx0 == 25 else 0))
    cv.px(26, 23, pal.c("brass", 4))
    cv.px(26, 27, pal.c("brass", 4))
    cv.px(44, 23, pal.c("brass", 3))
    cv.px(44, 27, pal.c("brass", 3))

    # Small brass front lockplate on open chest (x=34..37, y=22..26)
    cv.fill_rect(34, 22, 37, 26, pal.c("brass", 3))
    cv.hline(34, 37, 22, pal.c("brass", 5))
    cv.vline(37, 23, 26, pal.c("brass", 1))
    cv.px(35, 24, pal.c("kuro", 0))
    cv.px(36, 24, pal.c("brass", 1))

    # Draping red-corded string of brass cash coins over right front rim (엽전 꾸러미, x=41..43, y=19..25)
    cv.px(42, 19, pal.c("red", 3))
    cv.px(42, 20, pal.c("red", 4))
    for cy in (21, 22, 23, 24):
        cv.px(41 + (cy % 2), cy, pal.c("brass", 5 if cy < 23 else 4))
        cv.px(42 + (cy % 2), cy, pal.c("brass", 2))
    cv.px(42, 25, pal.c("red", 3))

    # Bottom iron base bar of small strongbox
    cv.hline(26, 45, 29, pal.c("kuro", 0))

    cv.verify(pal, "mu-w12-in-escort-strongbox.png")
    return cv


# ===========================================================================
# SPRITE 2: mu-w12-in-hidden-weapon-cabinet.png (3x3 = 48x48 px)
# 당문 암기·독약 진열 벽장 (Sichuan Tang Clan Apothecary & Hidden-Weapon Cabinet)
# ===========================================================================


def build_hidden_weapon_cabinet(pal: PaletteBank) -> PixelCanvas:
    """
    48x48 px (3x3 tiles)
    Sichuan Tang Clan (당문) dark rosewood apothecary & hidden-weapon cabinet:
      - Unmistakable 3/4 top board (y=5..14) with brass corner brackets, holding:
          * Ornate bronze mechanical lotus box (폭우이화침 연화 기관함) with jade trigger
          * Rolled bamboo/parchment poison scroll (독경 비급) with crimson tie
          * Sealed dark-emerald gourd venom jar (독단지) with red cloth cap
      - Upper split display (y=16..29):
          * Left crimson velvet niche: two 8-point steel shuriken (팔각 표창),
            3 leaf-bladed throwing daggers (비도), and brass-and-steel sleeve crossbow (수전)
          * Right 2-tier apothecary shelves: labeled jade, cobalt & crimson glass venom vials
            + emerald tincture flask & brass mortar
      - Middle apothecary drawers (y=31..37): 2x4 rosewood drawers with ivory labels & brass pulls
      - Lower locked iron-bound double compartments (y=38..45) with round brass Tang lockplate
    """
    cv = PixelCanvas(48, 48)

    # --- 1. Floor Contact Shadow (x=5..45, y=45..47) ---
    cv.hline(6, 44, 46, pal.c("kuro", 0))
    cv.hline(7, 45, 47, pal.c("asphalt", 1))
    cv.vline(44, 15, 45, pal.c("asphalt", 0))

    # --- 2. 3/4 Overhanging Rosewood Top Board (x=3..44, y=5..15) ---
    paint_rosewood_plank_top(cv, pal, 4, 6, 43, 13, seed=53, plank_rows=(9,))
    # Soft material-colored wood[0] contour around 3/4 top board
    cv.hline(4, 43, 5, pal.c("wood", 0))
    cv.vline(3, 6, 15, pal.c("wood", 0))
    cv.vline(44, 6, 15, pal.c("wood", 0))
    # Sunlit top-left edge bevel & inset brass hairline inlay
    cv.hline(4, 42, 6, pal.c("cedar", 4))
    cv.hline(6, 41, 12, pal.c("brass", 2))

    # Molded front cornice edge of top board (y=14..15)
    cv.hline(4, 43, 14, pal.c("wood", 5))
    cv.hline(4, 43, 15, pal.c("darkwood", 2))

    # Brass L-corner brackets on top board (4 corners in 3/4 view)
    for bx0, bx1 in [(4, 6), (41, 43)]:
        cv.hline(bx0, bx1, 6, pal.c("brass", 4))
        cv.hline(bx0, bx1, 13, pal.c("brass", 5))
        cv.hline(bx0, bx1, 14, pal.c("brass", 3))
    cv.px(4, 13, pal.c("brass", 5))
    cv.px(43, 13, pal.c("brass", 3))

    # --- 3. Props Resting on the 3/4 Top Board (y=1..12) ---
    # 3A. Bronze Mechanical Lotus Box (당문 연화 기관함, x=7..18, y=2..11)
    # Cast shadow on cabinet top
    cv.hline(8, 19, 11, pal.c("darkwood", 1))
    cv.vline(19, 5, 11, pal.c("darkwood", 1))
    # 3/4 top lid of bronze mechanical box (x=7..18, y=2..6)
    cv.hline(8, 17, 2, pal.c("brass", 0))
    cv.fill_rect(8, 3, 17, 6, pal.c("cha", 4))
    cv.vline(7, 3, 10, pal.c("brass", 0))
    cv.vline(18, 3, 10, pal.c("brass", 0))
    # Sculpted golden lotus petals + glowing jade trigger stud on top lid!
    lotus_rows = [
        "..yGy...",
        ".yGTGy..",
        "..ygy...",
    ]
    cv.stamp_rows(
        9,
        3,
        lotus_rows,
        {
            "G": pal.c("brass", 5),
            "y": pal.c("brass", 4),
            "g": pal.c("brass", 3),
            "T": pal.c("teal", 5),
        },
    )
    # Front face of mechanical box with needle-firing apertures (y=7..10)
    cv.hline(8, 17, 7, pal.c("brass", 4))
    cv.fill_rect(8, 8, 17, 9, pal.c("cha", 2))
    for nx in (9, 11, 14, 16):
        cv.px(nx, 8, pal.c("kuro", 0))
    cv.px(12, 8, pal.c("brass", 5))
    cv.px(13, 8, pal.c("teal", 4))
    cv.hline(8, 17, 10, pal.c("brass", 1))

    # 3B. Rolled Poison Manual Scroll & Jade Hairpin-Dart Scroll (x=21..32, y=5..11)
    cv.hline(22, 32, 11, pal.c("darkwood", 1))
    # Back teal brocade scroll (x=22..31, y=5..7)
    cv.hline(23, 30, 5, pal.c("teal", 0))
    cv.hline(22, 31, 6, pal.c("teal", 3))
    cv.hline(22, 31, 7, pal.c("teal", 1))
    cv.px(21, 6, pal.c("cedar", 4))
    cv.px(32, 6, pal.c("cedar", 2))
    # Front aged parchment poison scroll with crimson ribbon tie (x=21..30, y=8..10)
    cv.hline(22, 29, 8, pal.c("cream", 5))
    cv.hline(22, 29, 9, pal.c("cream", 4))
    cv.hline(22, 29, 10, pal.c("straw", 2))
    cv.px(21, 9, pal.c("wood", 4))
    cv.px(30, 9, pal.c("kuro", 0))  # Spiral scroll end
    # Crimson tying ribbon around center of scroll
    cv.vline(25, 8, 10, pal.c("red", 3))
    cv.px(26, 8, pal.c("red", 4))
    cv.px(26, 10, pal.c("red", 1))

    # 3C. Sealed Jade-Emerald Venom Jar (독단지, x=34..40, y=1..11)
    jar_rows = [
        "..rrr..",
        ".rRRRr.",
        "..yyy..",
        ".tTTTd.",
        "tWTTTdd",
        "tTcCTdd",
        "ttTTTdd",
        ".ttttd.",
        "..kkk..",
    ]
    cv.stamp_rows(
        34,
        2,
        jar_rows,
        {
            "r": pal.c("red", 1),
            "R": pal.c("red", 4),
            "y": pal.c("brass", 4),
            "t": pal.c("teal", 2),
            "T": pal.c("teal", 3),
            "W": pal.c("teal", 5),
            "d": pal.c("teal", 1),
            "c": pal.c("cream", 5),
            "C": pal.c("red", 3),
            "k": pal.c("teal", 0),
        },
    )

    # --- 4. Main Cabinet Body Frame (x=4..43, y=16..45) ---
    cv.fill_rect(4, 16, 43, 45, pal.c("darkwood", 2))
    cv.vline(4, 16, 45, pal.c("wood", 0))
    cv.vline(43, 16, 45, pal.c("wood", 0))
    # Sunlit left vertical stile & right vertical stile
    cv.vline(5, 16, 44, pal.c("wood", 4))
    cv.vline(42, 16, 44, pal.c("wood", 2))
    # Center vertical divider mullion in upper display (x=25..26, y=16..29)
    cv.vline(25, 16, 29, pal.c("wood", 4))
    cv.vline(26, 16, 29, pal.c("darkwood", 1))

    # --- 5. Upper-Left Niche: Crimson Velvet Hidden-Weapon Board (x=6..24, y=16..29) ---
    cv.fill_rect(6, 16, 24, 29, pal.c("maple", 2))
    # 3/4 recessed shadow along top & left of velvet niche
    cv.hline(6, 24, 16, pal.c("maple", 0))
    cv.vline(6, 16, 29, pal.c("maple", 0))
    cv.hline(7, 24, 17, pal.c("maple", 1))
    for y in range(18, 29):
        for x in range(7, 25):
            if (x + y) % 4 == 0:
                cv.px(x, y, pal.c("red", 1))

    # 5A. Two Gleaming 8-Point Steel Shuriken (팔각 표창, 5x5 crisp stars)
    shuriken_rows = [
        "..W..",
        ".sSs.",
        "WSkSm",
        ".sSs.",
        "..m..",
    ]
    shuriken_legend = {
        "W": pal.c("coolwhite", 5),
        "S": pal.c("steel", 5),
        "s": pal.c("steel", 4),
        "m": pal.c("steel", 2),
        "k": pal.c("kuro", 0),
    }
    cv.stamp_rows(8, 17, shuriken_rows, shuriken_legend)
    cv.stamp_rows(16, 17, shuriken_rows, shuriken_legend)
    # Diagonal secondary star points for authentic 8-point Tang shuriken
    for ox, oy in [(8, 17), (16, 17)]:
        cv.px(ox, oy, pal.c("steel", 4))
        cv.px(ox + 4, oy, pal.c("coolwhite", 4))
        cv.px(ox, oy + 4, pal.c("steel", 3))
        cv.px(ox + 4, oy + 4, pal.c("steel", 2))

    # 5B. Three Leaf-Bladed Throwing Daggers (비도, x=8..14, y=23..28)
    # Thin brass mounting bar across daggers
    cv.hline(7, 15, 26, pal.c("brass", 2))
    for dx in (8, 11, 14):
        cv.px(dx, 23, pal.c("coolwhite", 5))
        cv.px(dx, 24, pal.c("steel", 6))
        cv.px(dx + 1, 24, pal.c("steel", 3))
        cv.px(dx, 25, pal.c("steel", 5))
        cv.px(dx, 26, pal.c("brass", 4))  # Crossguard
        cv.px(dx, 27, pal.c("red", 3))    # Cord grip
        cv.px(dx, 28, pal.c("brass", 4))  # Pommel bead

    # 5C. Sleeve Crossbow (수전 / 소매 쇠뇌, x=17..24, y=23..28)
    xbow_rows = [
        "..SS....",
        ".Swwy...",
        "SWYYYYy.",
        ".Swwy...",
        "..ss....",
    ]
    cv.stamp_rows(
        16,
        23,
        xbow_rows,
        {
            "S": pal.c("steel", 5),
            "s": pal.c("steel", 3),
            "W": pal.c("coolwhite", 5),
            "w": pal.c("coolwhite", 3),
            "Y": pal.c("wood", 5),
            "y": pal.c("brass", 4),
        },
    )

    # --- 6. Upper-Right Niche: 2-Tier Venom & Antidote Glass Vial Rack (x=27..41, y=16..29) ---
    cv.fill_rect(27, 16, 41, 29, pal.c("ink", 0))
    cv.hline(27, 41, 16, pal.c("darkwood", 0))
    for y in (18, 19, 20, 21, 25, 26, 27, 28):
        cv.hline(28, 41, y, pal.c("ink", 1))
    # Middle wooden vial shelf at y=22..23
    cv.hline(27, 41, 22, pal.c("wood", 4))
    cv.hline(27, 41, 23, pal.c("darkwood", 1))

    # Top-tier labeled glass venom vials: Jade (x=28..30), Cobalt (x=33..35), Crimson (x=38..40)
    vial_specs = [
        (28, "teal", pal.c("cedar", 4)),
        (33, "blue", pal.c("brass", 4)),
        (38, "red", pal.c("cream", 5)),
    ]
    for vx, vramp, stopper_col in vial_specs:
        cv.px(vx + 1, 17, stopper_col)
        cv.hline(vx, vx + 2, 18, pal.c(vramp, 4))
        cv.px(vx, 18, pal.c("white", 6))  # Crisp glass specular glint
        cv.hline(vx, vx + 2, 19, pal.c(vramp, 3))
        # Tiny 2x1 cream paper poison label on vial belly
        cv.px(vx + 1, 19, pal.c("cream", 5))
        cv.px(vx + 1, 20, pal.c("cream", 4))
        cv.px(vx, 20, pal.c(vramp, 2))
        cv.px(vx + 2, 20, pal.c(vramp, 1))
        cv.hline(vx, vx + 2, 21, pal.c(vramp, 1))

    # Lower-tier: Bulbous emerald scorpion-venom flask (x=28..32, y=24..29)
    cv.hline(29, 31, 24, pal.c("brass", 4))
    cv.fill_rect(28, 25, 32, 28, pal.c("green", 3))
    cv.px(28, 25, pal.c("green", 5))
    cv.px(29, 26, pal.c("white", 6))
    cv.fill_rect(30, 26, 31, 27, pal.c("cream", 5))
    cv.px(30, 27, pal.c("red", 3))
    cv.vline(32, 25, 28, pal.c("green", 1))
    cv.hline(29, 31, 29, pal.c("green", 0))

    # Violet nightshade vial (x=34..36, y=25..29)
    cv.px(35, 24, pal.c("red", 3))
    cv.fill_rect(34, 25, 36, 28, pal.c("pink", 2))
    cv.px(34, 25, pal.c("pink", 4))
    cv.px(35, 27, pal.c("cream", 5))
    cv.hline(34, 36, 29, pal.c("pink", 0))

    # Brass poison-grinding mortar & pestle (x=38..41, y=25..29)
    cv.px(40, 24, pal.c("brass", 5))  # Pestle handle angled right
    cv.px(39, 25, pal.c("brass", 4))
    cv.hline(38, 41, 26, pal.c("brass", 4))
    cv.fill_rect(38, 27, 41, 28, pal.c("brass", 3))
    cv.px(38, 27, pal.c("brass", 5))
    cv.px(41, 28, pal.c("brass", 1))
    cv.hline(39, 40, 29, pal.c("brass", 1))

    # --- 7. Horizontal Ledge & Middle Apothecary Drawers (y=30..37) ---
    cv.hline(5, 42, 30, pal.c("wood", 5))
    cv.hline(5, 42, 31, pal.c("darkwood", 1))

    # 2 rows x 4 Tang apothecary drawers (x=6..13, 15..22, 25..32, 34..41)
    drawer_xs = [(6, 13), (15, 22), (25, 32), (34, 41)]
    drawer_ys = [(32, 34), (35, 37)]
    for dy0, dy1 in drawer_ys:
        for dx0, dx1 in drawer_xs:
            cv.fill_rect(dx0, dy0, dx1, dy1, pal.c("wood", 3))
            cv.hline(dx0, dx1, dy0, pal.c("wood", 4))
            cv.hline(dx0, dx1, dy1, pal.c("darkwood", 1))
            cv.vline(dx1, dy0, dy1, pal.c("darkwood", 1))
            # Crisp 2x1 ivory apothecary label on left + gleaming brass ring pull on right
            cv.px(dx0 + 1, dy0 + 1, pal.c("cream", 5))
            cv.px(dx0 + 2, dy0 + 1, pal.c("cream", 4))
            cv.px(dx0 + 5, dy0 + 1, pal.c("brass", 5))
            cv.px(dx0 + 5, dy0 + 2, pal.c("brass", 2))

    # --- 8. Lower Locked Iron-Bound Double Compartments & Feet (y=38..46) ---
    cv.hline(5, 42, 38, pal.c("wood", 4))
    for lx0, lx1 in [(6, 22), (25, 41)]:
        cv.fill_rect(lx0, 39, lx1, 43, pal.c("darkwood", 3))
        cv.stroke_rect(lx0, 39, lx1, 43, pal.c("darkwood", 1))
        cv.hline(lx0 + 1, lx1 - 1, 40, pal.c("wood", 3))
        # Iron corner brackets on lower compartment doors
        for cx in (lx0, lx1 - 1):
            cv.fill_rect(cx, 39, cx + 1, 40, pal.c("steel", 3))
            cv.fill_rect(cx, 42, cx + 1, 43, pal.c("steel", 2))
    # Center vertical door seam
    cv.vline(23, 39, 43, pal.c("wood", 3))
    cv.vline(24, 39, 43, pal.c("darkwood", 0))

    # Circular Brass Tang Double-Lock Escutcheon Plate (x=21..26, y=40..42)
    cv.fill_rect(22, 40, 25, 42, pal.c("brass", 4))
    cv.px(21, 41, pal.c("brass", 3))
    cv.px(26, 41, pal.c("brass", 2))
    cv.px(22, 40, pal.c("brass", 5))
    cv.hline(23, 24, 41, pal.c("kuro", 0))  # Horizontal locking pinbar

    # Bottom plinth rail & carved rosewood corner bracket feet (y=44..46)
    cv.hline(4, 43, 44, pal.c("wood", 3))
    cv.hline(4, 43, 45, pal.c("wood", 0))
    # Left foot (x=4..9, y=45..46) & Right foot (x=38..43, y=45..46)
    cv.fill_rect(4, 45, 9, 46, pal.c("wood", 2))
    cv.px(4, 45, pal.c("wood", 0))
    cv.px(4, 46, pal.c("wood", 0))
    cv.px(5, 45, pal.c("brass", 4))
    cv.fill_rect(38, 45, 43, 46, pal.c("darkwood", 2))
    cv.px(43, 45, pal.c("wood", 0))
    cv.px(43, 46, pal.c("wood", 0))
    cv.px(42, 45, pal.c("brass", 3))

    cv.verify(pal, "mu-w12-in-hidden-weapon-cabinet.png")
    return cv


# ===========================================================================
# SPRITE 3: mu-w12-in-calligraphy-wall.png (4x2 = 64x32 px, wall_mounted)
# 무관 '무(武)' 대자 족자와 쌍검 현판 (Martial Hall '武' Scroll & Twin Jian Plaque)
# ===========================================================================


# Hand-crafted 18x20 px calligraphic brushstroke bitmap for Traditional/Classical Hanja '武'
# '#' = dense wet sumi ink core (kuro[0])
# '+' = rich mid-ink brush edge / taper (kuro[1])
# '*' = subtle dry-brush calligraphy tip (kuro[2])
# Verified stroke-by-stroke:
#   1. Upper-left short horizontal '一' (r=3, c=2..7)
#   2. Sweeping main horizontal '一' (r=6, c=1..16) with clear 2px silk gap above & below
#   3. Lower-left '止' radical (center stem c=5..6, right branch c=7..9 at r=11,
#      left stem c=2..3, upward-sweeping '提' base r=17->15 across c=1..9)
#   4. Right '弋' curved halberd spine (top head c=9..11 at r=0 -> curved belly c=15..16 at r=18..19
#      -> sharp upward spear-hook at c=17, r=14..18)
#   5. Upper-right brush teardrop dot '丶' (c=14..16, r=2..3)
HANJA_WU_18X20: Tuple[str, ...] = (
    ".........###+.....",  # r00: bold brush head of 弋 vertical spine
    "..........##......",  # r01: 弋 spine
    "..........##..##..",  # r02: 弋 spine + upper-right dot 丶
    "..+#####+.##...#+.",  # r03: upper-left short 一 + 弋 spine + dot tail
    "..........##......",  # r04: clean ivory silk breathing gap
    "..........##..+#..",  # r05: 弋 spine + right brush press shoulder
    ".###############+.",  # r06: bold full-width main horizontal 一
    ".##+......##......",  # r07: left entry press + 弋 spine
    ".....##...##......",  # r08: 止 center stem starts + 弋 spine
    ".....##....##.....",  # r09: 止 center stem + 弋 curve
    "..#+.##....##.....",  # r10: 止 left stem starts + center stem + 弋 curve
    "..#..####+.##.....",  # r11: 止 left + center + horizontal tick + 1px gap + 弋
    "..#..##.....##....",  # r12: 止 verticals + 弋 curve
    "..#..##.....##....",  # r13: 止 verticals + 弋 curve
    "..#..##......##..*",  # r14: 止 verticals + 弋 curve + spear-hook tip
    "..#..###++...##..#",  # r15: 止 rising 提 right end + 弋 curve + hook
    ".######+......##.#",  # r16: 止 rising 提 mid + 弋 curve + hook
    ".###+.........####",  # r17: 止 rising 提 left press + 弋 belly & hook
    "...............###",  # r18: 弋 bottom-right curve
    "................##",  # r19: 弋 bottom-right spear-hook base
)


def stamp_crossed_jian_bracket(
    cv: PixelCanvas,
    pal: PaletteBank,
    ox: int,
    oy: int,
) -> None:
    """
    16x19 px carved rosewood wall shield-bracket mounting gleaming crossed twin
    martial jian swords (쌍검) with brass crossguards and hanging crimson silk tassels.
    """
    # Wall drop shadow hugging carved shield-bracket taper (zero detached bar)
    cv.hline(ox + 6, ox + 10, oy + 15, pal.c("kuro", 1))
    cv.vline(ox + 14, oy + 3, oy + 11, pal.c("kuro", 1))

    # Carved octagonal rosewood wall shield-plaque (ox+2..ox+13, oy+1..oy+15)
    shield_rows = [
        "..wwwwwwww..",
        ".wCCCCCCCCd.",
        "wCmmmmmmmmdk",
        "wCmMMMMMMmdk",
        "wCmMMMMMMmdk",
        "wCmMMMMMMmdk",
        "wCmMMMMMMmdk",
        "wCmMMMMMMmdk",
        "wCmMMMMMMmdk",
        "wCmMMMMMMmdk",
        ".wmMMMMMMmk.",
        "..wmMMMMmk..",
        "...wmmmmk...",
        "....wkkk....",
    ]
    cv.stamp_rows(
        ox + 2,
        oy + 1,
        shield_rows,
        {
            "w": pal.c("wood", 0),
            "C": pal.c("cedar", 4),
            "m": pal.c("wood", 3),
            "M": pal.c("darkwood", 3),
            "d": pal.c("wood", 2),
            "k": pal.c("darkwood", 0),
        },
    )
    # Central brass lotus rivet on rosewood bracket
    cv.px(ox + 7, oy + 7, pal.c("brass", 4))
    cv.px(ox + 8, oy + 7, pal.c("brass", 3))

    # Sword B (top-right hilt -> bottom-left steel blade, drawn first so Sword A crosses cleanly)
    # Blade from (ox+11, oy+5) down-left to (ox+1, oy+15)
    for step in range(11):
        bx = ox + 11 - step
        by = oy + 5 + step
        cv.px(bx, by, pal.c("coolwhite", 5 if step < 8 else 4))
        if step < 10:
            cv.px(bx + 1, by, pal.c("steel", 3))
    cv.px(ox, oy + 16, pal.c("steel", 4))  # Crisp sword point

    # Sword B hilt & brass crossguard at top-right (ox+11..ox+14, oy+1..oy+5)
    cv.px(ox + 14, oy + 1, pal.c("brass", 5))  # Pommel
    cv.px(ox + 13, oy + 2, pal.c("red", 3))    # Crimson silk grip
    cv.px(ox + 12, oy + 3, pal.c("red", 2))
    # Winged brass jian guard
    cv.px(ox + 10, oy + 3, pal.c("brass", 5))
    cv.px(ox + 11, oy + 4, pal.c("brass", 4))
    cv.px(ox + 12, oy + 5, pal.c("brass", 3))

    # Sword A (top-left hilt -> bottom-right steel blade, crossing over at center)
    for step in range(11):
        bx = ox + 4 + step
        by = oy + 5 + step
        cv.px(bx, by, pal.c("coolwhite", 5))
        if step < 10:
            cv.px(bx - 1, by, pal.c("steel", 3))
    cv.px(ox + 15, oy + 16, pal.c("steel", 4))  # Crisp sword point

    # Sword A hilt & brass crossguard at top-left (ox+1..ox+5, oy+1..oy+5)
    cv.px(ox + 1, oy + 1, pal.c("brass", 5))   # Pommel
    cv.px(ox + 2, oy + 2, pal.c("red", 4))     # Crimson silk grip
    cv.px(ox + 3, oy + 3, pal.c("red", 3))
    # Winged brass jian guard
    cv.px(ox + 5, oy + 3, pal.c("brass", 5))
    cv.px(ox + 4, oy + 4, pal.c("brass", 4))
    cv.px(ox + 3, oy + 5, pal.c("brass", 3))

    # Hanging crimson silk sword tassels (검수) from both outer pommels!
    for tx in (ox + 1, ox + 14):
        cv.px(tx, oy + 2, pal.c("red", 3))
        cv.px(tx, oy + 3, pal.c("brass", 4))  # Gold bead knot
        cv.px(tx, oy + 4, pal.c("red", 4))
        cv.px(tx, oy + 5, pal.c("red", 3))
        cv.px(tx, oy + 6, pal.c("red", 3))
        cv.px(tx, oy + 7, pal.c("red", 2))
        cv.px(tx, oy + 8, pal.c("red", 1))


def build_calligraphy_wall(pal: PaletteBank) -> PixelCanvas:
    """
    64x32 px (4x2 tiles, wall_mounted)
    Martial hall centerline wall centerpiece:
      - Upper horizontal black-and-gold lacquered martial hall plaque (현판, x=3..60, y=1..10)
        with 3/4 rosewood top ledge, gold frame molding, and auspicious cloud filigree wings
      - Central full-height vertical silk-brocade hanging scroll (x=18..45, y=0..31):
        cedar top & bottom rollers with brass endcaps, teal-and-gold silk brocade mounting,
        24x22 ivory silk paper displaying our exact 18x20 px brushed Hanja '武' + 2x2 red
        cinnabar artist chop seal at bottom-left + twin crimson bottom tassels
      - Symmetrical flanking carved rosewood shield-brackets (left x=1..16, right x=47..62)
        mounting gleaming crossed twin martial jian swords with brass guards & red silk tassels
    """
    cv = PixelCanvas(64, 32)

    # --- 1. Upper Horizontal Black-and-Gold Lacquered Plaque (현판, x=3..60, y=2..10) ---
    # Wall drop shadow under plaque
    cv.hline(4, 61, 11, pal.c("kuro", 1))
    cv.vline(61, 3, 10, pal.c("kuro", 1))

    # 3/4 Top Rosewood Cornice Ledge of Plaque (y=2..3)
    cv.hline(3, 60, 2, pal.c("wood", 0))
    cv.hline(4, 59, 3, pal.c("cedar", 4))
    cv.vline(3, 3, 10, pal.c("wood", 0))
    cv.vline(60, 3, 10, pal.c("wood", 0))

    # Gold-framed black-lacquer plaque face (x=4..59, y=4..9)
    cv.fill_rect(4, 4, 59, 9, pal.c("kuro", 0))
    cv.hline(4, 59, 4, pal.c("brass", 4))
    cv.hline(4, 59, 9, pal.c("brass", 3))
    cv.vline(4, 4, 9, pal.c("brass", 4))
    cv.vline(59, 4, 9, pal.c("brass", 2))
    cv.hline(3, 60, 10, pal.c("darkwood", 1))

    # Gold auspicious cloud & dragon-scrollwork motifs on left wing (x=6..16) & right wing (x=47..57)
    wing_motif_l = [
        ".yGGy..yGy.",
        "yG..GyyG.Gy",
        ".yy..GG..r.",
        "..yGGy.yy..",
    ]
    wing_motif_r = [
        ".yGy..yGGy.",
        "yG.GyyG..Gy",
        ".r..GG..yy.",
        "..yy.yGGy..",
    ]
    motif_legend = {
        "G": pal.c("brass", 5),
        "y": pal.c("brass", 3),
        "r": pal.c("red", 3),
    }
    cv.stamp_rows(6, 5, wing_motif_l, motif_legend)
    cv.stamp_rows(47, 5, wing_motif_r, motif_legend)

    # --- 2. Flanking Crossed Twin Martial Jian Brackets (Left x=1..16, Right x=47..62) ---
    stamp_crossed_jian_bracket(cv, pal, 1, 12)
    stamp_crossed_jian_bracket(cv, pal, 47, 12)

    # --- 3. Central Vertical Silk-Brocade Hanging Scroll (족자, x=16..47, y=0..31) ---
    # Wall drop shadow on right & bottom of scroll so it pops cleanly in front of plaque
    cv.vline(46, 3, 28, pal.c("kuro", 1))
    cv.hline(19, 47, 30, pal.c("kuro", 1))

    # Braided crimson/gold hanging cord triangle + brass nail at top center (y=0..1)
    cv.px(31, 0, pal.c("brass", 5))
    cv.px(32, 0, pal.c("brass", 4))
    cv.line(31, 0, 26, 1, pal.c("red", 2))
    cv.line(32, 0, 37, 1, pal.c("red", 2))

    # Top Cedar Hanging Roller Bar + Brass Endcaps (상축, x=17..46, y=1..2)
    cv.hline(18, 45, 1, pal.c("wood", 4))
    cv.hline(18, 45, 2, pal.c("wood", 1))
    # Brass endcaps on top roller
    cv.fill_rect(17, 1, 17, 2, pal.c("brass", 4))
    cv.fill_rect(46, 1, 46, 2, pal.c("brass", 3))

    # Silk-Brocade Outer Scroll Body (x=18..45, y=3..27)
    cv.vline(18, 3, 27, pal.c("teal", 0))
    cv.vline(45, 3, 27, pal.c("teal", 0))

    # Top & Bottom Teal-and-Gold Brocade Mounting Bands (천두·지두)
    for y in (3, 4, 27):
        for x in range(19, 45):
            if (x + y) % 4 == 0:
                cv.px(x, y, pal.c("brass", 4))
            elif y == 3:
                cv.px(x, y, pal.c("teal", 3))
            else:
                cv.px(x, y, pal.c("teal", 2))
    # Vertical side brocade borders (x=19, x=44) + 1px gold silk fillet (경대)
    for y in range(5, 27):
        cv.px(19, y, pal.c("teal", 2 if y % 3 != 0 else 4))
        cv.px(44, y, pal.c("teal", 1 if y % 3 != 0 else 3))
    # Decorative crimson/gold vertical paper strips (풍대, x=24 & x=39, y=3..4)
    cv.vline(24, 3, 4, pal.c("red", 3))
    cv.vline(39, 3, 4, pal.c("red", 3))

    # Ivory / Aged Xuan Silk Paper Inner Field (본지, x=20..43, y=5..26 -> 24x22 px!)
    for y in range(5, 27):
        for x in range(20, 44):
            hv = dhash(x // 2, y // 2, 131)
            if x == 20 or y == 5:
                col = pal.c("cream", 6)
            elif x == 43 or y == 26:
                col = pal.c("cream", 4)
            elif hv > 180:
                col = pal.c("cream", 6)
            elif hv < 45:
                col = pal.c("kinari", 5)
            else:
                col = pal.c("cream", 5)
            cv.px(x, y, col)

    # --- 4. Stamp Exact 18x20 Brushed Hanja '武' at (x=24..41, y=6..25) ---
    if len(HANJA_WU_18X20) != 20 or any(len(r) != 18 for r in HANJA_WU_18X20):
        raise AssertionError("HANJA_WU_18X20 must be strictly 18x20")
    cv.stamp_rows(
        24,
        6,
        HANJA_WU_18X20,
        {
            "#": pal.c("kuro", 0),
            "+": pal.c("kuro", 1),
            "*": pal.c("kuro", 2),
        },
    )

    # Crisp 2x2 Vermilion Cinnabar Artist Chop Seal (낙관, x=21..22, y=23..24)
    # Placed with clean ivory silk margin (x=20 on left, x=23..24 before '武')
    cv.px(21, 23, pal.c("red", 3))
    cv.px(22, 23, pal.c("red", 2))
    cv.px(21, 24, pal.c("cream", 5))  # Tiny intaglio seal cut glint
    cv.px(22, 24, pal.c("red", 3))

    # Bottom Weighted Cedar Roller Bar + Gleaming Brass Endcaps (하축, x=16..47, y=28..29)
    cv.hline(18, 45, 28, pal.c("cedar", 4))
    cv.hline(18, 45, 29, pal.c("wood", 1))
    cv.fill_rect(16, 28, 17, 29, pal.c("brass", 5))
    cv.px(16, 29, pal.c("brass", 3))
    cv.fill_rect(46, 28, 47, 29, pal.c("brass", 4))
    cv.px(47, 29, pal.c("brass", 2))

    # Twin Crimson Silk Scroll Bottom Tassels (y=30..31)
    for tx in (25, 38):
        cv.px(tx, 30, pal.c("red", 4))
        cv.px(tx, 31, pal.c("red", 2))

    cv.verify(pal, "mu-w12-in-calligraphy-wall.png")
    return cv


# ===========================================================================
# SPRITE 4: mu-w12-in-bamboo-bath-tub.png (3x2 = 48x32 px)
# 약탕 목욕 삼나무 통 (Hinoki/Cedar Herbal Soaking Tub, Bamboo Towel Rack & Stool)
# ===========================================================================


def build_bamboo_bath_tub(pal: PaletteBank) -> PixelCanvas:
    """
    48x32 px (3x2 tiles)
    Aromatic hinoki/cedar coopered herbal medicinal soaking tub (약탕 목욕통):
      - Oval coopered vertical cedar/floorwood staves (x=2..33, y=6..29) with 2 curved
        braided bamboo/brass barrel hoops
      - Unmistakable 3/4 oval top rim & steaming jade-amber herbal bathwater (y=6..17,
        ~46% visible top plane!) featuring floating pale ginseng root, crimson goji/petals,
        green medicinal leaves, and crisp binary-alpha white steam wisps (y=1..7)
      - Scooped cedar bath ladle resting across right rim (x=24..34, y=12..17)
      - Low 3/4 slatted cedar stepping stool in front of tub (x=11..23, y=25..31)
      - Jointed green-gold bamboo towel rack on right (x=35..46, y=5..29) with plush
        folded white cotton bath towel & herbal balm bowl
    """
    cv = PixelCanvas(48, 32)

    # --- 1. Grounded Contact Shadows ---
    for y in range(26, 31):
        for x in range(5, 33):
            dx = (x - 18.0) / 14.0
            dy = (y - 27.5) / 3.0
            if dx * dx + dy * dy <= 1.0:
                cv.px(x, y, pal.c("kuro", 1))
    cv.hline(12, 24, 31, pal.c("asphalt", 1))
    cv.hline(35, 46, 29, pal.c("kuro", 1))
    cv.hline(36, 46, 30, pal.c("asphalt", 1))

    # --- 2. Coopered Oval Hinoki/Cedar Soaking Tub (cx=17.5, x=2..33, y=6..28) ---
    cx = 17.5
    rx_outer = 15.2
    ry_top = 5.6
    cy_top = 11.8

    # 2A. Vertical Cedar Stave Barrel Body (y=12..28) with curved bottom ellipse
    for x in range(2, 34):
        nx = (x - cx) / rx_outer
        if abs(nx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_rim_front = int(round(cy_top + ry_top * arc))
        y_bot = int(round(24.0 + 4.4 * arc))

        is_edge = abs(nx) > 0.91
        is_seam = (x - 2) % 3 == 0

        for y in range(12, y_bot + 1):
            if is_edge or y == y_bot:
                cv.px(x, y, pal.c("cedar", 0) if nx < 0.3 else pal.c("wood", 0))
                continue

            # Cylindrical stave shading from top-left daylight
            if nx < -0.55:
                col = pal.c("cedar", 5 if not is_seam else 3)
            elif nx < -0.10:
                col = pal.c("cedar", 4 if not is_seam else 2)
            elif nx < 0.35:
                col = pal.c("floorwood", 4 if not is_seam else 2)
            elif nx < 0.72:
                col = pal.c("cedar", 2 if not is_seam else 1)
            else:
                col = pal.c("wood", 2 if not is_seam else 1)

            # Subtle dark shadow directly under front rim lip
            if y == y_rim_front + 1:
                col = pal.c("wood", 1 if nx > 0 else 2)

            cv.px(x, y, col)

        # 2B. Two Curved Braided Bamboo / Brass Barrel Hoops following 3/4 oval cylinder!
        for hoop_base in (16.2, 21.6):
            hy = int(round(hoop_base + 3.6 * arc))
            if hy < y_bot and not is_edge:
                braid = (x + int(hoop_base)) % 2 == 0
                if nx < -0.2:
                    hcol = pal.c("brass", 5 if braid else 4)
                elif nx < 0.4:
                    hcol = pal.c("brass", 4 if braid else 3)
                else:
                    hcol = pal.c("brass", 2 if braid else 1)
                cv.px(x, hy, hcol)
                if hy + 1 < y_bot:
                    cv.px(x, hy + 1, pal.c("wood", 1 if nx < 0.4 else 0))

    # 2C. 3/4 Top Oval Rim & Steaming Jade-Amber Herbal Bathwater (y=5..19)
    for y in range(5, 20):
        for x in range(2, 34):
            dx = (x - cx) / rx_outer
            dy = (y - cy_top) / ry_top
            dist = math.sqrt(dx * dx + dy * dy)
            if dist > 1.05:
                continue

            # Inner opening ellipse guarantees continuous 2px hinoki rim all around (including front!)
            dx_in = (x - cx) / (rx_outer - 2.3)
            dy_in = (y - cy_top) / (ry_top - 1.65)
            in_dist = math.sqrt(dx_in * dx_in + dy_in * dy_in)

            if dist > 0.95:
                # Soft material-colored 1px outer rim contour (cedar[0] / wood[0])
                cv.px(x, y, pal.c("cedar", 0) if dx + dy < 0.25 else pal.c("wood", 0))
            elif in_dist >= 1.0:
                # Continuous golden-hinoki coopered wooden rim top plane
                if dx + dy < -0.25:
                    cv.px(x, y, pal.c("cedar", 6))
                elif dx < 0.35 and dy < 0.78:
                    cv.px(x, y, pal.c("cedar", 5))
                else:
                    cv.px(x, y, pal.c("cedar", 4))
            else:
                # Inside tub opening: 1px wet inner cedar wall along back arc, then herbal water!
                dy_water = (y - (cy_top + 1.05)) / (ry_top - 1.85)
                if y <= 9 and (dx_in * dx_in + dy_water * dy_water > 0.82):
                    cv.px(x, y, pal.c("floorwood", 2 if dx < 0 else 1))
                else:
                    hv = dhash(x, y, 211)
                    if dy_in < -0.45:
                        wcol = pal.c("teal", 1 if dx > 0 else 2)
                    elif dy_in < 0.08:
                        wcol = pal.c("teal", 3 if hv < 170 else 4)
                    elif dy_in < 0.58:
                        wcol = pal.c("moss", 3 if hv > 130 else 2)
                    else:
                        wcol = pal.c("teal", 2)
                    cv.px(x, y, wcol)

    # Warm amber herbal infusion ripples & surface shimmer inside water
    cv.hline(9, 15, 11, pal.c("teal", 4))
    cv.hline(14, 20, 14, pal.c("straw", 3))
    cv.hline(8, 12, 13, pal.c("moss", 4))
    cv.hline(18, 22, 10, pal.c("teal", 4))

    # Floating Medicinal Herbs in the Bath:
    # 1) Pale sliced/whole ginseng root (인삼, x=10..13, y=11..12)
    cv.px(10, 12, pal.c("cream", 5))
    cv.px(11, 11, pal.c("cream", 6))
    cv.px(12, 11, pal.c("cream", 5))
    cv.px(13, 12, pal.c("straw", 4))
    # 2) Floating crimson goji berries & red safflower petals (구기자/약꽃잎)
    for gx, gy, gc in [(16, 12, 4), (17, 13, 3), (21, 11, 4), (13, 14, 4), (8, 12, 3)]:
        cv.px(gx, gy, pal.c("red", gc))
    cv.px(19, 13, pal.c("pink", 4))
    # 3) Floating green mugwort / medicinal leaves (약초잎)
    cv.px(9, 14, pal.c("foliage", 5))
    cv.px(10, 14, pal.c("foliage", 4))
    cv.px(22, 12, pal.c("green", 4))
    cv.px(23, 12, pal.c("foliage", 5))

    # 2D. Scooped Wooden Bath Ladle Resting on Right Rim (나무 바가지, x=23..34, y=12..16)
    ladle_rows = [
        ".cccc......",
        "cCTTTccCCw.",
        "cwccww..ccw",
        ".wwww....ww",
    ]
    cv.stamp_rows(
        23,
        12,
        ladle_rows,
        {
            "c": pal.c("cedar", 5),
            "C": pal.c("cedar", 6),
            "T": pal.c("teal", 3),
            "w": pal.c("wood", 1),
        },
    )

    # 2E. Wispy White Steam Rising Above Herbal Water (binary alpha 255 ONLY, cool+white pairs)
    steam_pts = [
        # Left wisp
        (10, 8, "white", 5), (10, 7, "coolwhite", 3), (11, 6, "white", 6),
        (11, 5, "coolwhite", 4), (10, 4, "white", 6), (10, 3, "coolwhite", 3), (11, 2, "white", 5),
        # Center tall wisp
        (17, 8, "white", 6), (18, 7, "coolwhite", 3), (18, 6, "white", 6), (17, 5, "coolwhite", 4),
        (17, 4, "white", 6), (18, 3, "coolwhite", 3), (18, 2, "white", 5), (17, 1, "coolwhite", 3),
        # Right wisp
        (24, 7, "white", 5), (25, 6, "coolwhite", 3), (25, 5, "white", 6),
        (24, 4, "coolwhite", 4), (24, 3, "white", 5),
    ]
    for sx, sy, sramp, sidx in steam_pts:
        cv.px(sx, sy, pal.c(sramp, sidx))

    # --- 3. Front 3/4 Slatted Hinoki Stepping Stool (나무 발판, x=11..23, y=25..31) ---
    # Stool top 3/4 plane (x=11..23, y=25..28)
    cv.hline(12, 22, 25, pal.c("wood", 0))
    cv.fill_rect(12, 26, 22, 28, pal.c("cedar", 5))
    cv.vline(11, 26, 30, pal.c("wood", 0))
    cv.vline(23, 26, 30, pal.c("wood", 0))
    # Horizontal slat gap & front lip bevel on stepping stool
    cv.hline(12, 22, 27, pal.c("wood", 2))
    cv.hline(12, 22, 28, pal.c("cedar", 4))
    cv.hline(12, 22, 29, pal.c("wood", 1))
    # Two sturdy stool block legs (left x=12..14, right x=20..22 at y=29..30)
    cv.fill_rect(12, 29, 14, 30, pal.c("cedar", 3))
    cv.fill_rect(20, 29, 22, 30, pal.c("cedar", 2))
    cv.hline(15, 19, 30, pal.c("kuro", 0))  # Shadow under stool arch

    # --- 4. Bamboo Towel Rack & Folded White Cotton Towel (x=35..46, y=5..29) ---
    # 3/4 Wooden/Bamboo base runners at bottom of rack (y=27..28)
    cv.fill_rect(35, 27, 38, 28, pal.c("wood", 3))
    cv.px(35, 28, pal.c("wood", 0))
    cv.fill_rect(43, 27, 46, 28, pal.c("wood", 2))
    cv.px(46, 28, pal.c("wood", 0))

    # Left & Right Vertical Jointed Bamboo Uprights (x=36..37 and x=44..45, y=5..27)
    for bx in (36, 44):
        cv.px(bx, 5, pal.c("moss", 5))
        cv.px(bx + 1, 5, pal.c("moss", 3))
        for y in range(6, 27):
            if y in (10, 16, 22):
                # Dark bamboo node ring
                cv.px(bx, y, pal.c("moss", 1))
                cv.px(bx + 1, y, pal.c("moss", 0))
            else:
                cv.px(bx, y, pal.c("moss", 4 if bx == 36 else 3))
                cv.px(bx + 1, y, pal.c("moss", 2 if bx == 36 else 1))

    # Top bamboo crossbar (y=7..8) & lower bamboo shelf bars (y=23..24)
    cv.hline(35, 46, 7, pal.c("moss", 4))
    cv.hline(35, 46, 8, pal.c("moss", 1))
    cv.hline(37, 44, 23, pal.c("straw", 4))
    cv.hline(37, 44, 24, pal.c("moss", 1))

    # Plush Folded White Cotton Bath Towel Draped Over Top Bamboo Bar (x=38..43, y=6..19)
    # 3/4 rounded fold over top bar (y=6..7)
    cv.hline(38, 43, 6, pal.c("coolwhite", 1))
    cv.hline(38, 43, 7, pal.c("white", 6))
    for y in range(8, 19):
        cv.px(38, y, pal.c("coolwhite", 1))
        cv.px(39, y, pal.c("white", 6))
        cv.px(40, y, pal.c("white", 5))
        cv.px(41, y, pal.c("white", 5 if y < 14 else 4))
        cv.px(42, y, pal.c("coolwhite", 4))
        cv.px(43, y, pal.c("coolwhite", 1))
    # Classic indigo-blue woven bathhouse stripe near towel hem (y=16)
    cv.hline(39, 42, 16, pal.c("blue", 3))
    cv.px(39, 16, pal.c("blue", 4))
    # Bottom hem & back towel layer peeking 1px lower
    cv.hline(38, 43, 19, pal.c("coolwhite", 1))
    cv.hline(39, 42, 20, pal.c("coolwhite", 3))

    # Small ceramic herbal bath-salve bowl on lower bamboo shelf (x=39..42, y=20..22)
    cv.hline(40, 41, 20, pal.c("red", 3))
    cv.hline(39, 42, 21, pal.c("cream", 5))
    cv.hline(39, 42, 22, pal.c("cream", 3))

    cv.verify(pal, "mu-w12-in-bamboo-bath-tub.png")
    return cv


# ===========================================================================
# SPRITE 5: mu-w12-in-wine-cellar-rack.png (4x3 = 64x48 px)
# 주루 백년가주 대형 술독 선반 (Tavern Cellar 2-Tier 6-Jar '백년가주' Wine Rack)
# ===========================================================================


def stamp_wine_jar(
    cv: PixelCanvas,
    pal: PaletteBank,
    ox: int,
    oy: int,
    seed: int = 0,
    unsealed: bool = False,
) -> None:
    """
    Sculpted 11x15 px plump glazed earthenware '백년가주' wine jar (술독):
      - Tied ruffled crimson cloth & hemp-cord cover (or open amber wine rim if unsealed)
      - Glossy jujube/terracotta ceramic belly (brick + aka + cha + kuro[0] deep glaze shadow)
        with crisp upper-left ceramic specular glint
      - 7x7 rotated diamond cream rice-paper '酒' seal label on belly
    """
    # 1. Plump earthenware belly silhouette (y = oy+3 .. oy+14, width 11 at widest)
    widths = [
        (2, 8),   # dy=3: neck below cord
        (1, 9),   # dy=4: upper shoulder
        (0, 10),  # dy=5: upper belly
        (0, 10),  # dy=6: mid belly
        (0, 10),  # dy=7: widest belly
        (0, 10),  # dy=8: mid-lower belly
        (0, 10),  # dy=9: lower belly
        (1, 9),   # dy=10: taper
        (1, 9),   # dy=11: lower taper
        (2, 8),   # dy=12: foot shoulder
        (3, 7),   # dy=13: foot ring
    ]
    for idx, (lx, rx) in enumerate(widths):
        dy = idx + 3
        y = oy + dy
        span = max(1, rx - lx)
        for dx in range(lx, rx + 1):
            x = ox + dx
            rel_x = (dx - lx) / span
            rel_y = idx / 10.0
            hv = dhash(x, y, seed + 17)

            if dx == lx:
                col = pal.c("brick", 1 if rel_y < 0.6 else 0)
            elif dx == rx or idx == 10:
                col = pal.c("kuro", 0 if rel_x > 0.5 else 1)
            else:
                # Curved glossy ceramic shading from top-left light
                illum = (1.0 - rel_x) * 0.68 + (1.0 - rel_y) * 0.32
                if hv > 215:
                    illum += 0.08
                if illum > 0.78:
                    col = pal.c("brick", 5)
                elif illum > 0.60:
                    col = pal.c("brick", 4)
                elif illum > 0.43:
                    col = pal.c("brick", 3)
                elif illum > 0.27:
                    col = pal.c("brick", 2)
                else:
                    col = pal.c("brick", 1)
            cv.px(x, y, col)

    # Crisp fired-glaze specular highlight on upper-left ceramic shoulder!
    cv.px(ox + 2, oy + 4, pal.c("aka", 7))
    cv.px(ox + 3, oy + 4, pal.c("brick", 6))
    cv.px(ox + 1, oy + 5, pal.c("aka", 6))
    cv.px(ox + 2, oy + 5, pal.c("brick", 6))
    cv.px(ox + 1, oy + 6, pal.c("brick", 5))

    # 2. Top Seal: Tied Crimson Cloth Cover & Braided Hemp Cord (or Open Rim if unsealed)
    if not unsealed:
        cap_rows = [
            "...rRRRr...",  # dy=0: crowned crimson cloth top
            "..rRRRRRr..",  # dy=1: sunlit crimson dome
            "..yyyyyyy..",  # dy=2: tight golden-hemp binding cord
            ".rRrmRmrRr.",  # dy=3: ruffled red cloth skirt frill over neck
        ]
        cv.stamp_rows(
            ox,
            oy,
            cap_rows,
            {
                "R": pal.c("red", 4),
                "r": pal.c("red", 3),
                "m": pal.c("red", 1),
                "y": pal.c("brass", 4),
            },
        )
        cv.px(ox + 4, oy, pal.c("red", 5))
        cv.px(ox + 8, oy + 2, pal.c("brass", 2))
    else:
        # Unsealed 3/4 open ceramic mouth showing glistening amber '백년가주' wine inside!
        open_rows = [
            "..bbbbbbb..",
            ".bboOOOobb.",
            "..bbbbbbb..",
        ]
        cv.stamp_rows(
            ox,
            oy + 1,
            open_rows,
            {
                "b": pal.c("brick", 2),
                "o": pal.c("orange", 3),
                "O": pal.c("orange", 5),
            },
        )
        # Red cloth cover loosened & draped on right neck shoulder
        cv.px(ox + 8, oy + 3, pal.c("red", 4))
        cv.px(ox + 9, oy + 4, pal.c("red", 3))
        cv.px(ox + 9, oy + 5, pal.c("red", 2))

    # 3. Rotated 7x7 Diamond Paper '酒' Label Centered on Belly (ox+2..ox+8, oy+5..oy+11)
    # Diamond widths: 1, 3, 5, 7, 5, 3, 1 -> crisp 45-degree square talisman label!
    diamond_rows = [
        "...C...",
        "..CCC..",
        ".CCrCC.",
        "CCrkrcc",
        ".CCrcc.",
        "..ccc..",
        "...c...",
    ]
    cv.stamp_rows(
        ox + 2,
        oy + 5,
        diamond_rows,
        {
            "C": pal.c("cream", 6),
            "c": pal.c("cream", 4),
            "r": pal.c("red", 3),
            "k": pal.c("kuro", 0),
        },
    )


def build_wine_cellar_rack(pal: PaletteBank) -> PixelCanvas:
    """
    64x48 px (4x3 tiles)
    Heavy 2-tier timber tavern cellar wine-jar rack (주루 백년가주 대형 술독 선반):
      - Unmistakable 3/4 top plank shelf (x=2..50, y=2..10) with mortised beam ends,
        coiled hemp rope + wooden bung mallet on left, and ceramic tasting flasks on right
      - Sturdy rosewood/cedar posts & scalloped wooden cradle crossbeams holding
        6 plump glazed earthenware '백년가주' wine jars (3 upper + 3 lower), each with
        tied crimson cloth & cord covers and rotated diamond '酒' labels
      - Right-front foreground tasting station (x=45..62, y=18..46): opened 7th wine jar
        with long-handled bamboo wine dipper resting in its mouth + low 3/4 wooden tray
        holding two ceramic wine-tasting bowls filled with golden-amber wine
    """
    cv = PixelCanvas(64, 48)

    # --- 1. Grounded Floor Contact Shadows ---
    cv.hline(3, 52, 45, pal.c("kuro", 0))
    cv.hline(4, 53, 46, pal.c("asphalt", 1))
    cv.hline(44, 62, 46, pal.c("kuro", 0))
    cv.hline(45, 62, 47, pal.c("asphalt", 1))

    # --- 2. Dark Cellar Interior Depth Behind Rack Tiers (x=5..48, y=10..43) ---
    cv.fill_rect(5, 10, 48, 43, pal.c("darkwood", 1))
    # Rear vertical posts glimpsed in 3/4 depth
    cv.vline(6, 10, 43, pal.c("darkwood", 3))
    cv.vline(26, 10, 43, pal.c("darkwood", 2))
    cv.vline(46, 10, 43, pal.c("darkwood", 2))
    # Horizontal wall-side rear brace rails
    cv.hline(6, 47, 13, pal.c("darkwood", 2))
    cv.hline(6, 47, 30, pal.c("darkwood", 2))

    # --- 3. 3/4 Top Plank Shelf & Mortised Crossbeam Header (x=1..51, y=2..10) ---
    paint_cedar_plank_top(cv, pal, 3, 3, 49, 8, seed=88, plank_rows=(5,))
    cv.hline(3, 49, 2, pal.c("wood", 0))
    cv.vline(2, 3, 10, pal.c("wood", 0))
    cv.vline(50, 3, 10, pal.c("wood", 0))
    # Sunlit front edge of 3/4 top shelf + mortised beam fascia (y=9..10)
    cv.hline(3, 49, 3, pal.c("cedar", 5))
    cv.hline(2, 50, 9, pal.c("wood", 5))
    cv.hline(2, 50, 10, pal.c("darkwood", 2))
    # Protruding mortise-and-tenon beam pegs on left (x=1) & right (x=51)
    cv.fill_rect(1, 8, 2, 10, pal.c("wood", 4))
    cv.px(1, 8, pal.c("wood", 0))
    cv.fill_rect(50, 8, 51, 10, pal.c("wood", 2))
    cv.px(51, 10, pal.c("wood", 0))

    # Small Tavern Cellar Props on 3/4 Top Shelf (leaving ~70% wood top clearly visible!):
    # Left: Coiled hemp sealing rope (x=6..11, y=4..7) + wooden bung mallet (x=13..18, y=5..7)
    cv.fill_rect(7, 4, 10, 7, pal.c("straw", 4))
    cv.px(6, 5, pal.c("straw", 3))
    cv.px(11, 6, pal.c("straw", 2))
    cv.hline(8, 9, 5, pal.c("wood", 2))  # Hole in center of rope coil
    # Wooden bung mallet
    cv.fill_rect(13, 4, 15, 6, pal.c("cedar", 5))
    cv.hline(13, 15, 7, pal.c("wood", 2))
    cv.hline(16, 19, 5, pal.c("straw", 4))
    # Right: Small celadon wine ewer & ledger slip (x=40..46, y=1..7)
    cv.px(42, 1, pal.c("red", 3))
    cv.hline(41, 43, 2, pal.c("teal", 4))
    cv.fill_rect(41, 3, 43, 6, pal.c("teal", 3))
    cv.px(41, 3, pal.c("teal", 5))
    cv.hline(41, 43, 7, pal.c("darkwood", 1))

    # --- 4. Six Plump Sealed '백년가주' Jars in 2 Tiers (3 Upper, 3 Lower) ---
    jar_xs = (8, 21, 34)
    # Upper Tier Jars (y=11..24)
    for j_idx, jx in enumerate(jar_xs):
        stamp_wine_jar(cv, pal, jx, 11, seed=10 + j_idx * 19, unsealed=False)

    # Upper Tier Scalloped Wooden Jar-Cradle Shelf Beam (y=24..26)
    cv.hline(4, 48, 25, pal.c("wood", 4))
    cv.hline(4, 48, 26, pal.c("darkwood", 1))
    # Wooden cradle chocks wedging between the round jar bellies!
    for wx in (6, 19, 32, 45):
        cv.fill_rect(wx, 23, wx + 1, 24, pal.c("cedar", 4 if wx < 35 else 3))
        cv.px(wx, 26, pal.c("brass", 4))  # Brass tenon pin

    # Lower Tier Jars (y=28..41)
    for j_idx, jx in enumerate(jar_xs):
        stamp_wine_jar(cv, pal, jx, 28, seed=70 + j_idx * 23, unsealed=False)

    # Lower Tier Scalloped Wooden Jar-Cradle Shelf Beam (y=41..43)
    cv.hline(4, 48, 42, pal.c("wood", 4))
    cv.hline(4, 48, 43, pal.c("darkwood", 1))
    for wx in (6, 19, 32, 45):
        cv.fill_rect(wx, 40, wx + 1, 41, pal.c("cedar", 4 if wx < 35 else 3))
        cv.px(wx, 43, pal.c("brass", 3))

    # --- 5. Front Heavy Timber Corner Uprights & Feet (x=3..5 and x=48..50) ---
    for px0, sunlit in [(3, True), (48, False)]:
        cv.vline(px0, 9, 44, pal.c("wood", 0 if sunlit else 2))
        cv.vline(px0 + 1, 9, 44, pal.c("cedar", 4) if sunlit else pal.c("wood", 3))
        cv.vline(px0 + 2, 9, 44, pal.c("wood", 2 if sunlit else 0))
        # Iron/brass reinforcement bands at middle & foot of main rack posts
        cv.hline(px0, px0 + 2, 25, pal.c("steel", 3 if sunlit else 2))
        cv.hline(px0, px0 + 2, 42, pal.c("steel", 3 if sunlit else 2))
        cv.px(px0 + 1, 25, pal.c("brass", 4))
        cv.px(px0 + 1, 42, pal.c("brass", 4))
        # Sturdy post foot block at y=44
        cv.hline(px0, px0 + 2, 44, pal.c("darkwood", 0))

    # --- 6. Foreground Tasting Jar, Bamboo Wine Dipper & Tasting Bowls (x=42..62, y=17..46) ---
    # 6A. Opened 7th Earthenware Cellar Jar on Right Floor (x=51..61, y=26..40)
    stamp_wine_jar(cv, pal, 51, 26, seed=303, unsealed=True)
    cv.hline(53, 58, 40, pal.c("kuro", 0))

    # 6B. Long-Handled Jointed Bamboo Wine Dipper (대나무 술국자, x=48..57, y=16..28)
    # Angled slender bamboo handle rising out of the unsealed jar's mouth!
    dipper_pts = [
        (49, 16), (50, 17), (50, 18), (51, 19), (52, 20),
        (52, 21), (53, 22), (54, 23), (54, 24), (55, 25), (56, 26), (56, 27),
    ]
    for idx, (dx, dy) in enumerate(dipper_pts):
        cv.px(dx, dy, pal.c("straw", 5 if idx % 4 != 0 else 2))
        cv.px(dx + 1, dy, pal.c("moss", 2))
    # Red hanging loop at top tip of bamboo dipper handle
    cv.px(48, 15, pal.c("red", 3))
    cv.px(49, 15, pal.c("red", 4))

    # 6C. Low 3/4 Rosewood Tasting Stand & Two Ceramic Wine Bowls in Front (x=42..58, y=38..46)
    # 3/4 Top surface of low tasting tray/stool (x=42..58, y=39..43)
    paint_rosewood_plank_top(cv, pal, 43, 40, 57, 43, seed=199)
    cv.hline(43, 57, 39, pal.c("wood", 0))
    cv.vline(42, 40, 45, pal.c("wood", 0))
    cv.vline(58, 40, 45, pal.c("wood", 0))
    cv.hline(43, 57, 44, pal.c("wood", 4))
    # Short carved tray legs at y=45
    cv.fill_rect(43, 45, 45, 46, pal.c("wood", 2))
    cv.fill_rect(55, 45, 57, 46, pal.c("darkwood", 2))

    # Left Tasting Bowl: Wide White-and-Blue Porcelain Wine Bowl filled with Amber Wine (x=44..49, y=37..41)
    bowl_white = [
        ".cWWWWc.",
        "cWooooWc",
        "cWBBBBwc",
        ".cccccc.",
    ]
    cv.stamp_rows(
        43,
        37,
        bowl_white,
        {
            "W": pal.c("white", 6),
            "w": pal.c("coolwhite", 4),
            "c": pal.c("coolwhite", 1),
            "B": pal.c("blue", 3),
            "o": pal.c("orange", 4),
        },
    )
    cv.px(46, 38, pal.c("yellow", 5))  # Golden wine surface gleam!

    # Right Tasting Bowl: Glazed Terracotta Tavern Bowl filled with Amber Wine (x=51..57, y=38..42)
    bowl_red = [
        ".bRRRRb.",
        "bRooooRb",
        ".brrrrb.",
    ]
    cv.stamp_rows(
        51,
        39,
        bowl_red,
        {
            "R": pal.c("brick", 5),
            "r": pal.c("brick", 3),
            "b": pal.c("brick", 1),
            "o": pal.c("orange", 4),
        },
    )
    cv.px(54, 40, pal.c("yellow", 5))

    cv.verify(pal, "mu-w12-in-wine-cellar-rack.png")
    return cv


# ---------------------------------------------------------------------------
# Batch Orchestrator & CLI Entrypoint
# ---------------------------------------------------------------------------


def generate_all(out_dir: Path, palette_path: Path = DEFAULT_PALETTE_PATH) -> List[Path]:
    pal = PaletteBank(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)

    jobs = [
        ("mu-w12-in-escort-strongbox.png", build_escort_strongbox),
        ("mu-w12-in-hidden-weapon-cabinet.png", build_hidden_weapon_cabinet),
        ("mu-w12-in-calligraphy-wall.png", build_calligraphy_wall),
        ("mu-w12-in-bamboo-bath-tub.png", build_bamboo_bath_tub),
        ("mu-w12-in-wine-cellar-rack.png", build_wine_cellar_rack),
    ]

    saved: List[Path] = []
    for filename, builder in jobs:
        canvas = builder(pal)
        img = canvas.to_image()
        target = out_dir / filename
        img.save(target, format="PNG")
        saved.append(target)
        print(f"[G32] wrote {target.name} ({canvas.w}x{canvas.h} px)")

    return saved


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Worker G32 Murim Wuxia Interiors B (5 sprites)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH)
    args = parser.parse_args()
    generate_all(args.out, args.palette)


if __name__ == "__main__":
    main()
