#!/usr/bin/env python3
"""F72 — Authentic object-gen-v2 Gold Standard Sengoku-Edo Indoor Furniture B.

Produces ONLY these 5 strict 3/4 top-down pixel-art sprites for `sengoku-edo`
(completing the +33 Floor-180 expansion for `sengoku-edo` -> 180 exact!):
  1. se-f18-in-kaidan-dansu-step-chest.png    (4x4 = 64x64px, type: "furniture")
     Traditional Edo Keyaki-and-Iron Stepped Staircase Chest of Drawers
     (Kaidan-dansu) with black iron kanagu fittings and porcelain vase on top step.
  2. se-f18-in-katana-kake-tansu-set.png      (4x3 = 64x48px, type: "furniture")
     Samurai Chamber Black-Lacquer Sword Rack (Katana-kake) holding katana &
     wakizashi pair atop a paulownia kimono chest with folding fan.
  3. se-f18-in-izakaya-robata-counter.png     (5x3 = 80x48px, type: "furniture")
     Edo Izakaya Hinoki Wood Counter with charcoal grilling brazier, ceramic
     tokkuri sake flasks, lacquered bento boxes and indigo Kamon curtain trim.
  4. se-f18-in-dojo-makiwara-shinai-rack.png  (4x3 = 64x48px, type: "furniture")
     Kendo/Kenjutsu Dojo Wall Rack of Bamboo Shinai & Wooden Bokken Swords
     paired with a rope-bound Makiwara striking post.
  5. se-f18-in-shikibuton-bedding-set.png     (4x3 = 64x48px, type: "furniture")
     Laid-Out Edo Indigo-and-Crimson Geometric Asanoha Quilt Futon Bedding Set
     with sobakawa buckwheat pillow and paper andon night-lamp.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/sengoku-edo.json`
    (pv=0, av=0, #000000=0).
  - ZERO Kanji/Kana/Hangul/English text anywhere (pure geometric Kamon crests,
    Asanoha hemp-leaf lattice, rising-sun fan disc, and natural wood grain).
  - Material-colored [0] ramp contours (`darkwood[0]`, `wood[0]`, `kuro[0]`,
    `navy[0]`, `red[0]`, `stone[0]`).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "pieces"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def dhash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 for organic wood/straw/fabric grain."""
    v = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Typed ramp lookup around sengoku-edo.json returning exact opaque RGBA colors."""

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
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        color: RGBA,
        *,
        only_empty: bool = False,
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                ny = (y - cy) / max(0.001, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. se-f18-in-kaidan-dansu-step-chest.png (4x4 = 64x64px, furniture)
#    Traditional Edo Keyaki-and-Iron Stepped Staircase Chest of Drawers
#    (Kaidan-dansu) with black iron kanagu fittings & porcelain vase on top step
# ===========================================================================


def _draw_keyaki_drawer(
    cv: PixelCanvas, pal: PaletteBank, x0: int, y0: int, x1: int, y1: int,
    *, seed: int = 11, with_pull: bool = True, corner_kanagu: bool = True,
) -> None:
    """Sculpt a warm amber-red Keyaki zelkova drawer face with forged iron kanagu."""
    cv.outline_rect(x0, y0, x1, y1, pal.c("darkwood", 0))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            h = dhash(x // 2, y, seed)
            swirl = ((x + y * 2) % 7 == 0)
            if y == y0 + 1:
                col = pal.c("aka", 6 if x < (x0 + x1) // 2 else 5)
            elif y == y1 - 1:
                col = pal.c("cha", 3)
            elif swirl and h > 95:
                col = pal.c("brick", 5)
            elif h > 175:
                col = pal.c("aka", 5)
            elif h > 85:
                col = pal.c("cha", 5)
            else:
                col = pal.c("aka", 4)
            cv.px(x, y, col)

    if corner_kanagu and (x1 - x0) >= 8 and (y1 - y0) >= 5:
        # Black forged iron L-brackets (`隅金具`) at all four drawer corners
        for cx, dx in ((x0 + 1, 1), (x1 - 1, -1)):
            for cy, dy in ((y0 + 1, 1), (y1 - 1, -1)):
                cv.px(cx, cy, pal.c("kuro", 0))
                cv.px(cx + dx, cy, pal.c("kuro", 1))
                cv.px(cx, cy + dy, pal.c("kuro", 1))

    if with_pull:
        mx = (x0 + x1) // 2
        my = (y0 + y1) // 2
        # Forged black iron escutcheon plate + warabite bail handle + silver-iron pin
        if (x1 - x0) >= 10:
            cv.rect(mx - 2, my - 1, mx + 2, my, pal.c("kuro", 1))
            cv.hline(mx - 1, mx + 1, my + 1, pal.c("kuro", 0))
            cv.px(mx - 2, my, pal.c("kuro", 3))
            cv.px(mx + 2, my, pal.c("kuro", 0))
            cv.px(mx, my - 1, pal.c("kuro", 5))
        else:
            cv.rect(mx - 1, my - 1, mx + 1, my, pal.c("kuro", 1))
            cv.px(mx, my + 1, pal.c("kuro", 0))
            cv.px(mx, my - 1, pal.c("kuro", 5))


def _draw_kaidan_step_tread(
    cv: PixelCanvas, pal: PaletteBank, x0: int, x1: int, y_top: int, y_bot: int, *, seed: int = 31,
) -> None:
    """Draw sunlit 3/4 horizontal Keyaki stair tread top with bullnose lip."""
    cv.hline(x0, x1, y_top, pal.c("darkwood", 0))
    for y in range(y_top + 1, y_bot):
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.px(x, y, pal.c("darkwood", 0))
            elif x == x1:
                cv.px(x, y, pal.c("darkwood", 1))
            elif y == y_bot - 1:
                # Sunlit front bullnose stair tread edge (`段鼻`)
                cv.px(x, y, pal.c("cha", 7 if x < (x0 + x1) // 2 else 6))
            elif y == y_top + 1:
                cv.px(x, y, pal.c("cha", 5))
            else:
                h = dhash(x // 3, y, seed)
                plank_seam = (y == (y_top + y_bot) // 2)
                if plank_seam:
                    cv.px(x, y, pal.c("cha", 4))
                elif h > 165:
                    cv.px(x, y, pal.c("cha", 7))
                elif h > 70:
                    cv.px(x, y, pal.c("cha", 6))
                else:
                    cv.px(x, y, pal.c("aka", 5))
    # Crisp dark under-lip shadow line below bullnose tread
    cv.hline(x0, x1, y_bot, pal.c("darkwood", 0))


def _draw_kaidan_carcass_and_compartments(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Build 4 ascending right-stepping Edo Kaidan-dansu tiers + iron hardware."""
    # Grounded 2-tone bottom-right contact shadow (`x=4..62, y=58..62`)
    cv.rect(5, 60, 61, 62, pal.c("kuro", 1), only_empty=True)
    cv.rect(6, 59, 60, 61, pal.c("kuro", 0), only_empty=True)
    cv.rect(59, 22, 61, 60, pal.c("kuro", 1), only_empty=True)

    # Step column layout (left-to-right ascending staircase):
    # Step 1: x=4..17,  tread y=42..48, front y=49..58
    # Step 2: x=17..30, tread y=33..39, front y=40..58 (riser at x=17, y=33..42)
    # Step 3: x=30..44, tread y=24..30, front y=31..58 (riser at x=30, y=24..33)
    # Step 4: x=44..58, tread y=15..22, front y=23..58 + 3/4 right depth panel x=58..60
    steps = [
        (4, 17, 42, 48),
        (17, 30, 33, 39),
        (30, 44, 24, 30),
        (44, 58, 15, 22),
    ]

    # Fill dark Keyaki structural frame (`框` stiles & `棚板` rails) under all 4 steps
    for idx, (sx0, sx1, ty0, ty1) in enumerate(steps):
        for y in range(ty1 + 1, 59):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y in (ty1 + 1, 58):
                    cv.px(x, y, pal.c("darkwood", 0))
                else:
                    sh = 2 if (x + y) % 5 == 0 else 3
                    cv.px(x, y, pal.c("darkwood", sh))
        # Left vertical step riser face above previous step (`蹴込み` riser)
        if idx > 0:
            prev_ty0 = steps[idx - 1][2]
            for ry in range(ty1, prev_ty0 + 1):
                cv.px(sx0, ry, pal.c("darkwood", 0))
                cv.px(sx0 + 1, ry, pal.c("cha", 3))

    # 3/4 Right-side vertical end panel (`x=58..60, y=16..59`) for rich 3D cabinet depth
    for y in range(16, 60):
        cv.px(58, y, pal.c("darkwood", 0))
        if y >= 17:
            recessed = (24 <= y <= 36) or (40 <= y <= 55)
            cv.px(59, y, pal.c("cha", 3 if recessed else 4))
            cv.px(60, y, pal.c("darkwood", 0))

    # Heavy continuous base plinth (`台輪` daiwa, `x=4..59, y=57..60`) with iron corner shoes
    cv.rect(4, 57, 59, 60, pal.c("darkwood", 0))
    cv.hline(5, 58, 58, pal.c("darkwood", 2))
    for kx in (4, 5, 17, 30, 44, 57, 58):
        cv.vline(kx, 57, 60, pal.c("kuro", 0))
        cv.px(kx, 58, pal.c("kuro", 3))

    # Render all 4 sunlit 3/4 stair treads from lowest to highest
    for idx, (sx0, sx1, ty0, ty1) in enumerate(steps):
        _draw_kaidan_step_tread(cv, pal, sx0, sx1, ty0, ty1, seed=20 + idx * 13)
        # Black iron stair-nosing corner straps on front outer corners of each tread
        cv.rect(sx0, ty1 - 1, sx0 + 2, ty1, pal.c("kuro", 0))
        cv.px(sx0 + 1, ty1 - 1, pal.c("kuro", 3))
        cv.rect(sx1 - 2, ty1 - 1, sx1, ty1, pal.c("kuro", 0))
        cv.px(sx1 - 1, ty1 - 1, pal.c("kuro", 2))

    # --- Populate Authentic Stepped Compartments & Drawers ---
    # Column 1 (`x=5..16, y=49..56`): Single deep step-chest drawer
    _draw_keyaki_drawer(cv, pal, 5, 49, 16, 56, seed=41)

    # Column 2 (`x=18..29`): Upper drawer (`y=40..47`) + Lower drawer (`y=49..56`)
    _draw_keyaki_drawer(cv, pal, 18, 40, 29, 47, seed=52)
    _draw_keyaki_drawer(cv, pal, 18, 49, 29, 56, seed=59)

    # Column 3 (`x=31..43`):
    #   Top twin spice/document drawers (`y=31..37`)
    _draw_keyaki_drawer(cv, pal, 31, 31, 36, 37, seed=63, corner_kanagu=False)
    _draw_keyaki_drawer(cv, pal, 38, 31, 43, 37, seed=67, corner_kanagu=False)
    #   Middle slatted Hikido sliding compartment (`引き戸`, `y=39..47`)
    cv.outline_rect(31, 39, 43, 47, pal.c("darkwood", 0))
    for y in range(40, 47):
        for x in range(32, 43):
            if x == 37:
                cv.px(x, y, pal.c("darkwood", 0))  # sliding door overlap stile
            elif x % 2 == 0:
                cv.px(x, y, pal.c("cha", 5 if x < 37 else 4))
            else:
                cv.px(x, y, pal.c("darkwood", 2))  # vertical kumiko flute
    # Recessed black iron oval finger-pulls (`引手`) on sliding doors
    cv.vline(35, 42, 44, pal.c("kuro", 0))
    cv.vline(39, 42, 44, pal.c("kuro", 0))
    #   Bottom wide drawer (`y=49..56`)
    _draw_keyaki_drawer(cv, pal, 31, 49, 43, 56, seed=71)

    # Column 4 (`x=45..57`):
    #   Top document drawer (`y=23..29`)
    _draw_keyaki_drawer(cv, pal, 45, 23, 57, 29, seed=83)
    #   Middle double-hinged Choba-dansu safe cupboard (`観音開き`, `y=31..47`)
    cv.outline_rect(45, 31, 57, 47, pal.c("darkwood", 0))
    for y in range(32, 47):
        for x in range(46, 57):
            h = dhash(x // 2, y, 97)
            if x == 51:
                cv.px(x, y, pal.c("darkwood", 0))  # center door seam
            else:
                cv.px(x, y, pal.c("aka", 5 if h > 140 else 4))
    # Ornate forged black iron strap hinges (`蝶番`) + central circular Jomae lockplate (`錠前`)
    for hy in (33, 45):
        cv.hline(46, 48, hy, pal.c("kuro", 0))
        cv.px(47, hy, pal.c("kuro", 4))
        cv.hline(54, 56, hy, pal.c("kuro", 0))
        cv.px(55, hy, pal.c("kuro", 3))
    cv.fill_ellipse(51.0, 39.0, 2.6, 2.6, pal.c("kuro", 0))
    cv.fill_ellipse(51.0, 39.0, 1.7, 1.7, pal.c("kuro", 2))
    cv.px(50, 38, pal.c("kuro", 5))
    cv.px(51, 39, pal.c("orange", 4))  # brass keyhole escutcheon center
    #   Bottom deep kimono/ledger drawer (`y=49..56`)
    _draw_keyaki_drawer(cv, pal, 45, 49, 57, 56, seed=101)


def _draw_kaidan_top_vase_and_coaster(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Place Blue-and-White Sometsuke Porcelain Vase + plum sprig on top step."""
    # Small dark-lacquered wooden flower-vase stand (`花台`, `x=47..55, y=17..19`) on Step 4
    cv.rect(47, 18, 55, 19, pal.c("darkwood", 0))
    cv.hline(48, 54, 17, pal.c("darkwood", 3))

    # Bulbous Arita/Imari Sometsuke Blue-and-White Porcelain Vase (`染付花瓶`, `x=47..55, y=7..18`)
    # Belly (`y=11..17`)
    for y in range(11, 18):
        hw = 4 if 12 <= y <= 15 else 3
        for x in range(51 - hw, 51 + hw + 1):
            if x in (51 - hw, 51 + hw) or y == 17:
                cv.px(x, y, pal.c("blue", 1))
            else:
                # White porcelain body + cobalt blue wave/arabesque brushwork!
                cobalt_motif = ((x + y) % 3 == 0 and 12 <= y <= 15) or (y == 16)
                if cobalt_motif:
                    cv.px(x, y, pal.c("blue", 3 if x <= 51 else 2))
                elif x <= 50 and y <= 14:
                    cv.px(x, y, pal.c("white", 6))  # glossy ceramic highlight
                else:
                    cv.px(x, y, pal.c("coolwhite", 4 if x > 51 else 5))
    # Slim porcelain neck & flared mouth (`x=49..53, y=8..10`)
    cv.rect(49, 9, 53, 10, pal.c("blue", 1))
    cv.rect(50, 9, 52, 10, pal.c("white", 5))
    cv.hline(49, 53, 8, pal.c("blue", 2))
    cv.hline(50, 52, 8, pal.c("white", 6))

    # Sculpted Red-Plum Blossom Branch (`紅梅枝`, `x=44..57, y=2..8`) emerging from vase mouth
    cv.line(51, 8, 47, 3, pal.c("darkwood", 1))
    cv.line(51, 7, 55, 3, pal.c("darkwood", 1))
    cv.line(49, 5, 52, 2, pal.c("darkwood", 2))
    # Crisp 3-pixel plum blossoms + pale pink buds + fresh green shoot tips
    for bx, by in ((46, 3), (49, 4), (52, 2), (55, 3), (56, 5)):
        cv.px(bx, by, pal.c("red", 3))
        cv.px(bx - 1, by, pal.c("pink", 4))
        cv.px(bx, by - 1, pal.c("pink", 5))
    cv.px(45, 5, pal.c("green", 4))
    cv.px(54, 6, pal.c("green", 4))

    # Small folded Indigo Silk Furoshiki cloth resting neatly on Step 2 tread (`x=20..27, y=34..37`)
    cv.rect(20, 35, 27, 37, pal.c("navy", 0))
    cv.rect(21, 34, 26, 36, pal.c("navy", 3))
    cv.hline(21, 25, 34, pal.c("navy", 4))
    cv.px(23, 35, pal.c("white", 6))  # tiny geometric white tie knot


def build_kaidan_dansu_step_chest(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 64)
    _draw_kaidan_carcass_and_compartments(cv, pal)
    _draw_kaidan_top_vase_and_coaster(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. se-f18-in-katana-kake-tansu-set.png (4x3 = 64x48px, furniture)
#    Samurai Chamber Black-Lacquer Sword Rack (Katana-kake) holding katana &
#    wakizashi pair atop a paulownia kimono chest with folding fan
# ===========================================================================


def _draw_paulownia_kiri_tansu(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw warm creamy-golden Paulownia kimono chest (Kiri-dansu) with 3/4 top."""
    # Grounded 2-tone contact shadow (`x=4..61, y=42..46`)
    cv.rect(5, 44, 61, 46, pal.c("kuro", 1), only_empty=True)
    cv.rect(6, 43, 60, 45, pal.c("kuro", 0), only_empty=True)
    cv.rect(58, 22, 60, 44, pal.c("kuro", 1), only_empty=True)

    # 3/4 Sunlit Paulownia Top Board (`桐箪笥天板`, `x=4..58, y=18..27`, 10px deep!)
    cv.outline_rect(4, 18, 58, 27, pal.c("wood", 1))
    for y in range(19, 27):
        for x in range(5, 58):
            h = dhash(x // 3, y, 131)
            if y == 26:
                # Crisp sunlit front bevel edge of paulownia top
                col = pal.c("yellow", 5 if x < 34 else 4)
            elif y == 19 or x in (5, 57):
                col = pal.c("cedar", 4)
            elif y == 22 and 8 <= x <= 54:
                # Subtle joinery plank line across pale kiri top
                col = pal.c("cedar", 4 if h > 110 else 5)
            elif h > 170:
                col = pal.c("cedar", 6)
            elif h > 75:
                col = pal.c("cha", 7)
            else:
                col = pal.c("cedar", 5)
            cv.px(x, y, col)

    # 3/4 Right-side depth cheek (`x=58..59, y=19..44`)
    for y in range(19, 45):
        cv.px(58, y, pal.c("wood", 0))
        cv.px(59, y, pal.c("wood", 2 if y < 28 else 1))

    # Front Cabinet Frame (`x=4..58, y=28..44`)
    cv.rect(4, 28, 58, 44, pal.c("wood", 0))
    # Dark-lacquered base plinth (`台輪`, `y=43..44`) with iron corner brackets
    cv.hline(5, 57, 43, pal.c("darkwood", 2))
    cv.hline(4, 58, 44, pal.c("darkwood", 0))
    for kx in (4, 5, 6, 56, 57, 58):
        cv.vline(kx, 28, 29, pal.c("kuro", 0))
        cv.vline(kx, 42, 44, pal.c("kuro", 0))

    # Helper for creamy Paulownia (`桐`) drawer face + black iron warabite pulls
    def kiri_drawer(x0: int, y0: int, x1: int, y1: int, *, two_pulls: bool, seed: int) -> None:
        cv.outline_rect(x0, y0, x1, y1, pal.c("wood", 1))
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                h = dhash(x // 3, y, seed)
                if y == y0 + 1:
                    col = pal.c("cedar", 6)
                elif y == y1 - 1:
                    col = pal.c("cedar", 3)
                elif h > 160:
                    col = pal.c("cha", 7)
                elif h > 65:
                    col = pal.c("cedar", 5)
                else:
                    col = pal.c("cedar", 4)
                cv.px(x, y, col)
        # Black iron corner kanagu ticks
        for cx in (x0 + 1, x1 - 1):
            cv.px(cx, y0 + 1, pal.c("kuro", 0))
            cv.px(cx, y1 - 1, pal.c("kuro", 0))
        my = (y0 + y1) // 2
        pull_xs = [x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4] if two_pulls else [(x0 + x1) // 2]
        for px_c in pull_xs:
            cv.rect(px_c - 2, my - 1, px_c + 2, my, pal.c("kuro", 1))
            cv.hline(px_c - 1, px_c + 1, my + 1, pal.c("kuro", 0))
            cv.px(px_c, my - 1, pal.c("orange", 4))  # brass escutcheon pin

    # Twin upper accessory drawers (`y=29..33`)
    kiri_drawer(5, 29, 30, 33, two_pulls=False, seed=141)
    kiri_drawer(32, 29, 57, 33, two_pulls=False, seed=149)
    # Two full-width kimono storage drawers (`y=34..38` and `y=39..43`)
    kiri_drawer(5, 34, 57, 38, two_pulls=True, seed=157)
    kiri_drawer(5, 39, 57, 43, two_pulls=True, seed=163)


def _draw_katana_kake_and_daisho(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpt Black-Lacquer Two-Tier Katana-kake holding Katana + Wakizashi + Fan."""
    # Soft cast shadow of sword-rack feet on paulownia top (`x=11..40, y=22..24`)
    cv.rect(11, 23, 19, 24, pal.c("cedar", 3))
    cv.rect(31, 23, 39, 24, pal.c("cedar", 3))
    cv.hline(16, 34, 23, pal.c("cedar", 4))

    # --- Black Urushi Lacquer Sword Rack (`黒漆塗刀掛け`, `x=10..40, y=4..23`) ---
    # Splayed 3/4 trestle feet (`x=10..18` & `x=32..40`, `y=20..23`)
    for fx0, fx1 in ((10, 18), (32, 40)):
        cv.rect(fx0, 21, fx1, 23, pal.c("kuro", 0))
        cv.hline(fx0 + 1, fx1 - 1, 20, pal.c("kuro", 2))
        cv.hline(fx0 + 2, fx1 - 2, 21, pal.c("kuro", 4))  # glossy urushi highlight!
        cv.px((fx0 + fx1) // 2, 22, pal.c("orange", 4))    # tiny gold maki-e dot

    # Lower decorative stretcher rail with geometric gold triple-dot mon (`x=15..35, y=17..19`)
    cv.rect(15, 17, 35, 19, pal.c("kuro", 0))
    cv.hline(16, 34, 17, pal.c("kuro", 3))
    # Pure geometric circular 3-dot gold maki-e crest (`三つ星`, ZERO text!)
    cv.px(25, 17, pal.c("orange", 5))
    cv.px(24, 18, pal.c("orange", 4))
    cv.px(26, 18, pal.c("orange", 4))

    # Left & Right sculpted upright posts (`x=14..16` and `x=34..36`, `y=4..21`)
    for px0 in (14, 34):
        cv.rect(px0, 4, px0 + 2, 21, pal.c("kuro", 0))
        cv.vline(px0 + 1, 5, 20, pal.c("kuro", 3))
        # Upturned U-shaped red-lined sword cradles (`鹿角受け`) at y=7 and y=13
        for cy in (7, 13):
            cv.px(px0 - 1, cy - 1, pal.c("kuro", 0))
            cv.px(px0 + 3, cy - 1, pal.c("kuro", 0))
            cv.px(px0 + 1, cy, pal.c("red", 3))  # crimson felt cradle pad

    # --- Upper Tier: Prized Uchigatana (`打刀`, `x=5..46, y=5..9`, gentle upward curve!) ---
    # Gently curved Saya scabbard (`x=5..31`) + Tsuba (`x=32..33`) + Tsuka hilt (`x=34..45`)
    for x in range(5, 46):
        # Authentic subtle uchigatana sori curve (dips 1px in middle `x=16..29`, rises at ends)
        yc = 6 if (x <= 11 or x >= 37) else 7
        if x <= 31:
            # Glossy black-lacquered Saya with gold kojiri tip & crimson sageo ring
            cv.px(x, yc - 1, pal.c("kuro", 0))
            cv.px(x, yc + 1, pal.c("kuro", 0))
            if x in (5, 6):
                cv.px(x, yc, pal.c("orange", 4))  # gold kojiri chape
            elif x in (19, 20):
                cv.px(x, yc, pal.c("red", 3))     # kurikata cord knot!
            elif x % 4 == 0:
                cv.px(x, yc, pal.c("kuro", 5))    # specular lacquer gleam
            else:
                cv.px(x, yc, pal.c("kuro", 2))
        elif x in (32, 33):
            # Ornate vertical oval Gold-Brass Tsuba handguard (`鍔`, `y=4..10`)
            cv.vline(x, yc - 3, yc + 3, pal.c("darkwood", 0))
            cv.vline(x, yc - 2, yc + 2, pal.c("orange", 5 if x == 32 else 3))
            cv.px(32, yc, pal.c("yellow", 5))
        else:
            # Indigo silk diamond-wrapped Tsuka hilt over white rayskin (`柄巻`, `x=34..45`)
            cv.px(x, yc - 1, pal.c("navy", 0))
            cv.px(x, yc + 1, pal.c("navy", 0))
            if x == 34:
                cv.px(x, yc, pal.c("orange", 4))  # gold fuchi collar
            elif x == 45:
                cv.px(x, yc, pal.c("orange", 5))  # gold kashira pommel
            elif x % 2 == 0:
                cv.px(x, yc, pal.c("white", 6))   # white samegawa diamond!
            else:
                cv.px(x, yc, pal.c("navy", 3))    # indigo tsuka-ito braid

    # Draping Crimson Silk Sageo Cord (`下げ緒`, `x=18..22, y=8..15`)
    cv.line(19, 8, 18, 13, pal.c("red", 3))
    cv.line(20, 8, 22, 12, pal.c("red", 2))
    cv.px(18, 14, pal.c("red", 4))
    cv.px(22, 13, pal.c("red", 4))

    # --- Lower Tier: Companion Wakizashi (`脇差`, `x=10..41, y=12..15`) ---
    for x in range(10, 42):
        yc = 13 if (x <= 14 or x >= 35) else 14
        if x <= 29:
            # Deep vermilion-burgundy urushi saya (`朱塗鞘`) for rich color contrast!
            cv.px(x, yc - 1, pal.c("maple", 0))
            cv.px(x, yc + 1, pal.c("maple", 0))
            if x == 10:
                cv.px(x, yc, pal.c("orange", 4))
            elif x in (20, 21):
                cv.px(x, yc, pal.c("teal", 4))    # celadon-teal sageo knot
            else:
                cv.px(x, yc, pal.c("maple", 4 if x % 3 == 0 else 3))
        elif x in (30, 31):
            # Round iron-and-gold Wakizashi Tsuba
            cv.vline(x, yc - 2, yc + 2, pal.c("kuro", 0))
            cv.vline(x, yc - 1, yc + 1, pal.c("orange", 4))
        else:
            # Matching indigo-and-white diamond Tsuka (`x=32..41`)
            cv.px(x, yc - 1, pal.c("navy", 0))
            cv.px(x, yc + 1, pal.c("navy", 0))
            if x == 41:
                cv.px(x, yc, pal.c("orange", 4))
            elif x % 2 == 0:
                cv.px(x, yc, pal.c("white", 6))
            else:
                cv.px(x, yc, pal.c("navy", 3))

    # --- Right Top Prop: Open Gold-Leaf & Crimson Rising-Sun Folding Fan (`扇子`, `x=43..56, y=18..25`) ---
    px_piv, py_piv = 48, 25
    # Radiating gold-leaf fan paper arc (`r=3.2..7.6` upward-right扇面)
    for y in range(18, 26):
        for x in range(43, 57):
            dx = x - px_piv
            dy = y - py_piv
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)  # in radians; upward fan sector -2.45 .. -0.35
            if -2.50 <= ang <= -0.32 and r <= 7.6:
                if r < 3.0:
                    # Bamboo fan ribs (`親骨・仲骨`) converging to brass pivot rivet
                    cv.px(x, y, pal.c("cha", 6 if (x + y) % 2 == 0 else 3))
                elif r >= 6.8:
                    cv.px(x, y, pal.c("darkwood", 1))  # crisp outer fan arc rim
                else:
                    # Pure geometric crimson sun-disc (`日の丸`) centered on gold-leaf paper!
                    sun_d = math.hypot(x - 50.0, y - 21.2)
                    if sun_d <= 1.8:
                        cv.px(x, y, pal.c("red", 3 if sun_d <= 1.1 else 2))
                    else:
                        pleat = int((ang + 2.6) * 9.0) % 2 == 0
                        cv.px(x, y, pal.c("yellow", 5) if pleat else pal.c("orange", 5))
    cv.px(px_piv, py_piv, pal.c("orange", 4))  # brass kaname rivet


def build_katana_kake_tansu_set(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_paulownia_kiri_tansu(cv, pal)
    _draw_katana_kake_and_daisho(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. se-f18-in-izakaya-robata-counter.png (5x3 = 80x48px, furniture)
#    Edo Izakaya Hinoki Wood Counter with charcoal grilling brazier, ceramic
#    tokkuri sake flasks, lacquered bento boxes and indigo Kamon curtain trim
# ===========================================================================


def _draw_izakaya_frame_kamon_and_counter(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw Hinoki counter structure, slatted front & overhead Indigo Kamon curtain."""
    # Grounded 2-tone contact shadow (`x=3..78, y=43..46`)
    cv.rect(4, 44, 78, 46, pal.c("kuro", 1), only_empty=True)
    cv.rect(5, 43, 77, 45, pal.c("kuro", 0), only_empty=True)
    cv.rect(76, 20, 78, 44, pal.c("kuro", 1), only_empty=True)

    # Overhead Hinoki Lintel Beam (`鴨居`, `x=2..77, y=1..4`) + Side Hinoki Posts (`柱`)
    cv.outline_rect(2, 1, 77, 4, pal.c("wood", 1))
    cv.hline(3, 76, 2, pal.c("cedar", 6))
    cv.hline(3, 76, 3, pal.c("cha", 6))
    for px0 in (3, 74):
        cv.rect(px0, 4, px0 + 2, 18, pal.c("wood", 1))
        cv.vline(px0 + 1, 4, 17, pal.c("cha", 6))

    # --- 5-Panel Split Indigo Aizome Kamon Valance Curtain (`藍染水引暖簾`, `y=5..12`) ---
    # 5 crisp indigo panels separated by slits, each with a pure geometric white Kamon!
    panel_spans = [(7, 19), (21, 33), (35, 45), (47, 59), (61, 72)]
    for idx, (nx0, nx1) in enumerate(panel_spans):
        for y in range(5, 13):
            for x in range(nx0, nx1 + 1):
                if y == 5:
                    col = pal.c("navy", 0)  # rod shadow under hinoki lintel
                elif x in (nx0, nx1) or y == 12:
                    col = pal.c("navy", 1)
                elif y == 11:
                    col = pal.c("white", 5) if (x - nx0) % 2 == 0 else pal.c("navy", 3)
                else:
                    weave = dhash(x, y, 211) > 150
                    col = pal.c("navy", 3 if (x < (nx0 + nx1) // 2 or weave) else 2)
                cv.px(x, y, col)

        # Pure Geometric White Circular Kamon Crest (`家紋`, ZERO characters!)
        mcx = (nx0 + nx1) // 2
        mcy = 8
        if idx % 2 == 0:
            # `丸に四つ目` / Diamond-in-Ring geometric crest
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    d = abs(dx) + abs(dy)
                    if d == 2:
                        cv.px(mcx + dx, mcy + dy, pal.c("white", 6))
                    elif d == 0:
                        cv.px(mcx + dx, mcy + dy, pal.c("coolwhite", 5))
        else:
            # `三つ星` / Three-Star Triangle geometric crest
            cv.px(mcx, mcy - 1, pal.c("white", 6))
            cv.px(mcx - 1, mcy + 1, pal.c("white", 6))
            cv.px(mcx + 1, mcy + 1, pal.c("white", 6))
            cv.px(mcx, mcy - 2, pal.c("navy", 4))

    # --- Wide 3/4 Single-Slab Sunlit Hinoki Wood Counter Top (`檜一枚板`, `x=2..76, y=16..28`) ---
    cv.outline_rect(2, 16, 76, 29, pal.c("wood", 1))
    for y in range(17, 28):
        for x in range(3, 76):
            h = dhash(x // 4, y, 223)
            if y == 27:
                # Thick golden hinoki slab front bullnose highlight (`前垂れ`)
                col = pal.c("yellow", 5 if x < 48 else 4)
            elif y == 28:
                col = pal.c("cha", 5)
            elif y == 17:
                col = pal.c("cedar", 5)
            elif h > 175:
                col = pal.c("cedar", 6)
            elif h > 75:
                col = pal.c("cha", 7)
            else:
                col = pal.c("cedar", 5)
            cv.px(x, y, col)
    cv.hline(3, 75, 28, pal.c("cha", 5))

    # --- Front Vertical Slatted Hinoki Cabinet + Indigo Waist Apron (`x=3..76, y=30..44`) ---
    cv.rect(3, 30, 76, 44, pal.c("darkwood", 0))
    # 3/4 Right cheek (`x=75..76, y=18..44`)
    cv.vline(76, 17, 44, pal.c("darkwood", 0))
    cv.vline(75, 30, 43, pal.c("cha", 4))

    # Vertical Senbon-goshi Hinoki slats (`千本格子`, `y=31..41`) + recessed kickboard
    for y in range(31, 42):
        for x in range(5, 74):
            if y == 31:
                cv.px(x, y, pal.c("darkwood", 1))  # deep under-counter shadow
            elif x in (28, 51):
                cv.px(x, y, pal.c("wood", 2))      # structural muntin posts
            elif x % 2 == 0:
                cv.px(x, y, pal.c("cha", 6 if y < 38 else 5))
            else:
                cv.px(x, y, pal.c("darkwood", 2))

    # Indigo Koshimaku Apron Trim Band across lower counter (`y=38..40`) + Bamboo Footrest Bar (`y=42`)
    for x in range(6, 73):
        if x not in (28, 51):
            cv.px(x, 38, pal.c("navy", 3))
            cv.px(x, 39, pal.c("white", 5) if x % 4 == 0 else pal.c("navy", 2))
    cv.hline(5, 74, 42, pal.c("cha", 5))  # round hinoki customer footrest rail
    cv.hline(4, 75, 43, pal.c("darkwood", 1))


def _draw_robata_tokkuri_and_bento_props(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Populate counter top with Charcoal Robata Grill, Tokkuri Sake Set & Lacquer Bento."""
    # --- 1. Left Zone (`x=8..30, y=15..26`): Copper-Lined Charcoal Robata Brazier (`炉端焼き火鉢`) ---
    cv.rect(8, 16, 30, 26, pal.c("kuro", 0))
    cv.outline_rect(9, 17, 29, 25, pal.c("orange", 3))  # warm hammered-copper fire-box rim!
    cv.hline(9, 29, 17, pal.c("orange", 5))
    # Glowing Binchotan Charcoal & White Ash Bed (`x=10..28, y=18..24`)
    for y in range(18, 25):
        for x in range(10, 29):
            h = dhash(x, y, 241)
            if h > 195:
                col = pal.c("yellow", 5)    # white-hot binchotan core!
            elif h > 135:
                col = pal.c("orange", 4)    # bright orange ember
            elif h > 80:
                col = pal.c("red", 3)       # deep crimson coal
            elif h > 35:
                col = pal.c("kuro", 1)      # black charcoal lump
            else:
                col = pal.c("stone", 4)     # fine grey-white wood ash
            cv.px(x, y, col)

    # Wire Iron Grill Mesh + 3 Sizzling Yakitori / Scallion-Fish Skewers (`串焼き`)
    for gx in range(11, 28, 3):
        cv.vline(gx, 18, 24, pal.c("kuro", 3))
    for sy_pos, meat_col in ((19, pal.c("aka", 6)), (21, pal.c("pink", 4)), (23, pal.c("orange", 5))):
        cv.hline(11, 27, sy_pos, pal.c("cha", 6))  # bamboo skewer shaft (`竹串`)
        for mx in (14, 18, 22):
            cv.rect(mx, sy_pos - 1, mx + 1, sy_pos, meat_col)
        cv.px(16, sy_pos, pal.c("green", 4))       # charred green negi scallion piece!
        cv.px(20, sy_pos, pal.c("green", 4))
    # Delicate wisp of fragrant charcoal smoke (`y=13..15`)
    cv.px(17, 15, pal.c("coolwhite", 4))
    cv.px(18, 14, pal.c("white", 6))
    cv.px(22, 15, pal.c("coolwhite", 4))

    # --- 2. Center Zone (`x=33..50, y=13..26`): Sake Serving Tray, Twin Tokkuri & Masu Cups ---
    # Black-and-vermilion lacquered sake tray (`酒盆`, `x=33..50, y=19..26`)
    cv.rect(33, 19, 50, 26, pal.c("kuro", 0))
    cv.outline_rect(34, 20, 49, 25, pal.c("red", 3))
    cv.rect(35, 21, 48, 24, pal.c("kuro", 1))

    # Tall & Medium Sometsuke Ceramic Tokkuri Sake Flasks (`徳利`, `x=36..40` & `x=42..45`)
    for tx, ty_top, ty_bot in ((38, 13, 22), (43, 15, 23)):
        # Bulbous ceramic belly
        cv.rect(tx - 2, ty_top + 4, tx + 2, ty_bot, pal.c("blue", 1))
        cv.rect(tx - 1, ty_top + 4, tx + 1, ty_bot - 1, pal.c("white", 6))
        cv.hline(tx - 1, tx + 1, ty_top + 5, pal.c("blue", 3))  # cobalt shoulder band!
        cv.px(tx + 1, ty_bot - 1, pal.c("coolwhite", 4))
        # Slim pinched neck + flared pouring lip
        cv.vline(tx, ty_top + 1, ty_top + 3, pal.c("coolwhite", 5))
        cv.hline(tx - 1, tx + 1, ty_top, pal.c("white", 6))
        cv.px(tx - 1, ty_top + 1, pal.c("blue", 2))
        cv.px(tx + 1, ty_top + 1, pal.c("blue", 2))

    # Square Hinoki Masu Box Cup (`枡`, `x=46..49, y=21..24`) + Porcelain Ochoko (`猪口`)
    cv.rect(46, 21, 49, 24, pal.c("wood", 1))
    cv.rect(47, 21, 48, 23, pal.c("yellow", 5))
    cv.px(47, 22, pal.c("coolwhite", 5))  # clear sake meniscus inside masu!
    cv.rect(35, 22, 37, 24, pal.c("blue", 2))
    cv.px(36, 22, pal.c("white", 6))

    # --- 3. Right Zone (`x=53..72, y=14..26`): Stacked Lacquer Jubako & Open Bento Box ---
    # Two-Tier Glossy Black & Vermilion Urushi Jubako Tiered Box (`重箱`, `x=53..61, y=14..24`)
    cv.rect(53, 14, 61, 24, pal.c("kuro", 0))
    cv.rect(54, 15, 60, 18, pal.c("red", 3))    # sunlit vermilion lid top!
    cv.hline(54, 60, 15, pal.c("red", 4))
    cv.px(57, 16, pal.c("orange", 5))           # tiny gold diamond lid ornament
    cv.hline(53, 61, 19, pal.c("orange", 4))    # gold-lacquered tier divider seam
    cv.hline(54, 60, 21, pal.c("kuro", 3))      # glossy black urushi highlight
    cv.hline(54, 60, 23, pal.c("red", 2))

    # Open Shokado Four-Compartment Bento Box (`松花堂弁当`, `x=63..72, y=17..25`)
    cv.rect(63, 17, 72, 25, pal.c("kuro", 0))
    cv.outline_rect(64, 18, 71, 24, pal.c("red", 3))
    cv.vline(67, 18, 24, pal.c("red", 2))       # cross vermilion dividers
    cv.hline(64, 71, 21, pal.c("red", 2))
    # 4 Vivid Edo Bento Delicacies:
    #   Top-left: white rice + red umeboshi plum (`日の丸ご飯`)
    cv.rect(65, 19, 66, 20, pal.c("white", 6))
    cv.px(66, 19, pal.c("red", 3))
    #   Top-right: golden rolled tamagoyaki omelet (`玉子焼き`)
    cv.rect(68, 19, 70, 20, pal.c("yellow", 5))
    cv.px(69, 20, pal.c("orange", 4))
    #   Bottom-left: grilled salmon & pink kamaboko (`鮭・蒲鉾`)
    cv.rect(65, 22, 66, 23, pal.c("pink", 4))
    cv.px(65, 22, pal.c("white", 6))
    #   Bottom-right: emerald edamame / seasonal greens
    cv.rect(68, 22, 70, 23, pal.c("green", 4))
    cv.px(69, 22, pal.c("green", 5))

    # Pair of Wooden Chopsticks (`割り箸`) on Ceramic Hashioki Rest (`x=54..62, y=25..26`)
    cv.hline(54, 61, 25, pal.c("yellow", 5))
    cv.hline(54, 61, 26, pal.c("cha", 6))
    cv.rect(59, 25, 60, 26, pal.c("teal", 4))   # celadon chopstick rest


def build_izakaya_robata_counter(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(80, 48)
    _draw_izakaya_frame_kamon_and_counter(cv, pal)
    _draw_robata_tokkuri_and_bento_props(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. se-f18-in-dojo-makiwara-shinai-rack.png (4x3 = 64x48px, furniture)
#    Kendo/Kenjutsu Dojo Wall Rack of Bamboo Shinai & Wooden Bokken Swords
#    paired with a rope-bound Makiwara striking post
# ===========================================================================


def _draw_dojo_shinai_bokken_rack(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpt 3/4 Cedar Kenjutsu Dojo Rack holding 4 Bamboo Shinai + 3 Bokken."""
    # Grounded 2-tone contact shadow under weapon rack (`x=3..44, y=42..46`)
    cv.rect(4, 44, 44, 46, pal.c("kuro", 1), only_empty=True)
    cv.rect(5, 43, 43, 45, pal.c("kuro", 0), only_empty=True)

    # --- 3/4 Cedar Weapon Rack Frame (`剣術道場・武具掛け`, `x=3..43, y=4..44`) ---
    # Recessed wooden backboard shadow (`x=6..41, y=9..37`) for crisp weapon silhouette contrast!
    for y in range(9, 38):
        for x in range(6, 42):
            plank = (y - 9) // 6
            col = pal.c("darkwood", 2 if (plank + (x // 12)) % 2 == 0 else 1)
            cv.px(x, y, col)
        if (y - 9) % 6 == 0:
            cv.hline(6, 41, y, pal.c("darkwood", 0))

    # Deep 3/4 Sunlit Cedar Top Canopy Shelf (`x=3..43, y=4..9`, 6px top plane!)
    cv.outline_rect(3, 4, 43, 9, pal.c("darkwood", 0))
    for y in range(5, 9):
        for x in range(4, 43):
            if y == 8:
                cv.px(x, y, pal.c("cha", 7 if x < 26 else 6))
            else:
                h = dhash(x // 3, y, 307)
                cv.px(x, y, pal.c("cha", 6 if h > 110 else 5))

    # Props on Top Canopy Shelf: Folded Indigo Kendo Tenugui Cloths (`手拭い`, `x=8..17`)
    # and Glossy Black-Urushi Kendo Do / tare roll (`x=29..39`) — ZERO text!
    cv.rect(8, 5, 16, 7, pal.c("navy", 1))
    cv.rect(9, 4, 15, 6, pal.c("navy", 3))
    cv.hline(10, 14, 5, pal.c("white", 6))  # crisp white geometric stripe on folded tenugui
    cv.rect(29, 4, 38, 7, pal.c("kuro", 0))
    cv.hline(30, 37, 5, pal.c("kuro", 3))
    cv.hline(30, 37, 6, pal.c("red", 3))    # crimson odoshi lacing accent

    # 3/4 Sunlit Base Trestle Deck (`x=3..43, y=37..44`, 5px sunlit base floor + 3px front sill!)
    cv.outline_rect(3, 37, 43, 44, pal.c("darkwood", 0))
    for y in range(38, 42):
        for x in range(4, 43):
            cv.px(x, y, pal.c("floorwood", 5 if y == 41 else 4))
    cv.hline(4, 42, 42, pal.c("cha", 4))
    cv.hline(4, 42, 43, pal.c("darkwood", 2))

    # Three sturdy vertical Cedar Posts: Left (`x=4..5`), Center Divider (`x=23..24`), Right (`x=41..42`)
    for px0 in (4, 23, 41):
        cv.rect(px0, 9, px0 + 1, 43, pal.c("darkwood", 0))
        cv.vline(px0, 9, 42, pal.c("cha", 5))
        cv.vline(px0 + 1, 9, 42, pal.c("cha", 3))

    # Left Bay Notched Peg Rail (`x=6..22, y=13..14`) for upright Bamboo Shinai
    cv.hline(6, 22, 13, pal.c("cha", 6))
    cv.hline(6, 22, 14, pal.c("darkwood", 0))

    # --- Left Bay (`x=7..22, y=7..40`): 4 Upright Split-Bamboo Shinai (`竹刀`) ---
    for idx, sx in enumerate((8, 12, 16, 20)):
        # White deerskin Sakigawa tip cap (`先革`, `y=7..8`)
        cv.rect(sx, 7, sx + 1, 8, pal.c("white", 6))
        # Split golden-bamboo stave (`竹`, `y=9..29`) with nodes & leather Nakayui strap (`中結`)
        for y in range(9, 30):
            if y in (15, 16):
                # Deerskin Nakayui middle leather band + crimson/purple tie!
                cv.px(sx, y, pal.c("cream", 5))
                cv.px(sx + 1, y, pal.c("red", 3 if idx % 2 == 0 else 2))
            elif y in (12, 21, 26):
                # Crisp bamboo node joints (`節`)
                cv.px(sx, y, pal.c("cha", 4))
                cv.px(sx + 1, y, pal.c("darkwood", 2))
            else:
                cv.px(sx, y, pal.c("yellow", 5 if y < 22 else 4))
                cv.px(sx + 1, y, pal.c("cha", 6))
        # Round rawhide Tsuba handguard (`鍔`, `x=sx-1..sx+2, y=30`)
        cv.hline(sx - 1, sx + 2, 30, pal.c("orange", 3))
        cv.px(sx, 30, pal.c("cha", 7))
        # White/cream smoked-deerskin Tsuka-gawa grip (`柄革`, `y=31..39`) resting in base socket
        for y in range(31, 40):
            cv.px(sx, y, pal.c("white", 6 if y % 2 == 0 else 5))
            cv.px(sx + 1, y, pal.c("cream", 3))
        cv.hline(sx, sx + 1, 40, pal.c("darkwood", 0))  # seated butt shadow on base deck

    # --- Right Bay (`x=25..41, y=11..36`): 3 Tiered Horizontal Hardwood Bokken (`木刀・小太刀`) ---
    # Two vertical notched support battens inside right bay (`x=28` and `x=37`)
    for bx in (28, 37):
        cv.vline(bx, 11, 36, pal.c("darkwood", 3))
    # 3 Distinct Hardwood Bokken Tiers:
    #   Tier 1 (`y=14`): Red Oak Daito (`赤樫木刀`, `x=25..41`)
    #   Tier 2 (`y=22`): White Oak Daito (`白樫木刀`, `x=25..41`)
    #   Tier 3 (`y=30`): Dark Ebony / Sunuke Kodachi (`黒檀小太刀`, `x=27..40`)
    bokken_specs = [
        (25, 41, 14, ("aka", 5), ("aka", 3), ("orange", 3)),
        (25, 41, 22, ("cedar", 6), ("cedar", 4), ("cha", 4)),
        (27, 40, 30, ("cha", 4), ("darkwood", 2), ("orange", 4)),
    ]
    for x0, x1, by, hi_c, lo_c, tsuba_c in bokken_specs:
        for x in range(x0, x1 + 1):
            yc = by if (x <= x0 + 3 or x >= x1 - 3) else by + 1  # authentic bokken sori curve!
            cv.px(x, yc - 1, pal.c("darkwood", 0))
            cv.px(x, yc, pal.c(*hi_c))
            cv.px(x, yc + 1, pal.c(*lo_c))
            if x == x1 - 4:
                # Removable leather bokken tsuba ring (`木刀鍔`)
                cv.vline(x, yc - 1, yc + 2, pal.c(*tsuba_c))


def _draw_rope_bound_makiwara_post(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpt 3/4 Rope-Bound Makiwara Striking Post (`巻藁`) on heavy timber base."""
    # Grounded 2-tone contact shadow (`x=45..62, y=42..46`)
    cv.rect(46, 44, 62, 46, pal.c("kuro", 1), only_empty=True)
    cv.rect(47, 43, 61, 45, pal.c("kuro", 0), only_empty=True)

    # Heavy Squared Keyaki & Iron Floor Anchor Block (`巻藁台座`, `x=45..60, y=35..44`)
    # 3/4 sunlit bevelled top of anchor block (`y=35..39`)
    cv.outline_rect(45, 35, 60, 44, pal.c("darkwood", 0))
    for y in range(36, 40):
        for x in range(46, 60):
            cv.px(x, y, pal.c("cha", 6 if y == 39 else 5))
    # Thick front timber face (`y=40..43`) with forged black iron clamping bracket + bolts!
    for y in range(40, 44):
        for x in range(46, 60):
            cv.px(x, y, pal.c("cha", 4 if x < 54 else 3))
    cv.rect(49, 39, 56, 43, pal.c("kuro", 1))
    cv.outline_rect(49, 39, 56, 43, pal.c("kuro", 0))
    cv.px(50, 41, pal.c("kuro", 5))  # iron bolt head left
    cv.px(55, 41, pal.c("kuro", 5))  # iron bolt head right

    # Tapered Springy Cypress Striking Post (`立木`, `x=50..55, y=5..37`)
    # Upper exposed post tip (`y=5..10`) with 3/4 sunlit top bevel
    cv.outline_rect(50, 5, 55, 11, pal.c("darkwood", 0))
    cv.hline(51, 54, 6, pal.c("cedar", 6))  # sunlit post end-grain top!
    for y in range(7, 11):
        cv.px(51, y, pal.c("cha", 6))
        cv.px(52, y, pal.c("cha", 6))
        cv.px(53, y, pal.c("cha", 5))
        cv.px(54, y, pal.c("cha", 4))
    # Lower exposed post shaft (`y=31..37`) seated into iron collar
    for y in range(31, 38):
        cv.px(50, y, pal.c("darkwood", 0))
        cv.px(51, y, pal.c("cha", 6))
        cv.px(52, y, pal.c("cha", 5))
        cv.px(53, y, pal.c("cha", 5))
        cv.px(54, y, pal.c("cha", 3))
        cv.px(55, y, pal.c("darkwood", 0))
    cv.hline(50, 55, 37, pal.c("kuro", 0))

    # --- Thick Cylindrical Coiled Rice-Straw Makiwara Pad (`巻藁`, `x=47..58, y=10..31`) ---
    # 3/4 Elliptical Top Crown of wrapped straw bundle (`y=10..13`)
    cv.fill_ellipse(52.5, 11.5, 5.6, 2.2, pal.c("wood", 1))
    cv.fill_ellipse(52.5, 11.5, 4.6, 1.4, pal.c("yellow", 5))
    cv.hline(50, 55, 11, pal.c("cha", 5))  # wood post core peeking in top center

    # Cylindrical Straw Body (`y=12..31`) cinched by 3 Black-Hemp Rope Lashings (`黒麻縄`)
    for y in range(12, 32):
        for x in range(47, 59):
            if x in (47, 58) or y == 31:
                cv.px(x, y, pal.c("wood", 0))
                continue
            # 3 Tight Black-Hemp Binding Ropes at top (`y=13..14`), middle (`y=21..22`), bottom (`y=29..30`)
            if y in (13, 14, 21, 22, 29, 30):
                twist = (x + y) % 2 == 0
                if x < 53:
                    col = pal.c("kuro", 3 if twist else 1)
                else:
                    col = pal.c("kuro", 2 if twist else 0)
                cv.px(x, y, col)
            else:
                # Braided golden rice-straw texture + central worn white-yellow target zone (`y=16..20`)!
                in_strike_zone = (16 <= y <= 20) and (49 <= x <= 55)
                weave = ((x // 2) + y) % 3 == 0
                if in_strike_zone and not weave:
                    col = pal.c("yellow", 5 if x <= 53 else 4)
                elif x <= 50:
                    col = pal.c("yellow", 4) if not weave else pal.c("cha", 6)
                elif x <= 54:
                    col = pal.c("cha", 7 if not weave else 5)
                else:
                    col = pal.c("cha", 5 if not weave else 4)
                cv.px(x, y, col)
    # Crisp double-cross hemp knot (`男結び`) on front of top, middle & bottom bindings
    for ky in (13, 21, 29):
        cv.rect(52, ky, 53, ky + 1, pal.c("kuro", 4))
        cv.px(52, ky, pal.c("kuro", 6))

    # Forged iron corner L-straps reinforcing top & base of dojo weapon rack (`x=3..5, x=41..43`)
    for rx_edge in (3, 42):
        cv.rect(rx_edge, 4, rx_edge + 1, 5, pal.c("kuro", 0))
        cv.px(rx_edge, 4, pal.c("kuro", 4))
        cv.rect(rx_edge, 42, rx_edge + 1, 43, pal.c("kuro", 0))
        cv.px(rx_edge, 42, pal.c("kuro", 3))
    # Tsuru yellow bow-string tension line (`弦`) subtle glint along left edge of each bamboo shinai
    for sx in (8, 12, 16, 20):
        for ty in (10, 14, 18, 24, 28):
            cv.px(sx, ty, pal.c("yellow", 5))


def build_dojo_makiwara_shinai_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_dojo_shinai_bokken_rack(cv, pal)
    _draw_rope_bound_makiwara_post(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. se-f18-in-shikibuton-bedding-set.png (4x3 = 64x48px, furniture)
#    Laid-Out Edo Indigo-and-Crimson Geometric Asanoha Quilt Futon Bedding Set
#    with sobakawa buckwheat pillow and paper andon night-lamp
# ===========================================================================


def _draw_shikibuton_and_asanoha_quilt(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Draw plump laid-out 3/4 Shikibuton, Sobakawa pillow & Crimson-Indigo Asanoha quilt."""
    # Grounded 2-tone contact shadow (`x=4..47, y=41..45`)
    cv.rect(5, 43, 47, 45, pal.c("kuro", 1), only_empty=True)
    cv.rect(6, 42, 46, 44, pal.c("kuro", 0), only_empty=True)
    cv.rect(45, 12, 47, 43, pal.c("kuro", 1), only_empty=True)

    # --- 1. Under-Mattress (`敷布団` Shikibuton, `x=4..45, y=8..43`) ---
    # Rounded-corner plump cream cotton mattress visible at head (`y=8..17`) & base skirt (`y=40..43`)
    for y in range(8, 44):
        x0 = 5 if y in (8, 43) else 4
        x1 = 44 if y in (8, 43) else 45
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (8, 43):
                cv.px(x, y, pal.c("wood", 1))
            elif y >= 40:
                # Plump 3D cotton mattress front loft & side seam!
                cv.px(x, y, pal.c("cream", 4 if y == 40 else 3))
            else:
                tuft = (x % 8 == 0 and y == 13)
                if tuft:
                    cv.px(x, y, pal.c("cream", 3))  # subtle cotton quilt tuft stitch (`綴じ糸`)
                elif x < 28 and y < 14:
                    cv.px(x, y, pal.c("white", 6))
                else:
                    cv.px(x, y, pal.c("cream", 5))

    # --- 2. Sobakawa Buckwheat-Husk Bolster Pillow (`そば殻括り枕`, `x=16..33, y=7..15`) ---
    # Soft cast shadow under bolster pillow (`x=17..34, y=14..15`)
    cv.rect(17, 14, 34, 15, pal.c("cream", 3))
    for y in range(7, 15):
        for x in range(16, 34):
            # Cinched bow-like bolster silhouette (slightly pinched at tied ends `x=16..17` & `x=32..33`)
            if y in (7, 14) and x in (16, 33):
                continue
            if y in (7, 14) or x in (16, 33):
                cv.px(x, y, pal.c("navy", 0))
            elif x <= 19 or x >= 30:
                # Deep Indigo Aizome gathered pillow ends with white tie cord!
                if x in (19, 30):
                    cv.px(x, y, pal.c("cha", 6))  # hemp tie cord cinching buckwheat bolster
                else:
                    cv.px(x, y, pal.c("navy", 3 if y <= 10 else 2))
            elif 22 <= x <= 27:
                # Crisp white cotton center Makura-kake band (`枕掛け`) over earthy sobakawa weave
                cv.px(x, y, pal.c("white", 6 if y <= 10 else 5))
            else:
                # Earthy brown-tan woven Sobakawa buckwheat cloth (`そば殻布`)
                check = (x + y) % 2 == 0
                cv.px(x, y, pal.c("cha", 5 if check else 4) if y <= 11 else pal.c("soil", 3))

    # --- 3. Draped Kakebuton Quilt (`麻の葉掛け布団`, `x=3..46, y=16..41`) ---
    for y in range(16, 42):
        qx0 = 4 if y in (16, 41) else 3
        qx1 = 45 if y in (16, 41) else 46
        for x in range(qx0, qx1 + 1):
            if x in (qx0, qx1) or y in (16, 41):
                cv.px(x, y, pal.c("navy", 0))
                continue

            # Folded-back crisp white cotton collar sheet (`白襟布`, `y=17..20`)
            if 17 <= y <= 19:
                cv.px(x, y, pal.c("white", 6 if (y == 17 or x < 28) else 5))
                continue
            if y == 20:
                cv.px(x, y, pal.c("coolwhite", 4))  # crisp fold crease under white collar
                continue

            # Plump 3/4 Front Quilt Thickness (`y=38..40`) in deep indigo velvet border
            if y >= 38:
                if y == 38 and 9 <= x <= 40:
                    cv.px(x, y, pal.c("red", 2))
                else:
                    cv.px(x, y, pal.c("navy", 2 if y == 38 else 1))
                continue

            # Wide Deep-Indigo Aizome Outer Quilt Border (`藍染額縁`, `x=4..8`, `x=41..45`, `y=21`, `y=37`)
            if x <= 8 or x >= 41 or y in (21, 37):
                # Subtle gold/white corner basting stitches (`しつけ糸`) at border intervals
                stitch = (x in (6, 43) and y % 4 == 1) or (y in (21, 37) and x % 5 == 0)
                if stitch:
                    cv.px(x, y, pal.c("navy", 5))
                else:
                    cv.px(x, y, pal.c("navy", 3 if (x + y < 52) else 2))
                continue

            # --- Inner Crimson Panel (`x=9..40, y=22..36`): Authentic Geometric Asanoha Star Lattice! ---
            # 6x6 repeating hemp-star geometric tile (pure geometry, ZERO text!)
            gx = (x - 9) % 6
            gy = (y - 22) % 6
            lit_half = (x + y) < 56
            if gx == 0 and gy == 0:
                # Brilliant white-pink star hub (`麻の葉` 6-ray vertex)
                col = pal.c("white", 6) if lit_half else pal.c("pink", 5)
            elif gx == 3 and gy == 3:
                # Secondary diamond star center
                col = pal.c("yellow", 5) if lit_half else pal.c("pink", 4)
            elif gx == gy or (gx + gy) == 6 or gx == 0 or gy == 0:
                # Crisp pale-crimson / rose geometric star rays!
                col = pal.c("pink", 4) if lit_half else pal.c("red", 4)
            else:
                # Rich quilted crimson silk triangles with gentle plump loft shading
                col = pal.c("red", 3 if lit_half else 2)
            cv.px(x, y, col)


def _draw_paper_andon_and_tea_tray(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sculpt square wooden-frame Paper Kaku-Andon night-lamp + bedside tea tray."""
    # Soft warm floor glow + grounded shadow around Kaku-Andon (`x=48..62, y=33..45`)
    cv.rect(49, 36, 62, 38, pal.c("kuro", 1), only_empty=True)
    cv.rect(50, 42, 61, 45, pal.c("kuro", 1), only_empty=True)

    # --- 1. Traditional Square Cedar & Washi Kaku-Andon Night-Lamp (`角行灯`, `x=49..60, y=9..36`) ---
    # Top arched wooden carry-handle (`把手`, `x=51..58, y=9..12`)
    cv.hline(52, 57, 9, pal.c("darkwood", 0))
    cv.hline(52, 57, 10, pal.c("cha", 6))
    cv.vline(51, 10, 12, pal.c("darkwood", 1))
    cv.vline(58, 10, 12, pal.c("darkwood", 1))

    # 3/4 Open Wooden Top Frame (`火袋上部`, `x=49..60, y=12..15`) radiating warm inner amber light
    cv.rect(49, 12, 60, 15, pal.c("darkwood", 0))
    cv.hline(50, 59, 13, pal.c("cha", 5))
    cv.hline(50, 59, 14, pal.c("cha", 4))
    cv.rect(51, 13, 58, 14, pal.c("orange", 5))
    cv.hline(53, 56, 14, pal.c("yellow", 5))

    # Glowing Washi Paper Lantern Body (`和紙火袋`, `x=49..60, y=15..31`)
    # Front face (`x=49..57`) + 3/4 slightly darker right side face (`x=57..60`) for true 3D box!
    cv.outline_rect(49, 15, 60, 31, pal.c("darkwood", 0))
    cv.vline(57, 15, 31, pal.c("darkwood", 1))  # 3/4 corner post separating front & right washi panels!
    for y in range(16, 31):
        # Front Washi Panel (`x=50..56`) with warm radial oil-wick glow (`cx=53, cy=24`)
        for x in range(50, 57):
            if y in (20, 26):
                cv.px(x, y, pal.c("cha", 4))  # delicate horizontal wooden kumiko muntins
            else:
                d = math.hypot(x - 53.0, y - 23.5)
                if d <= 1.5:
                    cv.px(x, y, pal.c("white", 6))   # bright oil-dish flame core silhouette!
                elif d <= 3.3:
                    cv.px(x, y, pal.c("yellow", 5))  # golden-ivory warm halo
                elif d <= 5.5:
                    cv.px(x, y, pal.c("orange", 5))  # warm amber washi paper
                else:
                    cv.px(x, y, pal.c("cream", 5))   # creamy outer washi corner
        # Right 3/4 Washi Side Panel (`x=58..59`)
        for x in range(58, 60):
            if y in (20, 26):
                cv.px(x, y, pal.c("darkwood", 2))
            else:
                cv.px(x, y, pal.c("orange", 4 if 21 <= y <= 26 else 3))

    # Square Lacquered Base Stand with Oil-Wick Drawer (`行灯台座`, `x=48..61, y=31..36`)
    cv.rect(48, 31, 61, 36, pal.c("darkwood", 0))
    cv.hline(49, 60, 32, pal.c("cha", 5))
    cv.rect(49, 33, 58, 35, pal.c("darkwood", 2))
    cv.rect(59, 33, 60, 35, pal.c("darkwood", 1))  # 3/4 shaded right cheek of lamp stand
    cv.px(53, 34, pal.c("orange", 4))  # tiny brass drawer ring on lamp base!

    # --- 2. Bedside Vermilion Lacquer Tea Tray & Celadon Pillow-Water Cup (`枕元茶盆`, `x=49..59, y=38..44`) ---
    cv.fill_ellipse(54.0, 41.5, 5.2, 2.8, pal.c("darkwood", 0))
    cv.fill_ellipse(54.0, 41.2, 4.3, 2.0, pal.c("red", 3))
    cv.fill_ellipse(54.0, 41.3, 3.3, 1.3, pal.c("red", 2))
    # Small Celadon Yunomi Teacup (`湯呑`) + Lid/Matcha glint on tray (`x=51..57, y=38..42`)
    cv.rect(51, 38, 54, 41, pal.c("teal", 1))
    cv.rect(52, 38, 53, 40, pal.c("teal", 4))
    cv.px(52, 38, pal.c("white", 6))
    # Tiny companion dark-wood coaster / lid (`茶托`) & brass snuffing pin beside yunomi
    cv.rect(55, 40, 57, 41, pal.c("darkwood", 1))
    cv.px(56, 40, pal.c("orange", 4))

    # Subtle folded corner & traditional four-corner white silk tuft knots (`角房`) on Kakebuton
    for tx, ty in ((6, 22), (43, 22), (6, 36), (43, 36)):
        cv.px(tx, ty, pal.c("white", 6))
        cv.px(tx + (1 if tx < 25 else -1), ty, pal.c("coolwhite", 4))


def build_shikibuton_bedding_set(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_shikibuton_and_asanoha_quilt(cv, pal)
    _draw_paper_andon_and_tea_tray(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("se-f18-in-kaidan-dansu-step-chest.png", (64, 64), build_kaidan_dansu_step_chest),
    ("se-f18-in-katana-kake-tansu-set.png", (64, 48), build_katana_kake_tansu_set),
    ("se-f18-in-izakaya-robata-counter.png", (80, 48), build_izakaya_robata_counter),
    ("se-f18-in-dojo-makiwara-shinai-rack.png", (64, 48), build_dojo_makiwara_shinai_rack),
    ("se-f18-in-shikibuton-bedding-set.png", (64, 48), build_shikibuton_bedding_set),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f72_sengoku_interiors_b_") as tmp:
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
            print(f"F72 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F72 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F72 Sengoku-Edo Final 5 Interiors B (5 PNGs)"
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
        help="Locked JSON palette path (sengoku-edo.json)",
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
