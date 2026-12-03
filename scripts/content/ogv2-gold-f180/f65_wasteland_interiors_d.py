#!/usr/bin/env python3
"""F65 — Authentic object-gen-v2 Gold Standard Wasteland-Ruins Indoor Furniture D.

Produces ONLY these 4 strict 3/4 top-down pixel-art sprites for `wasteland-ruins`
(completing +53 for `wasteland-ruins` -> >=180 Floor-180 Gold Pack):
  1. wl-f18-in-vault-safe-strongbox.png (3x3 = 48x48px, type: "furniture")
     Heavy pre-war cast-steel combination dial floor safe cracked slightly ajar
     with pre-war cash stacks, bottle-cap pouch and holotape reels.
  2. wl-f18-in-mattress-pallet-bed.png  (4x3 = 64x48px, type: "furniture")
     Survivor wooden shipping-pallet bed with patched olive military blanket,
     duct-taped pillow, footlocker and shotgun leaning at side.
  3. wl-f18-in-wood-drum-stove.png      (3x4 = 48x64px, type: "furniture")
     Horizontal welded oil-drum cabin heater stove on rebar legs with tall
     stovepipe, glowing grate door and cast-iron skillet on top.
  4. wl-f18-in-patched-tarp-rug.png     (4x3 = 64x48px, type: "furniture")
     Flat 3/4 stitched canvas tarp, braided tire-rubber strip and faded
     geometric rug mat ("hang": false).

Strict Art Rules Enforced:
  - 100% locked to `harness/object-gen-v2/palettes/wasteland-ruins.json`
    (pv=0, av=0, #000000=0).
  - Zero text/letters anywhere (pure geometric/pictographic pixel detail).
  - Material-colored [0] ramp contours (`kuro[0]`, `steel[0]`, `darkwood[0]`,
    `wood[0]`, `midori[0]`, `cha[0]`, `aka[0]`) — zero uniform black boxes.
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
        rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        if rgb == (0, 0, 0):
            raise ValueError("Pure black #000000 is forbidden!")
        return (rgb[0], rgb[1], rgb[2], 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: RGBA, *, only_empty: bool = False) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color, only_empty=only_empty)

    def poly_fill(self, pts: list[tuple[float, float]], color: RGBA, *, only_empty: bool = False) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, color, only_empty=only_empty)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. wl-f18-in-vault-safe-strongbox.png (3x3 = 48x48px, furniture)
# ===========================================================================


def _draw_holotape_cartridge(cv: PixelCanvas, pal: PaletteBank, x0: int, y0: int, shell_ramp: str) -> None:
    """Draw a compact pre-war magnetic holotape reel cassette (6x5px) in 3/4 view."""
    kuro = pal.ramp("kuro")
    kin = pal.ramp("kinari")
    sh = pal.ramp(shell_ramp)
    dw = pal.ramp("darkwood")
    cv.rect(x0, y0 + 1, x0 + 6, y0 + 5, kuro[1], only_empty=False)
    cv.rect(x0, y0, x0 + 5, y0 + 4, sh[3])
    cv.hline(x0, x0 + 5, y0, sh[5])
    cv.hline(x0, x0 + 5, y0 + 4, kuro[0])
    cv.vline(x0, y0, y0 + 4, kuro[0])
    cv.vline(x0 + 5, y0, y0 + 4, kuro[0])
    # Twin white magnetic reel spools inside dark tape window
    cv.rect(x0 + 1, y0 + 1, x0 + 4, y0 + 3, dw[1])
    cv.px(x0 + 1, y0 + 2, kin[5])
    cv.px(x0 + 2, y0 + 1, kin[4])
    cv.px(x0 + 3, y0 + 2, kin[4])
    cv.px(x0 + 4, y0 + 2, kin[5])
    cv.px(x0 + 2, y0 + 3, sh[4])


def _draw_cash_bundle(cv: PixelCanvas, pal: PaletteBank, x0: int, y0: int, w: int = 6, h: int = 4) -> None:
    """Draw a strapped bundle of pre-war green currency bills."""
    mid = pal.ramp("midori")
    yel = pal.ramp("yellow")
    crm = pal.ramp("cream")
    cv.rect(x0, y0, x0 + w - 1, y0 + h - 1, mid[2])
    cv.rect(x0 + 1, y0, x0 + w - 2, y0 + h - 2, mid[5])
    cv.hline(x0 + 1, x0 + w - 2, y0, mid[6])
    cv.hline(x0, x0 + w - 1, y0 + h - 1, mid[0])
    # Paper currency strap across middle
    strap_x = x0 + w // 2
    cv.vline(strap_x, y0, y0 + h - 2, yel[4])
    cv.px(strap_x, y0, crm[5])
    cv.px(strap_x, y0 + h - 1, yel[2])


def _draw_safe_body_and_top_loot(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibu = pal.ramp("ibushi")
    asp = pal.ramp("asphalt")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    blue = pal.ramp("blue")

    # Grounded 2-tone contact shadow beneath safe body, swung door & spilled pouch
    cv.ellipse_fill(23.5, 42.5, 19.5, 4.0, asp[1])
    cv.ellipse_fill(23.0, 42.0, 17.0, 3.0, asp[0])
    cv.ellipse_fill(38.0, 43.0, 7.5, 2.8, asp[0])

    # Heavy cast-steel corner pedestal feet / floor skids
    for fx in (6, 29):
        cv.rect(fx, 39, fx + 5, 42, steel[1])
        cv.rect(fx + 1, 39, fx + 4, 41, steel[3])
        cv.hline(fx, fx + 5, 42, kuro[0])
        cv.px(fx + 1, 40, cha[5])
        cv.px(fx + 4, 40, steel[5])

    # Main cast-steel safe carcass (x=5..35, y=6..40)
    cv.rect(5, 8, 35, 40, steel[2])
    cv.box_outline(5, 8, 35, 40, kuro[0])

    # Chamfered 3/4 armored top plane (y=6..19 — 14px generous top depth!)
    cv.poly_fill([(7, 6), (33, 6), (35, 8), (35, 19), (5, 19), (5, 8)], ibu[3])
    cv.hline(7, 33, 6, kuro[0])
    cv.px(6, 7, kuro[0])
    cv.px(34, 7, kuro[0])
    cv.hline(7, 32, 7, steel[6])
    cv.hline(6, 34, 8, steel[5])
    cv.vline(6, 8, 18, steel[5])
    cv.vline(34, 8, 18, ibu[2])
    cv.hline(6, 34, 18, ibu[4])
    cv.hline(5, 35, 19, kuro[1])

    # Recessed top armor plate + Vault-blue pinstripe & oxidized rust patch
    cv.rect(9, 9, 31, 16, ibu[4])
    cv.box_outline(9, 9, 31, 16, steel[2])
    cv.hline(10, 30, 10, blue[3])
    for rx, ry in ((7, 9), (33, 9), (7, 17), (33, 17)):
        cv.px(rx, ry, cha[5])
        cv.px(rx, ry + 1, kuro[1])
    # Subtle wasteland rust patina on rear-right top plate
    for rx, ry, col in ((28, 8, aka[3]), (29, 8, aka[4]), (30, 9, cha[3]), (31, 8, aka[2]), (32, 11, aka[3])):
        cv.px(rx, ry, col)

    # Top-surface loot: 2 holotape reels + 1 pre-war cash bundle
    _draw_holotape_cartridge(cv, pal, 10, 8, "yellow")
    _draw_holotape_cartridge(cv, pal, 17, 10, "blue")
    _draw_cash_bundle(cv, pal, 25, 11, 6, 5)


def _draw_ajar_cavity_door_and_cap_pouch(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibu = pal.ramp("ibushi")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    ora = pal.ramp("orange")
    yel = pal.ramp("yellow")
    crm = pal.ramp("cream")
    cw = pal.ramp("coolwhite")
    blue = pal.ramp("blue")

    # Front stepped armored door surround (x=6..34, y=20..39)
    cv.rect(6, 20, 34, 39, steel[2])
    cv.vline(6, 20, 39, steel[4])
    cv.vline(7, 20, 39, steel[3])
    cv.hline(6, 34, 20, steel[4])
    cv.hline(6, 34, 39, kuro[1])
    # Corner gusset rivets on front frame
    for gx, gy in ((7, 21), (7, 38), (33, 21)):
        cv.px(gx, gy, cha[6])

    # Cracked-ajar dark vault interior visible on left side (x=9..20, y=22..38)
    cv.rect(9, 22, 20, 38, kuro[0])
    cv.rect(10, 23, 19, 37, kuro[1])
    cv.vline(9, 22, 38, steel[1])
    # Interior steel shelf dividing upper & lower compartments
    cv.hline(10, 19, 30, steel[3])
    cv.hline(10, 19, 31, kuro[0])

    # Upper shelf inside safe: crisp pre-war green cash stack + gold/brass bar glint
    _draw_cash_bundle(cv, pal, 11, 25, 6, 5)
    cv.rect(17, 27, 19, 29, cha[6])
    cv.px(18, 27, cha[7])

    # Lower compartment inside safe: double cash bundle + glinting red bottle caps
    _draw_cash_bundle(cv, pal, 10, 33, 6, 4)
    cv.px(17, 35, red[4])
    cv.px(18, 36, cha[6])
    cv.px(16, 36, red[3])

    # Swung-ajar thick cast-steel vault door (angled forward-right x=19..39, y=20..42)
    cv.poly_fill([(20, 21), (38, 19), (39, 40), (20, 42)], ibu[3])
    cv.line(20, 21, 38, 19, steel[5])
    cv.line(20, 42, 39, 40, kuro[0])
    cv.vline(39, 19, 40, kuro[0])

    # Thick 3px left door edge (x=18..20) + 3 protruding chrome locking deadbolts!
    cv.rect(18, 21, 20, 41, steel[1])
    cv.vline(18, 21, 41, kuro[0])
    cv.vline(20, 21, 41, steel[4])
    for by in (24, 30, 36):
        cv.rect(16, by, 19, by + 2, steel[4])
        cv.hline(16, 19, by, cw[5])
        cv.hline(16, 19, by + 2, kuro[0])
        cv.px(16, by + 1, cw[3])

    # Vault-blue recessed door panel + oxidized rust streak
    cv.poly_fill([(22, 23), (36, 22), (36, 38), (22, 39)], ibu[2])
    cv.line(22, 23, 36, 22, blue[3])
    cv.line(22, 39, 36, 38, steel[4])
    cv.px(34, 24, aka[3])
    cv.px(35, 25, aka[4])
    cv.px(35, 26, cha[3])

    # External heavy barrel hinges on right edge of safe door
    for hy in (22, 33):
        cv.rect(37, hy, 40, hy + 4, steel[2])
        cv.vline(38, hy, hy + 4, steel[5])
        cv.px(38, hy + 2, cha[6])
        cv.box_outline(37, hy, 40, hy + 4, kuro[0])

    # Iconic circular brass & black combination dial (cx=27, cy=30)
    cv.ellipse_fill(27.0, 30.0, 4.3, 4.3, kuro[0])
    cv.ellipse_fill(27.0, 30.0, 3.4, 3.4, cha[5])
    cv.px(26, 27, cha[7])
    cv.px(25, 28, cha[7])
    cv.ellipse_fill(27.0, 30.0, 2.2, 2.2, kuro[1])
    for dx, dy in ((0, -2), (2, 0), (0, 2), (-2, 0)):
        cv.px(27 + dx, 30 + dy, crm[5])
    cv.px(27, 30, cw[5])

    # 3-spoke steel/brass turn-handle beside dial (x=32..36, y=28..33)
    cv.px(34, 30, cha[6])
    cv.line(34, 30, 34, 27, cw[4])
    cv.line(34, 30, 32, 32, steel[5])
    cv.line(34, 30, 36, 32, steel[5])
    cv.px(34, 27, red[4])

    # Foreground-right plump stitched leather Bottle-Cap Pouch (x=34..44, y=34..44)
    cv.ellipse_fill(39.5, 40.5, 5.0, 4.0, cha[0])
    cv.ellipse_fill(39.5, 40.2, 4.2, 3.3, cha[3])
    cv.ellipse_fill(38.8, 39.6, 3.0, 2.3, ora[3])
    cv.px(37, 39, ora[4])
    cv.px(41, 41, cha[2])
    # Cinched drawstring neck + spilled red & brass Nuka/Sunset bottle caps!
    cv.rect(37, 35, 41, 37, cha[2])
    cv.hline(36, 42, 36, yel[4])
    cv.px(38, 34, red[4])
    cv.px(39, 34, crm[5])
    cv.px(40, 34, cha[6])
    for cx, cy, cap_c in ((31, 43, red[4]), (34, 44, cha[6]), (43, 44, red[3]), (45, 43, aka[5]), (33, 42, red[5])):
        cv.px(cx, cy, cap_c)
        cv.px(cx + 1, cy, crm[4])
        cv.px(cx, cy + 1, kuro[0])

    # Foreground-left loose cash bundle + third holotape reel on floor
    _draw_cash_bundle(cv, pal, 7, 40, 6, 4)
    _draw_holotape_cartridge(cv, pal, 13, 41, "yellow")


def build_vault_safe_strongbox(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    _draw_safe_body_and_top_loot(cv, pal)
    _draw_ajar_cavity_door_and_cap_pouch(cv, pal)
    return cv.to_image()


# ===========================================================================
# 2. wl-f18-in-mattress-pallet-bed.png (4x3 = 64x48px, furniture)
# ===========================================================================


def _draw_pallet_frame_and_headboard(cv: PixelCanvas, pal: PaletteBank) -> None:
    wood = pal.ramp("wood")
    ced = pal.ramp("cedar")
    dw = pal.ramp("darkwood")
    fw = pal.ramp("floorwood")
    kuro = pal.ramp("kuro")
    asp = pal.ramp("asphalt")
    aka = pal.ramp("aka")

    # Grounded 2-tone contact shadow under pallet bed, footlocker & leaning shotgun
    cv.rect(4, 38, 51, 42, asp[1])
    cv.rect(6, 39, 49, 41, asp[0])
    cv.rect(26, 42, 49, 46, asp[1])
    cv.rect(28, 43, 47, 45, asp[0])
    cv.ellipse_fill(56.5, 42.5, 4.5, 2.2, asp[0])

    # Salvaged upright shipping-pallet headboard on left (x=4..14, y=6..36)
    cv.rect(4, 6, 14, 36, dw[0])
    # Two vertical stringer posts
    for px in (5, 12):
        cv.rect(px, 7, px + 1, 35, wood[2])
        cv.vline(px, 7, 35, wood[4])
    # Four horizontal weathered pallet slats across headboard
    for sy in (7, 12, 17, 22):
        cv.rect(4, sy, 14, sy + 3, ced[3])
        cv.hline(4, 14, sy, ced[5])
        cv.hline(4, 14, sy + 3, dw[1])
        cv.vline(4, sy, sy + 3, dw[0])
        cv.vline(14, sy, sy + 3, dw[0])
        cv.px(6, sy + 1, kuro[1])
        cv.px(12, sy + 1, kuro[1])
        cv.px(9, sy + 2, wood[3])
    cv.px(7, 9, aka[3])

    # Wooden shipping-pallet deck platform (x=4..49, y=17..40)
    # Visible top slatted deck edge around mattress perimeter
    cv.rect(5, 17, 49, 34, wood[2])
    cv.box_outline(4, 17, 49, 34, dw[0])
    for sx in range(6, 48, 5):
        cv.rect(sx, 18, min(48, sx + 3), 33, ced[3])
        cv.vline(sx, 18, 33, ced[5])
        cv.px(sx + 1, 33, kuro[1])
    cv.hline(5, 48, 33, fw[4])
    cv.hline(4, 49, 34, dw[1])

    # Authentic front shipping-pallet runner skirt (y=35..40) with 3 forklift pockets!
    cv.rect(4, 35, 49, 40, dw[1])
    cv.hline(4, 49, 40, dw[0])
    # Bottom deckrunner board
    cv.hline(5, 48, 39, wood[3])
    # Four solid timber stringer blocks at x=5..9, 18..22, 31..35, 44..48
    for bx in (5, 18, 31, 44):
        cv.rect(bx, 35, bx + 4, 39, fw[2])
        cv.hline(bx, bx + 4, 35, ced[4])
        cv.vline(bx, 35, 39, wood[4])
        cv.px(bx + 1, 36, kuro[1])
        cv.px(bx + 3, 38, kuro[1])
    # Dark hollow forklift-tine tunnels between blocks
    for tx0, tx1 in ((10, 17), (23, 30), (36, 43)):
        cv.rect(tx0, 36, tx1, 38, kuro[0])
        cv.hline(tx0, tx1, 36, dw[0])


def _draw_mattress_pillow_and_patched_blanket(cv: PixelCanvas, pal: PaletteBank) -> None:
    yel = pal.ramp("yellow")
    crm = pal.ramp("cream")
    steel = pal.ramp("steel")
    cw = pal.ramp("coolwhite")
    mid = pal.ramp("midori")
    moss = pal.ramp("moss")
    ora = pal.ramp("orange")
    aka = pal.ramp("aka")
    dw = pal.ramp("darkwood")
    kuro = pal.ramp("kuro")

    # Plump aged ticking mattress (x=8..46, y=12..32) — 16px 3/4 top + 5px front sidewall
    cv.rect(8, 12, 46, 32, yel[2])
    cv.box_outline(8, 12, 46, 32, dw[1])
    cv.rect(9, 13, 45, 27, yel[4])
    cv.hline(9, 45, 13, yel[5])
    # Exposed worn ticking stripes on head/right corners + front mattress piping
    for mx in range(10, 45, 3):
        cv.vline(mx, 13, 27, yel[3])
    cv.rect(9, 28, 45, 31, yel[2])
    cv.hline(9, 45, 28, crm[4])
    cv.hline(9, 45, 31, yel[1])

    # Duct-taped survivor pillow on left side of mattress (x=9..20, y=13..25)
    cv.ellipse_fill(14.8, 19.0, 5.8, 5.6, yel[2])
    cv.ellipse_fill(14.8, 18.6, 5.0, 4.7, crm[4])
    cv.ellipse_fill(14.0, 17.8, 3.6, 3.0, crm[5])
    cv.hline(11, 18, 23, yel[3])
    # Two unmistakable shiny silver-grey duct-tape repair strips across pillow!
    cv.rect(16, 14, 17, 23, steel[5])
    cv.vline(17, 14, 23, cw[5])
    cv.line(11, 20, 18, 22, steel[5])
    cv.line(11, 21, 18, 23, cw[5])

    # Patched olive-drab military wool blanket draped over x=20..45, y=12..33
    cv.rect(20, 12, 45, 33, mid[0])
    # Generous 3/4 blanket top surface (y=13..27)
    cv.rect(21, 13, 44, 27, mid[3])
    cv.hline(21, 44, 13, mid[5])
    # Folded turn-back cuff near pillow (x=20..23)
    cv.rect(20, 13, 23, 28, moss[4])
    cv.vline(21, 13, 28, mid[6])
    cv.vline(23, 13, 28, mid[1])
    # Soft diagonal wool drape folds across top
    cv.line(25, 15, 33, 25, mid[4])
    cv.line(26, 15, 34, 25, mid[2])
    cv.line(35, 14, 42, 24, mid[4])
    cv.line(36, 14, 43, 24, mid[2])
    # Blanket overhang down front mattress wall (y=28..32) + dark wool blanket-stitch hem
    cv.rect(21, 28, 44, 32, mid[2])
    cv.hline(21, 44, 28, mid[4])
    for sx in range(22, 44, 2):
        cv.px(sx, 32, kuro[0])

    # Patch 1: Stitched khaki canvas square patch (x=26..32, y=16..21)
    cv.rect(26, 16, 32, 21, yel[3])
    cv.hline(26, 32, 16, yel[4])
    cv.box_outline(26, 16, 32, 21, yel[1])
    for px, py in ((26, 17), (26, 20), (32, 17), (32, 20), (28, 16), (30, 16), (28, 21), (30, 21)):
        cv.px(px, py, crm[5])

    # Patch 2: Faded rust-terracotta cloth patch (x=35..41, y=21..26) + duct-tape mend
    cv.rect(35, 21, 41, 26, aka[4])
    cv.hline(35, 41, 21, ora[4])
    cv.box_outline(35, 21, 41, 26, aka[1])
    for px in (36, 38, 40):
        cv.px(px, 21, yel[5])
        cv.px(px, 26, yel[5])
    # Silver duct-tape X-mend on lower-left blanket corner
    cv.line(25, 25, 29, 29, steel[5])
    cv.line(25, 26, 29, 30, cw[4])


def _draw_footlocker_and_leaning_shotgun(cv: PixelCanvas, pal: PaletteBank) -> None:
    moss = pal.ramp("moss")
    mid = pal.ramp("midori")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    fw = pal.ramp("floorwood")
    cw = pal.ramp("coolwhite")

    # Military steel footlocker tucked at front-right foot (x=27..47, y=30..44)
    cv.rect(27, 30, 47, 44, kuro[0])
    # 3/4 lid top plane (y=31..36)
    cv.rect(28, 31, 46, 36, moss[3])
    cv.hline(28, 46, 31, moss[5])
    cv.hline(28, 46, 36, mid[1])
    # Front latch face (y=37..43)
    cv.rect(28, 37, 46, 43, mid[2])
    cv.hline(28, 46, 37, moss[4])
    # Steel corner brackets + central brass padlock hasp & side latches
    for cx in (28, 45):
        cv.rect(cx, 31, cx + 1, 33, steel[4])
        cv.rect(cx, 37, cx + 1, 43, steel[3])
    cv.rect(36, 36, 38, 40, cha[5])
    cv.px(37, 37, cha[7])
    cv.px(37, 40, cha[3])
    for lx in (31, 43):
        cv.vline(lx, 36, 39, steel[5])
    # Two red 12-gauge shotgun shells resting on footlocker lid!
    for sx, sy in ((31, 33), (35, 32)):
        cv.hline(sx, sx + 2, sy, red[4])
        cv.px(sx, sy, cha[6])
        cv.px(sx + 1, sy + 1, kuro[1])

    # Pump-action survivor shotgun leaning diagonally against right side of pallet bed!
    # Contact shadow under grounded buttstock (x=53..60, y=41..44)
    # Carved walnut buttstock resting on floor (x=53..59, y=33..43)
    cv.poly_fill([(51, 31), (54, 31), (59, 41), (55, 43), (52, 36)], cha[3])
    cv.line(51, 31, 55, 43, kuro[0])
    cv.line(54, 31, 59, 41, cha[5])
    cv.hline(55, 59, 42, kuro[0])
    cv.hline(55, 58, 41, kuro[2])
    cv.px(55, 37, fw[4])

    # Blued steel receiver + ejection port + trigger guard (x=49..54, y=24..32)
    cv.poly_fill([(49, 24), (52, 24), (54, 31), (51, 31)], steel[2])
    cv.line(49, 24, 51, 31, kuro[0])
    cv.line(52, 24, 54, 31, steel[5])
    cv.line(51, 26, 52, 29, cw[4])
    cv.px(51, 32, kuro[1])
    cv.px(52, 33, steel[3])

    # Ribbed wooden pump-action forend leaning into pallet side (x=47..51, y=16..23)
    cv.poly_fill([(47, 16), (50, 16), (52, 23), (49, 23)], cha[4])
    cv.line(47, 16, 49, 23, kuro[0])
    cv.line(50, 16, 52, 23, cha[6])
    for ry, rx in ((17, 48), (19, 49), (21, 49)):
        cv.hline(rx, rx + 1, ry, cha[2])

    # Twin steel barrel + under-barrel magazine tube resting against bed corner up to y=8
    cv.line(45, 8, 47, 15, kuro[0])
    cv.line(46, 8, 48, 15, steel[5])
    cv.line(47, 10, 49, 15, steel[3])
    cv.line(48, 10, 50, 15, kuro[1])
    cv.px(46, 8, cw[5])
    cv.px(45, 9, cha[6])  # brass bead front sight


def build_mattress_pallet_bed(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_pallet_frame_and_headboard(cv, pal)
    _draw_mattress_pillow_and_patched_blanket(cv, pal)
    _draw_footlocker_and_leaning_shotgun(cv, pal)
    return cv.to_image()


# ===========================================================================
# 3. wl-f18-in-wood-drum-stove.png (3x4 = 48x64px, furniture)
# ===========================================================================


def _draw_tall_stovepipe_chimney(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibu = pal.ramp("ibushi")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")

    # Segmented vertical sheet-metal stovepipe flue (x=25..34, y=5..28)
    cv.rect(25, 5, 34, 28, ibu[2])
    cv.vline(25, 5, 28, kuro[0])
    cv.vline(34, 5, 28, kuro[0])
    # Cylindrical top-left highlight & right core shadow across pipe shaft
    cv.vline(26, 6, 27, steel[3])
    cv.vline(27, 6, 27, ibu[5])
    cv.vline(28, 6, 27, ibu[6])
    cv.vline(29, 6, 27, ibu[4])
    cv.vline(32, 6, 27, ibu[1])
    cv.vline(33, 6, 27, kuro[1])

    # Heat-oxidized rust patina near lower pipe collar + crimped slip-joint seams
    for rx, ry, rc in ((26, 24, aka[3]), (27, 25, aka[4]), (31, 23, cha[3]), (32, 25, aka[2]), (30, 19, aka[3])):
        cv.px(rx, ry, rc)
    for jy in (11, 19):
        cv.hline(24, 35, jy, kuro[0])
        cv.hline(25, 34, jy + 1, steel[5])
        cv.px(24, jy + 1, kuro[1])
        cv.px(35, jy + 1, kuro[1])

    # Wall-stay iron brace on left + cast-iron rotatable damper key on right
    cv.rect(19, 14, 25, 15, steel[2])
    cv.hline(19, 24, 14, steel[4])
    cv.vline(19, 13, 16, kuro[0])
    cv.hline(35, 38, 15, cha[5])
    cv.ellipse_fill(38.5, 15.0, 1.4, 1.8, cha[6])
    cv.px(38, 15, kuro[0])

    # Conical rain/spark-arrestor chimney cap at top (x=22..37, y=2..6)
    cv.vline(26, 4, 6, steel[3])
    cv.vline(33, 4, 6, steel[2])
    cv.poly_fill([(29, 2), (30, 2), (37, 5), (22, 5)], ibu[4])
    cv.line(29, 2, 22, 5, steel[6])
    cv.line(30, 2, 37, 5, kuro[0])
    cv.hline(22, 37, 5, kuro[0])
    # Subtle warm ember mote inside spark gap
    cv.px(29, 6, red[4])
    cv.px(30, 6, cha[6])

    # Bolted welded flue collar joining pipe to horizontal drum (x=23..36, y=26..29)
    cv.ellipse_fill(29.5, 27.5, 6.2, 2.2, kuro[0])
    cv.ellipse_fill(29.5, 27.2, 5.4, 1.6, steel[3])
    for bx in (24, 27, 31, 34):
        cv.px(bx, 28, cha[6])


def _draw_welded_oil_drum_and_skillet(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    ibu = pal.ramp("ibushi")
    cha = pal.ramp("cha")
    aka = pal.ramp("aka")
    red = pal.ramp("red")
    ora = pal.ramp("orange")
    yel = pal.ramp("yellow")
    whi = pal.ramp("white")
    cw = pal.ramp("coolwhite")

    # Horizontal 55-gallon oil drum body (x=6..42, y=26..48) in 3/4 view
    cv.ellipse_fill(9.5, 37.0, 4.2, 10.5, kuro[0])
    cv.rect(9, 26, 39, 48, kuro[0])
    cv.ellipse_fill(39.0, 37.0, 4.5, 10.8, kuro[0])

    # Cylindrical horizontal shading: generous sunlit 3/4 top belly (y=27..35) -> dark belly (y=44..47)
    band_colors = [
        (27, 28, steel[4]),
        (29, 31, ibu[5]),
        (32, 34, ibu[4]),
        (35, 38, ibu[3]),
        (39, 42, ibu[2]),
        (43, 45, kuro[2]),
        (46, 47, kuro[1]),
    ]
    for y0, y1, col in band_colors:
        cv.rect(8, y0, 39, y1, col)
    cv.hline(9, 38, 27, steel[5])

    # 3/4 foreshortened circular right end-head of oil drum (x=36..43, y=27..47)
    cv.ellipse_fill(39.0, 37.0, 3.6, 9.6, ibu[2])
    cv.ellipse_fill(39.2, 37.0, 2.5, 7.6, kuro[2])
    cv.px(39, 33, cha[5])  # drum bung plug
    cv.px(39, 40, steel[4])

    # Two raised circumferential 55-gal drum rolling ribs + oxidized rust patches
    for rx in (15, 32):
        cv.vline(rx, 26, 47, steel[4])
        cv.vline(rx + 1, 26, 47, kuro[1])
        cv.px(rx, 28, cw[4])
        cv.px(rx, 30, steel[6])
    for px, py, rc in (
        (10, 31, aka[3]), (11, 32, aka[4]), (12, 31, cha[4]),
        (33, 33, aka[4]), (34, 34, aka[5]), (35, 33, cha[3]),
        (34, 41, aka[3]), (10, 42, aka[2]), (24, 31, cha[3]),
    ):
        cv.px(px, py, rc)

    # Welded flat cooktop saddle plate + Cast-Iron Skillet on top-left (x=4..23, y=22..32)
    cv.rect(9, 25, 23, 32, steel[2])
    cv.box_outline(9, 25, 23, 32, kuro[0])
    cv.hline(10, 22, 26, steel[4])
    # Skillet handle jutting left (x=4..10, y=26..28)
    cv.rect(4, 26, 10, 28, kuro[0])
    cv.hline(5, 10, 27, kuro[3])
    cv.px(5, 27, red[4])  # hanging eyelet / hot glint
    # Round cast-iron skillet pan (cx=16.0, cy=27.5) with sizzling eggs & wasteland bacon!
    cv.ellipse_fill(16.0, 27.5, 6.2, 4.2, kuro[0])
    cv.ellipse_fill(16.0, 27.2, 5.3, 3.4, kuro[2])
    cv.ellipse_fill(16.0, 27.5, 4.4, 2.6, kuro[1])
    cv.hline(13, 19, 24, steel[4])
    # Sunny-side egg + seared meat strip inside skillet
    cv.ellipse_fill(14.5, 27.5, 1.9, 1.3, whi[5])
    cv.px(14, 27, yel[5])
    cv.px(15, 27, ora[4])
    cv.line(17, 26, 19, 28, red[4])
    cv.line(17, 27, 19, 29, aka[5])

    # Hinged front firebox door with blazing slotted grate (x=12..29, y=35..47)
    cv.rect(12, 35, 29, 47, steel[2])
    cv.box_outline(12, 35, 29, 47, kuro[0])
    cv.hline(13, 28, 36, steel[5])
    # Left weld hinges + right coil-spring cool-touch latch handle
    for hy in (37, 43):
        cv.rect(11, hy, 12, hy + 2, cha[4])
    cv.rect(29, 40, 31, 42, cw[4])
    cv.px(31, 43, steel[3])

    # Incandescent organic wood-fire tongues glowing behind 4 vertical draft-grate bars
    cv.rect(14, 37, 27, 45, red[1])
    cv.rect(14, 40, 27, 45, red[3])
    for fx, fy_top in ((15, 38), (17, 37), (18, 38), (20, 37), (21, 38), (23, 37), (24, 39), (26, 38)):
        cv.vline(fx, fy_top, 44, red[4])
        cv.vline(fx, fy_top + 2, 44, red[5])
    for fx, fy_top in ((17, 40), (18, 41), (20, 39), (21, 40), (23, 40), (24, 42)):
        cv.vline(fx, fy_top, 44, yel[5])
    cv.hline(15, 26, 45, aka[4])
    for gx in (16, 19, 22, 25):
        cv.vline(gx, 37, 45, kuro[0])
    # Warm ember-lit ash lip below firebox door
    cv.rect(13, 47, 28, 49, steel[3])
    cv.hline(14, 27, 47, ora[4])
    cv.hline(13, 28, 49, kuro[0])


def _draw_rebar_legs_ash_pan_and_firewood(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    pav = pal.ramp("pavement")
    asp = pal.ramp("asphalt")
    wood = pal.ramp("wood")
    ced = pal.ramp("cedar")
    dw = pal.ramp("darkwood")
    aka = pal.ramp("aka")
    ora = pal.ramp("orange")
    red = pal.ramp("red")
    yel = pal.ramp("yellow")

    # Grounded 2-tone contact shadow + riveted sheet-metal floor heat-shield pan
    cv.ellipse_fill(24.0, 58.5, 20.0, 4.2, asp[1])
    cv.ellipse_fill(24.0, 58.2, 18.0, 3.2, asp[0])
    cv.poly_fill([(9, 53), (39, 53), (42, 60), (6, 60)], pav[2])
    cv.hline(9, 39, 53, pav[4])
    cv.line(9, 53, 6, 60, kuro[0])
    cv.line(39, 53, 42, 60, kuro[0])
    cv.hline(6, 42, 60, kuro[0])
    cv.hline(7, 41, 59, pav[4])
    # Warm orange firelight reflection pooled on the sheet-metal tray under firebox!
    cv.ellipse_fill(21.0, 56.0, 6.5, 2.0, aka[3])
    cv.ellipse_fill(21.0, 55.8, 4.0, 1.2, ora[4])

    # Rear rebar legs + diagonal rebar cross-braces
    for rx0, rx1 in ((13, 11), (35, 37)):
        cv.line(rx0, 47, rx1, 55, kuro[1])
        cv.line(rx0 + 1, 47, rx1 + 1, 55, steel[2])
    cv.hline(10, 37, 52, steel[2])
    cv.hline(10, 37, 53, kuro[0])

    # Split firewood logs stacked under the rebar cradle (x=15..30, y=50..58)
    for lx, ly in ((15, 53), (22, 53), (18, 50)):
        cv.rect(lx, ly, lx + 6, ly + 3, wood[2])
        cv.hline(lx, lx + 6, ly, wood[4])
        cv.box_outline(lx, ly, lx + 6, ly + 3, dw[0])
        # Cut bright heartwood log face on front end
        cv.rect(lx + 4, ly + 1, lx + 5, ly + 2, ced[5])
        cv.px(lx + 5, ly + 1, yel[4])

    # Front splayed heavy ribbed rebar legs (left x=8..11, right x=33..37)
    for top_x, bot_x in ((11, 8), (34, 37)):
        cv.line(top_x, 47, bot_x, 58, kuro[0])
        cv.line(top_x + 1, 47, bot_x + 1, 58, steel[4])
        cv.line(top_x + 2, 47, bot_x + 2, 58, kuro[0])
        for ry in (49, 52, 55):
            t = (ry - 47) / 11.0
            rx = int(round(top_x + t * (bot_x - top_x))) + 1
            cv.px(rx, ry, aka[4])
        cv.rect(bot_x, 58, bot_x + 2, 59, steel[3])

    # Hooked iron fire-poker resting along right edge of floor pan
    cv.line(33, 55, 41, 58, kuro[0])
    cv.line(33, 54, 41, 57, steel[4])
    cv.px(33, 53, red[4])  # glowing hot poker tip!
    cv.px(41, 58, aka[5])


def build_wood_drum_stove(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 64)
    _draw_tall_stovepipe_chimney(cv, pal)
    _draw_welded_oil_drum_and_skillet(cv, pal)
    _draw_rebar_legs_ash_pan_and_firewood(cv, pal)
    return cv.to_image()


# ===========================================================================
# 4. wl-f18-in-patched-tarp-rug.png (4x3 = 64x48px, furniture, hang=False)
# ===========================================================================


def _draw_canvas_tarp_base_and_grommets(cv: PixelCanvas, pal: PaletteBank) -> None:
    moss = pal.ramp("moss")
    yel = pal.ramp("yellow")
    ced = pal.ramp("cedar")
    ora = pal.ramp("orange")
    crm = pal.ramp("cream")
    cha = pal.ramp("cha")
    steel = pal.ramp("steel")
    cw = pal.ramp("coolwhite")
    kuro = pal.ramp("kuro")
    asp = pal.ramp("asphalt")
    wood = pal.ramp("wood")

    # Flat 3/4 grounded contact shadow & 2px front cloth thickness (zero wall-hang look)
    cv.rect(6, 42, 58, 44, asp[1])
    cv.hline(6, 58, 43, asp[0])
    cv.hline(5, 57, 42, wood[0])

    # Main weathered military olive-khaki canvas tarp sheet (x=5..57, y=5..41)
    cv.rect(5, 5, 57, 41, moss[2])
    cv.box_outline(5, 5, 57, 41, moss[0])
    cv.hline(6, 56, 6, moss[4])
    cv.vline(6, 6, 40, moss[3])
    cv.hline(6, 56, 40, yel[2])
    cv.hline(5, 57, 41, wood[1])

    # Subtle low-contrast canvas ripstop weave across exposed tarp margin
    for y in range(7, 40):
        for x in range(7, 56):
            if (x + y * 2) % 7 == 0:
                cv.px(x, y, moss[3])
            elif (x * 3 + y) % 11 == 0:
                cv.px(x, y, moss[1])

    # Stitched desert-tan canvas patch on upper-left corner (x=8..21, y=7..16)
    cv.rect(8, 7, 21, 16, ora[3])
    cv.hline(8, 21, 7, ced[5])
    cv.box_outline(8, 7, 21, 16, wood[1])
    for sx in range(9, 21, 2):
        cv.px(sx, 7, crm[5])
        cv.px(sx, 16, crm[4])
    for sy in range(8, 16, 2):
        cv.px(8, sy, crm[5])
        cv.px(21, sy, crm[4])

    # Silver duct-tape L-mend holding down worn bottom-left corner of tarp
    cv.rect(7, 36, 15, 38, steel[4])
    cv.hline(7, 15, 37, cw[4])
    cv.rect(7, 33, 9, 38, steel[4])
    cv.vline(8, 33, 38, cw[5])

    # Brass tarp grommet eyelets at corners + mid-edges with frayed twine tie-downs
    for gx, gy in ((7, 7), (31, 7), (55, 7), (7, 39), (31, 39), (55, 39)):
        cv.rect(gx - 1, gy - 1, gx + 1, gy + 1, cha[5])
        cv.px(gx - 1, gy - 1, cha[7])
        cv.px(gx, gy, kuro[0])
    # Twine tie cords peeking out left & top-left grommets
    cv.line(5, 7, 3, 6, yel[4])
    cv.px(3, 7, yel[2])
    cv.line(5, 39, 3, 40, yel[4])
    cv.px(4, 41, yel[2])


def _draw_braided_tire_rubber_runner(cv: PixelCanvas, pal: PaletteBank) -> None:
    kuro = pal.ramp("kuro")
    asp = pal.ramp("asphalt")
    steel = pal.ramp("steel")
    cha = pal.ramp("cha")
    yel = pal.ramp("yellow")

    # Interlocking braided salvaged tire-rubber strip mat on left zone (x=8..22, y=15..36)
    cv.rect(8, 15, 22, 36, kuro[0])
    # Basket-weave alternating vulcanized rubber strips with tire-tread lugs
    for row_idx, ry in enumerate(range(16, 35, 4)):
        for col_idx, rx in enumerate(range(9, 21, 4)):
            horiz = (row_idx + col_idx) % 2 == 0
            cv.rect(rx, ry, min(21, rx + 3), min(35, ry + 3), asp[2])
            if horiz:
                cv.hline(rx, min(21, rx + 3), ry, kuro[4])
                cv.hline(rx, min(21, rx + 3), min(35, ry + 2), asp[3])
                cv.px(rx + 1, ry + 1, steel[3])
            else:
                cv.vline(rx, ry, min(35, ry + 3), kuro[4])
                cv.vline(min(21, rx + 2), ry, min(35, ry + 3), asp[3])
                cv.px(rx + 1, ry + 1, kuro[2])

    # Copper wire / hog-ring staples & coarse yellow cord stitching binding rubber to tarp
    for sy in range(16, 36, 4):
        cv.px(8, sy, cha[6])
        cv.px(22, sy, yel[4])
        cv.px(23, sy + 1, yel[5])


def _draw_faded_geometric_rug_panel(cv: PixelCanvas, pal: PaletteBank) -> None:
    aka = pal.ramp("aka")
    asp = pal.ramp("asphalt")
    roof = pal.ramp("rooftile")
    kaw = pal.ramp("kawara")
    tile = pal.ramp("tile")
    yel = pal.ramp("yellow")
    cha = pal.ramp("cha")
    ced = pal.ramp("cedar")
    wood = pal.ramp("wood")
    moss = pal.ramp("moss")

    # Faded pre-war geometric woven rug stitched onto right 2/3 of tarp (x=23..54, y=9..38)
    cv.rect(23, 9, 54, 38, roof[2])
    cv.box_outline(23, 9, 54, 38, wood[1])

    # Outer faded ochre & slate-indigo serrated Southwest border
    cv.box_outline(24, 10, 53, 37, yel[3])
    cv.box_outline(25, 11, 52, 36, kaw[2])
    cv.rect(26, 12, 51, 35, ced[4])
    for bx in range(26, 52, 3):
        cv.px(bx, 11, aka[5])
        cv.px(bx + 1, 11, yel[4])
        cv.px(bx, 36, aka[5])
        cv.px(bx + 1, 36, yel[4])
    for by in range(13, 35, 3):
        cv.px(25, by, aka[5])
        cv.px(52, by, aka[5])

    # Inner dusty indigo field (x=28..49, y=14..33)
    cv.rect(28, 14, 49, 33, kaw[3])
    cv.box_outline(28, 14, 49, 33, kaw[1])
    # Corner geometric triangles inside rug field
    for cx, cy, dx, dy in ((29, 15, 1, 1), (48, 15, -1, 1), (29, 32, 1, -1), (48, 32, -1, -1)):
        for s in range(4):
            cv.hline(cx, cx + dx * (3 - s), cy + dy * s, aka[4])
        cv.px(cx + dx, cy + dy, yel[4])

    # 3/4-foreshortened central stepped diamond medallion (cx=38.5, cy=23.5, rx=8, ry=6)
    cx, cy = 39, 23
    for dy in range(-6, 7):
        span = max(0, 8 - int(round(abs(dy) * 1.3)))
        if span > 0:
            cv.hline(cx - span, cx + span, cy + dy, yel[4])
    for dy in range(-4, 5):
        span = max(0, 6 - int(round(abs(dy) * 1.3)))
        if span > 0:
            cv.hline(cx - span, cx + span, cy + dy, aka[4])
    for dy in range(-2, 3):
        span = max(0, 3 - abs(dy))
        if span > 0:
            cv.hline(cx - span, cx + span, cy + dy, tile[4])
    cv.rect(cx - 1, cy, cx + 1, cy + 1, ced[6])

    # Subtle sun-faded wear threads & patched olive stitch on lower-right rug edge
    for wx, wy in ((33, 18), (44, 28), (41, 16), (35, 29)):
        cv.px(wx, wy, ced[3])
        cv.px(wx + 1, wy, kaw[4])
    cv.rect(46, 33, 51, 36, moss[3])
    cv.box_outline(46, 33, 51, 36, moss[1])
    cv.px(47, 33, cha[6])
    cv.px(50, 33, cha[6])

    # Heavy hand-sewn cross-stitch seam uniting tire-rubber runner & woven rug along x=23
    for sy in range(11, 37, 3):
        cv.px(23, sy, yel[5])
        cv.px(24, sy + 1, yel[4])
        cv.px(22, sy + 1, cha[5])

    # Folded dog-ear upper-right tarp corner revealing pale canvas backing & true cut silhouette
    for cy in range(5, 11):
        for cx_cut in range(52 + (cy - 5), 58):
            cv.px(cx_cut, cy, CLEAR)
    cv.line(52, 5, 57, 10, asp[0])
    cv.poly_fill([(51, 5), (51, 10), (56, 10)], ced[5])
    cv.line(51, 5, 56, 10, wood[1])
    cv.hline(51, 56, 10, wood[1])
    cv.vline(51, 6, 10, ced[6])
    cv.px(53, 8, cha[6])

    # Frayed woven rug fringe tassels extending past right tarp edge (x=55..60, y=11..37)
    for fy in range(11, 38, 2):
        length = 4 if (fy % 4 == 1) else 3
        cv.hline(55, 55 + length, fy, yel[3] if (fy % 4 == 1) else ced[4])
        cv.px(55 + length, fy, yel[4])
        cv.px(56, fy + 1, wood[1])


def build_patched_tarp_rug(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    _draw_canvas_tarp_base_and_grommets(cv, pal)
    _draw_braided_tire_rubber_runner(cv, pal)
    _draw_faded_geometric_rug_panel(cv, pal)
    return cv.to_image()


# ===========================================================================
# Staging, Mechanical Palette/Alpha Verification & CLI Entrypoint
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("wl-f18-in-vault-safe-strongbox.png", (48, 48), build_vault_safe_strongbox),
    ("wl-f18-in-mattress-pallet-bed.png", (64, 48), build_mattress_pallet_bed),
    ("wl-f18-in-wood-drum-stove.png", (48, 64), build_wood_drum_stove),
    ("wl-f18-in-patched-tarp-rug.png", (64, 48), build_patched_tarp_rug),
]


def generate_all(
    out_dir: Path,
    palette_path: Path = PALETTE_PATH,
    preview_4x_dir: Path | None = None,
) -> int:
    """Stage in tempfile.TemporaryDirectory, verify pv=0/av=0/#000000=0, then copy 1x PNGs."""
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    with tempfile.TemporaryDirectory(prefix="ogv2_f65_wasteland_interiors_d_") as tmp:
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
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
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
            print(f"F65 Verification FAILED ({failed} sprites failed) — aborting copy!")
            return 1

        out_dir.mkdir(parents=True, exist_ok=True)
        for sp in staged_files:
            shutil.copy2(sp, out_dir / sp.name)

    print(f"F65 Summary: {len(SPRITE_BUILDERS)}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate F65 Wasteland-Ruins Final 4 Indoor Furniture Sprites D"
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
