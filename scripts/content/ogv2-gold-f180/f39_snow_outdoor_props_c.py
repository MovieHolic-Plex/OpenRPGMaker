#!/usr/bin/env python3
"""F39 — Authentic object-gen-v2 Gold Standard Snow-North Outdoor Camp, Quarry & Watch Props C.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `snow-north`:
  1. sn-f18-prop-war-horn-signal-platform.png (3x4 = 48x64px, type: "prop")
     Snow-Dusted Timber Watch Platform mounting a giant curved bronze-banded
     ivory Gjallarhorn war-horn on trestle.
  2. sn-f18-prop-ice-block-cutting-sled.png   (4x2 = 64x32px, type: "prop")
     Glacial Ice-Harvesting Timber Skid stacked with cut translucent blue-white
     ice blocks, two-man ice saw & tongs.
  3. sn-f18-prop-mead-barrel-pyramid.png      (3x2 = 48x32px, type: "prop")
     Snow-Topped Pyramid of Iron-Hooped Nordic Oak Mead Casks with brass spigot
     & ceramic jug.
  4. sn-f18-prop-husky-feeding-trough.png     (3x2 = 48x32px, type: "prop")
     Spruce Sled-Dog Kennel Trough with salmon cuts, water pail & leather dog
     harnesses hung on snow-capped post.
  5. sn-f18-prop-snow-barricade-cheval.png    (4x2 = 64x32px, type: "prop")
     Crossed Iron-Shod Spruce Cheval-de-Frise Spike Barricade banked in drifted
     snow & round iron boss shield.
  6. sn-f18-prop-viking-burial-cairn.png      (3x3 = 48x48px, type: "prop")
     Snow-Mantled Fjord Stone Warrior Cairn planted with an upright runed
     broadsword, winged helm & frost flowers.

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/snow-north.json`
    (pv=0, av=0, #000000=0).
  - Crisp pure arctic snow white (`white` + `coolwhite` + icy `glass`/`blue`
    recesses — ZERO yellow cast on snow!).
  - Zero text/letters anywhere (pure geometric frost incisions & Nordic motifs).
  - Material-colored [0] ramp contours (`wood[0]`, `darkwood[0]`, `stone[0]`,
    `steel[0]`, `kuro[0]`, `cha[0]`, `glass[0]`, `white[0]`).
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
DEFAULT_META_PATH = REPO_ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "meta_f39.json"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


# ===========================================================================
# Locked Palette Bank & Binary-Alpha 3/4 Pixel Canvas
# ===========================================================================


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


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
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp binary-alpha 3/4 Nordic helpers."""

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
        for y in range(y0, y1 + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def cast_ground_shadow(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        core_col: RGBA,
        penumbra_col: RGBA,
    ) -> None:
        """2-tone cool slate ground contact shadow placed strictly onto empty pixels."""
        def _sh(_x: int, _y: int, nx: float, ny: float) -> RGBA | None:
            d = math.hypot(nx, ny)
            if d <= 0.68:
                return core_col
            if d <= 1.0:
                return penumbra_col
            return None

        self.fill_ellipse(cx, cy, rx, ry, _sh, only_empty=True)

    def snow_mound(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        white_r: list[RGBA],
        cool_r: list[RGBA],
        *,
        seed: int = 1,
        outline_bottom: bool = True,
    ) -> None:
        """Crisp pure-white Nordic snowdrift pillow (ZERO yellow cast!)."""
        def _sn(x: int, y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            n = (_hnoise(x, y, seed) % 3) - 1
            if d > 0.84:
                if ny > 0.25 and outline_bottom:
                    return cool_r[0]
                return cool_r[1] if ny > 0.0 else white_r[4]
            lit = -0.55 * nx - 0.72 * ny + 0.08 * n
            if lit > 0.24:
                return white_r[6]
            if lit > -0.04:
                return white_r[5]
            if lit > -0.28:
                return cool_r[4]
            return cool_r[2]

        self.fill_ellipse(cx, cy, rx, ry, _sn)

    def fjord_cobble_34(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        stone_r: list[RGBA],
        *,
        snow_top: list[RGBA] | None = None,
        seed: int = 7,
    ) -> None:
        """Faceted 3/4 fjord granite boulder/cobble with optional pure-white snow cap."""
        def _st(x: int, y: int, nx: float, ny: float) -> RGBA:
            d = math.hypot(nx, ny)
            jitter = ((_hnoise(x, y, seed) % 5) - 2) * 0.05
            if d > 0.82:
                return stone_r[0]
            lit = -0.52 * nx - 0.70 * ny + jitter
            if snow_top is not None and ny < -0.14 + 0.12 * math.sin(x * 0.9 + seed):
                return snow_top[6] if lit > 0.22 else (snow_top[5] if lit > -0.05 else snow_top[3])
            if lit > 0.34:
                return stone_r[5]
            if lit > 0.10:
                return stone_r[4]
            if lit > -0.16:
                return stone_r[3]
            if lit > -0.38:
                return stone_r[2]
            return stone_r[1]

        self.fill_ellipse(cx, cy, rx, ry, _st)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. sn-f18-prop-war-horn-signal-platform.png (3x4 tiles = 48x64px)
#    Snow-Dusted Timber Watch Platform mounting a giant curved bronze-banded
#    ivory Gjallarhorn war-horn on trestle.
# ===========================================================================


def _draw_watch_platform_substructure(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    stone = pal.ramp("stone")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")
    pave = pal.ramp("pavement")
    glass = pal.ramp("glass")
    orange = pal.ramp("orange")
    cha = pal.ramp("cha")

    # 1) Ground contact shadows & drifted snow base pad (y=52..62)
    cv.cast_ground_shadow(24.0, 58.0, 20.5, 4.5, pave[1], cool[0])
    cv.snow_mound(10.0, 58.0, 6.2, 2.7, white, cool, seed=11)
    cv.snow_mound(38.0, 58.2, 6.4, 2.7, white, cool, seed=12)
    cv.snow_mound(24.0, 60.0, 8.2, 2.3, white, cool, seed=13)

    # 2) Rear support posts & X-cross bracing in shadow (y=41..55)
    for rx0 in (11, 33):
        cv.rect(rx0, 41, rx0 + 3, 54, dwood[0])
        cv.rect(rx0 + 1, 42, rx0 + 2, 53, dwood[2])
        cv.fjord_cobble_34(rx0 + 1.5, 55.0, 3.0, 1.8, stone, seed=rx0)
    for step in range(18):
        by1 = 42 + (step * 11) // 18
        for bx, col in ((13 + step, dwood[2]), (32 - step, dwood[1])):
            cv.px(bx, by1, col)
            cv.px(bx, by1 + 1, dwood[0])

    # 3) Front granite plinth footings & heavy squared Nordic spruce corner posts (y=42..58)
    for px0 in (6, 37):
        cv.fjord_cobble_34(px0 + 2.0, 57.2, 3.8, 2.2, stone, snow_top=white, seed=px0 + 3)
        cv.rect(px0, 42, px0 + 4, 56, wood[0])
        for dx, wc in ((1, wood[4]), (2, wood[3]), (3, wood[1])):
            cv.vline(px0 + dx, 42, 55, wc)
        for hy in (46, 54):
            cv.hline(px0, px0 + 4, hy, steel[1])
            cv.px(px0 + 2, hy, steel[5])

    # Side X-braces & hanging signal lantern on right front post
    for x0, x1, col in ((10, 18, wood[3]), (37, 29, wood[2])):
        cv.line(x0, 44, x1, 54, col)
        cv.line(x0, 45, x1, 55, wood[0])
    cv.hline(41, 43, 45, steel[2])
    cv.rect(42, 46, 44, 51, cha[0])
    cv.vline(43, 47, 49, orange[5])

    # 4) Front sloped timber access ladder with snow-dusted rungs (x=18..29, y=43..60)
    for s in range(17):
        ly, lx_l, lx_r = 43 + s, 19 - (s // 7), 28 + (s // 7)
        cv.rect(lx_l - 1, ly, lx_l + 2, ly, wood[0])
        cv.hline(lx_l, lx_l + 1, ly, wood[4] if s % 3 else wood[3])
        cv.rect(lx_r - 2, ly, lx_r + 1, ly, wood[0])
        cv.hline(lx_r - 1, lx_r, ly, wood[3])
    for ry in (46, 50, 54, 58):
        sl, sr = 20 - ((ry - 43) // 7), 27 + ((ry - 43) // 7)
        cv.hline(sl, sr, ry - 1, cedar[4])
        cv.hline(sl, sr, ry, wood[2])
        cv.hline(sl, sr, ry + 1, wood[0])
        cv.hline(sl, sl + 3, ry - 1, white[6])
        cv.px(sl + 4, ry - 1, cool[4])

    # 5) Generous 3/4 Elevated Watch Deck Top Plane (x=4..43, y=29..44)
    # Outer deck perimeter frame
    cv.rect(4, 29, 43, 43, wood[0])
    # 5 horizontal spruce planks across the 3/4 top deck (y=30..40)
    plank_ys = [(30, 31), (32, 33), (34, 35), (36, 37), (38, 40)]
    for idx, (py0, py1) in enumerate(plank_ys):
        base_tone = wood[4] if idx % 2 == 0 else cedar[3]
        mid_tone = wood[3] if idx % 2 == 0 else wood[2]
        for y in range(py0, py1 + 1):
            for x in range(5, 43):
                n = _hnoise(x, y, 31 + idx)
                col = base_tone if (x < 28 and n > 70) else mid_tone
                if n > 220:
                    col = cedar[4]
                cv.px(x, y, col)
        if py1 < 40:
            cv.hline(5, 42, py1 + 1, dwood[1])
        # Plank butt-joint seams & iron nail dots
        joint_x = 14 + (idx * 7) % 20
        cv.vline(joint_x, py0, py1, dwood[1])
        cv.px(joint_x - 1, py0, steel[3])
        cv.px(joint_x + 1, py0, steel[2])

    # Front vertical joist fascia beam (y=41..43) with forged iron corner straps
    cv.rect(4, 41, 43, 43, wood[0])
    cv.hline(5, 42, 41, wood[3])
    cv.hline(5, 42, 42, wood[1])
    for strap_x in (5, 16, 31, 40):
        cv.rect(strap_x, 40, strap_x + 2, 43, steel[1])
        cv.px(strap_x + 1, 41, steel[5])
        cv.px(strap_x + 1, 42, steel[3])

    # Low 3/4 Nordic corner curb parapets on deck (left, right, rear-left, rear-right)
    for cx0, cx1 in ((4, 11), (36, 43)):
        cv.rect(cx0, 27, cx1, 30, wood[0])
        cv.hline(cx0 + 1, cx1 - 1, 28, cedar[4])
        cv.hline(cx0 + 1, cx1 - 1, 29, wood[2])
    # Side curb rails running front-to-back (x=4..6 and x=41..43, y=28..40)
    for sx0 in (4, 41):
        cv.rect(sx0, 28, sx0 + 2, 40, wood[0])
        cv.vline(sx0 + 1, 29, 39, cedar[4] if sx0 == 4 else wood[3])

    # Crisp pure-white snowdrifts banked onto platform corners & icicles on front fascia!
    cv.snow_mound(9.5, 30.5, 5.2, 2.6, white, cool, seed=21)
    cv.snow_mound(38.0, 30.8, 4.8, 2.4, white, cool, seed=22)
    cv.snow_mound(8.5, 38.8, 4.2, 2.0, white, cool, seed=23)
    cv.snow_mound(38.5, 39.0, 4.0, 1.9, white, cool, seed=24)
    # Tiny crisp icicles hanging under front fascia (avoid ladder center x=19..28)
    for ix, ilen in ((7, 3), (10, 2), (13, 4), (33, 3), (36, 4), (40, 2)):
        for dy in range(ilen):
            cv.px(ix, 44 + dy, white[6] if dy == 0 else (glass[6] if dy < ilen - 1 else glass[4]))


def _draw_gjallarhorn_and_trestle(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    steel = pal.ramp("steel")
    cream = pal.ramp("cream")
    kinari = pal.ramp("kinari")
    straw = pal.ramp("straw")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")

    # 1) Carved Oak Y-Trestle Cradle mounted center-deck (x=15..31, y=22..37)
    # Shadow of trestle on planks
    cv.hline(16, 31, 37, dwood[0])
    cv.hline(17, 30, 36, dwood[1])
    # Left & right splayed cradle uprights
    for leg_x, top_x in ((16, 19), (29, 26)):
        for s in range(13):
            ly = 36 - s
            lx = leg_x + (s * (top_x - leg_x)) // 12
            cv.rect(lx - 1, ly, lx + 2, ly, wood[0])
            cv.px(lx, ly, wood[4])
            cv.px(lx + 1, ly, wood[2])
    # Horizontal cross-stretcher & iron cradle saddle
    cv.rect(17, 31, 29, 33, wood[0])
    cv.hline(18, 28, 32, wood[3])
    cv.rect(19, 25, 27, 29, steel[0])
    cv.hline(20, 26, 26, steel[3])
    cv.hline(20, 26, 27, steel[2])

    # Wooden horn-striker mallet resting against trestle base (x=13..16, y=32..37)
    cv.line(13, 32, 15, 36, wood[4])
    cv.rect(11, 31, 14, 33, cha[2])
    cv.px(12, 32, cha[5])

    # 2) Giant Sweeping Curved Ivory Gjallarhorn War-Horn (x=5..46, y=3..29 — zero edge clip!)
    stations: list[tuple[float, float, float, float]] = []
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        if t < 0.45:
            u = t / 0.45
            cx = 7.0 + u * 16.0
            cy = 21.5 + math.sin(u * math.pi * 0.85) * 5.0
        else:
            u = (t - 0.45) / 0.55
            cx = 23.0 + (u ** 0.88) * 15.2
            cy = 23.6 - (u ** 1.25) * 14.4
        rad = 1.60 + 1.95 * (t ** 1.2) + 3.25 * (t ** 3.2)
        stations.append((t, cx, cy, rad))

    # Pass A: Outer dark ivory/bronze contour shell (`wood[0]`)
    for _t, cx, cy, rad in stations:
        r_out = rad + 1.05
        for y in range(max(0, int(cx - cx + cy - r_out - 1)), min(cv.h - 1, int(cy + r_out + 1)) + 1):
            for x in range(max(0, int(cx - r_out - 1)), min(cv.w - 1, int(cx + r_out + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r_out * r_out:
                    cv.px(x, y, wood[0])

    # Pass B: Sculpted whale/mammoth ivory body + 4 embossed burnished bronze bands!
    band_ranges = [(0.00, 0.09), (0.27, 0.34), (0.51, 0.59), (0.77, 0.85)]
    for t, cx, cy, rad in stations:
        is_bronze = any(b0 <= t <= b1 for b0, b1 in band_ranges)
        for y in range(max(0, int(cy - rad - 1)), min(cv.h - 1, int(cy + rad + 1)) + 1):
            for x in range(max(0, int(cx - rad - 1)), min(cv.w - 1, int(cx + rad + 1)) + 1):
                dx, dy = x - cx, y - cy
                if dx * dx + dy * dy <= rad * rad:
                    shade = (-0.45 * dx - 0.82 * dy) / max(1.2, rad)
                    if is_bronze:
                        col = (
                            orange[5] if shade > 0.42 else
                            cha[6] if shade > 0.14 else
                            cha[5] if shade > -0.18 else
                            cha[3] if shade > -0.45 else cha[2]
                        )
                    else:
                        rib = int(t * 26) % 4 == 0
                        col = (
                            cream[6] if shade > 0.45 else
                            (straw[5] if rib else cream[5]) if shade > 0.15 else
                            (straw[4] if rib else kinari[4]) if shade > -0.16 else
                            (straw[3] if rib else kinari[2]) if shade > -0.44 else straw[2]
                        )
                    cv.px(x, y, col)

    # Pass C: Flared 3/4 Open Bronze-Rimmed Bell Throat at Upper-Right (`cx=38.6, cy=9.6`)
    def _bell_mouth(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.86:
            return cha[0]
        if d > 0.66:
            return orange[5] if (nx + ny) < -0.15 else (cha[6] if ny < 0.25 else cha[3])
        return (cha[2] if (nx + ny) > 0.2 else cha[1]) if d > 0.42 else cha[0]

    cv.fill_ellipse(38.6, 9.6, 4.9, 6.4, _bell_mouth)

    # Pass D: Left Bronze Mouthpiece Cup, Iron Sling Chain, Clamp Strap & Pure Snow Cap!
    cv.rect(5, 20, 7, 23, cha[0])
    cv.px(6, 21, orange[5])
    cv.px(6, 22, cha[5])
    for cx_ch, cy_ch in ((16, 27), (17, 28), (18, 29), (26, 28), (27, 27)):
        cv.px(cx_ch, cy_ch, steel[4])
    for sy in range(21, 29):
        cv.px(23, sy, steel[4] if sy < 25 else steel[2])
        cv.px(24, sy, steel[1])
    cv.px(23, 22, white[6])
    cv.snow_mound(36.2, 3.8, 3.5, 1.5, white, cool, seed=41, outline_bottom=False)
    cv.px(34, 4, white[6])
    cv.px(38, 3, white[6])


def build_war_horn_signal_platform(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_watch_platform_substructure(cv, pal)
    _draw_gjallarhorn_and_trestle(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. sn-f18-prop-ice-block-cutting-sled.png (4x2 tiles = 64x32px)
#    Glacial Ice-Harvesting Timber Skid stacked with cut translucent blue-white
#    ice blocks, two-man ice saw & tongs.
# ===========================================================================


def _draw_glacial_ice_block_34(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    seed: int = 1,
) -> None:
    """Sculpt a translucent 3/4 cut quarry ice block with internal cyan glints & bevels."""
    glass = pal.ramp("glass")
    blue = pal.ramp("blue")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")

    x1 = x0 + w - 1
    ymid = y0 + top_h
    y1 = ymid + front_h - 1

    # Outer icy contour (`glass[1]` on shaded bottom/right, `glass[2]` on top/left — zero harsh black!)
    cv.rect(x0, y0, x1, y1, glass[1])
    cv.hline(x0 + 1, x1 - 1, y0, blue[3])
    cv.vline(x0, y0 + 1, y1 - 1, glass[2])

    # 3/4 Top Plane (`y0+1 .. ymid-1`): crisp frosted blue-white quarry cut top
    for y in range(y0 + 1, ymid):
        for x in range(x0 + 1, x1):
            n = _hnoise(x, y, seed)
            if y == y0 + 1 or x == x0 + 1:
                col = white[6]
            elif (x + y * 2) % 7 == 0:
                col = glass[6]
            elif n > 175:
                col = white[5]
            elif n > 80:
                col = cool[5]
            else:
                col = cool[4]
            cv.px(x, y, col)

    # Specular razor highlight along the 3/4 front-top bevel lip (`y = ymid`)
    cv.hline(x0 + 1, x1 - 1, ymid, white[6])
    cv.px(x1 - 1, ymid, glass[6])

    # Vertical Translucent Glacial Front Face (`ymid+1 .. y1-1`)
    for y in range(ymid + 1, y1):
        fy = (y - (ymid + 1)) / max(1, front_h - 2)
        for x in range(x0 + 1, x1):
            fx = (x - (x0 + 1)) / max(1, w - 2)
            # Diagonal internal crystal refraction planes
            diag = (x - x0) + (y - ymid) * 2 + (seed % 3)
            if diag % 9 in (0, 1):
                col = glass[6] if fy < 0.55 else glass[5]
            elif fx < 0.25 and fy < 0.55:
                col = glass[5]
            elif fy < 0.42:
                col = glass[4]
            elif fy < 0.78:
                col = blue[3] if (x + seed) % 4 == 0 else glass[3]
            else:
                col = glass[2]
            cv.px(x, y, col)

    # Crisp saw-kerf vertical quarry score marks & corner frost sparkle
    kerf_x = x0 + w // 2
    for ky in range(ymid + 1, y1 - 1, 2):
        cv.px(kerf_x, ky, cool[5])
    cv.px(x0 + 2, ymid + 1, white[6])
    cv.px(x1 - 2, y1 - 1, glass[4])


def _draw_ice_harvest_sled_and_cargo(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    earth = pal.ramp("earth")
    cha = pal.ramp("cha")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")
    pave = pal.ramp("pavement")

    # 1) Ground snow runner tracks & 2-tone contact shadow (`y=22..30`)
    cv.cast_ground_shadow(31.0, 27.2, 27.5, 3.6, pave[1], cool[0])
    cv.snow_mound(8.0, 27.5, 5.0, 2.0, white, cool, seed=51)
    cv.snow_mound(54.5, 27.5, 5.2, 2.0, white, cool, seed=52)

    # 2) Rear Sled Runner (peeking in 3/4 upper-back depth, `y=20..24, x=7..56`)
    cv.hline(8, 51, 22, dwood[1])
    cv.hline(8, 52, 23, steel[1])
    # Rear upturned runner prow at right (`x=51..56, y=17..22`)
    for i, (rx, ry) in enumerate(((52, 22), (53, 21), (54, 20), (55, 19), (55, 18))):
        cv.px(rx, ry, dwood[2] if i < 3 else wood[3])
        cv.px(rx + 1, ry, steel[2])

    # 3) 3/4 Slatted Spruce Skid Bed (`x=5..53, y=16..22`)
    cv.rect(5, 16, 52, 22, wood[0])
    # Top 3/4 cross-slats (`y=17..20`)
    for sx in range(6, 51, 4):
        cv.rect(sx, 17, min(51, sx + 2), 20, cedar[3] if (sx // 4) % 2 == 0 else wood[4])
        if sx + 3 <= 51:
            cv.vline(sx + 3, 17, 20, dwood[1])
    # Front horizontal side-rail beam (`y=20..22, x=5..52`)
    cv.hline(6, 51, 20, wood[4])
    cv.hline(6, 51, 21, wood[2])
    cv.hline(6, 52, 22, wood[0])
    # Timber chock cleats at left & right ends of bed
    cv.rect(6, 14, 8, 19, wood[0])
    cv.px(7, 15, cedar[4])
    cv.px(7, 16, wood[3])
    cv.rect(49, 15, 51, 20, wood[0])
    cv.px(50, 16, cedar[4])
    cv.px(50, 17, wood[3])

    # 4) Front Iron-Shod Timber Sled Runner & Stanchion Knees (`x=4..59, y=19..29`)
    # 3 short sturdy timber knees + iron brackets connecting runner to bed
    for kx in (11, 27, 43):
        cv.rect(kx, 22, kx + 3, 26, wood[0])
        cv.vline(kx + 1, 22, 25, wood[3])
        cv.vline(kx + 2, 22, 25, wood[2])
        cv.px(kx + 1, 23, steel[4])
    # Heavy horizontal front runner beam + gleaming forged steel shoe underneath (`y=25..28`)
    cv.hline(5, 52, 25, wood[0])
    cv.hline(5, 52, 26, wood[3])
    cv.hline(6, 52, 27, steel[4])
    cv.hline(6, 53, 28, steel[1])
    # Curved front upturned runner prow (`x=52..58, y=19..27`)
    prow_pts = [(52, 26), (53, 26), (54, 25), (55, 24), (56, 23), (57, 22), (57, 20), (56, 19)]
    for px_i, py_i in prow_pts:
        cv.rect(px_i - 1, py_i - 1, px_i + 1, py_i + 1, wood[0])
    for px_i, py_i in prow_pts:
        cv.px(px_i, py_i, wood[4])
        cv.px(px_i + 1, py_i + 1, steel[4])
    # Coiled hemp hauling rope on prow crossbar (`x=54..61, y=23..28`)
    for rx, ry in ((55, 24), (56, 25), (58, 26), (59, 27), (60, 27), (59, 28), (57, 28)):
        cv.px(rx, ry, earth[3] if (rx + ry) % 2 == 0 else earth[1])
    cv.px(56, 24, earth[5])

    # Pure white snow powder resting on sled tail & front runner deck
    cv.snow_mound(8.0, 17.8, 2.8, 1.4, white, cool, seed=55, outline_bottom=False)
    cv.snow_mound(50.5, 18.8, 2.6, 1.3, white, cool, seed=56, outline_bottom=False)

    # 5) Stacked Translucent Blue-White Quarry Ice Blocks!
    # Bottom tier: 3 cut blocks side-by-side (`x=9..21`, `x=22..35`, `x=36..48`)
    _draw_glacial_ice_block_34(cv, pal, 9, 9, 13, 5, 6, seed=101)
    _draw_glacial_ice_block_34(cv, pal, 22, 9, 14, 5, 6, seed=102)
    _draw_glacial_ice_block_34(cv, pal, 36, 9, 13, 5, 6, seed=103)

    # Upper tier: 2 cut blocks stacked in 3/4 center-back (`x=14..27`, `x=28..41`)
    _draw_glacial_ice_block_34(cv, pal, 14, 2, 13, 4, 6, seed=104)
    _draw_glacial_ice_block_34(cv, pal, 28, 2, 13, 4, 6, seed=105)

    # 6) Wrought-Iron Scissor Ice Tongs Gripping Top-Left Ice Block (`x=16..25, y=1..9`)
    # Top iron lifting ring & central brass/steel pivot rivet
    cv.rect(19, 1, 22, 2, kuro[1])
    cv.px(20, 1, steel[4])
    cv.px(20, 4, cha[6])
    cv.px(21, 4, kuro[0])
    # Curved left & right claw arms clamping onto the ice block sides
    for lx, ly in ((19, 3), (18, 4), (16, 5), (15, 6), (15, 7), (16, 8)):
        cv.px(lx, ly, kuro[1])
        cv.px(lx, ly - 1, steel[4] if ly < 6 else kuro[2])
    for rx, ry in ((22, 3), (23, 4), (25, 5), (26, 6), (26, 7), (25, 8)):
        cv.px(rx, ry, kuro[1])
        cv.px(rx, ry - 1, steel[3])

    # 7) Leaning Two-Man Crosscut Steel Ice-Harvesting Saw (`x=32..51, y=7..28`)
    # Diagonal wide tempered-steel saw blade leaning from top-center `(35, 9)` to bottom-right `(49, 26)`
    for s in range(19):
        bx = 35 + (s * 14) // 18
        by = 9 + s
        # Blade width ~3px + serrated bottom quarry teeth!
        cv.px(bx, by - 2, steel[0])
        cv.px(bx, by - 1, white[5] if s % 5 == 1 else steel[6])
        cv.px(bx, by, steel[4])
        cv.px(bx - 1, by, steel[2])
        # Distinct alternating crosscut saw teeth along underside!
        if s % 2 == 0:
            cv.px(bx - 1, by + 1, steel[0])
            cv.px(bx - 2, by + 1, steel[5])
        else:
            cv.px(bx, by + 1, kuro[1])
    # Upper turned hardwood T-handle (`x=31..36, y=6..10`)
    cv.line(31, 9, 36, 6, wood[0])
    cv.line(32, 9, 36, 7, cha[5])
    cv.px(34, 8, cha[3])
    # Lower turned hardwood handle (`x=48..52, y=24..28`)
    cv.line(48, 28, 52, 25, wood[0])
    cv.line(49, 28, 52, 26, cha[5])


def build_ice_block_cutting_sled(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_ice_harvest_sled_and_cargo(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. sn-f18-prop-mead-barrel-pyramid.png (3x2 tiles = 48x32px)
#    Snow-Topped Pyramid of Iron-Hooped Nordic Oak Mead Casks with brass spigot
#    & ceramic jug.
# ===========================================================================


def _draw_horizontal_mead_cask_34(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    length: int,
    radius: float,
    *,
    has_spigot: bool = False,
    has_sun_brand: bool = False,
) -> None:
    """Draw a rich 3/4 horizontal Nordic oak mead cask (curved stave body + recessed circular front head)."""
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cha = pal.ramp("cha")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    orange = pal.ramp("orange")

    # Cask runs slightly back-left to front-right: rear stave body (`x0 .. x0+length-6`), front circular head on right-front!
    head_cx = x0 + length - 5.2
    head_cy = y0 + radius + 1.2
    head_rx = 4.6
    head_ry = radius

    # 1) Curved 3/4 Horizontal Oak Stave Cylinder Body (`s = 0 .. length-6`)
    body_steps = max(6, length - 5)
    hoop_s = {2, 3, body_steps - 4, body_steps - 3}
    for s in range(body_steps):
        u = s / max(1, body_steps - 1)
        # Slight bilge swell in middle of barrel
        swell = 1.0 + 0.13 * math.sin(u * math.pi)
        ry = radius * swell
        cx = x0 + 3.5 + s * 0.82
        cy = y0 + radius + 0.2 + u * 1.0
        is_hoop = s in hoop_s

        ya = max(0, int(math.floor(cy - ry - 1)))
        yb = min(cv.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(ya, yb + 1):
            ny = (y - cy) / max(0.5, ry)
            if abs(ny) > 1.08:
                continue
            half_x = 1.6
            for dx in (-1, 0, 1):
                px_x = int(round(cx)) + dx
                if abs(ny) > 0.88 or (s == 0 and dx == -1):
                    col = kuro[0] if is_hoop else dwood[0]
                elif is_hoop:
                    if ny < -0.45:
                        col = steel[5]
                    elif ny < 0.0:
                        col = steel[3]
                    elif ny < 0.45:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                else:
                    # Individual horizontal oak stave lines
                    stave_seam = int((ny + 1.0) * 4.5) != int((ny + 0.86) * 4.5)
                    if stave_seam:
                        col = dwood[2] if ny < 0.2 else dwood[1]
                    elif ny < -0.48:
                        col = cha[6]
                    elif ny < -0.10:
                        col = cha[5]
                    elif ny < 0.32:
                        col = cha[4]
                    elif ny < 0.68:
                        col = wood[2]
                    else:
                        col = dwood[2]
                if abs(dx) <= half_x:
                    cv.px(px_x, y, col)

        # Bright iron rivets along the two forged hoops
        if s in (2, body_steps - 3):
            cv.px(int(round(cx)), int(round(cy - ry * 0.45)), steel[6])
            cv.px(int(round(cx)), int(round(cy + ry * 0.20)), steel[4])

    # Top wooden bung stopper on bilge crown
    bung_x = int(round(x0 + 3.5 + (body_steps * 0.42) * 0.82))
    bung_y = int(round(y0 + 1))
    cv.px(bung_x, bung_y, dwood[1])
    cv.px(bung_x, bung_y - 1, cha[6])

    # 2) Recessed 3/4 Circular Front Oak Cask Head (`head_cx, head_cy`)
    def _head_shader(_x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.84:
            return dwood[0]
        if d > 0.67:
            # Bevelled oak chime rim
            return cha[6] if (nx + ny) < -0.1 else (cha[4] if ny < 0.3 else wood[2])
        if d > 0.56:
            # Recessed shadow groove inside chime
            return dwood[1]
        # Vertical head boards
        if y % 3 == 0:
            return wood[3]
        return cha[4] if ny < 0.1 else cha[3]

    cv.fill_ellipse(head_cx, head_cy, head_rx, head_ry, _head_shader)

    # Optional pure geometric sun-cross brand on right cask head (zero letters!)
    if has_sun_brand:
        bx, by = int(round(head_cx)), int(round(head_cy))
        cv.px(bx, by, dwood[1])
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(bx + dx, by + dy, wood[2])

    # Optional gleaming brass spigot tap + honey-mead droplet on left cask head!
    if has_spigot:
        sx = int(round(head_cx))
        sy = int(round(head_cy + 1))
        cv.rect(sx - 1, sy - 1, sx + 2, sy + 1, cha[1])
        cv.hline(sx, sx + 2, sy, orange[4])
        # Upright brass T-valve key
        cv.hline(sx, sx + 2, sy - 2, orange[5])
        cv.px(sx + 1, sy - 1, cha[6])
        # Downward nozzle + golden mead drop
        cv.px(sx + 2, sy + 1, cha[5])
        cv.px(sx + 2, sy + 2, orange[5])


def _draw_mead_pyramid_and_jug(cv: PixelCanvas, pal: PaletteBank) -> None:
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    stone = pal.ramp("stone")
    kinari = pal.ramp("kinari")
    tile = pal.ramp("tile")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")
    pave = pal.ramp("pavement")

    # 1) Ground shadow & timber barrel-skid chocks (`y=23..30`)
    cv.cast_ground_shadow(23.5, 27.5, 20.5, 3.5, pave[1], cool[0])
    # Heavy notched dark-spruce skid beams under bottom casks (`x=4..38, y=25..28`)
    cv.rect(4, 25, 37, 28, dwood[0])
    cv.hline(5, 36, 26, wood[3])
    cv.hline(5, 36, 27, dwood[2])
    # Wedge chocks at outer ends (`x=4..7` and `x=34..37`)
    for wx in (5, 20, 35):
        cv.rect(wx, 23, wx + 2, 26, dwood[0])
        cv.px(wx + 1, 24, wood[4])

    # Snowdrifts tucked around skid ends (`ZERO yellow!`)
    cv.snow_mound(5.5, 28.0, 4.0, 1.8, white, cool, seed=61)
    cv.snow_mound(21.0, 28.6, 5.2, 1.6, white, cool, seed=62)

    # 2) Bottom Pair of Large Iron-Hooped Nordic Oak Mead Casks (`y=13..26`)
    # Right-rear/right cask drawn first so left-front cask overlaps cleanly in 3/4 depth
    _draw_horizontal_mead_cask_34(cv, pal, 20, 13, 18, 5.8, has_sun_brand=True)
    _draw_horizontal_mead_cask_34(cv, pal, 4, 13, 18, 5.8, has_spigot=True)

    # Small wooden catch-cup / drip bowl on stone under the brass spigot (`x=17..21, y=26..29`)
    cv.rect(17, 26, 21, 29, dwood[0])
    cv.hline(18, 20, 27, orange[4])
    cv.hline(18, 20, 28, wood[3])

    # 3) Top Apex Oak Mead Cask Nestled on Saddle (`x=12..30, y=3..16`)
    _draw_horizontal_mead_cask_34(cv, pal, 12, 3, 18, 5.6)

    # 4) Thick Pure-White Snow Caps Draped Across Top Cask Crown & Lower Shoulders!
    cv.snow_mound(19.5, 4.0, 6.8, 2.3, white, cool, seed=65, outline_bottom=False)
    cv.snow_mound(15.0, 4.5, 3.8, 1.8, white, cool, seed=66, outline_bottom=False)
    # Snow pillows caught on the outer shoulders of the two lower casks
    cv.snow_mound(8.5, 13.8, 3.6, 1.6, white, cool, seed=67, outline_bottom=False)
    cv.snow_mound(31.5, 13.8, 3.4, 1.5, white, cool, seed=68, outline_bottom=False)
    # Crisp hanging snow-lip highlights
    for sx, sy in ((14, 6), (18, 6), (22, 6), (7, 15)):
        cv.px(sx, sy, cool[4])
        cv.px(sx, sy - 1, white[6])

    # 5) Plump Salt-Glazed Ceramic Mead Jug & Drinking Horn on Stone Slab (`x=36..45, y=17..29`)
    cv.fjord_cobble_34(40.5, 28.0, 5.0, 2.1, stone, seed=69)

    # Stoneware ceramic mead flagon (`cx=40.5, cy=23.5`)
    def _jug_body(_x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.83:
            return tile[0]
        # Cobalt-blue Nordic geometric band around belly (`y == 23, 24`)
        if y in (23, 24):
            return tile[5] if nx < -0.15 else (tile[3] if nx < 0.35 else tile[2])
        lit = -0.55 * nx - 0.55 * ny
        if lit > 0.28:
            return white[6]
        if lit > -0.05:
            return kinari[5]
        if lit > -0.32:
            return kinari[3]
        return kinari[1]

    cv.fill_ellipse(40.5, 23.8, 3.9, 4.2, _jug_body)
    # Narrow ceramic jug neck, lip, golden wax/cork & frothy mead bead (`y=17..20`)
    cv.rect(39, 18, 42, 20, tile[0])
    cv.hline(40, 41, 19, kinari[5])
    cv.hline(39, 42, 18, kinari[4])
    cv.hline(40, 41, 17, orange[4])
    cv.px(40, 17, orange[5])
    # Curved stoneware handle on right side (`x=43..45, y=19..24`)
    for hx, hy in ((43, 19), (44, 20), (44, 21), (44, 22), (43, 23)):
        cv.px(hx, hy, kinari[4] if hy < 22 else kinari[2])
        cv.px(hx + 1, hy, tile[0])


def build_mead_barrel_pyramid(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_mead_pyramid_and_jug(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. sn-f18-prop-husky-feeding-trough.png (3x2 tiles = 48x32px)
#    Spruce Sled-Dog Kennel Trough with salmon cuts, water pail & leather dog
#    harnesses hung on snow-capped post.
# ===========================================================================


def _draw_kennel_post_and_harnesses(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    soil = pal.ramp("soil")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    steel = pal.ramp("steel")
    stone = pal.ramp("stone")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")
    pave = pal.ramp("pavement")

    # Ground contact shadow across entire kennel ensemble (`x=3..45, y=24..30`)
    cv.cast_ground_shadow(24.5, 27.5, 20.5, 3.4, pave[1], cool[0])
    cv.snow_mound(8.5, 27.6, 5.2, 2.1, white, cool, seed=71)

    # Stone footing around hitching post base
    cv.fjord_cobble_34(8.5, 26.8, 4.2, 2.0, stone, snow_top=white, seed=72)

    # Tall Upright Squared Spruce Hitching Post (`x=6..11, y=3..26`)
    cv.rect(6, 3, 11, 26, wood[0])
    cv.vline(7, 4, 25, cedar[4])
    cv.vline(8, 4, 25, wood[4])
    cv.vline(9, 4, 25, wood[3])
    cv.vline(10, 4, 25, wood[2])
    # Horizontal timber peg crossbar (`x=3..14, y=7..9`)
    cv.rect(3, 7, 14, 9, wood[0])
    cv.hline(4, 13, 8, cedar[4])
    # Forged iron hitching ring on left side of post (`x=4..6, y=13..16`)
    cv.rect(4, 13, 6, 16, steel[0])
    cv.px(5, 14, steel[5])
    cv.px(4, 15, steel[3])

    # Plump Pure-White Snow Cap Crown on Hitching Post (`x=5..12, y=2..5`)
    cv.snow_mound(8.5, 3.3, 3.8, 1.9, white, cool, seed=73, outline_bottom=False)
    cv.px(6, 5, white[6])
    cv.px(11, 5, cool[4])

    # Hung Leather Sled-Dog Harnesses & Fleece Chest Pads (`x=3..14, y=8..24`)
    # Fleece-lined padded chest collar draped over pegs (`x=4..13, y=9..12`)
    cv.hline(5, 12, 9, white[5])
    cv.hline(4, 13, 10, soil[4])
    cv.hline(4, 13, 11, soil[2])
    # Twin vertical tanned-leather harness loops + cross chest straps (`y=11..23`)
    for lx in (5, 11):
        for ly in range(11, 22):
            cv.px(lx, ly, cha[5] if lx == 5 else soil[3])
            cv.px(lx + 1, ly, soil[1])
        # Bottom looped leather strap & tug cord
        cv.px(lx + 1, 22, soil[3])
        cv.px(lx, 23, dwood[1])
    # Diagonal X-back harness strap across post & gleaming brass O-ring buckles!
    cv.line(6, 12, 11, 18, cha[5])
    cv.line(11, 12, 6, 18, soil[4])
    for bx, by in ((6, 13), (11, 13), (8, 15), (6, 19), (11, 19)):
        cv.px(bx, by, orange[5])


def _draw_salmon_trough_and_water_pail(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    red = pal.ramp("red")
    aka = pal.ramp("aka")
    pink = pal.ramp("pink")
    cream = pal.ramp("cream")
    glass = pal.ramp("glass")
    blue = pal.ramp("blue")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")

    # 1) Splayed Spruce Trough End-Legs & Snow Tufts (`x=14..36, y=23..28`)
    for lx in (15, 33):
        cv.rect(lx, 23, lx + 3, 28, wood[0])
        cv.vline(lx + 1, 24, 27, wood[4])
        cv.vline(lx + 2, 24, 27, wood[2])
    cv.snow_mound(25.0, 28.2, 4.6, 1.5, white, cool, seed=75)

    # 2) 3/4 Open Spruce Feeding Trough Box (`x=13..37, y=13..25`)
    # Outer dark-spruce contour
    cv.rect(13, 13, 37, 25, wood[0])
    # Top 3/4 rim bevel (`y=14`, rear rim, and `x=14, 36` side rims)
    cv.hline(14, 36, 14, cedar[4])
    cv.vline(14, 14, 20, cedar[4])
    cv.vline(36, 14, 20, wood[3])
    # Deep damp timber interior cavity (`x=15..35, y=15..20`)
    cv.rect(15, 15, 35, 20, dwood[1])
    cv.hline(15, 35, 15, dwood[0])
    cv.hline(15, 35, 20, dwood[2])

    # 3) Fresh Nordic Salmon Cuts, Tail Fillets & Marrow Bone Inside Trough (`x=16..34, y=14..20`)
    # Salmon Cut 1 (left plump pink-red steak with white fat marbling & silver skin, `x=16..21, y=15..19`)
    cv.rect(16, 16, 21, 19, red[2])
    cv.hline(16, 20, 15, steel[4])          # silver-blue salmon skin back
    cv.rect(17, 16, 20, 18, red[4])
    cv.px(18, 16, white[6])                  # crisp white fat marbling stripe
    cv.px(19, 17, pink[4])
    cv.px(20, 16, red[5])
    cv.px(17, 18, aka[6])

    # Salmon Cut 2 (center-left overlapping thick fillet, `x=21..27, y=14..19`)
    cv.rect(21, 15, 27, 19, aka[2])
    cv.hline(22, 26, 14, steel[5])          # silver skin ridge peeking above rim
    cv.rect(22, 15, 26, 18, red[4])
    cv.px(23, 15, red[5])
    cv.px(24, 16, white[6])                  # fat stripe
    cv.px(25, 17, white[5])
    cv.px(22, 17, aka[6])
    cv.px(26, 16, pink[4])

    # White marrow bone tucked behind salmon (`x=27..30, y=14..16`)
    cv.hline(27, 30, 15, cream[6])
    cv.px(27, 14, cream[5])
    cv.px(30, 15, red[3])

    # Salmon Cut 3 + V-shaped tail fin (right side of trough, `x=28..35, y=15..19`)
    cv.rect(28, 16, 33, 19, red[2])
    cv.rect(28, 16, 32, 18, aka[5])
    cv.px(29, 16, white[6])
    cv.px(30, 17, red[5])
    cv.px(31, 16, pink[5])
    # Forked silver-slate salmon tail fin (`x=33..35, y=14..18`)
    cv.px(33, 16, steel[3])
    cv.px(34, 15, steel[5])
    cv.px(35, 14, steel[4])
    cv.px(34, 17, steel[4])
    cv.px(35, 18, steel[2])

    # 4) Front Bevelled Trough Wall (`y=20..25, x=13..37`) + Iron Corner Straps & Rear Snow Lip
    cv.hline(14, 36, 20, cedar[5])           # sunlit front trough lip
    cv.hline(14, 36, 21, wood[4])
    cv.hline(14, 36, 22, dwood[2])           # plank seam
    cv.hline(14, 36, 23, wood[3])
    cv.hline(14, 36, 24, wood[2])
    cv.hline(13, 37, 25, wood[0])
    for sx in (14, 35):
        cv.rect(sx, 20, sx + 1, 24, steel[1])
        cv.px(sx, 21, steel[5])
        cv.px(sx, 23, steel[4])
    # Pure white snow patch on rear-left trough rim
    cv.hline(14, 18, 13, white[6])
    cv.hline(15, 17, 14, cool[4])

    # 5) Iron-Hooped Spruce Water Pail with Icy Water Rim on Right (`x=37..45, y=17..28`)
    # Cylindrical stave bucket body (`x=38..44, y=20..28`)
    for y in range(20, 29):
        is_hoop = y in (22, 26)
        for x in range(38, 45):
            if x in (38, 44) or y == 28:
                col = steel[0] if is_hoop else wood[0]
            elif is_hoop:
                col = steel[5] if x == 39 else (steel[3] if x < 42 else steel[1])
            else:
                col = cedar[4] if x == 39 else (wood[4] if x == 40 else (wood[3] if x < 43 else wood[2]))
            cv.px(x, y, col)

    # 3/4 Open Circular Icy Water Top of Pail (`cx=41.0, cy=19.2`)
    def _pail_top(_x: int, _y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        if d > 0.80:
            return wood[0]
        if d > 0.58:
            return cedar[4] if ny < 0 else wood[3]
        # Broken white frost rim around clear glacial water!
        if d > 0.42:
            return white[6]
        return glass[5] if (nx + ny) < 0.0 else blue[3]

    cv.fill_ellipse(41.0, 19.3, 3.8, 2.3, _pail_top)
    # Curved forged-iron bail handle resting over right rim (`x=42..46, y=20..24`)
    for hx, hy in ((44, 20), (45, 21), (45, 22), (44, 23), (43, 23)):
        cv.px(hx, hy, steel[4] if hy < 22 else steel[1])


def build_husky_feeding_trough(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    _draw_kennel_post_and_harnesses(cv, pal)
    _draw_salmon_trough_and_water_pail(cv, pal)
    return cv.to_image()


# ===========================================================================
# 5. sn-f18-prop-snow-barricade-cheval.png (4x2 tiles = 64x32px)
#    Crossed Iron-Shod Spruce Cheval-de-Frise Spike Barricade banked in drifted
#    snow & round iron boss shield.
# ===========================================================================


def _draw_iron_shod_stake(
    cv: PixelCanvas,
    pal: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    dark_back: bool = False,
) -> None:
    """Draw a thick sharpened spruce lance/stake tipped with a forged frost-steel spike shoe."""
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    white = pal.ramp("white")

    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    # Pass 1: 3px-thick timber & steel contour
    for i in range(steps + 1):
        t = i / steps
        px_x = int(round(x0 + (x1 - x0) * t))
        px_y = int(round(y0 + (y1 - y0) * t))
        is_iron = t >= 0.68
        outline = kuro[0] if is_iron else (dwood[0] if dark_back else wood[0])
        if t < 0.90:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.px(px_x + dx, px_y + dy, outline)
        else:
            cv.px(px_x, px_y, outline)

    # Pass 2: Shaded spruce shaft + riveted forged-iron pyramidal tip (`t >= 0.68`)
    for i in range(steps + 1):
        t = i / steps
        px_x = int(round(x0 + (x1 - x0) * t))
        px_y = int(round(y0 + (y1 - y0) * t))
        is_iron = t >= 0.68
        if is_iron:
            if t >= 0.92:
                cv.px(px_x, px_y, white[5] if not dark_back else steel[5])
            else:
                cv.px(px_x, px_y, steel[4] if not dark_back else steel[2])
                cv.px(px_x - 1, px_y, steel[6] if not dark_back else steel[4])
        else:
            cv.px(px_x, px_y, wood[3] if not dark_back else dwood[3])
            cv.px(px_x - 1, px_y, cedar[4] if not dark_back else wood[2])


def _draw_cheval_barricade_and_shield(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    cedar = pal.ramp("cedar")
    soil = pal.ramp("soil")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    blue = pal.ramp("blue")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")
    pave = pal.ramp("pavement")

    # 1) Ground shadow & sculpted wind-drifted pure-white snow bank (`y=20..30`, ZERO yellow!)
    cv.cast_ground_shadow(32.0, 27.6, 28.5, 3.4, pave[1], cool[0])
    for mx, my, mrx, mry, s in (
        (11.0, 25.8, 8.2, 3.2, 81),
        (24.0, 26.2, 9.0, 3.0, 82),
        (39.0, 26.4, 9.2, 3.0, 83),
        (52.5, 25.8, 8.0, 3.2, 84),
    ):
        cv.snow_mound(mx, my, mrx, mry, white, cool, seed=s)

    # 2) Rear/Upward-North Angled Iron-Shod Stakes (`5 stations across x=11..51`)
    stake_xs = [11, 21, 31, 42, 52]
    for sx in stake_xs:
        # Rear lower support leg planted into snow bank (`sx -> sx-3, y=16..25`)
        _draw_iron_shod_stake(cv, pal, sx, 15, sx - 3, 25, dark_back=True)
        # Rear-pointing upper spike (`sx -> sx-4, y=15..3`)
        _draw_iron_shod_stake(cv, pal, sx, 14, sx - 4, 3, dark_back=True)

    # 3) Heavy Horizontal Octagonal Spruce Spine Beam (`x=6..57, y=13..18`)
    cv.rect(6, 13, 57, 18, wood[0])
    cv.hline(7, 56, 14, cedar[4])
    cv.hline(7, 56, 15, wood[4])
    cv.hline(7, 56, 16, wood[3])
    cv.hline(7, 56, 17, dwood[2])
    # End grain rings & forged-iron end bands at `x=6..9` and `x=54..57`
    for ex in (8, 55):
        cv.rect(ex, 13, ex + 1, 18, kuro[0])
        cv.px(ex, 14, steel[5])
        cv.px(ex, 15, steel[3])
        cv.px(ex, 16, kuro[2])

    # 4) Front-Angled Crossing Iron-Shod Spruce Stakes!
    for sx in stake_xs:
        # Forward-upward menacing war spike (`sx-2, 16 -> sx+4, 2`)
        _draw_iron_shod_stake(cv, pal, sx - 1, 16, sx + 4, 2, dark_back=False)
        # Forward-downward anti-cavalry spike (`sx-1, 15 -> sx+4, 27`)
        _draw_iron_shod_stake(cv, pal, sx - 1, 15, sx + 4, 27, dark_back=False)
        # Heavy rawhide/rope cross-lashing & iron collar at spine intersection
        cv.rect(sx - 2, 14, sx + 1, 17, soil[1])
        cv.px(sx - 1, 14, soil[4])
        cv.px(sx, 15, soil[3])
        cv.px(sx - 1, 16, soil[2])

    # 5) Foreground Drifted Snow Tongues Lapping Around Front Stake Bases (`y=25..29`)
    for fx, fy, frx, fry, fs in (
        (16.0, 27.2, 4.8, 1.8, 86),
        (47.0, 27.2, 5.0, 1.8, 87),
    ):
        cv.snow_mound(fx, fy, frx, fry, white, cool, seed=fs)
    # Pure snow patches dusted onto the horizontal spine log between stakes
    for spx in (16, 26, 37, 47):
        cv.hline(spx - 1, spx + 2, 13, white[6])
        cv.hline(spx, spx + 1, 14, cool[4])

    # 6) Lashed Viking Round Plank Shield with Forged Iron Umbo Boss (`cx=33.5, cy=19.5, r=7.5`)
    def _viking_shield(x: int, y: int, nx: float, ny: float) -> RGBA:
        d = math.hypot(nx, ny)
        # Riveted forged-iron outer shield rim (`d > 0.78`)
        if d > 0.88:
            return kuro[0]
        if d > 0.74:
            if (x + y) % 4 == 0:
                return white[5]
            return steel[5] if (nx + ny) < -0.1 else (steel[3] if ny < 0.3 else kuro[2])
        # Central domed iron shield boss / umbo (`d <= 0.34`)
        if d <= 0.36:
            if d > 0.28:
                return kuro[1]
            lit_b = -0.6 * nx - 0.6 * ny
            if lit_b > 0.12:
                return white[6]
            if lit_b > -0.08:
                return steel[5]
            return steel[2]
        # Vertical shield-board plank seam lines
        if (x - 26) % 3 == 0:
            return dwood[1]
        # Quartered Nordic fjord-blue & crimson-red war paint!
        q_blue = (nx < 0 and ny < 0) or (nx >= 0 and ny >= 0)
        lit = -0.45 * nx - 0.55 * ny
        if q_blue:
            return blue[4] if lit > 0.18 else (blue[3] if lit > -0.15 else blue[1])
        return red[4] if lit > 0.18 else (maple[4] if lit > -0.15 else maple[2])

    cv.fill_ellipse(33.5, 19.5, 7.6, 7.4, _viking_shield)
    # Diagonal battle-scar gouge across shield planks + forged umbo flange rivets
    cv.line(29, 16, 32, 19, cedar[4])
    cv.line(35, 21, 38, 23, dwood[1])
    for rx_r, ry_r in ((31, 19), (36, 19), (33, 17), (34, 22)):
        cv.px(rx_r, ry_r, steel[5])

    # Heavy rawhide/hemp binding ropes lashing the round shield onto the spine log!
    for lx_s, rx_s in ((27, 29), (38, 40)):
        cv.line(lx_s, 13, rx_s, 15, soil[4])
        cv.line(lx_s, 14, rx_s, 16, soil[1])

    # Forged iron spike-collar bands & frost icicles under the horizontal spine beam
    for ic_x in (14, 25, 45, 50):
        cv.px(ic_x, 18, white[6])
        cv.px(ic_x, 19, cool[4])
    for bk_x in (15, 48):
        cv.rect(bk_x, 13, bk_x + 1, 18, steel[1])
        cv.px(bk_x, 14, steel[5])
        cv.px(bk_x, 16, steel[3])

    # Crisp pure-white snow crest resting on top shield rim!
    cv.snow_mound(33.0, 12.5, 3.8, 1.4, white, cool, seed=89, outline_bottom=False)


def build_snow_barricade_cheval(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    _draw_cheval_barricade_and_shield(cv, pal)
    return cv.to_image()


# ===========================================================================
# 6. sn-f18-prop-viking-burial-cairn.png (3x3 tiles = 48x48px)
#    Snow-Mantled Fjord Stone Warrior Cairn planted with an upright runed
#    broadsword, winged helm & frost flowers.
# ===========================================================================


def _draw_fjord_stone_cairn(cv: PixelCanvas, pal: PaletteBank) -> None:
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    ibushi = pal.ramp("ibushi")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")
    pave = pal.ramp("pavement")

    # 1) Ground contact shadow & drifted pure-white perimeter snow apron (`y=36..45`)
    cv.cast_ground_shadow(24.0, 41.2, 19.5, 4.8, pave[1], cool[0])
    cv.snow_mound(12.0, 41.0, 7.0, 2.8, white, cool, seed=91)
    cv.snow_mound(35.5, 41.2, 7.2, 2.8, white, cool, seed=92)
    cv.snow_mound(24.0, 42.8, 9.5, 2.4, white, cool, seed=93)

    # 2) Dark interior core mass so zero transparent pinholes appear between stacked boulders
    cv.fill_ellipse(23.5, 33.5, 14.5, 8.2, lambda _x, _y, _nx, _ny: stone[0])
    cv.fill_ellipse(23.5, 27.0, 10.5, 6.2, lambda _x, _y, _nx, _ny: stone[0])

    # 3) Tiered Conical 3/4 Fjord Granite Cairn Stones (back-to-front, bottom-to-crown!)
    # Tier 1: Wide foundation boulders (`y=34..41`)
    tier1 = [
        (10.0, 37.5, 4.6, 3.0, stone, True, 201),
        (16.5, 39.2, 5.0, 3.2, flag, False, 202),
        (24.0, 40.0, 5.4, 3.3, stone, False, 203),
        (31.5, 39.2, 5.0, 3.2, ibushi, False, 204),
        (37.5, 37.2, 4.5, 2.9, stone, True, 205),
    ]
    # Tier 2: Mid-lower course (`y=30..36`)
    tier2 = [
        (12.5, 33.2, 4.4, 2.9, flag, True, 206),
        (19.0, 34.8, 4.8, 3.1, stone, True, 207),
        (26.2, 35.0, 4.8, 3.1, ibushi, False, 208),
        (33.5, 33.5, 4.6, 3.0, stone, True, 209),
    ]
    # Tier 3: Mid-upper shoulder course (`y=26..31`)
    tier3 = [
        (15.5, 29.2, 4.2, 2.7, stone, True, 210),
        (21.8, 30.2, 4.6, 2.9, flag, True, 211),
        (28.5, 29.8, 4.8, 2.9, stone, True, 212),
    ]
    # Tier 4: Crown capstone boulders where broadsword is planted (`y=22..27`)
    tier4 = [
        (19.5, 25.4, 4.2, 2.6, ibushi, True, 213),
        (26.0, 25.6, 4.4, 2.6, stone, True, 214),
        (23.0, 23.6, 4.5, 2.5, stone, True, 215),
    ]

    for cx, cy, rx, ry, rmp, snowy, sd in tier1 + tier2 + tier3 + tier4:
        cv.fjord_cobble_34(cx, cy, rx, ry, rmp, snow_top=white if snowy else None, seed=sd)

    # Thick sculpted pure-white snow mantle draped on left/top cairn slopes (`ZERO yellow!`)
    cv.snow_mound(18.0, 24.0, 4.8, 2.0, white, cool, seed=220, outline_bottom=False)
    cv.snow_mound(14.5, 29.2, 4.2, 1.8, white, cool, seed=221, outline_bottom=False)
    cv.snow_mound(23.5, 23.2, 4.2, 1.7, white, cool, seed=222, outline_bottom=False)


def _draw_broadsword_winged_helm_and_frost_flowers(cv: PixelCanvas, pal: PaletteBank) -> None:
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cha = pal.ramp("cha")
    orange = pal.ramp("orange")
    dwood = pal.ramp("darkwood")
    soil = pal.ramp("soil")
    glass = pal.ramp("glass")
    teal = pal.ramp("teal")
    blue = pal.ramp("blue")
    foliage = pal.ramp("foliage")
    white = pal.ramp("white")
    cool = pal.ramp("coolwhite")

    # 1) Upright Planted Runed Viking Broadsword (`x=17..29, y=2..25`)
    # Stone crack & snow collar around buried blade point (`x=21..25, y=23..25`)
    cv.hline(21, 25, 24, kuro[0])
    cv.px(20, 24, white[6])
    cv.px(26, 24, cool[4])

    # Double-edged frost-steel broadsword blade (`x=21..25, y=11..24`)
    for y in range(11, 24):
        cv.px(21, y, steel[0])                                    # left edge contour
        cv.px(22, y, white[6] if y < 19 else steel[6])            # sunlit left bevel
        cv.px(23, y, steel[2])                                    # central fuller groove
        cv.px(24, y, steel[4] if y < 20 else steel[3])            # right bevel
        cv.px(25, y, steel[0])                                    # right edge contour

    # Glowing ice-cyan geometric frost marks along fuller (pure 1px diamonds/ticks — ZERO text!)
    for ry in (13, 16, 19, 22):
        cv.px(23, ry, glass[6])
        cv.px(23, ry + 1, teal[4])

    # Wide Viking Down-Curved Bronze Crossguard (`x=17..29, y=9..11`)
    cv.rect(18, 9, 28, 11, cha[0])
    cv.hline(19, 27, 9, orange[5])
    cv.hline(18, 28, 10, cha[5])
    # Curved guard tips at `x=17` and `x=29`
    cv.rect(17, 10, 18, 11, cha[0])
    cv.px(17, 10, orange[4])
    cv.rect(28, 10, 29, 11, cha[0])
    cv.px(29, 10, cha[4])
    # Snow speck on top-left of crossguard
    cv.hline(19, 21, 8, white[6])

    # Wire-bound dark leather sword grip (`x=22..24, y=5..8`)
    for gy in range(5, 9):
        cv.px(21, gy, dwood[0])
        cv.px(22, gy, soil[4] if gy % 2 == 1 else dwood[3])
        cv.px(23, gy, soil[3] if gy % 2 == 0 else cha[5])
        cv.px(24, gy, dwood[1])
        cv.px(25, gy, dwood[0])

    # Ornate 5-Lobed Viking Bronze Pommel (`x=20..26, y=2..4`)
    cv.rect(20, 3, 26, 4, cha[0])
    cv.rect(21, 2, 25, 4, cha[0])
    cv.hline(21, 25, 3, orange[5])
    cv.px(23, 2, white[6])
    cv.px(22, 2, orange[5])
    cv.px(24, 2, cha[5])
    cv.hline(21, 25, 4, cha[4])

    # 2) Resting Forged-Iron Winged Viking Spectacle Helm on Cairn Shoulder (`x=26..41, y=22..33`)
    # Cast shadow under helm onto boulder
    cv.hline(28, 38, 33, kuro[1])

    # Left swept silver-white Valkyrie feather wing (`x=25..29, y=22..29`)
    for wx, wy, wc in (
        (28, 27, white[5]), (27, 26, white[6]), (26, 25, white[6]), (26, 23, white[6]),
        (27, 24, cool[4]), (28, 25, cool[3]), (27, 28, cool[4]),
    ):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(wx + dx, wy + dy, steel[0], only_empty=False)
    for wx, wy, wc in (
        (28, 27, white[5]), (27, 26, white[6]), (26, 25, white[6]), (26, 23, white[6]),
        (27, 24, cool[4]), (28, 25, cool[3]), (27, 28, cool[4]),
    ):
        cv.px(wx, wy, wc)

    # Domed iron helm bowl (`cx=33.0, cy=28.5, rx=4.4, ry=3.8`)
    def _helm_dome(_x: int, y: int, nx: float, ny: float) -> RGBA | None:
        if ny > 0.65:
            return None
        d = math.hypot(nx, ny)
        if d > 0.82:
            return steel[0]
        # Central bronze crest ridge (`abs(nx) < 0.22`)
        if abs(nx) < 0.22 and y < 30:
            return orange[5] if ny < -0.1 else cha[5]
        lit = -0.55 * nx - 0.65 * ny
        if lit > 0.28:
            return white[5]
        if lit > 0.0:
            return steel[5]
        if lit > -0.28:
            return steel[3]
        return steel[1]

    cv.fill_ellipse(33.0, 28.6, 4.5, 4.0, _helm_dome)
    # Bronze spectacle brow-band, dark eye sockets & iron nasal guard (`y=29..32`)
    cv.hline(29, 37, 29, cha[5])
    cv.px(30, 29, orange[5])
    cv.rect(30, 30, 31, 31, kuro[0])          # left eye opening
    cv.rect(34, 30, 35, 31, kuro[0])          # right eye opening
    cv.vline(32, 29, 32, steel[5])            # nasal bar
    cv.px(33, 30, steel[2])

    # Right swept Valkyrie feather wing (`x=37..42, y=22..29`)
    wing_r = [
        (37, 27, cool[4]), (38, 26, white[5]), (39, 25, white[6]), (40, 23, white[6]),
        (40, 25, cool[4]), (39, 27, cool[3]), (38, 28, cool[2]),
    ]
    for wx, wy, _wc in wing_r:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if not (30 <= wx + dx <= 36):
                cv.px(wx + dx, wy + dy, steel[0])
    for wx, wy, wc in wing_r:
        cv.px(wx, wy, wc)

    # 3) Crystalline Arctic Frost Flowers Blooming in the Snow at Cairn Foot!
    def _frost_flower(fx: int, fy: int, bright_cyan: bool = True) -> None:
        # Hardy dark pine-teal arctic stem & leaves
        cv.vline(fx, fy + 1, fy + 3, foliage[1])
        cv.px(fx - 1, fy + 2, foliage[3])
        cv.px(fx + 1, fy + 2, foliage[2])
        # 5-petal ice-crystal blossom
        petal_hi = glass[6] if bright_cyan else white[6]
        petal_mid = teal[4] if bright_cyan else blue[4]
        cv.px(fx, fy - 2, petal_hi)
        cv.px(fx - 2, fy - 1, petal_hi)
        cv.px(fx + 2, fy - 1, petal_mid)
        cv.px(fx - 1, fy, petal_mid)
        cv.px(fx + 1, fy, petal_mid)
        cv.px(fx, fy - 1, white[6])           # gleaming frost star heart

    _frost_flower(9, 39, bright_cyan=True)
    _frost_flower(14, 41, bright_cyan=False)
    _frost_flower(35, 41, bright_cyan=True)
    _frost_flower(40, 39, bright_cyan=False)


def build_viking_burial_cairn(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_fjord_stone_cairn(cv, pal)
    _draw_broadsword_winged_helm_and_frost_flowers(cv, pal)
    return cv.to_image()


# ===========================================================================
# Batch Registry, TemporaryDirectory Staged Verification & 4x Preview Export
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("sn-f18-prop-war-horn-signal-platform.png", (48, 64), build_war_horn_signal_platform),
    ("sn-f18-prop-ice-block-cutting-sled.png", (64, 32), build_ice_block_cutting_sled),
    ("sn-f18-prop-mead-barrel-pyramid.png", (48, 32), build_mead_barrel_pyramid),
    ("sn-f18-prop-husky-feeding-trough.png", (48, 32), build_husky_feeding_trough),
    ("sn-f18-prop-snow-barricade-cheval.png", (64, 32), build_snow_barricade_cheval),
    ("sn-f18-prop-viking-burial-cairn.png", (48, 48), build_viking_burial_cairn),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f39_snow_props_c_") as tmp:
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
            print(f"F39 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F39 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F39 Snow-North Outdoor Arctic Camp, Quarry & Watch Props C (6 PNGs)"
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
