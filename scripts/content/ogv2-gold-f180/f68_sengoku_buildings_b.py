#!/usr/bin/env python3
"""Gold Standard F68 generator for sengoku-edo Hero Buildings B (ogv2-f180).

Produces ONLY these 3 handcrafted 3/4 pixel-art Sengoku-Edo hero buildings
locked 100% to `harness/object-gen-v2/palettes/sengoku-edo.json`
(`pv=0, av=0, #000000=0`, crisp pure white shikkui plaster, dark ibushi kawara
tiles, ZERO yellow cast):

  1. se-f18-bld-kabuki-shibai-theater.png (8x7 tiles = 128x112 px)
     Edo Kabuki Theaterhouse (`에도 가부키 시바이고야 극장`, Shibai-goya) —
     elevated wooden yagura drum turret on dark ibushi kawara roof, crimson /
     indigo / pure-white striped theatre bunting, festive chochin lantern row,
     illustrated picture boards & indigo/crimson kamon noren, and a Folding-Fan
     & Dual Theatre-Mask Pictogram Plaque (`signSlot: dx=2, dy=4, w=4, h=1`).

  2. se-f18-bld-tanegashima-gun-arsenal.png (6x6 tiles = 96x96 px)
     Sengoku Matchlock Teppo & Gunpowder Storehouse (`전국 다네가시마 조총·화약고`,
     Dozo-Kura) — fireproof thick pure-white shikkui kura plaster walls &
     stepped udatsu fire-parapets, recessed iron-shuttered windows, rack of 5
     matchlock arquebuses & gunpowder kegs under eaves, namako-kabe base, and a
     Crossed-Arquebus & Flame-Ball Pictogram Plaque (`signSlot: dx=1, dy=3, w=4, h=1`).

  3. se-f18-bld-shinobi-karakuri-yashiki.png (6x6 tiles = 96x96 px)
     Hidden Iga/Koga Ninja Manor House (`이가·코가 시노비 카라쿠리 저택`) —
     dark smoked yakisugi cedar walls, steep irimoya kawara roof with concealed
     attic lookout slit & secret roof hatch, revolving donden-gaeshi trick door,
     clustered green moso bamboo grove screens, and a Four-Point Shuriken &
     Crescent-Shadow Pictogram Plaque (`signSlot: dx=1, dy=3, w=4, h=1`).

CRITICAL SIGNBOARD RULE (방식 1):
  - ZERO Kanji / Kana / Hangul / English letters or text strokes anywhere!
  - Crisp, high-contrast Japanese Kamon crests and Pictogram Plaques aligned
    cleanly inside each building's `signSlot` tile coordinates.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Mapping, Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

DEFAULT_PALETTE = ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _hex_to_rgba(hx: str) -> Color:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PaletteBank:
    """Locked ramp lookup backed 100% by palettes/sengoku-edo.json (zero yellow)."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[Color]] = {
            name: [_hex_to_rgba(hx) for hx in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb: set[tuple[int, int, int]] = {
            (c[0], c[1], c[2]) for cols in self.ramps.values() for c in cols
        }

    def c(self, ramp: str, idx: int) -> Color:
        if ramp == "yellow":
            raise ValueError("Yellow ramp is forbidden to guarantee zero yellow cast!")
        arr = self.ramps[ramp]
        if idx < 0:
            return arr[0]
        if idx >= len(arr):
            return arr[-1]
        return arr[idx]


class PixelCanvas:
    """Deterministic binary-alpha RGBA canvas with 3/4 Sengoku-Edo helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px_access = self.img.load()

    def c(self, ramp: str, idx: int) -> Color:
        return self.pal.c(ramp, idx)

    def p(self, x: int, y: int, col: Color | None) -> None:
        if col is not None and 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def p_under(self, x: int, y: int, col: Color | None) -> None:
        if col is not None and 0 <= x < self.w and 0 <= y < self.h:
            if self.px_access[x, y][3] == 0:
                self.px_access[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.px_access[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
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

    def disc(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                if dx * dx + dy * dy <= 1.0:
                    self.px_access[x, y] = col

    def stamp(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        cmap: Mapping[str, Color | None],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                col = cmap.get(ch)
                if col is not None:
                    self.p(ox + dx, oy + dy, col)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


def paint_shikkui_wall(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int, seed: int = 11
) -> None:
    """Crisp pure-white Edo Shikkui plaster (漆喰) with cool silver-slate shadow."""
    w = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        ry = y - y0
        for x in range(x0, x1 + 1):
            rx = x - x0
            n = _hnoise(x // 2, y // 2, seed)
            if ry <= 1:
                col = cv.c("coolwhite", 2) if ry == 0 else cv.c("white", 3)
            elif rx < w * 0.62:
                if n < 38:
                    col = cv.c("white", 5)
                elif n < 210:
                    col = cv.c("white", 6)
                else:
                    col = cv.c("coolwhite", 4)
            else:
                if n < 60:
                    col = cv.c("coolwhite", 3)
                elif n < 195:
                    col = cv.c("white", 5)
                else:
                    col = cv.c("white", 4)
            cv.p(x, y, col)


def paint_namako_skirt(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int
) -> None:
    """Traditional Namako-kabe (海鼠壁): dark kawara slate with crisp white diagonal joints."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            u = (x - x0) + (y - y0)
            v = (x - x0) - (y - y0)
            if u % 6 == 0 or v % 6 == 0:
                joint_hi = (u % 6 == 0 and v % 6 == 0)
                cv.p(x, y, cv.c("white", 6) if joint_hi else cv.c("white", 5))
            elif (u - 1) % 6 == 0 or (v - 1) % 6 == 0:
                cv.p(x, y, cv.c("coolwhite", 2))
            else:
                shade = 2 if ((x + y) % 5 == 0) else 1
                cv.p(x, y, cv.c("kawara", shade))
    cv.hline(x0, x1, y0, cv.c("white", 4))
    cv.hline(x0, x1, y1, cv.c("ibushi", 0))


def paint_ishigaki_plinth(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int, seed: int = 29
) -> None:
    """Cut granite Ishigaki foundation courses with top bevel & mortar seams."""
    cv.hline(x0, x1, y0, cv.c("stone", 5))
    for y in range(y0 + 1, y1 + 1):
        course = (y - (y0 + 1)) // 3
        is_seam_y = ((y - (y0 + 1)) % 3 == 2) or (y == y1)
        stagger = (course * 5) % 9
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or is_seam_y:
                cv.p(x, y, cv.c("stone", 0 if y == y1 else 1))
                continue
            bx = (x - x0 + stagger) // 9
            in_bx = (x - x0 + stagger) % 9
            if in_bx == 0:
                cv.p(x, y, cv.c("stone", 1))
            else:
                n = _hnoise(bx, course, seed)
                base_idx = 4 if (x < (x0 + x1) // 2 and in_bx <= 2) else (3 if n > 90 else 2)
                if y == y0 + 1 and in_bx in (1, 2, 3):
                    base_idx = min(5, base_idx + 1)
                cv.p(x, y, cv.c("stone", base_idx))


def paint_ibushi_slope(
    cv: PixelCanvas,
    y_top: int,
    y_bot: int,
    x_left_top: int,
    x_right_top: int,
    flare_px: int,
    pitch_x: int = 4,
    course_h: int = 5,
    dark_bias: int = 0,
) -> None:
    """3/4 pitched smoked silver-slate Ibushi-gin Kawara roof with round nokimaru eaves."""
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span
        curve = int(round((t ** 1.18) * flare_px))
        xl = x_left_top - curve
        xr = x_right_top + curve
        ry = y - y_top
        is_course_lip = (ry % course_h == course_h - 1) and (y < y_bot - 1)
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                cv.p(x, y, cv.c("ibushi", 0))
                continue
            if x in (xl + 1, xr - 1):
                cv.p(x, y, cv.c("ibushi", 5 if x == xl + 1 else 3))
                continue
            sun_boost = 1 if x < (xl + xr) * 0.48 else 0
            col_mod = (x - xl) % pitch_x
            if y == y_bot:
                cv.p(x, y, cv.c("ibushi", 0))
            elif y == y_bot - 1:
                # Nokimaru round eaves end-tiles with crisp silver rims
                if col_mod == 1:
                    cv.p(x, y, cv.c("ibushi", max(2, 6 - dark_bias)))
                elif col_mod == 2:
                    cv.p(x, y, cv.c("kawara", max(2, 4 - dark_bias)))
                else:
                    cv.p(x, y, cv.c("ibushi", 1))
            elif col_mod == 1:
                # Marugawara convex ridge roll (sunlit left highlight)
                idx = max(1, (4 if is_course_lip else 5) + sun_boost - dark_bias)
                cv.p(x, y, cv.c("ibushi", min(6, idx)))
            elif col_mod == 2:
                idx = max(1, (2 if is_course_lip else 3) + sun_boost - dark_bias)
                cv.p(x, y, cv.c("kawara", idx))
            elif col_mod == 3:
                cv.p(x, y, cv.c("kawara", max(0, 1 - dark_bias)))
            else:
                # Hiragawara concave pan tile channel
                idx = max(0, (1 if is_course_lip else 2) + (1 if sun_boost and not is_course_lip else 0) - dark_bias)
                cv.p(x, y, cv.c("ibushi", idx))


# ==============================================================================
# SPRITE 1: se-f18-bld-kabuki-shibai-theater.png (8x7 tiles = 128x112 px)
# ==============================================================================

FAN_MASK_PLAQUE_ROWS: tuple[str, ...] = (
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "bGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGb",
    "bGccccccccccccccccccccccccccccccGccccccccccccccccccccccccccccccb",
    "bGckkkkkkkkkkkkkkkkkkkkkkkkkkkkcGckkkkkkkkkkkkkkkkkkkkkkkkkkkkcb",
    "bGckkkkkkWWWWrrrrWWWWkkkkkkkkkkcGckkkkkWWWWWWkkkkkNkkkkNkkkkkkcb",
    "bGckkkkWWWrrrWWWWrrrWWWkkkkkkkkcGckkkkWWWWWWWWkkkkNNWWNNkkkkkkcb",
    "bGckkkWWrrWWWrrrrWWWrrWWkkkkkkkcGckkkWWrrWWrrWWkkNNWWWWNNkkkkkcb",
    "bGckkWWrrWWooWWWWooWWrrWWkkkkkkcGckkkWWkkWWkkWWkkNWkWWkWNkkkkkcb",
    "bGckkkWWrWWooWWWWooWWrWWkkkkkkkcGckkkWWrWWWWrWWkkNWWWWWWNNkkkkcb",
    "bGckkkkWWrrWWooooWWrrWWkkkkkkkkcGckkkkWWrrrrWWkkkkNWrrWWNkkkkkcb",
    "bGckkkkkkWWooOOOOooWWkkkkkkkkkkcGckkkkkWWssWWkkkkkkNWWWNkkkkkkcb",
    "bGckkkkkkkkOOOOOOOOkkkkkkkkkkkkcGckkkkkkWWWWkkkkkkkkNNNkkkkkkkcb",
    "bGckkkkkkkkkkOOOOkkkkkkkkkkkkkkcGckkkkkkkkkkkkkkkkkkkkkkkkkkkkcb",
    "bGccccccccccccccccccccccccccccccGccccccccccccccccccccccccccccccb",
    "bGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGb",
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
)


def _draw_kabuki_yagura_turret(cv: PixelCanvas) -> None:
    """Elevated Edo Kabuki Yagura (櫓) drum tower crowning the roof ridge."""
    # Mini hipped ibushi kawara canopy over the yagura (x=45..82, y=2..9)
    paint_ibushi_slope(cv, y_top=3, y_bot=9, x_left_top=49, x_right_top=78, flare_px=4, pitch_x=3, course_h=3)
    cv.rect(48, 2, 79, 3, cv.c("ibushi", 4))
    cv.hline(49, 78, 1, cv.c("ibushi", 1))
    cv.hline(50, 77, 2, cv.c("ibushi", 6))
    # Upturned mini onigawara corner caps
    for ox in (46, 80):
        cv.rect(ox, 1, ox + 1, 3, cv.c("ibushi", 2))
        cv.p(ox, 1, cv.c("ibushi", 6))
        cv.p(ox + 1, 2, cv.c("kawara", 4))

    # Yagura interior shadow & hinoki corner posts (x=48..79, y=10..25)
    cv.rect(49, 10, 78, 25, cv.c("kuro", 0))
    for px in (49, 55, 72, 78):
        cv.vline(px, 10, 25, cv.c("cedar", 4 if px < 64 else 3))
        cv.vline(px + 1, 10, 25, cv.c("wood", 2))

    # Yagura Mizuhiki valance (crimson/indigo/white) at y=10..12
    for x in range(50, 78):
        band = ((x - 50) // 4) % 3
        if band == 0:
            col = cv.c("red", 3)
        elif band == 1:
            col = cv.c("white", 6)
        else:
            col = cv.c("navy", 3)
        cv.vline(x, 10, 11, col)
        if (x - 50) % 4 in (1, 2):
            cv.p(x, 12, col)

    # Iconic Yagura-daiko (櫓太鼓) barrel drum mounted inside turret (x=57..70, y=13..22)
    cv.rect(57, 15, 70, 20, cv.c("aka", 3))
    cv.hline(58, 69, 14, cv.c("aka", 4))
    cv.hline(58, 69, 21, cv.c("aka", 2))
    # Taut pure-white drumhead facing front-left with geometric mitsu-domoe dots
    cv.disc(63.5, 17.5, 4.4, 4.2, cv.c("coolwhite", 3))
    cv.disc(63.5, 17.5, 3.5, 3.3, cv.c("white", 6))
    for tx, ty in ((63, 16), (62, 18), (65, 18)):
        cv.p(tx, ty, cv.c("kuro", 0))
    # Drum tacks & cedar stand legs
    for dx in (58, 69):
        for dy in (15, 17, 19):
            cv.p(dx, dy, cv.c("orange", 4))
    cv.line(59, 21, 57, 25, cv.c("cedar", 4))
    cv.line(68, 21, 70, 25, cv.c("cedar", 3))

    # Yagura wrap-around wooden lattice railing (y=21..25) & crimson/indigo垂れ幕 skirt
    cv.hline(47, 80, 21, cv.c("cedar", 5))
    cv.hline(47, 80, 25, cv.c("wood", 1))
    for rx in range(48, 80, 3):
        cv.vline(rx, 22, 24, cv.c("cedar", 3))
    # Turret base saddle flashing onto main roof
    cv.rect(46, 26, 81, 27, cv.c("ibushi", 2))
    cv.hline(46, 81, 26, cv.c("white", 5))


def _draw_kabuki_gallery_and_lanterns(cv: PixelCanvas) -> None:
    """2F Sajiki gallery, crimson/indigo/white theatre bunting, and chochin lantern row."""
    # Structural 2F pure-white shikkui facade & timber posts (x=9..118, y=46..63)
    paint_shikkui_wall(cv, 10, 46, 117, 63, seed=41)
    cv.vline(9, 46, 63, cv.c("wood", 0))
    cv.vline(118, 46, 63, cv.c("wood", 0))
    for px in (10, 37, 63, 64, 90, 117):
        cv.vline(px, 46, 63, cv.c("wood", 2 if px < 70 else 1))

    # 2F Renji-mado theatre spectator windows (left, center-left, center-right, right)
    for wx0, wx1 in ((14, 33), (41, 59), (68, 86), (94, 113)):
        cv.rect(wx0, 52, wx1, 59, cv.c("kuro", 0))
        cv.frame(wx0, 52, wx1, 59, cv.c("wood", 2))
        for lx in range(wx0 + 2, wx1, 3):
            cv.vline(lx, 53, 58, cv.c("cedar", 4))
            # Cool shoji interior backlight behind lattice
            if lx + 1 < wx1:
                cv.vline(lx + 1, 54, 57, cv.c("coolwhite", 3))

    # Crimson / Indigo / Pure-White Striped Theatre Bunting (幕) draped across eaves (y=46..51)
    for x in range(8, 120):
        stripe = ((x - 8) // 5) % 3
        local_x = (x - 8) % 5
        swag_drop = 1 if ((x - 8) % 15 in range(4, 11)) else 0
        y_end = 50 + swag_drop
        if stripe == 0:
            c_hi, c_mid, c_lo = cv.c("red", 4), cv.c("red", 2), cv.c("red", 0)
        elif stripe == 1:
            c_hi, c_mid, c_lo = cv.c("navy", 4), cv.c("navy", 2), cv.c("navy", 0)
        else:
            c_hi, c_mid, c_lo = cv.c("white", 6), cv.c("white", 4), cv.c("coolwhite", 1)
        for y in range(46, y_end + 1):
            if y == 46:
                cv.p(x, y, c_lo)
            elif y == y_end:
                cv.p(x, y, c_lo)
            elif local_x == 0:
                cv.p(x, y, c_lo)
            elif local_x in (1, 2):
                cv.p(x, y, c_hi)
            else:
                cv.p(x, y, c_mid)

    # 2F Vermilion & darkwood Sajiki balcony balustrade (y=60..63)
    cv.hline(9, 118, 60, cv.c("aka", 4))
    cv.hline(9, 118, 63, cv.c("wood", 1))
    for bx in range(10, 118):
        if (bx - 10) % 4 == 0:
            cv.vline(bx, 61, 62, cv.c("aka", 3))
            cv.p(bx, 60, cv.c("orange", 4))
        else:
            cv.vline(bx, 61, 62, cv.c("kuro", 1))

    # Row of 8 Festive Edo Chochin Paper Lanterns suspended along gallery (y=50..59)
    lantern_xs = (15, 29, 43, 57, 70, 84, 98, 112)
    for idx, lx in enumerate(lantern_xs):
        is_crimson = (idx % 2 == 0)
        cv.vline(lx, 49, 50, cv.c("kuro", 1))
        # Top & bottom black lacquer caps
        cv.hline(lx - 1, lx + 1, 51, cv.c("kuro", 0))
        cv.hline(lx - 1, lx + 1, 58, cv.c("kuro", 0))
        cv.p(lx, 59, cv.c("red", 3))
        # Oval ribbed lantern body (x=lx-2..lx+2, y=52..57)
        for ly in range(52, 58):
            half_w = 2 if 53 <= ly <= 56 else 1
            for dx in range(-half_w, half_w + 1):
                if abs(dx) == half_w and half_w == 2:
                    col = cv.c("red", 1) if is_crimson else cv.c("coolwhite", 2)
                elif ly in (54, 55) and abs(dx) <= 1:
                    col = cv.c("aka", 6) if dx == 0 else (cv.c("red", 4) if is_crimson else cv.c("white", 6))
                elif ly % 2 == 0:
                    col = cv.c("red", 3) if is_crimson else cv.c("white", 5)
                else:
                    col = cv.c("red", 2) if is_crimson else cv.c("coolwhite", 4)
                cv.p(lx + dx, ly, col)


def _draw_kabuki_ground_story(cv: PixelCanvas) -> None:
    """1F pent eaves, signSlot plaque, ticket box, picture boards, noren & sake casks."""
    # Flanking 1F Ibushi-gin Hisashi pent roofs (left x=5..31, right x=96..122, y=64..77)
    paint_ibushi_slope(cv, y_top=64, y_bot=77, x_left_top=8, x_right_top=31, flare_px=3, pitch_x=4, course_h=4)
    paint_ibushi_slope(cv, y_top=64, y_bot=77, x_left_top=96, x_right_top=119, flare_px=3, pitch_x=4, course_h=4)

    # Central `signSlot` (dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79):
    # Folding-Fan (扇) & Dual Kabuki Theatre-Masks Pictogram Plaque — ZERO text!
    plaque_map: dict[str, Color | None] = {
        "b": cv.c("wood", 0),
        "G": cv.c("cedar", 4),
        "c": cv.c("orange", 4),
        "k": cv.c("kuro", 0),
        "W": cv.c("white", 6),
        "s": cv.c("coolwhite", 3),
        "r": cv.c("red", 3),
        "o": cv.c("orange", 4),
        "O": cv.c("orange", 5),
        "N": cv.c("navy", 4),
    }
    cv.stamp(32, 64, FAN_MASK_PLAQUE_ROWS, plaque_map)
    # Crisp brass corner studs & fan pivot highlight
    for cx, cy in ((34, 66), (93, 66), (34, 77), (93, 77), (63, 66), (63, 77)):
        cv.p(cx, cy, cv.c("white", 6))
    cv.p(47, 75, cv.c("white", 6))

    # 1F Main Ground Wall & Namako-kabe Wainscot (x=9..118, y=78..104)
    paint_shikkui_wall(cv, 10, 78, 47, 92, seed=53)
    paint_shikkui_wall(cv, 80, 78, 117, 92, seed=57)
    paint_namako_skirt(cv, 10, 93, 46, 103)
    paint_namako_skirt(cv, 81, 93, 117, 103)

    # Heavy timber ground pillars
    for px in (9, 10, 46, 47, 80, 81, 117, 118):
        cv.vline(px, 78, 104, cv.c("wood", 1 if px % 2 == 1 else 3))

    # Left Bay (x=13..43, y=80..95): Illustrated E-kanban Picture Board & Ticket Counter
    # Framed picture board showing pure pictorial samurai kabuto & sakura blossom wave (zero text!)
    cv.rect(13, 80, 27, 92, cv.c("navy", 1))
    cv.frame(13, 80, 27, 92, cv.c("cedar", 4))
    cv.disc(20, 86, 4.0, 3.5, cv.c("white", 5))
    # Crescent kabuto crest silhouette on picture board
    cv.line(17, 83, 20, 85, cv.c("orange", 5))
    cv.line(23, 83, 20, 85, cv.c("orange", 5))
    cv.rect(18, 85, 22, 88, cv.c("kuro", 1))
    cv.p(15, 82, cv.c("pink", 4))
    cv.p(25, 83, cv.c("pink", 4))
    cv.hline(14, 26, 90, cv.c("blue", 4))

    # Wooden Kido ticket counter window (x=30..43, y=81..94)
    cv.rect(30, 81, 43, 93, cv.c("kuro", 0))
    cv.frame(30, 81, 43, 93, cv.c("cedar", 3))
    cv.hline(29, 44, 93, cv.c("floorwood", 4))
    cv.hline(29, 44, 94, cv.c("wood", 2))
    for gx in range(32, 42, 2):
        cv.vline(gx, 82, 89, cv.c("cedar", 5))
    # Warm lantern glow inside ticket booth
    cv.rect(34, 90, 39, 92, cv.c("orange", 4))

    # Right Bay (x=84..114, y=80..104): Second Picture Panel & Stacked Komodaru Sake Casks
    cv.rect(84, 80, 97, 91, cv.c("red", 1))
    cv.frame(84, 80, 97, 91, cv.c("cedar", 4))
    # Pictorial cherry tree & white fan motif on right e-kanban (zero text!)
    cv.disc(90.5, 84.5, 3.8, 2.8, cv.c("pink", 4))
    cv.disc(89.5, 83.8, 2.0, 1.6, cv.c("white", 6))
    cv.vline(90, 87, 90, cv.c("wood", 2))

    # Stacked Komodaru celebratory straw-wrapped sake casks (x=99..115, y=83..104)
    for barrel_box in ((103, 83, 111, 92), (99, 93, 106, 103), (108, 93, 115, 103)):
        bx0, by0, bx1, by1 = barrel_box
        cv.rect(bx0, by0, bx1, by1, cv.c("straw", 4))
        cv.vline(bx0, by0, by1, cv.c("straw", 1))
        cv.vline(bx1, by0, by1, cv.c("straw", 1))
        cv.hline(bx0, bx1, by0, cv.c("straw", 5))
        cv.hline(bx0, bx1, by1, cv.c("straw", 1))
        # Indigo rope cross-bindings & circular geometric mon (zero kanji!)
        cv.hline(bx0 + 1, bx1 - 1, by0 + 2, cv.c("navy", 2))
        cv.hline(bx0 + 1, bx1 - 1, by1 - 2, cv.c("navy", 2))
        mcx, mcy = (bx0 + bx1) // 2, (by0 + by1) // 2
        cv.disc(mcx, mcy, 1.8, 1.8, cv.c("white", 6))
        cv.p(mcx, mcy, cv.c("red", 3))

    # Central Grand Theatre Entrance (dx=3..4 -> x=48..79, y=80..109)
    cv.rect(48, 80, 79, 104, cv.c("kuro", 0))
    # Warm wooden genkan stage vestibule & flanking shoji sidelights
    for sx0, sx1 in ((49, 53), (74, 78)):
        cv.rect(sx0, 81, sx1, 103, cv.c("coolwhite", 4))
        cv.frame(sx0, 81, sx1, 103, cv.c("cedar", 3))
        for sy in range(85, 102, 4):
            cv.hline(sx0 + 1, sx1 - 1, sy, cv.c("cedar", 2))
    # Warm stage floor glimpse inside open theatre portal (x=55..72, y=94..103)
    cv.rect(56, 97, 71, 103, cv.c("floorwood", 2))
    cv.hline(57, 70, 99, cv.c("floorwood", 3))

    # 4-Panel Indigo & Crimson Noren Curtain at x=54..73, y=80..91 with pure geometric diamond Kamon
    cv.hline(54, 73, 80, cv.c("cedar", 4))
    noren_panels = ((55, 58, True), (60, 63, False), (64, 67, False), (69, 72, True))
    for nx0, nx1, is_red in noren_panels:
        ramp = "red" if is_red else "navy"
        cv.rect(nx0, 81, nx1, 91, cv.c(ramp, 2))
        cv.vline(nx0, 81, 91, cv.c(ramp, 3))
        cv.hline(nx0, nx1, 91, cv.c(ramp, 0))
        # Tiny 4-pixel diamond kamon (zero text!)
        mx = (nx0 + nx1) // 2
        cv.p(mx, 85, cv.c("white", 6))
        cv.p(mx + 1, 86, cv.c("white", 6))
        cv.p(mx, 87, cv.c("white", 6))
        cv.p(mx - 1, 86, cv.c("white", 5))

    # Ishigaki Granite Plinth & Central Broad Theatre Stone Steps (y=104..109)
    paint_ishigaki_plinth(cv, 8, 104, 46, 109, seed=61)
    paint_ishigaki_plinth(cv, 81, 104, 119, 109, seed=63)
    for step_i, sy in enumerate((104, 106, 108)):
        cv.hline(46 - step_i, 81 + step_i, sy, cv.c("stone", 6 if step_i == 0 else 5))
        cv.hline(46 - step_i, 81 + step_i, sy + 1, cv.c("stone", 3 if step_i < 2 else 1))
        cv.p(46 - step_i, sy, cv.c("stone", 1))
        cv.p(81 + step_i, sy, cv.c("stone", 1))

    # Ground contact shadow (y=110..111)
    cv.hline(10, 119, 110, cv.c("kuro", 0))
    cv.hline(14, 117, 111, cv.c("kuro", 1))


def build_kabuki_shibai_theater(pal: PaletteBank) -> PixelCanvas:
    """Build `se-f18-bld-kabuki-shibai-theater.png` (128x112 px = 8x7 tiles)."""
    cv = PixelCanvas(128, 112, pal)

    # 1. Main 3/4 Dark Ibushi Kawara Roof Slope (y=13..45, x=4..123)
    paint_ibushi_slope(
        cv,
        y_top=14,
        y_bot=45,
        x_left_top=11,
        x_right_top=116,
        flare_px=7,
        pitch_x=4,
        course_h=5,
    )

    # Main Heavy Kawara Ridge Beam (棟, x=10..117, y=10..14) + Onigawara End Caps
    cv.rect(12, 11, 115, 14, cv.c("ibushi", 2))
    cv.hline(12, 115, 10, cv.c("ibushi", 0))
    cv.hline(13, 114, 11, cv.c("white", 5))
    cv.hline(13, 114, 12, cv.c("ibushi", 5))
    cv.hline(13, 114, 14, cv.c("kawara", 0))
    for ox in (9, 115):
        cv.rect(ox, 7, ox + 3, 14, cv.c("ibushi", 1))
        cv.rect(ox + 1, 8, ox + 2, 12, cv.c("ibushi", 5))
        cv.p(ox + 1, 7, cv.c("white", 6))
        cv.p(ox, 6, cv.c("ibushi", 3))
        cv.p(ox + 3, 6, cv.c("ibushi", 3))

    # Central Chidori-hafu (千鳥破風) Triangular Theatre Gable (x=42..85, y=27..45)
    for gy in range(28, 45):
        half = int(round((gy - 28) * 1.25)) + 2
        gx0, gx1 = 63 - half, 64 + half
        # Pure-white shikkui & carved hinoki bargeboard inside gable
        cv.hline(gx0 + 3, gx1 - 3, gy, cv.c("wood", 2 if gy % 2 == 0 else 3))
        # Sweeping ibushi verge rafters
        cv.hline(gx0, gx0 + 2, gy, cv.c("ibushi", 5))
        cv.hline(gx1 - 2, gx1, gy, cv.c("ibushi", 3))
        cv.p(gx0 - 1, gy, cv.c("ibushi", 0))
        cv.p(gx1 + 1, gy, cv.c("ibushi", 0))
    # Golden-amber gegyo (懸魚) pendant ornament at gable apex (x=62..65, y=29..34)
    cv.disc(63.5, 32.0, 2.2, 2.2, cv.c("orange", 5))
    cv.p(63, 32, cv.c("white", 6))
    # Carved circular folding-fan lattice crest in gable tympanum
    for fx in range(56, 72):
        fy = 41 - int(abs(fx - 63.5) * 0.45)
        cv.vline(fx, fy, 42, cv.c("white", 5 if fx % 2 == 0 else 3))
    cv.hline(41, 86, 44, cv.c("ibushi", 0))

    # 2. Crown Yagura Drum Tower atop roof ridge
    _draw_kabuki_yagura_turret(cv)

    # 3. 2F Gallery, Crimson/Indigo/White Bunting & Chochin Lantern Row
    _draw_kabuki_gallery_and_lanterns(cv)

    # 4. 1F Hisashi Eaves, signSlot Pictogram Plaque & Theatre Ground Story
    _draw_kabuki_ground_story(cv)
    return cv


# ==============================================================================
# SPRITE 2: se-f18-bld-tanegashima-gun-arsenal.png (6x6 tiles = 96x96 px)
# ==============================================================================

ARQUEBUS_FLAME_PLAQUE_ROWS: tuple[str, ...] = (
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "bssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssb",
    "bswwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwsb",
    "bswkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkwkkkkkkkkkkkkkkkkkkkkkkwsb",
    "bswkkkWSkkkkkkkkkkkkkkkkkkkkSWkkkkkkkkwkkkkkkkkkrrkkkkkkkkkkkwsb",
    "bswkkkkWSSkkkkkkkkkkkkkkkkSSWkkkkkkkkkwkkkkkkrkkrorkkrkkkkkkkwsb",
    "bswkkkkkkWSSkkkkkkkkkkkkSSWkkkkkkkkkkkwkkkkkrrokoWokorrkkkkkkwsb",
    "bswkkkkkkkkWSSkkkkkkkkSSWkkkkkkkkkkkkkwkkkkkroWWoWWooorkkkkkkwsb",
    "bswkkkkkkkkkkWSSooooSSWkkkkkkkkkkkkkkkwkkkkkrodSSSSdorkkkkkkkwsb",
    "bswkkkkkkkkkkkkoWSSWookkkkkkkkkkkkkkkkwkkkkkodSWdddddokkkkkkkwsb",
    "bswkkkkkkkkkkSSWkkkkWSSkkkkkkkkkkkkkkkwkkkkkkdSddddddkkkkkkkkwsb",
    "bswkkkkkkkccCCkkkkkkkkCCcckkkkkkkkkkkkwkkkkkkddddddddkkkkkkkkwsb",
    "bswkkkkccccckkkkkkkkkkkkccccckkkkkkkkkwkkkkkkkddddddkkkkkkkkkwsb",
    "bswwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwsb",
    "bssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssb",
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
)


def _draw_kura_fireproof_roof(cv: PixelCanvas) -> None:
    """Heavy fireproof Dozo-Kura ibushi kawara roof with stepped white Udatsu fire-parapets."""
    # Main 3/4 Dark Ibushi-gin Kawara Slope (y=8..32, x=7..88)
    paint_ibushi_slope(
        cv,
        y_top=8,
        y_bot=32,
        x_left_top=12,
        x_right_top=83,
        flare_px=5,
        pitch_x=4,
        course_h=5,
    )

    # Massive Fireproof Kawara Ridge (箱棟 hakomune, x=11..84, y=3..8)
    cv.rect(12, 4, 83, 8, cv.c("ibushi", 1))
    cv.hline(12, 83, 3, cv.c("ibushi", 0))
    cv.hline(13, 82, 4, cv.c("ibushi", 6))
    cv.hline(13, 82, 5, cv.c("white", 5))
    cv.hline(13, 82, 6, cv.c("kawara", 3))
    cv.hline(13, 82, 7, cv.c("white", 4))
    # Iron Onigawara ridge terminals & central gun-clan ring crest
    for ox in (10, 83):
        cv.rect(ox, 2, ox + 2, 8, cv.c("kuro", 1))
        cv.vline(ox + 1, 2, 6, cv.c("ibushi", 5))
        cv.p(ox + 1, 1, cv.c("white", 6))
    cv.disc(47.5, 4.5, 2.5, 2.2, cv.c("ibushi", 2))
    cv.disc(47.5, 4.5, 1.5, 1.5, cv.c("white", 6))
    cv.p(47, 4, cv.c("kuro", 0))

    # Stepped Pure-White Shikkui Udatsu Fire-Walls (卯建, left x=4..11, right x=84..91)
    steps = ((0, 8, 15), (1, 15, 23), (2, 23, 33))
    for step_idx, sy0, sy1 in steps:
        lx0, lx1 = 7 - step_idx, 11 - step_idx
        rx0, rx1 = 84 + step_idx, 88 + step_idx
        paint_shikkui_wall(cv, lx0, sy0, lx1, sy1, seed=71 + step_idx)
        paint_shikkui_wall(cv, rx0, sy0, rx1, sy1, seed=81 + step_idx)
        cv.vline(lx0 - 1, sy0, sy1, cv.c("ibushi", 0))
        cv.vline(rx1 + 1, sy0, sy1, cv.c("ibushi", 0))
        # Dark ibushi coping cap on each stepped parapet
        cv.rect(lx0 - 1, sy0 - 2, lx1 + 1, sy0, cv.c("ibushi", 2))
        cv.hline(lx0, lx1, sy0 - 2, cv.c("ibushi", 5))
        cv.rect(rx0 - 1, sy0 - 2, rx1 + 1, sy0, cv.c("ibushi", 2))
        cv.hline(rx0, rx1, sy0 - 2, cv.c("ibushi", 4))

    # Thick Fireproof White Shikkui Hachimaki Eaves Cornice (鉢巻, y=33..35, ZERO yellow!)
    cv.rect(8, 33, 87, 35, cv.c("white", 6))
    cv.hline(8, 87, 33, cv.c("coolwhite", 2))
    cv.hline(8, 87, 35, cv.c("coolwhite", 1))


def _draw_kura_upper_iron_windows(cv: PixelCanvas) -> None:
    """2F thick pure-white shikkui kura wall & recessed iron-shuttered fireproof windows."""
    paint_shikkui_wall(cv, 9, 36, 86, 47, seed=91)
    cv.vline(8, 36, 47, cv.c("coolwhite", 0))
    cv.vline(87, 36, 47, cv.c("coolwhite", 0))
    # Subtle pure-white plaster block joints
    for py in (40, 44):
        for px in range(11, 85, 6):
            cv.hline(px, px + 2, py, cv.c("coolwhite", 4))

    # Twin Recessed Iron-Shuttered Kura Windows (left x=15..34, right x=61..80, y=37..46)
    for wx0, wx1 in ((15, 34), (61, 80)):
        # Stepped fireproof plaster rebate
        cv.frame(wx0, 37, wx1, 46, cv.c("coolwhite", 1))
        cv.frame(wx0 + 1, 38, wx1 - 1, 45, cv.c("white", 4))
        # Interior dark chamber + vertical steel security bars
        cv.rect(wx0 + 5, 39, wx1 - 5, 44, cv.c("kuro", 0))
        for bx in range(wx0 + 6, wx1 - 5, 2):
            cv.vline(bx, 39, 44, cv.c("steel", 4))
        # Open Heavy Riveted Black-Iron Shutters flanking each window
        for sx0, sx1 in ((wx0 + 1, wx0 + 4), (wx1 - 4, wx1 - 1)):
            cv.rect(sx0, 38, sx1, 45, cv.c("kuro", 1))
            cv.frame(sx0, 38, sx1, 45, cv.c("steel", 2))
            cv.p(sx0 + 1, 40, cv.c("steel", 5))
            cv.p(sx0 + 1, 43, cv.c("steel", 5))
            cv.p(sx1 - 1, 41, cv.c("orange", 4))

    # Central Iron Smoke-Louver & Clan Seal (x=42..53, y=37..46)
    cv.rect(42, 37, 53, 46, cv.c("kuro", 1))
    cv.frame(42, 37, 53, 46, cv.c("steel", 3))
    for ly in (39, 41, 43):
        cv.hline(44, 51, ly, cv.c("steel", 4))
        cv.hline(44, 51, ly + 1, cv.c("kuro", 0))


def _draw_kura_ground_arsenal(cv: PixelCanvas) -> None:
    """Mid pent eaves, signSlot plaque, matchlock arquebus rack, iron doors & kegs."""
    # Flanking Ibushi Hisashi pent eaves (x=5..15 and x=80..90, y=48..61)
    paint_ibushi_slope(cv, y_top=48, y_bot=61, x_left_top=7, x_right_top=15, flare_px=2, pitch_x=4, course_h=4)
    paint_ibushi_slope(cv, y_top=48, y_bot=61, x_left_top=80, x_right_top=88, flare_px=2, pitch_x=4, course_h=4)

    # Central `signSlot` (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63):
    # Crossed Matchlock Arquebuses & Blazing Cast-Iron Flame-Ball Plaque — ZERO text!
    plaque_map: dict[str, Color | None] = {
        "b": cv.c("kuro", 0),
        "s": cv.c("steel", 3),
        "w": cv.c("wood", 3),
        "k": cv.c("kuro", 0),
        "S": cv.c("steel", 6),
        "d": cv.c("kuro", 2),
        "c": cv.c("cha", 4),
        "C": cv.c("cha", 6),
        "o": cv.c("orange", 4),
        "r": cv.c("aka", 4),
        "W": cv.c("white", 6),
    }
    cv.stamp(16, 48, ARQUEBUS_FLAME_PLAQUE_ROWS, plaque_map)
    # Steel corner rivets & crisp barrel muzzle glints
    for rx, ry in ((18, 50), (77, 50), (18, 61), (77, 61), (53, 50), (53, 61)):
        cv.p(rx, ry, cv.c("white", 6))

    # 1F Thick Pure-White Shikkui Wall (y=64..77) + Namako-kabe Skirt (y=78..88)
    paint_shikkui_wall(cv, 8, 64, 31, 77, seed=101)
    paint_shikkui_wall(cv, 64, 64, 87, 77, seed=103)
    paint_namako_skirt(cv, 8, 78, 31, 87)
    paint_namako_skirt(cv, 64, 78, 87, 87)
    cv.vline(7, 62, 87, cv.c("ibushi", 0))
    cv.vline(88, 62, 87, cv.c("ibushi", 0))

    # Left Bay Under Eaves (x=9..30, y=64..88): Covered Matchlock Arquebus Rack (5 Teppo!)
    cv.hline(9, 30, 64, cv.c("wood", 1))
    cv.hline(9, 30, 65, cv.c("wood", 4))
    # Backboard & notched gun-rack rails
    cv.rect(10, 69, 29, 87, cv.c("darkwood", 1))
    cv.frame(10, 69, 29, 87, cv.c("wood", 3))
    cv.hline(10, 29, 73, cv.c("cedar", 4))
    cv.hline(10, 29, 83, cv.c("cedar", 4))
    # 5 Upright Tanegashima Matchlock Arquebuses (barrels, brass locks, flared wooden butts)
    for gx in (12, 16, 20, 24, 27):
        # Octagonal polished steel barrel
        cv.vline(gx, 66, 80, cv.c("steel", 5))
        cv.vline(gx + 1, 67, 80, cv.c("steel", 2))
        cv.p(gx, 66, cv.c("white", 6))
        # Brass barrel band & matchlock serpentine lockplate
        cv.p(gx, 72, cv.c("orange", 4))
        cv.p(gx + 1, 79, cv.c("orange", 5))
        # Flared lacquered Tanegashima cheek-stock butt
        cv.vline(gx, 81, 86, cv.c("cha", 5))
        cv.vline(gx + 1, 81, 86, cv.c("cha", 3))
        cv.p(gx - 1, 85, cv.c("cha", 4))

    # Right Bay Under Eaves (x=65..86, y=64..88): Gunpowder Kegs & Stacked Iron Cannonballs
    cv.hline(65, 86, 64, cv.c("wood", 1))
    cv.hline(65, 86, 65, cv.c("wood", 4))
    # Two coopered Ensho gunpowder barrels with iron hoops & flame-dot seal (zero text!)
    for kx0, ky0, kx1, ky1 in ((66, 76, 73, 87), (71, 69, 78, 78)):
        cv.rect(kx0, ky0, kx1, ky1, cv.c("wood", 3))
        cv.vline(kx0, ky0, ky1, cv.c("wood", 0))
        cv.vline(kx1, ky0, ky1, cv.c("wood", 0))
        cv.hline(kx0, kx1, ky0, cv.c("cedar", 4))
        cv.hline(kx0 + 1, kx1 - 1, ky0 + 2, cv.c("steel", 4))
        cv.hline(kx0 + 1, kx1 - 1, ky1 - 2, cv.c("steel", 3))
        mcx, mcy = (kx0 + kx1) // 2, (ky0 + ky1) // 2
        cv.disc(mcx, mcy, 1.5, 1.5, cv.c("aka", 4))
        cv.p(mcx, mcy, cv.c("orange", 5))

    # Wooden shot crate + stacked pyramid of cast-iron cannonballs (x=76..86, y=79..87)
    cv.rect(76, 83, 86, 87, cv.c("wood", 2))
    cv.frame(76, 83, 86, 87, cv.c("wood", 4))
    for cx, cy in ((78, 82), (81, 82), (84, 82), (79, 80), (82, 80), (81, 78)):
        cv.disc(cx, cy, 1.4, 1.4, cv.c("kuro", 1))
        cv.p(cx - 1, cy - 1, cv.c("steel", 5))

    # Central Heavy Double Iron-Clad Kura Vault Entrance (dx=2..3 -> x=32..63, y=64..92)
    # Thick cut-granite & pure-white plaster fireproof portal surround
    cv.rect(32, 64, 63, 88, cv.c("stone", 3))
    cv.frame(32, 64, 63, 88, cv.c("stone", 1))
    cv.frame(34, 66, 61, 88, cv.c("white", 5))
    # Double riveted black-iron vault doors (x=36..59, y=68..88)
    cv.rect(36, 68, 59, 88, cv.c("kuro", 1))
    cv.vline(47, 68, 88, cv.c("kuro", 0))
    cv.vline(48, 68, 88, cv.c("steel", 2))
    cv.frame(36, 68, 59, 88, cv.c("steel", 3))
    for ry in (70, 74, 78, 82, 86):
        cv.hline(37, 46, ry, cv.c("kuro", 2))
        cv.hline(49, 58, ry, cv.c("kuro", 2))
        for rx in (38, 41, 44, 51, 54, 57):
            cv.p(rx, ry - 1, cv.c("steel", 5))
    # Heavy brass/iron ring knockers & central sliding lock bar
    cv.rect(44, 77, 51, 79, cv.c("steel", 4))
    cv.disc(43, 80, 1.5, 1.5, cv.c("orange", 4))
    cv.disc(52, 80, 1.5, 1.5, cv.c("orange", 4))

    # Solid Ishigaki Granite Foundation & Central Vault Steps (y=88..93)
    paint_ishigaki_plinth(cv, 6, 88, 31, 93, seed=111)
    paint_ishigaki_plinth(cv, 64, 88, 89, 93, seed=113)
    for step_i, sy in enumerate((88, 90, 92)):
        cv.hline(31 - step_i, 64 + step_i, sy, cv.c("stone", 6 if step_i == 0 else 5))
        cv.hline(31 - step_i, 64 + step_i, sy + 1, cv.c("stone", 3 if step_i < 2 else 1))
        cv.p(31 - step_i, sy, cv.c("stone", 0))
        cv.p(64 + step_i, sy, cv.c("stone", 0))

    # Crisp bottom-right contact shadow (y=94..95)
    cv.hline(8, 89, 94, cv.c("kuro", 0))
    cv.hline(12, 87, 95, cv.c("kuro", 1))


def _draw_kura_taruki_and_hinawa_details(cv: PixelCanvas) -> None:
    """Add authentic kura rafter tails (垂木), iron wall ties (折釘) & coiled matchlock fuses."""
    # Exposed dark-iron clad rafter tails along the fireproof hachimaki cornice (y=35..36)
    for tx in range(11, 85, 4):
        cv.p(tx, 35, cv.c("kuro", 2))
        cv.p(tx + 1, 35, cv.c("steel", 3))
        cv.p(tx, 36, cv.c("coolwhite", 2))

    # Traditional Kura Orekugi (折釘) iron L-hooks anchored into pure-white shikkui walls
    hook_coords = (
        (11, 38),
        (11, 44),
        (38, 39),
        (57, 39),
        (84, 38),
        (84, 44),
    )
    for hx, hy in hook_coords:
        cv.p(hx, hy, cv.c("kuro", 1))
        cv.p(hx, hy - 1, cv.c("steel", 4))
        cv.p(hx + 1, hy, cv.c("coolwhite", 2))

    # Vertical iron rainwater kusari-doi chains / downpipes at outer corners (x=8, x=87)
    for y in range(62, 88, 2):
        cv.p(8, y, cv.c("steel", 3))
        cv.p(8, y + 1, cv.c("kuro", 1))
        cv.p(87, y, cv.c("steel", 2))
        cv.p(87, y + 1, cv.c("kuro", 1))

    # Coiled braided Hinawa (火縄 slow-match fuse cords) & powder horns hung on gun rack
    for fx in (14, 22):
        cv.p(fx, 70, cv.c("orange", 4))
        cv.p(fx + 1, 71, cv.c("aka", 5))
        cv.p(fx, 71, cv.c("cha", 5))
    # Lacquered powder flask (口薬入れ) hanging at right end of gun rack
    cv.vline(29, 75, 78, cv.c("red", 3))
    cv.p(29, 74, cv.c("orange", 5))


def build_tanegashima_gun_arsenal(pal: PaletteBank) -> PixelCanvas:
    """Build `se-f18-bld-tanegashima-gun-arsenal.png` (96x96 px = 6x6 tiles)."""
    cv = PixelCanvas(96, 96, pal)
    _draw_kura_fireproof_roof(cv)
    _draw_kura_upper_iron_windows(cv)
    _draw_kura_ground_arsenal(cv)
    _draw_kura_taruki_and_hinawa_details(cv)
    return cv


# ==============================================================================
# SPRITE 3: se-f18-bld-shinobi-karakuri-yashiki.png (6x6 tiles = 96x96 px)
# ==============================================================================

SHURIKEN_CRESCENT_PLAQUE_ROWS: tuple[str, ...] = (
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
    "bddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddb",
    "bdssssssssssssssssssssssssssssssdsssssssssssssssssssssssssssssdb",
    "bdskkkkkkkkkkkkkkkkkkkkkkkkkkkksdskkkkkkkkkkkkkkkkkkkkkkkkkkksdb",
    "bdskkkkkkkkkkkWWkkkkkkkkkkkkkkksdskkkkkkkkkkkkWWWWWWkkkkkkkkksdb",
    "bdskkkkkkkkkkkWSWkkkkkkkkkkkkkksdskkkkkkkkkkWWWWcccWWkkkkkkkksdb",
    "bdskkkkkkkkkkWSSSWkkkkkkkkkkkkksdskkkkkkkkkWWWcckkkkkkkkkkkkksdb",
    "bdskkkkkWWWWWWSSSSWWWWWWkkkkkkksdskkkkkkkkWWWckkkNNNNNNkkkkkksdb",
    "bdskkkkkkSSSSSkkSSSSSWkkkkkkkkksdskkkkkkkkWWWckNNNNtttNNNkkkksdb",
    "bdskkkkkkkkSSSkkSSSSkkkkkkkkkkksdskkkkkkkNNNNNNNNttttkkkkkkkksdb",
    "bdskkkkkkkkkkSSSSWkkkkkkkkkkkkksdskkkkkkkkkkWWWcckkkkkkkkkkkksdb",
    "bdskkkkkkkkkkWSWkkkkkkkkkkkkkkksdskkkkkkkkkkkWWWWcccWWkkkkkkksdb",
    "bdskkkkkkkkkkkWWkkkkkkkkkkkkkkksdskkkkkkkkkkkkkWWWWWWkkkkkkkksdb",
    "bdssssssssssssssssssssssssssssssdsssssssssssssssssssssssssssssdb",
    "bddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddb",
    "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
)


def paint_yakisugi_wall(
    cv: PixelCanvas, x0: int, y0: int, x1: int, y1: int, seed: int = 131
) -> None:
    """Dark smoked-cedar Yakisugi (焼杉) vertical planks with batten strips."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            plank = (x - x0) % 4
            n = _hnoise(x, y // 3, seed)
            if y == y0:
                col = cv.c("darkwood", 0)
            elif plank == 0:
                col = cv.c("darkwood", 1)
            elif plank == 1:
                col = cv.c("darkwood", 4 if n > 95 else 3)
            elif plank == 2:
                col = cv.c("darkwood", 3 if n > 140 else 2)
            else:
                col = cv.c("wood", 1)
            cv.p(x, y, col)


def _draw_bamboo_cluster(cv: PixelCanvas, cx: int, cy: int, bright: bool = False) -> None:
    """Multi-lobed clustered bamboo leaf tuft (3-5px lance sprays, zero lollipop circles)."""
    c_dk = cv.c("foliage", 1)
    c_md = cv.c("green", 2 if not bright else 3)
    c_hi = cv.c("green", 4 if bright else 3)
    c_tip = cv.c("midori", 6 if bright else 5)
    # 5 angled bamboo leaf blades radiating from stem node
    blades = (
        ((-4, 1), (-2, 0), c_md),
        ((-3, -2), (-1, -1), c_hi),
        ((0, -3), (0, -1), c_tip),
        ((3, -2), (1, -1), c_hi),
        ((4, 1), (2, 0), c_md),
    )
    cv.disc(cx, cy, 2.2, 1.6, c_dk)
    for (tx, ty), (mx, my), col in blades:
        cv.line(cx, cy, cx + tx, cy + ty, col)
        cv.p(cx + mx, cy + my, c_tip if col == c_hi else col)


def _draw_shinobi_roof_and_lookout(cv: PixelCanvas) -> None:
    """Steep Irimoya dark kawara roof with concealed attic lookout slit & secret hatch."""
    # Steep nocturnal Kawara / Ibushi roof mass (y=6..38, x=4..91)
    paint_ibushi_slope(
        cv,
        y_top=7,
        y_bot=38,
        x_left_top=13,
        x_right_top=82,
        flare_px=8,
        pitch_x=4,
        course_h=5,
        dark_bias=1,
    )

    # Low-profile Stealth Ridge Beam & Sharp Blade-Horn Finials (y=2..7, x=11..84)
    cv.rect(13, 4, 82, 7, cv.c("kuro", 1))
    cv.hline(13, 82, 3, cv.c("kuro", 0))
    cv.hline(14, 81, 4, cv.c("ibushi", 4))
    cv.hline(14, 81, 5, cv.c("kawara", 2))
    # Upturned shadow-blade corner finials
    for ox, dir_x in ((11, -1), (84, 1)):
        cv.rect(ox - (1 if dir_x < 0 else 0), 2, ox + (0 if dir_x < 0 else 1), 6, cv.c("kuro", 1))
        cv.line(ox, 4, ox + dir_x * 2, 1, cv.c("ibushi", 5))
        cv.p(ox + dir_x * 2, 1, cv.c("white", 5))

    # Subtle Rooftop Karakuri Escape Trapdoor Hatch on upper-left slope (x=17..26, y=14..21)
    cv.frame(17, 14, 26, 21, cv.c("kuro", 0))
    cv.hline(18, 25, 15, cv.c("ibushi", 4))
    cv.p(18, 16, cv.c("steel", 4))
    cv.p(18, 19, cv.c("steel", 4))
    cv.p(25, 17, cv.c("kuro", 2))

    # Concealed Attic Lookout Slit Dormer (忍び物見窓, x=28..67, y=21..35)
    # Lifted stealth kawara brow canopy over the lookout slit
    paint_ibushi_slope(
        cv,
        y_top=21,
        y_bot=26,
        x_left_top=31,
        x_right_top=64,
        flare_px=3,
        pitch_x=3,
        course_h=3,
        dark_bias=0,
    )
    cv.hline(30, 65, 20, cv.c("kuro", 0))
    cv.hline(31, 64, 21, cv.c("ibushi", 5))
    # Deep recessed shadow slit (x=31..64, y=27..33) with dark iron/bamboo louvers
    cv.rect(30, 27, 65, 34, cv.c("darkwood", 1))
    cv.rect(32, 28, 63, 32, cv.c("kuro", 0))
    cv.hline(30, 65, 34, cv.c("ibushi", 3))
    for lx in range(34, 62, 3):
        cv.vline(lx, 28, 32, cv.c("darkwood", 3))
    # Subtle cool moonlight spy-slit glint inside the dark lookout loft
    cv.hline(44, 45, 30, cv.c("glass", 5))
    cv.hline(50, 51, 30, cv.c("glass", 5))
    cv.p(44, 30, cv.c("white", 6))
    cv.p(50, 30, cv.c("white", 6))


def _draw_shinobi_upper_and_sign(cv: PixelCanvas) -> None:
    """Upper yakisugi smoked-cedar facade, pure-white transom band & signSlot plaque."""
    # Crisp narrow pure-white shikkui frieze band under eaves + smoked cedar wall (y=39..47)
    paint_shikkui_wall(cv, 10, 39, 85, 41, seed=141)
    paint_yakisugi_wall(cv, 10, 42, 85, 47, seed=143)
    cv.vline(9, 39, 47, cv.c("darkwood", 0))
    cv.vline(86, 39, 47, cv.c("darkwood", 0))
    for px in (10, 31, 64, 85):
        cv.vline(px, 39, 47, cv.c("darkwood", 4 if px < 50 else 2))

    # High-mounted narrow Muso-mado defensive spy slits (left x=14..27, right x=68..81)
    for wx0, wx1 in ((14, 27), (68, 81)):
        cv.rect(wx0, 42, wx1, 46, cv.c("kuro", 0))
        cv.frame(wx0, 42, wx1, 46, cv.c("darkwood", 4))
        for bx in range(wx0 + 2, wx1, 2):
            cv.vline(bx, 43, 45, cv.c("steel", 3))

    # Central Karakuri Revolving Panel seam above entrance (x=35..60, y=42..47)
    cv.frame(35, 42, 60, 47, cv.c("darkwood", 4))
    cv.vline(47, 42, 47, cv.c("kuro", 0))
    cv.p(47, 44, cv.c("steel", 4))

    # Flanking Hisashi eaves (x=5..15 and x=80..90, y=48..60)
    paint_ibushi_slope(
        cv, y_top=48, y_bot=60, x_left_top=7, x_right_top=15, flare_px=2, pitch_x=4, course_h=4, dark_bias=1
    )
    paint_ibushi_slope(
        cv, y_top=48, y_bot=60, x_left_top=80, x_right_top=88, flare_px=2, pitch_x=4, course_h=4, dark_bias=1
    )

    # Central `signSlot` (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63):
    # Four-Point Steel Shuriken & Silver Crescent-Shadow Plaque — ZERO text!
    plaque_map: dict[str, Color | None] = {
        "b": cv.c("kuro", 0),
        "d": cv.c("darkwood", 3),
        "s": cv.c("steel", 3),
        "k": cv.c("ink", 0),
        "S": cv.c("steel", 5),
        "W": cv.c("white", 6),
        "c": cv.c("coolwhite", 3),
        "N": cv.c("navy", 3),
        "t": cv.c("tile", 4),
    }
    cv.stamp(16, 48, SHURIKEN_CRESCENT_PLAQUE_ROWS, plaque_map)
    # Central steel ring of the 4-point shuriken & corner studs
    cv.frame(29, 55, 32, 58, cv.c("white", 6))
    for rx, ry in ((18, 50), (77, 50), (18, 61), (77, 61), (48, 50), (48, 61)):
        cv.p(rx, ry, cv.c("steel", 6))


def _draw_shinobi_ground_and_bamboo(cv: PixelCanvas) -> None:
    """1F smoked cedar walls, revolving donden-gaeshi trick door & bamboo grove screens."""
    # 1F Smoked Cedar Manor Facade (x=9..86, y=61..87)
    paint_yakisugi_wall(cv, 9, 61, 31, 87, seed=151)
    paint_yakisugi_wall(cv, 64, 61, 86, 87, seed=153)
    cv.vline(8, 61, 87, cv.c("kuro", 0))
    cv.vline(87, 61, 87, cv.c("kuro", 0))

    # Kuroho-gaki dark woven bamboo stealth wainscot fence on flanks (y=75..87)
    for fx0, fx1 in ((9, 30), (65, 86)):
        cv.hline(fx0, fx1, 75, cv.c("wood", 4))
        cv.hline(fx0, fx1, 81, cv.c("wood", 3))
        for x in range(fx0, fx1 + 1):
            if x % 2 == 0:
                cv.vline(x, 76, 87, cv.c("darkwood", 2))
            else:
                cv.vline(x, 76, 87, cv.c("kuro", 1))

    # Central Manor Genkan & Revolving Donden-Gaeshi Trick Door (dx=2..3 -> x=32..63, y=64..92)
    cv.rect(32, 64, 63, 87, cv.c("kuro", 0))
    cv.vline(32, 64, 87, cv.c("darkwood", 4))
    cv.vline(33, 64, 87, cv.c("darkwood", 2))
    cv.vline(62, 64, 87, cv.c("darkwood", 2))
    cv.vline(63, 64, 87, cv.c("darkwood", 4))

    # Short Midnight-Indigo Noren Valance (x=34..61, y=64..71) with 4-Diamond Iga Crest (zero text!)
    cv.hline(34, 61, 64, cv.c("cedar", 3))
    for nx0, nx1 in ((35, 42), (44, 51), (53, 60)):
        cv.rect(nx0, 65, nx1, 71, cv.c("navy", 1))
        cv.vline(nx0, 65, 71, cv.c("navy", 3))
        cv.hline(nx0, nx1, 71, cv.c("kuro", 0))
    # Crisp 4-diamond Takeda-bishi / Iga geometric kamon on center panel
    for dx, dy in ((47, 67), (48, 67), (46, 68), (49, 68), (47, 69), (48, 69)):
        cv.p(dx, dy, cv.c("white", 6))

    # Left Sliding Koshi-do Lattice Door (x=35..46, y=72..86)
    cv.rect(35, 72, 46, 86, cv.c("darkwood", 2))
    cv.frame(35, 72, 46, 86, cv.c("cedar", 3))
    for gx in range(37, 45, 2):
        cv.vline(gx, 73, 85, cv.c("coolwhite", 2))
    for gy in (76, 80, 84):
        cv.hline(36, 45, gy, cv.c("darkwood", 3))

    # Right Donden-Gaeshi Revolving Trick Door Panel (pivoted ajar on center axle! x=48..60, y=72..86)
    # Angled foreshortened trick leaf + top/bottom iron pivot pins + hidden passage glint
    cv.vline(53, 72, 86, cv.c("steel", 4))
    cv.p(53, 72, cv.c("white", 6))
    cv.p(53, 86, cv.c("steel", 5))
    cv.rect(50, 73, 56, 85, cv.c("darkwood", 3))
    cv.frame(50, 73, 56, 85, cv.c("cedar", 4))
    cv.vline(51, 74, 84, cv.c("darkwood", 5))
    # Secret shadow gap on right (x=57..61) showing hidden interior steel kunai/chain glint
    cv.vline(59, 76, 81, cv.c("steel", 3))
    cv.p(59, 78, cv.c("white", 5))

    # Ishigaki Castle-Stone Foundation, Crawl-Tunnel Grate & Central Steps (y=87..93)
    paint_ishigaki_plinth(cv, 6, 87, 31, 93, seed=161)
    paint_ishigaki_plinth(cv, 64, 87, 89, 93, seed=163)
    # Concealed Shinobi Escape Crawl-Tunnel Iron Grate in right stone plinth (x=72..81, y=89..92)
    cv.rect(72, 89, 81, 92, cv.c("kuro", 0))
    cv.frame(72, 89, 81, 92, cv.c("stone", 1))
    for tx in range(74, 81, 2):
        cv.vline(tx, 90, 91, cv.c("steel", 3))

    for step_i, sy in enumerate((87, 89, 91)):
        cv.hline(31 - step_i, 64 + step_i, sy, cv.c("stone", 5 if step_i == 0 else 4))
        cv.hline(31 - step_i, 64 + step_i, sy + 1, cv.c("stone", 2 if step_i < 2 else 1))
    cv.hline(29, 66, 93, cv.c("stone", 1))

    # Living Green Moso Bamboo Grove Screens (青竹目隠し) cleanly outside signSlot (x=16..79, y=48..63)
    bamboo_stalks = (
        (7, 54, 88, True),
        (11, 50, 88, False),
        (17, 66, 87, True),
        (23, 68, 87, False),
        (71, 68, 87, False),
        (77, 66, 87, True),
        (83, 51, 88, False),
        (87, 55, 88, True),
    )
    for bx, by0, by1, is_front in bamboo_stalks:
        c_stalk = cv.c("green", 3 if is_front else 2)
        c_shade = cv.c("foliage", 2 if is_front else 1)
        c_node = cv.c("midori", 6 if is_front else 5)
        cv.vline(bx, by0, by1, c_stalk)
        cv.vline(bx + 1, by0, by1, c_shade)
        for ny in range(by0 + 4, by1, 6):
            cv.hline(bx, bx + 1, ny, c_node)
    # Multi-lobed bamboo foliage sprays screening flanks without encroaching on signSlot
    leaf_nodes = (
        (7, 54, True),
        (10, 50, False),
        (10, 61, True),
        (18, 67, True),
        (24, 69, False),
        (71, 69, False),
        (77, 67, True),
        (85, 61, True),
        (85, 51, False),
        (88, 56, True),
    )
    for lx, ly, bright in leaf_nodes:
        _draw_bamboo_cluster(cv, lx, ly, bright=bright)

    # Bottom contact shadow (y=94..95)
    cv.hline(8, 89, 94, cv.c("kuro", 0))
    cv.hline(12, 87, 95, cv.c("kuro", 1))


def build_shinobi_karakuri_yashiki(pal: PaletteBank) -> PixelCanvas:
    """Build `se-f18-bld-shinobi-karakuri-yashiki.png` (96x96 px = 6x6 tiles)."""
    cv = PixelCanvas(96, 96, pal)
    _draw_shinobi_roof_and_lookout(cv)
    _draw_shinobi_upper_and_sign(cv)
    _draw_shinobi_ground_and_bamboo(cv)
    return cv


SPRITE_BUILDERS = (
    ("se-f18-bld-kabuki-shibai-theater.png", (128, 112), build_kabuki_shibai_theater),
    ("se-f18-bld-tanegashima-gun-arsenal.png", (96, 96), build_tanegashima_gun_arsenal),
    ("se-f18-bld-shinobi-karakuri-yashiki.png", (96, 96), build_shinobi_karakuri_yashiki),
)


def verify_canvas_image(
    img: Image.Image, expected_size: tuple[int, int], pal: PaletteBank
) -> dict[str, int]:
    if img.size != expected_size:
        raise ValueError(f"Size mismatch: got {img.size}, expected {expected_size}")
    px = img.load()
    w, h = img.size
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    colors: set[tuple[int, int, int]] = set()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                colors.add((r, g, b))
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
    return {
        "w": w,
        "h": h,
        "opaque": opaque,
        "unique_colors": len(colors),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate F68 Sengoku-Edo Hero Buildings B (3 sprites)"
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE,
        help="Locked sengoku-edo.json palette path",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Destination pieces directory for verified 1x PNGs",
    )
    parser.add_argument(
        "--preview-dir",
        type=Path,
        default=None,
        help="Optional directory for 4x NEAREST visual QA previews",
    )
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    ogv2_allowed = load_palette(args.palette)

    summary = []
    with tempfile.TemporaryDirectory(prefix="ogv2_f68_sengoku_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[tuple[Path, tuple[int, int]]] = []

        for fname, expected_sz, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            stats = verify_canvas_image(canvas.img, expected_sz, pal)
            if stats["pv"] != 0 or stats["av"] != 0 or stats["pure_black"] != 0:
                raise RuntimeError(f"In-memory validation failed for {fname}: {stats}")

            staged_path = stage_dir / fname
            canvas.save(staged_path)

            rep = verify_sprite(staged_path, ogv2_allowed, forbid_pure_black=True)
            if not rep.ok:
                raise RuntimeError(f"objectgen_v2 verify_sprite failed for {fname}: {rep.errors}")

            staged_files.append((staged_path, expected_sz))
            summary.append({"file": fname, "sha256": rep.pixel_sha256, **stats})

        args.out_dir.mkdir(parents=True, exist_ok=True)
        if args.preview_dir is not None:
            args.preview_dir.mkdir(parents=True, exist_ok=True)

        for staged_path, expected_sz in staged_files:
            shutil.copy2(staged_path, args.out_dir / staged_path.name)
            if args.preview_dir is not None:
                im = Image.open(staged_path).convert("RGBA")
                up = im.resize(
                    (expected_sz[0] * 4, expected_sz[1] * 4),
                    Image.Resampling.NEAREST,
                )
                up.save(args.preview_dir / staged_path.name, format="PNG")

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
