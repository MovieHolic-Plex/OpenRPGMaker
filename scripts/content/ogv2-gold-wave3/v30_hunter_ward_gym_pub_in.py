#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V30) — Hunter Gate Trauma Ward, Sparring Gym & Mercenary Pub Interior.

Handcrafted 1-pass 16px-grid 3/4 top-down pixel-art generator for `hunter_gate`
(Hunter Medical Ward / Elixir Lab, Sparring Gym & Mercenary Pub Lounge), strictly locked
to `harness/object-gen-v2/palettes/hunter-gate.json` (`pv=0, av=0, #000000=0`).

Stages all 16 PNGs + `meta_v30.json` inside `tempfile.TemporaryDirectory()` and
atomically `os.replace`s them into `tiledata/hunter-gate/ogv2-f180/pieces/` and
`tiledata/hunter-gate/ogv2-f180/meta_v30.json`.

Exact 16 items:
  1. hg-f18-in-mana-iv-ward-bed        (2x3 = 32x48, tall_furniture)
  2. hg-f18-in-centrifuge-potion-bench (3x2 = 48x32, low_furniture)
  3. hg-f18-in-elixir-storage-fridge   (2x3 = 32x48, tall_furniture)
  4. hg-f18-in-nurse-triage-desk       (3x2 = 48x32, low_furniture)
  5. hg-f18-in-privacy-curtain-screen  (3x2 = 48x32, low_furniture)
  6. hg-f18-in-bio-scan-gantry         (3x2 = 48x32, tall_furniture)
  7. hg-f18-in-sparring-ring-mat       (4x4 = 64x64, ground_deco, place="ground")
  8. hg-f18-in-gravity-chamber-pod     (2x3 = 32x48, tall_furniture)
  9. hg-f18-in-heavy-weight-rack       (3x2 = 48x32, low_furniture)
 10. hg-f18-in-neon-pub-bar            (4x2 = 64x32, low_furniture)
 11. hg-f18-in-smuggler-crate-table    (3x2 = 48x32, low_furniture)
 12. hg-f18-in-bounty-poster-wall      (3x2 = 48x32, wall_mounted, hang=True)
 13. hg-f18-in-leather-booth-set       (3x2 = 48x32, low_furniture)
 14. hg-f18-in-hunter-bunk-pod         (3x3 = 48x48, tall_furniture)
 15. hg-f18-in-gun-relic-cabinet       (2x3 = 32x48, tall_furniture)
 16. hg-f18-in-slate-runner-rug        (4x2 = 64x32, ground_deco, place="ground")
