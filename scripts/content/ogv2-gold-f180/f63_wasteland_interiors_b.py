#!/usr/bin/env python3
"""F63 — Authentic object-gen-v2 Gold Standard Wasteland-Ruins Indoor Diner, Garage & Armory Furniture B.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `wasteland-ruins`:
  1. wl-f18-in-railcar-diner-booth.png   (4x3 = 64x48px, type: "furniture")
     Cracked crimson-vinyl and chrome retro wasteland diner booth table with
     ketchup/mustard bottles, tin plates and patched duct-tape cushions.
  2. wl-f18-in-diner-grill-counter.png   (5x3 = 80x48px, type: "furniture")
     Stainless and rusted railcar diner counter with sizzling flat-top grill,
     coffee percolator, chrome stools and bottle-cap cash register.
  3. wl-f18-in-engine-hoist-gantry.png   (4x4 = 64x64px, type: "furniture")
     Scrap-garage steel A-frame chain hoist suspending a V8 engine block over
     an oil drip-pan and rolling red tool chest.
  4. wl-f18-in-ammo-reloading-bench.png  (4x3 = 64x48px, type: "furniture")
     Survivor gunsmith reloading bench with cast-iron shell press, brass casings,
     powder funnel, gun vise and pegboard tools.
  5. wl-f18-in-weapon-cage-locker.png    (4x3 = 64x48px, type: "furniture")
     Padlocked welded diamond-mesh armory locker cabinet holding rifles, combat
     armor vest and olive ammo crates.
  6. wl-f18-in-jukebox-tube-amp.png      (2x3 = 32x48px, type: "furniture")
     Retrofitted pre-war arched neon-tube jukebox wired to a glowing vacuum-tube
     amplifier and horn speaker (zero text).

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/wasteland-ruins.json`
    (pv=0, av=0, #000000=0).
  - ZERO letters, digits, or text glyphs anywhere (pure geometric ribs, neon
    tubes, hazard chevrons, rivets, and tactile wasteland props).
  - Material-colored [0] ramp contours (`red[0]`, `maple[0]`, `steel[0]`,
    `kuro[0]`, `wood[0]`, `darkwood[0]`, `midori[0]`, `cha[0]`).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "wasteland-ruins" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic rust/vinyl/wood texture."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around wasteland-ruins.json returning exact opaque RGBA colors."""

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
        """Grounded 2-tone bunker-slate contact shadow with beveled outer corners."""
        c_deep = pal.c("asphalt", 0)
        c_soft = pal.c("pavement", 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                is_edge = (x == x0 or x == x1 or y == y0 or y == y1)
                self.px(x, y, c_soft if is_edge else c_deep, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. wl-f18-in-railcar-diner-booth.png (4x3 = 64x48px, furniture)
#    Cracked crimson-vinyl and chrome retro wasteland diner booth table with
#    ketchup/mustard bottles, tin plates and patched duct-tape cushions.
# ===========================================================================


def _draw_booth_benches(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Left and right facing 3/4 channel-tufted crimson vinyl benches with duct-tape patches."""
    # Grounded shadows under left bench, center chrome pedestal, and right bench
    cv.drop_shadow(2, 39, 22, 45, pal)
    cv.drop_shadow(24, 41, 40, 46, pal)
    cv.drop_shadow(42, 39, 61, 45, pal)

    # --- LEFT BOOTH BENCH (`x=3..20, y=5..43`) ---
    # Rounded chrome & rusted steel side support shell (`x=3..11, y=5..42`)
    cv.rect(3, 7, 11, 42, pal.c("maple", 0))
    cv.rect(4, 5, 11, 8, pal.c("steel", 0))
    cv.hline(5, 10, 5, pal.c("steel", 5))
    cv.px(5, 5, pal.c("white", 6))
    cv.vline(3, 8, 41, pal.c("steel", 0))
    cv.vline(4, 7, 41, pal.c("steel", 4))
    cv.vline(5, 7, 25, pal.c("steel", 6))
    for ry in (9, 15, 21, 29, 35):
        cv.px(4, ry, pal.c("white", 6))  # chrome side-molding rivets

    # Left bench high backrest 3/4 top crest (`x=6..11, y=6..7`) + inner tufted face (`x=6..12, y=8..23`)
    cv.hline(6, 11, 6, pal.c("red", 4))
    cv.hline(6, 11, 7, pal.c("cream", 5))  # retro white vinyl piping along backrest crest!
    for y in range(8, 23):
        rib = (y - 8) % 5
        for x in range(6, 13):
            if x == 12:
                col = pal.c("maple", 0)
            elif rib == 0:
                col = pal.c("maple", 1)
            elif rib == 1:
                col = pal.c("red", 4) if x < 10 else pal.c("red", 3)
            elif rib in (2, 3):
                col = pal.c("red", 3) if dhash(x, y, 11) > 45 else pal.c("brick", 3)
            else:
                col = pal.c("maple", 2)
            cv.px(x, y, col)

    # Backrest torn vinyl gash exposing foam + diagonal silver duct-tape patch (`x=6..11, y=12..18`)
    cv.line(7, 13, 10, 17, pal.c("darkwood", 0))
    cv.px(8, 14, pal.c("yellow", 4))
    cv.px(9, 15, pal.c("yellow", 3))
    cv.line(6, 16, 11, 13, pal.c("kinari", 4))
    cv.line(6, 17, 11, 14, pal.c("kinari", 3))
    cv.px(8, 15, pal.c("white", 5))

    # Left bench generous 3/4 horizontal seat cushion (`x=6..20, y=22..32`)
    cv.rect(6, 22, 20, 32, pal.c("maple", 0))
    for y in range(23, 31):
        tuft = (y - 23) % 4
        for x in range(6, 20):
            if tuft == 0:
                col = pal.c("maple", 1)
            elif x >= 17:
                col = pal.c("red", 4)  # sunlit rounded cushion nose
            elif tuft == 1:
                col = pal.c("red", 3)
            else:
                col = pal.c("brick", 3) if dhash(x, y, 19) < 75 else pal.c("maple", 3)
            cv.px(x, y, col)
    # Crisp cream-white vinyl piping seam around seat cushion edge
    cv.vline(19, 23, 30, pal.c("cream", 5))
    cv.hline(6, 19, 31, pal.c("cream", 4))

    # Horizontal duct-tape repair strip over split seat seam (`x=11..17, y=25..28`)
    cv.px(13, 25, pal.c("yellow", 4))
    cv.rect(11, 26, 16, 27, pal.c("kinari", 3))
    cv.hline(11, 16, 26, pal.c("kinari", 5))
    cv.px(11, 27, pal.c("steel", 2))

    # Left bench front vinyl apron (`y=32..36`) & weathered steel kickplate (`y=37..42`)
    cv.rect(5, 32, 19, 36, pal.c("maple", 2))
    cv.hline(5, 19, 32, pal.c("red", 3))
    cv.hline(5, 19, 35, pal.c("maple", 1))
    cv.hline(5, 19, 36, pal.c("maple", 0))
    cv.outline_rect(4, 37, 19, 42, pal.c("steel", 0))
    for y in range(38, 42):
        for x in range(5, 19):
            h = dhash(x, y, 23)
            if y == 38:
                col = pal.c("steel", 4)
            elif h < 50:
                col = pal.c("aka", 3)
            else:
                col = pal.c("steel", 2) if h > 120 else pal.c("steel", 1)
            cv.px(x, y, col)

    # --- RIGHT BOOTH BENCH (`x=43..60, y=5..43`) ---
    # Seat cushion top plane (`x=43..57, y=22..32`) drawn before overhanging backrest
    cv.rect(43, 22, 57, 32, pal.c("maple", 0))
    for y in range(23, 31):
        tuft = (y - 23) % 4
        for x in range(44, 58):
            if tuft == 0:
                col = pal.c("maple", 1)
            elif x <= 46:
                col = pal.c("red", 4)
            elif tuft == 1:
                col = pal.c("red", 3)
            else:
                col = pal.c("maple", 3) if dhash(x, y, 31) > 65 else pal.c("brick", 2)
            cv.px(x, y, col)
    cv.vline(44, 23, 30, pal.c("cream", 5))
    cv.hline(44, 57, 31, pal.c("cream", 3))

    # Torn vinyl seat patch with X-crossed silver duct tape (`x=46..52, y=24..29`)
    cv.rect(48, 25, 50, 28, pal.c("darkwood", 0))
    cv.px(49, 26, pal.c("yellow", 4))
    cv.px(49, 27, pal.c("yellow", 3))
    cv.line(46, 24, 52, 29, pal.c("kinari", 4))
    cv.line(47, 24, 52, 28, pal.c("kinari", 2))
    cv.line(46, 29, 52, 24, pal.c("kinari", 3))
    cv.px(49, 26, pal.c("white", 5))

    # Right bench high channel-tufted backrest (`x=51..60, y=5..42`)
    cv.rect(51, 6, 60, 42, pal.c("maple", 0))
    cv.rect(52, 5, 59, 8, pal.c("steel", 0))
    cv.hline(53, 58, 5, pal.c("steel", 5))
    cv.hline(52, 57, 6, pal.c("red", 4))
    cv.hline(52, 57, 7, pal.c("cream", 4))
    for y in range(8, 28):
        rib = (y - 8) % 5
        for x in range(52, 58):
            if rib == 0:
                col = pal.c("maple", 1)
            elif rib == 1:
                col = pal.c("red", 3)
            elif rib in (2, 3):
                col = pal.c("maple", 3) if dhash(x, y, 37) > 60 else pal.c("brick", 3)
            else:
                col = pal.c("maple", 1)
            cv.px(x, y, col)
    # Outer chrome side molding (`x=58..60`)
    cv.vline(58, 7, 41, pal.c("steel", 4))
    cv.vline(59, 7, 41, pal.c("steel", 2))
    cv.vline(60, 8, 41, pal.c("steel", 0))
    for ry in (10, 16, 22, 30, 36):
        cv.px(58, ry, pal.c("steel", 6))

    # Right bench front cushion skirt & rusted kickplate (`x=44..59, y=32..42`)
    cv.rect(44, 32, 58, 36, pal.c("maple", 2))
    cv.hline(44, 58, 32, pal.c("red", 3))
    cv.hline(44, 58, 36, pal.c("maple", 0))
    cv.outline_rect(44, 37, 59, 42, pal.c("steel", 0))
    for y in range(38, 42):
        for x in range(45, 59):
            h = dhash(x, y, 41)
            col = pal.c("steel", 3) if y == 38 else (pal.c("aka", 2) if h < 60 else pal.c("steel", 1))
            cv.px(x, y, col)


def _draw_booth_table_and_condiments(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Central chrome-trimmed Formica booth table, trumpet pedestal, tin plates & condiment caddy."""
    # --- Central Cast-Iron & Chrome Trumpet Pedestal (`x=25..38, y=30..44`) ---
    cv.fill_ellipse(31.5, 42.5, 6.8, 2.3, pal.c("steel", 0))
    cv.fill_ellipse(31.5, 42.0, 5.8, 1.8, pal.c("steel", 3))
    cv.hline(28, 34, 41, pal.c("steel", 5))
    cv.px(27, 42, pal.c("aka", 3))
    cv.px(36, 42, pal.c("aka", 3))
    for y in range(30, 42):
        cv.px(29, y, pal.c("steel", 0))
        cv.px(30, y, pal.c("steel", 5))
        cv.px(31, y, pal.c("white", 6) if y % 2 == 0 else pal.c("steel", 6))
        cv.px(32, y, pal.c("steel", 3))
        cv.px(33, y, pal.c("steel", 1))
        cv.px(34, y, pal.c("steel", 0))

    # --- Generous 3/4 Retro Cream-Laminate Tabletop (`x=17..46, y=12..29`) ---
    cv.rect(18, 12, 45, 29, pal.c("steel", 0))
    cv.rect(17, 13, 46, 28, pal.c("steel", 0))

    # Clean retro cream Formica surface with subtle edge bevel & scorched corner
    for y in range(13, 27):
        for x in range(18, 46):
            if (x in (18, 45)) and (y in (13, 26)):
                continue
            h = dhash(x, y, 53)
            if y == 13 or x == 18:
                col = pal.c("white", 6)
            elif x >= 42 and y >= 23:
                # Chipped / cigarette-scorched Formica corner exposing wood core
                col = pal.c("wood", 2) if (x + y) % 2 == 0 else pal.c("cha", 4)
            elif y >= 25 or x >= 44:
                col = pal.c("cream", 4)
            elif y < 19 and x < 35:
                col = pal.c("cream", 6)
            else:
                col = pal.c("cream", 5)
            cv.px(x, y, col)
    # Delicate sparse retro turquoise boomerang micro-flecks in open areas only
    for fx, fy in ((20, 15), (25, 24), (32, 21), (34, 24), (40, 14)):
        cv.px(fx, fy, pal.c("teal", 4))

    # Fluted stainless-chrome bullnose front apron (`x=18..45, y=27..29`)
    for x in range(18, 46):
        rib = x % 3
        cv.px(x, 27, pal.c("white", 6) if rib == 0 else pal.c("steel", 5))
        cv.px(x, 28, pal.c("steel", 4) if rib == 0 else pal.c("steel", 2))
        cv.px(x, 29, pal.c("steel", 0))

    # --- Rear Chrome Napkin Dispenser & Squeeze Condiment Caddy (`x=25..38, y=9..18`) ---
    cv.rect(25, 14, 38, 18, pal.c("steel", 1))
    cv.hline(25, 38, 17, pal.c("steel", 5))
    # Brushed-chrome napkin dispenser on caddy left (`x=25..28, y=11..16`)
    cv.rect(25, 11, 28, 16, pal.c("steel", 4))
    cv.vline(25, 11, 16, pal.c("steel", 6))
    cv.rect(26, 12, 27, 15, pal.c("white", 6))  # folded white paper napkins

    # Red squeeze Ketchup bottle (`x=29..31, y=9..16`)
    cv.rect(29, 12, 31, 16, pal.c("red", 3))
    cv.vline(29, 12, 16, pal.c("red", 4))
    cv.vline(31, 12, 16, pal.c("maple", 1))
    cv.hline(29, 31, 14, pal.c("cream", 6))     # clean wraparound band (zero text!)
    cv.hline(29, 31, 11, pal.c("white", 5))
    cv.px(30, 9, pal.c("white", 6))
    cv.px(30, 10, pal.c("red", 4))

    # Golden-yellow squeeze Mustard bottle (`x=33..35, y=10..16`)
    cv.rect(33, 12, 35, 16, pal.c("cha", 6))
    cv.vline(33, 12, 16, pal.c("cha", 7))
    cv.vline(35, 12, 16, pal.c("cha", 4))
    cv.hline(33, 35, 14, pal.c("yellow", 5))
    cv.px(34, 10, pal.c("yellow", 5))
    cv.px(34, 11, pal.c("cha", 7))

    # Glass salt shaker (`x=36..37, y=13..16`)
    cv.rect(36, 14, 37, 16, pal.c("glass", 5))
    cv.hline(36, 37, 13, pal.c("steel", 6))

    # --- Left & Right Tin Plates + Turquoise Diner Coffee Mug ---
    # Left dented tin plate (`x=20..27, y=18..24`) with wasteland steak & fries
    cv.fill_ellipse(23.5, 21.3, 3.9, 2.6, pal.c("steel", 1))
    cv.fill_ellipse(23.5, 20.9, 3.3, 2.1, pal.c("steel", 5))
    cv.fill_ellipse(23.5, 21.0, 2.3, 1.4, pal.c("steel", 2))
    cv.rect(22, 20, 24, 21, pal.c("cha", 3))
    cv.px(22, 20, pal.c("aka", 5))
    cv.px(25, 20, pal.c("cha", 7))  # crispy fries
    cv.px(25, 21, pal.c("red", 4))  # ketchup dip
    cv.vline(19, 19, 23, pal.c("steel", 3))  # tin fork

    # Right tin plate (`x=34..41, y=19..25`) + chipped turquoise ceramic coffee mug (`x=41..44, y=14..18`)
    cv.fill_ellipse(37.5, 22.0, 3.7, 2.5, pal.c("steel", 1))
    cv.fill_ellipse(37.5, 21.6, 3.1, 2.0, pal.c("steel", 5))
    cv.fill_ellipse(37.5, 21.7, 2.1, 1.3, pal.c("steel", 2))
    cv.rect(36, 21, 38, 22, pal.c("aka", 4))
    cv.px(39, 21, pal.c("cream", 6))
    # Turquoise coffee mug with dark roast inside
    cv.outline_rect(40, 14, 43, 18, pal.c("teal", 0))
    cv.rect(41, 15, 42, 17, pal.c("teal", 4))
    cv.vline(41, 15, 17, pal.c("teal", 5))
    cv.hline(41, 42, 14, pal.c("cream", 5))
    cv.px(41, 15, pal.c("darkwood", 0))
    cv.px(44, 15, pal.c("teal", 3))
    cv.px(44, 16, pal.c("teal", 1))


def build_railcar_diner_booth(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_booth_benches(cv, pal)
    _draw_booth_table_and_condiments(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. wl-f18-in-diner-grill-counter.png (5x3 = 80x48px, furniture)
#    Stainless and rusted railcar diner counter with sizzling flat-top grill,
#    coffee percolator, chrome stools and bottle-cap cash register.
# ===========================================================================


def _draw_railcar_counter_body(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Stainless & rusted railcar diner counter body, top deck, flat-top grill, percolator & register."""
    # Main counter contact shadow (`x=3..77, y=35..40`) + 3 foreground stool shadows (`y=41..46`)
    cv.drop_shadow(3, 35, 77, 40, pal)
    for sx in (16, 40, 63):
        cv.drop_shadow(sx - 6, 41, sx + 7, 46, pal)

    # --- 3/4 Brushed Stainless Counter Top Deck (`x=4..75, y=10..25`) ---
    cv.rect(4, 10, 75, 25, pal.c("steel", 0))
    for y in range(11, 24):
        for x in range(5, 75):
            sheen = (x + y * 2) % 13
            if y == 11:
                col = pal.c("white", 5)
            elif sheen in (0, 1):
                col = pal.c("steel", 6)  # crisp diagonal brushed-stainless specular band
            elif y < 17:
                col = pal.c("steel", 5)
            else:
                col = pal.c("steel", 4)
            cv.px(x, y, col)
    # Subtle rust wear spot near right edge only (`x=72..74, y=21..23`)
    cv.px(73, 22, pal.c("cha", 4))
    cv.px(74, 22, pal.c("aka", 3))
    # Chrome bullnose front lip (`y=24..25`)
    cv.hline(5, 74, 24, pal.c("white", 6))
    cv.hline(4, 75, 25, pal.c("steel", 2))

    # --- Front Fluted Stainless & Rusted Railcar Apron (`x=4..75, y=26..38`) ---
    cv.rect(4, 26, 75, 38, pal.c("steel", 0))
    # Pre-war turquoise enamel trim band (`y=26..28`) broken by weathered oxidation chips
    for x in range(5, 75):
        h = dhash(x, 27, 79)
        if (25 <= x <= 31) or (50 <= x <= 54):
            cv.px(x, 26, pal.c("aka", 3))
            cv.px(x, 27, pal.c("cha", 3))
        else:
            cv.px(x, 26, pal.c("teal", 4) if h > 40 else pal.c("teal", 2))
            cv.px(x, 27, pal.c("teal", 2))
        cv.px(x, 28, pal.c("steel", 1))

    # Horizontal ribbed stainless steel panelling (`y=29..35`) + riveted scrap-steel patch
    for y in range(29, 36):
        rib_bright = (y % 2 == 1)
        for x in range(5, 75):
            h = dhash(x, y, 83)
            if 45 <= x <= 56 and 29 <= y <= 35:
                if x in (45, 56) or y in (29, 35):
                    col = pal.c("cha", 1)
                elif (x in (47, 54)) and (y in (30, 34)):
                    col = pal.c("steel", 6)  # bright steel repair rivets
                else:
                    col = pal.c("aka", 3) if h < 115 else pal.c("cha", 3)
            elif h < 24:
                col = pal.c("aka", 2)
            else:
                col = pal.c("steel", 5) if rib_bright else pal.c("steel", 2)
            cv.px(x, y, col)
    # Recessed black rubber toe-kick (`y=36..38`)
    cv.rect(5, 36, 74, 37, pal.c("kuro", 1))
    cv.hline(4, 75, 38, pal.c("kuro", 0))

    # --- ZONE 1 (Left): Sizzling Flat-Top Cast-Iron Grill (`x=6..31, y=7..24`) ---
    cv.rect(6, 7, 31, 11, pal.c("steel", 0))
    cv.rect(7, 8, 30, 10, pal.c("steel", 5))
    cv.hline(7, 30, 8, pal.c("white", 6))
    cv.vline(6, 8, 22, pal.c("steel", 4))
    cv.vline(31, 8, 22, pal.c("steel", 2))

    # Seasoned dark cast-iron griddle surface (`x=7..30, y=11..21`)
    for y in range(11, 22):
        for x in range(7, 31):
            h = dhash(x, y, 89)
            col = pal.c("kuro", 2) if h < 85 else (pal.c("kuro", 3) if h > 220 else pal.c("kuro", 1))
            cv.px(x, y, col)

    # 3 sizzling burger patties (`x=9..19, y=13..19`) + rising steam wisps (`y=4..6`)
    for bx, by in ((10, 14), (15, 13), (12, 18)):
        cv.rect(bx, by, bx + 3, by + 2, pal.c("wood", 1))
        cv.hline(bx, bx + 2, by, pal.c("cha", 4))
        cv.px(bx + 1, by + 1, pal.c("aka", 4))
    for sx_w, sy_w in ((12, 5), (13, 4), (17, 6), (22, 5)):
        cv.px(sx_w, sy_w, pal.c("coolwhite", 4))

    # Sunny-side wasteland egg + sizzling bacon strips + metal turner spatula
    cv.fill_ellipse(22.5, 14.5, 2.2, 1.5, pal.c("white", 6))
    cv.px(22, 14, pal.c("aka", 6))
    cv.px(23, 14, pal.c("cha", 6))
    cv.line(25, 13, 28, 15, pal.c("red", 3))
    cv.line(25, 16, 28, 18, pal.c("red", 4))
    cv.rect(19, 18, 21, 19, pal.c("steel", 6))
    cv.line(22, 19, 25, 20, pal.c("wood", 3))
    for gx, gy in ((9, 12), (18, 12), (24, 11), (16, 17)):
        cv.px(gx, gy, pal.c("yellow", 5))

    # Front grease trough & 4 burner control knobs (`x=7..30, y=22..24`)
    cv.hline(7, 30, 22, pal.c("steel", 3))
    cv.hline(7, 30, 23, pal.c("kuro", 0))
    for kx in (9, 14, 21, 26):
        cv.rect(kx, 23, kx + 1, 24, pal.c("kuro", 1))
        cv.px(kx, 23, pal.c("red", 4))

    # --- ZONE 2 (Center): Glass Coffee Percolator & Pie Display Cloche (`x=34..54, y=5..22`) ---
    cv.rect(34, 16, 43, 22, pal.c("steel", 0))
    cv.rect(35, 17, 42, 21, pal.c("steel", 3))
    cv.hline(36, 41, 16, pal.c("aka", 5))  # glowing electric burner coil
    cv.px(36, 20, pal.c("red", 4))
    cv.px(38, 20, pal.c("green", 4))

    # Glass carafe percolator (`x=36..43, y=5..15`)
    cv.outline_rect(36, 8, 41, 15, pal.c("glass", 1))
    cv.rect(37, 9, 40, 11, pal.c("glass", 5))
    cv.px(37, 9, pal.c("white", 6))
    cv.rect(37, 12, 40, 15, pal.c("darkwood", 1))
    cv.hline(37, 40, 12, pal.c("cha", 4))
    cv.hline(36, 41, 7, pal.c("steel", 6))
    cv.px(38, 5, pal.c("glass", 6))
    cv.px(39, 6, pal.c("glass", 4))
    cv.vline(42, 9, 13, pal.c("kuro", 0))
    cv.px(43, 10, pal.c("kuro", 1))
    cv.px(43, 12, pal.c("kuro", 1))

    # Pedestal cake/pie stand with framed glass cloche dome (`x=45..54, y=12..22`)
    cv.hline(48, 51, 21, pal.c("steel", 1))
    cv.fill_ellipse(49.5, 19.0, 4.2, 2.0, pal.c("steel", 0))
    cv.fill_ellipse(49.5, 18.6, 3.5, 1.5, pal.c("white", 5))
    # Framed glass dome (`y=13..18`) enclosing golden berry pie wedge
    cv.fill_ellipse(49.5, 16.0, 3.6, 2.8, pal.c("glass", 1))
    cv.fill_ellipse(49.5, 16.0, 2.8, 2.1, pal.c("glass", 5))
    cv.hline(48, 51, 17, pal.c("cha", 6))
    cv.hline(48, 50, 16, pal.c("red", 3))
    cv.px(48, 14, pal.c("white", 6))
    cv.px(49, 12, pal.c("steel", 6))
    cv.px(50, 12, pal.c("steel", 3))

    # --- ZONE 3 (Right): Ornate Bottle-Cap Cash Register (`x=56..74, y=4..23`) ---
    cv.rect(57, 6, 72, 19, pal.c("cha", 0))
    # Top indicator flag window (`x=59..70, y=4..8`, pure color pips, ZERO text!)
    cv.outline_rect(59, 4, 70, 8, pal.c("cha", 1))
    cv.hline(60, 69, 4, pal.c("cha", 7))
    cv.rect(60, 5, 69, 7, pal.c("kuro", 0))
    for px_i, pcol in ((61, pal.c("white", 6)), (63, pal.c("cha", 7)), (66, pal.c("red", 4)), (68, pal.c("teal", 4))):
        cv.px(px_i, 6, pcol)

    # Sloped brass mechanical key bank with side filigree scrolls (`x=58..71, y=9..17`)
    for y in range(9, 18):
        for x in range(58, 72):
            if x == 58:
                col = pal.c("cha", 6)
            elif x == 71:
                col = pal.c("cha", 2)
            else:
                col = pal.c("cha", 4) if x < 65 else pal.c("cha", 3)
            cv.px(x, y, col)
    for ky in (10, 12, 14):
        for kx in range(60, 70, 2):
            kcol = pal.c("red", 4) if kx == 60 else (pal.c("teal", 4) if kx == 68 else pal.c("cream", 6))
            cv.px(kx, ky, kcol)
    # Side hand-crank (`x=73..74, y=10..15`)
    cv.vline(73, 11, 14, pal.c("steel", 4))
    cv.px(74, 10, pal.c("wood", 3))
    cv.px(74, 11, pal.c("cha", 6))

    # Open cash till drawer (`x=56..72, y=18..23`) brimming with red & brass bottle caps!
    cv.rect(56, 18, 72, 23, pal.c("cha", 0))
    cv.rect(57, 18, 71, 21, pal.c("kuro", 1))
    for div_x in (61, 66):
        cv.vline(div_x, 18, 21, pal.c("wood", 3))  # wooden coin-till dividers
    for cx_b in (58, 59, 62, 64, 67, 69):
        cv.px(cx_b, 19, pal.c("red", 4) if cx_b < 63 else pal.c("cha", 6))
        cv.px(cx_b + 1, 20, pal.c("red", 5) if cx_b % 3 == 0 else pal.c("cha", 7))
    cv.hline(57, 71, 22, pal.c("cha", 5))
    cv.px(64, 22, pal.c("white", 6))


def _draw_counter_chrome_stools(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Three bolted retro crimson-vinyl & chrome round diner stools in foreground."""
    for idx, sx in enumerate((16, 40, 63)):
        # Bolted chrome floor flange (`y=43..45`)
        cv.fill_ellipse(sx, 44.0, 4.2, 1.5, pal.c("steel", 0))
        cv.hline(sx - 3, sx + 3, 44, pal.c("steel", 3))
        cv.hline(sx - 2, sx + 2, 43, pal.c("steel", 5))
        cv.px(sx - 3, 44, pal.c("aka", 3))

        # Center chrome column (`y=35..43`) + circular footrest ring (`y=40`)
        for y in range(35, 44):
            cv.px(sx - 1, y, pal.c("steel", 5))
            cv.px(sx, y, pal.c("white", 6) if y % 2 == 0 else pal.c("steel", 6))
            cv.px(sx + 1, y, pal.c("steel", 1))
        cv.hline(sx - 3, sx + 3, 40, pal.c("steel", 4))
        cv.px(sx - 4, 40, pal.c("steel", 1))
        cv.px(sx + 4, 40, pal.c("steel", 1))

        # Round cushioned crimson-vinyl seat + ribbed chrome skirt (`y=29..35`)
        cv.fill_ellipse(sx, 33.0, 5.6, 2.8, pal.c("maple", 0))
        for x in range(sx - 5, sx + 6):
            if abs(x - sx) <= 4:
                cv.px(x, 34, pal.c("steel", 4) if (x % 2 == 0) else pal.c("steel", 2))
                cv.px(x, 33, pal.c("white", 5) if x < sx else pal.c("steel", 5))
        cv.fill_ellipse(sx, 31.0, 4.8, 2.0, pal.c("red", 3))
        cv.fill_ellipse(sx - 1.0, 30.5, 2.8, 1.1, pal.c("red", 4))
        cv.px(sx - 2, 30, pal.c("red", 5))

        # Middle stool (`idx == 1`) sports a grey duct-tape X-patch over split vinyl
        if idx == 1:
            cv.line(sx - 2, 30, sx + 2, 32, pal.c("kinari", 4))
            cv.line(sx - 1, 30, sx + 3, 32, pal.c("kinari", 2))
            cv.px(sx, 31, pal.c("white", 5))


def build_diner_grill_counter(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 48)
    _draw_railcar_counter_body(cv, pal)
    _draw_counter_chrome_stools(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. wl-f18-in-engine-hoist-gantry.png (4x4 = 64x64px, furniture)
#    Scrap-garage steel A-frame chain hoist suspending a V8 engine block over
#    an oil drip-pan and rolling red tool chest.
# ===========================================================================


def _draw_gantry_frame_and_drip_pan(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Scrap-garage steel A-frame gantry crane, caster skids, and waste-oil drip pan."""
    cv.drop_shadow(2, 47, 15, 60, pal)
    cv.drop_shadow(15, 48, 39, 59, pal)
    cv.drop_shadow(38, 47, 50, 59, pal)
    cv.drop_shadow(43, 52, 62, 62, pal)

    # --- Left & Right 3/4 Base Skid Rails + Heavy Iron Casters (`y=46..59`) ---
    for base_x in (4, 40):
        cv.rect(base_x, 48, base_x + 8, 55, pal.c("steel", 0))
        cv.rect(base_x + 1, 48, base_x + 7, 51, pal.c("steel", 4))
        cv.hline(base_x + 1, base_x + 7, 48, pal.c("steel", 6))
        cv.rect(base_x + 1, 52, base_x + 7, 54, pal.c("steel", 2))
        cv.rect(base_x + 2, 46, base_x + 6, 49, pal.c("aka", 3))
        cv.px(base_x + 3, 47, pal.c("steel", 5))
        cv.px(base_x + 5, 47, pal.c("steel", 5))
        for wy in (49, 55):
            wx = base_x + 1 if wy == 49 else base_x + 5
            cv.rect(wx, wy, wx + 3, wy + 3, pal.c("kuro", 0))
            cv.rect(wx + 1, wy + 1, wx + 2, wy + 2, pal.c("kuro", 3))
            cv.px(wx + 1, wy + 1, pal.c("steel", 5))

    # --- Waste-Oil Drip Pan Underneath Engine (`x=16..37, y=46..57`) ---
    cv.rect(16, 46, 37, 56, pal.c("steel", 0))
    cv.outline_rect(17, 47, 36, 54, pal.c("steel", 4))
    cv.hline(17, 36, 47, pal.c("steel", 6))
    cv.hline(17, 36, 55, pal.c("steel", 2))
    # Glossy pitch-dark motor oil pool (`x=18..35, y=48..53`) + concentric ripple ring
    for y in range(48, 54):
        for x in range(18, 36):
            d = math.hypot((x - 26.5) / 1.4, y - 50.5)
            if 1.6 <= d <= 2.6:
                col = pal.c("teal", 1) if (x + y) % 2 == 0 else pal.c("glass", 1)
            elif d < 1.6:
                col = pal.c("ink", 0)
            else:
                col = pal.c("ink", 0) if dhash(x, y, 101) > 45 else pal.c("kuro", 1)
            cv.px(x, y, col)
    cv.px(24, 49, pal.c("glass", 4))
    cv.px(25, 49, pal.c("teal", 3))
    # Red oil-stained shop rag + stray hex nut in pan corner
    cv.rect(17, 53, 20, 55, pal.c("red", 2))
    cv.px(18, 53, pal.c("red", 4))
    cv.px(19, 56, pal.c("maple", 1))
    cv.px(34, 52, pal.c("steel", 5))

    # --- Left & Right A-Frame Steel Upright Legs (`y=9..48`) ---
    for side, top_x, bot_f, bot_b in (("L", 7, 5, 11), ("R", 43, 41, 47)):
        for y in range(10, 48):
            t = (y - 10) / 38.0
            bx = int(round((top_x + 2) * (1 - t) + bot_b * t))
            cv.px(bx - 1, y, pal.c("steel", 0))
            cv.px(bx, y, pal.c("steel", 2))
            cv.px(bx + 1, y, pal.c("steel", 0))
        for y in range(10, 49):
            t = (y - 10) / 38.0
            fx = int(round(top_x * (1 - t) + bot_f * t))
            cv.px(fx - 1, y, pal.c("steel", 0))
            cv.px(fx, y, pal.c("steel", 5) if side == "L" else pal.c("steel", 4))
            cv.px(fx + 1, y, pal.c("aka", 3) if dhash(fx, y, 107) < 45 else pal.c("steel", 3))
            cv.px(fx + 2, y, pal.c("steel", 0))
        x_l = min(bot_f, top_x) + 1
        x_r = max(bot_b, top_x + 2)
        cv.rect(x_l, 31, x_r, 33, pal.c("steel", 1))
        cv.hline(x_l, x_r, 31, pal.c("steel", 4))

    # --- Top Overhead I-Beam Cross-Girder (`x=3..50, y=3..11`) ---
    cv.rect(3, 3, 50, 11, pal.c("steel", 0))
    for y in range(4, 7):
        for x in range(4, 50):
            if x < 12 or x > 41:
                stripe = ((x + y) // 2) % 2 == 0
                col = pal.c("cha", 6) if stripe else pal.c("kuro", 1)
            else:
                h = dhash(x, y, 113)
                col = pal.c("cha", 6) if y == 4 else (pal.c("aka", 3) if h < 50 else pal.c("cha", 5))
            cv.px(x, y, col)
    cv.rect(4, 7, 49, 8, pal.c("steel", 1))
    cv.hline(4, 49, 9, pal.c("steel", 4))
    cv.hline(4, 49, 10, pal.c("steel", 2))
    for gx in (5, 41):
        cv.rect(gx, 10, gx + 6, 14, pal.c("steel", 2))
        cv.outline_rect(gx, 10, gx + 6, 14, pal.c("steel", 0))
        for rx_o in (1, 5):
            cv.px(gx + rx_o, 12, pal.c("white", 5))


def _draw_suspended_v8_and_tool_chest(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Geared chain hoist trolley, detailed V8 engine block, and rolling red tool chest."""
    # --- Chain Hoist Trolley & Slack Pull-Chain Loop (`x=22..34, y=6..29`) ---
    cv.rect(22, 6, 31, 13, pal.c("kuro", 0))
    cv.rect(23, 7, 30, 12, pal.c("aka", 4))
    cv.hline(23, 30, 7, pal.c("aka", 6))
    cv.px(24, 9, pal.c("steel", 6))
    cv.px(29, 9, pal.c("steel", 6))
    for cy in range(12, 27):
        cv.px(32 if cy % 2 == 0 else 33, cy, pal.c("steel", 4) if cy % 2 == 0 else pal.c("steel", 2))
    # Heavy center load chain + forged safety-latch hook (`x=26..27, y=13..20`)
    for cy in range(13, 19):
        cv.px(26, cy, pal.c("steel", 6) if cy % 2 == 0 else pal.c("steel", 1))
        cv.px(27, cy, pal.c("steel", 2) if cy % 2 == 0 else pal.c("steel", 5))
    cv.px(26, 18, pal.c("cha", 6))  # yellow-brass clevis hook pin
    cv.line(26, 18, 20, 22, pal.c("steel", 4))
    cv.line(27, 18, 33, 22, pal.c("steel", 4))

    # --- Suspended 3/4 V8 Engine Block (`x=16..37, y=18..42`) ---
    cv.rect(18, 21, 35, 39, pal.c("kuro", 0))
    cv.rect(21, 39, 32, 41, pal.c("kuro", 0))
    for y in range(24, 39):
        for x in range(20, 34):
            cv.px(x, y, pal.c("ibushi", 3) if x < 27 else pal.c("ibushi", 1))

    # Left & right crimson finned V8 valve covers (`x=17..23` and `x=30..36`, `y=21..30`) + spark plug boots
    cv.rect(17, 22, 23, 30, pal.c("maple", 0))
    cv.rect(18, 23, 22, 29, pal.c("red", 3))
    for fy in (24, 26, 28):
        cv.hline(18, 22, fy, pal.c("steel", 6))
        cv.px(17, fy + 1, pal.c("cha", 6))  # brass/ceramic spark plugs along left bank!
    cv.rect(30, 22, 36, 30, pal.c("maple", 0))
    cv.rect(31, 23, 35, 29, pal.c("red", 2))
    for fy in (24, 26, 28):
        cv.hline(31, 35, fy, pal.c("steel", 4))
        cv.px(36, fy + 1, pal.c("cha", 5))  # spark plugs along right bank!

    # Top chrome carburetor air cleaner (`x=23..30, y=18..24`) + distributor cap & brass fuel line
    cv.fill_ellipse(26.5, 21.0, 3.8, 2.5, pal.c("steel", 0))
    cv.fill_ellipse(26.5, 20.6, 3.0, 1.8, pal.c("steel", 6))
    cv.px(25, 20, pal.c("white", 6))
    cv.px(26, 20, pal.c("kuro", 1))
    cv.px(24, 24, pal.c("cha", 6))          # brass carburetor bowl
    cv.px(28, 24, pal.c("blue", 3))         # blue distributor cap feeding plug wires

    # Cast-iron 4-into-1 exhaust headers (`x=16..18` & `x=35..37`, `y=30..37`) + starter motor (`x=18..20`)
    for mx in (16, 36):
        cv.vline(mx, 30, 35, pal.c("aka", 3))
        cv.vline(mx + 1, 31, 36, pal.c("cha", 2))
    cv.rect(18, 35, 20, 38, pal.c("kuro", 2))  # starter motor cylinder

    # Front serpentine belt & 3 chrome pulleys (`x=22..32, y=30..39`) + falling oil drop (`y=43..44`)
    cv.fill_ellipse(26.5, 31.5, 2.2, 2.0, pal.c("steel", 5))
    cv.fill_ellipse(23.0, 34.5, 1.8, 1.8, pal.c("steel", 4))
    cv.fill_ellipse(26.5, 36.5, 2.6, 2.2, pal.c("steel", 4))
    cv.line(23, 34, 26, 31, pal.c("kuro", 0))
    cv.line(29, 34, 27, 31, pal.c("kuro", 0))
    cv.line(23, 35, 26, 38, pal.c("kuro", 0))
    cv.px(26, 36, pal.c("white", 6))
    cv.px(26, 43, pal.c("ink", 0))
    cv.px(26, 44, pal.c("ink", 0))

    # --- Rolling Red Mechanic's Tool Chest (`x=44..61, y=31..60`) ---
    cv.rect(44, 31, 61, 57, pal.c("maple", 0))
    cv.outline_rect(45, 32, 60, 38, pal.c("red", 4))
    cv.rect(46, 33, 59, 37, pal.c("kuro", 1))
    # Chrome socket rail, ratchet wrench & amber screwdriver on rubber top mat
    for sx_r in range(47, 53):
        cv.px(sx_r, 34, pal.c("steel", 6) if sx_r % 2 == 1 else pal.c("steel", 3))
    cv.line(47, 36, 53, 35, pal.c("white", 6))
    cv.hline(54, 56, 36, pal.c("cha", 6))
    cv.hline(57, 58, 36, pal.c("steel", 5))

    # Side push handle (`x=42..44, y=35..39`)
    cv.rect(42, 35, 44, 36, pal.c("steel", 5))
    cv.vline(42, 35, 39, pal.c("steel", 3))

    # Front crimson cabinet face (`x=45..60, y=39..56`) + 4 drawers + chrome key cylinder
    cv.rect(45, 39, 60, 56, pal.c("red", 2))
    cv.vline(45, 39, 56, pal.c("red", 4))
    cv.vline(60, 39, 56, pal.c("maple", 1))
    for dy in (40, 44, 48, 52):
        cv.rect(47, dy, 58, dy + 2, pal.c("red", 3))
        cv.hline(48, 57, dy, pal.c("steel", 6))
        cv.hline(47, 58, dy + 3, pal.c("maple", 0))
    cv.px(58, 41, pal.c("white", 6))  # cylinder lock on top drawer
    cv.px(57, 53, pal.c("aka", 4))
    cv.px(58, 54, pal.c("cha", 3))

    # 4 swivel caster wheels (`y=57..60`)
    for cx_w in (46, 58):
        cv.rect(cx_w, 57, cx_w + 2, 60, pal.c("kuro", 0))
        cv.px(cx_w + 1, 58, pal.c("steel", 5))


def build_engine_hoist_gantry(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 64)
    _draw_gantry_frame_and_drip_pan(cv, pal)
    _draw_suspended_v8_and_tool_chest(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. wl-f18-in-ammo-reloading-bench.png (4x3 = 64x48px, furniture)
#    Survivor gunsmith reloading bench with cast-iron shell press, brass casings,
#    powder funnel, gun vise and pegboard tools.
# ===========================================================================


def _draw_bench_pegboard_and_frame(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Angle-iron pegboard tool rack, smooth scarred butcher-block benchtop, legs & lower shelf."""
    cv.drop_shadow(4, 40, 60, 46, pal)

    # --- Rear Perforated Pegboard Tool Rack (`x=6..57, y=2..16`) ---
    cv.rect(6, 2, 57, 16, pal.c("steel", 0))
    cv.outline_rect(7, 3, 56, 15, pal.c("steel", 3))
    cv.hline(7, 56, 3, pal.c("steel", 5))
    # Subtle warm hardboard with soft low-contrast peg holes so hanging tools read 100% crisp!
    for y in range(4, 15):
        for x in range(8, 56):
            if (x % 3 == 0) and (y % 2 == 1):
                col = pal.c("wood", 2)
            else:
                col = pal.c("wood", 4) if (x + y) % 5 != 0 else pal.c("cedar", 3)
            cv.px(x, y, col)

    # Hanging gunsmith silhouettes on pegboard (with 1px dark drop shadow, ZERO text):
    # 1) Hacksaw (`x=10..19, y=5..9`)
    cv.hline(11, 18, 5, pal.c("steel", 5))
    cv.vline(11, 5, 8, pal.c("steel", 4))
    cv.vline(18, 5, 8, pal.c("red", 3))
    cv.hline(11, 17, 8, pal.c("white", 6))
    cv.hline(11, 17, 9, pal.c("darkwood", 1))
    # 2) Two open-end wrenches (`x=22, 26, y=5..12`)
    for wx, wlen in ((22, 12), (26, 11)):
        cv.vline(wx + 1, 6, wlen, pal.c("darkwood", 1))
        cv.vline(wx, 5, wlen, pal.c("steel", 6))
        cv.px(wx - 1, 5, pal.c("steel", 5))
        cv.px(wx + 1, 5, pal.c("steel", 5))
    # 3) Brass vernier calipers (`x=31..36, y=5..12`)
    cv.vline(32, 5, 12, pal.c("cha", 6))
    cv.hline(32, 35, 6, pal.c("cha", 7))
    cv.hline(32, 34, 9, pal.c("cha", 5))
    # 4) Red-grip pliers (`x=39..43, y=5..12`) + brass bore brush (`x=47..49`) + ball-peen hammer (`x=52..54`)
    cv.line(39, 5, 41, 9, pal.c("steel", 5))
    cv.line(42, 5, 40, 9, pal.c("steel", 5))
    cv.line(39, 10, 38, 12, pal.c("red", 3))
    cv.line(41, 10, 42, 12, pal.c("red", 3))
    cv.vline(48, 5, 12, pal.c("cha", 5))
    cv.rect(47, 10, 49, 12, pal.c("cha", 7))
    cv.hline(51, 54, 5, pal.c("steel", 5))
    cv.vline(53, 6, 12, pal.c("cha", 4))

    # --- Heavy Timber & Angle-Iron Legs + Lower Storage Shelf (`x=5..58, y=29..44`) ---
    cv.rect(7, 35, 56, 41, pal.c("darkwood", 0))
    for y in range(36, 40):
        for x in range(8, 56):
            cv.px(x, y, pal.c("wood", 3) if y < 38 else pal.c("wood", 2))
    cv.hline(7, 56, 40, pal.c("wood", 1))

    # Smokeless gunpowder tin (`x=12..18, y=31..39`, red canister with yellow diamond — zero text)
    cv.rect(12, 32, 18, 39, pal.c("maple", 0))
    cv.rect(13, 33, 17, 38, pal.c("red", 3))
    cv.vline(13, 33, 38, pal.c("red", 4))
    cv.px(15, 31, pal.c("steel", 5))
    cv.px(15, 35, pal.c("cha", 7))
    cv.hline(14, 16, 36, pal.c("cha", 6))
    cv.px(15, 37, pal.c("cha", 5))
    # Olive .308 ammo can (`x=23..35, y=32..39`)
    cv.rect(23, 32, 35, 39, pal.c("midori", 0))
    cv.rect(24, 33, 34, 38, pal.c("midori", 3))
    cv.hline(24, 34, 33, pal.c("midori", 5))
    cv.vline(27, 33, 36, pal.c("cha", 6))
    cv.hline(29, 32, 35, pal.c("cha", 6))
    # Cast lead bullet ingots + brass primer boxes (`x=38..52, y=33..39`)
    cv.rect(38, 35, 44, 39, pal.c("steel", 1))
    cv.rect(39, 36, 43, 38, pal.c("steel", 4))
    cv.rect(45, 33, 52, 39, pal.c("cha", 1))
    cv.rect(46, 34, 51, 38, pal.c("cha", 5))
    cv.hline(46, 51, 34, pal.c("cha", 7))

    # Front left & right angle-iron legs (`x=5..9` and `x=54..58`, `y=29..44`)
    for lx in (5, 54):
        cv.rect(lx, 29, lx + 4, 44, pal.c("steel", 0))
        cv.vline(lx + 1, 30, 43, pal.c("steel", 4))
        cv.vline(lx + 2, 30, 43, pal.c("steel", 2))
        cv.vline(lx + 3, 30, 43, pal.c("aka", 2))
        cv.hline(lx, lx + 4, 44, pal.c("kuro", 1))

    # --- Smooth Laminated Butcher-Block Workbench Top (`x=3..60, y=15..29`) ---
    cv.rect(3, 15, 60, 29, pal.c("darkwood", 0))
    for y in range(16, 27):
        plank = (y - 16) // 3
        for x in range(4, 60):
            grain_run = ((x // 6) + plank * 3) % 4
            if y == 16:
                col = pal.c("floorwood", 5)
            elif (y - 16) % 3 == 0 and y > 16:
                col = pal.c("wood", 2)  # crisp laminated plank seam
            elif 30 <= x <= 34 and 22 <= y <= 25:
                col = pal.c("wood", 2)  # dark solvent/oil ring stain
            else:
                idx = 4 if (plank % 2 == 0) else 3
                if grain_run == 0 and idx < 5:
                    idx += 1
                col = pal.c("floorwood", idx)
            cv.px(x, y, col)

    # Thick bolted front timber edge (`y=27..29`) + steel corner brackets
    cv.hline(4, 59, 27, pal.c("floorwood", 3))
    cv.hline(4, 59, 28, pal.c("wood", 1))
    for bx in (4, 56):
        cv.rect(bx, 26, bx + 3, 29, pal.c("steel", 4))
        cv.px(bx + 1, 27, pal.c("white", 6))


def _draw_reloading_press_brass_and_vise(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Cast-iron O-frame shell press, brass casing block, powder measure/scale & gun vise."""
    # --- 1. Cast-Iron & Crimson O-Frame Single-Stage Reloading Press (`x=8..21, y=7..35`) ---
    cv.rect(9, 23, 17, 30, pal.c("maple", 0))
    cv.rect(10, 24, 16, 29, pal.c("red", 3))
    cv.px(11, 25, pal.c("steel", 6))
    cv.px(15, 25, pal.c("steel", 6))

    cv.outline_rect(9, 10, 17, 23, pal.c("maple", 0))
    cv.vline(10, 11, 23, pal.c("red", 4))
    cv.vline(16, 11, 23, pal.c("red", 2))
    cv.hline(10, 16, 11, pal.c("red", 4))
    # Threaded steel sizing die on top (`x=12..14, y=7..10`)
    cv.rect(12, 7, 14, 10, pal.c("steel", 5))
    cv.px(13, 7, pal.c("white", 6))
    cv.hline(11, 15, 9, pal.c("steel", 3))

    # Open O-frame window + polished steel ram + gleaming brass casing & copper bullet!
    cv.rect(11, 12, 15, 22, pal.c("floorwood", 3))
    cv.vline(13, 17, 23, pal.c("steel", 5))
    cv.vline(13, 14, 16, pal.c("cha", 7))
    cv.px(13, 13, pal.c("aka", 5))

    # Angled steel press operating lever & black ball knob (`x=14..21, y=27..35`)
    cv.line(15, 27, 20, 33, pal.c("steel", 5))
    cv.line(14, 27, 19, 33, pal.c("steel", 1))
    cv.fill_ellipse(20.5, 34.0, 1.8, 1.8, pal.c("kuro", 0))
    cv.px(20, 33, pal.c("steel", 5))

    # --- 2. Powder Hopper, Copper Funnel, Brass Casing Block & Balance Scale (`x=20..38, y=9..26`) ---
    cv.vline(22, 17, 21, pal.c("steel", 2))
    cv.hline(20, 24, 21, pal.c("steel", 4))
    cv.outline_rect(20, 9, 24, 16, pal.c("glass", 1))
    cv.rect(21, 10, 23, 12, pal.c("glass", 5))
    cv.rect(21, 13, 23, 15, pal.c("kuro", 2))
    cv.hline(20, 24, 9, pal.c("cha", 6))
    # Copper powder funnel (`x=26..29, y=15..17`)
    cv.hline(26, 29, 15, pal.c("aka", 6))
    cv.hline(27, 28, 16, pal.c("aka", 4))
    cv.px(27, 17, pal.c("cha", 7))

    # Wooden reloading tray (`x=20..32, y=19..25`) filled with upright brass cartridge cases
    cv.rect(20, 20, 32, 25, pal.c("darkwood", 1))
    cv.outline_rect(20, 20, 32, 25, pal.c("darkwood", 0))
    for cy in (19, 21, 23):
        for cx_c in range(22, 31, 2):
            cv.px(cx_c, cy, pal.c("cha", 7))
            cv.px(cx_c, cy + 1, pal.c("cha", 5))

    # Precision olive-green balance-beam powder scale (`x=33..38, y=19..24`)
    cv.rect(34, 22, 37, 24, pal.c("midori", 3))
    cv.hline(33, 38, 20, pal.c("steel", 6))
    cv.px(38, 21, pal.c("cha", 7))  # suspended brass powder pan!

    # --- 3. Clamped Gunsmith Bench Vise & Survivor Rifle (`x=36..59, y=15..27`) ---
    cv.rect(42, 19, 50, 25, pal.c("tile", 0))
    cv.rect(43, 20, 49, 24, pal.c("tile", 3))
    cv.hline(43, 49, 20, pal.c("tile", 5))
    cv.vline(46, 24, 27, pal.c("steel", 5))
    cv.hline(44, 48, 27, pal.c("steel", 6))

    # Clamped bolt-action survivor rifle (`x=35..59, y=15..23`)
    cv.hline(35, 44, 18, pal.c("steel", 5))
    cv.hline(35, 44, 19, pal.c("kuro", 1))
    cv.px(35, 17, pal.c("steel", 6))
    cv.rect(43, 18, 51, 20, pal.c("kuro", 2))
    cv.px(48, 20, pal.c("steel", 6))          # chrome bolt handle knob
    cv.line(44, 21, 45, 23, pal.c("kuro", 1)) # detachable box magazine
    # Tactical scope with coated teal lenses (`x=44..49, y=15..16`)
    cv.hline(44, 49, 15, pal.c("kuro", 3))
    cv.hline(44, 49, 16, pal.c("kuro", 0))
    cv.px(44, 15, pal.c("teal", 4))
    cv.px(49, 15, pal.c("teal", 3))
    # Walnut rifle buttstock (`x=51..59, y=18..22`)
    cv.rect(51, 18, 57, 20, pal.c("cha", 4))
    cv.rect(53, 19, 58, 22, pal.c("cha", 3))
    cv.hline(52, 57, 18, pal.c("cha", 6))
    cv.vline(59, 19, 22, pal.c("kuro", 0))


def build_ammo_reloading_bench(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_bench_pegboard_and_frame(cv, pal)
    _draw_reloading_press_brass_and_vise(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. wl-f18-in-weapon-cage-locker.png (4x3 = 64x48px, furniture)
#    Padlocked welded diamond-mesh armory locker cabinet holding rifles,
#    combat armor vest and olive ammo crates.
# ===========================================================================


def _draw_armory_cabinet_shell_and_top(cv: PixelCanvas, pal: PaletteBank) -> None:
    """3/4 welded steel armory cage cabinet, recessed mesh roof, rooftop helmet/beacon, and dark bays."""
    cv.drop_shadow(3, 40, 61, 46, pal)

    # Short welded steel cabinet legs (`x=6, 30, 54`, `y=42..45`)
    for fx in (6, 30, 54):
        cv.rect(fx, 42, fx + 3, 45, pal.c("steel", 0))
        cv.px(fx + 1, 43, pal.c("steel", 4))
        cv.px(fx + 2, 43, pal.c("aka", 2))

    # Main 3/4 outer welded steel shell (`x=4..59, y=4..42`)
    cv.rect(4, 4, 59, 42, pal.c("steel", 0))

    # --- Generous 3/4 Top Roof Deck (`x=5..58, y=5..12`) ---
    cv.outline_rect(5, 5, 58, 12, pal.c("steel", 4))
    cv.hline(5, 58, 5, pal.c("steel", 6))
    for y in range(6, 12):
        for x in range(7, 57):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                col = pal.c("steel", 3) if y < 9 else pal.c("steel", 2)
            else:
                col = pal.c("kuro", 1)
            cv.px(x, y, col)
    cv.vline(31, 5, 12, pal.c("steel", 5))
    cv.vline(32, 5, 12, pal.c("steel", 2))

    # Armory rooftop stowage: olive combat helmet (`x=10..17, y=2..8`) + red cage alarm lamp (`x=48..52, y=2..7`)
    cv.fill_ellipse(13.5, 5.5, 4.0, 2.8, pal.c("midori", 0))
    cv.fill_ellipse(13.5, 5.0, 3.2, 2.1, pal.c("midori", 4))
    cv.px(12, 4, pal.c("midori", 6))
    cv.hline(10, 17, 6, pal.c("kuro", 1))
    # Coiled spare gun-sling strap beside helmet (`x=20..25, y=6..9`)
    cv.rect(20, 7, 25, 9, pal.c("cha", 2))
    cv.hline(20, 24, 7, pal.c("cha", 5))
    cv.px(25, 8, pal.c("steel", 6))
    # Red caged armory beacon on top-right
    cv.rect(48, 6, 52, 7, pal.c("steel", 3))
    cv.outline_rect(48, 2, 52, 6, pal.c("steel", 2))
    cv.rect(49, 3, 51, 5, pal.c("red", 4))
    cv.px(50, 3, pal.c("red", 5))

    # Welded corner reinforcement gusset plates with bright steel rivets (`x=5..8`, `x=55..58`)
    for gx, gy in ((5, 5), (55, 5), (5, 10), (55, 10)):
        cv.rect(gx, gy, gx + 2, gy + 1, pal.c("steel", 3))
        cv.px(gx + 1, gy, pal.c("white", 5))

    # --- Deep Interior Armory Bays (`x=7..29` left bay, `x=34..56` right bay, `y=14..40`) ---
    for bx0, bx1 in ((7, 29), (34, 56)):
        for y in range(14, 41):
            for x in range(bx0, bx1 + 1):
                col = pal.c("ink", 0) if y < 19 else (pal.c("asphalt", 1) if (y % 7 == 0) else pal.c("ink", 1))
                cv.px(x, y, col)
        # Subtle vertical locker wall rib inside back plate
        mid_x = (bx0 + bx1) // 2
        cv.vline(mid_x, 15, 39, pal.c("asphalt", 0))


def _draw_armory_weapons_vest_and_mesh(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Interior upright rifles, hanging combat armor vest, olive ammo crates, diamond mesh & padlock."""
    # --- LEFT BAY (`x=7..29, y=14..40`): 4 Upright Rifles + Bottom Olive Ammo Crate ---
    cv.hline(8, 28, 21, pal.c("wood", 3))
    cv.hline(8, 28, 22, pal.c("darkwood", 1))
    rifle_specs = [
        (10, True, "cha"),     # Scoped hunting rifle (warm walnut stock)
        (15, False, "wood"),   # Assault carbine with curved mag
        (20, False, "cha"),    # Pump-action combat shotgun
        (25, True, "midori"),  # Olive polymer marksman rifle
    ]
    for rx, has_scope, stock_ramp in rifle_specs:
        cv.vline(rx, 15, 25, pal.c("steel", 6))
        cv.vline(rx + 1, 16, 25, pal.c("kuro", 2))
        cv.px(rx, 15, pal.c("white", 6))
        cv.rect(rx - 1, 24, rx + 1, 28, pal.c("steel", 4))
        if has_scope:
            cv.vline(rx - 1, 20, 24, pal.c("teal", 4) if rx == 10 else pal.c("steel", 5))
        else:
            cv.line(rx + 1, 25, rx + 2, 27, pal.c("kuro", 4))
        s_hi = 5 if stock_ramp == "cha" else 4
        cv.rect(rx - 1, 28, rx + 1, 33, pal.c(stock_ramp, s_hi))
        cv.vline(rx + 1, 28, 33, pal.c(stock_ramp, 2))
        cv.hline(rx - 1, rx + 1, 33, pal.c("kuro", 0))  # rubber buttplate resting on shelf

    # Leather sling strap on leftmost hunting rifle (`x=8..9, y=23..30`)
    cv.vline(8, 24, 30, pal.c("cha", 4))
    cv.px(9, 23, pal.c("cha", 6))

    # Wide olive-drab rifle ammo crate at bottom of left bay (`x=8..28, y=34..40`)
    cv.rect(8, 34, 28, 40, pal.c("midori", 0))
    cv.rect(9, 35, 27, 39, pal.c("midori", 3))
    cv.hline(9, 27, 35, pal.c("midori", 5))
    cv.px(12, 36, pal.c("cha", 6))
    cv.px(24, 36, pal.c("cha", 6))
    cv.hline(15, 21, 37, pal.c("cha", 6))

    # --- RIGHT BAY (`x=34..56, y=14..40`): Combat Armor Vest + Stacked Olive Crates ---
    cv.hline(34, 56, 30, pal.c("steel", 3))
    cv.hline(34, 56, 31, pal.c("steel", 1))

    # Hanging Tactical Combat Armor Vest (`x=38..52, y=14..29`)
    cv.px(45, 14, pal.c("steel", 5))
    cv.hline(43, 47, 15, pal.c("steel", 4))
    cv.rect(38, 16, 42, 20, pal.c("midori", 4))
    cv.rect(48, 16, 52, 20, pal.c("midori", 3))
    cv.hline(39, 41, 16, pal.c("midori", 6))
    cv.hline(49, 51, 16, pal.c("midori", 5))
    cv.rect(40, 18, 50, 29, pal.c("midori", 2))
    # Contoured gunmetal trauma chest plates (`x=41..44` & `x=46..49`, `y=19..24`)
    cv.rect(41, 19, 44, 24, pal.c("steel", 4))
    cv.rect(46, 19, 49, 24, pal.c("steel", 3))
    cv.hline(41, 44, 19, pal.c("steel", 6))
    cv.hline(46, 49, 19, pal.c("steel", 5))
    # MOLLE waist ammo pouches (`y=25..28`)
    for px_p in (41, 44, 47):
        cv.rect(px_p, 25, px_p + 1, 28, pal.c("midori", 4))
        cv.px(px_p, 25, pal.c("cha", 6))

    # Lower right bay: 2 olive military ammo cans + red flare canister (`y=33..40`)
    for cx0, cx1 in ((35, 42), (43, 50)):
        cv.rect(cx0, 33, cx1, 40, pal.c("midori", 0))
        cv.rect(cx0 + 1, 34, cx1 - 1, 39, pal.c("midori", 4))
        cv.hline(cx0 + 1, cx1 - 1, 34, pal.c("midori", 6))
        cv.hline(cx0 + 2, cx1 - 2, 37, pal.c("midori", 2))  # stamped side rib on ammo box
        cv.px((cx0 + cx1) // 2, 35, pal.c("cha", 7))
        cv.px((cx0 + cx1) // 2, 36, pal.c("cha", 5))
    cv.rect(51, 34, 55, 40, pal.c("red", 3))
    cv.vline(52, 34, 39, pal.c("red", 5))
    cv.hline(52, 54, 36, pal.c("cha", 6))  # brass band around flare canister

    # --- Front Welded Double-Door Frame, Subtle Crisp Diamond Mesh & Brass Padlock ---
    for sx in (5, 30, 32, 57):
        cv.vline(sx, 12, 41, pal.c("steel", 4) if sx in (5, 32) else pal.c("steel", 2))
        cv.vline(sx + 1, 12, 41, pal.c("steel", 2) if sx in (5, 32) else pal.c("steel", 0))
    cv.hline(5, 58, 12, pal.c("steel", 4))
    cv.hline(5, 58, 13, pal.c("steel", 1))
    cv.hline(5, 58, 41, pal.c("steel", 3))
    for hx in (5, 57):
        for hy in (17, 36):
            cv.rect(hx, hy, hx + 1, hy + 2, pal.c("aka", 4))
            cv.px(hx, hy, pal.c("aka", 6))

    # Balanced 6px-pitch diagonal wire mesh: subtle `steel[2]` strands + `steel[3]` knots
    # so the rifles, armor vest & olive crates behind the mesh read razor-sharp at 1x!
    for bx0, bx1 in ((7, 29), (34, 56)):
        for y in range(14, 41):
            for x in range(bx0, bx1 + 1):
                d1 = (x + y) % 6 == 0
                d2 = (x - y) % 6 == 0
                if d1 and d2:
                    cv.px(x, y, pal.c("steel", 4) if y < 19 else pal.c("steel", 3))
                elif d1 or d2:
                    cv.px(x, y, pal.c("steel", 2) if y < 22 else pal.c("steel", 1))

    # Heavy center steel hasp plate, security chain & gleaming brass padlock (`x=27..36, y=24..32`)
    cv.line(27, 26, 36, 26, pal.c("steel", 5))
    cv.line(27, 27, 36, 27, pal.c("kuro", 1))
    cv.rect(28, 24, 35, 29, pal.c("steel", 1))
    cv.outline_rect(28, 24, 35, 29, pal.c("steel", 4))
    cv.px(29, 25, pal.c("white", 6))
    cv.px(34, 25, pal.c("white", 6))
    cv.outline_rect(30, 26, 33, 28, pal.c("white", 6))
    cv.rect(30, 28, 33, 32, pal.c("cha", 6))
    cv.vline(30, 28, 32, pal.c("cha", 7))
    cv.vline(33, 28, 32, pal.c("cha", 3))
    cv.px(31, 30, pal.c("kuro", 0))


def build_weapon_cage_locker(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_armory_cabinet_shell_and_top(cv, pal)
    _draw_armory_weapons_vest_and_mesh(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. wl-f18-in-jukebox-tube-amp.png (2x3 = 32x48px, furniture)
#    Retrofitted pre-war arched neon-tube jukebox wired to a glowing
#    vacuum-tube amplifier and horn speaker (zero text).
# ===========================================================================


def _draw_arched_neon_jukebox(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Left/main pre-war cathedral-arch neon jukebox with 45rpm turntable & chrome woofer grille."""
    cv.drop_shadow(1, 41, 21, 46, pal)
    cv.drop_shadow(19, 41, 31, 46, pal)

    # --- 3/4 Arched Mahogany & Neon Dome Shell (`x=2..20, y=3..44`) ---
    arch_insets = {3: 6, 4: 4, 5: 3, 6: 2, 7: 1, 8: 1, 9: 0}
    for y in range(3, 44):
        ins = arch_insets.get(y, 0)
        x0 = 2 + ins
        x1 = 20 - ins
        for x in range(x0, x1 + 1):
            is_border = (x == x0 or x == x1 or y == 3 or y == 43)
            if is_border:
                col = pal.c("darkwood", 0)
            elif y < 9:
                col = pal.c("cha", 5) if (y <= 5 and x < 14) else pal.c("wood", 3)
            else:
                col = pal.c("wood", 2)
            cv.px(x, y, col)

    # --- Glowing Segmented Neon Bubble Tubes around Arch & Side Pilasters ---
    neon_arch_pts = [
        (7, 5), (8, 5), (9, 4), (10, 4), (11, 4), (12, 4), (13, 4), (14, 5), (15, 5),
        (5, 6), (6, 6), (16, 6), (17, 6),
        (4, 7), (4, 8), (18, 7), (18, 8),
        (3, 9), (3, 10), (3, 11), (19, 9), (19, 10), (19, 11),
    ]
    for nx, ny in neon_arch_pts:
        cv.px(nx, ny, pal.c("aka", 7) if ny <= 6 else pal.c("red", 5))
    for cx_c, cy_c in ((11, 4), (5, 7), (17, 7), (3, 11), (19, 11)):
        cv.px(cx_c, cy_c, pal.c("white", 6))

    # Vertical glowing neon side pilasters (`x=3..4` and `x=18..19`, `y=12..39`)
    for y in range(12, 40):
        if y in (16, 24, 32):
            cv.hline(3, 4, y, pal.c("steel", 6))
            cv.hline(18, 19, y, pal.c("steel", 5))
        elif y < 24:
            cv.px(3, y, pal.c("teal", 5))
            cv.px(4, y, pal.c("teal", 3))
            cv.px(18, y, pal.c("teal", 4))
            cv.px(19, y, pal.c("teal", 2))
        else:
            cv.px(3, y, pal.c("aka", 6) if y < 32 else pal.c("red", 5))
            cv.px(4, y, pal.c("red", 3))
            cv.px(18, y, pal.c("aka", 5) if y < 32 else pal.c("red", 4))
            cv.px(19, y, pal.c("red", 2))

    # --- Smooth Warm-Backlit Glass Turntable Window (`x=5..17, y=8..20`) ---
    cv.rect(5, 8, 17, 20, pal.c("glass", 0))
    cv.hline(6, 16, 7, pal.c("teal", 4))
    cv.hline(7, 15, 8, pal.c("glass", 5))
    for y in range(9, 20):
        for x in range(6, 17):
            rad = math.hypot(x - 11.0, y - 14.0)
            col = pal.c("aka", 5) if rad < 3.5 else (pal.c("cha", 4) if rad < 5.6 else pal.c("cha", 2))
            cv.px(x, y, col)

    # Spinning black 45rpm vinyl record (`cx=10.5, cy=15`) + silver tonearm + vertical record rack
    for rx_s in (14, 16):
        cv.vline(rx_s, 10, 13, pal.c("kuro", 1))  # vertical 45rpm record carousel slots
    cv.fill_ellipse(10.5, 15.5, 4.2, 2.4, pal.c("kuro", 0))
    cv.fill_ellipse(10.5, 15.5, 3.2, 1.7, pal.c("kuro", 2))
    cv.rect(10, 15, 11, 16, pal.c("red", 4))
    cv.px(10, 15, pal.c("aka", 7))
    cv.line(15, 11, 12, 14, pal.c("white", 6))
    cv.line(6, 9, 8, 11, pal.c("glass", 6))

    # --- Geometric Push-Button Selector Bank (`x=5..17, y=21..24`, ZERO letters!) ---
    cv.rect(5, 21, 17, 24, pal.c("steel", 2))
    cv.hline(5, 17, 21, pal.c("white", 6))
    for bx in range(6, 17, 2):
        cv.px(bx, 22, pal.c("red", 4) if bx % 4 == 2 else pal.c("cream", 6))
        cv.px(bx, 23, pal.c("teal", 4) if bx % 4 == 2 else pal.c("cha", 6))

    # --- Lower Chrome-Louvered Woofer Grille & Sunburst Medallion (`x=5..17, y=25..41`) ---
    cv.rect(5, 25, 17, 41, pal.c("darkwood", 1))
    for y in range(26, 41):
        for x in range(6, 17):
            dist = abs(x - 11) + abs(y - 33)
            if dist <= 2:
                col = pal.c("aka", 7) if dist == 0 else pal.c("red", 4)
            elif x % 2 == 0:
                col = pal.c("steel", 5) if y < 34 else pal.c("steel", 4)
            else:
                col = pal.c("cha", 5) if dist <= 5 else pal.c("cha", 2)
            cv.px(x, y, col)
    cv.hline(3, 19, 41, pal.c("steel", 5))
    cv.rect(2, 42, 20, 43, pal.c("kuro", 1))
    cv.rect(3, 44, 6, 44, pal.c("kuro", 0))
    cv.rect(16, 44, 19, 44, pal.c("kuro", 0))


def _draw_tube_amp_and_horn_speaker(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Right sidecar unit: 3 distinct glowing glass vacuum tubes, amp head, horn & speaker cab."""
    # --- Salvaged Acoustic Brass Horn Speaker on Top (`x=20..30, y=11..21`) ---
    cv.rect(20, 15, 23, 18, pal.c("steel", 2))
    cv.hline(20, 23, 15, pal.c("steel", 5))
    cv.vline(21, 18, 22, pal.c("steel", 4))
    cv.vline(22, 19, 22, pal.c("kuro", 1))
    # Flared 3/4 acoustic brass horn bell + specular rim bolts
    cv.fill_ellipse(26.5, 15.5, 4.0, 4.5, pal.c("cha", 1))
    cv.fill_ellipse(26.5, 15.5, 3.3, 3.8, pal.c("cha", 5))
    cv.fill_ellipse(27.0, 15.5, 2.2, 2.6, pal.c("cha", 2))
    cv.fill_ellipse(27.3, 15.5, 1.3, 1.6, pal.c("ink", 0))
    cv.px(25, 12, pal.c("cha", 7))
    cv.px(26, 12, pal.c("white", 5))
    cv.px(24, 15, pal.c("cha", 6))
    cv.px(27, 15, pal.c("steel", 5))

    # --- Glowing Vacuum-Tube Amplifier Head (`x=20..30, y=21..33`) ---
    cv.rect(20, 26, 30, 33, pal.c("kuro", 0))
    cv.rect(21, 26, 29, 28, pal.c("steel", 3))
    cv.hline(21, 29, 26, pal.c("steel", 5))
    cv.px(29, 27, pal.c("aka", 3))  # oxidized corner screw on chassis deck

    # 3 clearly separated glass vacuum tubes (`x = 21, 24, 27`, 2px wide each with 1px air gap!)
    for tx in (21, 24, 27):
        cv.px(tx, 21, pal.c("glass", 6))
        cv.px(tx + 1, 21, pal.c("glass", 4))
        cv.px(tx, 22, pal.c("aka", 7))        # white-hot filament core
        cv.px(tx + 1, 22, pal.c("aka", 5))
        cv.px(tx, 23, pal.c("aka", 6))
        cv.px(tx + 1, 23, pal.c("red", 4))
        cv.px(tx, 24, pal.c("cha", 5))
        cv.px(tx + 1, 24, pal.c("red", 2))
        cv.hline(tx, tx + 1, 25, pal.c("steel", 2))

    # Front brushed-steel amp control panel (`x=21..29, y=29..32`): green magic-eye, ruby pilot + knobs
    cv.rect(21, 29, 29, 32, pal.c("steel", 2))
    cv.hline(21, 29, 29, pal.c("steel", 4))
    cv.px(22, 30, pal.c("green", 5))
    cv.px(22, 31, pal.c("green", 3))
    cv.px(24, 30, pal.c("red", 5))  # ruby pilot jewel lamp
    for kx in (26, 28):
        cv.px(kx, 30, pal.c("white", 6))
        cv.px(kx, 31, pal.c("kuro", 1))

    # --- Olive Tolex Speaker Cabinet Base (`x=20..30, y=34..44`) ---
    cv.rect(20, 34, 30, 44, pal.c("kuro", 0))
    cv.outline_rect(21, 34, 29, 43, pal.c("midori", 2))
    for cx_p, cy_p in ((20, 34), (30, 34), (20, 43), (30, 43)):
        cv.px(cx_p, cy_p, pal.c("steel", 5))
    # Smooth woven tan speaker baffle with recessed 8-inch woofer cone + dust cap
    for y in range(35, 43):
        for x in range(22, 29):
            d = math.hypot(x - 25.0, y - 38.5)
            if d <= 1.0:
                col = pal.c("steel", 5)
            elif d <= 2.6:
                col = pal.c("kuro", 2) if x > 24 else pal.c("kuro", 3)
            else:
                col = pal.c("cha", 4) if (y % 2 == 0) else pal.c("cha", 3)
            cv.px(x, y, col)

    # --- Heavy Braided Patch Cable Looping Jukebox to Tube Amp (`x=18..24, y=31..39`) ---
    cv.px(18, 34, pal.c("cha", 6))
    cv.px(23, 31, pal.c("cha", 7))
    for cx_c, cy_c in ((18, 35), (18, 37), (19, 38), (20, 39), (21, 38), (22, 36), (23, 33), (23, 32)):
        cv.px(cx_c, cy_c, pal.c("kuro", 1))
    cv.px(19, 37, pal.c("steel", 4))


def build_jukebox_tube_amp(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(32, 48)
    _draw_arched_neon_jukebox(cv, pal)
    _draw_tube_amp_and_horn_speaker(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("wl-f18-in-railcar-diner-booth.png", (64, 48), build_railcar_diner_booth),
    ("wl-f18-in-diner-grill-counter.png", (80, 48), build_diner_grill_counter),
    ("wl-f18-in-engine-hoist-gantry.png", (64, 64), build_engine_hoist_gantry),
    ("wl-f18-in-ammo-reloading-bench.png", (64, 48), build_ammo_reloading_bench),
    ("wl-f18-in-weapon-cage-locker.png", (64, 48), build_weapon_cage_locker),
    ("wl-f18-in-jukebox-tube-amp.png", (32, 48), build_jukebox_tube_amp),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f63_wasteland_interiors_b_") as tmp:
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
            print(f"F63 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F63 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F63 Wasteland-Ruins Indoor Diner, Garage & Armory Furniture B (6 PNGs)"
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
        help="Locked JSON palette path (wasteland-ruins.json)",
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
