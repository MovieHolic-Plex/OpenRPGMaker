#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V23) — Hunter Plaza & Raid Staging Props.

Handcrafted 1-pass 3/4 modern-fantasy RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0, av=0, #000000=0`),
verified via `objectgen_v2.palette.verify_sprite` inside a `tempfile.TemporaryDirectory`
staging area before copying into `tiledata/hunter-gate/ogv2-f180/pieces/`.

Strict visual & compliance rules:
  - Material-colored dark contours (`kuro[0]`, `navy[0]`, `steel[0]`, `stone[0]`,
    `concrete[0]`, `foliage[0]`), zero `#000000` pure black.
  - Clear 3/4 top planes, beveled sunlit left edges, shaded right 3/4 depth returns,
    and 2-tone contact ground shadows (`kuro[0]` + `pavement[0]`).
  - Emerald green cross (`green[4]`) ONLY on medical gear (zero red on medical).
  - ZERO letters / text / numbers anywhere — pure pixel-art emblems & pictograms.

Generates 10 sprites + `tiledata/hunter-gate/ogv2-f180/meta_v23.json`:
  1. hg-f18-prop-memorial-cenotaph      (3x4 = 48x64px, type: structure)
  2. hg-f18-prop-potion-vending-duo     (2x2 = 32x32px, type: prop)
  3. hg-f18-prop-drone-dock-pad         (3x2 = 48x32px, type: prop)
  4. hg-f18-prop-street-lamp-banner     (1x3 = 16x48px, type: prop)
  5. hg-f18-prop-granite-planter-bench  (3x2 = 48x32px, type: prop)
  6. hg-f18-prop-weapon-field-rack      (3x2 = 48x32px, type: prop)
  7. hg-f18-prop-mana-core-crates       (3x2 = 48x32px, type: prop)
  8. hg-f18-prop-field-stretcher-station(3x2 = 48x32px, type: prop)
  9. hg-f18-prop-portable-comm-console  (2x2 = 32x32px, type: prop)
 10. hg-f18-prop-warning-holo-sign      (2x3 = 32x48px, type: prop)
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

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v23.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas locked to hunter-gate ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