"""
from __future__ import annotations

import argparse
import json
import math
import os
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
DEFAULT_META_PATH = ROOT / "tiledata" / "hunter-gate" / "ogv2-f180" / "meta_v30.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps(PALETTE_PATH)

RED_FAMILY_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2])
    for rname in ("red", "brick", "maple", "aka", "pink")
    for c in R[rname]
}


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with strict binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        if w <= 0 or h <= 0 or w % 16 != 0 or h % 16 != 0:
            raise ValueError(f"Invalid grid size {w}x{h}")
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

    def box(self, x0: int, y0: int, x1: int, y1: int, outline: Color, fill: Color | None = None) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [col for row in self.px for col in row]
        im.putdata(flat)
        im.save(path, format="PNG")


def draw_contact_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Opaque 2-tone bottom-right 3/4 contact shadow (`kuro[0]` core + `pavement[0]` rim)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            corner = (x in (x0, x1)) and (y in (y0, y1))
            if corner:
                continue
            edge = x == x0 or x == x1 or y == y1
            cv.p_under(x, y, C("pavement", 0) if edge else C("kuro", 0))


def draw_emerald_cross(cv: Canvas, cx: int, cy: int, arm: int = 2) -> None:
    """Crisp emerald/teal medical cross (`green[4]`/`teal[4]`, ZERO red pixels)."""
    for d in range(-arm, arm + 1):
        cv.p(cx + d, cy, C("green", 4 if d <= 0 else 3))
        cv.p(cx, cy + d, C("teal", 4 if d <= 0 else 3))
    cv.p(cx, cy, C("green", 5))
    if arm >= 2:
        cv.p(cx - 1, cy - 1, C("teal", 2))
        cv.p(cx + 1, cy - 1, C("teal", 2))
        cv.p(cx - 1, cy + 1, C("green", 2))
        cv.p(cx + 1, cy + 1, C("green", 2))


# ==============================================================================
# 1. hg-f18-in-mana-iv-ward-bed (2x3 = 32x48, tall_furniture)
#    "이능력 회복 마나 수액 병상"
# ==============================================================================
def build_mana_iv_ward_bed() -> Canvas:
    cv = Canvas(32, 48)
    draw_contact_shadow(cv, 6, 42, 30, 46)
    draw_contact_shadow(cv, 1, 20, 9, 23)

    # --- Left-back IV Pole & Glowing Cyan-Emerald Mana Elixir Bag (x=2..7, y=2..22) ---
    # Wheeled 3-prong caster base
    cv.hline(2, 6, 21, C("steel", 1))
    cv.p(2, 22, C("kuro", 1))
    cv.p(4, 22, C("kuro", 1))
    cv.p(6, 22, C("kuro", 1))
    cv.p(4, 20, C("steel", 4))
    # Chrome vertical IV pole (x=4, y=3..20) + top hook bar (x=4..8, y=3)
    for y in range(3, 21):
        cv.p(4, y, C("steel", 6 if y % 4 != 0 else 4))
        cv.p_under(3, y, C("steel", 1))
    cv.hline(4, 8, 2, C("steel", 2))
    cv.hline(4, 8, 3, C("steel", 6))
    cv.p(8, 4, C("steel", 4))

    # Hanging Mana Elixir IV Bag (x=6..10, y=5..12)
    cv.box(6, 5, 10, 12, C("teal", 1), C("glass", 4))
    cv.hline(7, 9, 6, C("white", 5))  # headspace air pocket
    cv.hline(7, 9, 7, C("glass", 6))  # bright cyan meniscus
    cv.hline(7, 9, 8, C("glass", 5))
    cv.hline(7, 9, 9, C("teal", 4))
    cv.hline(7, 9, 10, C("green", 4))  # rich emerald-cyan mana gradient
    cv.hline(7, 9, 11, C("teal", 3))
    cv.p(7, 8, C("white", 6))  # specular glint
    # Drip chamber & flexible mana tube curving into bed rail
    cv.p(8, 13, C("glass", 6))
    cv.p(8, 14, C("teal", 4))
    for tx, ty in ((8, 15), (8, 16), (9, 17), (9, 18), (10, 19)):
        cv.p(tx, ty, C("glass", 5))

    # --- Left Bedside Vital Monitor on Pedestal (x=1..8, y=10..21) ---
    # Monitor stand
    cv.vline(3, 17, 20, C("steel", 3))
    cv.vline(4, 17, 20, C("steel", 5))
    # Monitor bezel (x=1..7, y=10..16)
    cv.box(1, 10, 7, 16, C("steel", 1), C("ink", 0))
    cv.hline(2, 6, 10, C("coolwhite", 4))
    # Vital ECG cyan/emerald waveform (ZERO red!)
    cv.p(2, 13, C("teal", 4))
    cv.p(3, 12, C("green", 5))
    cv.p(4, 14, C("green", 4))
    cv.p(5, 11, C("white", 6))
    cv.p(6, 13, C("glass", 5))
    cv.hline(2, 5, 15, C("glass", 4))
    cv.p(6, 15, C("green", 4))

    # --- Hospital Bed Headboard (3/4 top-down, x=9..28, y=4..13) ---
    cv.box(9, 4, 28, 13, C("steel", 1), C("coolwhite", 4))
    cv.hline(10, 27, 5, C("white", 6))  # sunlit top rim of headboard
    cv.hline(10, 27, 6, C("coolwhite", 5))
    # Recessed teal bumper strip + emerald medical emblem on headboard
    cv.rect(11, 8, 26, 11, C("coolwhite", 3))
    cv.hline(12, 25, 9, C("teal", 3))
    cv.p(18, 8, C("green", 4))
    cv.hline(17, 19, 9, C("green", 5))
    cv.p(18, 10, C("green", 4))
    # Steel corner posts of headboard
    cv.vline(9, 4, 13, C("steel", 2))
    cv.vline(10, 5, 12, C("steel", 5))
    cv.vline(27, 5, 12, C("steel", 3))
    cv.vline(28, 4, 13, C("steel", 0))

    # --- Bed Mattress & Linens in Crisp 3/4 View (x=8..29, y=12..38) ---
    cv.box(8, 12, 29, 38, C("steel", 0), C("white", 5))
    # Upper white sheet zone (y=13..20)
    for y in range(13, 21):
        for x in range(9, 29):
            shade = 6 if x < 22 and y < 17 else (5 if x < 26 else 4)
            cv.p(x, y, C("white", shade))

    # Plump Sterile White Pillow with soft indent (x=11..26, y=13..18)
    cv.box(11, 13, 26, 18, C("coolwhite", 2), C("white", 6))
    cv.hline(12, 25, 14, C("white", 6))
    cv.hline(13, 24, 16, C("coolwhite", 4))
    cv.hline(12, 25, 17, C("white", 5))
    cv.vline(25, 14, 17, C("coolwhite", 3))

    # Crisp Folded White Sheet Turn-down Cuff (y=20..22)
    cv.hline(9, 28, 20, C("coolwhite", 2))
    cv.hline(9, 28, 21, C("white", 6))
    cv.hline(9, 28, 22, C("coolwhite", 4))

    # Clinical Teal Mana-Thread Blanket (y=23..36)
    for y in range(23, 37):
        for x in range(9, 29):
            if x <= 10:
                col = C("teal", 4)
            elif x >= 27:
                col = C("teal", 1)
            elif y in (27, 32):
                col = C("teal", 2)  # subtle quilted crease
            elif y in (28, 33):
                col = C("teal", 4)
            else:
                col = C("teal", 3 if (x + y) % 5 != 0 else 4)
            cv.p(x, y, col)
    # Subtle woven cyan mana-recovery trim near foot of blanket
    cv.hline(10, 27, 34, C("glass", 5))
    cv.hline(10, 27, 35, C("teal", 2))

    # --- Brushed Steel Side Safety Rails (left x=8..9, right x=28..29, y=18..31) ---
    for rx, hi, lo in ((8, C("steel", 5), C("steel", 1)), (28, C("steel", 4), C("steel", 0))):
        cv.vline(rx, 17, 31, lo)
        cv.vline(rx + (1 if rx == 8 else 0), 18, 30, hi)
        for ry in (19, 24, 29):
            cv.p(rx, ry, C("white", 5))

    # --- Modern Footboard & Digital Patient Chart Panel (x=8..29, y=35..42) ---
    cv.box(8, 35, 29, 42, C("steel", 0), C("coolwhite", 3))
    cv.hline(9, 28, 35, C("white", 6))  # 3/4 top edge of footboard
    cv.hline(9, 28, 36, C("coolwhite", 5))
    # Recessed dark slate status bar + cyan mana recovery indicator on footboard
    cv.box(12, 38, 25, 41, C("steel", 1), C("tile", 1))
    cv.hline(13, 19, 39, C("glass", 5))
    cv.hline(20, 23, 39, C("green", 4))
    cv.p(24, 39, C("white", 6))

    # --- Heavy Locking Hospital Caster Wheels (y=42..45) ---
    for wx in (10, 26):
        cv.rect(wx, 42, wx + 2, 44, C("steel", 2))
        cv.p(wx + 1, 43, C("steel", 5))
        cv.hline(wx, wx + 2, 45, C("kuro", 1))

    return cv


# ==============================================================================
# 2. hg-f18-in-centrifuge-potion-bench (3x2 = 48x32, low_furniture)
#    "엘릭서 원심분리 연금 실험대"
# ==============================================================================
def build_centrifuge_potion_bench() -> Canvas:
    cv = Canvas(48, 32)
    draw_contact_shadow(cv, 3, 27, 46, 30)

    # --- Cleanroom Stainless & Teal Lab Bench Body (x=2..45, y=9..28) ---
    # Back splash guard lip (y=8..9)
    cv.hline(3, 44, 8, C("steel", 1))
    cv.hline(4, 43, 9, C("coolwhite", 5))

    # 3/4 Top chemical-resistant clinical slab (x=2..45, y=10..17)
    cv.box(2, 10, 45, 17, C("steel", 1), C("coolwhite", 4))
    cv.hline(3, 44, 11, C("white", 6))
    for y in range(12, 17):
        for x in range(3, 45):
            cv.p(x, y, C("coolwhite", 5 if x + y < 46 else 4))
    cv.hline(3, 44, 17, C("steel", 3))  # front bullnose bevel
    cv.hline(3, 44, 18, C("white", 5))

    # Front Cabinet Fascia: 3 cleanroom bays with teal recessed pulls (y=19..27)
    cv.box(3, 19, 44, 27, C("steel", 0), C("coolwhite", 3))
    for bx0, bx1 in ((5, 16), (18, 29), (31, 42)):
        cv.box(bx0, 20, bx1, 26, C("steel", 2), C("coolwhite", 4))
        cv.hline(bx0 + 1, bx1 - 1, 21, C("white", 5))
        cv.hline(bx0 + 3, bx1 - 3, 22, C("teal", 3))  # cleanroom teal pull
    # Brushed steel leveling feet
    for lx in (4, 16, 30, 42):
        cv.rect(lx, 27, lx + 1, 28, C("steel", 2))
        cv.p(lx, 27, C("steel", 5))

    # --- Left: Bio-Mana Centrifuge Rotor Unit (x=5..17, y=4..15) ---
    # Housing base
    cv.box(5, 8, 17, 15, C("steel", 0), C("coolwhite", 3))
    cv.hline(6, 16, 9, C("white", 6))
    # Front control strip on centrifuge
    cv.rect(6, 12, 16, 14, C("tile", 1))
    cv.hline(7, 10, 13, C("glass", 5))  # RPM digital bar
    cv.p(12, 13, C("green", 4))
    cv.p(14, 13, C("teal", 4))
    # Domed transparent rotor chamber lid (x=6..16, y=4..10) showing circular rotor vials
    for y in range(4, 11):
        for x in range(6, 17):
            dx = (x - 11.0) / 5.2
            dy = (y - 7.2) / 3.4
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.78:
                    cv.p(x, y, C("steel", 2 if y > 7 else 4))
                else:
                    cv.p(x, y, C("glass", 2 if x > 11 else 3))
    # Spinning rotor hub + 4 glowing cyan/emerald sample tubes inside dome
    cv.p(11, 7, C("steel", 6))
    for rx, ry, col in (
        (9, 6, C("glass", 6)),
        (13, 6, C("green", 5)),
        (9, 8, C("green", 4)),
        (13, 8, C("glass", 5)),
    ):
        cv.p(rx, ry, col)
    cv.p(8, 5, C("white", 6))  # dome specular highlight

    # --- Center: Wire Rack with Glowing Cyan / Gold-Amber / Emerald Potion Flasks (x=19..33, y=3..15) ---
    # Stainless wire rack frame
    cv.box(19, 9, 33, 15, C("steel", 2), None)
    cv.hline(19, 33, 12, C("steel", 4))
    for vx in (23, 27, 30):
        cv.vline(vx, 9, 15, C("steel", 3))

    # Flask 1 (x=20..22, y=4..13): Glowing Cyan Mana Elixir
    cv.p(21, 3, C("cedar", 4))  # stopper
    cv.hline(20, 22, 4, C("glass", 6))
    cv.vline(21, 5, 6, C("glass", 4))
    cv.box(20, 7, 22, 13, C("glass", 1), C("glass", 5))
    cv.p(21, 8, C("white", 6))
    cv.hline(20, 22, 11, C("blue", 4))

    # Flask 2 (x=24..26, y=4..13): Glowing Gold-Amber Stamina Elixir (`cha` — cool-compatible gold!)
    cv.p(25, 3, C("steel", 5))
    cv.hline(24, 26, 4, C("white", 6))
    cv.vline(25, 5, 6, C("glass", 4))
    cv.box(24, 7, 26, 13, C("cha", 2), C("cha", 6))
    cv.p(25, 8, C("cha", 7))
    cv.p(25, 11, C("cha", 5))

    # Flask 3 (x=28..32, y=3..13): Round-bottom Emerald Recovery Potion
    cv.hline(29, 31, 3, C("white", 6))
    cv.vline(30, 4, 6, C("glass", 5))
    for y in range(7, 14):
        for x in range(28, 33):
            if (x in (28, 32)) and (y in (7, 13)):
                continue
            edge = x in (28, 32) or y in (7, 13)
            cv.p(x, y, C("green", 1) if edge else C("green", 4 if y < 11 else 3))
    cv.p(29, 8, C("white", 6))
    cv.p(30, 9, C("green", 5))

    # --- Right: Digital Multi-Channel Pipette Carousel & Micro-Scale (x=35..43, y=3..15) ---
    # Pipette stand column + carousel rack
    cv.rect(36, 13, 41, 15, C("steel", 2))
    cv.hline(36, 41, 13, C("steel", 5))
    cv.vline(38, 4, 13, C("steel", 5))
    cv.vline(39, 4, 13, C("steel", 2))
    cv.hline(35, 42, 4, C("teal", 4))
    cv.hline(35, 42, 5, C("steel", 5))
    # Hanging precision pipettes
    for px in (36, 41):
        cv.vline(px, 5, 9, C("white", 6))
        cv.p(px, 6, C("teal", 3))
        cv.p(px, 10, C("glass", 5))
    # Digital micro-pad at right front (x=39..43, y=11..15)
    cv.box(39, 11, 43, 15, C("steel", 1), C("ink", 0))
    cv.hline(40, 42, 12, C("glass", 5))
    cv.p(41, 13, C("green", 4))

    return cv


# ==============================================================================
# 3. hg-f18-in-elixir-storage-fridge (2x3 = 32x48, tall_furniture)
#    "고순도 포션 냉장 보관고"
# ==============================================================================
def build_elixir_storage_fridge() -> Canvas:
    cv = Canvas(32, 48)
    draw_contact_shadow(cv, 4, 43, 29, 46)

    # --- 3/4 Top Chiller Crown & Digital Temp Header (x=4..27, y=2..11) ---
    # Sloped 3/4 top roof plane (y=2..6)
    cv.box(5, 2, 26, 6, C("steel", 1), C("coolwhite", 4))
    cv.hline(6, 25, 3, C("white", 6))
    cv.hline(6, 25, 4, C("coolwhite", 5))
    # Top ventilation louver + mana chiller coil
    for vx in range(8, 20, 3):
        cv.p(vx, 4, C("steel", 2))
        cv.p(vx + 1, 4, C("steel", 3))
    cv.rect(21, 3, 24, 5, C("teal", 3))
    cv.p(22, 4, C("glass", 6))

    # Main Insulated Medical Cabinet Body (x=4..27, y=6..44)
    cv.box(4, 6, 27, 44, C("steel", 0), C("coolwhite", 4))
    cv.vline(5, 7, 43, C("white", 6))       # sunlit left vertical edge
    cv.vline(26, 7, 43, C("steel", 3))      # shaded 3/4 right return
    cv.vline(27, 6, 44, C("steel", 0))

    # Digital Chiller Header Fascia (x=6..25, y=7..10)
    cv.box(6, 7, 25, 10, C("steel", 2), C("tile", 0))
    # Crisp cryogenic blue/emerald temp bars (ZERO text/numbers!)
    cv.hline(8, 13, 8, C("glass", 6))
    cv.hline(8, 11, 9, C("blue", 4))
    cv.p(16, 8, C("green", 5))
    cv.p(17, 8, C("green", 4))
    draw_emerald_cross(cv, 22, 8, arm=1)

    # --- Double-Glazed Cryo Glass Door (x=6..25, y=11..38) ---
    cv.box(6, 11, 25, 38, C("steel", 1), C("glass", 1))
    cv.box(7, 12, 24, 37, C("steel", 4), C("glass", 0))

    # Subtle cryo frost-mana mist gradient inside chamber
    for y in range(13, 37):
        for x in range(8, 24):
            if (x + y * 2) % 7 == 0 and y > 28:
                cv.p(x, y, C("glass", 3))
            elif y >= 34:
                cv.p(x, y, C("glass", 2 if (x + y) % 2 == 0 else 1))
            else:
                cv.p(x, y, C("glass", 1 if x < 16 else 0))
    # Top interior cyan LED strip
    cv.hline(8, 23, 13, C("glass", 6))

    # 3 Chrome Wire Shelves holding Glowing Blue & Emerald Elixir Vials
    shelf_rows = [
        (19, [("blue", 4, "glass", 6), ("blue", 5, "white", 6), ("green", 4, "teal", 5), ("blue", 4, "glass", 5)]),
        (27, [("green", 4, "green", 5), ("teal", 4, "glass", 6), ("blue", 4, "glass", 6), ("green", 3, "green", 5)]),
        (35, [("blue", 5, "white", 6), ("teal", 3, "teal", 5), ("green", 4, "green", 5), ("blue", 3, "blue", 5)]),
    ]
    for sy, vials in shelf_rows:
        cv.hline(8, 23, sy, C("steel", 5))
        cv.hline(8, 23, sy + 1, C("steel", 2))
        for idx, (body_r, body_i, hi_r, hi_i) in enumerate(vials):
            vx = 9 + idx * 4
            # Silver crimp cap
            cv.hline(vx, vx + 1, sy - 5, C("steel", 6))
            # Glowing elixir vial body (2x4)
            cv.rect(vx, sy - 4, vx + 2, sy - 1, C(body_r, body_i))
            cv.vline(vx, sy - 4, sy - 2, C(hi_r, hi_i))
            cv.p(vx + 2, sy - 1, C("teal", 1))

    # Frost-mana mist wisps drifting at bottom of glass + diagonal glass reflection
    for fx, fy in ((9, 35), (11, 36), (15, 36), (19, 35), (21, 36), (13, 28), (18, 20)):
        cv.p(fx, fy, C("coolwhite", 5))
    for d in range(6):
        cv.p(8 + d, 15 + d, C("glass", 5))
        cv.p(9 + d, 24 + d, C("glass", 4))

    # Heavy Cryogenic Security Latch Handle on Right Frame (x=24..26, y=21..27)
    cv.rect(24, 21, 25, 27, C("steel", 5))
    cv.p(24, 22, C("white", 6))
    cv.p(24, 24, C("teal", 4))

    # --- Lower Compressor Grill Kickplate (x=6..25, y=39..43) ---
    cv.box(6, 39, 25, 43, C("steel", 1), C("steel", 2))
    for ly in (40, 42):
        cv.hline(8, 20, ly, C("kuro", 1))
    cv.p(22, 41, C("green", 4))
    cv.p(23, 41, C("glass", 5))

    return cv


# ==============================================================================
# 4. hg-f18-in-nurse-triage-desk (3x2 = 48x32, low_furniture)
#    "헌터 병동 간호 스테이션" — STRICTLY EMERALD/TEAL CROSS, ZERO RED PIXELS!
# ==============================================================================
def build_nurse_triage_desk() -> Canvas:
    cv = Canvas(48, 32)
    draw_contact_shadow(cv, 3, 27, 45, 30)

    # --- Curved White-and-Teal 3/4 Medical Reception Counter ---
    # Curved wrap-around 3/4 countertop (x=3..44, y=9..17, stepped corners for smooth curve)
    for y in range(9, 18):
        inset = 3 if y in (9, 17) else (1 if y in (10, 16) else 0)
        x0, x1 = 3 + inset, 44 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 9:
                col = C("steel", 1)
            elif y == 10:
                col = C("white", 6)
            elif y == 16:
                col = C("teal", 3)  # inset mint-teal edge trim along counter lip
            elif y == 17:
                col = C("steel", 2)
            else:
                col = C("white", 6 if (x + y) % 7 == 0 else (5 if x < 34 else 4))
            cv.p(x, y, col)

    # Inner recessed nurse work well visible in 3/4 behind front riser (x=9..38, y=11..14)
    cv.rect(9, 11, 38, 13, C("coolwhite", 3))
    cv.hline(9, 38, 14, C("white", 6))

    # --- Curved Front Fascia (y=17..28) with Central Emerald Cross Medallion ---
    for y in range(17, 29):
        inset = 2 if y >= 27 else (1 if y == 26 else 0)
        x0, x1 = 4 + inset, 43 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 28:
                cv.p(x, y, C("steel", 1))
            elif x < 8 or x > 39:
                # Curved fluted white side wings
                cv.p(x, y, C("white", 5 if x < 8 else 3) if x % 2 == 0 else C("coolwhite", 3))
            else:
                cv.p(x, y, C("coolwhite", 4 if y < 25 else 3))

    # Recessed Teal Architectural Side Panels (x=9..17 & x=30..38, y=19..26)
    for px0, px1 in ((9, 17), (30, 38)):
        cv.box(px0, 19, px1, 26, C("teal", 1), C("teal", 2))
        cv.hline(px0 + 1, px1 - 1, 20, C("glass", 5))  # soft backlit cyan accent bar
        cv.hline(px0 + 1, px1 - 1, 23, C("teal", 3))

    # Center White Plaque Framing Crisp EMERALD GREEN CROSS (`green[4]`/`teal[4]`, ZERO RED!)
    cv.box(19, 18, 28, 27, C("teal", 2), C("white", 6))
    cv.box(20, 19, 27, 26, C("coolwhite", 3), C("white", 6))
    # Bold 5x5 Emerald-Teal Cross centered at (23..24, 22..23)
    cv.rect(23, 20, 24, 25, C("green", 4))
    cv.rect(21, 22, 26, 23, C("teal", 4))
    cv.rect(23, 22, 24, 23, C("green", 5))
    cv.p(23, 20, C("green", 5))
    cv.p(21, 22, C("teal", 5))

    # --- Top Left: Dual Triage Chart Monitors (x=8..22, y=3..12) ---
    # Monitor 1 (x=8..14, y=4..10)
    cv.box(8, 4, 14, 10, C("steel", 1), C("tile", 0))
    cv.hline(9, 13, 4, C("white", 5))
    cv.hline(9, 12, 6, C("glass", 5))
    cv.hline(9, 13, 8, C("green", 4))
    cv.vline(11, 10, 12, C("steel", 4))
    # Monitor 2 (x=15..22, y=3..10)
    cv.box(15, 3, 22, 10, C("steel", 1), C("ink", 0))
    cv.hline(16, 21, 3, C("white", 6))
    # Pure graphical radar/vital bars (ZERO text)
    cv.rect(16, 5, 18, 7, C("teal", 3))
    cv.p(17, 6, C("green", 5))
    cv.hline(19, 21, 5, C("glass", 5))
    cv.hline(19, 20, 7, C("green", 4))
    cv.hline(16, 21, 8, C("blue", 4))
    cv.vline(18, 10, 12, C("steel", 4))

    # --- Top Center: Triage Clipboard Pad & Stylus (x=25..30, y=10..14) ---
    cv.box(25, 10, 30, 14, C("steel", 2), C("white", 6))
    cv.hline(26, 29, 11, C("teal", 4))
    cv.hline(26, 28, 12, C("coolwhite", 2))

    # --- Top Right: White Hard-Shell Med Kit with Emerald Cross (x=33..41, y=6..13) ---
    cv.hline(36, 38, 5, C("steel", 3))  # handle
    cv.box(33, 6, 41, 13, C("steel", 1), C("white", 6))
    cv.hline(34, 40, 7, C("white", 6))
    cv.hline(34, 40, 12, C("coolwhite", 3))
    draw_emerald_cross(cv, 37, 9, arm=1)

    return cv


# ==============================================================================
# 5. hg-f18-in-privacy-curtain-screen (3x2 = 48x32, low_furniture)
#    "병동 접이식 항마 가림막"
# ==============================================================================
def build_privacy_curtain_screen() -> Canvas:
    cv = Canvas(48, 32)

    # 3-panel zig-zag folding screen in 3/4 view:
    # Panel L: x=4..17 (slopes y_top 5 -> 3), Panel C: x=17..30 (slopes y_top 3 -> 6), Panel R: x=30..43 (slopes y_top 6 -> 3)
    def top_y_for_x(x: int) -> int:
        if x <= 17:
            return int(round(5.0 - (x - 4) * (2.0 / 13.0)))
        if x <= 30:
            return int(round(3.0 + (x - 17) * (3.0 / 13.0)))
        return int(round(6.0 - (x - 30) * (3.0 / 13.0)))

    # Contact shadows under zig-zag caster feet
    for fx in (5, 17, 30, 42):
        fy = top_y_for_x(fx) + 23
        draw_contact_shadow(cv, fx - 2, fy, fx + 3, min(31, fy + 2))

    # Draw each of the 3 hinged panels
    panels = [(4, 17, 1), (17, 30, -1), (30, 43, 1)]
    for px0, px1, light_bias in panels:
        for x in range(px0, px1 + 1):
            yt = top_y_for_x(x)
            yb = yt + 20
            # Top & bottom brushed steel tubular rails
            cv.p(x, yt, C("steel", 1))
            cv.p(x, yt + 1, C("steel", 6 if light_bias > 0 else 4))
            cv.p(x, yb - 1, C("steel", 4 if light_bias > 0 else 3))
            cv.p(x, yb, C("steel", 1))

            # Pleated mint-teal anti-mana curtain fabric between rails (yt+2 .. yb-2)
            if px0 < x < px1:
                pleat_phase = (x - px0) % 3
                if light_bias > 0:
                    fabric_idx = 5 if pleat_phase == 0 else (4 if pleat_phase == 1 else 3)
                else:
                    # Center panel angled away from top-left light -> shaded 3/4 depth!
                    fabric_idx = 4 if pleat_phase == 0 else (3 if pleat_phase == 1 else 2)

                for y in range(yt + 2, yb - 1):
                    # Top grommet gap every 3px
                    if y == yt + 2:
                        cv.p(x, y, C("steel", 5) if pleat_phase == 1 else C("kuro", 2))
                    # Woven silver-cyan mana-warding horizontal band across middle
                    elif y in (yt + 8, yt + 9):
                        cv.p(x, y, C("glass", 6 if (pleat_phase == 0 and light_bias > 0) else 4))
                    elif y == yt + 7 or y == yt + 10:
                        cv.p(x, y, C("teal", 2))
                    else:
                        cv.p(x, y, C("teal", fabric_idx))

    # Vertical Brushed Steel Uprights, Hinges & Swivel Casters at x = 4, 17, 30, 43
    for ux in (4, 17, 30, 43):
        yt = top_y_for_x(ux)
        yb = yt + 20
        for y in range(yt, yb + 3):
            cv.p(ux, y, C("steel", 5 if ux in (4, 30) else 3))
            if ux < 43:
                cv.p_under(ux + 1, y, C("steel", 1))
        # Hinge knuckles
        cv.p(ux, yt + 6, C("white", 6))
        cv.p(ux, yt + 15, C("white", 6))
        # T-bar caster foot + wheel
        cv.hline(ux - 2, ux + 2, yb + 2, C("steel", 3))
        cv.p(ux - 2, yb + 3, C("kuro", 1))
        cv.p(ux + 2, yb + 3, C("kuro", 1))
        cv.p(ux, yb + 1, C("steel", 6))

    return cv


# ==============================================================================
# 6. hg-f18-in-bio-scan-gantry (3x2 = 48x32, tall_furniture)
#    "마력 침식 정밀 스캔 갠트리"
# ==============================================================================
def build_bio_scan_gantry() -> Canvas:
    cv = Canvas(48, 32)
    draw_contact_shadow(cv, 4, 24, 31, 29)
    draw_contact_shadow(cv, 19, 26, 45, 30)

    # --- Back-Left: Cylindrical MRI-Style Bio-Mana Gantry Ring (x=3..30, y=1..26) ---
    # 3/4 Back depth shell of cylindrical gantry (extruded up-right by 4px for solid 3/4 depth)
    cx_front, cy_front = 15.5, 14.0
    rx_out, ry_out = 11.8, 12.2
    for y in range(1, 27):
        for x in range(3, 32):
            # Front face ellipse vs 3/4 rear cylinder body shifted (+3.5, -2.0)
            dx_f = (x - cx_front) / rx_out
            dy_f = (y - cy_front) / ry_out
            df = dx_f * dx_f + dy_f * dy_f

            dx_b = (x - (cx_front + 3.5)) / rx_out
            dy_b = (y - (cy_front - 1.8)) / ry_out
            db = dx_b * dx_b + dy_b * dy_b

            if df <= 1.0:
                # Front face of ring gantry
                bore_d = ((x - cx_front) / 6.2) ** 2 + ((y - (cy_front + 0.5)) / 6.4) ** 2
                if df > 0.84:
                    cv.p(x, y, C("steel", 1 if y > 16 else 2))
                elif bore_d <= 0.62:
                    # Deep shadowed scanner tunnel interior with cyan laser grid lines
                    if int(y) in (12, 16) or int(x) == 15:
                        cv.p(x, y, C("glass", 4))
                    else:
                        cv.p(x, y, C("glass", 0 if x > 14 else 1))
                elif bore_d <= 1.0:
                    # Glowing Cyan Bio-Mana Diagnostic Bore Ring!
                    cv.p(x, y, C("white", 6) if (bore_d < 0.78 and y < 14) else C("glass", 6 if y < 16 else 5))
                elif bore_d <= 1.24:
                    cv.p(x, y, C("blue", 4 if y > 14 else 5))
                else:
                    # Sterile white-platinum front ring fascia
                    if y < 8 and x < 20:
                        cv.p(x, y, C("white", 6))
                    elif x < 10:
                        cv.p(x, y, C("coolwhite", 5))
                    elif y > 21:
                        cv.p(x, y, C("coolwhite", 3))
                    else:
                        cv.p(x, y, C("white", 5))
            elif db <= 1.0 and (x > cx_front - 4 or y < cy_front):
                # 3/4 Top & Right cylindrical shell thickness!
                if db > 0.84:
                    cv.p(x, y, C("steel", 0))
                elif y < 8:
                    cv.p(x, y, C("white", 6 if y < 5 else 5))
                elif y < 14:
                    cv.p(x, y, C("coolwhite", 4))
                else:
                    cv.p(x, y, C("steel", 3 if y < 20 else 2))

    # Gantry Side Status Panel & Cooling Vent Louvers on left cheek (x=6..9, y=12..17)
    cv.box(6, 12, 9, 16, C("steel", 2), C("tile", 0))
    cv.hline(7, 8, 13, C("glass", 6))
    cv.hline(7, 8, 15, C("green", 4))
    # Heavy grounded gantry base plinth (x=6..27, y=24..26)
    cv.box(6, 24, 27, 26, C("steel", 0), C("steel", 3))
    cv.hline(7, 24, 24, C("steel", 5))

    # --- Forward-Right: Sliding Motorized Patient Couch Entering Bore (x=14..44, y=15..29) ---
    #Couch pedestal support column under right end (x=25..41, y=22..28)
    cv.box(25, 22, 41, 28, C("steel", 0), C("coolwhite", 3))
    cv.hline(26, 40, 23, C("white", 5))
    cv.rect(29, 25, 37, 27, C("steel", 2))
    cv.hline(31, 35, 26, C("glass", 5))  # motorized rail status strip

    # Sliding Patient Bed Platform angled slightly out of bore (x=14..44, y=15..22)
    cv.box(14, 16, 44, 22, C("steel", 1), C("coolwhite", 5))
    cv.hline(15, 43, 16, C("white", 6))
    cv.hline(15, 43, 21, C("steel", 4))  # brushed aluminum slide track
    # Padded Teal Ergonomic Scan Cushion & Headrest (x=15..42, y=17..20)
    cv.rect(15, 17, 42, 20, C("teal", 3))
    cv.hline(15, 41, 17, C("teal", 4))
    cv.hline(15, 42, 20, C("teal", 2))
    # White contoured head cradle inside bore entrance (x=15..20, y=17..19)
    cv.rect(15, 17, 20, 19, C("white", 6))
    cv.rect(16, 18, 19, 18, C("coolwhite", 3))
    # Cyan laser scan line crossing cushion at bore mouth
    cv.vline(21, 16, 20, C("glass", 6))

    return cv


# ==============================================================================
# 7. hg-f18-in-sparring-ring-mat (4x4 = 64x64, ground_deco, place="ground")
#    "아카데미 대련장 충격흡수 매트" — Flat walkable octagonal/square navy & gold mat, ZERO text!
# ==============================================================================
def build_sparring_ring_mat() -> Canvas:
    cv = Canvas(64, 64)
    # Walkable low-contrast shock-absorbing mat (keeping tones controlled so characters pop!)
    cx, cy = 31.5, 31.5
    chamfer = 10  # crisp beveled octagon inside 64x64

    for y in range(1, 63):
        for x in range(1, 63):
            # Octagonal boundary distance
            d_edge = min(
                x - 1,
                62 - x,
                y - 1,
                62 - y,
                (x - 1) + (y - 1) - chamfer,
                (62 - x) + (y - 1) - chamfer,
                (x - 1) + (62 - y) - chamfer,
                (62 - x) + (62 - y) - chamfer,
            )
            if d_edge < 0:
                continue

            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)

            # Subtle high-density EVA foam mat weave
            weave = 1 if ((x // 2 + y // 2) % 2 == 0) else 0

            if d_edge == 0:
                # Beveled rubber outer safety skirt (sunlit top/left, shaded bottom/right)
                col = C("kawara", 3 if (x + y < 64) else 1)
            elif d_edge == 1:
                col = C("kawara", 4 if (x < 32 or y < 32) else 2)
            elif 3 <= d_edge <= 4:
                # Outer Gold-Brass Boundary Trim (`cha[4..5]`)
                col = C("cha", 5 if (d_edge == 3 and x + y < 72) else 4)
            elif 20.2 <= r <= 22.0:
                # Inner Geometric Sparring Circle Ring (`cha[4..5]`)
                col = C("cha", 5 if (x + y < 64) else 4)
            elif 19.2 <= r < 20.2 or 22.0 < r <= 23.0:
                col = C("navy", 1)
            elif abs(dx) + abs(dy) <= 6.5 and abs(dx) + abs(dy) >= 4.5:
                # Center Geometric Diamond Starting Mark (ZERO text!)
                col = C("cha", 5 if dy < 0 else 4)
            elif abs(dx) + abs(dy) < 4.5:
                col = C("tile", 2 + weave)
            else:
                # Interlocking shock-absorbing navy-slate mat tiles (16px subtle seam)
                seam = (x % 16 == 0) or (y % 16 == 0)
                if seam and r < 19.0:
                    col = C("navy", 1)
                elif r < 19.2:
                    col = C("navy", 2 if weave else 1)
                else:
                    col = C("kawara", 2 if weave else 1)
            cv.p(x, y, col)

    # North & South Sparring Stance Marks inside circle (pure geometric chevrons, ZERO text)
    for sign, sy in ((-1, 18), (1, 45)):
        cv.hline(29, 34, sy, C("cha", 5))
        cv.p(31, sy + sign, C("cha", 4))
        cv.p(32, sy + sign, C("cha", 4))
    # East & West Stance Marks
    for sign, sx in ((-1, 18), (1, 45)):
        cv.vline(sx, 29, 34, C("cha", 5))
        cv.p(sx + sign, 31, C("cha", 4))
        cv.p(sx + sign, 32, C("cha", 4))

    return cv


# ==============================================================================
# 8. hg-f18-in-gravity-chamber-pod (2x3 = 32x48, tall_furniture)
#    "고배율 중력 단련 캡슐"
# ==============================================================================
def build_gravity_chamber_pod() -> Canvas:
    cv = Canvas(32, 48)
    draw_contact_shadow(cv, 3, 42, 29, 46)

    # --- Side Mana Pressure Coils (left x=2..5, right x=26..29, y=14..36) ---
    for sx0, sx1, is_left in ((2, 5, True), (26, 29, False)):
        cv.box(sx0, 13, sx1, 37, C("kuro", 1), C("ibushi", 2))
        for cy in range(15, 36, 4):
            # Copper-gold & cyan pressure induction rings
            cv.hline(sx0 + 1, sx1 - 1, cy, C("orange", 4 if is_left else 3))
            cv.hline(sx0 + 1, sx1 - 1, cy + 1, C("cha", 3))
            cv.p(sx0 + 1 if is_left else sx1 - 1, cy + 2, C("glass", 5))

    # --- Cylindrical Titanium Upper Dome & 3/4 Top Emitter Cap (x=5..26, y=2..13) ---
    for y in range(2, 14):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 8.5) / 6.2
            d = dx * dx + dy * dy
            if d <= 1.02:
                if d > 0.82:
                    cv.p(x, y, C("kuro", 1))
                elif y <= 6:
                    # 3/4 Top circular emitter ring
                    r_top = ((x - 15.5) / 6.5) ** 2 + ((y - 5.0) / 2.2) ** 2
                    if r_top <= 0.45:
                        cv.p(x, y, C("orange", 5))
                    elif r_top <= 1.0:
                        cv.p(x, y, C("ibushi", 2))
                    else:
                        cv.p(x, y, C("ibushi", 6 if x < 18 else 4))
                else:
                    # Brushed cylindrical titanium upper collar
                    shade = 6 if x < 11 else (5 if x < 17 else (4 if x < 22 else 2))
                    cv.p(x, y, C("ibushi", shade))
    # Riveted collar band at y=12..13
    cv.hline(6, 25, 12, C("kuro", 1))
    cv.hline(6, 25, 13, C("ibushi", 5))
    for rx in (8, 12, 19, 23):
        cv.p(rx, 11, C("ibushi", 7))

    # --- Reinforced Cylindrical Hatch & Glowing Amber-Glass Chamber (x=5..26, y=14..38) ---
    cv.box(5, 14, 26, 38, C("kuro", 1), C("ibushi", 3))
    # Left & right heavy titanium hatch pillars
    for y in range(14, 38):
        cv.p(6, y, C("ibushi", 6))
        cv.p(7, y, C("ibushi", 4))
        cv.p(24, y, C("ibushi", 3))
        cv.p(25, y, C("ibushi", 1))

    # Curved Amber-Glass High-Gravity Viewport (x=8..23, y=15..36)
    cv.box(8, 15, 23, 36, C("kuro", 1), C("orange", 2))
    for y in range(16, 36):
        for x in range(9, 23):
            # Radial high-gravity amber field glow inside pod
            dist_c = abs(x - 15.5)
            if y in (20, 26, 31):
                # Glowing downward gravity-wave rings!
                col = C("orange", 5 if dist_c < 4.5 else 4)
            elif y >= 33:
                # Internal weighted floor plate
                col = C("cha", 3 if (x + y) % 2 == 0 else 2)
            elif dist_c < 2.8:
                col = C("orange", 4 if y < 28 else 5)
            elif dist_c < 5.2:
                col = C("orange", 3)
            else:
                col = C("orange", 1 if x > 18 else 2)
            cv.p(x, y, col)

    # Crisp diagonal glass specular highlight
    for d in range(6):
        cv.p(10 + d, 17 + d, C("orange", 5))
        if d < 4:
            cv.p(10 + d, 18 + d, C("white", 6))

    # Reinforced Vertical Hatch Mullion & Heavy Locking Wheel Clamps
    cv.vline(8, 16, 35, C("ibushi", 5))
    cv.vline(23, 16, 35, C("ibushi", 2))
    for ly in (20, 30):
        cv.rect(21, ly, 24, ly + 2, C("ibushi", 5))
        cv.p(22, ly + 1, C("kuro", 1))
        cv.p(21, ly, C("white", 6))

    # --- Heavy Octagonal Base Plinth & Hazard Step (x=4..27, y=38..44) ---
    cv.box(4, 38, 27, 44, C("kuro", 0), C("ibushi", 3))
    cv.hline(5, 26, 39, C("ibushi", 6))  # 3/4 top step edge
    # Caution chevron stripe along front step (amber + gunmetal, ZERO text)
    for x in range(7, 25):
        cv.p(x, 41, C("orange", 4) if (x + 1) % 3 != 0 else C("kuro", 1))
        cv.p(x, 42, C("orange", 3) if x % 3 != 0 else C("kuro", 1))

    return cv


# ==============================================================================
# 9. hg-f18-in-heavy-weight-rack (3x2 = 48x32, low_furniture)
#    "초중량 마강석 덤벨 랙"
# ==============================================================================
def build_heavy_weight_rack() -> Canvas:
    cv = Canvas(48, 32)
    draw_contact_shadow(cv, 3, 26, 46, 30)

    # --- Left & Center: Heavy Steel 2-Tier A-Frame Strength Rack (x=3..35, y=6..28) ---
    # Rear & Front A-frame steel legs at left (x=4..7) and right of rack (x=32..35)
    for lx in (4, 32):
        # Rubber floor foot pads
        cv.rect(lx - 1, 26, lx + 3, 28, C("kuro", 0))
        cv.hline(lx, lx + 2, 26, C("ibushi", 4))
        for y in range(8, 27):
            cv.p(lx, y, C("kuro", 0))
            cv.p(lx + 1, y, C("ibushi", 5 if lx == 4 else 4))
            cv.p(lx + 2, y, C("ibushi", 2))

    # Upper Tier Shelf Rail (y=10..13) & Lower Tier Shelf Rail (y=19..22)
    for sy in (10, 19):
        cv.box(5, sy, 34, sy + 3, C("kuro", 0), C("steel", 2))
        cv.hline(6, 33, sy + 1, C("steel", 5))  # 3/4 top lip of dumbbell cradle

    # Helper to draw an oversized gunmetal mana-iron hex dumbbell pair
    def draw_dumbbell(cx: int, sy: int, heavy: bool = False) -> None:
        hw = 2 if heavy else 1
        # Left hex mana-iron head
        cv.box(cx - 2 - (1 if heavy else 0), sy - 3, cx - 1, sy + 2, C("kuro", 0), C("ibushi", 3))
        cv.p(cx - 2, sy - 2, C("ibushi", 6))
        cv.p(cx - 2, sy, C("glass", 5))  # glowing cyan mana-ore vein inlay!
        # Knurled chrome handle bar visible in 3/4
        cv.hline(cx, cx + hw, sy - 1, C("steel", 6))
        cv.hline(cx, cx + hw, sy, C("steel", 3))
        # Right hex mana-iron head
        cv.box(cx + hw + 1, sy - 3, cx + hw + 2 + (1 if heavy else 0), sy + 2, C("kuro", 0), C("ibushi", 2))
        cv.p(cx + hw + 1, sy - 2, C("ibushi", 5))
        cv.p(cx + hw + 1, sy, C("glass", 5))

    # Tier 1: 4 graduated awakened-hunter mana dumbbells (x=7..31, y=9)
    for dx in (9, 15, 22, 29):
        draw_dumbbell(dx, 9, heavy=False)

    # Tier 2: 3 massive super-heavy S-rank mana-iron dumbbells (x=8..30, y=18)
    for dx in (9, 18, 27):
        draw_dumbbell(dx, 18, heavy=True)

    # --- Right Side: Olympic Mana-Iron Plate Tree Pegs (x=36..45, y=7..28) ---
    # Heavy base T-bar + upright column
    cv.rect(36, 26, 45, 28, C("kuro", 0))
    cv.hline(37, 44, 26, C("ibushi", 4))
    cv.box(39, 7, 42, 26, C("kuro", 0), C("ibushi", 4))
    cv.vline(40, 8, 25, C("ibushi", 6))

    # Stacked Olympic Bumper Plates on upper & lower pegs (3/4 circular plates)
    for py, radius, accent in ((12, 4, C("blue", 4)), (21, 5, C("orange", 4))):
        for y in range(py - radius, py + radius + 1):
            for x in range(40 - radius, 41 + radius + 1):
                d = ((x - 40.5) / radius) ** 2 + ((y - py) / (radius * 0.92)) ** 2
                if d <= 1.05:
                    if d > 0.78:
                        cv.p(x, y, C("kuro", 0))
                    elif d < 0.18:
                        cv.p(x, y, C("steel", 6))  # chrome hub collar
                    elif 0.35 <= d <= 0.56:
                        cv.p(x, y, accent)         # weight class color ring (ZERO numbers!)
                    else:
                        cv.p(x, y, C("ibushi", 5 if (x < 41 and y < py) else 2))

    return cv


# ==============================================================================
# 10. hg-f18-in-neon-pub-bar (4x2 = 64x32, low_furniture)
#     "뱅가드 헌터 펍 바 카운터"
# ==============================================================================
def build_neon_pub_bar() -> Canvas:
    cv = Canvas(64, 32)
    draw_contact_shadow(cv, 3, 25, 61, 29)

    # --- Dark Oak & Brass Mercenary Lounge Bar Counter (x=2..61, y=8..26) ---
    # 3/4 Polished Dark Oak Bar Top (x=2..61, y=8..15)
    cv.box(2, 8, 61, 15, C("darkwood", 0), C("darkwood", 4))
    for y in range(9, 15):
        for x in range(3, 61):
            grain = 1 if (hnoise(x // 3, y, 19) % 4 == 0) else 0
            if y == 9:
                cv.p(x, y, C("floorwood", 3))
            elif y == 14:
                # Warm Brushed Brass Chicago Bar Rail Molding!
                cv.p(x, y, C("cha", 6 if x % 6 != 0 else 7))
            else:
                cv.p(x, y, C("darkwood", 4 + grain if x < 48 else 3 + grain))

    # Recessed bartending speed-rail mat along back inner edge (x=6..57, y=10..12)
    cv.rect(6, 10, 57, 11, C("darkwood", 2))

    # --- Front Paneled Bar Fascia with Under-Counter Neon Strip (x=3..60, y=15..26) ---
    cv.box(3, 15, 60, 26, C("darkwood", 0), C("darkwood", 2))
    # Glowing Cyan & Amber Under-Counter Neon Accent Strip at y=16!
    for x in range(5, 59):
        if x in (19, 39):
            cv.p(x, 16, C("cha", 5))
        elif 20 <= x <= 38:
            cv.p(x, 16, C("orange", 5 if x % 2 == 0 else 4))
        else:
            cv.p(x, 16, C("glass", 6 if x % 2 == 0 else 5))

    # 3 Recessed Wainscot Oak Coffers + Brass Foot Rail at y=24
    for bx0, bx1 in ((6, 18), (21, 42), (45, 57)):
        cv.box(bx0, 18, bx1, 23, C("darkwood", 1), C("darkwood", 3))
        cv.hline(bx0 + 1, bx1 - 1, 19, C("wood", 4))
    # Center hunter shield brass emblem (pure geometric shield, ZERO text)
    cv.box(30, 19, 33, 22, C("cha", 5), C("cha", 6))
    cv.hline(4, 59, 24, C("cha", 5))  # brass foot rail running across bar front
    cv.hline(4, 59, 25, C("darkwood", 0))

    # --- Bar Countertop Props: Glowing Amber/Cyan Tap Towers, Shaker Set & Glasses ---
    # Left: Twin Glowing Draft Tap Tower (x=10..17, y=2..11) — Cyan Mana Ale & Amber Mead
    cv.rect(11, 9, 16, 11, C("cha", 5))  # brass drip tray & collar
    cv.vline(12, 4, 9, C("cha", 6))
    cv.vline(15, 4, 9, C("cha", 5))
    cv.hline(11, 16, 4, C("cha", 7))
    # Glowing tap handles
    cv.vline(12, 1, 3, C("glass", 6))
    cv.vline(15, 1, 3, C("orange", 5))
    # Spouts
    cv.p(11, 6, C("steel", 6))
    cv.p(14, 6, C("steel", 6))

    # Center: Stainless Cocktail Shaker, Jigger & Cut-Crystal Glasses (x=26..38, y=4..12)
    # Cocktail shaker (x=27..29, y=4..11)
    cv.p(28, 4, C("white", 6))
    cv.box(27, 5, 29, 11, C("steel", 1), C("steel", 5))
    cv.vline(27, 6, 10, C("white", 6))
    cv.hline(27, 29, 8, C("cha", 5))
    # Brass jigger (x=31, y=9..11)
    cv.p(31, 9, C("cha", 7))
    cv.p(31, 10, C("cha", 5))
    # Two glowing lounge glasses (cyan tonic & amber whiskey on rocks)
    cv.rect(34, 8, 35, 11, C("glass", 5))
    cv.p(34, 8, C("white", 6))
    cv.rect(37, 8, 38, 11, C("orange", 4))
    cv.p(37, 8, C("white", 6))

    # Right: Second Glowing Tap Tower / Elixir Dispenser Carafe (x=46..53, y=3..11)
    cv.box(47, 5, 51, 11, C("cha", 3), C("glass", 4))
    cv.hline(48, 50, 4, C("cha", 6))
    cv.hline(48, 50, 7, C("glass", 6))
    cv.hline(48, 50, 9, C("teal", 4))
    cv.p(48, 6, C("white", 6))

    # --- 3 Tufted Burgundy Leather Barstools Tucked in Front (y=19..30) ---
    for sx in (12, 31, 50):
        draw_contact_shadow(cv, sx - 3, 28, sx + 4, 31)
        # Central steel column + brass footring
        cv.vline(sx, 23, 29, C("steel", 4))
        cv.vline(sx + 1, 23, 29, C("steel", 1))
        cv.hline(sx - 2, sx + 3, 27, C("cha", 5))
        cv.hline(sx - 2, sx + 3, 29, C("kuro", 1))
        # Round Burgundy Leather Seat Cushion (x=sx-3..sx+4, y=19..23)
        for y in range(19, 24):
            for x in range(sx - 3, sx + 5):
                if (x in (sx - 3, sx + 4)) and (y in (19, 23)):
                    continue
                if y == 19 or y == 23 or x in (sx - 3, sx + 4):
                    cv.p(x, y, C("brick", 0))
                elif y == 20:
                    cv.p(x, y, C("red", 3 if x < sx + 2 else 2))
                elif y == 22:
                    cv.p(x, y, C("cha", 5))  # brass tack trim!
                else:
                    cv.p(x, y, C("brick", 3 if x != sx else 1))

    return cv


# ==============================================================================
# 11. hg-f18-in-smuggler-crate-table (3x2 = 48x32, low_furniture)
#     "블랙마켓 밀수품 거래 탁자"
# ==============================================================================
def build_smuggler_crate_table() -> Canvas:
    cv = Canvas(48, 32)
    draw_contact_shadow(cv, 4, 25, 45, 30)

    # --- Reinforced Dark Smuggler Crate Table (x=4..43, y=9..28) ---
    # 3/4 Top Planked Crate Surface (x=4..43, y=9..17)
    cv.box(4, 9, 43, 17, C("darkwood", 0), C("wood", 3))
    for y in range(10, 17):
        plank_seam = y in (12, 15)
        for x in range(5, 43):
            if plank_seam:
                cv.p(x, y, C("darkwood", 1))
            else:
                n = hnoise(x // 2, y, 71) % 3
                cv.p(x, y, C("wood", 4 if (y == 10 or n == 0) else 3))

    # Heavy Gunmetal Steel Corner Brackets & Rivets on Top Rim
    for bx0, bx1 in ((4, 8), (39, 43)):
        for by in (9, 16):
            cv.rect(bx0, by, bx1, by + 1, C("ibushi", 2))
            cv.p(bx0 + 1, by, C("ibushi", 6))
            cv.p(bx1 - 1, by, C("ibushi", 5))

    # Front Crate Body with Cross-Braced Slats & Iron Straps (x=5..42, y=17..28)
    cv.box(5, 17, 42, 28, C("darkwood", 0), C("darkwood", 2))
    # Vertical steel reinforcement straps
    for sx in (6, 23, 24, 41):
        cv.vline(sx, 17, 28, C("ibushi", 3 if sx in (6, 23) else 1))
        for ry in (19, 23, 26):
            cv.p(sx, ry, C("ibushi", 6))
    # Recessed crate bays with diagonal wood cross-bracing
    for px0, px1 in ((8, 21), (26, 39)):
        cv.box(px0, 19, px1, 26, C("darkwood", 1), C("darkwood", 2))
        for i in range(px1 - px0 - 1):
            y_diag = 19 + (i * 6) // max(1, (px1 - px0 - 2))
            cv.p(px0 + 1 + i, y_diag, C("wood", 3))
            cv.p(px0 + 1 + i, 26 - (y_diag - 19), C("wood", 2))

    # --- Top Left: Opened Velvet Weapon Case with Gleaming Rune Dagger (x=7..22, y=4..15) ---
    # Raised open lid at back (x=8..21, y=4..9)
    cv.box(8, 4, 21, 9, C("darkwood", 0), C("brick", 2))
    cv.hline(9, 20, 5, C("red", 3))  # plush crimson-burgundy velvet lid lining
    cv.p(10, 4, C("cha", 6))         # brass corner clasp
    cv.p(19, 4, C("cha", 6))
    # Lower velvet weapon tray (x=7..22, y=9..15)
    cv.box(7, 9, 22, 15, C("darkwood", 0), C("brick", 1))
    cv.rect(8, 10, 21, 14, C("red", 1))
    # Gleaming Mythic Rune Dagger nestled inside velvet (x=9..20, y=11..13)
    cv.hline(9, 11, 12, C("cha", 6))      # gold pommel & leather grip
    cv.vline(12, 10, 14, C("cha", 7))     # crossguard
    cv.hline(13, 19, 12, C("white", 6))   # razor platinum blade
    cv.hline(14, 20, 11, C("glass", 6))   # cyan rune edge gleam!

    # --- Top Center: Stacked Gold Coin Piles & Bullion Bar (x=24..31, y=8..15) ---
    # Stack 1 (tall)
    for cy in range(9, 15):
        cv.hline(25, 27, cy, C("cha", 6 if cy % 2 == 0 else 5))
    cv.hline(25, 27, 9, C("cha", 7))
    # Stack 2 (medium)
    for cy in range(11, 15):
        cv.hline(28, 30, cy, C("orange", 5 if cy == 11 else 4))
    # Loose gleaming gold coins
    cv.hline(24, 25, 15, C("cha", 7))
    cv.p(31, 14, C("cha", 6))

    # --- Top Right: Faceted Glowing Purple/Amethyst Monster Core on Velvet Cushion (x=33..41, y=4..15) ---
    # Small dark-steel containment ring pad (x=33..41, y=12..15)
    cv.box(33, 12, 41, 15, C("kuro", 0), C("ibushi", 2))
    cv.hline(34, 40, 12, C("ibushi", 5))
    # Faceted Amethyst-Crimson-Violet Monster Core Crystal (`red[0..1]`/`pink[2..5]`/`navy[3..5]`)
    core_rows = [
        (4, 37, 37),
        (5, 36, 38),
        (6, 35, 39),
        (7, 34, 40),
        (8, 34, 40),
        (9, 34, 40),
        (10, 35, 39),
        (11, 35, 39),
        (12, 36, 38),
    ]
    for y, x0, x1 in core_rows:
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 12):
                cv.p(x, y, C("red", 0))  # deep dark plum-violet crystal contour
            elif x <= 36 and y <= 8:
                cv.p(x, y, C("pink", 4 if (x + y) % 2 == 0 else 5))
            elif x == 37 and 6 <= y <= 9:
                cv.p(x, y, C("navy", 5))  # arcane violet-indigo inner facet
            elif x >= 38:
                cv.p(x, y, C("pink", 2 if y < 10 else 1))
            else:
                cv.p(x, y, C("pink", 3))
    cv.p(36, 6, C("white", 6))  # razor crystal specular spark
    cv.p(35, 7, C("pink", 5))

    return cv


# ==============================================================================
# 12. hg-f18-in-bounty-poster-wall (3x2 = 48x32, wall_mounted, hang=True)
#     "수배 마수·레이드 의뢰 게시판" — Pure geometric lines & monster icons, ZERO text!
# ==============================================================================
def build_bounty_poster_wall() -> Canvas:
    cv = Canvas(48, 32)
    # Wall-mounted notice board: subtle bottom wall drop-ledge only (no floor shadow)
    cv.hline(3, 45, 29, C("kuro", 1))

    # --- Overhead Brushed Steel Gallery Lamp Bar (x=10..37, y=1..3) ---
    cv.box(10, 1, 37, 3, C("kuro", 0), C("ibushi", 5))
    cv.hline(12, 35, 3, C("white", 6))

    # --- Heavy Riveted Gunmetal & Cork Guild Notice Board Frame (x=2..45, y=3..28) ---
    cv.box(2, 3, 45, 28, C("kuro", 0), C("ibushi", 3))
    cv.hline(3, 44, 4, C("ibushi", 6))  # 3/4 top bezel highlight
    cv.vline(3, 4, 27, C("ibushi", 5))
    cv.vline(44, 4, 27, C("ibushi", 2))
    cv.hline(3, 44, 27, C("ibushi", 4))  # marker/pin ledge at bottom

    # Corner steel gussets & rivets
    for rx, ry in ((4, 5), (43, 5), (4, 26), (43, 26)):
        cv.p(rx, ry, C("white", 6))

    # Textured Warm Cork Backing (x=5..42, y=6..25)
    for y in range(6, 26):
        for x in range(5, 43):
            idx = 2 + (hnoise(x, y, 53) % 3)  # earth[2..4] warm natural cork
            if y == 6:
                idx = 1  # top inner frame shadow cast onto cork!
            cv.p(x, y, C("earth", idx))

    # --- Poster 1 (Left Large, x=7..18, y=8..23): Horned Boss Monster Silhouette + Crimson Ribbon ---
    cv.rect(8, 9, 19, 24, C("soil", 1))  # paper drop shadow on cork
    cv.box(7, 8, 18, 23, C("cedar", 2), C("cedar", 6))
    cv.hline(8, 17, 9, C("red", 3))      # top danger header bar (pure bar, ZERO letters!)
    cv.p(12, 8, C("red", 4))             # red pushpin
    cv.p(13, 8, C("white", 6))
    # Framed Horned Behemoth Silhouette (x=9..16, y=11..18)
    cv.rect(9, 11, 16, 18, C("cedar", 4))
    # Horns + monster skull silhouette + twin glowing eyes
    cv.p(9, 12, C("kuro", 0))
    cv.p(16, 12, C("kuro", 0))
    cv.hline(10, 15, 13, C("kuro", 0))
    cv.rect(10, 14, 15, 17, C("kuro", 0))
    cv.p(11, 15, C("orange", 5))         # glowing monster eyes
    cv.p(14, 15, C("orange", 5))
    # Pure solid geometric ruled bars below portrait (ZERO glyphs/text!)
    cv.hline(9, 14, 20, C("cedar", 2))
    cv.hline(9, 12, 21, C("cedar", 3))
    # Gold/red wax rank ribbon at bottom-right corner of poster
    cv.rect(15, 20, 17, 22, C("red", 3))
    cv.p(16, 20, C("cha", 7))
    cv.p(15, 23, C("red", 2))
    cv.p(17, 23, C("red", 2))

    # --- Poster 2 (Top-Center, x=20..29, y=7..16): Blue Gate Portal Icon + Blue Pin ---
    cv.rect(21, 8, 30, 17, C("soil", 1))
    cv.box(20, 7, 29, 16, C("coolwhite", 2), C("white", 5))
    cv.p(24, 7, C("blue", 4))            # blue pushpin
    cv.p(25, 7, C("white", 6))
    # Swirling blue gate diamond icon
    cv.rect(23, 9, 26, 12, C("navy", 1))
    cv.hline(24, 25, 10, C("glass", 6))
    cv.hline(24, 25, 11, C("blue", 4))
    cv.hline(22, 27, 14, C("coolwhite", 2))

    # --- Poster 3 (Bottom-Center, x=21..30, y=17..25): Parchment Note with Gold Ribbon ---
    cv.rect(22, 18, 31, 25, C("soil", 1))
    cv.box(21, 17, 30, 24, C("cedar", 2), C("cedar", 5))
    cv.p(25, 17, C("red", 4))            # red pushpin
    cv.hline(23, 28, 19, C("cedar", 2))
    cv.hline(23, 26, 21, C("cedar", 2))
    cv.rect(28, 21, 29, 23, C("cha", 6)) # gold rank ribbon

    # --- Poster 4 (Right Tall, x=32..41, y=8..23): Wyvern Silhouette + Sapphire Rank Ribbon ---
    cv.rect(33, 9, 42, 24, C("soil", 1))
    cv.box(32, 8, 41, 23, C("cedar", 2), C("cream", 6))
    cv.hline(33, 40, 9, C("blue", 3))    # sapphire raid header stripe
    cv.p(36, 8, C("blue", 5))            # blue pushpin
    # Winged wyvern/drake silhouette (x=34..39, y=11..16)
    cv.p(34, 12, C("navy", 0))
    cv.p(39, 12, C("navy", 0))
    cv.hline(34, 39, 13, C("navy", 0))
    cv.hline(35, 38, 14, C("navy", 0))
    cv.hline(36, 37, 12, C("navy", 0))
    cv.hline(36, 37, 15, C("navy", 0))
    # Solid ruled line + twin blue ribbon tails
    cv.hline(34, 37, 19, C("coolwhite", 2))
    cv.rect(38, 18, 40, 20, C("blue", 4))
    cv.p(39, 18, C("glass", 6))
    cv.p(38, 21, C("blue", 3))
    cv.p(40, 21, C("blue", 3))

    return cv


# ==============================================================================
# 13. hg-f18-in-leather-booth-set (3x2 = 48x32, low_furniture)
#     "용병 라운지 가죽 부스석"
# ==============================================================================
def build_leather_booth_set() -> Canvas:
    cv = Canvas(48, 32)
    draw_contact_shadow(cv, 2, 26, 17, 30)
    draw_contact_shadow(cv, 31, 26, 46, 30)
    draw_contact_shadow(cv, 16, 26, 32, 30)

    # Helper for Left & Right Facing Tufted Dark-Crimson/Burgundy Leather Booth Sofas
    def draw_booth_sofa(x0: int, x1: int, facing_right: bool) -> None:
        # Dark walnut plinth base (y=25..28)
        cv.box(x0, 25, x1, 28, C("darkwood", 0), C("darkwood", 3))
        cv.hline(x0 + 1, x1 - 1, 26, C("wood", 4))

        if facing_right:
            # High tufted backrest on outer left (x0..x0+5, y=5..25), seat extending right (x0+5..x1, y=16..25)
            bx0, bx1 = x0, x0 + 5
            sx0, sx1 = x0 + 5, x1
        else:
            bx0, bx1 = x1 - 5, x1
            sx0, sx1 = x0, x1 - 5

        # Walnut wood top rail crowning the booth back
        cv.box(bx0, 5, bx1, 7, C("darkwood", 0), C("wood", 4))
        cv.hline(bx0 + 1, bx1 - 1, 5, C("floorwood", 3))

        # Diamond-tufted dark-crimson/burgundy leather backrest (y=7..24)
        cv.box(bx0, 7, bx1, 25, C("red", 0), C("red", 2))
        for y in range(8, 24):
            for x in range(bx0 + 1, bx1):
                tuft = ((x + y) % 3 == 0)
                if tuft:
                    cv.p(x, y, C("red", 0))  # deep button-tuft dimple
                elif (x == bx0 + 1 and facing_right) or (y < 11):
                    cv.p(x, y, C("red", 3))
                else:
                    cv.p(x, y, C("brick", 3 if y < 18 else 2))

        # Plush Burgundy Seat Cushion (sx0..sx1, y=16..25)
        cv.box(sx0, 16, sx1, 25, C("red", 0), C("red", 2))
        cv.hline(sx0 + 1, sx1 - 1, 17, C("red", 3))  # sunlit top of leather seat
        cv.hline(sx0 + 1, sx1 - 1, 18, C("brick", 4))
        cv.hline(sx0 + 1, sx1 - 1, 21, C("red", 1))  # front cushion welt seam
        cv.hline(sx0 + 1, sx1 - 1, 24, C("cha", 5))  # brass nailhead trim

        # Front armrest bolster (y=13..17)
        ax0, ax1 = (x0 + 1, x1 - 2) if facing_right else (x0 + 2, x1 - 1)
        cv.box(ax0, 14, ax1, 17, C("red", 0), C("brick", 3))
        cv.hline(ax0 + 1, ax1 - 1, 15, C("red", 3))

    draw_booth_sofa(2, 16, facing_right=True)
    draw_booth_sofa(31, 45, facing_right=False)

    # --- Center: Low Walnut Drink Table with Two Frosted Ale Mugs (x=15..32, y=10..28) ---
    # Trestle pedestal legs & stretcher bar (y=19..28)
    cv.rect(22, 19, 25, 27, C("darkwood", 2))
    cv.vline(23, 19, 26, C("wood", 4))
    cv.box(18, 26, 29, 28, C("darkwood", 0), C("darkwood", 3))
    cv.hline(19, 28, 26, C("cha", 5))  # brass pedestal collar

    # 3/4 Polished Walnut Tabletop with Inlaid Brass Rim (x=15..32, y=11..19)
    cv.box(15, 11, 32, 19, C("darkwood", 0), C("darkwood", 4))
    for y in range(12, 18):
        for x in range(16, 32):
            if y == 12:
                cv.p(x, y, C("floorwood", 3))
            else:
                cv.p(x, y, C("wood", 3 if (x + y) % 5 == 0 else 2))
    cv.hline(16, 31, 18, C("cha", 5))

    # Frosted Mug 1 (left, x=18..21, y=8..14): Cold Golden Draft with White Foam Head
    cv.p(17, 10, C("glass", 5))  # mug handle
    cv.p(17, 11, C("glass", 5))
    cv.rect(18, 9, 20, 13, C("orange", 4))
    cv.hline(18, 20, 8, C("white", 6))   # frothy foam head
    cv.hline(18, 20, 9, C("coolwhite", 5))
    cv.vline(18, 10, 12, C("orange", 5))
    cv.hline(18, 20, 13, C("glass", 5))  # heavy frosted glass bottom

    # Frosted Mug 2 (right, x=26..29, y=9..15): Chilled Amber Stout + Brass Coaster
    cv.hline(25, 29, 15, C("cha", 5))
    cv.p(29, 11, C("glass", 5))  # mug handle
    cv.p(29, 12, C("glass", 5))
    cv.rect(26, 10, 28, 14, C("orange", 3))
    cv.hline(26, 28, 9, C("white", 6))
    cv.vline(26, 10, 13, C("orange", 5))
    cv.hline(26, 28, 14, C("glass", 5))

    return cv


# ==============================================================================
# 14. hg-f18-in-hunter-bunk-pod (3x3 = 48x48, tall_furniture)
#     "공격대 대기실 2층 수면 벙크"
# ==============================================================================
def build_hunter_bunk_pod() -> Canvas:
    cv = Canvas(48, 48)
    draw_contact_shadow(cv, 3, 42, 45, 46)

    # --- 3/4 Top Armored Steel Pod Canopy Roof (x=3..44, y=2..9) ---
    cv.box(3, 2, 44, 9, C("kuro", 0), C("ibushi", 4))
    cv.hline(4, 43, 3, C("ibushi", 6))
    for y in range(4, 8):
        for x in range(5, 43):
            cv.p(x, y, C("ibushi", 5 if x < 30 else 4))
    # Recessed tactical gear tray / vent ribs on roof deck
    for rx in (10, 18, 26, 34):
        cv.vline(rx, 4, 7, C("ibushi", 2))
    cv.hline(4, 43, 8, C("ibushi", 6))

    # --- Main 2-Tier Armored Steel & Dark-Wood Bunk Frame (x=3..44, y=9..44) ---
    cv.box(3, 9, 44, 44, C("kuro", 0), C("darkwood", 1))
    # Left & Center-Right Heavy Steel Structural Uprights (x=3..6, x=35..37, x=42..44)
    for px0, px1, hi in ((3, 6, 5), (35, 37, 5), (42, 44, 3)):
        cv.rect(px0, 9, px1, 44, C("ibushi", 2))
        cv.vline(px0 + 1, 9, 43, C("ibushi", hi))
        cv.vline(px0, 9, 44, C("kuro", 0))

    # Helper to draw Upper Bunk Alcove (y=10..24) & Lower Bunk Alcove (y=26..40)
    def draw_bunk_tier(y0: int, curtain_x1: int) -> None:
        # Interior dark-wood paneled sleeping alcove (x=7..34, y=y0..y0+11)
        cv.rect(7, y0, 34, y0 + 11, C("darkwood", 1))
        cv.hline(7, 34, y0, C("kuro", 0))
        # Warm-amber & cyan reading sconce inside headboard alcove (x=9..12, y=y0+2..y0+4)
        cv.box(9, y0 + 2, 13, y0 + 4, C("ibushi", 2), C("orange", 5))
        cv.p(11, y0 + 3, C("white", 6))
        # Soft light falloff on back wall
        cv.hline(9, 14, y0 + 5, C("wood", 3))

        # Crisp White Pillow + Navy/Slate Hunter Blanket Mattress (y=y0+6..y0+11)
        # Pillow at left (x=8..14, y=y0+5..y0+8)
        cv.box(8, y0 + 5, 14, y0 + 8, C("coolwhite", 2), C("white", 6))
        cv.hline(9, 13, y0 + 6, C("white", 6))
        # Quilted Navy Blanket & White Sheet Fold (x=14..34, y=y0+6..y0+10)
        cv.vline(15, y0 + 6, y0 + 10, C("white", 5))
        for y in range(y0 + 6, y0 + 11):
            for x in range(16, 35):
                cv.p(x, y, C("navy", 4 if y == y0 + 6 else (3 if (x + y) % 4 != 0 else 2)))

        # Half-Drawn Tactical Privacy Curtain on Right Side of Alcove (`teal`/`navy` pleated)
        cv.hline(7, 34, y0 + 1, C("steel", 4))  # curtain track rod
        for x in range(curtain_x1, 35):
            pleat = (x - curtain_x1) % 3
            col = C("teal", 3 if pleat == 0 else (2 if pleat == 1 else 1))
            for y in range(y0 + 2, y0 + 11):
                cv.p(x, y, C("glass", 4) if y == y0 + 5 else col)

        # Dark-Wood & Brushed Steel Bunk Side Rail Guard (x=7..34, y=y0+11..y0+14)
        cv.box(6, y0 + 11, 35, y0 + 14, C("darkwood", 0), C("darkwood", 3))
        cv.hline(7, 34, y0 + 12, C("wood", 4))
        # Glowing cyan pod occupancy LED on rail
        cv.hline(9, 12, y0 + 13, C("glass", 5))

    draw_bunk_tier(10, curtain_x1=24)  # Upper bunk (curtain half-drawn)
    draw_bunk_tier(26, curtain_x1=27)  # Lower bunk (wider view of bed & reading light)

    # Under-bed armored boot/gear drawers at bottom (x=7..34, y=41..43)
    for dx0, dx1 in ((8, 20), (22, 34)):
        cv.box(dx0, 41, dx1, 43, C("kuro", 0), C("ibushi", 2))
        cv.hline(dx0 + 4, dx1 - 4, 42, C("steel", 5))

    # --- Right Bay: Integrated Steel Side Ladder & Locker Niche (x=37..42, y=10..43) ---
    cv.rect(37, 10, 42, 43, C("darkwood", 1))
    # Twin vertical chrome ladder rails (x=37 & x=42) + non-slip rungs
    cv.vline(37, 10, 43, C("steel", 6))
    cv.vline(42, 10, 43, C("steel", 5))
    for ry in range(13, 42, 5):
        cv.hline(38, 41, ry, C("steel", 6))
        cv.hline(38, 41, ry + 1, C("kuro", 1))

    return cv


# ==============================================================================
# 15. hg-f18-in-gun-relic-cabinet (2x3 = 32x48, tall_furniture)
#     "마공학 총기·단검 보관장"
# ==============================================================================
def build_gun_relic_cabinet() -> Canvas:
    cv = Canvas(32, 48)
    draw_contact_shadow(cv, 4, 43, 29, 46)

    # --- 3/4 Top Gunmetal Vault Crown (x=4..27, y=2..8) ---
    cv.box(5, 2, 26, 7, C("kuro", 0), C("ibushi", 4))
    cv.hline(6, 25, 3, C("ibushi", 6))
    cv.hline(6, 25, 4, C("ibushi", 5))
    # Top security beacon strip (cool sapphire/cyan)
    cv.rect(12, 4, 19, 5, C("navy", 2))
    cv.hline(14, 17, 4, C("glass", 6))

    # --- Heavy Armored Gunmetal Cabinet Body (x=4..27, y=7..44) ---
    cv.box(4, 7, 27, 44, C("kuro", 0), C("ibushi", 2))
    cv.vline(5, 8, 43, C("ibushi", 5))   # sunlit left bevel
    cv.vline(26, 8, 43, C("ibushi", 1))  # shaded right return
    cv.hline(5, 26, 8, C("ibushi", 5))

    # --- Double Wire-Glass Display Doors (Left x=6..15, Right x=16..25, y=10..35) ---
    for dx0, dx1 in ((6, 15), (16, 25)):
        cv.box(dx0, 10, dx1, 35, C("kuro", 0), C("ibushi", 3))
        # Dark velvet/slate pegboard interior behind wire-glass (x=dx0+1..dx1-1, y=11..34)
        for y in range(11, 35):
            for x in range(dx0 + 1, dx1):
                # Subtle diamond security wire-mesh pattern on glass
                mesh = ((x + y) % 6 == 0)
                cv.p(x, y, C("glass", 2) if mesh else C("tile", 0))
        # Top interior LED wash
        cv.hline(dx0 + 1, dx1 - 1, 11, C("glass", 5))

    # --- Left Door Interior: Two Vertical Mana-Rifles Racked Upright (x=8..13, y=13..33) ---
    for rx in (8, 12):
        # Barrel + suppressor tip
        cv.vline(rx + 1, 13, 21, C("steel", 5))
        cv.p(rx + 1, 13, C("white", 6))
        # Glowing cyan mana-rail core + optic scope
        cv.vline(rx + 1, 20, 25, C("glass", 6))
        cv.vline(rx, 21, 24, C("ibushi", 4))
        # Dark tactical stock resting in bottom rack notch (y=26..33)
        cv.rect(rx, 26, rx + 1, 32, C("darkwood", 4 if rx == 8 else 3))
        cv.p(rx, 33, C("ibushi", 5))
    # Horizontal barrel rest bar
    cv.hline(7, 14, 18, C("ibushi", 4))

    # --- Right Door Interior: Rune Pistols (top) & Combat Knives (bottom) (x=17..24) ---
    # Twin Rune Pistols on upper peg hooks (y=14..21)
    for py in (14, 19):
        cv.hline(18, 23, py, C("steel", 6))      # slide
        cv.hline(19, 22, py + 1, C("glass", 6))  # glowing cyan rune barrel channel
        cv.vline(18, py + 1, py + 2, C("darkwood", 4))  # grip
    # Divider shelf at y=23
    cv.hline(17, 24, 23, C("ibushi", 4))
    # Three Combat Relic Daggers / Knives hanging vertically (x=18, 21, 23, y=25..33)
    for kx, glow in ((18, C("glass", 6)), (21, C("white", 6)), (23, C("orange", 5))):
        cv.p(kx, 25, C("cha", 6))             # pommel
        cv.vline(kx, 26, 27, C("darkwood", 3))
        cv.hline(kx - 1, kx + 1, 28, C("cha", 5))  # guard
        cv.vline(kx, 29, 32, C("steel", 6))
        cv.p(kx, 30, glow)

    # Diagonal wire-glass glint + Center Biometric/Mana Lock Escutcheon (x=14..17, y=20..25)
    cv.p(8, 15, C("glass", 6))
    cv.p(9, 16, C("glass", 5))
    cv.box(14, 20, 17, 25, C("kuro", 0), C("ibushi", 5))
    cv.p(15, 21, C("glass", 6))
    cv.p(16, 21, C("green", 4))
    cv.hline(15, 16, 23, C("kuro", 1))

    # --- Lower Reinforced Ammo & Relic Drawer (x=6..25, y=37..42) ---
    cv.box(6, 37, 25, 42, C("kuro", 0), C("ibushi", 3))
    cv.hline(7, 24, 38, C("ibushi", 5))
    cv.hline(12, 19, 40, C("steel", 6))  # recessed steel drawer pull

    return cv


# ==============================================================================
# 16. hg-f18-in-slate-runner-rug (4x2 = 64x32, ground_deco, place="ground")
#     "길드 복도 네이비 금장 러너" — Flat walkable woven slate & gold runner, ZERO text!
# ==============================================================================
def build_slate_runner_rug() -> Canvas:
    cv = Canvas(64, 32)
    # Flat walkable runner spanning x=1..62, y=3..28 with left/right woven fringes

    # Left & Right Short Woven Gold/Cream Fringes (x=1..2 and x=61..62, even rows)
    for y in range(4, 28):
        if y % 2 == 0:
            cv.hline(1, 2, y, C("cha", 5 if y % 4 == 0 else 4))
            cv.hline(61, 62, y, C("cha", 4 if y % 4 == 0 else 3))
        else:
            cv.p(2, y, C("kawara", 2))
            cv.p(61, y, C("kawara", 1))

    # Main Woven Runner Body (x=3..60, y=3..28)
    for y in range(3, 29):
        for x in range(3, 61):
            weave = (x + y) % 2
            # Outer dark-slate selvedge edge
            if x in (3, 60) or y in (3, 28):
                col = C("kawara", 2 if (y == 3 or x == 3) else 1)
            # Outer Gold Trim Band (2px inset: x in 5..6 or 57..58, y in 5..6 or 25..26)
            elif x in (5, 58) or y in (5, 26):
                col = C("cha", 5 if weave == 0 else 4)
            elif (x in (6, 57) or y in (6, 25)) and ((x + y) % 3 == 0):
                # Subtle stepped gold meander tooth
                col = C("cha", 4)
            elif x in (4, 59) or y in (4, 27) or x in (7, 56) or y in (7, 24):
                col = C("navy", 1)
            else:
                # Deep woven navy-slate field
                col = C("navy", 2 if ((x // 2 + y) % 3 != 0) else 1)
            cv.p(x, y, col)

    # 3 Linked Geometric Guild Diamond Medallions along Center Axis (cx = 17, 31.5, 46; cy = 15.5)
    # Horizontal gold connecting spine
    for x in range(10, 54):
        cv.p(x, 15, C("tile", 3))
        cv.p(x, 16, C("tile", 2))

    for mcx, rad in ((16.5, 5.5), (31.5, 6.5), (46.5, 5.5)):
        for y in range(8, 24):
            for x in range(int(mcx - 8), int(mcx + 9)):
                md = abs(x - mcx) + abs(y - 15.5)
                if rad - 1.0 <= md <= rad + 0.2:
                    cv.p(x, y, C("cha", 5 if (x + y < mcx + 16) else 4))
                elif md < rad - 1.0:
                    if md <= 1.6:
                        cv.p(x, y, C("cha", 6 if md < 0.8 else 5))
                    else:
                        cv.p(x, y, C("tile", 3 if (x + y) % 2 == 0 else 2))

    return cv


# ==============================================================================
# Sprite Registry & Exact V30 Metadata
# ==============================================================================
BUILDERS: list[tuple[str, Callable[[], Canvas], tuple[int, int], bool]] = [
    ("hg-f18-in-mana-iv-ward-bed.png", build_mana_iv_ward_bed, (32, 48), True),
    ("hg-f18-in-centrifuge-potion-bench.png", build_centrifuge_potion_bench, (48, 32), True),
    ("hg-f18-in-elixir-storage-fridge.png", build_elixir_storage_fridge, (32, 48), True),
    ("hg-f18-in-nurse-triage-desk.png", build_nurse_triage_desk, (48, 32), True),
    ("hg-f18-in-privacy-curtain-screen.png", build_privacy_curtain_screen, (48, 32), True),
    ("hg-f18-in-bio-scan-gantry.png", build_bio_scan_gantry, (48, 32), True),
    ("hg-f18-in-sparring-ring-mat.png", build_sparring_ring_mat, (64, 64), False),
    ("hg-f18-in-gravity-chamber-pod.png", build_gravity_chamber_pod, (32, 48), False),
    ("hg-f18-in-heavy-weight-rack.png", build_heavy_weight_rack, (48, 32), False),
    ("hg-f18-in-neon-pub-bar.png", build_neon_pub_bar, (64, 32), False),
    ("hg-f18-in-smuggler-crate-table.png", build_smuggler_crate_table, (48, 32), False),
    ("hg-f18-in-bounty-poster-wall.png", build_bounty_poster_wall, (48, 32), False),
    ("hg-f18-in-leather-booth-set.png", build_leather_booth_set, (48, 32), False),
    ("hg-f18-in-hunter-bunk-pod.png", build_hunter_bunk_pod, (48, 48), False),
    ("hg-f18-in-gun-relic-cabinet.png", build_gun_relic_cabinet, (32, 48), False),
    ("hg-f18-in-slate-runner-rug.png", build_slate_runner_rug, (64, 32), False),
]

METADATA_V30: list[dict[str, object]] = [
    {
        "id": "hg-f18-in-mana-iv-ward-bed",
        "name": "이능력 회복 마나 수액 병상",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "medical-ward",
            "hospital-bed",
            "mana-iv",
            "vital-monitor",
            "recovery",
        ],
        "description": "순백 베개와 민트·틸 항마 담요, 강철 안전 난간을 갖추고 시안·에메랄드 마나 수액 팩이 걸린 폴대와 바이탈 모니터가 곁들여진 헌터 회복 병상.",
    },
    {
        "id": "hg-f18-in-centrifuge-potion-bench",
        "name": "엘릭서 원심분리 연금 실험대",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "elixir-lab",
            "centrifuge",
            "potion-flasks",
            "pipette",
            "cleanroom",
        ],
        "description": "투명 돔 바이오 마나 원심분리기와 와이어 랙에 꽂힌 시안·골드·에메랄드 발광 포션 플라스크, 정밀 피펫 거치대를 갖춘 클린룸 연금 실험대.",
    },
    {
        "id": "hg-f18-in-elixir-storage-fridge",
        "name": "고순도 포션 냉장 보관고",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "elixir-lab",
            "medical-ward",
            "chiller",
            "fridge",
            "potion-vials",
        ],
        "description": "이중 유리문 너머 냉기 안개 속에 청색·에메랄드 고순도 엘릭서 바이알이 단정히 진열된 의료용 마나 포션 냉장 보관고.",
    },
    {
        "id": "hg-f18-in-nurse-triage-desk",
        "name": "헌터 병동 간호 스테이션",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "medical-ward",
            "triage",
            "reception-desk",
            "emerald-cross",
            "nurse-station",
        ],
        "description": "화이트·틸 곡면 카운터 정면에 선명한 에메랄드 그린 십자 엠블럼을 새기고 상판에 듀얼 차트 모니터와 구급함을 비치한 헌터 병동 간호 스테이션.",
    },
    {
        "id": "hg-f18-in-privacy-curtain-screen",
        "name": "병동 접이식 항마 가림막",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "medical-ward",
            "privacy-screen",
            "curtain",
            "partition",
            "casters",
        ],
        "description": "브러시드 스틸 바퀴 프레임 사이에 시안 항마 직조 띠가 들어간 민트·틸 주름 커튼을 펼친 3단 접이식 병동 가림막.",
    },
    {
        "id": "hg-f18-in-bio-scan-gantry",
        "name": "마력 침식 정밀 스캔 갠트리",
        "type": "tall_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "medical-ward",
            "scanner",
            "mri-gantry",
            "bio-mana",
            "diagnostics",
        ],
        "description": "시안 진단 마나 링이 점등된 원통형 정밀 스캔 갠트리와 전동 레일 위로 슬라이딩되는 틸 쿠션 환자 베드를 결합한 마력 침식 스캐너.",
    },
    {
        "id": "hg-f18-in-sparring-ring-mat",
        "name": "아카데미 대련장 충격흡수 매트",
        "type": "ground_deco",
        "place": "ground",
        "w": 4,
        "h": 4,
        "tags": [
            "hunter-gate",
            "indoor",
            "sparring-gym",
            "mat",
            "ring",
            "ground",
            "training",
        ],
        "description": "네이비·슬레이트 고밀도 충격흡수 매트 위에 금장 팔각 테두리와 원형 대련 라인, 중앙 마름모 시작 표식을 상감한 보행 가능 대련장 매트.",
    },
    {
        "id": "hg-f18-in-gravity-chamber-pod",
        "name": "고배율 중력 단련 캡슐",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "sparring-gym",
            "gravity-pod",
            "training-chamber",
            "titanium",
            "amber-glass",
        ],
        "description": "강화 해치와 측면 마나 가압 코일이 장착된 원통형 티타늄·호박빛 내압 유리 고배율 중력 단련 캡슐.",
    },
    {
        "id": "hg-f18-in-heavy-weight-rack",
        "name": "초중량 마강석 덤벨 랙",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "sparring-gym",
            "weight-rack",
            "dumbbells",
            "mana-iron",
            "strength",
        ],
        "description": "각성 헌터용 초대형 시안 마강석 육각 덤벨 세트와 우측 올림픽 원판 거치봉을 결합한 강철 2단 중량 랙.",
    },
    {
        "id": "hg-f18-in-neon-pub-bar",
        "name": "뱅가드 헌터 펍 바 카운터",
        "type": "low_furniture",
        "w": 4,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "mercenary-pub",
            "bar-counter",
            "neon",
            "draft-tower",
            "barstools",
        ],
        "description": "시안·앰버 언더카운터 네온 라인과 황동 몰딩이 빛나는 다크 오크 바 카운터 위로 생맥주 탭 타워·칵테일 셰이커가 놓이고 가죽 바스툴 3개가 배치된 헌터 펍 바.",
    },
    {
        "id": "hg-f18-in-smuggler-crate-table",
        "name": "블랙마켓 밀수품 거래 탁자",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "mercenary-pub",
            "black-market",
            "crate-table",
            "weapon-case",
            "monster-core",
        ],
        "description": "철제 보강재가 박힌 밀수 나무 상자 탁자 위에 열린 벨벳 룬 단검 케이스와 금화 더미, 보랏빛 마수 코어 결정이 놓인 암거래 탁자.",
    },
    {
        "id": "hg-f18-in-bounty-poster-wall",
        "name": "수배 마수·레이드 의뢰 게시판",
        "type": "wall_mounted",
        "hang": True,
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "mercenary-pub",
            "wall-mounted",
            "hanging",
            "bounty-board",
            "quest-board",
        ],
        "description": "강철 프레임 코르크 보드 위에 뿔 달린 보스 마수·와이번 실루엣 전단과 적·청 압정, 등급 리본이 꽂힌 벽걸이 레이드 의뢰 게시판.",
    },
    {
        "id": "hg-f18-in-leather-booth-set",
        "name": "용병 라운지 가죽 부스석",
        "type": "low_furniture",
        "w": 3,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "mercenary-pub",
            "booth-seating",
            "leather-sofa",
            "lounge",
            "ale-mugs",
        ],
        "description": "다이아몬드 퀼팅 버건디 가죽 마주보기 부스 소파 사이에 성에 낀 생맥주 잔 두 개를 올린 호두나무 테이블을 배치한 용병 라운지 부스석.",
    },
    {
        "id": "hg-f18-in-hunter-bunk-pod",
        "name": "공격대 대기실 2층 수면 벙크",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "dormitory",
            "bunk-bed",
            "sleeping-pod",
            "raid-standby",
            "ladder",
        ],
        "description": "장갑 강철 기둥과 다크우드 프레임 안에 독서등·프라이버시 커튼·우측 사다리를 완비한 공격대 대기실 2층 수면 벙크.",
    },
    {
        "id": "hg-f18-in-gun-relic-cabinet",
        "name": "마공학 총기·단검 보관장",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": [
            "hunter-gate",
            "indoor",
            "armory",
            "gun-cabinet",
            "mana-rifle",
            "relic-dagger",
            "wire-glass",
        ],
        "description": "철망 강화유리 양문 건메탈 캐비닛 내부에 시안 마공학 소총과 룬 권총, 전투 단검을 잠금 보관한 무기고 보관장.",
    },
    {
        "id": "hg-f18-in-slate-runner-rug",
        "name": "길드 복도 네이비 금장 러너",
        "type": "ground_deco",
        "place": "ground",
        "w": 4,
        "h": 2,
        "tags": [
            "hunter-gate",
            "indoor",
            "hallway",
            "runner-rug",
            "carpet",
            "ground",
            "navy-gold",
        ],
        "description": "차분한 다크 슬레이트·네이비 직조 바탕에 금장 테두리와 기하학 마름모 문장 메달리온 3개, 양끝 술을 짠 보행 가능 길드 복도 러너.",
    },
]


def _count_red_family_pixels(path: Path, strict_no_warm: bool = False) -> int:
    im = Image.open(path).convert("RGBA")
    cnt = 0
    data = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    for r, g, b, a in data:
        if a == 255:
            if (r, g, b) in RED_FAMILY_RGB:
                cnt += 1
            elif strict_no_warm and (r > g + 8 and r > b + 8):
                cnt += 1
    return cnt


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_PIECES_DIR)
    ap.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    if len(BUILDERS) != 16 or len(METADATA_V30) != 16:
        raise RuntimeError("Expected exactly 16 builders and 16 metadata entries")

    # Stage inside meta_out.parent so os.replace is strictly atomic on the same filesystem
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v30_", dir=str(meta_out.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

        for idx, (filename, builder, expected_size, forbid_red) in enumerate(BUILDERS):
            cv = builder()
            if (cv.w, cv.h) != expected_size:
                raise RuntimeError(
                    f"{filename}: size {(cv.w, cv.h)} != expected {expected_size}"
                )
            meta = METADATA_V30[idx]
            if f"{meta['id']}.png" != filename:
                raise RuntimeError(f"ID mismatch: {meta['id']} vs {filename}")
            if (int(meta["w"]) * 16, int(meta["h"]) * 16) != expected_size:
                raise RuntimeError(f"Grid w/h mismatch on {meta['id']}")

            stage_png = stage_dir / filename
            cv.save(stage_png)

            rep = verify_sprite(stage_png, allowed, forbid_pure_black=True)
            strict_warm = filename != "hg-f18-in-centrifuge-potion-bench.png"
            red_px = _count_red_family_pixels(stage_png, strict_no_warm=strict_warm) if forbid_red else 0
            if forbid_red and red_px != 0:
                raise RuntimeError(
                    f"{filename}: medical sprite has {red_px} red-family pixels (must be 0!)"
                )

            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:40s} {rep.width:2d}x{rep.height:<2d} "
                f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels} dl={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f}"
            )
            if not rep.ok:
                return 1
            staged_pngs.append((stage_png, out_dir / filename))

        stage_meta = stage_dir / "meta_v30.json"
        stage_meta.write_text(
            json.dumps(METADATA_V30, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        for src, dst in staged_pngs:
            os.replace(src, dst)
        os.replace(stage_meta, meta_out)

    # Final post-replace verification on all 16 live destination PNGs
    for filename, _, expected_size, forbid_red in BUILDERS:
        dst = out_dir / filename
        rep = verify_sprite(dst, allowed, forbid_pure_black=True)
        if not rep.ok or (rep.width, rep.height) != expected_size:
            raise RuntimeError(f"Post-replace verify failed for {dst}: {rep.errors}")
        if forbid_red and _count_red_family_pixels(
            dst, strict_no_warm=(filename != "hg-f18-in-centrifuge-potion-bench.png")
        ) != 0:
            raise RuntimeError(f"Post-replace red pixel check failed for {dst}")

    print(f"[DONE] Atomically replaced {len(staged_pngs)} PNGs -> {out_dir} and {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
