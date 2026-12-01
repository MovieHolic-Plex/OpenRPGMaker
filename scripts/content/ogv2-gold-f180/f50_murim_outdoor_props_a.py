#!/usr/bin/env python3
"""F50 — Authentic object-gen-v2 Gold Standard Murim-Wuxia Outdoor Props A.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `murim-wuxia`:
  1. mu-f18-prop-steamed-bun-noodle-stall.png (4x3 = 64x48px, type: "prop")
     Jianghu Street Dim-Sum & Noodle Stall — split-bamboo awning, stacked
     steaming bamboo dim-sum baskets, boiling broth cauldron, celadon bowls &
     golden calabash gourd pennant (zero text).
  2. mu-f18-prop-jade-curio-peddler-stall.png (4x3 = 64x48px, type: "prop")
     Antique Jade & Martial Relic Stall — crimson silk brocade table displaying
     celadon jade bi-discs, tripod bronze censer, painted folding fan &
     tasseled jian sword with curio chest.
  3. mu-f18-prop-sect-dragon-banner-pair.png  (3x5 = 48x80px, type: "prop")
     Pair of Tall Vermilion-Lacquer Tournament Flagpoles on carved bluestone
     pedestals flying crimson-and-gold Dragon & Cloud Sect Banners (zero Hanja).
  4. mu-f18-prop-bronze-tripod-censer.png     (3x4 = 48x64px, type: "prop")
     Monumental Courtyard Three-Legged Bronze Ding Censer with dragon-ear
     handles, pierced dome lid & curling incense smoke on lotus stone plinth.
  5. mu-f18-prop-stone-chess-pavilion-set.png (3x2 = 48x32px, type: "prop")
     Garden Carved Bluestone Weiqi/Go Table & 4 Drum Stools with black/white
     stone bowls & celadon teapot set.
  6. mu-f18-prop-jianghu-bounty-board.png     (4x3 = 64x48px, type: "prop")
     Celadon-Tiled Rosewood Martial Notice & Wanted Board pinned with portrait
     sketches, crimson wax-seal scrolls, dagger pin & suspended bronze gong.

Strict Art & Engineering Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/murim-wuxia.json`
    (pv=0, av=0, #000000=0).
  - ZERO Hanja / Hangul / English text anywhere — dragon, lotus, gourd, coin,
    sword, and portrait emblems only.
  - Material-colored [0] ramp contours (`darkwood[0]`, `wood[0]`, `stone[0]`,
    `kuro[0]`, `teal[0]`, `tile[0]`, `red[0]`, `brick[0]`, `cha[0]`).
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
# Locked Palette Bank & Binary-Alpha 3/4 Jianghu Pixel Canvas
# ===========================================================================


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

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 Wuxia helpers."""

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

    def px(self, x: int, y: int, color: RGBA | None, *, only_empty: bool = False) -> None:
        if color is None or not self.in_bounds(x, y):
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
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
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        inv_rx = 1.0 / max(0.5, rx)
        inv_ry = 1.0 / max(0.5, ry)
        for y in range(y0, y1 + 1):
            ny = (y - cy) * inv_ry
            for x in range(x0, x1 + 1):
                nx = (x - cx) * inv_rx
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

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
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    col = shader(x, y)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def stroke_polygon(self, pts: list[tuple[int, int]], color: RGBA) -> None:
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, color)

    def contact_shadow_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        core: RGBA,
        fringe: RGBA,
    ) -> None:
        def _sh(_x: int, _y: int, nx: float, ny: float) -> RGBA:
            return core if (nx * nx + ny * ny) < 0.56 else fringe

        self.fill_ellipse(cx, cy, rx, ry, _sh, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. mu-f18-prop-steamed-bun-noodle-stall.png (4x3 = 64x48px, type: "prop")
#    Jianghu Street Dim-Sum & Noodle Stall — bamboo awning, stacked steaming
#    bamboo dim-sum baskets, boiling broth cauldron, celadon bowls & gourd
#    pennant (zero text!).
# ===========================================================================


def _draw_dimsum_stall_chassis_and_stove(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph, dwood, wood = pal.ramp("asphalt"), pal.ramp("darkwood"), pal.ramp("wood")
    fwood, cedar, cha = pal.ramp("floorwood"), pal.ramp("cedar"), pal.ramp("cha")
    midori, brick, stone = pal.ramp("midori"), pal.ramp("brick"), pal.ramp("stone")
    orange, red, teal, kinari = pal.ramp("orange"), pal.ramp("red"), pal.ramp("teal"), pal.ramp("kinari")

    # Grounded 2-tone contact shadow across counter, stove & bamboo pole base
    cv.contact_shadow_ellipse(29.0, 42.8, 26.5, 3.4, asph[0], asph[1])
    cv.contact_shadow_ellipse(54.0, 42.8, 6.2, 2.5, asph[0], asph[1])

    for bx in (6, 49):
        cv.vline(bx, 13, 26, midori[1])
        cv.vline(bx + 1, 13, 26, midori[3])
        cv.hline(bx, bx + 1, 18, midori[0])

    # Left & center seasoned timber dim-sum counter (x=5..37, y=24..43)
    cv.rect(5, 32, 37, 43, dwood[1])
    cv.frame(5, 32, 37, 43, dwood[0])
    for lx in (5, 21, 36):
        cv.rect(lx, 32, lx + 1, 44, wood[2])
        cv.vline(lx, 32, 44, dwood[0])
        cv.px(lx + 1, 44, dwood[0])

    # Woven split-bamboo lattice apron on left front (x=7..20, y=33..42)
    for y in range(33, 43):
        for x in range(7, 21):
            if y == 33:
                cv.px(x, y, dwood[0])
            elif (x + y) % 2 == 0:
                cv.px(x, y, cha[4] if y < 39 else cha[3])
            else:
                cv.px(x, y, cha[2] if y < 39 else cha[1])

    # Open under-counter storage shelf with spare celadon bowls & flour sack (x=23..35, y=33..42)
    cv.rect(23, 33, 35, 42, dwood[0])
    cv.hline(23, 35, 38, wood[3])
    cv.hline(23, 35, 42, wood[2])
    for sy in (39, 37, 35):
        cv.hline(24, 28, sy, teal[4])
        cv.hline(25, 27, sy + 1, teal[2])
    cv.rect(30, 36, 34, 41, kinari[3])
    cv.hline(31, 33, 35, kinari[4])
    cv.hline(31, 33, 37, red[3])
    cv.vline(34, 36, 41, kinari[1])

    # Generous 3/4 counter tabletop (x=4..38, y=24..31 — 8px deep!)
    for y in range(24, 32):
        for x in range(4, 39):
            if y in (24, 31) or x in (4, 38):
                cv.px(x, y, dwood[0])
            elif y == 30:
                cv.px(x, y, wood[2] if x > 22 else wood[3])
            elif y in (26, 28):
                cv.px(x, y, fwood[3] if x < 28 else fwood[2])
            else:
                cv.px(x, y, cedar[4] if (x + y) < 48 else fwood[3])

    # Right clay-brick Jianghu broth furnace stove (x=38..52, y=25..43)
    cv.rect(38, 25, 52, 43, brick[2])
    cv.frame(38, 25, 52, 43, brick[0])
    for y in range(25, 32):
        for x in range(38, 53):
            if x in (38, 52) or y in (25, 31):
                cv.px(x, y, stone[0])
            else:
                cv.px(x, y, stone[4] if y == 26 else (stone[3] if x < 46 else stone[2]))
    for y in range(32, 43):
        for x in range(39, 52):
            if y in (35, 39) or (x + (y // 4) * 3) % 5 == 0:
                cv.px(x, y, brick[1])
            else:
                cv.px(x, y, brick[3] if x < 45 else brick[2])
    # Arched glowing charcoal firebox mouth (x=42..48, y=36..42)
    cv.rect(42, 37, 48, 42, brick[0])
    cv.hline(43, 47, 36, brick[0])
    cv.hline(43, 47, 41, orange[3])
    cv.hline(44, 46, 40, orange[5])
    cv.px(43, 40, red[3])
    cv.px(47, 40, orange[4])
    cv.hline(42, 48, 43, stone[1])

    # Front jointed green bamboo stall poles rising to awning (x=4..5 and x=51..52, y=14..44)
    for px_pole in (4, 51):
        cv.vline(px_pole, 14, 44, midori[5])
        cv.vline(px_pole + 1, 14, 44, midori[2])
        for ny in (19, 26, 33, 40):
            cv.hline(px_pole, px_pole + 1, ny, midori[0])
            cv.px(px_pole, ny - 1, midori[6])
        cv.hline(px_pole, px_pole + 1, 44, midori[0])


def _draw_dimsum_baskets_cauldron_and_awning(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood, cha, midori = pal.ramp("darkwood"), pal.ramp("cha"), pal.ramp("midori")
    orange, red, teal, green = pal.ramp("orange"), pal.ramp("red"), pal.ramp("teal"), pal.ramp("green")
    kuro, steel, white = pal.ramp("kuro"), pal.ramp("steel"), pal.ramp("white")
    cwhite, kinari = pal.ramp("coolwhite"), pal.ramp("kinari")

    # 1) Boiling Cast-Iron Broth Cauldron on right stove (cx=45.0, cy=24.5)
    for y in range(24, 30):
        hw = 6 if y < 29 else 5
        for x in range(45 - hw, 45 + hw + 1):
            cv.px(x, y, kuro[0] if (x in (45 - hw, 45 + hw) or y == 29) else (kuro[3] if x < 45 else kuro[1]))

    def _cauldron_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return kuro[0]
        if d > 0.68:
            return steel[4] if (nx + ny < 0) else kuro[2]
        if (x, y) in ((43, 24), (44, 25), (46, 24), (47, 25)):
            return white[6]
        if (x, y) in ((42, 25), (48, 24)):
            return green[4]
        return orange[5] if (nx + ny < 0.1) else orange[4]

    cv.fill_ellipse(45.0, 24.5, 6.6, 3.4, _cauldron_shader)
    cv.px(38, 24, kuro[1])
    cv.px(52, 24, kuro[1])
    cv.line(47, 24, 51, 19, cha[6])
    cv.line(48, 24, 52, 19, dwood[0])

    # 2) Stacked 3-Tier Woven Bamboo Steamer Baskets on left counter (x=8..19, y=16..29)
    for ty_int in (26, 23, 19):
        for y in range(ty_int, ty_int + 4):
            for x in range(8, 20):
                if x in (8, 19) or y == ty_int + 3:
                    cv.px(x, y, cha[1])
                elif y == ty_int + 1:
                    cv.px(x, y, cha[4] if x > 14 else cha[6])
                else:
                    cv.px(x, y, cha[3] if x > 14 else cha[5])

    cv.fill_ellipse(
        13.5, 19.0, 5.8, 2.8,
        lambda _x, _y, nx, ny: cha[1]
        if math.hypot(nx, ny) > 0.84
        else ((cha[6] if nx + ny < 0 else cha[4]) if math.hypot(nx, ny) > 0.66 else cha[2]),
    )
    for bx, by in ((10, 18), (14, 18), (12, 20), (16, 19)):
        cv.rect(bx, by, bx + 1, by + 1, white[6])
        cv.px(bx + 1, by + 1, cwhite[4])
        cv.px(bx + 1, by, kinari[3])

    # Secondary closed bamboo steamer with dome woven lid (x=20..27, y=22..29)
    for y in range(24, 29):
        for x in range(20, 28):
            cv.px(x, y, cha[1] if (x in (20, 27) or y == 28) else (cha[5] if x < 24 else cha[3]))
    cv.fill_ellipse(
        23.5, 23.8, 3.9, 2.0,
        lambda _x, _y, nx, ny: cha[1] if math.hypot(nx, ny) > 0.82 else (cha[7] if nx + ny < 0 else cha[5]),
    )
    cv.hline(23, 24, 22, cha[2])

    # 3) Two Glazed Celadon Noodle Bowls & Chopstick Tube (x=28..37, y=20..29)
    for cx_b, cy_b in ((30, 27), (35, 28)):
        cv.hline(cx_b - 2, cx_b + 2, cy_b - 1, teal[5])
        cv.hline(cx_b - 1, cx_b + 1, cy_b - 1, white[6])
        cv.px(cx_b, cy_b - 1, green[4])
        cv.hline(cx_b - 2, cx_b + 2, cy_b, teal[3])
        cv.hline(cx_b - 1, cx_b + 1, cy_b + 1, teal[1])
    cv.rect(33, 23, 35, 26, midori[3])
    cv.vline(35, 23, 26, midori[1])
    cv.line(33, 22, 32, 20, cha[6])
    cv.line(35, 22, 36, 20, cha[7])

    # 4) Sloped 3/4 Split-Bamboo Awning Roof (x=2..55, y=2..15 — 14px tall top plane!)
    for y in range(2, 15):
        x0, x1 = 4 - ((y - 2) // 5), 53 + ((y - 2) // 6)
        for x in range(x0, x1 + 1):
            if y == 2 or x in (x0, x1):
                cv.px(x, y, cha[0])
                continue
            culm = (x - x0) % 4
            is_green_culm = (((x - x0) // 4) % 3 == 1)
            if y in (6, 11):
                cv.px(x, y, dwood[1] if culm == 3 else cha[3])
            elif culm == 3:
                cv.px(x, y, midori[1] if is_green_culm else cha[2])
            elif culm == 0:
                cv.px(x, y, midori[5] if is_green_culm else (cha[7] if y < 9 else cha[6]))
            else:
                cv.px(x, y, midori[4] if is_green_culm else (cha[6] if y < 10 else cha[5]))
    for x in range(2, 56):
        cv.px(x, 15, cha[0] if x % 4 == 3 else (cha[4] if x % 2 == 0 else cha[2]))

    # Curling white steam wisps over dim-sum stack & cauldron + center-left eave lantern
    for sx, sy in ((11, 16), (12, 15), (15, 16), (16, 15), (44, 21), (45, 20), (44, 18), (47, 21), (48, 19)):
        cv.px(sx, sy, white[6] if sy % 2 == 0 else cwhite[4])
    cv.rect(25, 16, 28, 18, red[3])
    cv.px(26, 17, orange[5])
    cv.hline(25, 28, 15, dwood[0])
    cv.hline(26, 27, 19, orange[4])

    # 5) Right Bamboo Side-Arm & Gourd Emblem Pennant (x=52..61, y=12..30 — ZERO text!)
    cv.hline(52, 61, 12, midori[4])
    cv.hline(52, 61, 13, midori[1])
    for y in range(14, 30):
        for x in range(54, 62):
            if y >= 27 and 56 <= x <= 59 and (y - 27) >= min(x - 55, 60 - x):
                continue
            if x in (54, 61) or y == 14:
                cv.px(x, y, red[1])
            elif x in (55, 60) or y == 15:
                cv.px(x, y, red[3])
            else:
                cv.px(x, y, kinari[5] if x < 58 else kinari[4])
    # Golden Double-Bulb Calabash Gourd Emblem inside pennant (x=56..59, y=17..24)
    cv.px(57, 17, cha[3])
    cv.rect(57, 18, 58, 19, orange[5])
    cv.px(57, 20, orange[3])
    cv.rect(56, 21, 59, 23, orange[4])
    cv.rect(57, 21, 58, 22, orange[5])
    cv.hline(57, 58, 24, orange[2])
    cv.px(54, 30, red[3])
    cv.px(61, 30, red[3])


def build_steamed_bun_noodle_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_dimsum_stall_chassis_and_stove(cv, pal)
    _draw_dimsum_baskets_cauldron_and_awning(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. mu-f18-prop-jade-curio-peddler-stall.png (4x3 = 64x48px, type: "prop")
#    Antique Jade & Martial Relic Stall — crimson silk cloth table displaying
#    celadon jade bi-discs, bronze incense burners, folding fans & sword tassels.
# ===========================================================================


def _draw_curio_rear_rack_and_silk_table(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    orange = pal.ramp("orange")
    teal = pal.ramp("teal")
    midori = pal.ramp("midori")

    # Grounded 2-tone contact shadow under silk-draped table & brass-bound curio chest
    cv.contact_shadow_ellipse(29.5, 42.6, 25.0, 3.5, asph[0], asph[1])
    cv.contact_shadow_ellipse(56.5, 42.0, 5.8, 2.4, asph[0], asph[1])

    # Rear Carved Rosewood Display Frame & Silk Canopy Valance (x=7..51, y=3..22)
    for px_post in (7, 49):
        cv.rect(px_post, 4, px_post + 2, 23, dwood[2])
        cv.vline(px_post, 4, 23, dwood[0])
        cv.vline(px_post + 1, 5, 22, wood[4])
        cv.vline(px_post + 2, 4, 23, dwood[0])
        # Golden brass finial caps atop posts
        cv.rect(px_post, 2, px_post + 2, 3, orange[4])
        cv.px(px_post + 1, 2, orange[5])

    # Top horizontal carved rosewood beam + stepped corner fretwork brackets (zero text!)
    cv.rect(6, 4, 52, 6, dwood[2])
    cv.hline(6, 52, 4, dwood[0])
    cv.hline(7, 51, 5, wood[4])
    cv.hline(6, 52, 6, dwood[0])
    # Left & right openwork stepped corner fretwork (`아자문`)
    for lx_b in (10, 11, 12):
        cv.px(lx_b, 9, wood[3])
    cv.vline(12, 7, 9, wood[3])
    for rx_b in (46, 47, 48):
        cv.px(rx_b, 9, wood[3])
    cv.vline(46, 7, 9, wood[3])

    # Crimson & Gold Scalloped Brocade Valance across top beam (x=10..48, y=7..12)
    for x in range(10, 49):
        drop = 11 if ((x - 10) % 8 in (2, 3, 4, 5)) else 10
        for y in range(7, drop + 1):
            if y == drop:
                cv.px(x, y, orange[4] if x % 2 == 0 else orange[3])
            elif y == 7:
                cv.px(x, y, maple[1])
            else:
                cv.px(x, y, red[3] if (x + y) % 3 != 0 else maple[3])
    # Hanging jade ring pendants & crimson silk tassels suspended under valance
    for hx in (16, 29, 42):
        cv.vline(hx, 11, 13, red[3])
        # Small celadon jade ring
        cv.frame(hx - 1, 13, hx + 1, 15, teal[4])
        cv.px(hx - 1, 13, midori[6])
        # Hanging crimson tassel tail
        cv.px(hx, 16, orange[4])
        cv.vline(hx, 17, 19, red[3])

    # Carved Rosewood Table Legs & Stretcher Bar under silk drape (y=35..43)
    for lx in (7, 49):
        cv.rect(lx, 35, lx + 2, 43, dwood[2])
        cv.vline(lx, 35, 43, dwood[0])
        cv.vline(lx + 1, 36, 42, wood[3])
        cv.hline(lx, lx + 2, 43, dwood[0])
    cv.hline(10, 48, 40, dwood[1])
    cv.hline(10, 48, 41, dwood[0])

    # Generous 3/4 Crimson Silk Brocade Tabletop (x=5..53, y=21..32 — 12px deep!)
    for y in range(21, 33):
        for x in range(5, 54):
            if y == 21 or x in (5, 53):
                cv.px(x, y, maple[0])
            elif y == 22 or x in (6, 52) or y == 31:
                # Golden brocade border frame around tabletop
                cv.px(x, y, orange[4] if (x + y) % 2 == 0 else cha[6])
            elif y == 32:
                cv.px(x, y, maple[0])
            else:
                # Subtle diagonal damask silk sheen
                lit = (x + y < 48)
                if (x * 3 + y * 5) % 11 == 0:
                    cv.px(x, y, red[4] if lit else red[3])
                else:
                    cv.px(x, y, red[3] if lit else maple[3])

    # Front Draped Crimson Silk Tablecloth Overhang with V-Point Lotus Medallion (x=5..53, y=33..40)
    for x in range(5, 54):
        dist_mid = abs(x - 29)
        bot_y = 39 - min(4, dist_mid // 5)
        for y in range(33, bot_y + 1):
            if x in (5, 53):
                cv.px(x, y, maple[0])
            elif y == bot_y:
                cv.px(x, y, orange[4] if x % 2 == 0 else orange[2])
            elif y == bot_y - 1:
                cv.px(x, y, maple[1])
            else:
                cv.px(x, y, maple[2] if (x // 4) % 2 == 0 else red[2])
    # Golden lotus knot emblem at center front cloth point (x=27..31, y=34..37) + tassel
    cv.px(29, 34, orange[5])
    cv.hline(27, 31, 35, orange[4])
    cv.hline(28, 30, 36, orange[5])
    cv.vline(29, 40, 42, red[3])

    # Side Brass-Bound Rosewood Curio Chest on ground at right (x=53..61, y=32..42)
    cv.rect(53, 32, 61, 42, dwood[2])
    cv.frame(53, 32, 61, 42, dwood[0])
    cv.rect(54, 33, 60, 35, wood[4])
    cv.hline(53, 61, 36, dwood[0])
    # Brass corner brackets & round lock plate
    cv.px(54, 33, orange[4])
    cv.px(60, 33, orange[4])
    cv.rect(56, 36, 58, 37, orange[5])
    cv.px(57, 37, dwood[0])


def _draw_jade_bi_discs_censer_fan_and_sword(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    teal = pal.ramp("teal")
    midori = pal.ramp("midori")
    moss = pal.ramp("moss")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    pink = pal.ramp("pink")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    kinari = pal.ramp("kinari")
    steel = pal.ramp("steel")

    # 1) Upright Carved Celadon Jade Bi-Disc on Rosewood Stand (cx=13.5, cy=21.5, r=4.6)
    # Darkwood cradle stand (x=10..17, y=25..27)
    cv.rect(10, 25, 17, 27, dwood[1])
    cv.hline(11, 16, 25, wood[3])
    cv.px(9, 27, dwood[0])
    cv.px(18, 27, dwood[0])

    def _jade_bi_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        d = math.hypot(nx, ny)
        if d < 0.34:
            # Open center aperture of ancient Bi-disc!
            return None
        if d > 0.85 or d < 0.45:
            return teal[1] if (nx + ny > 0.2) else teal[2]
        if nx + ny < -0.35:
            return midori[7]
        if nx + ny < 0.15:
            return teal[5]
        return teal[4]

    cv.fill_ellipse(13.5, 21.2, 4.8, 4.8, _jade_bi_shader)
    # Smaller flat jade ring lying on cream silk cushion beside it (x=17..23, y=26..29)
    cv.rect(17, 26, 23, 29, kinari[4])
    cv.frame(18, 26, 22, 28, teal[4])
    cv.px(18, 26, midori[6])
    cv.px(20, 27, red[2])

    # 2) Antique Patinated Bronze Tripod Incense Burner (x=24..32, y=18..27)
    # Three short bronze cabriole feet
    for fx in (25, 28, 31):
        cv.vline(fx, 25, 27, cha[2])
        cv.px(fx, 26, orange[4])
    # Round patinated bronze belly + loop ears
    cv.fill_ellipse(
        28.0,
        23.2,
        3.8,
        2.6,
        lambda x, y, nx, ny: cha[1]
        if math.hypot(nx, ny) > 0.82
        else (moss[4] if (x + y) % 3 == 0 else (cha[5] if nx + ny < 0 else cha[3])),
    )
    cv.px(24, 22, orange[4])
    cv.px(32, 22, orange[4])
    # Domed gold-bronze censer lid + delicate curling white incense smoke
    cv.hline(26, 30, 21, orange[4])
    cv.hline(27, 29, 20, orange[5])
    cv.px(28, 19, orange[5])
    cv.px(28, 17, white[6])
    cv.px(29, 16, cwhite[4])
    cv.px(28, 15, white[5])

    # 3) Spread Folding Fan on Display Stand (cx=40.5, cy=25.0 — bamboo ribs + lotus painting, zero text!)
    for y in range(19, 26):
        for x in range(34, 48):
            dx = x - 40.5
            dy = y - 25.5
            r = math.hypot(dx, dy * 1.25)
            if 2.2 <= r <= 7.2 and dy <= 0:
                ang_step = int(round(math.atan2(-dy, dx) * 5.0))
                if r >= 6.3:
                    cv.px(x, y, teal[2])
                elif ang_step % 2 == 0 and r < 3.6:
                    cv.px(x, y, cha[5])
                else:
                    cv.px(x, y, white[6] if dx < 0 else kinari[4])
    # Pink lotus bud & jade leaf brushwork on fan face (zero text!)
    cv.px(39, 21, pink[3])
    cv.px(40, 21, pink[4])
    cv.px(38, 22, midori[4])
    cv.px(42, 22, midori[3])
    cv.hline(39, 42, 25, cha[6])
    cv.px(40, 26, cha[2])

    # 4) Martial Relic Jian Sword in Jade-Inlaid Scabbard + Flowing Crimson Silk Tassels (x=22..51, y=28..36)
    # Low darkwood sword rests
    cv.vline(27, 28, 30, dwood[0])
    cv.vline(40, 28, 30, dwood[0])
    # Scabbard body (x=22..42, y=28..29) with celadon jade slide & brass fittings
    cv.hline(22, 42, 28, dwood[2])
    cv.hline(22, 42, 29, dwood[0])
    for bx_f in (22, 31, 41):
        cv.vline(bx_f, 28, 29, orange[4])
    cv.hline(32, 35, 28, teal[5])
    # Partial gleam of polished steel blade + golden cloud guard + hilt (x=42..48, y=27..30)
    cv.hline(42, 43, 28, steel[6])
    cv.vline(44, 27, 30, orange[5])
    cv.hline(45, 47, 28, cha[5])
    cv.px(48, 28, teal[4])
    # Twin flowing crimson & gold sword tassels draping over front table edge (x=47..50, y=29..36)
    cv.px(48, 29, orange[5])
    cv.line(48, 30, 47, 35, red[3])
    cv.line(49, 30, 50, 36, red[4])
    cv.px(47, 36, orange[4])
    cv.px(50, 36, orange[4])


def build_jade_curio_peddler_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_curio_rear_rack_and_silk_table(cv, pal)
    _draw_jade_bi_discs_censer_fan_and_sword(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. mu-f18-prop-sect-dragon-banner-pair.png (3x5 = 48x80px, type: "prop")
#    Pair of Tall Vermilion-Lacquer Tournament Flagpoles flying fluttering
#    crimson-and-gold Dragon/Cloud Sect Banners (dragon crest, zero Hanja!).
# ===========================================================================


def _draw_single_flagpole_and_stone_plinth(
    cv: PixelCanvas,
    pal: PaletteBank,
    pole_x: int,
) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    pave = pal.ramp("pavement")
    brick = pal.ramp("brick")
    red = pal.ramp("red")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    kuro = pal.ramp("kuro")
    white = pal.ramp("white")

    # Grounded 2-tone contact shadow under carved bluestone flagpole pedestal
    cv.contact_shadow_ellipse(pole_x + 1.0, 75.2, 8.2, 3.2, asph[0], asph[1])

    # Stepped Carved Bluestone Pedestal (`협석 기단`, pole_x-5 .. pole_x+7, y=64..76)
    x0, x1 = pole_x - 5, pole_x + 7
    # Lower bluestone plinth slab (y=72..76)
    cv.rect(x0, 72, x1, 76, stone[3])
    cv.frame(x0, 72, x1, 76, stone[0])
    cv.hline(x0 + 1, x1 - 1, 72, stone[5])
    cv.hline(x0 + 1, x1 - 1, 75, pave[1])

    # Generous 3/4 Octagonal Lotus-Carved Upper Plinth Deck (x0+1 .. x1-1, y=65..71)
    cv.rect(x0 + 1, 65, x1 - 1, 71, stone[4])
    cv.frame(x0 + 1, 65, x1 - 1, 71, stone[0])
    cv.hline(x0 + 2, x1 - 2, 66, stone[6])
    cv.hline(x0 + 2, x1 - 2, 67, stone[5])
    # Lotus petal relief notches along waist (y=69..70)
    for lx in range(x0 + 2, x1 - 1, 2):
        cv.px(lx, 69, stone[6])
        cv.px(lx, 70, pave[2])

    # Twin Vertical Bluestone Cheek-Clamps (`협석`) gripping vermilion pole + iron pins
    for cx_clamp in (pole_x - 2, pole_x + 3):
        cv.rect(cx_clamp, 59, cx_clamp + 1, 68, stone[4])
        cv.vline(cx_clamp if cx_clamp < pole_x else cx_clamp + 1, 59, 68, stone[0])
        cv.px(cx_clamp, 59, stone[6])
    # Heavy forged iron/brass cross-bolts through cheek stones & pole
    for py_bolt in (61, 65):
        cv.hline(pole_x - 2, pole_x + 4, py_bolt, kuro[1])
        cv.px(pole_x + 1, py_bolt, orange[4])

    # Tall Vermilion-Lacquer Tournament Flagpole (pole_x .. pole_x+2, y=8..69)
    for y in range(8, 70):
        cv.px(pole_x, y, brick[4] if y % 9 != 0 else orange[5])
        cv.px(pole_x + 1, y, red[2] if y % 9 != 0 else orange[4])
        cv.px(pole_x + 2, y, brick[0] if y % 9 != 0 else cha[2])

    # Golden Lotus Cup & Flaming Spear Finial atop pole (y=2..8)
    cv.hline(pole_x - 1, pole_x + 3, 8, orange[3])
    cv.hline(pole_x, pole_x + 2, 7, orange[5])
    cv.vline(pole_x + 1, 2, 6, orange[5])
    cv.px(pole_x + 1, 2, white[6])
    cv.px(pole_x, 5, orange[4])
    cv.px(pole_x + 2, 5, orange[3])
    # Top wind-whipped crimson silk pennant streamer flying rightwards (y=4..7)
    for dx_s, dy_s in ((2, 5), (3, 5), (4, 6), (5, 6), (6, 5), (7, 6)):
        cv.px(pole_x + dx_s, dy_s, red[4] if dx_s < 5 else red[3])


def _draw_fluttering_dragon_banner(
    cv: PixelCanvas,
    pal: PaletteBank,
    pole_x: int,
    variant: int,
) -> None:
    dwood = pal.ramp("darkwood")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    teal = pal.ramp("teal")
    white = pal.ramp("white")

    # Cantilevered golden-tipped lacquer crossbar hanging banner to the right of pole
    bx0 = pole_x + 3
    bx1 = pole_x + 16
    cv.hline(pole_x - 1, bx1 + 1, 11, dwood[0])
    cv.hline(pole_x, bx1, 12, orange[4])
    cv.px(bx1 + 1, 12, orange[5])
    # Brass suspension rings along top edge
    for rx in range(bx0 + 1, bx1, 3):
        cv.px(rx, 13, orange[5])

    # Fluttering Crimson & Gold Silk Tournament Banner (`y=14..60`, S-wave wind ripple)
    for y in range(14, 61):
        wave = int(round(math.sin((y - 14) * 0.24 + variant * 0.8) * 1.25))
        x_left = bx0 + max(0, wave // 2)
        x_right = bx1 + wave
        # Twin swallowtail bottom tails below y=53
        mid_x = (x_left + x_right) // 2
        for x in range(x_left, x_right + 1):
            if y >= 53:
                notch_half = (y - 52) // 2 + 1
                if abs(x - mid_x) < notch_half:
                    continue
            # Serrated golden dragon-flame border teeth on outer fluttering right edge
            is_flame_tooth = (x == x_right and (y % 4 in (1, 2)))
            if is_flame_tooth:
                cv.px(x, y, orange[5] if y % 2 == 1 else orange[3])
                continue
            if x == x_left or y == 14:
                cv.px(x, y, maple[0])
            elif x == x_right - 1 or x == x_left + 1 or y in (15, 52):
                # Rich golden brocade border frame
                cv.px(x, y, orange[4] if (x + y) % 2 == 0 else cha[6])
            elif y > 53 and (abs(x - mid_x) == (y - 52) // 2 + 1 or y == 60):
                cv.px(x, y, orange[4])
            else:
                # Wind-rippled crimson silk shading
                shade_band = math.cos((y - 14) * 0.24 + variant * 0.8)
                if shade_band > 0.35:
                    cv.px(x, y, red[4] if x < mid_x + 2 else red[3])
                elif shade_band > -0.35:
                    cv.px(x, y, red[3] if x < mid_x else maple[3])
                else:
                    cv.px(x, y, maple[2])

        # Golden tassels hanging from swallowtail tips at y=61..62
        if y == 60:
            cv.px(x_left + 1, 61, orange[5])
            cv.px(x_left + 1, 62, red[3])
            cv.px(x_right - 1, 61, orange[5])
            cv.px(x_right - 1, 62, red[3])

    # Sinuous Golden Cloud-Dragon Pictorial Crest (ZERO Hanja / ZERO text!)
    cx_base = bx0 + 6
    # Flaming pearl of wisdom near top of banner (`여의주`)
    cv.rect(cx_base, 18, cx_base + 1, 19, white[6])
    cv.px(cx_base - 1, 19, orange[5])
    cv.px(cx_base + 2, 18, orange[5])
    cv.px(cx_base, 17, orange[4])

    # Horned Dragon Head + S-Curved Coiled Golden Spine & Claws (y=22..48)
    # Dragon horns & open jaws below pearl
    cv.px(cx_base - 2, 22, orange[5])
    cv.px(cx_base + 2, 22, orange[5])
    cv.rect(cx_base - 1, 23, cx_base + 2, 25, orange[5])
    cv.px(cx_base + 1, 24, teal[5])  # Jade dragon eye glint
    # Sinuous S-curved golden dragon body winding down banner center
    for dy_d in range(26, 48):
        phase = (dy_d - 26) * 0.36 + (0.0 if variant == 0 else 0.7)
        dx_d = int(round(math.sin(phase) * 2.6))
        sx = cx_base + dx_d
        cv.px(sx, dy_d, orange[5])
        cv.px(sx + 1, dy_d, cha[7] if dy_d % 2 == 0 else orange[4])
        if dy_d % 3 == 0:
            # Dorsal golden fin spikes
            cv.px(sx - 1, dy_d, orange[3])
    # Outstretched 3-toed dragon claws & auspicious celadon cloud curls (`운문`)
    for cy_cloud, ox in ((29, -3), (36, 3), (43, -2)):
        cv.px(cx_base + ox, cy_cloud, teal[5])
        cv.px(cx_base + ox + (1 if ox < 0 else -1), cy_cloud + 1, teal[4])
    #Lotus/flame tail flourish at bottom of crest (y=48..50)
    cv.hline(cx_base - 1, cx_base + 2, 49, orange[4])
    cv.px(cx_base, 50, orange[5])


def build_sect_dragon_banner_pair(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 80)
    # Left tournament flagpole & Rising Cloud-Dragon banner
    _draw_single_flagpole_and_stone_plinth(cv, pal, pole_x=6)
    _draw_fluttering_dragon_banner(cv, pal, pole_x=6, variant=0)
    # Right tournament flagpole & Coiled Cloud-Dragon banner
    _draw_single_flagpole_and_stone_plinth(cv, pal, pole_x=28)
    _draw_fluttering_dragon_banner(cv, pal, pole_x=28, variant=1)
    return cv.to_image()


# ===========================================================================
# 4. mu-f18-prop-bronze-tripod-censer.png (3x4 = 48x64px, type: "prop")
#    Monumental Courtyard Three-Legged Bronze Ding Censer with dragon-ear
#    handles, carved lid & curling incense smoke on stone plinth.
# ===========================================================================


def _draw_lotus_bluestone_plinth(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    pave = pal.ramp("pavement")
    kawara = pal.ramp("kawara")

    # Grounded 2-tone contact shadow around monumental octagonal courtyard plinth
    cv.contact_shadow_ellipse(24.0, 58.2, 20.5, 4.5, asph[0], asph[1])

    # Lower Octagonal Bluestone Step Base (y=51..60, x=5..42)
    for y in range(51, 61):
        chamfer = max(0, 53 - y) * 2
        x0 = 5 + chamfer
        x1 = 42 - chamfer
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 60:
                cv.px(x, y, stone[0])
            elif y == 51:
                cv.px(x, y, stone[5] if x < 26 else stone[4])
            elif y == 59:
                cv.px(x, y, pave[1])
            elif x < 14:
                cv.px(x, y, stone[4])
            elif x > 33:
                cv.px(x, y, pave[2])
            else:
                cv.px(x, y, stone[3] if (x - 8) % 9 != 0 else stone[1])

    # Upper Carved Lotus-Petal Waist & Generous 3/4 Stone Platform (cx=23.5, cy=48.2, rx=16.5, ry=5.5)
    for y in range(47, 54):
        hw = int(round(math.sqrt(max(0.0, 1.0 - ((y - 49.5) / 5.2) ** 2)) * 16.0))
        x0, x1 = 24 - hw, 23 + hw
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 53:
                cv.px(x, y, stone[0])
            elif (x - 24) % 4 == 0:
                # Carved lotus petal ridge
                cv.px(x, y, stone[5] if x < 26 else stone[4])
            else:
                cv.px(x, y, kawara[4] if x < 24 else stone[2])

    # Sunlit 3/4 Elliptical Bluestone Top Deck where the 3 bronze Ding feet rest
    def _deck_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.88:
            return stone[0]
        if d > 0.74:
            return stone[5] if (nx + ny < 0) else stone[3]
        # Engraved inner octagonal ring on stone platform
        if 0.48 <= d <= 0.56:
            return stone[3]
        return stone[6] if (nx * 0.6 + ny * 0.8 < -0.1) else stone[5]

    cv.fill_ellipse(23.5, 47.2, 16.2, 5.2, _deck_shader)


def _draw_tripod_bronze_ding_and_smoke(cv: PixelCanvas, pal: PaletteBank) -> None:
    cha = pal.ramp("cha")
    soil = pal.ramp("soil")
    moss = pal.ramp("moss")
    midori = pal.ramp("midori")
    teal = pal.ramp("teal")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    stone = pal.ramp("stone")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # Small cast shadows directly under each of the 3 bronze tripod feet on the stone deck
    for sx, sy in ((13, 48), (34, 48), (24, 50)):
        cv.hline(sx - 2, sx + 2, sy, stone[2])

    # 1) Rear/Center-Front Third Bronze Tripod Leg (`삼족` center leg at x=22..25, y=40..50)
    for y in range(40, 50):
        cv.px(22, y, cha[0])
        cv.px(23, y, cha[4] if y < 45 else moss[3])
        cv.px(24, y, cha[2])
        cv.px(25, y, cha[0])
    cv.hline(22, 25, 50, cha[0])
    cv.rect(23, 42, 24, 43, orange[4])

    # 2) Globular Cast-Bronze Ding Belly (`cx=23.5, cy=32.5, rx=13.2, ry=8.8`)
    def _belly_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.89:
            return cha[0]
        # Archaic inlaid gold-bronze spiral cloud / geometric taotie band around equator (ZERO text!)
        if -0.22 <= ny <= 0.24:
            if abs(ny + 0.20) < 0.08 or abs(ny - 0.20) < 0.08:
                return orange[4] if nx < 0.3 else cha[5]
            if (x + y) % 4 == 0 and abs(nx) < 0.72:
                return orange[5] if nx < 0 else orange[3]
            return midori[2] if nx > 0.2 else moss[2]
        # Rich antique bronze patinated with celadon-verdigris highlights top-left
        lit = -0.65 * nx - 0.55 * ny
        if lit > 0.36:
            return midori[5] if (x + y) % 3 == 0 else cha[6]
        if lit > 0.02:
            return moss[3] if (x * 3 + y) % 4 == 0 else cha[4]
        if lit > -0.35:
            return soil[2] if (x + y) % 3 != 0 else midori[2]
        return cha[1]

    cv.fill_ellipse(23.5, 32.5, 13.2, 8.8, _belly_shader)
    # Raised central bronze flange ridge (`비릉`) with golden notches down front of belly
    for y in range(27, 40):
        cv.px(23, y, orange[5] if y % 2 == 0 else cha[6])
        cv.px(24, y, cha[2])

    # 3) Left & Right Muscular Cabriole Beast-Head Bronze Legs (`x=11..16` & `x=31..36`, `y=36..48`)
    for side, base_x in ((-1, 13), (1, 34)):
        for dy in range(12):
            y = 37 + dy
            curve = -1 if 3 <= dy <= 7 else 0
            cx = base_x + side * curve
            cv.px(cx - 2, y, cha[0])
            cv.px(cx - 1, y, cha[5] if side < 0 else moss[3])
            cv.px(cx, y, moss[4] if dy < 5 else cha[4])
            cv.px(cx + 1, y, cha[2])
            cv.px(cx + 2, y, cha[0])
        # Golden lion/dragon knee boss on upper leg (`수면문`)
        cv.rect(base_x - 1, 37, base_x + 1, 39, orange[4])
        cv.px(base_x, 38, orange[5])
        # Flared bronze paw foot planted on bluestone deck
        cv.hline(base_x - 2, base_x + 2, 48, cha[0])
        cv.hline(base_x - 1, base_x + 1, 47, orange[3])

    # 4) Twin Sculpted Dragon-Ear Handles (`쌍룡이`, left `x=6..11`, right `x=36..41`, `y=20..30`)
    for side, attach_x in ((-1, 11), (1, 36)):
        cv.hline(min(attach_x, attach_x + side * 4), max(attach_x, attach_x + side * 4), 21, orange[5])
        cv.hline(min(attach_x, attach_x + side * 4), max(attach_x, attach_x + side * 4), 29, cha[3])
        cv.px(attach_x + side * 4, 20, orange[4])
        for step in range(9):
            y = 21 + step
            hx = attach_x + side * 4
            cv.px(hx + side, y, cha[0])
            cv.px(hx, y, orange[5] if (side < 0 or step < 4) else orange[4])
            cv.px(hx - side, y, cha[5] if step % 2 == 0 else moss[3])
            if step in (1, 7):
                cv.px(hx - side * 2, y, orange[4])

    # 5) 3/4 Bronze Rim Collar + Pierced Openwork Dome Lid & Coiled Dragon Finial (`y=14..27`)
    cv.fill_ellipse(
        23.5,
        24.8,
        12.0,
        3.8,
        lambda x, y, nx, ny: cha[0]
        if math.hypot(nx, ny) > 0.85
        else (orange[5] if (nx + ny < -0.15) else orange[3]),
    )
    # Pierced bronze dome lid (`x=13..34, y=17..25`) with glowing amber incense coals inside vents
    cv.fill_ellipse(
        23.5,
        22.2,
        9.8,
        4.6,
        lambda x, y, nx, ny: cha[0]
        if math.hypot(nx, ny) > 0.86
        else (
            orange[5]
            if (y in (21, 23) and x in (19, 23, 27))
            else (red[3] if (y == 22 and x in (21, 25)) else (moss[4] if nx + ny < 0 else cha[3]))
        ),
    )
    # Sculpted Golden Coiled-Dragon / Lotus Lid Crown Finial (`x=20..27, y=14..18`)
    cv.rect(21, 16, 26, 18, orange[4])
    cv.hline(22, 25, 15, orange[5])
    cv.hline(23, 24, 14, white[6])
    cv.px(20, 17, cha[1])
    cv.px(27, 17, cha[1])

    # 6) Graceful Twin Curling Incense Smoke Plumes (`향연`, y=2..13, binary alpha=255!)
    smoke_main = [
        (22, 13), (21, 12), (20, 11), (20, 10), (21, 9), (23, 8),
        (25, 7), (26, 6), (25, 5), (23, 4), (22, 3), (23, 2),
    ]
    for idx_s, (sx, sy) in enumerate(smoke_main):
        cv.px(sx, sy, white[6] if idx_s % 2 == 0 else cwhite[5])
        if 2 <= idx_s <= 8:
            cv.px(sx + 1, sy, cwhite[4] if idx_s < 6 else teal[5])
    # Secondary gentle right smoke wisp
    for sx, sy in ((26, 13), (27, 12), (28, 11), (27, 10), (26, 9)):
        cv.px(sx, sy, cwhite[4] if sy > 10 else white[5])


def build_bronze_tripod_censer(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_lotus_bluestone_plinth(cv, pal)
    _draw_tripod_bronze_ding_and_smoke(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. mu-f18-prop-stone-chess-pavilion-set.png (3x2 = 48x32px, type: "prop")
#    Garden Carved Bluestone Weiqi/Go Table & 4 Drum Stools with black/white
#    stone bowls & celadon teapot.
# ===========================================================================


def _draw_carved_bluestone_drum_stool(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: float,
    top_cy: float,
    rx: float,
    ry: float,
    body_h: int,
) -> None:
    stone = pal.ramp("stone")
    pave = pal.ramp("pavement")

    x0 = int(round(cx - rx))
    x1 = int(round(cx + rx))
    y_top = int(round(top_cy))
    y_bot = y_top + body_h

    # Barrel-curved carved bluestone drum body (`석고돈`) with relief bead band & pierced window
    for y in range(y_top + 1, y_bot + 1):
        bulge = 1 if (2 <= y - y_top <= body_h - 2) else 0
        bx0 = x0 - bulge + 1
        bx1 = x1 + bulge - 1
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1) or y == y_bot:
                cv.px(x, y, stone[0])
            elif y == y_top + 2 or y == y_bot - 1:
                # Relief drum-nail bead stud ring (`고정문`)
                cv.px(x, y, stone[5] if (x % 2 == 0) else stone[2])
            elif abs(x - cx) <= 1.1 and (y_top + 3 <= y <= y_bot - 2):
                # Pierced decorative dark aperture in barrel side
                cv.px(x, y, stone[0])
            elif x < cx - 0.5:
                cv.px(x, y, stone[4])
            else:
                cv.px(x, y, pave[2])

    # Generous 3/4 Elliptical Polished Bluestone Stool Seat Top
    def _seat_shader(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return stone[0]
        if d > 0.55:
            return stone[5] if (nx + ny < 0) else stone[3]
        return stone[6] if (nx + ny < 0.15) else stone[5]

    cv.fill_ellipse(cx, top_cy, rx, ry, _seat_shader)


def _draw_bluestone_weiqi_table_and_tea_set(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    pave = pal.ramp("pavement")
    kawara = pal.ramp("kawara")
    white = pal.ramp("white")
    ink = pal.ramp("ink")
    dwood = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    teal = pal.ramp("teal")
    midori = pal.ramp("midori")

    # Grounded 2-tone contact shadows under all 4 drum stools & central table pedestal
    cv.contact_shadow_ellipse(8.5, 14.5, 5.0, 2.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(38.5, 14.5, 5.0, 2.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(23.5, 25.8, 9.2, 3.2, asph[0], asph[1])
    cv.contact_shadow_ellipse(6.5, 28.5, 5.2, 2.3, asph[0], asph[1])
    cv.contact_shadow_ellipse(40.5, 28.5, 5.2, 2.3, asph[0], asph[1])

    # Back Pair of Carved Bluestone Drum Stools (drawn BEFORE table so tabletop overlaps naturally)
    _draw_carved_bluestone_drum_stool(cv, pal, cx=8.5, top_cy=6.2, rx=3.8, ry=2.0, body_h=8)
    _draw_carved_bluestone_drum_stool(cv, pal, cx=38.5, top_cy=6.2, rx=3.8, ry=2.0, body_h=8)

    # Central Lotus-Carved Octagonal Bluestone Pedestal Column (x=17..30, y=16..27)
    cv.rect(16, 24, 31, 27, stone[3])
    cv.frame(16, 24, 31, 27, stone[0])
    cv.hline(17, 30, 24, stone[5])
    cv.hline(17, 30, 26, pave[1])
    # Carved lotus-petal pedestal base ring (y=23)
    for lx in range(18, 30, 2):
        cv.px(lx, 23, stone[5])
        cv.px(lx + 1, 23, stone[2])
    for y in range(16, 23):
        waist = 1 if y in (19, 20) else 0
        for x in range(18 + waist, 30 - waist):
            if x in (18 + waist, 29 - waist):
                cv.px(x, y, stone[0])
            elif y == 19:
                cv.px(x, y, stone[5] if x < 24 else stone[3])
            else:
                cv.px(x, y, stone[4] if x < 24 else pave[2])

    # Carved Stone Table Apron Rim (`y=12..17`, sculpted 3D slab edge with bead relief)
    def _apron_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.89:
            return stone[0]
        if y == 15 and x % 3 == 0:
            return stone[5] if x < 25 else stone[3]
        if x < 21:
            return stone[4]
        if x < 27:
            return kawara[4]
        return pave[2]

    cv.fill_ellipse(23.5, 13.0, 13.4, 6.8, _apron_shader)

    # Wide Generous 3/4 Polished Bluestone Tabletop (`cx=23.5, cy=10.6, rx=13.4, ry=6.5`)
    def _tabletop_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.89:
            return stone[0]
        if d > 0.77:
            return stone[6] if (nx + ny < 0) else stone[4]
        return stone[5] if (nx + ny < 0.15) else stone[4]

    cv.fill_ellipse(23.5, 10.6, 13.4, 6.5, _tabletop_shader)

    # Inlaid Warm Kaya-Wood / Ochre Stone Weiqi Board on Center of Table (`x=17..30, y=7..14`)
    cv.rect(17, 7, 30, 14, cha[7])
    cv.frame(17, 7, 30, 14, cha[2])
    # Fine 2px-spaced grid lines across board so both black & white Go stones pop clearly!
    for gx in range(19, 30, 2):
        cv.vline(gx, 8, 13, cha[5])
    for gy in (9, 11, 13):
        cv.hline(18, 29, gy, cha[5])

    # Mid-Game Joseki Clusters of Glossy Black (`ink[0]`) & Snowy-White (`white[6]`) Go Stones
    black_stones = [(19, 8), (20, 9), (21, 9), (25, 10), (27, 11), (25, 12), (21, 12), (23, 13)]
    white_stones = [(21, 8), (22, 9), (26, 9), (27, 10), (23, 10), (20, 11), (26, 12), (24, 11)]
    for bx, by in black_stones:
        cv.px(bx, by, ink[0])
    for wx, wy in white_stones:
        cv.px(wx, wy, white[6])

    # Two Turned Wooden Go Stone Bowls (`바둑통`):
    # Left darkwood bowl brimming with white clam-shell stones (`x=13..15, y=8..10`)
    cv.rect(13, 8, 15, 10, dwood[2])
    cv.hline(13, 14, 8, white[6])
    cv.px(15, 10, dwood[0])
    # Lower-right warm jujube-wood bowl brimming with black slate stones (`x=31..33, y=12..14`)
    cv.rect(31, 12, 33, 14, orange[3])
    cv.hline(31, 32, 12, ink[0])
    cv.px(33, 14, cha[1])

    # Glazed Celadon Teapot & Twin Tiny Celadon Teacups (`x=31..35, y=7..11` & `x=14..15, y=12..13`)
    cv.rect(32, 8, 34, 10, teal[4])
    cv.px(32, 8, midori[6])
    cv.px(33, 7, orange[4])  # Brass lid finial
    cv.px(31, 9, teal[5])    # Spout
    cv.px(35, 9, teal[2])    # Handle
    # Faint warm tea steam curl above celadon spout + second teacup
    cv.px(31, 6, white[6])
    cv.px(32, 5, white[5])
    cv.rect(14, 12, 15, 13, teal[4])
    cv.px(14, 12, white[6])
    cv.rect(33, 11, 34, 12, teal[3])
    cv.px(33, 11, midori[6])

    # Front Pair of Carved Bluestone Drum Stools (`cx=6.5` & `cx=40.5`, foreground)
    _draw_carved_bluestone_drum_stool(cv, pal, cx=6.5, top_cy=19.2, rx=4.2, ry=2.2, body_h=9)
    _draw_carved_bluestone_drum_stool(cv, pal, cx=40.5, top_cy=19.2, rx=4.2, ry=2.2, body_h=9)
    # Subtle sunlit rim glints on foreground drum stool collars
    cv.px(4, 21, stone[6])
    cv.px(38, 21, stone[6])


def build_stone_chess_pavilion_set(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_bluestone_weiqi_table_and_tea_set(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. mu-f18-prop-jianghu-bounty-board.png (4x3 = 64x48px, type: "prop")
#    Celadon-Tiled Rosewood Martial Notice & Wanted Board pinned with portrait
#    sketches, crimson wax-seal scrolls & bronze gong on side (zero letters!).
# ===========================================================================


def _draw_rosewood_board_frame_and_celadon_roof(cv: PixelCanvas, pal: PaletteBank) -> None:
    asph = pal.ramp("asphalt")
    stone = pal.ramp("stone")
    pave = pal.ramp("pavement")
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cedar = pal.ramp("cedar")
    brick = pal.ramp("brick")
    tile = pal.ramp("tile")
    teal = pal.ramp("teal")

    # Grounded 2-tone contact shadow under main board plinths & side gong frame
    cv.contact_shadow_ellipse(27.5, 43.2, 23.5, 3.8, asph[0], asph[1])
    cv.contact_shadow_ellipse(55.0, 43.0, 7.2, 2.8, asph[0], asph[1])

    # Carved Bluestone Pillar Plinths (`주초석`, left `x=6..12`, right `x=42..48`, gong `x=56..60`)
    for px0, px1 in ((6, 12), (42, 48), (56, 60)):
        cv.rect(px0, 39, px1, 44, stone[3])
        cv.frame(px0, 39, px1, 44, stone[0])
        cv.hline(px0 + 1, px1 - 1, 39, stone[5])
        cv.hline(px0 + 1, px1 - 1, 43, pave[1])

    # Heavy Rosewood Pillars (`x=7..10` and `x=44..47`, `y=15..40`) + lower tie beam
    for lx in (7, 44):
        cv.rect(lx, 15, lx + 3, 40, dwood[2])
        cv.vline(lx, 15, 40, dwood[0])
        cv.vline(lx + 1, 16, 39, wood[4])
        cv.vline(lx + 3, 15, 40, dwood[0])
    cv.rect(11, 36, 43, 38, dwood[2])
    cv.hline(11, 43, 36, wood[4])
    cv.hline(11, 43, 38, dwood[0])

    # Recessed Rosewood & Weathered Cedar Bulletin Panel (`x=11..43, y=16..35`)
    for y in range(16, 36):
        for x in range(11, 44):
            if y == 16 or x in (11, 43):
                cv.px(x, y, dwood[0])
            elif y == 17:
                cv.px(x, y, dwood[1])
            elif (y - 18) % 5 == 0:
                cv.px(x, y, fwood[1])
            else:
                cv.px(x, y, cedar[2] if (x + y) < 48 else fwood[2])

    # Vermilion Architrave Beam & Dougong Brackets under Eave (`x=6..48, y=14..16`)
    cv.rect(6, 14, 48, 15, brick[3])
    cv.hline(6, 48, 15, dwood[0])
    for bx in (9, 19, 27, 35, 45):
        cv.rect(bx - 1, 14, bx + 1, 16, wood[4])
        cv.px(bx, 16, dwood[0])

    # Sweeping 3/4 Celadon-Glazed Jiangnan Overhang Roof (`청기와 지붕`, `x=2..52, y=2..14`)
    for y in range(5, 14):
        spread = (y - 5) // 2
        x0 = max(2, 6 - spread)
        x1 = min(52, 48 + spread)
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, tile[0])
                continue
            rib = (x - 6) % 3
            if rib == 0:
                cv.px(x, y, teal[5] if y < 9 else teal[4])
            elif rib == 1:
                cv.px(x, y, tile[4] if y < 10 else tile[3])
            else:
                cv.px(x, y, tile[1] if y > 7 else tile[2])
    # Upturned flying eave tips (`비첨`) cleanly flaring outward at left (x=1..3, y=11..13) & right (x=51..53, y=11..13)
    cv.rect(2, 12, 3, 13, teal[4])
    cv.px(1, 11, teal[5])
    cv.px(2, 11, tile[0])
    cv.rect(51, 12, 52, 13, teal[4])
    cv.px(53, 11, teal[5])
    cv.px(52, 11, tile[0])

    # Round celadon lotus eave-end tiles (`수막새`) along y=14 drip line
    for x in range(3, 52):
        if (x - 6) % 3 == 0:
            cv.px(x, 14, teal[5])
        else:
            cv.px(x, 14, tile[0])

    # Ornate Celadon Main Ridge Beam (`용마루`, x=5..49, y=3..5) + Owl-Tail Finials (`치미`)
    cv.rect(6, 3, 48, 5, tile[2])
    cv.hline(7, 47, 3, tile[5])
    cv.hline(6, 48, 5, tile[0])
    # Upturned dragon/owl-tail ridge finials (`치미`) at ends (x=4..6 and x=48..50, y=2..5)
    for fx0, dir_s in ((5, -1), (49, 1)):
        cv.rect(fx0, 2, fx0 + dir_s, 4, teal[4])
        cv.px(fx0 + dir_s, 2, teal[5])
        cv.px(fx0, 5, tile[0])


def _draw_wanted_portraits_scrolls_and_bronze_gong(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    brick = pal.ramp("brick")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    teal = pal.ramp("teal")
    steel = pal.ramp("steel")
    ink = pal.ramp("ink")
    stone = pal.ramp("stone")
    white = pal.ramp("white")
    kinari = pal.ramp("kinari")

    # 1) Left Large Wanted Outlaw Portrait Sketch (`x=13..22, y=18..32` — ZERO text!)
    for y in range(18, 33):
        for x in range(13, 23):
            if x == 22 and y >= 31:
                continue  # Torn bottom-right corner
            if x == 22 or y == 32:
                cv.px(x, y, kinari[2])
            else:
                cv.px(x, y, white[6] if (x + y) < 39 else kinari[4])
    cv.px(17, 18, steel[5])  # Iron pin tack at top center
    # Ink portrait bust of conical-bamboo-hatted Jianghu outlaw (`삿갓 자객`, x=15..20, y=20..28)
    cv.hline(16, 19, 20, cha[4])
    cv.hline(14, 21, 21, cha[5])
    cv.hline(15, 20, 22, ink[0])  # Shadow under hat brim
    cv.rect(16, 23, 19, 25, kinari[3])  # Face silhouette
    cv.px(17, 24, ink[0])
    cv.px(19, 24, ink[0])
    cv.hline(15, 20, 26, ink[1])  # Crossed martial collar & shoulders
    cv.rect(15, 27, 20, 28, ink[2])
    cv.px(17, 27, white[5])
    # Round crimson cinnabar seal stamp in lower-right corner (`x=19..20, y=29..30`)
    cv.rect(19, 29, 20, 30, red[3])

    # 2) Center Imperial/Sect Silk Scroll with Crossed-Swords Emblem & Wax Seal (`x=24..33, y=18..34`)
    # Top & bottom golden brocade scroll rollers (`x=23..34, y=18` and `y=33`)
    cv.hline(23, 34, 18, orange[4])
    cv.px(23, 18, orange[5])
    cv.px(34, 18, orange[3])
    cv.rect(24, 19, 33, 32, kinari[5])
    cv.vline(33, 19, 32, kinari[3])
    cv.hline(23, 34, 33, orange[4])
    # Pictorial Crossed-Jian Blades & Jade Lotus Medallion (ZERO text lines!)
    cv.line(26, 21, 31, 26, steel[4])
    cv.line(31, 21, 26, 26, steel[5])
    cv.px(28, 23, teal[4])
    cv.px(29, 23, teal[5])
    cv.px(26, 26, orange[4])
    cv.px(31, 26, orange[4])
    # Large Crimson Wax Seal (`인장`) + twin trailing crimson ribbons (`y=28..35`)
    cv.rect(27, 28, 30, 30, red[2])
    cv.rect(28, 28, 29, 29, red[4])
    cv.vline(27, 31, 35, red[3])
    cv.vline(30, 31, 34, maple[3])

    # 3) Upper-Right Bounty Coin Emblem Slip (`x=35..41, y=19..25` — golden coin icon, zero text)
    cv.rect(35, 19, 41, 25, white[5])
    cv.px(38, 19, steel[4])
    cv.frame(37, 21, 39, 23, orange[4])
    cv.px(38, 22, dwood[1])

    # 4) Lower-Right Parchment Pinned with a Gleaming Throwing Dagger (`비수`, `x=35..42, y=26..34`)
    cv.rect(35, 27, 41, 34, kinari[4])
    cv.vline(41, 27, 34, kinari[2])
    cv.rect(36, 31, 38, 32, red[3])  # Crimson wax seal
    # Diagonal steel throwing dagger stuck into top-right of notice (`x=38..42, y=25..29`)
    cv.line(38, 29, 41, 26, steel[6])
    cv.px(38, 29, dwood[0])
    cv.px(41, 26, orange[4])
    cv.px(42, 25, red[4])  # Red dagger pommel tassel

    # 5) Side Rosewood Gallows Bracket & Suspended Burnished Bronze Martial Gong (`징`, `x=48..61, y=18..40`)
    cv.rect(48, 18, 60, 20, dwood[2])
    cv.hline(48, 60, 18, brick[3])
    cv.hline(48, 60, 20, dwood[0])
    # Diagonal wood brace + outer support post (`x=57..59, y=20..40`)
    cv.line(48, 23, 51, 20, wood[3])
    cv.rect(57, 20, 59, 40, dwood[2])
    cv.vline(57, 20, 40, dwood[0])
    cv.vline(58, 21, 39, wood[4])
    cv.vline(59, 20, 40, dwood[0])

    # Twin crimson suspension cords holding circular hammered bronze gong (`cx=52.5, cy=28.5, r=4.6`)
    cv.vline(50, 21, 24, red[3])
    cv.vline(55, 21, 24, red[3])

    def _gong_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.82:
            return cha[1]
        if d < 0.30:
            # Raised central hammered boss (`징 배꼽`)
            return white[6] if (nx + ny < 0) else orange[5]
        if 0.52 <= d <= 0.65:
            return orange[3]
        lit = -0.65 * nx - 0.65 * ny
        if lit > 0.35:
            return white[6] if (lit > 0.55 and d < 0.70) else orange[5]
        if lit > -0.15:
            return orange[4]
        return cha[5]

    cv.fill_ellipse(52.5, 28.5, 4.7, 4.9, _gong_shader)

    # Padded crimson-head wooden gong mallet hanging beside post (`x=59..61, y=24..33`)
    cv.vline(60, 23, 30, cha[6])
    cv.rect(59, 30, 61, 32, red[3])
    cv.px(60, 31, red[4])


def build_jianghu_bounty_board(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_rosewood_board_frame_and_celadon_roof(cv, pal)
    _draw_wanted_portraits_scrolls_and_bronze_gong(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("mu-f18-prop-steamed-bun-noodle-stall.png", (64, 48), build_steamed_bun_noodle_stall),
    ("mu-f18-prop-jade-curio-peddler-stall.png", (64, 48), build_jade_curio_peddler_stall),
    ("mu-f18-prop-sect-dragon-banner-pair.png", (48, 80), build_sect_dragon_banner_pair),
    ("mu-f18-prop-bronze-tripod-censer.png", (48, 64), build_bronze_tripod_censer),
    ("mu-f18-prop-stone-chess-pavilion-set.png", (48, 32), build_stone_chess_pavilion_set),
    ("mu-f18-prop-jianghu-bounty-board.png", (64, 48), build_jianghu_bounty_board),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f50_murim_props_a_") as tmp:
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
                f"[{status}] {filename:44s} {rep.width:3d}x{rep.height:<3d} "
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
            print(f"F50 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F50 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F50 Murim-Wuxia Outdoor Market, Arena & Courtyard Props A (6 PNGs)"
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
        help="Locked murim-wuxia.json palette path",
    )
    parser.add_argument(
        "--preview-4x",
        type=Path,
        default=None,
        help="Optional directory to export 4x NEAREST preview PNGs",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette, args.preview_4x)


if __name__ == "__main__":
    raise SystemExit(main())
