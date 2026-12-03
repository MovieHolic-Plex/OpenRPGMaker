#!/usr/bin/env python3
"""F55 — Authentic object-gen-v2 Gold Standard Murim-Wuxia Silk, Bath & Vault Furniture D.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `murim-wuxia`
(Part 2 Final — completing +63 for `murim-wuxia`!):
  1. mu-f18-in-silk-embroidery-frame.png  (4x3 = 64x48px, type: "furniture")
     Jiangnan Rosewood Trestle Silk-Embroidery Hoop Frame (`자수틀`) stretched
     with crimson/celadon phoenix silk, thread bobbins & carved drum stool.
  2. mu-f18-in-medicinal-herb-bath-tub.png (3x3 = 48x48px, type: "furniture")
     Brass-Hooped Cedar Martial Qi-Recovery Medicinal Bath Tub (`약목욕통`)
     steaming with emerald herbal water, floating rose petals & towel rack.
  3. mu-f18-in-eighteen-arms-polearm-rack.png (4x3 = 64x48px, type: "furniture")
     Heavy Sect Armory Rosewood Weapon Stand (`십팔반병기가`) holding crescent
     guandao, dragon-spear, twin hook-swords, iron mace & trident.
  4. mu-f18-in-porcelain-washstand-mirror.png (3x3 = 48x48px, type: "furniture")
     Carved Rosewood Courtesan/Noble Vanity Stand with polished bronze lotus
     mirror, blue-and-white porcelain washbasin & cinnabar rouge box.
  5. mu-f18-in-ironwood-secret-coffer.png (3x2 = 48x32px, type: "furniture")
     Brass-Dragon Banded Rosewood Sect Treasury Chest overflowing with silver
     sycee boat-ingots, jade tokens & silk manual scroll.
  6. mu-f18-in-crossed-swords-plaque-hang.png (4x2 = 64x32px, type: "furniture", hang: true)
     Wall-Mounted Carved Rosewood & Gold-Cloud Martial Plaque displaying
     Crossed Jade-Hilt Jian & Gold-Ring Broadsword (ZERO text!).

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/murim-wuxia.json`
    (pv=0, av=0, #000000=0).
  - ZERO Hanja / Hangul / English letters or text strokes anywhere!
  - Material-colored [0] ramp contours (`darkwood[0]`, `wood[0]`, `kuro[0]`,
    `aka[0]`, `steel[0]`, `foliage[0]`, `blue[0]`, `red[0]`).
  - Generous 3/4 top planes (25-45% top visibility) + grounded 2-tone shadows
    on floor-standing pieces (and crisp wall drop-shadow on `hang: true`).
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


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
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
                if x in (x0, x1) and y in (y0, y1):
                    continue
                self.px(x, y, outer if edge_dist == 0 else inner, only_empty=True)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# Sprite 1: mu-f18-in-silk-embroidery-frame.png (4x3 = 64x48px, furniture)
# Jiangnan Rosewood Trestle Silk-Embroidery Hoop Frame (`자수틀`) stretched
# with crimson/celadon phoenix silk, thread bobbins & carved drum stool.
# ===========================================================================


def _draw_embroidery_trestle_and_silk_bolts(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    fwood = pal.ramp("floorwood")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    teal = pal.ramp("teal")
    pink = pal.ramp("pink")
    blue = pal.ramp("blue")
    white = pal.ramp("white")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone floor contact shadows beneath trestle feet, basket & drum stool
    cv.contact_shadow_band(3, 39, 53, 44, asphalt[0], pave[0])
    cv.contact_shadow_ellipse(29.0, 44.5, 9.0, 2.8, asphalt[0], pave[0])
    cv.contact_shadow_ellipse(56.0, 41.5, 6.2, 3.0, asphalt[0], pave[0])

    # 2. Splayed Carved Jiangnan Rosewood Shoe-Feet (left x=4..13, right x=43..52, y=38..43)
    for fx0, is_left in ((4, True), (43, False)):
        for y in range(38, 44):
            for x in range(fx0, fx0 + 10):
                if y >= 42 and fx0 + 3 <= x <= fx0 + 6:
                    if y == 42:
                        cv.px(x, y, dwood[0])
                    continue
                if x in (fx0, fx0 + 9) or y in (38, 43):
                    cv.px(x, y, dwood[0])
                elif x in (fx0 + 1, fx0 + 8) and y in (39, 40):
                    cv.px(x, y, orange[5] if is_left else orange[4])
                else:
                    cv.px(x, y, aka[4] if (y == 39 and is_left) else aka[2 + (1 if y <= 40 else 0)])

    # 3. Lower Rosewood Stretcher Shelf (x=10..46, y=34..38) + Stored Raw Silk Bolts!
    cv.box_outline(10, 34, 46, 38, dwood[0])
    for y in range(35, 38):
        for x in range(11, 46):
            cv.px(x, y, aka[4] if y == 35 else (aka[2] if y == 36 else dwood[2]))
    # Rolled raw silk bolts stored neatly on left & right of stool (celadon, lotus-pink, cobalt)
    silk_bolts = [
        (13, 31, teal[5], teal[3], white[6]),
        (17, 31, pink[5], pink[3], white[6]),
        (38, 31, blue[5], blue[3], white[5]),
        (42, 31, orange[5], orange[3], cha[7]),
    ]
    for bx, by, hi_c, sh_c, core_c in silk_bolts:
        cv.rect(bx, by, bx + 3, by + 3, dwood[0])
        cv.hline(bx + 1, bx + 2, by, hi_c)
        cv.px(bx + 1, by + 1, core_c)
        cv.px(bx + 2, by + 1, sh_c)
        cv.hline(bx + 1, bx + 2, by + 2, sh_c)

    # 4. Upright Carved Rosewood Trestle Posts (left x=7..10, right x=46..49, y=9..39)
    for px0, lit in ((7, True), (46, False)):
        cv.box_outline(px0, 9, px0 + 3, 39, dwood[0])
        for y in range(10, 39):
            cv.px(px0 + 1, y, aka[4 if lit else 3] if y % 6 != 0 else orange[4])
            cv.px(px0 + 2, y, aka[2 if lit else 1] if y % 6 != 0 else cha[5])
        # Carved lotus-bud finial atop each upright post (y=6..9)
        cv.rect(px0, 7, px0 + 3, 9, dwood[0])
        cv.px(px0 + 1, 7, orange[5] if lit else orange[4])
        cv.px(px0 + 2, 7, orange[3])
        cv.hline(px0 + 1, px0 + 2, 6, orange[5])

    # Brass butterfly tilt-clamps & pivot trunnions on outer post flanks (y=15..19)
    for kx, side in ((4, -1), (50, 1)):
        cv.rect(kx, 16, kx + 2, 18, dwood[0])
        cv.px(kx + 1, 16, orange[5])
        cv.px(kx + (2 if side < 0 else 0), 17, cha[7])
        cv.px(kx + 1, 17, orange[4])


def _draw_tilted_phoenix_silk_frame(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    teal = pal.ramp("teal")
    foliage = pal.ramp("foliage")
    glass = pal.ramp("glass")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    steel = pal.ramp("steel")

    # 1. Tilted 3/4 Rosewood Stretcher Roller Frame (x=9..47, y=4..28 -> 25px tall 3/4 top!)
    cv.box_outline(9, 4, 47, 28, dwood[0])
    # Top roller bar (y=4..7) & bottom front roller bar (y=25..28) wrapped in silk selvedge
    for y in range(5, 8):
        for x in range(10, 47):
            cv.px(x, y, aka[5] if y == 5 and x < 36 else (aka[3] if y == 6 else dwood[2]))
    for y in range(25, 28):
        for x in range(10, 47):
            cv.px(x, y, aka[5] if y == 25 else (aka[3] if y == 26 else dwood[1]))
    # Left & right side stretcher slats (x=10..12 & x=44..46, y=7..25)
    for sx0, hi in ((10, True), (44, False)):
        for y in range(7, 25):
            cv.px(sx0, y, aka[4 if hi else 3])
            cv.px(sx0 + 1, y, aka[3 if hi else 2])
            cv.px(sx0 + 2, y, dwood[1])
    # Gilded brass corner L-brackets on all 4 corners of the embroidery frame
    for cx0, cy0 in ((10, 5), (44, 5), (10, 25), (44, 25)):
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 1, orange[4])
        cv.px(cx0, cy0, orange[5])

    # 2. Taut Stretched Jiangnan Celadon & Crimson Brocade Silk Ground (x=13..43, y=8..24)
    for y in range(8, 25):
        for x in range(13, 44):
            if y in (8, 24):
                cv.px(x, y, white[6] if (x % 3 == 0) else dwood[2])
                continue
            if x in (13, 43):
                cv.px(x, y, white[5] if (y % 3 == 0) else dwood[2])
                continue
            diag = (x - 14) + (y - 9) * 1.35
            if diag < 11.0:
                cv.px(x, y, red[3] if ((x + y) % 3 != 0) else maple[2])
            elif diag < 12.6:
                cv.px(x, y, orange[5] if (x + y) % 2 == 0 else orange[3])
            else:
                # Smooth Jiangnan celadon satin silk with soft diagonal luster band
                sheen = (x * 0.7 + y * 1.1)
                if 26.0 <= sheen <= 31.0:
                    cv.px(x, y, glass[6])
                elif y < 16:
                    cv.px(x, y, teal[5] if (x // 3 + y // 2) % 3 != 0 else glass[5])
                else:
                    cv.px(x, y, teal[4] if (x // 3 + y // 2) % 3 != 0 else teal[3])

    # 3. Embroidered Golden & Crimson Soaring Jiangnan Phoenix (`봉황`, x=15..38, y=10..22 — ZERO text!)
    tail_plumes = [
        [(25, 17), (20, 15), (16, 13)],
        [(25, 18), (20, 19), (16, 19)],
        [(26, 19), (22, 21), (18, 22)],
    ]
    for idx, pts in enumerate(tail_plumes):
        col_main = orange[5] if idx == 0 else (red[4] if idx == 1 else foliage[4])
        for i in range(len(pts) - 1):
            cv.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1, maple[1])
            cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], col_main)
        cv.px(pts[-1][0], pts[-1][1], white[6] if idx == 0 else orange[5])

    # Crisp embroidered phoenix wings, golden body & royal crest with dark crimson stitch contour
    phoenix_px = [
        (26, 14, red[3]), (27, 13, red[4]), (28, 12, red[5]), (29, 11, orange[5]),
        (30, 11, red[4]), (31, 10, red[3]), (32, 10, orange[5]), (29, 13, red[3]), (30, 12, orange[4]),
        (26, 17, orange[4]), (27, 16, orange[5]), (28, 16, white[6]), (29, 15, orange[5]),
        (30, 15, orange[4]), (31, 14, orange[5]), (32, 14, red[4]), (33, 13, orange[5]),
        (34, 12, white[6]), (35, 12, orange[5]), (36, 12, red[3]), (33, 11, red[4]),
        (28, 17, red[3]), (29, 18, red[4]), (30, 19, orange[5]), (31, 19, red[3]), (32, 20, red[4]),
    ]
    for px_x, px_y, _ in phoenix_px:
        cv.px(px_x, px_y + 1, maple[1])
    for px_x, px_y, pcol in phoenix_px:
        cv.px(px_x, px_y, pcol)

    # 4. Circular Bamboo Tension Hoop (`수틀 고리`) + Glinting Silver Needle & Thread (cx=37.0, cy=18.0)
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        hx, hy = int(round(37.0 + 4.0 * math.cos(rad))), int(round(18.0 + 2.8 * math.sin(rad)))
        cv.px(hx, hy, cha[6] if hy <= 18 else aka[3])
    cv.line(37, 17, 41, 13, white[6])
    cv.line(37, 18, 41, 14, steel[2])
    cv.line(41, 13, 42, 17, red[3])


def _draw_bobbin_basket_and_drum_stool(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    teal = pal.ramp("teal")
    blue = pal.ramp("blue")
    pink = pal.ramp("pink")
    white = pal.ramp("white")
    steel = pal.ramp("steel")

    # 1. Attached Side Rosewood Pin-Cushion & Scissor Tray on Right Post (x=49..57, y=21..27)
    cv.box_outline(49, 22, 57, 26, dwood[0])
    cv.rect(50, 23, 56, 25, aka[4])
    # Plump crimson silk pincushion + golden embroidery scissors on side tray!
    cv.rect(51, 20, 53, 23, red[4])
    cv.px(52, 20, red[5])
    cv.px(51, 19, white[6])  # pearl-headed pin!
    cv.px(53, 19, orange[5])
    cv.px(55, 22, orange[5])  # golden scissor finger-loops
    cv.px(56, 23, orange[4])
    cv.px(54, 24, steel[6])   # scissor blade glint

    # 2. Woven Bamboo Silk-Bobbin Basket on Right Floor (`x=51..61, y=31..42`)
    for y in range(33, 43):
        taper = 1 if y >= 41 else 0
        lx, rx = 51 + taper, 61 - taper
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 42:
                cv.px(x, y, dwood[0])
            elif y == 33:
                cv.px(x, y, cha[7] if x < 58 else cha[5])
            else:
                weave = (x + y) % 2 == 0
                cv.px(x, y, cha[6 if weave else 4] if x < 57 else cha[4 if weave else 2])
    # Colorful wound silk bobbins & skeins brimming out of basket mouth (y=29..33)
    bobbins = [
        (52, 30, red[4], red[5]),
        (54, 29, teal[4], teal[5]),
        (56, 30, orange[4], orange[5]),
        (58, 30, blue[4], blue[5]),
        (59, 31, pink[4], pink[5]),
    ]
    for bx, by, c_lo, c_hi in bobbins:
        cv.rect(bx, by, bx + 1, 32, c_lo)
        cv.px(bx, by, c_hi)
        cv.px(bx, by - 1, cha[6])  # wooden spool flange

    # 3. Foreground Carved Jiangnan Rosewood Barrel Stool (`좌돈`, x=23..35, y=29..45)
    for y in range(31, 45):
        bulge = 0 if 34 <= y <= 41 else (1 if y in (32, 33, 42, 43) else 2)
        lx, rx = 23 + bulge, 35 - bulge
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 44:
                cv.px(x, y, dwood[0])
            elif 36 <= y <= 40 and x in (26, 29, 32):
                # Openwork carved window cutouts in barrel stool belly!
                cv.px(x, y, dwood[0])
            elif y == 33:
                # Row of gilded brass drum-studs (`고정 못`) around upper barrel rim!
                cv.px(x, y, orange[5] if (x % 2 == 1) else aka[2])
            else:
                nx_s = (x - 29.0) / 6.0
                cv.px(x, y, aka[5] if nx_s < -0.25 else (aka[3] if nx_s < 0.35 else dwood[3]))

    # 3/4 Round Crimson-Silk Embroidered Stool Cushion Top (cx=29.0, cy=30.5, rx=5.2, ry=2.4)
    cv.fill_ellipse(29.0, 30.5, 5.4, 2.5, lambda _x, _y, nx, ny: (
        dwood[0] if math.hypot(nx, ny) > 0.85 else (
            orange[5] if math.hypot(nx, ny) > 0.68 else (
                red[5] if (nx + ny < -0.15) else red[3]
            )
        )
    ))


def build_silk_embroidery_frame(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_embroidery_trestle_and_silk_bolts(cv, pal)
    _draw_tilted_phoenix_silk_frame(cv, pal)
    _draw_bobbin_basket_and_drum_stool(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 2: mu-f18-in-medicinal-herb-bath-tub.png (3x3 = 48x48px, furniture)
# Brass-Hooped Cedar Martial Qi-Recovery Medicinal Bath Tub (`약목욕통`)
# steaming with emerald herbal water, floating rose petals & towel rack.
# ===========================================================================


def _draw_towel_and_herb_stand(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    red = pal.ramp("red")
    foliage = pal.ramp("foliage")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone shadows for tub, right towel rack & foreground cedar foot-step
    cv.contact_shadow_ellipse(19.5, 39.0, 16.5, 6.2, asphalt[0], pave[0])
    cv.contact_shadow_band(34, 36, 46, 42, asphalt[0], pave[0])
    cv.contact_shadow_band(10, 41, 26, 46, asphalt[0], pave[0])

    # 2. Rear-Right Carved Rosewood Towel & Medicinal Herb Rack (`수건걸이`, x=34..46, y=7..41)
    # Trestle shoe-feet at bottom of rack (y=38..41)
    cv.box_outline(34, 38, 39, 41, dwood[0])
    cv.hline(35, 38, 39, aka[4])
    cv.box_outline(41, 36, 46, 39, dwood[0])
    cv.hline(42, 45, 37, aka[3])

    # Left-front & right-rear upright rosewood posts (x=36..37, y=9..39 and x=43..44, y=7..37)
    for px0, y_top, y_bot, hi in ((36, 9, 39, 4), (43, 7, 37, 3)):
        cv.vline(px0 - 1, y_top, y_bot, dwood[0])
        cv.vline(px0, y_top, y_bot, aka[hi])
        cv.vline(px0 + 1, y_top, y_bot, dwood[2])
        cv.px(px0, y_top - 1, orange[5])  # gilded finial knob!

    # Upper & middle 3/4 diagonal crossbars with upturned cloud ends
    cv.line(34, 11, 46, 9, dwood[0])
    cv.line(34, 10, 46, 8, aka[5])
    cv.px(33, 9, orange[5])
    cv.px(46, 7, orange[4])
    cv.line(36, 27, 44, 25, aka[3])
    cv.line(36, 28, 44, 26, dwood[0])

    # 3. Crisp Folded Jiangnan White Bath Towel with Crimson Brocade Border Hanging on Rack (x=37..43, y=9..23)
    for y in range(9, 24):
        for x in range(37, 44):
            if x in (37, 43) or y == 23:
                cv.px(x, y, cwhite[0])
            elif y in (20, 21):
                # Woven crimson-and-gold decorative towel border!
                cv.px(x, y, red[4] if y == 20 else orange[4])
            elif x == 40:
                cv.px(x, y, cwhite[3])  # vertical fold crease
            else:
                cv.px(x, y, white[6] if x < 41 and y < 18 else cwhite[5])

    # Tied Emerald Jade Pill-Gourd & Dried Herb Bundle hanging from middle bar (x=39..43, y=26..33)
    cv.vline(41, 26, 28, red[4])
    cv.rect(40, 28, 42, 30, foliage[5])
    cv.px(40, 28, white[6])
    cv.rect(39, 30, 43, 33, foliage[4])
    cv.px(40, 31, foliage[6])
    cv.px(43, 32, foliage[1])


def _draw_brass_hooped_cedar_tub_and_qi_water(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cha = pal.ramp("cha")
    cedar = pal.ramp("cedar")
    aka = pal.ramp("aka")
    orange = pal.ramp("orange")
    foliage = pal.ramp("foliage")
    green = pal.ramp("green")
    teal = pal.ramp("teal")
    red = pal.ramp("red")
    pink = pal.ramp("pink")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")

    # 1. 3/4 Cylindrical Coopered Cedar Tub Body (`cx=19.0, top_cy=17.5, rx=15.0, ry=7.8, drop=17`)
    cx, top_cy = 19.0, 17.5
    rx, ry = 15.0, 7.8
    tub_drop = 17

    for x in range(int(cx - rx), int(cx + rx) + 1):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        front_rim_y = int(round(top_cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
        bot_y = front_rim_y + tub_drop
        is_stave_seam = ((x - 4) % 4 == 0)

        for y in range(int(top_cy), bot_y + 1):
            if abs(nx) > 0.92 or y == bot_y:
                cv.px(x, y, dwood[0])
                continue
            rel_y = y - front_rim_y
            # Two wide riveted imperial-brass hoops (`황동 테`) hugging the 3/4 barrel curve!
            in_hoop_1 = (3 <= rel_y <= 5)
            in_hoop_2 = (10 <= rel_y <= 12)
            if in_hoop_1 or in_hoop_2:
                hoop_top = rel_y in (3, 10)
                hoop_bot = rel_y in (5, 12)
                rivet = (rel_y in (4, 11)) and ((x - 6) % 6 == 0)
                if hoop_bot:
                    cv.px(x, y, cha[2] if nx < 0.35 else dwood[1])
                elif rivet:
                    cv.px(x, y, white[6] if nx < 0.25 else orange[5])
                elif nx < -0.30:
                    cv.px(x, y, orange[4] if hoop_top else orange[3])
                elif nx < 0.25:
                    cv.px(x, y, orange[5] if hoop_top else orange[4])
                else:
                    cv.px(x, y, orange[3] if hoop_top else cha[4])
            elif is_stave_seam:
                cv.px(x, y, cha[2] if nx < 0.3 else dwood[2])
            else:
                # Warm aromatic cedar & rosewood staves shaded from top-left light to right shadow
                if nx < -0.45:
                    col = cha[5]
                elif nx < 0.12:
                    col = cha[7] if rel_y < 8 else cha[6]
                elif nx < 0.52:
                    col = cha[5] if rel_y < 8 else cha[4]
                else:
                    col = aka[3] if rel_y < 8 else wood[2]
                cv.px(x, y, col)

    # Sculpted Brass Lion-Mask Ring Handle on Left-Front Flank of Tub (x=6..9, y=24..29)
    cv.rect(6, 24, 9, 26, dwood[0])
    cv.px(7, 24, orange[5])
    cv.px(8, 25, orange[4])
    cv.hline(6, 9, 27, orange[5])
    cv.px(6, 28, orange[4])
    cv.px(9, 28, cha[5])
    cv.hline(7, 8, 29, orange[3])

    # 2. Thick Beveled 3/4 Cedar Tub Rim + Steaming Emerald Qi-Recovery Herbal Water!
    def _herbal_tub_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r = math.hypot(nx, ny)
        if r > 0.92:
            return dwood[0]
        if r > 0.76:
            # Wide coopered cedar top lip with crisp radial stave joints
            ang = (math.atan2(ny, nx) + math.pi) * 8.0 / math.pi
            if abs(ang - round(ang)) < 0.08:
                return cha[3]
            return cha[7] if (nx + ny < 0.18) else cedar[4]
        if r > 0.70:
            return dwood[1]

        # Wet cedar inner stave wall visible along north rim (ny < -0.44) for genuine 3/4 depth
        if ny < -0.44 and math.hypot(nx, (ny + 0.17) * 1.06) > 0.65:
            return cha[4] if ((x - 4) % 4 != 0) else dwood[2]

        # Luminous Steaming Emerald Martial Qi-Recovery Herbal Decoction (`벽취 약탕`)!
        wr = math.hypot(nx * 1.08, (ny - 0.06) * 1.15)
        if 0.42 <= wr <= 0.49 and (x + y) % 2 == 0:
            return teal[5]  # outer emerald Qi ripple ring
        if 0.16 <= wr <= 0.22:
            return foliage[6]  # glowing inner Qi core ripple
        if nx + ny < -0.20:
            return foliage[5] if (x + y * 3) % 5 != 0 else green[4]
        if nx + ny < 0.25:
            return foliage[4] if (x * 2 + y) % 4 != 0 else teal[3]
        return foliage[3] if wr < 0.60 else foliage[2]

    cv.fill_ellipse(cx, top_cy, rx, ry, _herbal_tub_top_shader)

    # 3. Floating Crimson Rose Petals, Muslin Herb Pouch & Ginseng Slice on Emerald Water!
    # Tied white muslin medicinal herb pouch floating at upper-left (x=11..15, y=14..18)
    cv.rect(11, 15, 15, 18, foliage[1])
    cv.rect(12, 15, 14, 17, cream[5])
    cv.px(13, 14, cream[6])
    cv.px(13, 15, red[4])  # red string tie around herb pouch neck!
    # Floating crimson & soft-pink rose/peony petals scattered naturally across emerald surface
    petals = [
        (22, 14, red[4], pink[5]),
        (26, 16, red[5], pink[4]),
        (17, 19, red[4], red[5]),
        (23, 20, pink[4], pink[5]),
        (14, 20, orange[5], cha[7]),  # golden sliced astragalus/ginseng root!
    ]
    for px_x, px_y, c1, c2 in petals:
        cv.px(px_x, px_y, c1)
        cv.px(px_x + 1, px_y, c2)
        cv.px(px_x, px_y + 1, foliage[2])

    # 4. Crisp Binary-Alpha Rising Qi & Herbal Steam Plumes Above Tub (`y=1..13`)
    steam_plumes = [
        [(13, 12, teal[5]), (12, 11, white[6]), (12, 10, cwhite[5]), (13, 9, teal[5]),
         (14, 8, cwhite[4]), (13, 6, white[5]), (12, 5, cwhite[3]), (13, 3, cwhite[2])],
        [(19, 11, foliage[6]), (18, 10, white[6]), (18, 9, cwhite[5]), (19, 8, white[6]),
         (20, 7, teal[5]), (20, 6, cwhite[4]), (19, 4, white[5]), (18, 3, cwhite[3]), (19, 1, cwhite[2])],
        [(25, 12, teal[5]), (26, 11, white[6]), (26, 10, cwhite[4]), (25, 8, teal[4]),
         (24, 7, cwhite[3]), (25, 5, cwhite[2])],
    ]
    for plume in steam_plumes:
        for sx, sy, scol in plume:
            cv.px(sx, sy, scol)

    # 5. Foreground 3/4 Slatted Cedar Foot-Step & Brass Herb Ladle (`x=10..26, y=37..45`)
    for lx in (11, 23):
        cv.rect(lx, 40, lx + 2, 45, dwood[0])
        cv.vline(lx + 1, 41, 44, cha[5] if lx == 11 else wood[3])
    for y in range(37, 42):
        inset = 1 if y == 37 else 0
        for x in range(10 + inset, 27 - inset):
            if x in (10 + inset, 26 - inset) or y in (37, 41):
                cv.px(x, y, dwood[0])
            elif y == 39:
                cv.px(x, y, dwood[1])  # plank slat gap
            else:
                cv.px(x, y, cha[7] if (y == 38 and x < 21) else cha[5])
    # Small brass water scoop resting on right side of foot-step (x=21..26, y=36..39)
    cv.rect(21, 36, 24, 38, cha[2])
    cv.px(22, 36, orange[5])
    cv.px(23, 37, foliage[5])  # drop of emerald water inside scoop!
    cv.line(24, 37, 27, 35, aka[4])


def build_medicinal_herb_bath_tub(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_towel_and_herb_stand(cv, pal)
    _draw_brass_hooped_cedar_tub_and_qi_water(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 3: mu-f18-in-eighteen-arms-polearm-rack.png (4x3 = 64x48px, furniture)
# Heavy Sect Armory Rosewood Weapon Stand (`십팔반병기가`) holding crescent
# guandao, dragon-spear, twin hook-swords, iron mace & trident.
# ===========================================================================


def _draw_armory_rosewood_stand_base_and_rear(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    fwood = pal.ramp("floorwood")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone rectangular contact shadow under wide armory weapon rack
    cv.contact_shadow_band(4, 39, 59, 46, asphalt[0], pave[0])

    # 2. Heavy 3/4 Rosewood Base Plinth & Butt-Cap Socket Trough (`x=5..58, y=34..45`)
    # Stout corner block feet + center support foot (`y=43..45`)
    for fx0, fx1 in ((6, 12), (29, 34), (51, 57)):
        cv.rect(fx0, 43, fx1, 45, dwood[0])
        cv.hline(fx0 + 1, fx1 - 1, 43, aka[3])
        cv.hline(fx0 + 1, fx1 - 1, 44, orange[3])

    # 3/4 Top Socket Deck (`x=6..57, y=34..39` — clear 6px deep top plane!)
    for y in range(34, 40):
        inset = 2 if y == 34 else (1 if y == 35 else 0)
        lx, rx = 5 + inset, 58 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (34, 39):
                cv.px(x, y, dwood[0])
            elif y == 35:
                cv.px(x, y, aka[5] if x < 44 else aka[4])
            elif y == 37 and x in (15, 16, 23, 24, 30, 33, 40, 41, 48, 49):
                # Recessed brass-rimmed polearm butt-cap sockets!
                cv.px(x, y, dwood[0])
            else:
                cv.px(x, y, fwood[3] if x < 42 else aka[3])

    # Carved Rosewood Front Apron Panel (`x=5..58, y=39..43`) with Gilded Cloud-Brackets
    cv.box_outline(5, 39, 58, 43, dwood[0])
    for y in range(40, 43):
        for x in range(6, 58):
            if x in (6, 7, 56, 57):
                cv.px(x, y, orange[4] if y == 40 else cha[5])
            elif 28 <= x <= 35 and y in (40, 41):
                # Central gilded martial medallion on base apron (geometric diamond, zero text)
                cv.px(x, y, orange[5] if x in (31, 32) else orange[3])
            elif y == 41 and (x % 6 in (0, 1)):
                cv.px(x, y, dwood[1])
            else:
                cv.px(x, y, aka[3] if y == 40 else aka[2])

    # 3. Twin Side A-Frame Rosewood Uprights (`x=8..11` & `x=52..55`, `y=15..38`)
    for ux0, lit in ((8, True), (52, False)):
        cv.box_outline(ux0, 15, ux0 + 3, 38, dwood[0])
        for y in range(16, 38):
            cv.px(ux0 + 1, y, aka[4 if lit else 3])
            cv.px(ux0 + 2, y, aka[2 if lit else 1])
        # Gilded lotus post cap (y=13..15)
        cv.rect(ux0, 13, ux0 + 3, 15, dwood[0])
        cv.px(ux0 + 1, 13, orange[5])
        cv.px(ux0 + 2, 13, orange[4])
        cv.hline(ux0 + 1, ux0 + 2, 14, cha[6])

    # Rear half of upper notched crossbar & middle brace (drawn BEHIND weapon shafts!)
    cv.box_outline(6, 18, 57, 21, dwood[0])
    cv.hline(7, 56, 19, aka[4])
    cv.hline(7, 56, 20, aka[2])
    # Upturned gilded dragon-horn beam ends on far left (`x=4..6`) and far right (`x=57..59`)
    for hx, dir_s in ((5, -1), (58, 1)):
        cv.px(hx, 18, orange[5])
        cv.px(hx + dir_s, 17, orange[5])
        cv.px(hx + dir_s, 16, cha[7])
        cv.px(hx, 19, dwood[0])
        cv.px(hx + dir_s, 18, dwood[0])

    # Middle stabilizing rail (`x=11..52, y=28..30`)
    cv.hline(11, 52, 28, aka[3])
    cv.hline(11, 52, 29, dwood[1])
    cv.hline(11, 52, 30, dwood[0])


def _draw_five_legendary_wuxia_polearms(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    brick = pal.ramp("brick")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    blue = pal.ramp("blue")
    foliage = pal.ramp("foliage")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cwhite = pal.ramp("coolwhite")
    white = pal.ramp("white")

    # --- Weapon 1 (x=13..19): Green Dragon Crescent Guandao (`청룡언월도`) ---
    # Heavy red-lacquered shaft (`x=15..16, y=14..37`) + brass conical butt-spike
    for y in range(14, 38):
        cv.px(15, y, brick[5] if y % 5 != 0 else orange[4])
        cv.px(16, y, dwood[0])
    cv.px(15, 37, orange[5])
    # Golden dragon-jaws blade collar (`x=14..17, y=12..14`) + crimson horsehair tassel
    cv.rect(14, 12, 17, 14, orange[4])
    cv.px(14, 12, orange[5])
    cv.px(15, 13, cha[7])
    cv.line(14, 14, 12, 17, red[4])
    cv.line(13, 15, 12, 18, red[5])
    # Sweeping Heavy Curved Crescent Falchion Blade (`x=12..19, y=1..12`) with crisp steel[1] outer bevel!
    guandao_pts = [(15, 12), (13, 9), (12, 5), (15, 1), (19, 3), (18, 9), (17, 12)]
    cv.fill_polygon(guandao_pts, lambda x, y: (
        kuro[0] if (x == 12 or y == 1 or x == 19 or (x == 18 and y >= 4)) else (
            white[6] if x >= 16 and y <= 8 else (
                cwhite[5] if x == 15 else (
                    orange[4] if (x <= 14 and y in (5, 8)) else steel[4]
                )
            )
        )
    ))

    # --- Weapon 2 (x=21..26): Red-Tasseled Silver Dragon Spear (`홍영창`) ---
    for y in range(12, 38):
        cv.px(23, y, cha[7] if y % 4 != 0 else cha[5])
        cv.px(24, y, dwood[1])
    # Blooming crimson horsehair spear tassel (`홍영`, x=21..26, y=10..14)
    cv.fill_polygon([(23, 9), (26, 13), (24, 14), (22, 14), (21, 13)], lambda x, y: (
        red[5] if x <= 23 and y <= 12 else (red[4] if y <= 13 else maple[2])
    ))
    # Diamond-section silver-steel spearhead (`x=22..25, y=1..9`) with crisp dark-steel edge!
    for y in range(1, 10):
        half = 0 if y <= 3 else 1
        for x in range(23 - half, 25 + half):
            if y == 1 or x in (22, 25):
                cv.px(x, y, steel[1])
            elif x == 23:
                cv.px(x, y, white[6] if y <= 6 else cwhite[5])
            else:
                cv.px(x, y, steel[4])

    # --- Weapon 3 (x=28..36): Paired Jianghu Tiger-Head Hook Swords (`호두쌍구`) ---
    for sx, dir_h, wrap_c in ((30, -1, red[4]), (33, 1, blue[4])):
        for y in range(22, 28):
            cv.px(sx, y, wrap_c if (y & 1) else dwood[1])
        # Outward crescent-moon guard (`월아 호수`) with crisp steel[1] outer silhouette!
        cv.px(sx + dir_h, 22, orange[5])
        cv.vline(sx + dir_h * 2, 23, 26, white[6] if dir_h < 0 else cwhite[5])
        cv.vline(sx + dir_h * 3, 23, 26, steel[1], only_empty=True)
        cv.px(sx + dir_h, 27, orange[4])
        # Lower shaft & gleaming dagger-butt spike (`y=28..37`)
        for y in range(28, 38):
            cv.px(sx, y, steel[5] if y < 35 else white[6])
            cv.px(sx + 1, y, kuro[1])
        # Upper straight blade (`y=7..21`) + iconic outward Shepherd's-Crook Hook (`구`, y=4..8)!
        for y in range(7, 22):
            cv.px(sx, y, white[6] if (y < 15 and dir_h < 0) else cwhite[5])
            cv.px(sx - dir_h, y, kuro[1])
            cv.px(sx + dir_h, y, steel[1], only_empty=True)
        # Curved hook tip curling boldly left & right with crisp dark steel outer silhouette!
        hook_pts = [
            (sx, 6, white[6]), (sx, 5, white[6]), (sx + dir_h, 4, cwhite[5]),
            (sx + dir_h * 2, 5, white[6]), (sx + dir_h * 2, 6, steel[5]), (sx + dir_h * 2, 7, steel[3]),
        ]
        for hx, hy, _ in hook_pts:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.px(hx + ox, hy + oy, steel[1], only_empty=True)
        for hx, hy, hcol in hook_pts:
            cv.px(hx, hy, hcol)

    # --- Weapon 4 (x=39..43): Gilded Melon-Hammer / Flanged War Mace (`금과추`) ---
    for y in range(13, 38):
        cv.px(40, y, aka[4] if y < 30 else orange[4])
        cv.px(41, y, dwood[0])
    cv.px(40, 2, steel[1])
    cv.vline(40, 3, 5, white[6])
    cv.vline(41, 3, 5, kuro[1])
    cv.fill_ellipse(40.5, 9.0, 2.8, 3.8, lambda x, y, nx, ny: (
        kuro[0] if math.hypot(nx, ny) > 0.84 else (
            white[6] if (nx < -0.2 and ny < -0.2) else (
                orange[5] if x in (39, 41) else (orange[3] if nx < 0.3 else cha[3])
            )
        )
    ))
    cv.hline(39, 42, 13, orange[4])

    # --- Weapon 5 (x=45..53): Three-Pronged Sect Trident (`삼지창 / 당파`) ---
    for y in range(12, 38):
        cv.px(48, y, kuro[5] if y % 5 == 0 else dwood[4])
        cv.px(49, y, dwood[0])
    cv.hline(46, 51, 12, orange[5])
    cv.hline(47, 50, 13, orange[3])
    cv.line(47, 13, 46, 16, foliage[5])
    # Central spear tip + curved outer barbed prongs with crisp steel[1] outer silhouette!
    cv.px(48, 1, steel[1])
    for y in range(2, 12):
        cv.px(47, y, steel[1], only_empty=True)
        cv.px(48, y, white[6] if y <= 7 else cwhite[5])
        cv.px(49, y, steel[4])
    for px_side, s_dir in ((45, -1), (52, 1)):
        for y in range(4, 10):
            cv.px(px_side + s_dir, y, steel[1], only_empty=True)
            cv.px(px_side, y, white[6] if s_dir < 0 else cwhite[5])
        cv.px(px_side, 3, steel[1])
        cv.px(px_side - s_dir, 3, white[6])
        cv.px(px_side - s_dir, 2, steel[1])
        cv.px(px_side - s_dir, 10, steel[4])
        cv.px(px_side - s_dir, 11, orange[4])

    # Front Brass Latch Pins Across Upper Notched Crossbeam (`y=19..20`) Locking Shafts in Place!
    for lx in (14, 22, 29, 32, 39, 47):
        cv.px(lx, 19, orange[5])
        cv.px(lx, 20, aka[3])


def build_eighteen_arms_polearm_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_armory_rosewood_stand_base_and_rear(cv, pal)
    _draw_five_legendary_wuxia_polearms(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 4: mu-f18-in-porcelain-washstand-mirror.png (3x3 = 48x48px, furniture)
# Carved Rosewood Courtesan/Noble Vanity Stand with polished bronze lotus
# mirror, blue-and-white porcelain washbasin & cinnabar rouge box.
# ===========================================================================


def _draw_rosewood_vanity_table_and_lotus_mirror(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    fwood = pal.ramp("floorwood")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    glass = pal.ramp("glass")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    pink = pal.ramp("pink")
    blue = pal.ramp("blue")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone floor contact shadow beneath 4 carved rosewood legs
    cv.contact_shadow_band(5, 39, 42, 46, asphalt[0], pave[0])

    # 2. Rear Cabriole Legs + Lower Openwork Lattice Shelf (`x=9..38, y=35..41`)
    for lx in (10, 36):
        cv.vline(lx, 28, 41, aka[2])
        cv.vline(lx + 1, 28, 41, dwood[0])

    # 3/4 Slatted Rosewood Bottom Shelf (`x=8..39, y=35..39`)
    cv.box_outline(8, 35, 39, 39, dwood[0])
    for y in range(36, 39):
        for x in range(9, 39):
            cv.px(x, y, aka[3] if (y == 36 and x % 3 != 0) else dwood[2])

    # Small Blue-and-White Porcelain Water Ewer (`백자 주전자`) + Folded Pink Silk Cloth on Lower Shelf!
    cv.fill_ellipse(17.0, 34.8, 3.4, 2.7, lambda x, y, nx, ny: (
        blue[1] if math.hypot(nx, ny) > 0.78 else (
            blue[4] if y == 35 else (white[6] if nx < 0.2 else cwhite[4])
        )
    ))
    cv.box_outline(15, 30, 19, 33, blue[1])
    cv.rect(16, 31, 18, 32, white[6])
    cv.px(20, 32, blue[2])  # curved porcelain handle
    cv.px(20, 33, blue[3])
    cv.px(14, 32, blue[2])  # spout contour
    cv.px(14, 33, white[6])
    # Folded lotus-pink face cloth on right side of bottom shelf (`x=25..33, y=34..37`)
    cv.box_outline(25, 34, 33, 37, pink[1])
    cv.rect(26, 35, 32, 36, pink[4])
    cv.hline(26, 31, 34, pink[5])

    # 3. Front Carved Rosewood Legs (`x=6..8` & `x=39..41`, `y=25..45`) + Twin Vanity Drawers (`y=26..31`)
    for lx0, hi in ((6, True), (39, False)):
        cv.box_outline(lx0, 25, lx0 + 2, 45, dwood[0])
        cv.vline(lx0 + 1, 26, 44, aka[4 if hi else 3])
        cv.px(lx0 + 1, 44, orange[4])  # brass foot ferrule!

    # Carved Front Drawer Apron (`x=8..39, y=26..31`) with 2 Recessed Rosewood Drawers & Brass Pulls
    cv.box_outline(8, 26, 39, 31, dwood[0])
    cv.rect(9, 27, 38, 30, aka[2])
    for dx0, dx1 in ((10, 22), (25, 37)):
        cv.box_outline(dx0, 27, dx1, 30, dwood[1])
        cv.hline(dx0 + 1, dx1 - 1, 28, aka[4])
        mid_x = (dx0 + dx1) // 2
        cv.px(mid_x, 28, orange[5])      # gleaming brass teardrop pull!
        cv.px(mid_x, 29, cha[6])

    # 4. Generous 3/4 Rosewood Vanity Tabletop (`x=5..42, y=18..26` — 9px deep 3/4 top plane!)
    for y in range(18, 27):
        inset = 3 if y == 18 else (2 if y == 19 else (1 if y == 20 else 0))
        lx, rx = 5 + inset, 42 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (18, 26):
                cv.px(x, y, dwood[0])
            elif y == 25:
                cv.px(x, y, aka[5] if x < 32 else aka[4])  # bright front bevel lip!
            elif y == 19:
                cv.px(x, y, aka[4])
            else:
                cv.px(x, y, fwood[4] if (x + y < 52) else fwood[3])

    # 5. Upper Carved Rosewood Phoenix-Cloud Mirror Stand + Polished Lotus Bronze Mirror (`y=1..20`)
    # Side carved rosewood uprights with upturned golden phoenix-tail scrolls (`x=11..13` & `x=34..36`)
    for sx, s_dir in ((12, -1), (35, 1)):
        cv.vline(sx, 6, 20, aka[4 if s_dir < 0 else 3])
        cv.vline(sx + 1, 6, 20, dwood[0])
        cv.px(sx + s_dir, 6, orange[5])
        cv.px(sx + s_dir * 2, 5, orange[4])
        cv.px(sx, 4, orange[5])
    # Carved lotus-petal cradle supporting bottom of mirror (`x=16..31, y=17..20`)
    cv.rect(16, 18, 31, 20, dwood[0])
    cv.hline(17, 30, 18, orange[4])
    cv.hline(18, 29, 19, aka[4])

    # Round Scalloped Lotus Bronze Mirror (`연화문 동경`, `cx=23.5, cy=10.5, rx=8.8, ry=8.5`)
    def _lotus_bronze_mirror_shader(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        r = math.hypot(nx, ny)
        # 8-petal lotus scallop modulation around outer bezel!
        ang = math.atan2(ny, nx)
        scallop = 0.94 + 0.06 * math.cos(ang * 8.0)
        if r > scallop:
            return None
        if r > scallop - 0.11:
            return dwood[0]
        if r > 0.72:
            # Ornate gilded lotus-petal bronze bezel (`연화 테두리`)
            return orange[5] if (nx + ny < 0.0) else (cha[7] if ny < 0.2 else orange[3])
        if r > 0.64:
            return cha[2]
        # Shimmering polished silvered-bronze mirror face with crisp diagonal reflection!
        diag_band = nx * 0.85 + ny * 0.65
        if -0.24 <= diag_band <= -0.06:
            return white[6]
        if 0.06 <= diag_band <= 0.16:
            return cwhite[5]
        return glass[6] if (nx + ny < -0.1) else (glass[5] if ny < 0.25 else glass[4])

    cv.fill_ellipse(23.5, 10.5, 8.8, 8.5, _lotus_bronze_mirror_shader)
    # Top golden flame/lotus finial crowning the mirror (`x=22..25, y=1..2`)
    cv.hline(23, 24, 1, orange[5])
    cv.px(23, 0, cha[7])


def _draw_jingdezhen_washbasin_and_rouge_box(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    blue = pal.ramp("blue")
    navy = pal.ramp("navy")
    glass = pal.ramp("glass")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    orange = pal.ramp("orange")
    foliage = pal.ramp("foliage")

    # 1. 3/4 Jingdezhen Blue-and-White Porcelain Washbasin (`청화백자 세숫대야`, cx=18.5, cy=21.2)
    # Subtle contact shadow on rosewood tabletop right under curved porcelain foot-ring
    cv.fill_ellipse(18.8, 24.4, 8.4, 2.8, lambda _x, _y, _nx, _ny: dwood[1])

    # Curved Porcelain Exterior Belly (`y=21..24`, snow-white glaze with cobalt floral scroll!)
    for y in range(21, 25):
        half_w = 8 if y in (21, 22) else (7 if y == 23 else 5)
        lx, rx = int(18.5 - half_w), int(18.5 + half_w)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 24:
                cv.px(x, y, navy[1])
            elif y == 22 and ((x - 12) % 3 == 0):
                # Hand-painted Jingdezhen cobalt-blue lotus & wave motif around belly!
                cv.px(x, y, blue[3] if x < 20 else blue[2])
            elif y == 23 and ((x - 11) % 3 == 0):
                cv.px(x, y, blue[4] if x < 20 else blue[3])
            else:
                cv.px(x, y, white[6] if x < 19 else cwhite[5])

    # Flared 3/4 Porcelain Rim + Crystal-Clear Wash Water (`cx=18.5, cy=20.2, rx=8.6, ry=3.6`)
    def _basin_top_shader(x: int, y: int, nx: float, ny: float) -> RGBA:
        r = math.hypot(nx, ny)
        if r > 0.88:
            return blue[1]
        if r > 0.68:
            # Flared porcelain rim dotted with cobalt blue border buds!
            if (x + y) % 3 == 0:
                return blue[4]
            return white[6] if ny < 0.2 else cwhite[5]
        # Clear shimmering wash water inside porcelain basin + floating pink blossom!
        if x in (17, 18) and y == 20:
            return white[6]  # crisp water ripple glint
        return glass[6] if (nx + ny < 0.05) else glass[5]

    cv.fill_ellipse(18.5, 20.2, 8.6, 3.6, _basin_top_shader)

    # 2. Vermilion-Lacquer Cinnabar Rouge Box (`주칠 연지합`, x=30..36, y=20..24) + Jade Hairpin (`옥비녀`)!
    # Open round rouge pot on right side of tabletop showing glowing crimson lip-rouge inside
    cv.fill_ellipse(32.5, 22.8, 3.2, 2.0, lambda _x, _y, nx, ny: (
        maple[0] if math.hypot(nx, ny) > 0.80 else (
            orange[5] if ny > 0.35 else (red[5] if nx < 0.1 else red[4])
        )
    ))
    # Matching round vermilion lid resting slightly offset behind/right (`cx=36.0, cy=21.2`)
    cv.fill_ellipse(36.0, 21.2, 2.5, 1.5, lambda _x, _y, nx, ny: (
        maple[0] if math.hypot(nx, ny) > 0.80 else (orange[5] if abs(nx) < 0.3 and abs(ny) < 0.3 else red[3])
    ))

    # Slender Emerald Jade Phoenix Hairpin (`비취 옥비녀`) lying diagonally in front (`x=27..34, y=24..25`)
    cv.line(27, 24, 33, 24, foliage[5])
    cv.px(28, 24, foliage[6])
    cv.px(34, 24, orange[5])  # golden filigree collar
    cv.px(35, 24, white[6])   # pearl head of hairpin!


def build_porcelain_washstand_mirror(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_rosewood_vanity_table_and_lotus_mirror(cv, pal)
    _draw_jingdezhen_washbasin_and_rouge_box(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 5: mu-f18-in-ironwood-secret-coffer.png (3x2 = 48x32px, furniture)
# Brass-Dragon Banded Rosewood Sect Treasury Chest overflowing with silver
# sycee boat-ingots, jade tokens & silk manual scroll.
# ===========================================================================


def _draw_ironwood_coffer_body_and_lid(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    maple = pal.ramp("maple")
    red = pal.ramp("red")
    kuro = pal.ramp("kuro")
    white = pal.ramp("white")
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1. Grounded 2-tone floor contact shadow beneath heavy sect treasury chest (`x=3..44, y=25..30`)
    cv.contact_shadow_band(3, 25, 44, 30, asphalt[0], pave[0])

    # 2. Propped-Open Brass-Banded Ironwood/Rosewood Coffer Lid (`x=6..41, y=1..12`)
    # Exterior arched dark-ironwood & gilded-brass top band (`y=1..5`)
    for y in range(1, 6):
        arch = 2 if y == 1 else (1 if y == 2 else 0)
        lx, rx = 6 + arch, 41 - arch
        for x in range(lx, rx + 1):
            if y == 1 or x in (lx, rx):
                cv.px(x, y, dwood[0])
            elif x in (8, 9, 17, 18, 29, 30, 38, 39):
                # 4 Gilded brass dragon-straps curving over the arched coffer lid!
                cv.px(x, y, orange[5] if y <= 3 else orange[3])
            else:
                cv.px(x, y, aka[3] if (y <= 3 and x < 30) else dwood[3])

    # Crimson-silk padded interior lid underside (`x=6..41, y=5..12`) framing bright silver & jade!
    cv.box_outline(6, 5, 41, 12, dwood[0])
    for y in range(6, 12):
        for x in range(7, 41):
            if x in (8, 17, 30, 39):
                cv.px(x, y, orange[4] if y % 2 == 0 else cha[4])  # interior brass hinge stays
            else:
                cv.px(x, y, maple[2] if (x + y) % 3 == 0 else red[1])

    # 3. Heavy Brass-Dragon Banded Rosewood & Ironwood Chest Body (`x=5..42, y=13..28`)
    for y in range(13, 29):
        for x in range(5, 43):
            # Carved cloud-arch cutout under belly at y=27..28 (`x=12..35`) leaving stout corner feet!
            if y >= 27 and 12 <= x <= 35:
                if y == 27:
                    cv.px(x, y, dwood[0])
                continue
            if x in (5, 42) or y == 28:
                cv.px(x, y, dwood[0])
            elif y in (13, 14):
                # Gilded brass upper coffer lip
                cv.px(x, y, orange[5] if y == 13 and x < 32 else orange[3])
            elif x in (6, 7, 40, 41):
                # Brass-wrapped corner stiles with bright rivets
                rivet = y in (16, 20, 24)
                cv.px(x, y, white[6] if (rivet and x == 6) else (orange[4] if x < 24 else orange[3]))
            elif x in (14, 15, 32, 33):
                # Vertical riveted brass reinforcing straps across rosewood chest front!
                rivet = (y in (16, 20, 24)) and (x in (14, 32))
                cv.px(x, y, orange[5] if rivet else (orange[4] if x in (14, 32) else cha[4]))
            elif y == 26:
                cv.px(x, y, orange[3] if x < 28 else cha[4])  # lower brass base trim
            else:
                # Deep polished Jiangnan rosewood & dark ironwood horizontal planks
                seam = y in (18, 22)
                if seam:
                    cv.px(x, y, dwood[1])
                elif x < 26:
                    cv.px(x, y, aka[3] if y < 21 else aka[2])
                else:
                    cv.px(x, y, aka[2] if y < 21 else dwood[3])

    # 4. Ornate Central Gilded Brass Dragon-Head Lock Escutcheon (`용두 자물쇠`, x=20..27, y=14..23)
    cv.box_outline(20, 14, 27, 23, dwood[0])
    cv.rect(21, 15, 26, 22, orange[4])
    cv.hline(21, 26, 15, orange[5])
    cv.px(22, 16, white[6])  # dragon brow highlight!
    cv.px(25, 16, orange[5])
    # Sculpted brass horizontal Chinese padlock bar (`배목 자물쇠`) across y=19..21
    cv.rect(19, 19, 28, 21, dwood[0])
    cv.hline(20, 27, 20, orange[5])
    cv.px(23, 20, kuro[0])   # keyhole!

    # 5. Heavy Brass Carrying Bail-Rings on Left & Right Flanks (`x=2..5` & `x=42..45`, `y=17..22`)
    for rx0, side in ((2, -1), (42, 1)):
        cv.rect(rx0, 18, rx0 + 3, 22, dwood[0])
        cv.px(rx0 + 1, 19, orange[5] if side < 0 else orange[4])
        cv.px(rx0 + 2, 19, orange[4])
        cv.rect(rx0 + 1, 20, rx0 + 2, 21, asphalt[0])


def _draw_sycee_ingots_jade_and_manual_scroll(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    foliage = pal.ramp("foliage")
    teal = pal.ramp("teal")
    red = pal.ramp("red")
    blue = pal.ramp("blue")
    navy = pal.ramp("navy")
    cream = pal.ramp("cream")

    def _draw_silver_sycee(cx: int, cy: int) -> None:
        """Draw an unmistakable boat-shaped Chinese Silver Sycee Ingot (`은자 원보`, 7x4px)."""
        # Dark contour base so overlapping ingots pop crisply
        cv.rect(cx - 3, cy - 1, cx + 3, cy + 2, kuro[1])
        # Upturned left & right boat-wing Horns (`원보 양날개`)
        cv.px(cx - 3, cy - 2, white[6])
        cv.px(cx - 2, cy - 1, white[6])
        cv.px(cx + 3, cy - 2, cwhite[5])
        cv.px(cx + 2, cy - 1, cwhite[4])
        # Central raised oval silver belly boss!
        cv.hline(cx - 1, cx + 1, cy - 1, white[6])
        cv.px(cx, cy - 2, white[6])
        # Gleaming boat hull front face
        cv.hline(cx - 2, cx + 2, cy, cwhite[5])
        cv.px(cx - 2, cy, white[6])
        cv.hline(cx - 2, cx + 2, cy + 1, steel[4])

    # 1. Glittering Bed of Gold Bullion & Silver Sycee Boat-Ingots Inside Chest (`x=9..38, y=8..13`)
    for y in range(10, 14):
        for x in range(9, 39):
            cv.px(x, y, orange[5] if (x + y) % 3 == 0 else (orange[4] if x < 25 else cha[6]))

    # 5 Stacked Gleaming Silver Sycee Boat-Ingots (`마제은 원보`) overflowing center & left!
    _draw_silver_sycee(18, 9)
    _draw_silver_sycee(25, 9)
    _draw_silver_sycee(14, 11)
    _draw_silver_sycee(22, 12)
    _draw_silver_sycee(29, 12)

    # 2. Carved Emerald Jade Sect Command Token (`비취 장문령 옥패`, x=9..14, y=11..19) + Tassel!
    # Jade token resting half-out over the front-left brass rim with crimson silk cord & tassel!
    cv.box_outline(9, 11, 14, 16, foliage[0])
    cv.rect(10, 12, 13, 15, foliage[5])
    cv.px(10, 12, white[6])      # translucent imperial jade luster!
    cv.px(11, 13, teal[5])
    cv.px(12, 14, foliage[2])    # carved central aperture of jade bi/token
    # Flowing crimson silk cord & tassel draping down chest front (`x=11..12, y=16..21`)
    cv.vline(11, 16, 20, red[4])
    cv.px(11, 18, orange[5])     # golden bead knot!
    cv.px(10, 20, red[5])
    cv.px(12, 20, red[3])

    # 3. Rolled Indigo-Brocade Secret Martial Manual Scroll (`무공비급 두루마리`, x=29..41, y=4..13)
    # Two-pass render (dark contour first, then rich indigo silk, gold end-caps & crimson tie — ZERO text!)
    for step in range(9):
        sx, sy = 30 + step, 12 - (step * 6) // 8
        cv.rect(sx - 1, sy - 2, sx + 2, sy + 1, navy[0])
    for step in range(9):
        sx, sy = 30 + step, 12 - (step * 6) // 8
        if step in (3, 4):
            cv.rect(sx, sy - 1, sx + 1, sy, red[5] if step == 3 else red[4])
        elif step in (0, 7, 8):
            cv.rect(sx, sy - 1, sx + 1, sy, orange[5] if step != 0 else orange[4])
        else:
            cv.px(sx, sy - 1, blue[5] if step % 2 == 1 else blue[4])
            cv.px(sx + 1, sy - 1, blue[4])
            cv.hline(sx, sx + 1, sy, navy[3])
    # Spiral rice-paper end & emerald jade roller-rod tips at upper-right (`x=38..41, y=4..8`)!
    cv.box_outline(37, 4, 41, 8, navy[0])
    cv.rect(38, 5, 40, 7, cream[6])
    cv.px(39, 6, cha[4])      # spiral paper core!
    cv.px(41, 4, foliage[5])  # upper jade roller knob
    cv.px(37, 4, foliage[4])

    # 4. Bonus Silver Sycee Boat-Ingot & Gold Coins Spilled on Floor (`x=32..40, y=27..30`)
    _draw_silver_sycee(35, 28)
    cv.px(30, 29, orange[5])
    cv.px(31, 29, orange[3])


def build_ironwood_secret_coffer(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_ironwood_coffer_body_and_lid(cv, pal)
    _draw_sycee_ingots_jade_and_manual_scroll(cv, pal)
    return cv.to_image()


# ===========================================================================
# Sprite 6: mu-f18-in-crossed-swords-plaque-hang.png (4x2 = 64x32px, hang=true)
# Wall-Mounted Carved Rosewood & Gold-Cloud Martial Plaque displaying Crossed
# Jade-Hilt Jian & Gold-Ring Broadsword (ZERO text!).
# ===========================================================================


def _draw_carved_rosewood_gold_cloud_plaque(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    foliage = pal.ramp("foliage")
    teal = pal.ramp("teal")
    kuro = pal.ramp("kuro")
    white = pal.ramp("white")

    # 1. Top Gilded Lotus Wall-Peg & Braided Crimson Silk Hanging Cords (`x=24..39, y=0..5`)
    cv.rect(30, 0, 33, 2, dwood[0])
    cv.hline(31, 32, 0, white[6])
    cv.hline(31, 32, 1, orange[5])
    # Left & right diagonal crimson braided hanging cords down to plaque brass rings
    cv.line(30, 1, 24, 5, red[4])
    cv.line(30, 2, 25, 5, maple[1])
    cv.line(33, 1, 39, 5, red[4])
    cv.line(33, 2, 38, 5, maple[1])
    cv.px(24, 5, orange[5])
    cv.px(39, 5, orange[5])

    # 2. Crisp Wall Cast Drop-Shadow (`1-2px` bottom-right offset behind cusped plaque, NO floor shadow!)
    shadow_pts = [(12, 7), (54, 7), (58, 11), (58, 23), (54, 27), (12, 27), (9, 23), (9, 11)]
    cv.fill_polygon(shadow_pts, lambda _x, _y: kuro[0])

    # 3. 3/4 Beveled Cusped Jiangnan Rosewood & Gold-Cloud Plaque (`x=7..56, y=5..25`)
    plaque_pts = [(11, 5), (52, 5), (56, 9), (56, 21), (52, 25), (11, 25), (7, 21), (7, 9)]

    def _plaque_shader(x: int, y: int) -> RGBA:
        if y in (5, 25) or x in (7, 56):
            return dwood[0]
        # Generous 3/4 sunlit top thickness bevel (`y=6..7`) so plaque reads 3D on wall!
        if y == 6:
            return aka[5] if x < 44 else aka[4]
        if y == 7:
            return aka[3]
        if y == 24 or x == 55:
            return dwood[1]
        # Inner gilded key-fret / cloud border rail (`x=10..53, y=8..22` perimeter)
        if (y in (8, 22) and 10 <= x <= 53) or (x in (10, 53) and 8 <= y <= 22):
            return orange[5] if ((x + y) % 3 != 0 and y < 18) else orange[3]
        # Rich dark rosewood recessed field with subtle horizontal burl grain
        grain = _hnoise(x // 2, y, 88)
        if y in (12, 18) and grain > 110:
            return dwood[1]
        return aka[1] if (x < 34 and grain > 150) else dwood[2]

    cv.fill_polygon(plaque_pts, _plaque_shader)

    # 4. Inlaid Golden Ruyi-Cloud Corner Scrolls (`금운문` — pure cloud spirals, ZERO text!)
    for cx0, cy0, sx_d, sy_d in ((12, 10, 1, 1), (51, 10, -1, 1), (12, 20, 1, -1), (51, 20, -1, -1)):
        cloud_offsets = [
            (0, 0, orange[5]), (sx_d, 0, orange[5]), (sx_d * 2, 0, orange[4]),
            (sx_d * 3, sy_d, cha[7]), (sx_d * 2, sy_d * 2, orange[4]),
            (0, sy_d, orange[4]), (0, sy_d * 2, cha[6]),
        ]
        for dx, dy, c_col in cloud_offsets:
            cv.px(cx0 + dx, cy0 + dy, c_col)

    # 5. Central Jade & Gold Lotus Martial Medallion (`cx=31.5, cy=15.0` — purely geometric!)
    cv.fill_ellipse(31.5, 15.0, 5.2, 4.6, lambda _x, _y, nx, ny: (
        dwood[0] if math.hypot(nx, ny) > 0.86 else (
            orange[5] if math.hypot(nx, ny) > 0.64 else (
                foliage[5] if (nx + ny < 0.0) else teal[4]
            )
        )
    ))


def _draw_crossed_jian_and_nine_ring_broadsword(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")
    foliage = pal.ramp("foliage")
    teal = pal.ramp("teal")
    red = pal.ramp("red")
    maple = pal.ramp("maple")

    # =========================================================================
    # Blade 1 (Underneath at center): Noble Jade-Hilt Straight Jian (`비취 장검`)
    # Runs diagonally from Bottom-Left Hilt (8, 25) -> Top-Right Tip (59, 3)
    # =========================================================================
    # Double-edged straight mirror-steel Jian blade (`step 0..42`: x=16..59, y=21..3)
    for s in range(44):
        t = s / 43.0
        bx = int(round(16.0 + t * 43.0))
        by = int(round(21.0 - t * 18.0))
        if s >= 39:
            # Tapered diamond sword point at upper-right (`x=55..59, y=3..5`) with crisp steel[1] edge!
            cv.px(bx, by - 1, steel[1], only_empty=True)
            cv.px(bx + 1, by, steel[1], only_empty=True)
            cv.px(bx, by, white[6])
            cv.px(bx, by + 1, kuro[0])
        else:
            cv.px(bx, by - 1, kuro[0])
            cv.px(bx, by, white[6])          # sunlit upper bevel & central fuller ridge!
            cv.px(bx, by + 1, steel[5] if s < 30 else cwhite[5])
            cv.px(bx, by + 2, kuro[0])

    # Winged Emerald-Jade & Gold Jian Crossguard (`검격`, centered at x=15, y=21)
    guard_px = [
        (13, 18, orange[5]), (14, 19, foliage[6]), (14, 20, foliage[5]),
        (15, 20, white[6]), (15, 21, orange[5]), (16, 21, foliage[5]),
        (16, 22, foliage[4]), (17, 23, orange[5]), (17, 24, orange[3]),
    ]
    for gx, gy, gcol in guard_px:
        cv.px(gx - 1, gy + 1, dwood[0], only_empty=True)
        cv.px(gx, gy, gcol)

    # Jade-and-Silk Wrapped Jian Grip (`x=9..14, y=22..25`) + Emerald Jade Pommel & Flowing Tassel!
    for s in range(6):
        hx = 14 - s
        hy = 22 + (s * 3) // 5
        cv.px(hx, hy - 1, dwood[0])
        cv.px(hx, hy, teal[5] if (s % 2 == 0) else orange[4])
        cv.px(hx, hy + 1, dwood[0])
    # Jade disc pommel at `(7..8, 25..26)` + celadon-and-crimson Jian tassel (`검수`, y=26..30)
    cv.rect(6, 24, 8, 26, foliage[0])
    cv.px(7, 25, foliage[6])
    cv.px(6, 25, orange[5])
    cv.line(6, 26, 4, 29, red[4])
    cv.line(5, 28, 3, 30, red[5])
    cv.px(6, 29, teal[5])

    # =========================================================================
    # Blade 2 (Crossing ON TOP at center!): Nine-Ring Gold-Spine Broadsword (`구환금배도`)
    # Runs diagonally from Bottom-Right Ring-Hilt (56, 26) -> Top-Left Heavy Peak (4, 2)
    # =========================================================================
    # Heavy single-edged curved sabre blade broadening dramatically toward top-left cleaver tip!
    for s in range(43):
        t = s / 42.0
        bx = int(round(46.0 - t * 42.0))
        # Slight upward scimitar flare near the heavy broadsword tip (`t > 0.65`)
        flare = int(round(1.8 * (t - 0.55) * 2.2)) if t > 0.55 else 0
        by = int(round(20.0 - t * 16.5 - flare))
        width_px = 3 if t < 0.45 else (4 if t < 0.82 else max(2, 5 - int((t - 0.82) * 14)))

        # Crisp dark steel contour above golden spine & below cutting belly
        cv.px(bx, by - 2, kuro[0])
        # Heavy Gilded Back-Spine (`금배`) along upper edge!
        cv.px(bx, by - 1, orange[5] if (s % 5 != 0) else cha[7])
        # Fuller groove & broad steel flat
        for dy in range(width_px - 1):
            if dy == width_px - 2:
                # Razor-bright honed lower cutting edge (`칼날`)!
                cv.px(bx, by + dy, white[6] if s % 7 != 0 else cwhite[5])
            else:
                cv.px(bx, by + dy, steel[4] if dy == 0 else steel[5])
        cv.px(bx, by + width_px - 1, kuro[0])

    # 5 Gleaming Golden Spine-Rings (`금환`) Hooked Along the Broadsword's Top Spine!
    for s_ring in (10, 17, 24, 31, 37):
        t = s_ring / 42.0
        rx = int(round(46.0 - t * 42.0))
        flare = int(round(1.8 * (t - 0.55) * 2.2)) if t > 0.55 else 0
        ry = int(round(20.0 - t * 16.5 - flare)) - 2
        cv.px(rx, ry, white[6])
        cv.px(rx + 1, ry - 1, orange[5])
        cv.px(rx + 1, ry, orange[4])

    # Gilded Brass S-Curved Dragon Guard (`도코`, centered at x=47, y=21)
    s_guard = [
        (49, 18, orange[5]), (48, 19, cha[7]), (48, 20, orange[5]),
        (47, 20, white[6]), (47, 21, orange[5]), (46, 22, orange[4]),
        (45, 23, orange[5]), (45, 24, cha[5]),
    ]
    for gx, gy, gcol in s_guard:
        cv.px(gx + 1, gy + 1, dwood[0], only_empty=True)
        cv.px(gx, gy, gcol)

    # Crimson-Cord Two-Handed Sabre Grip (`x=49..55, y=21..25`) + Iconic Golden Ring Pommel (`환두`)!
    for s in range(7):
        hx = 49 + s
        hy = 21 + (s * 3) // 6
        cv.px(hx, hy - 1, dwood[0])
        cv.px(hx, hy, red[4] if (s % 2 == 0) else dwood[3])
        cv.px(hx, hy + 1, maple[1])
        cv.px(hx, hy + 2, dwood[0])

    # Open Golden Ring Pommel (`x=56..60, y=24..28`) + Streaming Crimson Silk Ribbon (`도수`)!
    ring_pommel = [
        (56, 24, orange[5]), (57, 24, white[6]), (58, 24, orange[5]),
        (59, 25, orange[4]), (59, 26, cha[6]), (58, 27, orange[4]),
        (57, 27, orange[5]), (56, 26, orange[4]),
    ]
    for px_r, py_r, rcol in ring_pommel:
        cv.px(px_r + 1, py_r + 1, kuro[0], only_empty=True)
        cv.px(px_r, py_r, rcol)
    # Flowing crimson silk sabre cloth streaming from the ring pommel (`x=58..61, y=27..30`)
    cv.line(58, 27, 61, 29, red[5])
    cv.line(57, 28, 60, 30, red[4])
    cv.px(56, 29, maple[3])

    # Two Polished Brass Sword-Cradle Hooks Projecting from Plaque Holding Both Crossed Blades!
    for hx, hy in ((22, 18), (41, 18)):
        cv.px(hx, hy, orange[5])
        cv.px(hx, hy + 1, cha[6])
        cv.px(hx, hy + 2, dwood[0])


def build_crossed_swords_plaque_hang(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_carved_rosewood_gold_cloud_plaque(cv, pal)
    _draw_crossed_jian_and_nine_ring_broadsword(cv, pal)
    return cv.to_image()


# ===========================================================================
# Staging, Mechanical Palette/Alpha Verification & CLI Entrypoint
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("mu-f18-in-silk-embroidery-frame.png", (64, 48), build_silk_embroidery_frame),
    ("mu-f18-in-medicinal-herb-bath-tub.png", (48, 48), build_medicinal_herb_bath_tub),
    ("mu-f18-in-eighteen-arms-polearm-rack.png", (64, 48), build_eighteen_arms_polearm_rack),
    ("mu-f18-in-porcelain-washstand-mirror.png", (48, 48), build_porcelain_washstand_mirror),
    ("mu-f18-in-ironwood-secret-coffer.png", (48, 32), build_ironwood_secret_coffer),
    ("mu-f18-in-crossed-swords-plaque-hang.png", (64, 32), build_crossed_swords_plaque_hang),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f55_murim_interiors_d_") as tmp:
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
            print(f"F55 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F55 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F55 Murim-Wuxia Indoor Silk, Bath & Vault Furniture D (6 PNGs)"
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