def draw_shadow_band(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, power: float = 1.7
) -> None:
    """2-tone rounded-rectangle contact shadow (`kuro[0]` inner, `pavement[0]` outer)."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = max(1.0, (x1 - x0) * 0.5)
    ry = max(1.0, (y1 - y0) * 0.5)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = abs((x - cx) / rx)
            dy = abs((y - cy) / ry)
            dist = (dx**power) + (dy**power)
            if dist <= 1.08:
                cv.p_under(x, y, C("kuro", 0) if dist <= 0.72 else C("pavement", 0))


# ==============================================================================
# 1. hg-f18-prop-memorial-cenotaph (48x64, structure) — 순직 헌터 추모 오벨리스크
# ==============================================================================
def build_memorial_cenotaph() -> Canvas:
    cv = Canvas(48, 64)
    draw_shadow_band(cv, 3, 58, 44, 62)

    # --- Tier 1: Wide Cool-Granite Plaza Step (x=4..43, y=51..60) ---
    cv.rect(4, 51, 43, 60, C("stone", 0))
    # 3/4 top plane (y=52..55)
    for y in range(52, 56):
        for x in range(5, 43):
            tone = 5 if (y == 52 and x < 34) else (4 if x < 36 else 3)
            if (x - 5) % 9 == 0:
                tone = max(2, tone - 2)
            cv.p(x, y, C("stone", tone))
    cv.hline(5, 41, 55, C("stone", 5))
    # Front riser (y=56..59)
    for y in range(56, 60):
        for x in range(5, 43):
            if x >= 40:
                cv.p(x, y, C("stone", 1))
            elif (x - 5) % 9 == 0:
                cv.p(x, y, C("stone", 1))
            else:
                cv.p(x, y, C("stone", 3 if y < 58 else 2))

    # Front protruding tribute step (x=15..32, y=55..61)
    cv.rect(15, 55, 32, 61, C("stone", 0))
    cv.rect(16, 56, 31, 57, C("stone", 5))
    cv.hline(16, 30, 56, C("stone", 6))
    cv.rect(16, 58, 31, 60, C("stone", 3))
    cv.vline(31, 56, 60, C("stone", 1))
    cv.hline(23, 24, 58, C("stone", 2))

    # --- Tier 2: Polished Dark-Granite Stepped Base (x=8..39, y=42..53) ---
    cv.rect(8, 42, 39, 53, C("kuro", 0))
    # 3/4 polished obsidian-granite top plane (y=43..46)
    for y in range(43, 47):
        for x in range(9, 39):
            base = 4 if x < 33 else 2
            if x + y in (54, 55, 66):
                base = min(6, base + 2)
            elif (x - 9) % 10 == 0:
                base = 2
            cv.p(x, y, C("kuro", base))
    cv.hline(9, 36, 46, C("kuro", 5))
    # Gold inlay fillet (y=47)
    cv.hline(9, 36, 47, C("cha", 6))
    cv.hline(37, 38, 47, C("cha", 4))
    # Polished front riser (y=48..52)
    for y in range(48, 53):
        for x in range(9, 39):
            if x >= 36:
                cv.p(x, y, C("kuro", 1))
            elif x <= 10:
                cv.p(x, y, C("kuro", 3))
            else:
                cv.p(x, y, C("kuro", 2 if (x + y) % 7 else 3))

    # --- Tier 3: Pedestal Shrine Block with Emblem Plaque (x=13..34, y=29..44) ---
    # Flared cornice cap (x=12..35, y=29..33)
    cv.rect(12, 29, 35, 33, C("kuro", 0))
    cv.rect(13, 30, 34, 31, C("kuro", 4))
    cv.hline(13, 31, 30, C("kuro", 6))
    cv.hline(13, 32, 32, C("cha", 6))
    cv.p(33, 32, C("cha", 4))
    cv.p(34, 32, C("cha", 3))

    # Pedestal body (x=13..34, y=33..44)
    cv.rect(13, 33, 34, 44, C("kuro", 0))
    for y in range(34, 44):
        for x in range(14, 34):
            if x >= 31:
                cv.p(x, y, C("kuro", 1))
            elif x == 14:
                cv.p(x, y, C("kuro", 4))
            else:
                cv.p(x, y, C("kuro", 2 if y > 40 else 3))
    cv.hline(14, 30, 43, C("cha", 5))

    # Hunter Memorial Shield Plaque (x=18..28, y=35..42) — Pure Shield + Sword Emblem
    cv.rect(18, 35, 28, 42, C("cha", 5))
    cv.hline(18, 27, 35, C("cha", 7))
    cv.rect(19, 36, 27, 41, C("navy", 1))
    cv.rect(20, 36, 26, 40, C("navy", 2))
    # Winged sword crest inside shield (zero text)
    cv.vline(23, 36, 41, C("coolwhite", 5))
    cv.hline(21, 25, 38, C("cha", 7))
    cv.p(20, 37, C("glass", 5))
    cv.p(26, 37, C("glass", 5))
    cv.p(21, 39, C("blue", 4))
    cv.p(25, 39, C("blue", 4))

    # --- Tapered Polished Dark-Granite Obelisk Shaft (y=13..29) ---
    for y in range(14, 30):
        t = (y - 14) / 15.0  # 0 at top, 1 at bottom
        lx = int(round(18 - 2 * t))
        rx = int(round(29 + 2 * t))
        cv.p(lx, y, C("kuro", 0))
        cv.p(rx, y, C("kuro", 0))
        for x in range(lx + 1, rx):
            if x == lx + 1:
                # Sunlit left-front granite facet
                cv.p(x, y, C("kuro", 6 if (y % 5 == 1) else 5))
            elif x >= rx - 2:
                # 3/4 shaded right granite facet
                cv.p(x, y, C("kuro", 1 if x == rx - 1 else 2))
            else:
                # Front polished face with subtle diagonal reflection
                refl = (x + y) in (36, 37, 43)
                cv.p(x, y, C("kuro", 4 if refl else 3))

    # Glowing Sapphire Mana Rune Channel carved down obelisk center (x=22..24, y=16..27)
    cv.vline(22, 16, 27, C("blue", 1))
    cv.vline(24, 16, 27, C("kuro", 1))
    for y in range(16, 28):
        c_rune = C("glass", 6) if y in (17, 20, 23, 26) else C("blue", 4)
        cv.p(23, y, c_rune)
    # Diamond mana node near top of shaft
    cv.p(22, 19, C("glass", 5))
    cv.p(24, 19, C("blue", 4))

    # --- Crown Brazier Bowl (x=16..31, y=11..14) ---
    cv.rect(17, 13, 30, 14, C("kuro", 0))
    cv.hline(18, 29, 14, C("cha", 5))
    cv.hline(18, 27, 13, C("cha", 7))
    cv.rect(16, 11, 31, 12, C("kuro", 0))
    cv.hline(17, 29, 12, C("kuro", 4))
    cv.hline(28, 30, 12, C("kuro", 2))
    # Glowing mana coal bed inside 3/4 bowl top (y=11)
    cv.hline(18, 29, 11, C("blue", 3))
    cv.hline(20, 27, 11, C("glass", 5))
    cv.hline(22, 25, 11, C("white", 6))

    # --- Eternal Blue Mana Flame (y=1..10, centered at x=23..24) ---
    flame_rows = [
        (10, 19, 28, "blue", 3, 20, 27, "glass", 5, 22, 25, "white", 6),
        (9, 19, 28, "blue", 3, 20, 26, "glass", 5, 22, 25, "white", 6),
        (8, 19, 27, "blue", 3, 21, 26, "glass", 5, 22, 24, "white", 6),
        (7, 20, 27, "blue", 3, 21, 25, "glass", 6, 23, 24, "white", 6),
        (6, 20, 26, "blue", 4, 22, 25, "glass", 6, 23, 23, "white", 6),
        (5, 21, 26, "blue", 4, 22, 24, "glass", 5, 23, 23, "glass", 6),
        (4, 21, 25, "blue", 3, 22, 24, "glass", 5, -1, -2, "white", 6),
        (3, 22, 25, "blue", 3, 23, 24, "glass", 5, -1, -2, "white", 6),
        (2, 23, 24, "blue", 4, 23, 23, "glass", 6, -1, -2, "white", 6),
    ]
    for y, ax0, ax1, ar, ai, mx0, mx1, mr, mi, cx0, cx1, cr, ci in flame_rows:
        cv.hline(ax0, ax1, y, C(ar, ai))
        cv.hline(mx0, mx1, y, C(mr, mi))
        if cx0 >= 0:
            cv.hline(cx0, cx1, y, C(cr, ci))
    # Wispy secondary tongue & mana sparks
    cv.p(20, 5, C("blue", 2))
    cv.p(27, 6, C("blue", 2))
    cv.p(18, 4, C("glass", 5))
    cv.p(29, 5, C("glass", 6))
    cv.p(24, 1, C("glass", 5))
    cv.p(17, 8, C("blue", 4))

    # --- White Memorial Flower Wreaths (Left & Right on Tier 2) ---
    for wx in (12, 35):
        # Evergreen wreath ring (7x8)
        for dy in range(-3, 5):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if 4 <= d2 <= 13:
                    x, y = wx + dx, 48 + dy
                    if dy >= 3:
                        cv.p(x, y, C("foliage", 0))
                    elif dx + dy < 0:
                        cv.p(x, y, C("foliage", 4))
                    else:
                        cv.p(x, y, C("foliage", 2))
        # White chrysanthemums/lilies around the wreath
        for fx, fy in (
            (wx - 2, 46),
            (wx, 45),
            (wx + 2, 46),
            (wx - 3, 48),
            (wx + 2, 49),
            (wx - 1, 50),
        ):
            cv.p(fx, fy, C("white", 6))
            cv.p(fx + 1, fy, C("coolwhite", 4))
        # Navy & gold ribbon tails at bottom of wreath
        cv.p(wx, 51, C("cha", 6))
        cv.p(wx - 1, 52, C("navy", 3))
        cv.p(wx + 1, 52, C("navy", 2))
        cv.p(wx - 1, 53, C("cha", 6))
        cv.p(wx + 1, 53, C("cha", 5))

    # Front floral bouquet on central step (x=20..27, y=52..56)
    for x in range(20, 28):
        cv.p(x, 55, C("foliage", 1 if x > 24 else 3))
        cv.p(x, 54, C("foliage", 4 if x % 2 == 0 else 2))
    for fx, fy in ((21, 53), (23, 52), (25, 53), (22, 54), (26, 54), (24, 53)):
        cv.p(fx, fy, C("white", 6))
    cv.p(23, 55, C("cha", 6))
    cv.p(24, 55, C("cha", 7))

    # Twin small glowing sapphire vigil lanterns flanking front step
    for lx in (11, 35):
        cv.rect(lx, 54, lx + 2, 58, C("kuro", 0))
        cv.hline(lx, lx + 2, 54, C("steel", 4))
        cv.p(lx + 1, 55, C("white", 6))
        cv.p(lx + 1, 56, C("glass", 5))
        cv.hline(lx, lx + 2, 57, C("kuro", 3))

    return cv


# ==============================================================================
# 2. hg-f18-prop-potion-vending-duo (32x32, prop) — 마나·회복 포션 자판기 한 쌍
# ==============================================================================
def build_potion_vending_duo() -> Canvas:
    cv = Canvas(32, 32)
    draw_shadow_band(cv, 1, 27, 30, 30)

    # --- Left Machine: Sapphire Mana Potion Smart Vending (x=2..15, y=2..28) ---
    cv.rect(2, 2, 15, 28, C("navy", 0))
    # 3/4 Top canopy plane (y=3..5)
    cv.rect(3, 3, 14, 4, C("navy", 4))
    cv.hline(3, 13, 3, C("coolwhite", 4))
    cv.hline(3, 14, 5, C("navy", 5))
    # Backlit top header marquee (y=6..7) — glowing blue + potion drop icon (zero text)
    cv.rect(3, 6, 14, 7, C("blue", 2))
    cv.hline(4, 11, 6, C("glass", 5))
    cv.hline(5, 9, 7, C("blue", 4))
    cv.p(7, 6, C("white", 6))
    cv.p(13, 6, C("glass", 6))

    # Main front body (y=8..26)
    cv.rect(3, 8, 14, 26, C("navy", 2))
    cv.vline(3, 8, 26, C("navy", 4))
    cv.vline(14, 8, 26, C("navy", 1))

    # Illuminated Glass Display Window (x=4..10, y=9..20)
    cv.rect(4, 9, 10, 20, C("glass", 0))
    cv.vline(4, 9, 19, C("glass", 2))
    # 3 shelves of glowing blue mana potion vials
    for sy in (12, 16, 20):
        cv.hline(4, 10, sy, C("steel", 4))
        vy = sy - 2
        for vx in (5, 7, 9):
            cv.p(vx, vy - 1, C("white", 5))  # cork/cap
            cv.p(vx, vy, C("glass", 6) if vx != 9 else C("blue", 5))
            cv.p(vx, vy + 1, C("blue", 4) if vx != 5 else C("glass", 5))

    # Smart Touch & Tap Payment Column (x=11..13, y=9..20)
    cv.rect(11, 9, 13, 20, C("steel", 3))
    cv.vline(11, 9, 20, C("steel", 5))
    # Mini cyan touch screen
    cv.rect(12, 10, 13, 13, C("glass", 1))
    cv.p(12, 11, C("glass", 6))
    cv.p(13, 11, C("blue", 4))
    cv.p(12, 12, C("glass", 4))
    # Selection LEDs & Hunter-Card tap pad
    cv.p(12, 15, C("glass", 5))
    cv.p(13, 15, C("green", 4))
    cv.rect(12, 17, 13, 18, C("orange", 4))
    cv.p(12, 19, C("kuro", 0))

    # Lower Dispensing Chute (x=4..11, y=22..25)
    cv.hline(3, 14, 21, C("coolwhite", 4))
    cv.rect(4, 22, 11, 25, C("kuro", 0))
    cv.hline(5, 10, 22, C("steel", 4))
    cv.hline(5, 10, 23, C("kuro", 2))
    # Glowing mana bottle ready in chute
    cv.p(7, 24, C("glass", 6))
    cv.p(8, 24, C("blue", 4))
    # Base kickplate & feet
    cv.hline(3, 14, 27, C("kuro", 1))
    cv.rect(3, 28, 5, 29, C("kuro", 0))
    cv.rect(12, 28, 14, 29, C("kuro", 0))

    # --- Right Machine: Emerald Recovery Potion Smart Vending (x=16..29, y=2..28) ---
    cv.rect(16, 2, 29, 28, C("steel", 0))
    # 3/4 Top canopy plane (y=3..5, x=17..27 front + x=28..29 3/4 side return)
    cv.rect(17, 3, 27, 4, C("coolwhite", 4))
    cv.hline(17, 26, 3, C("white", 6))
    cv.hline(17, 27, 5, C("steel", 5))
    # Right 3/4 side depth return (x=28..29, y=4..27)
    cv.vline(28, 4, 27, C("steel", 2))
    cv.vline(29, 5, 27, C("kuro", 0))
    for vy in (10, 12, 14, 21, 23):
        cv.p(28, vy, C("kuro", 1))

    # Backlit top header marquee (y=6..7) — emerald potion aura (NOT a cross, zero text)
    cv.rect(17, 6, 27, 7, C("green", 1))
    cv.hline(18, 24, 6, C("green", 4))
    cv.hline(19, 23, 7, C("teal", 3))
    cv.p(21, 6, C("foliage", 6))
    cv.p(26, 6, C("green", 5))

    # Main front body (x=17..27, y=8..26)
    cv.rect(17, 8, 27, 26, C("steel", 4))
    cv.vline(17, 8, 26, C("coolwhite", 5))
    cv.vline(27, 8, 26, C("steel", 2))

    # Illuminated Glass Display Window (x=18..24, y=9..20)
    cv.rect(18, 9, 24, 20, C("ink", 0))
    cv.vline(18, 9, 19, C("teal", 1))
    # 3 shelves of glowing emerald & golden-stamina recovery flasks
    for sy_idx, sy in enumerate((12, 16, 20)):
        cv.hline(18, 24, sy, C("steel", 4))
        vy = sy - 2
        for vx in (19, 21, 23):
            cv.p(vx, vy - 1, C("cha", 6))  # brass stopper
            if sy_idx == 2 and vx == 23:
                # Special golden elixir vial on bottom right
                cv.p(vx, vy, C("orange", 5))
                cv.p(vx, vy + 1, C("orange", 3))
            else:
                cv.p(vx, vy, C("foliage", 6) if vx == 19 else C("green", 5))
                cv.p(vx, vy + 1, C("green", 3) if vx != 21 else C("foliage", 4))

    # Smart Control Strip (x=25..26, y=9..20)
    cv.rect(25, 9, 26, 20, C("kuro", 2))
    cv.rect(25, 10, 26, 13, C("teal", 0))
    cv.p(25, 11, C("green", 5))
    cv.p(26, 12, C("teal", 4))
    cv.p(25, 15, C("orange", 5))
    cv.p(26, 15, C("glass", 5))
    cv.rect(25, 17, 26, 18, C("blue", 4))

    # Lower Dispensing Chute (x=18..25, y=22..25)
    cv.hline(17, 27, 21, C("teal", 4))
    cv.rect(18, 22, 25, 25, C("kuro", 0))
    cv.hline(19, 24, 22, C("steel", 5))
    cv.hline(19, 24, 23, C("kuro", 2))
    cv.p(22, 24, C("green", 5))
    # Base kickplate & feet
    cv.hline(17, 28, 27, C("kuro", 1))
    cv.rect(17, 28, 19, 29, C("kuro", 0))
    cv.rect(26, 28, 28, 29, C("kuro", 0))

    return cv


# ==============================================================================
# 3. hg-f18-prop-drone-dock-pad (48x32, prop) — 정찰 드론 충전 패드
# ==============================================================================
def build_drone_dock_pad() -> Canvas:
    cv = Canvas(48, 32)
    draw_shadow_band(cv, 2, 26, 46, 30)

    # --- 3/4 Octagonal Illuminated Landing Pad (x=2..34, y=12..29) ---
    def pad_span(y: int) -> tuple[int, int]:
        if y < 12 or y > 26:
            return (0, -1)
        if y <= 16:
            cut = (16 - y) * 2
        elif y >= 22:
            cut = (y - 22) * 2
        else:
            cut = 0
        return (2 + cut, 34 - cut)

    # Pad 3px vertical steel skirt / bevel (shifted +2px down from deck)
    for sy in range(14, 29):
        src_y = min(26, sy - 2)
        lx, rx = pad_span(src_y)
        if lx <= rx:
            for x in range(lx, rx + 1):
                if sy == 28 or x in (lx, rx):
                    cv.p(x, sy, C("kuro", 0))
                elif x > 26:
                    cv.p(x, sy, C("kuro", 1))
                else:
                    # Hazard chevron accents along front lip
                    chev = ((x + sy) % 5 < 2) and (10 <= x <= 26) and sy in (26, 27)
                    cv.p(x, sy, C("orange", 4) if chev else C("kuro", 2))

    # Pad 3/4 top surface (y=12..26)
    for y in range(12, 27):
        lx, rx = pad_span(y)
        for x in range(lx, rx + 1):
            is_edge = x in (lx, lx + 1, rx - 1, rx) or y in (12, 26)
            if x == lx or x == rx or y == 12:
                cv.p(x, y, C("steel", 0) if y == 12 else C("kuro", 0))
            elif is_edge:
                # Metallic octagonal bevel with corner amber beacons
                corner = (y in (13, 25)) and (x in (lx + 2, rx - 2))
                cv.p(
                    x,
                    y,
                    C("orange", 5) if corner else C("steel", 5 if x < 20 else 3),
                )
            else:
                # Dark tarmac pad deck + glowing cyan octagonal induction ring
                dx = (x - 18.0) / 10.5
                dy = (y - 19.0) / 5.0
                r = math.hypot(dx, dy)
                if 0.78 <= r <= 1.02:
                    cv.p(x, y, C("glass", 6 if r < 0.9 else 4))
                elif 0.66 <= r < 0.78:
                    cv.p(x, y, C("blue", 2))
                else:
                    n = _hnoise(x, y, 31) % 3
                    cv.p(x, y, C("tarmac", 1 + (1 if n == 0 else 0)))

    # Geometric corner brackets inside ring (zero text!) + hover shadow + cyan thruster glow
    for bx, by in ((14, 17), (22, 17), (14, 21), (22, 21)):
        cv.p(bx, by, C("coolwhite", 4))
    # Hover shadow directly under drone fuselage on pad
    cv.rect(15, 18, 21, 20, C("asphalt", 0))
    cv.p(18, 19, C("glass", 5))
    cv.p(17, 19, C("blue", 4))
    cv.p(19, 19, C("blue", 4))

    # --- Power Conduit connecting Pad to Side Control Box (x=33..36, y=22..25) ---
    cv.rect(33, 23, 36, 25, C("kuro", 0))
    cv.hline(33, 36, 24, C("orange", 3))
    cv.hline(33, 36, 23, C("steel", 4))

    # --- Side Charging & Telemetry Control Box (x=35..45, y=7..27) ---
    # Whip telemetry antenna (x=43, y=1..7)
    cv.vline(43, 2, 7, C("steel", 4))
    cv.p(43, 1, C("glass", 6))
    cv.p(43, 2, C("blue", 4))

    cv.rect(35, 7, 45, 27, C("kuro", 0))
    # 3/4 Sloped Steel Top (y=8..10)
    cv.rect(36, 8, 43, 9, C("steel", 5))
    cv.hline(36, 42, 8, C("coolwhite", 5))
    cv.hline(36, 43, 10, C("steel", 4))
    # Right 3/4 return (x=44)
    cv.vline(44, 9, 26, C("kuro", 1))
    # Front armored face (x=36..43, y=11..26)
    cv.rect(36, 11, 43, 26, C("navy", 2))
    cv.vline(36, 11, 26, C("navy", 4))
    # Telemetry screen (x=37..42, y=12..16)
    cv.rect(37, 12, 42, 16, C("glass", 0))
    cv.hline(38, 41, 13, C("glass", 6))
    cv.hline(38, 40, 14, C("green", 4))
    cv.hline(38, 41, 15, C("blue", 4))
    # Charge indicator bars & emergency button (y=18..25)
    cv.hline(37, 42, 18, C("steel", 4))
    for cy_led, col in ((20, C("green", 4)), (21, C("green", 5)), (22, C("glass", 5))):
        cv.hline(37, 40, cy_led, col)
    cv.p(42, 20, C("orange", 5))
    cv.rect(37, 24, 42, 25, C("kuro", 2))

    # --- Hovering Quad-Rotor Mana Camera Drone (x=6..30, y=2..14) ---
    # 4 Diagonal Carbon-Steel Rotor Arms from center (18, 7)
    cv.line(10, 4, 16, 6, C("kuro", 2))
    cv.line(26, 4, 20, 6, C("kuro", 2))
    cv.line(9, 10, 15, 8, C("kuro", 1))
    cv.line(27, 10, 21, 8, C("kuro", 1))

    # Helper for 3/4 foreshortened ducted rotor shroud (7x4)
    def draw_rotor(cx: int, cy: int, front: bool) -> None:
        cv.hline(cx - 2, cx + 2, cy - 1, C("kuro", 0))
        cv.hline(cx - 3, cx + 3, cy, C("kuro", 3 if front else 2))
        cv.hline(cx - 3, cx + 3, cy + 1, C("kuro", 1))
        cv.hline(cx - 2, cx + 2, cy + 2, C("kuro", 0))
        # Spinning blade disc highlight + cyan mana tip blur
        cv.hline(cx - 2, cx + 2, cy, C("coolwhite", 5))
        cv.p(cx, cy, C("kuro", 4))
        cv.p(cx - 2, cy + 1, C("glass", 5))
        cv.p(cx + 2, cy + 1, C("steel", 4))

    draw_rotor(10, 3, front=False)
    draw_rotor(26, 3, front=False)
    draw_rotor(9, 10, front=True)
    draw_rotor(27, 10, front=True)
    # Navigation wingtip LEDs (port amber/red, starboard emerald)
    cv.p(6, 11, C("orange", 5))
    cv.p(30, 11, C("green", 5))

    # Central Armored Drone Fuselage (x=14..22, y=4..10)
    cv.rect(14, 5, 22, 9, C("kuro", 0))
    cv.hline(15, 21, 4, C("kuro", 0))
    cv.rect(15, 5, 21, 7, C("navy", 3))
    cv.hline(15, 20, 5, C("coolwhite", 5))
    cv.hline(15, 21, 8, C("navy", 2))
    # Top glowing sapphire mana battery core
    cv.rect(17, 6, 19, 7, C("blue", 4))
    cv.p(18, 6, C("white", 6))
    cv.p(17, 7, C("glass", 5))

    # Underslung Gimbal Mana-Camera Turret + Landing Skids (y=9..13)
    cv.vline(14, 9, 12, C("steel", 3))
    cv.vline(22, 9, 12, C("steel", 2))
    cv.rect(16, 9, 20, 12, C("kuro", 1))
    cv.rect(17, 10, 19, 11, C("glass", 5))
    cv.p(18, 10, C("white", 6))
    cv.p(20, 10, C("orange", 5))

    return cv


# ==============================================================================
# 4. hg-f18-prop-street-lamp-banner (16x48, prop) — 헌터협회 문장 가로등
# ==============================================================================
def build_street_lamp_banner() -> Canvas:
    cv = Canvas(16, 48)
    draw_shadow_band(cv, 2, 43, 13, 46)

    # --- Stepped Granite & Gunmetal Base Pedestal (x=3..12, y=36..45) ---
    # Granite lower plinth (x=3..12, y=41..45)
    cv.rect(3, 41, 12, 45, C("stone", 0))
    cv.hline(4, 11, 41, C("stone", 5))
    cv.hline(4, 9, 42, C("stone", 6))
    cv.hline(10, 11, 42, C("stone", 3))
    for y in range(43, 45):
        cv.hline(4, 9, y, C("stone", 3))
        cv.hline(10, 11, y, C("stone", 1))

    # Fluted gunmetal collar with cyan mana ring (x=5..10, y=36..41)
    cv.rect(5, 36, 10, 41, C("kuro", 0))
    for y in range(37, 41):
        cv.p(6, y, C("kuro", 5))
        cv.p(7, y, C("kuro", 3))
        cv.p(8, y, C("kuro", 2))
        cv.p(9, y, C("kuro", 1))
    cv.hline(6, 9, 38, C("glass", 5))
    cv.p(6, 38, C("white", 6))

    # --- Central Gunmetal Streetlamp Shaft (x=6..9, y=3..36) ---
    for y in range(4, 37):
        cv.p(6, y, C("kuro", 0))
        cv.p(7, y, C("kuro", 5))
        cv.p(8, y, C("kuro", 2))
        cv.p(9, y, C("kuro", 0))
    # Gold ornamental collar rings & finial spire (x=7..8, y=1..4)
    cv.hline(7, 8, 1, C("cha", 7))
    cv.hline(7, 8, 2, C("cha", 6))
    cv.hline(6, 9, 3, C("cha", 5))
    cv.hline(6, 9, 12, C("cha", 6))
    cv.hline(6, 9, 34, C("cha", 6))

    # --- Twin Curved Modern Gunmetal LED Lamp Arms (x=1..14, y=4..10) ---
    # Swept arm brackets
    cv.hline(2, 6, 4, C("kuro", 4))
    cv.hline(9, 13, 4, C("kuro", 3))
    cv.hline(1, 6, 5, C("kuro", 2))
    cv.hline(9, 14, 5, C("kuro", 2))
    cv.p(5, 6, C("kuro", 1))
    cv.p(10, 6, C("kuro", 1))

    # Left & Right Modern Hooded Twin-LED Luminaires
    for lx0, lx1 in ((1, 5), (10, 14)):
        cv.hline(lx0, lx1, 5, C("kuro", 0))
        cv.hline(lx0, lx1, 6, C("steel", 5 if lx0 == 1 else 4))
        cv.p(lx0, 6, C("kuro", 0))
        cv.p(lx1, 6, C("kuro", 0))
        # Brilliant LED emitter bar underneath
        cv.hline(lx0, lx1, 7, C("glass", 6))
        cv.hline(lx0 + 1, lx1 - 1, 7, C("white", 6))
        cv.hline(lx0 + 1, lx1 - 1, 8, C("glass", 5))
        cv.p((lx0 + lx1) // 2, 9, C("glass", 4))

    # --- Royal Navy-and-Gold Shield Banner (x=2..13, y=14..33) — ZERO TEXT ---
    # Horizontal brass crossbar with finial knobs
    cv.hline(2, 13, 14, C("cha", 6))
    cv.p(2, 14, C("cha", 7))
    cv.p(13, 14, C("cha", 5))
    cv.p(2, 15, C("cha", 4))
    cv.p(13, 15, C("cha", 4))

    # Banner cloth body (x=3..12, y=15..30) tapering to shield point (y=31..33)
    for y in range(15, 30):
        cv.p(3, y, C("navy", 0))
        cv.p(12, y, C("navy", 0))
        cv.p(4, y, C("cha", 6 if y < 26 else 5))  # Gold brocade left trim
        cv.p(11, y, C("cha", 5 if y < 24 else 4))  # Gold brocade right trim
        for x in range(5, 11):
            fold = 3 if (x + y) in (23, 24, 29) else (2 if x < 9 else 1)
            cv.p(x, y, C("navy", fold))

    # Pointed shield hem at bottom (y=30..32) + twin gold tassels
    cv.hline(4, 11, 30, C("navy", 0))
    cv.hline(5, 10, 30, C("cha", 6))
    cv.hline(5, 10, 31, C("navy", 0))
    cv.hline(6, 9, 31, C("cha", 6))
    cv.hline(6, 9, 32, C("navy", 0))
    cv.hline(7, 8, 32, C("cha", 7))
    # Side gold tassels hanging from corners
    cv.p(4, 31, C("cha", 6))
    cv.p(11, 31, C("cha", 5))

    # Pure Pictogram Hunter Shield & Sapphire Star Emblem (x=5..10, y=18..27)
    # Gold shield outline inside banner
    cv.hline(6, 9, 18, C("cha", 7))
    cv.vline(5, 19, 24, C("cha", 6))
    cv.vline(10, 19, 24, C("cha", 5))
    cv.p(6, 25, C("cha", 6))
    cv.p(9, 25, C("cha", 5))
    cv.hline(7, 8, 26, C("cha", 7))
    # Interior shield field + radiant sapphire 4-point star
    cv.rect(6, 19, 9, 24, C("navy", 1))
    cv.hline(6, 9, 21, C("glass", 5))
    cv.hline(6, 9, 22, C("blue", 4))
    cv.vline(7, 19, 24, C("glass", 6))
    cv.vline(8, 19, 24, C("blue", 5))
    cv.p(7, 21, C("white", 6))
    cv.p(8, 21, C("glass", 6))

    return cv


# ==============================================================================
# 5. hg-f18-prop-granite-planter-bench (48x32, prop) — 협회 광장 화강석 화단 벤치
# ==============================================================================
def build_granite_planter_bench() -> Canvas:
    cv = Canvas(48, 32)
    draw_shadow_band(cv, 2, 27, 45, 30)

    # --- Architectural Grey Granite Planter Trough & End Bollards (x=3..44, y=11..28) ---
    cv.rect(3, 11, 44, 28, C("concrete", 0))
    # 3/4 Top granite coping rim (y=12..15)
    cv.rect(4, 12, 43, 15, C("concrete", 5))
    cv.hline(4, 41, 12, C("concrete", 6))
    cv.vline(43, 12, 15, C("concrete", 3))
    for jx in (11, 20, 28, 36):
        cv.vline(jx, 12, 15, C("concrete", 3))

    # Dark garden soil trench inside coping (x=6..41, y=12..14)
    cv.rect(6, 12, 41, 14, C("soil", 0))
    for sx in range(7, 41, 2):
        cv.p(sx, 13, C("soil", 1))

    # --- Clustered Multi-Lobed Trimmed Plaza Shrubs (x=5..42, y=3..13) ---
    # Sculpted overlapping leaf tufts (NOT smooth lollipops)
    clusters = [
        (9, 9, 4, 4),
        (14, 8, 5, 4),
        (20, 7, 5, 5),
        (26, 7, 5, 5),
        (32, 8, 5, 4),
        (38, 9, 4, 4),
        (12, 10, 4, 3),
        (23, 10, 5, 3),
        (35, 10, 4, 3),
    ]
    for cx, cy, rx, ry in clusters:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if y > 13 or y < 2:
                    continue
                nx = (x - cx) / max(1.0, rx)
                ny = (y - cy) / max(1.0, ry)
                jitter = ((_hnoise(x, y, cx * 7 + cy) % 5) - 2) * 0.08
                d = nx * nx + ny * ny + jitter
                if d <= 1.02:
                    if d > 0.80 and ny > 0.15:
                        col = C("foliage", 0)
                    elif ny > 0.35 or nx > 0.45:
                        col = C("foliage", 1 if ny > 0.55 else 2)
                    elif nx < -0.2 and ny < -0.15:
                        col = C("foliage", 5)
                    elif ny < -0.35:
                        col = C("foliage", 6 if (x + y) % 3 == 0 else 5)
                    else:
                        col = C("foliage", 3 if (x * 3 + y) % 3 == 0 else 4)
                    cv.p(x, y, col)

    # Deep leaf separation pockets between shrub lobes + white/cyan plaza blooms
    for px, py in ((12, 8), (17, 7), (23, 8), (29, 7), (35, 8), (15, 11), (31, 11)):
        cv.p(px, py, C("foliage", 1))
        cv.p(px, py + 1, C("foliage", 0))
    for bx, by, bc in (
        (10, 7, C("white", 6)),
        (18, 6, C("glass", 6)),
        (24, 6, C("white", 6)),
        (30, 6, C("glass", 6)),
        (37, 7, C("white", 6)),
        (15, 10, C("coolwhite", 5)),
        (28, 10, C("coolwhite", 5)),
    ):
        cv.p(bx, by, bc)

    # --- Left & Right Rusticated Granite End Piers (x=3..9 & x=38..44, y=15..28) ---
    for px0, px1 in ((3, 9), (38, 44)):
        cv.rect(px0, 15, px1, 28, C("concrete", 0))
        for y in range(16, 28):
            for x in range(px0 + 1, px1):
                if y in (20, 25):
                    cv.p(x, y, C("concrete", 2))
                elif x == px0 + 1:
                    cv.p(x, y, C("concrete", 5))
                elif x == px1 - 1:
                    cv.p(x, y, C("concrete", 2))
                else:
                    cv.p(x, y, C("concrete", 4 if y < 24 else 3))
        # Subtle recessed cyan architectural plaza LED accent at base
        cv.hline(px0 + 2, px1 - 2, 26, C("glass", 5))

    # Right-most 3/4 side return shadow on planter (x=43..44)
    cv.vline(43, 13, 27, C("concrete", 1))
    cv.vline(44, 14, 28, C("concrete", 0))

    # --- Central Granite Back Wall + Integrated Cedar Slat Bench (x=9..38, y=15..28) ---
    # Granite backrest coping (y=15..16)
    cv.hline(9, 38, 15, C("concrete", 6))
    cv.hline(9, 38, 16, C("concrete", 3))

    # Recessed dark shadow under bench (y=25..28) + steel cantilever brackets
    cv.rect(10, 25, 37, 28, C("kuro", 0))
    cv.hline(10, 37, 27, C("concrete", 1))
    for sx in (13, 23, 33):
        cv.rect(sx, 25, sx + 1, 28, C("steel", 3))
        cv.vline(sx, 25, 28, C("steel", 5))

    # Warm Cedar Backrest Slat (x=10..37, y=17..19)
    cv.hline(10, 37, 17, C("earth", 4))
    cv.hline(10, 37, 18, C("earth", 2))
    cv.hline(10, 37, 19, C("wood", 1))

    # 3/4 Deep Horizontal Cedar Slat Seat (x=9..38, y=20..25)
    cv.rect(9, 20, 38, 25, C("wood", 0))
    # Slat 1 (rear, y=20)
    cv.hline(10, 37, 20, C("earth", 4))
    # Slat gap (y=21)
    cv.hline(10, 37, 21, C("wood", 1))
    # Slat 2 (mid sunlit, y=22)
    cv.hline(10, 37, 22, C("earth", 5))
    # Slat 3 (front lip, y=23..24)
    cv.hline(10, 37, 23, C("cedar", 5))
    cv.hline(10, 37, 24, C("earth", 1))
    # Brass bolt accents along bench slats
    for bx in (13, 23, 34):
        cv.p(bx, 17, C("cha", 6))
        cv.p(bx, 20, C("cha", 6))
        cv.p(bx, 23, C("cha", 7))

    return cv


# ==============================================================================
# 6. hg-f18-prop-weapon-field-rack (48x32, prop) — 레이드 현장 무구 거치대
# ==============================================================================
def build_weapon_field_rack() -> Canvas:
    cv = Canvas(48, 32)
    draw_shadow_band(cv, 2, 27, 45, 30)

    # --- Heavy Steel Skid Base Deck (x=3..44, y=22..28) ---
    cv.rect(3, 22, 44, 28, C("kuro", 0))
    # 3/4 Diamond-plate steel top deck (y=23..25)
    for y in range(23, 26):
        for x in range(4, 43):
            chk = (x + y) % 3 == 0
            cv.p(x, y, C("steel", 4 if chk else 3))
    cv.hline(4, 41, 23, C("steel", 5))
    # Front steel skirt (y=26..27) with amber corner bumpers
    cv.hline(4, 42, 26, C("kuro", 2))
    cv.hline(4, 42, 27, C("kuro", 1))
    cv.rect(4, 26, 6, 27, C("orange", 4))
    cv.rect(40, 26, 42, 27, C("orange", 4))
    cv.vline(43, 23, 27, C("kuro", 1))

    # --- Gunmetal A-Frame Uprights & Notched Crossbars (x=5..42, y=7..25) ---
    for ux0 in (5, 39):
        cv.rect(ux0, 7, ux0 + 3, 25, C("kuro", 0))
        cv.vline(ux0 + 1, 8, 24, C("steel", 4))
        cv.vline(ux0 + 2, 8, 24, C("kuro", 2))
        cv.hline(ux0 + 1, ux0 + 2, 8, C("coolwhite", 5))
    # Upper notched weapon bar (y=9..11) + lower padded brace (y=18..19)
    cv.rect(8, 9, 39, 11, C("kuro", 0))
    cv.hline(8, 39, 10, C("steel", 3))
    cv.rect(8, 18, 39, 19, C("navy", 0))
    cv.hline(8, 39, 18, C("navy", 3))

    # --- Weapon 1 (x=9..15, y=2..24): Rune Greatsword (대검) ---
    # Pommel & navy-wrapped grip (y=2..7)
    cv.rect(11, 2, 13, 3, C("cha", 7))
    cv.vline(12, 4, 7, C("navy", 3))
    cv.p(12, 5, C("cha", 6))
    # Winged gold crossguard (x=9..15, y=7..8)
    cv.hline(9, 15, 8, C("cha", 6))
    cv.hline(10, 14, 7, C("cha", 7))
    cv.p(12, 8, C("glass", 6))
    # Broad double-edged titanium blade with glowing sapphire rune fuller (y=9..24)
    cv.rect(10, 9, 14, 22, C("steel", 0))
    for y in range(9, 23):
        cv.p(11, y, C("coolwhite", 5))
        cv.p(12, y, C("glass", 6 if y % 3 == 1 else 4))
        cv.p(13, y, C("steel", 4))
    cv.hline(11, 13, 23, C("coolwhite", 4))
    cv.p(12, 24, C("steel", 5))

    # --- Weapon 2 (x=17..22, y=1..24): Twin Raid Spears / Crimson-Tassel Halberd ---
    # Spear A (x=17..19, y=1..24)
    cv.p(18, 1, C("white", 6))
    cv.hline(17, 19, 2, C("coolwhite", 5))
    cv.hline(17, 19, 3, C("steel", 5))
    cv.p(18, 3, C("glass", 6))
    cv.hline(17, 19, 4, C("steel", 4))
    cv.p(18, 5, C("cha", 6))
    # Crimson raid tassel
    cv.p(16, 6, C("red", 4))
    cv.p(17, 6, C("red", 5))
    cv.p(16, 7, C("red", 3))
    cv.vline(18, 6, 24, C("kuro", 4))
    cv.vline(19, 9, 24, C("kuro", 1))

    # Spear B / Rune Pike (x=21..22, y=3..24)
    cv.p(21, 3, C("glass", 6))
    cv.hline(20, 22, 4, C("coolwhite", 5))
    cv.hline(20, 22, 5, C("blue", 4))
    cv.p(21, 6, C("cha", 6))
    cv.vline(21, 7, 24, C("steel", 4))
    cv.vline(22, 8, 24, C("kuro", 1))

    # --- Weapon 3 (x=25..32, y=2..12): Heavy Rune Battle-Axe behind Shield ---
    cv.vline(28, 3, 13, C("wood", 4))
    cv.vline(29, 3, 13, C("wood", 2))
    cv.p(28, 2, C("cha", 6))
    # Crescent double-bit rune axe head (x=24..32, y=4..9)
    for y in range(4, 10):
        cv.hline(25, 31, y, C("steel", 4))
    cv.vline(24, 5, 8, C("coolwhite", 5))
    cv.vline(32, 5, 8, C("glass", 5))
    cv.p(28, 6, C("cha", 7))
    cv.p(25, 6, C("glass", 6))

    # --- Weapon 4 (x=22..32, y=12..25): Hunter Association Tower Kite Shield ---
    for y in range(12, 26):
        cut = max(0, (y - 21))
        lx, rx = 22 + cut, 32 - cut
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (12, 25):
                cv.p(x, y, C("steel", 0))
            elif x == lx + 1 or y == 13:
                cv.p(x, y, C("coolwhite", 5))
            elif x == rx - 1:
                cv.p(x, y, C("steel", 3))
            else:
                cv.p(x, y, C("navy", 3 if x < 27 else 2))
    # Gold diamond shield boss + glowing sapphire core
    cv.hline(26, 28, 17, C("cha", 7))
    cv.hline(25, 29, 18, C("cha", 6))
    cv.hline(26, 28, 19, C("cha", 5))
    cv.p(27, 18, C("glass", 6))

    # --- Weapon 5 (x=33..39, y=13..25): Pair of Armored Mana Power Gauntlets ---
    # Side shelf plate (x=33..39, y=20..21)
    cv.hline(33, 39, 20, C("steel", 4))
    cv.hline(33, 39, 21, C("kuro", 1))
    # Left & Right Upright Armored Gauntlets (x=33..35 and x=36..38, y=13..19)
    for gx in (33, 36):
        cv.rect(gx, 13, gx + 2, 19, C("kuro", 0))
        cv.hline(gx, gx + 1, 13, C("coolwhite", 5))  # Knuckle plate
        cv.rect(gx, 14, gx + 1, 16, C("steel", 5))
        cv.p(gx + 1, 15, C("teal", 5))  # Glowing mana knuckle node
        cv.rect(gx, 17, gx + 1, 19, C("navy", 3))  # Armored cuff
        cv.p(gx, 18, C("cha", 6))
    # Compact maintenance whetstone case under shelf (x=34..38, y=22..25)
    cv.rect(34, 22, 38, 25, C("cha", 2))
    cv.hline(34, 38, 22, C("cha", 5))
    cv.p(36, 23, C("coolwhite", 5))

    return cv


# ==============================================================================
# 7. hg-f18-prop-mana-core-crates (48x32, prop) — 특수 봉인 마정석 수송 상자
# ==============================================================================
def build_mana_core_crates() -> Canvas:
    cv = Canvas(48, 32)
    draw_shadow_band(cv, 2, 27, 45, 30)

    # --- Heavy-Duty Metallic Containment Pallet Base (x=3..44, y=25..29) ---
    cv.rect(3, 25, 44, 28, C("kuro", 0))
    cv.hline(4, 43, 25, C("steel", 4))
    cv.hline(4, 43, 26, C("kuro", 2))
    cv.hline(4, 43, 27, C("kuro", 1))
    # Forklift pockets
    for fx in (8, 18, 29, 38):
        cv.rect(fx, 26, fx + 3, 27, C("kuro", 0))

    # --- Rear Stacked Sealed Containment Case (x=6..24, y=3..12) ---
    cv.rect(6, 3, 24, 12, C("navy", 0))
    # 3/4 ribbed lid (y=4..6)
    cv.rect(7, 4, 23, 6, C("navy", 4))
    cv.hline(7, 22, 4, C("coolwhite", 4))
    for rx in (10, 14, 18):
        cv.vline(rx, 4, 6, C("navy", 2))
    # Front body (y=7..11) + orange strap + silver latches
    cv.rect(7, 7, 23, 11, C("navy", 2))
    cv.rect(7, 4, 8, 5, C("steel", 5))
    cv.rect(22, 4, 23, 5, C("steel", 4))
    cv.vline(15, 3, 11, C("orange", 4))
    cv.p(15, 4, C("orange", 5))
    cv.rect(10, 7, 11, 9, C("coolwhite", 5))
    cv.rect(19, 7, 20, 9, C("coolwhite", 5))
    cv.p(13, 8, C("glass", 5))

    # --- Front-Left Open Titanium Case with Glowing Blue Mana Crystals (x=3..25, y=8..26) ---
    # Open upright lid at rear (x=4..24, y=7..13) with charcoal waffle foam
    cv.rect(4, 7, 24, 13, C("steel", 0))
    cv.hline(5, 23, 8, C("steel", 5))
    cv.rect(5, 9, 23, 12, C("kuro", 2))
    for wy in range(9, 13):
        for wx in range(6, 23):
            if (wx + wy) % 2 == 0:
                cv.p(wx, wy, C("kuro", 3))
    # Silver hydraulic lid struts on sides
    cv.line(5, 10, 5, 15, C("coolwhite", 5))
    cv.line(23, 10, 23, 15, C("steel", 4))

    # Lower 3/4 Open Titanium Case (x=3..25, y=13..26)
    cv.rect(3, 13, 25, 26, C("navy", 0))
    # Titanium top bezel around foam bed (y=13..20)
    cv.frame(4, 13, 24, 20, C("steel", 5))
    cv.hline(4, 23, 13, C("coolwhite", 5))
    # Dark padded shock-foam interior (x=5..23, y=14..19)
    cv.rect(5, 14, 23, 19, C("kuro", 0))
    for fx in range(6, 23, 2):
        cv.p(fx, 14, C("kuro", 2))
        cv.p(fx, 19, C("kuro", 1))

    # 4 Faceted Glowing Sapphire Mana Crystals nestled in foam!
    blue_crystals = [(7, 15), (12, 14), (16, 15), (20, 14)]
    for cx, cy in blue_crystals:
        cv.rect(cx, cy + 1, cx + 2, cy + 4, C("blue", 3))
        cv.vline(cx, cy + 1, cy + 3, C("glass", 5))
        cv.vline(cx + 1, cy, cy + 3, C("glass", 6))
        cv.p(cx + 1, cy, C("white", 6))
        cv.vline(cx + 2, cy + 2, cy + 4, C("blue", 2))

    # Front armored titanium/navy face (x=4..24, y=21..25)
    cv.rect(4, 21, 24, 25, C("navy", 2))
    cv.hline(4, 24, 21, C("steel", 4))
    cv.rect(4, 24, 5, 25, C("steel", 4))
    cv.rect(23, 24, 24, 25, C("steel", 3))
    # Twin heavy clasps + central mana seal gauge
    for lx in (8, 19):
        cv.rect(lx, 21, lx + 1, 23, C("coolwhite", 5))
        cv.p(lx, 22, C("kuro", 0))
    cv.rect(13, 22, 15, 24, C("kuro", 0))
    cv.p(14, 23, C("glass", 6))
    cv.p(13, 23, C("green", 4))

    # --- Right Open Reinforced Titanium Crate with Crimson Mana Crystals (x=26..44, y=6..26) ---
    # Open angled lid (x=27..43, y=5..11)
    cv.rect(27, 5, 43, 11, C("steel", 0))
    cv.hline(28, 42, 6, C("coolwhite", 5))
    cv.rect(28, 7, 42, 10, C("kuro", 2))
    for wy in range(7, 11):
        for wx in range(29, 42, 2):
            cv.p(wx + (wy % 2), wy, C("kuro", 3))
    cv.rect(27, 5, 28, 6, C("orange", 4))
    cv.rect(42, 5, 43, 6, C("orange", 4))

    # Lower 3/4 Reinforced Titanium Case (x=26..44, y=11..26)
    cv.rect(26, 11, 44, 26, C("steel", 0))
    cv.frame(27, 11, 42, 19, C("steel", 5))
    cv.vline(43, 12, 25, C("steel", 2))  # 3/4 right depth return
    # Foam bed (x=28..41, y=12..18) with gold containment clamps
    cv.rect(28, 12, 41, 18, C("kuro", 0))
    cv.hline(29, 40, 15, C("cha", 5))

    # 3 Jagged Glowing Crimson S-Rank Mana Crystals!
    crimson_crystals = [(29, 12), (34, 11), (38, 12)]
    for cx, cy in crimson_crystals:
        cv.rect(cx, cy + 2, cx + 2, cy + 5, C("red", 2))
        cv.vline(cx, cy + 1, cy + 4, C("red", 4))
        cv.vline(cx + 1, cy, cy + 4, C("red", 5))
        cv.p(cx + 1, cy, C("white", 6))
        cv.p(cx + 1, cy + 1, C("pink", 5))
        cv.vline(cx + 2, cy + 2, cy + 5, C("maple", 3))

    # Front brushed titanium panel (x=27..42, y=20..25)
    cv.rect(27, 20, 42, 25, C("steel", 3))
    cv.hline(27, 42, 20, C("coolwhite", 5))
    cv.vline(27, 20, 25, C("steel", 5))
    # Heavy latches + orange bio-mana containment strap on right side
    cv.rect(30, 20, 31, 22, C("coolwhite", 5))
    cv.rect(38, 20, 39, 22, C("coolwhite", 5))
    cv.vline(35, 20, 25, C("orange", 4))
    cv.p(35, 21, C("orange", 5))
    cv.p(33, 23, C("red", 4))

    return cv


# ==============================================================================
# 8. hg-f18-prop-field-stretcher-station (48x32, prop) — 현장 응급 들것·회복 키트
#    STRICT RULE: Emerald green cross (`green[4]`) ONLY for medical, ZERO red, ZERO text!
# ==============================================================================
def build_field_stretcher_station() -> Canvas:
    cv = Canvas(48, 32)
    draw_shadow_band(cv, 2, 26, 46, 30)

    # --- 1. Tall IV Mana & Recovery Drip Stand (Left, x=3..11, y=1..27) ---
    # 5-star caster base (x=3..10, y=24..27)
    cv.hline(3, 10, 25, C("steel", 4))
    cv.hline(5, 8, 24, C("steel", 5))
    for wx in (3, 6, 10):
        cv.p(wx, 26, C("kuro", 0))
        cv.p(wx, 27, C("kuro", 1))
    # Chrome vertical IV pole (x=6..7, y=2..25)
    cv.vline(6, 2, 25, C("coolwhite", 5))
    cv.vline(7, 2, 25, C("steel", 3))
    # Twin curved top hooks (x=3..10, y=1..3)
    cv.hline(4, 9, 1, C("steel", 5))
    cv.p(3, 2, C("steel", 4))
    cv.p(10, 2, C("steel", 4))
    cv.p(6, 11, C("cha", 6))  # Height adjustment collar

    # Left IV Pouch: Glowing Sapphire Mana Drip (x=3..5, y=3..9)
    cv.rect(3, 3, 5, 9, C("blue", 1))
    cv.rect(3, 4, 5, 8, C("blue", 4))
    cv.vline(4, 4, 7, C("glass", 6))
    cv.p(4, 3, C("white", 6))
    # Right IV Pouch: Glowing Emerald Recovery Drip (x=8..10, y=3..9)
    cv.rect(8, 3, 10, 9, C("green", 1))
    cv.rect(8, 4, 10, 8, C("green", 4))
    cv.vline(9, 4, 7, C("green", 5))
    cv.p(9, 3, C("white", 6))
    # Delicate IV line leading down toward stretcher
    cv.line(4, 9, 10, 14, C("glass", 4))
    cv.line(9, 9, 12, 13, C("teal", 4))

    # --- 2. Rear-Right Mana Oxygen Cylinder Rack (x=25..33, y=5..13) ---
    cv.rect(26, 6, 29, 13, C("teal", 1))
    cv.vline(27, 6, 12, C("teal", 4))
    cv.vline(28, 6, 12, C("teal", 3))
    cv.hline(27, 28, 5, C("steel", 5))
    cv.p(28, 4, C("cha", 6))
    # Second silver stabilizer bottle beside it
    cv.rect(30, 7, 32, 13, C("steel", 2))
    cv.vline(31, 7, 12, C("coolwhite", 5))
    cv.p(31, 6, C("green", 4))

    # --- 3. Tactical Folding Stretcher (x=9..36, y=11..28) ---
    # Scissor-folding aluminum X-legs under stretcher (y=20..28)
    for lx in (13, 28):
        cv.line(lx, 20, lx + 4, 27, C("steel", 4))
        cv.line(lx + 4, 20, lx, 27, C("steel", 5))
        cv.p(lx + 2, 23, C("kuro", 0))
        cv.rect(lx - 1, 27, lx + 1, 28, C("kuro", 0))
        cv.rect(lx + 3, 27, lx + 5, 28, C("kuro", 0))

    # Left & Right protruding carrying handles (teal/gunmetal — zero red!)
    for hx0, hx1 in ((9, 11), (34, 36)):
        cv.hline(hx0, hx1, 14, C("teal", 4))
        cv.hline(hx0, hx1, 15, C("kuro", 1))
        cv.hline(hx0, hx1, 19, C("teal", 3))
        cv.hline(hx0, hx1, 20, C("kuro", 0))

    # 3/4 Stretched Tactical Bed Frame & Antimicrobial Pad (x=11..34, y=12..21)
    cv.rect(11, 12, 34, 21, C("steel", 0))
    cv.hline(12, 33, 12, C("steel", 5))
    cv.hline(12, 33, 20, C("steel", 5))
    cv.hline(12, 33, 21, C("kuro", 2))
    # Segmented padded white/slate-teal canvas bed (y=13..19)
    for y in range(13, 20):
        for x in range(12, 34):
            seg = (x in (19, 26))
            if seg:
                cv.p(x, y, C("coolwhite", 2))
            elif y <= 14:
                cv.p(x, y, C("white", 6))
            elif y >= 18:
                cv.p(x, y, C("coolwhite", 3))
            else:
                cv.p(x, y, C("coolwhite", 5))
    # Raised angled head pillow on left (x=12..18, y=11..16)
    cv.rect(12, 11, 18, 16, C("coolwhite", 0))
    cv.rect(13, 12, 17, 15, C("white", 6))
    cv.hline(13, 17, 15, C("coolwhite", 4))
    # Two navy quick-release patient straps with silver buckles (x=21, 29)
    for sx in (21, 29):
        cv.vline(sx, 13, 20, C("navy", 2))
        cv.p(sx, 16, C("coolwhite", 5))

    # --- 4. Armored Med-Case with Crisp Emerald Green Cross (`green[4]`) (x=33..45, y=14..28) ---
    # Carry handle on top (x=37..41, y=13..14)
    cv.hline(37, 41, 13, C("kuro", 1))
    cv.p(37, 14, C("kuro", 2))
    cv.p(41, 14, C("kuro", 2))

    # 3/4 White & Dark-Teal Hard-Shell Med-Case (x=33..45, y=15..28)
    cv.rect(33, 15, 45, 28, C("teal", 0))
    # 3/4 Top plane (y=16..18)
    cv.rect(34, 16, 43, 18, C("coolwhite", 5))
    cv.hline(34, 42, 16, C("white", 6))
    # Right 3/4 side return (x=44)
    cv.vline(44, 16, 27, C("coolwhite", 2))
    # Teal lid seam + twin silver latches (y=19)
    cv.hline(34, 43, 19, C("teal", 2))
    cv.p(36, 19, C("white", 6))
    cv.p(41, 19, C("white", 6))

    # Crisp White Front Panel (x=34..43, y=20..27)
    cv.rect(34, 20, 43, 27, C("white", 6))
    cv.vline(34, 20, 27, C("coolwhite", 4))
    cv.hline(34, 43, 27, C("coolwhite", 3))

    # SYMMETRICAL EMERALD GREEN CROSS strictly in `green[4]` (`#68bc74`), ZERO letters!
    emerald = C("green", 4)
    cv.hline(36, 40, 23, emerald)
    cv.hline(36, 40, 24, emerald)
    cv.vline(38, 21, 26, emerald)
    cv.vline(39, 21, 26, emerald)
    # Trim excess so it's a crisp 6x6 thick or 5x5 symmetrical cross:
    # Let's make an exact 5x5 1px/3px crisp cross centered at (38, 23):
    cv.rect(35, 20, 42, 26, C("white", 6))
    cv.hline(36, 40, 23, emerald)
    cv.vline(38, 21, 25, emerald)
    # Make arms 1px thick or 3-wide center? Let's check: on a 10px wide white face (x=34..43),
    # a 5x5 cross centered at (38, 23): horizontal x=36..40 y=23, vertical x=38 y=21..25,
    # plus 3x3 center or 2px arms? A 6x6 cross (2px arms: x=36..41, y=23..24 & x=38..39, y=21..26)
    # reads twice as bold at 1x! Let's check symmetry on x=34..43 (10px wide: 34,35,[36,37,38,39,40,41],42,43 -> exact 2px margin left & right!)
    # and y=20..27 (8px tall: 20,[21,22,23,24,25,26],27 -> exact 1px margin top & bottom!).
    cv.rect(36, 23, 41, 24, emerald)
    cv.rect(38, 21, 39, 26, emerald)

    return cv


# ==============================================================================
# 9. hg-f18-prop-portable-comm-console (32x32, prop) — 휴대용 게이트 통신 콘솔
# ==============================================================================
def build_portable_comm_console() -> Canvas:
    cv = Canvas(32, 32)
    draw_shadow_band(cv, 3, 27, 28, 30)

    # --- Heavy-Duty Folding Tripod Stand (y=20..29) ---
    # Left & Right splayed gunmetal legs + rubber feet
    cv.line(13, 20, 5, 28, C("kuro", 1))
    cv.line(14, 20, 6, 28, C("steel", 4))
    cv.line(18, 20, 26, 28, C("kuro", 1))
    cv.line(17, 20, 25, 28, C("steel", 3))
    # Central telescoping mast & front leg (x=14..17, y=20..29)
    cv.rect(14, 20, 17, 28, C("kuro", 0))
    cv.vline(15, 20, 28, C("steel", 5))
    cv.vline(16, 20, 28, C("kuro", 2))
    cv.hline(14, 17, 22, C("orange", 4))  # Quick-lock collar
    # Horizontal spreader brace
    cv.hline(9, 22, 25, C("kuro", 2))
    # Tripod rubber feet
    for fx in (4, 14, 25):
        cv.rect(fx, 28, fx + 2, 29, C("kuro", 0))
        cv.p(fx + 1, 28, C("steel", 3))

    # --- Side Telescoping Mana-Link Antenna Mast (x=26..29, y=1..14) ---
    cv.vline(27, 2, 14, C("steel", 5))
    cv.vline(28, 6, 14, C("kuro", 2))
    cv.p(27, 1, C("white", 6))
    cv.p(27, 2, C("glass", 6))
    cv.hline(25, 29, 5, C("steel", 4))
    cv.p(25, 5, C("glass", 5))
    cv.p(29, 5, C("glass", 5))

    # --- Open Rugged Pelican-Style Command Case (x=3..26, y=3..20) ---
    # Upright Hinged Armored Lid (x=4..25, y=3..13)
    cv.rect(4, 3, 25, 13, C("kuro", 0))
    cv.hline(5, 24, 3, C("steel", 4))
    # Molded corner bumpers
    for bx in (4, 24):
        cv.rect(bx, 3, bx + 1, 4, C("steel", 5))
    cv.rect(5, 4, 24, 12, C("navy", 1))
    cv.vline(15, 4, 12, C("kuro", 2))

    # Dual Glowing Radar & Telemetry Screens (zero text!)
    # Screen 1 (Left: x=6..13, y=5..11) — Circular Gate Radar Sweep
    cv.rect(6, 5, 13, 11, C("glass", 0))
    # Radar circle & crosshairs
    for rx, ry in (
        (8, 6),
        (9, 6),
        (10, 6),
        (7, 7),
        (11, 7),
        (7, 8),
        (11, 8),
        (7, 9),
        (11, 9),
        (8, 10),
        (9, 10),
        (10, 10),
    ):
        cv.p(rx, ry, C("teal", 3))
    cv.p(9, 8, C("white", 6))  # Radar origin
    cv.p(10, 7, C("glass", 6))  # Sweep line
    cv.p(11, 6, C("glass", 5))
    cv.p(8, 7, C("orange", 5))  # Gate anomaly blip!

    # Screen 2 (Right: x=16..23, y=5..11) — Mana Spectrum & Signal Bars
    cv.rect(16, 5, 23, 11, C("ink", 0))
    cv.hline(17, 22, 6, C("glass", 6))
    cv.hline(17, 20, 7, C("blue", 4))
    cv.hline(17, 21, 8, C("green", 4))
    cv.hline(17, 19, 9, C("orange", 4))
    # Bottom spectrum ticks
    for sx, scol in (
        (17, C("glass", 5)),
        (19, C("blue", 5)),
        (21, C("green", 5)),
        (22, C("orange", 5)),
    ):
        cv.p(sx, 10, scol)

    # 3/4 Horizontal Lower Control & Keyboard Deck (x=3..26, y=13..20)
    cv.rect(3, 13, 26, 20, C("kuro", 0))
    # Top 3/4 control surface (y=14..17)
    cv.rect(4, 14, 25, 17, C("kuro", 3))
    cv.vline(4, 14, 17, C("steel", 5))
    cv.vline(25, 14, 19, C("kuro", 1))
    # Backlit mini tactical keyboard matrix (x=6..16, y=14..16)
    cv.rect(6, 14, 16, 16, C("kuro", 1))
    for ky in (14, 16):
        for kx in range(7, 16, 2):
            cv.p(kx, ky, C("glass", 5))
    for kx in range(6, 16, 2):
        cv.p(kx, 15, C("coolwhite", 4))
    # Right mixer sliders, red/amber emergency switch & silver trackball (x=18..23, y=14..16)
    cv.p(18, 14, C("orange", 5))
    cv.p(18, 15, C("red", 4))
    cv.rect(20, 14, 21, 15, C("coolwhite", 5))
    cv.p(23, 14, C("green", 4))
    cv.p(23, 16, C("glass", 5))

    # Front armored bumper face with twin silver latches & carry handle (y=18..19)
    cv.hline(4, 24, 18, C("navy", 3))
    cv.hline(4, 24, 19, C("navy", 1))
    cv.rect(7, 18, 8, 19, C("coolwhite", 5))
    cv.rect(21, 18, 22, 19, C("coolwhite", 5))
    cv.hline(12, 17, 19, C("kuro", 2))
    cv.hline(13, 16, 20, C("steel", 4))

    return cv


# ==============================================================================
# 10. hg-f18-prop-warning-holo-sign (32x48, prop) — 홀로그램 위험 경보 표지탑
#     Floating cyan/orange warning-triangle & portal hologram icon (ZERO text!)
# ==============================================================================
def build_warning_holo_sign() -> Canvas:
    cv = Canvas(32, 48)
    draw_shadow_band(cv, 3, 42, 28, 46)

    # --- Heavy Armored Base Projector Pylon (x=4..27, y=28..45) ---
    # Wide weighted stabilizer base with diagonal hazard stripes (x=4..27, y=38..45)
    cv.rect(4, 38, 27, 44, C("kuro", 0))
    cv.hline(5, 26, 38, C("steel", 5))
    cv.hline(5, 24, 39, C("steel", 4))
    # Hazard chevron band (y=40..42)
    for y in range(40, 43):
        for x in range(5, 27):
            if x >= 24:
                cv.p(x, y, C("kuro", 1))
            else:
                stripe = ((x + y) % 4) < 2
                cv.p(x, y, C("orange", 4 if y == 40 else 3) if stripe else C("kuro", 1))
    cv.hline(5, 26, 43, C("kuro", 2))
    # Corner anchor pads
    cv.rect(4, 43, 7, 45, C("kuro", 0))
    cv.p(5, 43, C("steel", 4))
    cv.rect(24, 43, 27, 45, C("kuro", 0))
    cv.p(25, 43, C("steel", 3))

    # Projector Housing Body (x=7..24, y=29..38)
    cv.rect(7, 29, 24, 38, C("kuro", 0))
    for y in range(31, 38):
        for x in range(8, 24):
            if x == 8:
                cv.p(x, y, C("steel", 5))
            elif x >= 22:
                cv.p(x, y, C("kuro", 1))
            elif x in (9, 21) and y % 2 == 0:
                cv.p(x, y, C("kuro", 1))  # Cooling vents
            else:
                cv.p(x, y, C("navy", 2 if x < 18 else 1))
    # Front glowing cyan mana-core window (x=13..18, y=33..36)
    cv.rect(13, 33, 18, 36, C("kuro", 0))
    cv.rect(14, 34, 17, 35, C("glass", 5))
    cv.p(15, 34, C("white", 6))

    # 3/4 Top Emitter Dish & Twin Amber Strobe Beacons (x=7..24, y=27..31)
    cv.rect(9, 28, 22, 31, C("steel", 4))
    cv.hline(10, 21, 28, C("coolwhite", 5))
    # Brilliant cyan emitter lens in 3/4 oval
    cv.rect(11, 29, 20, 30, C("blue", 4))
    cv.hline(12, 19, 29, C("glass", 6))
    cv.hline(14, 17, 29, C("white", 6))
    cv.hline(13, 18, 30, C("glass", 5))
    # Twin side amber strobe beacons
    for bx in (7, 23):
        cv.rect(bx, 27, bx + 1, 29, C("orange", 2))
        cv.p(bx, 27, C("orange", 5))
        cv.p(bx + 1, 28, C("orange", 4))

    # --- Upward Projection Beam Rays (y=23..28, crisp binary pixels) ---
    for ry, lx, rx in ((28, 12, 19), (26, 10, 21), (24, 8, 23)):
        cv.p(lx, ry, C("blue", 3))
        cv.p(rx, ry, C("blue", 3))
        cv.p(15, ry, C("glass", 4))
        cv.p(16, ry, C("blue", 4))
    cv.p(11, 27, C("glass", 4))
    cv.p(20, 27, C("glass", 4))
    cv.p(9, 25, C("glass", 4))
    cv.p(22, 25, C("glass", 4))

    # --- Floating Cyan Portal Vortex + Orange Warning-Triangle Hologram (x=4..27, y=2..23) ---
    # 1. Outer Swirling Cyan/Sapphire Dimensional Gate Portal Ring (cx=15.5, cy=13)
    for y in range(2, 24):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 13.0) / 10.2
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Spiral swirl modulation for gate portal energy
            swirl = math.sin(ang * 3.0 + r * 4.5)
            if 0.80 <= r <= 1.03:
                if swirl > -0.45:
                    if y % 2 == 0 and swirl > 0.25:
                        cv.p(x, y, C("glass", 6))
                    elif swirl > 0.0:
                        cv.p(x, y, C("glass", 4))
                    else:
                        cv.p(x, y, C("blue", 4))
            elif 0.62 <= r < 0.80 and swirl > 0.55:
                cv.p(x, y, C("teal", 4))

    # 4 Corner holographic framing brackets around projection (zero text!)
    for bx, sx in ((4, 1), (27, -1)):
        for by, sy in ((3, 1), (22, -1)):
            cv.p(bx, by, C("glass", 5))
            cv.p(bx + sx, by, C("blue", 4))
            cv.p(bx, by + sy, C("blue", 4))

    # 2. Central Glowing Amber/Orange Warning Triangle (apex y=5..6 at x=15..16, base y=19 at x=8..23)
    for y in range(5, 20):
        half_w = (y - 5) // 2 + 1
        lx = 16 - half_w
        rx = 15 + half_w
        for x in range(lx, rx + 1):
            is_border = (
                y in (18, 19)
                or x in (lx, lx + 1, rx - 1, rx)
                or y in (5, 6)
            )
            if is_border:
                outer = (y == 19) or (x in (lx, rx)) or (y == 5)
                cv.p(x, y, C("orange", 4 if outer else 5))
            else:
                # Dark holographic interior with horizontal scanlines
                cv.p(x, y, C("blue", 2 if y % 2 == 0 else 1))

    # 3. Crisp Hazard Spike / Dimensional Rift Bolt inside Triangle (x=15..16, y=9..16, zero letters)
    cv.hline(15, 16, 9, C("white", 6))
    cv.hline(15, 16, 10, C("white", 6))
    cv.hline(15, 16, 11, C("orange", 5))
    cv.hline(15, 16, 12, C("white", 6))
    cv.hline(15, 16, 13, C("orange", 5))
    # Bottom hazard diamond dot (y=15..16)
    cv.hline(15, 16, 15, C("white", 6))
    cv.hline(15, 16, 16, C("orange", 5))

    return cv


# ==============================================================================
# Metadata & Staging Runner
# ==============================================================================
METADATA_V23: list[dict[str, object]] = [
    {
        "id": "hg-f18-prop-memorial-cenotaph",
        "name": "순직 헌터 추모 오벨리스크",
        "type": "structure",
        "w": 3,
        "h": 4,
        "tags": [
            "hunter-gate",
            "structure",
            "memorial",
            "cenotaph",
            "obelisk",
            "mana-flame",
            "wreath",
            "plaza",
        ],
        "description": "연마된 흑화강석 계단식 기단과 헌터 방패 문장 명판 위로 영원히 타오르는 청색 마나 불꽃과 백색 추모 화환이 놓인 순직 헌터 추모 오벨리스크",
    },
    {
        "id": "hg-f18-prop-potion-vending-duo",
        "name": "마나·회복 포션 자판기 한 쌍",
        "type": "prop",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "prop",
            "vending-machine",
            "potion",
            "mana-potion",
            "recovery",
            "plaza",
        ],
        "description": "빛나는 청색 마나 포션과 에메랄드 회복 엘릭서 병이 백라이트 진열창에 나란히 진열된 현대식 스마트 포션 자판기 한 쌍",
    },
    {
        "id": "hg-f18-prop-drone-dock-pad",
        "name": "정찰 드론 충전 패드",
        "type": "prop",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "prop",
            "drone",
            "landing-pad",
            "charging-pad",
            "recon",
            "staging",
        ],
        "description": "시안 마나 유도 링이 점등된 팔각 착륙 패드 위로 호버링 중인 쿼드로터 마나 카메라 정찰 드론과 측면 충전·관제 제어함",
    },
    {
        "id": "hg-f18-prop-street-lamp-banner",
        "name": "헌터협회 문장 가로등",
        "type": "prop",
        "w": 1,
        "h": 3,
        "tags": [
            "hunter-gate",
            "prop",
            "street-lamp",
            "banner",
            "emblem",
            "hunter-association",
            "plaza",
        ],
        "description": "현대식 건메탈 트윈 LED 가로등 기둥에 무문자 네이비·골드 방패 성휘 배너가 걸린 헌터협회 문장 가로등",
    },
    {
        "id": "hg-f18-prop-granite-planter-bench",
        "name": "협회 광장 화강석 화단 벤치",
        "type": "prop",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "prop",
            "planter",
            "bench",
            "granite",
            "shrub",
            "plaza",
        ],
        "description": "단정하게 전정된 관목이 심긴 회색 화강석 플랜터 박스와 삼나무 슬랫 좌석이 일체형으로 결합된 협회 광장 화강석 화단 벤치",
    },
    {
        "id": "hg-f18-prop-weapon-field-rack",
        "name": "레이드 현장 무구 거치대",
        "type": "prop",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "prop",
            "weapon-rack",
            "greatsword",
            "spear",
            "shield",
            "gauntlet",
            "raid",
        ],
        "description": "중량 강철 A프레임 거치대에 룬 대검·장창·배틀액스·타워 실드·파워 건틀릿이 정돈된 레이드 현장 무구 거치대",
    },
    {
        "id": "hg-f18-prop-mana-core-crates",
        "name": "특수 봉인 마정석 수송 상자",
        "type": "prop",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "prop",
            "crate",
            "mana-core",
            "mana-crystal",
            "titanium-case",
            "raid",
        ],
        "description": "충격 흡수 폼 내부에 빛나는 청색·진홍색 마정석 결정이 수납된 개방형 강화 티타늄 특수 봉인 수송 상자 세트",
    },
    {
        "id": "hg-f18-prop-field-stretcher-station",
        "name": "현장 응급 들것·회복 키트",
        "type": "prop",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "prop",
            "stretcher",
            "medical",
            "med-case",
            "iv-drip",
            "raid",
        ],
        "description": "전술 접이식 들것과 에메랄드 그린 십자(`green[4]`) 응급 하드케이스, 마나·회복 수액 걸이가 갖춰진 현장 응급 들것·회복 키트",
    },
    {
        "id": "hg-f18-prop-portable-comm-console",
        "name": "휴대용 게이트 통신 콘솔",
        "type": "prop",
        "w": 2,
        "h": 2,
        "tags": [
            "hunter-gate",
            "prop",
            "console",
            "radar",
            "comm-station",
            "pelican-case",
            "tripod",
        ],
        "description": "삼각대 스탠드 위에 거치된 러기드 펠리컨 개방형 지휘 케이스와 듀얼 게이트 레이더·파형 모니터를 갖춘 휴대용 게이트 통신 콘솔",
    },
    {
        "id": "hg-f18-prop-warning-holo-sign",
        "name": "홀로그램 위험 경보 표지탑",
        "type": "prop",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "prop",
            "hologram",
            "warning-sign",
            "projector",
            "portal",
            "hazard",
        ],
        "description": "중량 안전 스트라이프 프로젝터 기단 위로 시안 차원 포털 소용돌이와 주황색 위험 삼각 홀로그램 픽토그램을 투사하는 무문자 경보 표지탑",
    },
]

BUILDERS: list[tuple[str, Callable[[], Canvas], tuple[int, int]]] = [
    ("hg-f18-prop-memorial-cenotaph.png", build_memorial_cenotaph, (48, 64)),
    ("hg-f18-prop-potion-vending-duo.png", build_potion_vending_duo, (32, 32)),
    ("hg-f18-prop-drone-dock-pad.png", build_drone_dock_pad, (48, 32)),
    ("hg-f18-prop-street-lamp-banner.png", build_street_lamp_banner, (16, 48)),
    ("hg-f18-prop-granite-planter-bench.png", build_granite_planter_bench, (48, 32)),
    ("hg-f18-prop-weapon-field-rack.png", build_weapon_field_rack, (48, 32)),
    ("hg-f18-prop-mana-core-crates.png", build_mana_core_crates, (48, 32)),
    ("hg-f18-prop-field-stretcher-station.png", build_field_stretcher_station, (48, 32)),
    ("hg-f18-prop-portable-comm-console.png", build_portable_comm_console, (32, 32)),
    ("hg-f18-prop-warning-holo-sign.png", build_warning_holo_sign, (32, 48)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v23.json",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_v23_hunter_plaza_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            if (cv.w, cv.h) != expected_size:
                raise RuntimeError(
                    f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
                )
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:40s} {rep.width:2d}x{rep.height:<2d} "
                f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations != 0
                or rep.alpha_violations != 0
                or rep.pure_black_pixels != 0
            ):
                raise RuntimeError(f"Verification failed for {filename}: {rep.errors}")
            staged_files.append(stage_path)

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            final_rep = verify_sprite(dest, allowed, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(
                    f"Post-copy verification failed for {dest.name}: {final_rep.errors}"
                )

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_V23, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V23)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
