#!/usr/bin/env python3
"""Strict 1-pass generator for cyberpunk_city / cp03_slum_transit_vehicles / cp03_b04.

Batch: 빈민가 판자촌·컨테이너 셸터·고철장 (10 sprites)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, no #000000)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw


BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def _find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "harness/object-gen-v2/palettes/fable-city.json").exists():
            return p
    raise FileNotFoundError("Could not locate harness/object-gen-v2/palettes/fable-city.json")


REPO_ROOT = _find_repo_root(BATCH_DIR)
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def _hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    s = hx.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class Palette:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[tuple[int, int, int, int]]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, cols in raw["ramps"].items():
            rgba_list = [_hex_to_rgba(c) for c in cols]
            self.ramps[name] = rgba_list
            for r, g, b, _ in rgba_list:
                self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]


class PixelCanvas:
    """Binary-alpha, palette-locked 1x pixel-art canvas."""

    def __init__(self, w: int, h: int, pal: Palette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                self.px[x, y] = (color[0], color[1], color[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int] | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if fill is not None:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.set(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        inside: set[tuple[int, int]] = set()
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
                    if fill is not None:
                        self.set(x, y, fill)
        if outline is not None:
            for x, y in inside:
                if (
                    (x - 1, y) not in inside
                    or (x + 1, y) not in inside
                    or (x, y - 1) not in inside
                    or (x, y + 1) not in inside
                ):
                    self.set(x, y, outline)

    def poly_fill(self, pts: list[tuple[int, int]], fill: tuple[int, int, int, int]) -> None:
        if not pts:
            return
        min_y = max(0, min(y for _, y in pts))
        max_y = min(self.h - 1, max(y for _, y in pts))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k]))
                xb = int(math.floor(xs[k + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, fill)
        for i in range(n):
            self.line(pts[i][0], pts[i][1], pts[(i + 1) % n][0], pts[(i + 1) % n][1], fill)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(out_path, format="PNG")


# ---------------------------------------------------------------------------
# 1. cp-w03-slm-shack.png (64x48, 4x3, Class A)
#    양철·방수포 기워 만든 간이 노점 셸터:
#    Makeshift corrugated-iron slum shelter patched with blue tarp and hanging bulbs.
# ---------------------------------------------------------------------------
def draw_slm_shack(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(64, 48, pal)
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    as0, as1 = pal.c("asphalt", 0), pal.c("asphalt", 1)
    st0, st1, st2, st3, st4, st5 = [pal.c("steel", i) for i in range(6)]
    ch1, ch2, ch3, ch4, ch5 = [pal.c("cha", i) for i in range(1, 6)]
    wd1, wd2, wd3, wd4, wd5, wd6 = [pal.c("wood", i) for i in range(1, 7)]
    dw0, dw1, dw2, dw3 = [pal.c("darkwood", i) for i in range(4)]
    bl0, bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(6)]
    nv0, nv1 = pal.c("navy", 0), pal.c("navy", 1)
    yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(2, 6)]
    or2, or3, or4, or5 = [pal.c("orange", i) for i in range(2, 6)]
    tl1, tl2, tl3, tl4, tl5 = [pal.c("teal", i) for i in range(1, 6)]
    pk2, pk3, pk4, pk5 = [pal.c("pink", i) for i in range(2, 6)]
    cw2, cw3, cw4 = pal.c("coolwhite", 2), pal.c("coolwhite", 3), pal.c("coolwhite", 4)
    cr5, cr6 = pal.c("cream", 5), pal.c("cream", 6)

    # Down-right opaque ground shadow (x=5..61, y=42..46)
    cv.rect(6, 43, 60, 45, fill=as0)
    cv.hline(8, 61, 46, k0)
    cv.rect(58, 26, 61, 44, fill=as0)

    # Shelter dark back/interior recess (strictly vertical left/right bounds: x=5..57, y=19..43)
    cv.rect(5, 19, 57, 43, fill=dw0, outline=k0)
    # Back patched plywood & corrugated wall inside shelter (x=7..55, y=20..32)
    cv.rect(7, 20, 38, 32, fill=dw2)
    for y in (23, 27, 30):
        cv.hline(7, 38, y, dw1)
    # Right interior corrugated tin backing (x=39..55, y=20..36)
    cv.rect(39, 20, 55, 36, fill=k1)
    for rx in range(40, 55, 2):
        cv.vline(rx, 21, 35, k2)

    # Interior slum wall details: neon noodle/cyber poster + shelf of cans & bottles
    cv.rect(11, 22, 17, 28, fill=nv0, outline=pk2)
    cv.hline(12, 16, 23, pk4)
    cv.set(13, 25, tl4)
    cv.set(15, 25, tl5)
    cv.hline(12, 16, 27, pk3)

    # Back wooden shelf (x=20..36, y=26..27) with cans/bottles
    cv.hline(20, 36, 27, wd4)
    cv.hline(20, 36, 28, dw1)
    cv.rect(21, 24, 23, 26, fill=or3)
    cv.set(22, 24, or4)
    cv.rect(25, 23, 26, 26, fill=tl3)
    cv.rect(29, 24, 31, 26, fill=st3)
    cv.rect(33, 23, 35, 26, fill=pk3)

    # Structural side walls / rusted corrugated side panels (strictly vertical outer edges!)
    cv.rect(4, 18, 6, 44, fill=st2, outline=k0)
    cv.vline(5, 19, 43, st4)
    cv.vline(5, 30, 37, ch3)

    cv.rect(56, 18, 58, 44, fill=st1, outline=k0)
    cv.vline(57, 19, 43, st3)
    cv.vline(57, 25, 33, ch2)

    # Middle timber support post (x=38..39, y=19..43)
    cv.vline(38, 19, 43, wd4)
    cv.vline(39, 19, 43, wd2)

    # Right open bay stacked plastic crates & scrap gas cylinder (x=41..54, y=28..43)
    # Orange crate bottom (Class A sub-box: 3px top + 5px front)
    cv.rect(41, 35, 48, 37, fill=or4, outline=ch1)
    cv.hline(42, 47, 35, or5)
    cv.rect(41, 38, 48, 43, fill=or2, outline=ch1)
    cv.set(43, 40, dw0)
    cv.set(46, 40, dw0)
    # Teal crate stacked slightly offset on top (x=42..49, y=29..35)
    cv.rect(42, 29, 49, 31, fill=tl3, outline=k0)
    cv.hline(43, 48, 29, tl4)
    cv.rect(42, 32, 49, 35, fill=tl1, outline=k0)
    cv.hline(44, 47, 33, k0)
    # Small rusted gas cylinder on right (x=50..54, y=32..43)
    cv.rect(50, 33, 54, 43, fill=st2, outline=k0)
    cv.hline(51, 53, 33, st4)
    cv.vline(51, 34, 42, st3)
    cv.set(52, 31, yl4)
    cv.set(52, 32, st3)

    # Front Slum Stall Counter (x=6..38, y=31..44 — Class A counter with 4px top + front skirt)
    # Counter 3/4 top face (y=31..34)
    cv.rect(6, 31, 38, 34, fill=wd4, outline=dw1)
    cv.hline(7, 37, 31, wd6)
    cv.hline(7, 37, 32, wd5)
    # Sheet-metal patch nailed to counter top
    cv.rect(24, 31, 32, 34, fill=st3, outline=st1)
    cv.hline(25, 31, 31, st5)
    # Props on counter top: steaming bowl & small radio/jar
    cv.rect(11, 29, 15, 32, fill=pk3, outline=k0)
    cv.hline(12, 14, 29, cr5)
    cv.rect(18, 30, 20, 32, fill=tl4, outline=k0)
    # Counter 1px front lip (y=35) + under-lip shadow (y=36)
    cv.hline(6, 38, 35, wd3)
    cv.hline(7, 37, 36, k0)
    # Counter front corrugated iron & patched wood skirt (y=36..44)
    cv.rect(6, 36, 38, 44, fill=st2, outline=k0)
    for cx in range(8, 37, 3):
        cv.vline(cx, 37, 43, st3)
        cv.vline(cx + 1, 37, 43, st1)
    # Rust patches & patched yellow hazard sign plate on counter front
    cv.rect(9, 39, 15, 43, fill=ch2)
    cv.hline(10, 14, 40, ch3)
    cv.rect(22, 38, 30, 42, fill=yl3, outline=ch1)
    cv.line(23, 41, 25, 39, k1)
    cv.line(26, 41, 28, 39, k1)
    cv.line(29, 41, 30, 40, k1)

    # Eave shadow & hanging bulb cord + glowing bulbs under shelter roof (y=19..24)
    cv.hline(7, 55, 19, k0)
    cv.hline(7, 55, 20, k0)
    # Dark electrical cord catenary
    cv.hline(8, 54, 20, k2)
    for bx in (13, 24, 34, 47):
        cv.set(bx, 20, st2)
        cv.set(bx, 21, st3)
    # Warm glowing tungsten bulbs at x=13, 24, 47
    for bx in (13, 24, 47):
        cv.rect(bx - 1, 22, bx + 1, 23, fill=or4)
        cv.set(bx, 22, cr6)
        cv.set(bx, 23, yl5)
        cv.set(bx, 24, or3)
    # Cyberpunk neon cyan mini-tube at x=31..36, y=22
    cv.hline(31, 36, 21, st1)
    cv.hline(31, 36, 22, tl5)
    cv.hline(32, 35, 22, cr6)
    cv.hline(31, 36, 23, tl3)

    # -----------------------------------------------------------------------
    # 3/4 Roof Top Plane (y=2..17, x=3..59 — full 16px deep visible top face!)
    # Strictly orthographic rectangular bounds (no trapezoid, no iso side!)
    # -----------------------------------------------------------------------
    # Base corrugated sheet-metal roof (x=3..41, y=2..17)
    cv.rect(3, 2, 41, 17, fill=st3, outline=k0)
    for rx in range(5, 40, 3):
        cv.vline(rx, 3, 16, st5)
        cv.vline(rx + 1, 3, 16, st3)
        cv.vline(rx + 2, 3, 16, st1)
    # Top-left bright roof catchlight
    cv.hline(4, 40, 3, st5)
    # Horizontal overlapping sheet seam across y=9..10 with rivets
    cv.hline(4, 40, 9, st1)
    cv.hline(4, 40, 10, st4)
    for rvx in range(6, 39, 6):
        cv.set(rvx, 10, st2)

    # Weathered rust patches across corrugated metal roof
    for rx, ry, rw, rh in ((7, 4, 6, 4), (20, 11, 8, 5), (12, 12, 5, 4), (30, 4, 6, 4)):
        cv.rect(rx, ry, rx + rw - 1, ry + rh - 1, fill=ch3)
        for sx in range(rx, rx + rw):
            if (sx - 5) % 3 == 0:
                cv.vline(sx, ry, ry + rh - 1, ch4)
            elif (sx - 5) % 3 == 2:
                cv.vline(sx, ry, ry + rh - 1, ch2)

    # Scrap rubber tire weight holding down left roof sheet (x=8..15, y=4..9)
    cv.ellipse(11.5, 6.5, 3.6, 2.3, fill=as1, outline=k0)
    cv.set(10, 5, st2)
    cv.set(11, 5, st2)
    cv.rect(11, 6, 12, 7, fill=k0)

    # Patched Blue Poly-Tarp stretched over right half of roof (x=36..59, y=2..18)
    cv.rect(36, 2, 59, 17, fill=bl3, outline=nv0)
    # Top & left tarp highlight
    cv.hline(37, 58, 3, bl5)
    cv.vline(37, 3, 16, bl4)
    # Diagonal tension fold creases across tarp (top-left to bottom-right)
    cv.line(38, 4, 52, 15, bl4)
    cv.line(38, 5, 51, 15, bl2)
    cv.line(44, 3, 58, 13, bl5)
    cv.line(44, 4, 58, 14, bl2)
    cv.line(37, 11, 46, 16, bl1)
    # Silver duct-tape cross-patch on tarp (x=47..52, y=6..10)
    cv.rect(47, 7, 52, 9, fill=cw3, outline=cw2)
    cv.hline(48, 51, 7, cw4)
    # Brass grommets & rope lashings along tarp perimeter
    for gx, gy in ((38, 4), (38, 10), (38, 15), (48, 16), (57, 4), (57, 15)):
        cv.set(gx, gy, yl4)
    cv.line(36, 4, 34, 5, yl2)
    cv.line(36, 15, 34, 16, yl2)

    # Front roof eave lip (y=17..19): corrugated scalloped edge on left + flapping tarp valance on right
    for x in range(4, 36):
        c_lip = st4 if (x - 5) % 3 == 0 else (ch3 if x in (13, 14, 22, 23) else st2)
        cv.set(x, 17, c_lip)
        cv.set(x, 18, k0 if (x - 5) % 3 == 2 else st1)
    # Blue tarp hanging valance strip (x=36..59, y=17..19)
    cv.hline(36, 59, 17, bl4)
    cv.hline(36, 59, 18, bl2)
    for x in range(37, 59):
        if x % 4 != 0:
            cv.set(x, 19, bl1)
            cv.set(x, 20, nv0)

    return cv


# ---------------------------------------------------------------------------
# 2. cp-w03-slm-fire.png (32x32, 2x2, Class A)
#    드럼통 모닥불·철제 의자 노숙 쉼터:
#    Perforated rusted barrel crackling with warm orange fire next to a milk crate seat.
# ---------------------------------------------------------------------------
def draw_slm_fire(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 32, pal)
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    as0 = pal.c("asphalt", 0)
    st1, st2, st3, st4 = [pal.c("steel", i) for i in range(1, 5)]
    ch1, ch2, ch3, ch4, ch5 = [pal.c("cha", i) for i in range(1, 6)]
    dw0, dw2, dw3 = pal.c("darkwood", 0), pal.c("darkwood", 2), pal.c("darkwood", 3)
    rd2, rd3, rd4 = pal.c("red", 2), pal.c("red", 3), pal.c("red", 4)
    or1, or2, or3, or4, or5 = [pal.c("orange", i) for i in range(1, 6)]
    yl3, yl4, yl5 = pal.c("yellow", 3), pal.c("yellow", 4), pal.c("yellow", 5)
    cr6 = pal.c("cream", 6)
    tl0, tl1, tl2, tl3, tl4 = [pal.c("teal", i) for i in range(5)]

    # Ground cast shadows + warm ember glow spill on ground
    cv.ellipse(11.5, 28.0, 7.5, 2.2, fill=as0)
    cv.rect(19, 27, 30, 29, fill=as0)
    # Subtle warm ground rim near barrel base
    cv.hline(6, 15, 29, ch1)

    # Charred scrap wood stick lying beside barrel (x=2..6, y=27..29)
    cv.line(2, 28, 5, 27, dw3)
    cv.line(2, 29, 5, 28, dw0)
    cv.set(5, 27, or4)

    # -----------------------------------------------------------------------
    # 55-Gallon Rusted Burn Barrel (x=4..16, y=11..28 — Class A cylinder!)
    # -----------------------------------------------------------------------
    # Cylindrical front body (x=4..16, y=13..28)
    for y in range(13, 28):
        for x in range(4, 17):
            if x == 4 or x == 16:
                col = ch1
            elif x in (5, 6):
                col = ch3
            elif x in (7, 8, 9):
                col = ch4
            elif x in (10, 11, 12):
                col = ch2
            else:
                col = ch1
            cv.set(x, y, col)
    # Rounded cylinder bottom edge (y=28)
    cv.hline(5, 15, 28, k0)
    cv.hline(6, 14, 27, ch1)
    cv.hline(7, 10, 27, ch2)

    # Soot & dark heat scorched upper/lower bands + horizontal barrel ribs (y=18, y=23)
    cv.hline(5, 15, 15, k1)
    cv.hline(4, 16, 18, ch4)
    cv.hline(6, 10, 18, ch5)
    cv.hline(4, 16, 19, k1)
    cv.hline(4, 16, 23, ch4)
    cv.hline(6, 10, 23, ch5)
    cv.hline(4, 16, 24, k1)

    # Perforated ventilation burn-holes glowing hot from inside
    for hx, hy, core_c in (
        (6, 16, yl4), (10, 17, yl5), (14, 16, or4),
        (8, 21, yl5), (12, 21, or5), (15, 21, or3),
        (7, 25, or4), (11, 25, yl4),
    ):
        cv.set(hx, hy, core_c)
        if hx + 1 < 16:
            cv.set(hx + 1, hy, or2)

    # Top 3/4 elliptical barrel rim (x=4..16, y=11..15 — 5px tall foreshortened ellipse!)
    cv.ellipse(10.0, 13.0, 6.2, 2.2, fill=dw0, outline=st2)
    # Warm fire-lit inner rim & front rim catchlight
    cv.hline(6, 14, 11, st3)
    cv.hline(6, 14, 15, or4)
    cv.set(5, 14, st4)
    cv.set(15, 14, or3)
    # Glowing bed of coals inside top mouth
    cv.hline(6, 14, 13, rd3)
    cv.hline(7, 13, 14, or4)
    cv.set(9, 13, yl4)
    cv.set(11, 14, yl5)

    # Crackling pixel-cluster flames rising out of barrel (y=2..13, x=6..15)
    # Outer dark-red / crimson flame tongues
    flame_red = [
        (6, 11), (6, 10), (7, 9), (7, 8), (8, 6), (9, 5),
        (14, 12), (14, 10), (13, 8), (12, 6), (11, 4), (10, 3),
    ]
    for fx, fy in flame_red:
        cv.set(fx, fy, rd4)
    # Mid bright orange flame clusters
    cv.rect(7, 9, 13, 13, fill=or4)
    cv.rect(8, 6, 12, 9, fill=or4)
    cv.set(6, 12, or3)
    cv.set(14, 11, or3)
    cv.set(9, 4, or5)
    cv.set(10, 4, or5)
    cv.set(12, 7, or5)
    cv.set(7, 7, or3)
    # Hot yellow flame tongues
    cv.rect(8, 10, 12, 13, fill=yl4)
    cv.rect(9, 7, 11, 10, fill=yl5)
    cv.set(8, 8, yl4)
    cv.set(10, 5, yl5)
    cv.set(10, 6, yl5)
    cv.set(12, 9, yl4)
    # White-hot core & rising sparks
    cv.set(9, 11, cr6)
    cv.set(10, 11, cr6)
    cv.set(10, 9, cr6)
    cv.set(7, 4, yl5)
    cv.set(13, 5, or5)
    cv.set(11, 2, yl4)

    # -----------------------------------------------------------------------
    # Overturned Milk-Crate / Iron-Frame Seat on Right (x=19..28, y=16..27)
    # Class A thick box: 4px visible 3/4 top face + 1px lip + 7px front lattice
    # -----------------------------------------------------------------------
    # 3/4 Top seat face (x=19..28, y=16..19)
    cv.rect(19, 16, 28, 19, fill=tl2, outline=k0)
    cv.hline(20, 27, 16, tl3)
    # Waffle seat grid texture on top
    for gx in (21, 23, 25):
        cv.set(gx, 17, tl1)
        cv.set(gx + 1, 18, tl3)
    # Warm firelight catchlight along crate's barrel-facing left edge!
    cv.vline(19, 17, 26, or3)
    cv.set(19, 16, yl3)
    cv.set(20, 17, tl4)

    # 1px front seat lip (y=20)
    cv.hline(19, 28, 20, tl3)
    cv.set(19, 20, or4)

    # Front lattice body of milk crate (x=19..28, y=21..27)
    cv.rect(19, 21, 28, 27, fill=tl1, outline=k0)
    cv.vline(19, 21, 26, or3)
    cv.vline(20, 21, 26, tl2)
    # Hand-hold slot & lattice cutouts
    cv.hline(22, 25, 22, k0)
    for lx in (21, 23, 26):
        cv.set(lx, 24, k0)
        cv.set(lx, 25, k0)

    # Discarded tin can on ground between barrel and crate (x=16..17, y=27..28)
    cv.set(16, 27, st4)
    cv.set(17, 27, st2)
    cv.set(16, 28, st2)
    cv.set(17, 28, k1)

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w03-slm-water.png (32x48, 2x3, Class A)
#    고철 배관 빗물 집수 탱크·필터:
#    Improvised plastic water cistern elevated on scrap scaffolding with brass tap.
# ---------------------------------------------------------------------------
def draw_slm_water(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 48, pal)
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    as0 = pal.c("asphalt", 0)
    st1, st2, st3, st4, st5 = [pal.c("steel", i) for i in range(1, 6)]
    ch2, ch3, ch4 = pal.c("cha", 2), pal.c("cha", 3), pal.c("cha", 4)
    wd2, wd3, wd4, wd5 = [pal.c("wood", i) for i in range(2, 6)]
    bl0, bl1, bl2, bl3, bl4, bl5 = [pal.c("blue", i) for i in range(6)]
    nv0 = pal.c("navy", 0)
    gl2, gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(2, 7)]
    yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(2, 6)]
    or2, or3, or4 = pal.c("orange", 2), pal.c("orange", 3), pal.c("orange", 4)
    cw3, cw4 = pal.c("coolwhite", 3), pal.c("coolwhite", 4)
    sw3 = pal.c("straw", 3)

    # Ground cast shadow (x=5..28, y=43..46)
    cv.rect(6, 44, 28, 46, fill=as0)
    cv.hline(8, 27, 43, k0)

    # -----------------------------------------------------------------------
    # Lower Scrap-Welded Angle-Iron Scaffolding (y=26..45, x=5..26)
    # -----------------------------------------------------------------------
    # Rear scaffold legs (darker, depth-offset higher: y=28..42)
    cv.vline(8, 28, 42, st1)
    cv.vline(23, 28, 42, st1)
    # Diagonal welded rebar X-braces
    cv.line(7, 29, 24, 41, ch2)
    cv.line(24, 29, 7, 41, ch2)
    cv.line(7, 30, 23, 41, ch3)

    # Front scaffold legs (brighter steel + rust patches, y=28..45)
    for lx in (5, 25):
        cv.vline(lx, 28, 45, k0)
        cv.vline(lx + 1, 28, 45, st3 if lx == 5 else st2)
    cv.vline(6, 33, 37, ch3)
    cv.vline(26, 31, 36, ch2)
    # Horizontal lower tie bar (y=41)
    cv.hline(6, 25, 41, st2)
    cv.hline(6, 25, 42, k0)

    # Elevated wooden/steel platform deck supporting the tank (x=4..27, y=25..28)
    cv.rect(4, 25, 27, 26, fill=wd4, outline=k0)
    cv.hline(5, 26, 25, wd5)
    cv.rect(4, 27, 27, 28, fill=wd2, outline=k0)
    for px in (9, 15, 21):
        cv.vline(px, 26, 27, k1)

    # Inline Improvised Charcoal/Sand Filter Canister & Brass Spigot (y=28..40)
    # Outlet pipe from tank bottom (x=10..11, y=28..30)
    cv.rect(10, 28, 11, 29, fill=st3)
    # Clear filter housing cylinder (x=9..13, y=30..37)
    cv.rect(9, 30, 13, 37, fill=gl3, outline=k0)
    cv.hline(10, 12, 31, sw3)  # sand filter layer
    cv.hline(10, 12, 32, sw3)
    cv.hline(10, 12, 33, k2)   # activated charcoal layer
    cv.hline(10, 12, 34, k1)
    cv.hline(10, 12, 35, gl5)  # filtered clean cyan water
    cv.set(10, 31, gl6)        # glass highlight
    cv.set(10, 35, gl6)

    # Copper elbow pipe & gleaming brass tap (x=13..18, y=35..39)
    cv.hline(13, 16, 36, or3)
    cv.hline(13, 16, 37, or2)
    # Brass tap valve & T-handle
    cv.hline(15, 17, 34, yl5)
    cv.set(16, 35, yl4)
    cv.rect(16, 36, 18, 37, fill=yl4)
    cv.set(18, 38, yl3)
    # Dripping water droplet!
    cv.set(18, 40, gl6)

    # Galvanized Catch Bucket on ground under tap (x=15..22, y=40..45)
    cv.rect(15, 41, 22, 45, fill=st3, outline=k0)
    cv.vline(16, 42, 44, st4)
    cv.vline(21, 42, 44, st1)
    # 3px elliptical water top of bucket (y=39..41)
    cv.rect(15, 39, 22, 41, fill=gl4, outline=st2)
    cv.hline(16, 21, 40, gl5)
    cv.set(17, 40, gl6)

    # -----------------------------------------------------------------------
    # Upper Elevated Blue HDPE Water Cistern (x=6..25, y=6..25 — Class A cylinder!)
    # -----------------------------------------------------------------------
    # Cylindrical molded blue plastic body (x=6..25, y=9..25)
    for y in range(9, 26):
        for x in range(6, 26):
            if x == 6 or x == 25:
                col = nv0
            elif x in (7, 8):
                col = bl3
            elif x in (9, 10, 11):
                col = bl4
            elif x in (12, 13, 14, 15, 16):
                col = bl3
            elif x in (17, 18, 19, 20):
                col = bl2
            else:
                col = bl1
            cv.set(x, y, col)
    # Left specular highlight column on tank
    cv.vline(9, 11, 23, bl5)

    # Galvanized/rusted retaining hoop straps around tank (y=14..15 and y=20..21)
    for sy in (14, 20):
        cv.hline(6, 25, sy, st4)
        cv.hline(6, 25, sy + 1, st1)
        cv.set(8, sy, st5)
        cv.set(18, sy, ch3)
        cv.set(19, sy, ch2)

    # Silver duct-tape repair patch on tank front (x=12..15, y=16..18)
    cv.rect(12, 16, 15, 18, fill=cw3)
    cv.hline(12, 15, 16, cw4)

    # Vertical sight-glass water level gauge on right front (x=21..22, y=12..23)
    cv.rect(21, 12, 22, 23, fill=gl2, outline=nv0)
    cv.vline(21, 15, 22, gl5)
    cv.set(21, 15, gl6)

    # 3/4 Elliptical Cistern Top Cap (x=6..25, y=6..11 — 6px deep top face!)
    cv.ellipse(15.5, 8.5, 9.6, 2.8, fill=bl4, outline=nv0)
    cv.hline(9, 21, 7, bl5)
    cv.hline(10, 18, 8, bl5)
    # Dark circular screw-cap inspection lid on tank top (x=16..20, y=7..9)
    cv.rect(16, 7, 20, 9, fill=k2, outline=k0)
    cv.hline(17, 19, 7, st3)

    # Improvised Corrugated Tin Rainwater Catchment Funnel & PVC Elbow (top-left, x=3..13, y=2..8)
    # Funnel cone & 4px 3/4 elliptical top mouth (x=3..11, y=2..5)
    cv.ellipse(7.0, 3.5, 4.2, 1.7, fill=k1, outline=st4)
    cv.hline(4, 10, 2, st5)
    cv.line(4, 5, 6, 7, st3)
    cv.line(10, 5, 8, 7, st2)
    cv.vline(7, 5, 7, st4)
    # Pipe elbow feeding into tank top at (12, 8)
    cv.hline(7, 12, 7, cw4)
    cv.hline(7, 12, 8, st2)
    cv.vline(12, 7, 9, cw3)
    cv.set(12, 9, nv0)

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w03-slm-scrap.png (48x32, 3x2, Class A)
#    폐기된 로봇 부품·고철 더미:
#    Jumbled heap of broken droid limbs, CRT monitors, and rusted corrugated panels.
# ---------------------------------------------------------------------------
def draw_slm_scrap(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    as0 = pal.c("asphalt", 0)
    st1, st2, st3, st4, st5, st6 = [pal.c("steel", i) for i in range(1, 7)]
    ch1, ch2, ch3, ch4, ch5 = [pal.c("cha", i) for i in range(1, 6)]
    sn2, sn3, sn4, sn5 = [pal.c("stone", i) for i in range(2, 6)]
    cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(2, 6)]
    gl0, gl1, gl2, gl5 = pal.c("glass", 0), pal.c("glass", 1), pal.c("glass", 2), pal.c("glass", 5)
    tl3, tl4, tl5 = pal.c("teal", 3), pal.c("teal", 4), pal.c("teal", 5)
    pk3, pk4, pk5 = pal.c("pink", 3), pal.c("pink", 4), pal.c("pink", 5)
    or3, or4, or5 = pal.c("orange", 3), pal.c("orange", 4), pal.c("orange", 5)
    yl3, yl4 = pal.c("yellow", 3), pal.c("yellow", 4)
    rd4 = pal.c("red", 4)

    # Ground opaque shadow under heap (x=3..45, y=26..30)
    cv.ellipse(24.0, 27.0, 20.5, 3.2, fill=as0)
    cv.hline(7, 42, 29, k0)

    # -----------------------------------------------------------------------
    # Base Layer: Rusted Corrugated Iron Panel & Bent Steel I-Beam (x=3..44, y=15..28)
    # -----------------------------------------------------------------------
    pts_panel = [(4, 18), (24, 14), (43, 17), (41, 27), (15, 28), (3, 25)]
    cv.poly_fill(pts_panel, ch2)
    # Corrugated diagonal/vertical ridges on base scrap sheet
    for rx in range(6, 41, 3):
        cv.line(rx, 17, rx - 1, 26, ch4)
        cv.line(rx + 1, 17, rx, 26, ch1)
    # Metallic silver exposed patch on right corrugated sheet
    cv.rect(31, 16, 41, 23, fill=st2, outline=k0)
    for rx in range(32, 41, 2):
        cv.vline(rx, 17, 22, st4)

    # Rusted Cog / Gear Wheel wedged at bottom-left (x=3..10, y=20..27)
    cv.ellipse(6.5, 23.5, 3.3, 3.0, fill=ch3, outline=k0)
    for gx, gy in ((6, 20), (7, 20), (3, 23), (10, 23), (6, 27), (4, 21), (9, 21)):
        cv.set(gx, gy, ch4)
    cv.rect(6, 23, 7, 24, fill=k0)

    # -----------------------------------------------------------------------
    # Sub-object A: Cracked Vintage Cyberpunk CRT Monitor (x=7..21, y=7..23 — Class A!)
    # 5px deep 3/4 top face (y=7..11) + 1px bezel lip (y=12) + front CRT face (y=13..23)
    # -----------------------------------------------------------------------
    cv.rect(7, 7, 21, 11, fill=sn4, outline=k0)
    cv.hline(8, 20, 8, sn5)
    # Cooling vent slots on CRT top face
    for vx in (10, 12, 14, 16, 18):
        cv.set(vx, 9, sn2)
    # 1px front top bezel edge
    cv.hline(7, 21, 12, sn5)
    # Front CRT housing (x=7..21, y=13..23)
    cv.rect(7, 13, 21, 23, fill=sn3, outline=k0)
    cv.vline(8, 13, 22, sn4)
    cv.vline(20, 13, 22, sn2)
    # Recessed dark curved CRT glass screen (x=9..18, y=14..20)
    cv.rect(9, 14, 18, 20, fill=gl0, outline=k1)
    cv.hline(10, 15, 15, gl1)
    # Residual cyan glitch scanline + diagonal glass crack
    cv.hline(10, 14, 17, tl4)
    cv.set(12, 17, tl5)
    cv.line(15, 14, 12, 19, gl5)
    cv.line(13, 17, 16, 19, gl2)
    # Power button & red LED on lower bezel
    cv.set(19, 21, rd4)
    cv.hline(10, 13, 21, sn2)

    # -----------------------------------------------------------------------
    # Sub-object B: Discarded Cybernetic Droid Torso & Head (x=21..36, y=5..21 — Class A!)
    # -----------------------------------------------------------------------
    # Droid chest armor block: 5px 3/4 top plate (x=22..35, y=5..9)
    cv.rect(22, 5, 35, 9, fill=cw3, outline=k0)
    cv.hline(23, 34, 6, cw5)
    # Orange corporate robotics stripe on top armor
    cv.rect(25, 6, 27, 9, fill=or4)
    cv.set(26, 6, or5)
    # 1px front chest ridge (y=10) + front torso housing (y=11..19)
    cv.hline(22, 35, 10, cw4)
    cv.rect(22, 11, 35, 19, fill=cw2, outline=k0)
    # Exposed dark cyber-rib cavity & sparking wires
    cv.rect(24, 13, 29, 18, fill=k1)
    cv.hline(25, 28, 14, st3)
    cv.hline(25, 28, 16, st2)
    cv.set(26, 15, tl5)

    # Tilted Droid Head resting at right of chest (x=29..36, y=11..18)
    cv.rect(29, 11, 36, 13, fill=cw4, outline=k0)
    cv.rect(29, 14, 36, 18, fill=cw3, outline=k0)
    # Dark optical visor slit with one glowing magenta eye
    cv.hline(30, 35, 15, k0)
    cv.hline(30, 35, 16, k0)
    cv.set(33, 15, pk5)
    cv.set(34, 15, pk4)
    cv.set(31, 16, pk3)

    # -----------------------------------------------------------------------
    # Sub-object C: Detached Articulated Servo Arm & Pincer Claw (x=23..44, y=19..28)
    # -----------------------------------------------------------------------
    # Brass shoulder/elbow rotary joint (x=24..27, y=20..23)
    cv.rect(24, 20, 27, 23, fill=yl3, outline=k0)
    cv.set(25, 21, yl4)
    # Hydraulic forearm cylinder extending right (x=28..37, y=21..25)
    cv.rect(28, 21, 37, 22, fill=st5, outline=k0)
    cv.rect(28, 23, 37, 25, fill=st3, outline=k0)
    cv.hline(29, 36, 22, st6)
    cv.rect(32, 21, 33, 25, fill=or4, outline=k0)  # hazard band
    # 3-fingered mechanical pincer claw at x=38..44, y=20..27
    cv.rect(38, 22, 40, 25, fill=st2, outline=k0)
    cv.line(40, 22, 43, 20, st5)
    cv.line(43, 20, 44, 22, st4)
    cv.line(40, 25, 43, 27, st3)
    cv.line(43, 27, 44, 25, st2)

    # Spilled neon cyan/copper cables snaking across front of pile
    cv.line(18, 23, 23, 26, tl4)
    cv.line(23, 26, 28, 26, tl3)
    cv.line(15, 24, 19, 27, or4)
    cv.line(20, 27, 22, 25, pk4)

    return cv


# ---------------------------------------------------------------------------
# 5. cp-w03-slm-bed.png (32x32, 2x2, Class A)
#    팔레트 위 낡은 매트리스·침낭:
#    Worn stained mattress laid over wooden shipping pallets with patched sleeping bag.
# ---------------------------------------------------------------------------
def draw_slm_bed(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 32, pal)
    k0, k1 = pal.c("kuro", 0), pal.c("kuro", 1)
    as0 = pal.c("asphalt", 0)
    wd1, wd2, wd3, wd4, wd5 = [pal.c("wood", i) for i in range(1, 6)]
    cd3, cd4, cd5 = pal.c("cedar", 3), pal.c("cedar", 4), pal.c("cedar", 5)
    dw0, dw1 = pal.c("darkwood", 0), pal.c("darkwood", 1)
    kn1, kn2, kn3, kn4 = [pal.c("kinari", i) for i in range(1, 5)]
    sn2, sn3 = pal.c("stone", 2), pal.c("stone", 3)
    cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(2, 6)]
    md1, md2, md3, md4, md5 = [pal.c("midori", i) for i in range(1, 6)]
    or3, or4, or5 = pal.c("orange", 3), pal.c("orange", 4), pal.c("orange", 5)
    pk2, pk3, pk4 = pal.c("pink", 2), pal.c("pink", 3), pal.c("pink", 4)
    bl2, bl3, bl4 = pal.c("blue", 2), pal.c("blue", 3), pal.c("blue", 4)
    cr4, cr5 = pal.c("cream", 4), pal.c("cream", 5)
    st3 = pal.c("steel", 3)

    # Down-right ground shadow (x=3..30, y=28..30)
    cv.rect(4, 28, 30, 30, fill=as0)
    cv.rect(28, 12, 30, 29, fill=as0)

    # -----------------------------------------------------------------------
    # Wooden Shipping Pallet Base (x=2..29, y=9..28)
    # -----------------------------------------------------------------------
    # Visible pallet top deck slats peeking around mattress perimeter (x=2..29, y=9..24)
    cv.rect(2, 9, 29, 24, fill=wd3, outline=dw0)
    for py in range(10, 24, 3):
        cv.hline(3, 28, py, cd4)
        cv.hline(3, 28, py + 1, wd4)
        cv.hline(3, 28, py + 2, wd1)
    # Nail heads on visible left/right pallet slat ends
    for py in (11, 17, 23):
        cv.set(3, py, st3)
        cv.set(28, py, st3)

    # Pallet 3/4 Front Edge & Forklift Slots (y=25..28)
    cv.hline(2, 29, 25, cd5)
    # Bottom runner board (y=28)
    cv.hline(2, 29, 28, wd2)
    # Dark hollow forklift cavities (y=26..27)
    cv.rect(3, 26, 28, 27, fill=dw0)
    # Three solid wooden pallet blocks (left x=2..6, center x=14..17, right x=25..29)
    for bx0, bx1 in ((2, 6), (14, 17), (25, 29)):
        cv.rect(bx0, 25, bx1, 28, fill=wd4, outline=dw0)
        cv.hline(bx0 + 1, bx1 - 1, 26, cd4)

    # -----------------------------------------------------------------------
    # Worn Stained Mattress on Pallet (x=4..27, y=5..24 — Class A!)
    # 15px deep 3/4 top surface (y=5..19) + 1px piping seam (y=20) + 4px front wall (y=21..24)
    # -----------------------------------------------------------------------
    cv.rect(4, 5, 27, 19, fill=kn3, outline=dw1)
    cv.hline(5, 26, 6, kn4)
    cv.vline(5, 6, 18, kn4)
    # Water stain & tufting dimples on exposed upper mattress fabric
    cv.rect(16, 7, 21, 10, fill=sn3)
    cv.set(18, 8, sn2)
    cv.set(23, 8, kn2)
    # Mattress front piping & 4px front sidewall (y=20..24)
    cv.hline(4, 27, 20, kn4)
    cv.rect(4, 21, 27, 24, fill=kn2, outline=dw1)
    cv.hline(5, 26, 21, kn3)
    cv.hline(5, 26, 23, kn1)

    # Plump Worn Pillow at Top-Left Head of Bed (x=5..15, y=4..10)
    cv.rect(5, 4, 15, 9, fill=cw4, outline=k1)
    cv.hline(6, 14, 5, cw5)
    cv.vline(6, 5, 8, cw5)
    # Head dent & shadow crease in center of pillow
    cv.hline(8, 12, 7, cw3)
    cv.set(10, 7, cw2)
    # Front plump face of pillow (y=9..10) + drop shadow onto mattress (y=11)
    cv.hline(6, 14, 9, cw3)
    cv.hline(5, 15, 10, k1)

    # -----------------------------------------------------------------------
    # Patched Cyberpunk Quilted Sleeping Bag Draped over Lower 2/3 (x=5..26, y=11..24)
    # -----------------------------------------------------------------------
    # Folded-back warm orange inner lining collar (x=6..25, y=11..13)
    cv.rect(6, 11, 25, 13, fill=or4, outline=dw1)
    cv.hline(7, 24, 11, or5)
    cv.hline(7, 24, 13, or3)

    # Main olive-teal quilted sleeping bag top (x=5..26, y=13..20) + front drape (y=21..23)
    cv.rect(5, 13, 26, 20, fill=md3, outline=k0)
    # Quilted horizontal baffles & top-left highlight folds
    cv.hline(6, 25, 14, md4)
    cv.hline(7, 19, 15, md5)
    cv.hline(6, 25, 16, md2)
    cv.hline(6, 25, 18, md4)
    cv.hline(6, 25, 19, md2)
    # Front drape overhanging mattress front edge (x=6..25, y=20..23)
    cv.rect(6, 20, 25, 23, fill=md2, outline=k0)
    cv.hline(7, 24, 20, md4)
    cv.hline(7, 24, 22, md1)

    # Stitched neon-faded fabric patches on sleeping bag
    # Faded magenta patch (x=18..23, y=14..17)
    cv.rect(18, 14, 23, 17, fill=pk3, outline=pk2)
    cv.hline(19, 22, 14, pk4)
    cv.set(18, 15, cr5)
    cv.set(23, 16, cr5)
    # Faded denim-blue patch (x=8..13, y=16..19)
    cv.rect(8, 16, 13, 19, fill=bl3, outline=bl2)
    cv.hline(9, 12, 16, bl4)
    cv.set(8, 17, cr4)
    cv.set(13, 18, cr4)

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w03-slm-wash.png (48x32, 3x2, Class A)
#    낡은 양동이·빨랫줄 임시 세탁대:
#    String of patched neon-faded clothes drying between iron pipes above wash buckets.
# ---------------------------------------------------------------------------
def draw_slm_wash(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    k0, k1 = pal.c("kuro", 0), pal.c("kuro", 1)
    as0 = pal.c("asphalt", 0)
    st1, st2, st3, st4, st5 = [pal.c("steel", i) for i in range(1, 6)]
    ch2, ch3 = pal.c("cha", 2), pal.c("cha", 3)
    cn1, cn2, cn3, cn4 = [pal.c("concrete", i) for i in range(1, 5)]
    cd3, cd4, cd5 = pal.c("cedar", 3), pal.c("cedar", 4), pal.c("cedar", 5)
    sw3, sw4 = pal.c("straw", 3), pal.c("straw", 4)
    tl1, tl2, tl3, tl4, tl5 = [pal.c("teal", i) for i in range(1, 6)]
    pk2, pk3, pk4, pk5 = [pal.c("pink", i) for i in range(2, 6)]
    nv1, nv2, nv3, nv4 = [pal.c("navy", i) for i in range(1, 5)]
    or1, or2, or3, or4, or5 = [pal.c("orange", i) for i in range(1, 6)]
    yl3, yl4 = pal.c("yellow", 3), pal.c("yellow", 4)
    gl3, gl4, gl5, gl6 = [pal.c("glass", i) for i in range(3, 7)]
    wh5, wh6 = pal.c("white", 5), pal.c("white", 6)
    cr3, cr5 = pal.c("cream", 3), pal.c("cream", 5)
    ti1, ti2 = pal.c("tile", 1), pal.c("tile", 2)

    # Ground shadows & soapy spill puddles (y=26..30)
    cv.rect(3, 28, 9, 30, fill=as0)
    cv.rect(40, 28, 46, 30, fill=as0)
    cv.ellipse(17.0, 28.5, 8.5, 2.0, fill=as0)
    cv.ellipse(31.0, 28.5, 5.5, 1.8, fill=as0)
    # Wet soapy water puddle on alley ground (x=21..27, y=28..30)
    cv.ellipse(24.0, 29.0, 3.2, 1.2, fill=ti1)
    cv.hline(23, 25, 29, ti2)
    cv.set(24, 29, gl5)

    # -----------------------------------------------------------------------
    # Left & Right Rusted Iron Laundry Posts in Concrete Block Anchors
    # -----------------------------------------------------------------------
    for px0 in (4, 42):
        # Concrete block anchor at base (3px top + 3px front)
        cv.rect(px0 - 2, 24, px0 + 3, 26, fill=cn3, outline=k0)
        cv.hline(px0 - 1, px0 + 2, 24, cn4)
        cv.rect(px0 - 2, 27, px0 + 3, 29, fill=cn1, outline=k0)
        # Vertical iron pipe pole (y=2..25)
        cv.vline(px0, 2, 25, st4)
        cv.vline(px0 + 1, 2, 25, st1)
        cv.vline(px0, 13, 17, ch3)
        cv.vline(px0 + 1, 13, 17, ch2)
        # Top T-bar crosspiece
        cv.hline(px0 - 1, px0 + 2, 2, st4)
        cv.hline(px0 - 1, px0 + 2, 3, k0)

    # Taut sagging clothesline wire across y=4..6
    cv.hline(5, 11, 4, sw4)
    cv.hline(12, 35, 5, sw4)
    cv.hline(36, 42, 4, sw4)

    # -----------------------------------------------------------------------
    # Hanging Neon-Faded Cyberpunk Clothes on Line (y=5..19)
    # -----------------------------------------------------------------------
    # 1) Patched Cyan Tech-Jacket / Hoodie (x=8..15, y=5..17)
    cv.rect(8, 6, 15, 15, fill=tl3, outline=k0)
    cv.vline(9, 6, 15, tl4)
    cv.hline(9, 14, 6, tl5)
    # Left & right hanging sleeves
    cv.rect(7, 7, 8, 14, fill=tl4, outline=k0)
    cv.rect(15, 7, 16, 14, fill=tl2, outline=k0)
    # Dark zipper center + yellow patched elbow
    cv.vline(11, 7, 15, nv1)
    cv.rect(13, 10, 14, 12, fill=yl4)
    cv.set(9, 4, cd5)
    cv.set(14, 5, cd5)

    # 2) Faded Magenta Street Tee (x=18..24, y=6..15)
    cv.rect(18, 6, 24, 15, fill=pk3, outline=k0)
    cv.hline(19, 23, 6, pk4)
    cv.vline(19, 7, 14, pk4)
    cv.set(17, 7, pk4)
    cv.set(17, 8, pk3)
    cv.set(25, 7, pk2)
    cv.set(25, 8, pk2)
    # Tiny cyan neon emblem on shirt chest
    cv.rect(20, 9, 22, 10, fill=tl5)
    cv.set(19, 5, cd5)
    cv.set(23, 5, cd5)

    # 3) Dark Patched Work Cargo Pants (x=27..33, y=6..19)
    cv.rect(27, 6, 33, 11, fill=nv3, outline=k0)
    cv.hline(28, 32, 6, nv4)
    # Left leg & right leg separated
    cv.rect(27, 11, 29, 19, fill=nv3, outline=k0)
    cv.vline(28, 7, 18, nv4)
    cv.rect(31, 11, 33, 19, fill=nv2, outline=k0)
    # Tan knee patch on left leg
    cv.rect(28, 13, 29, 15, fill=sw3)
    cv.set(28, 5, cd5)
    cv.set(32, 5, cd5)

    # 4) Striped Orange/Cream Rag Towel (x=35..40, y=5..14)
    cv.rect(35, 5, 40, 14, fill=cr3, outline=k0)
    cv.hline(36, 39, 5, cr5)
    cv.hline(36, 39, 8, or4)
    cv.hline(36, 39, 11, or3)
    cv.set(36, 4, cd5)
    cv.set(39, 4, cd5)

    # -----------------------------------------------------------------------
    # Ground Wash Tub + Washboard + Bucket (y=17..29 — Class A 3/4 Cylinders!)
    # -----------------------------------------------------------------------
    # Galvanized Metal Wash Tub (x=9..22, y=20..29)
    # Tub front wall (y=23..29)
    for y in range(23, 29):
        for x in range(10, 22):
            col = st4 if x in (11, 12) else (st3 if x < 18 else st2)
            cv.set(x, y, col)
    cv.vline(10, 22, 28, k0)
    cv.vline(21, 22, 28, k0)
    cv.hline(11, 20, 29, k0)
    cv.hline(11, 20, 25, st1)  # stamped tub rib
    # Side ring handles
    cv.set(9, 24, st3)
    cv.set(22, 24, st2)

    # 4px tall 3/4 elliptical soapy water top of wash tub (x=9..22, y=20..23)
    cv.ellipse(15.5, 21.5, 6.2, 2.0, fill=gl4, outline=st4)
    cv.hline(11, 20, 23, st5)
    # White soap suds clusters floating on tub water
    for sx, sy in ((13, 21), (14, 21), (17, 21), (18, 22), (19, 21)):
        cv.set(sx, sy, wh6)
    cv.set(15, 22, wh5)

    # Wooden & Ribbed-Zinc Washboard leaning out of left side of tub (x=11..16, y=17..22)
    cv.line(11, 17, 13, 22, cd5)
    cv.line(15, 17, 17, 22, cd3)
    cv.hline(11, 15, 17, cd4)
    for wy in (18, 19, 20, 21):
        c_rib = st5 if wy % 2 == 0 else st2
        cv.hline(12, 15, wy, c_rib)

    # Orange Plastic Rinse Bucket (x=27..34, y=21..29)
    cv.rect(27, 23, 34, 28, fill=or3, outline=k0)
    cv.vline(28, 24, 27, or4)
    cv.vline(33, 24, 27, or1)
    cv.hline(28, 33, 29, k0)
    # 3px elliptical water top of bucket (y=21..23)
    cv.rect(27, 21, 34, 23, fill=gl5, outline=or4)
    cv.hline(28, 33, 21, or5)
    cv.hline(28, 32, 22, gl6)
    # Wire handle & pink soap bar on small brick next to bucket (x=36..39, y=25..29)
    cv.rect(36, 26, 39, 29, fill=cn2, outline=k0)
    cv.rect(36, 25, 38, 26, fill=pk4)
    cv.set(37, 25, pk5)

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w03-slm-stove.png (32x32, 2x2, Class A)
#    폐자재 개조 간이 화덕·냄비:
#    Improvised cinderblock street stove heating a blackened soup pot.
# ---------------------------------------------------------------------------
def draw_slm_stove(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 32, pal)
    k0, k1, k2, k3 = [pal.c("kuro", i) for i in range(4)]
    as0 = pal.c("asphalt", 0)
    cn1, cn2, cn3, cn4, cn5 = [pal.c("concrete", i) for i in range(1, 6)]
    pv1, pv2, pv3 = pal.c("pavement", 1), pal.c("pavement", 2), pal.c("pavement", 3)
    st1, st2, st3, st4, st5 = [pal.c("steel", i) for i in range(1, 6)]
    cd3, cd4, cd5, cd6 = [pal.c("cedar", i) for i in range(3, 7)]
    dw0, dw2, dw3 = pal.c("darkwood", 0), pal.c("darkwood", 2), pal.c("darkwood", 3)
    rd2, rd3, rd4 = pal.c("red", 2), pal.c("red", 3), pal.c("red", 4)
    or2, or3, or4, or5 = [pal.c("orange", i) for i in range(2, 6)]
    yl4, yl5 = pal.c("yellow", 4), pal.c("yellow", 5)
    gr3, gr4 = pal.c("green", 3), pal.c("green", 4)
    cr5, cr6 = pal.c("cream", 5), pal.c("cream", 6)
    cw4, cw5 = pal.c("coolwhite", 4), pal.c("coolwhite", 5)

    # Ground shadow (x=4..29, y=27..30)
    cv.rect(5, 28, 29, 30, fill=as0)
    cv.rect(27, 18, 29, 29, fill=as0)

    # -----------------------------------------------------------------------
    # U-Shaped Improvised Cinderblock Street Hearth (x=4..27, y=14..29 — Class A!)
    # Left & right cinderblock walls each have a 5px deep 3/4 top face (y=14..18)
    # with hollow cinderblock core cavities, plus front masonry face (y=19..28)!
    # -----------------------------------------------------------------------
    # Dark firebox interior cavity (x=9..22, y=17..28)
    cv.rect(9, 17, 22, 28, fill=dw0, outline=k0)

    # Left Cinderblock Column (x=4..9, y=14..28)
    # 5px 3/4 top face (y=14..18)
    cv.rect(4, 14, 9, 18, fill=cn4, outline=k0)
    cv.hline(5, 8, 14, cn5)
    cv.rect(6, 15, 7, 16, fill=k0)  # hollow cinderblock cell
    # 1px front top edge (y=19) + front vertical block face (y=20..28)
    cv.hline(4, 9, 19, cn5)
    cv.rect(4, 20, 9, 28, fill=cn3, outline=k0)
    cv.vline(5, 20, 27, cn4)
    cv.hline(4, 9, 24, pv1)         # horizontal mortar joint between stacked blocks
    cv.vline(9, 20, 27, or2)        # warm inner firelight rim!

    # Right Cinderblock Column (x=22..27, y=14..28)
    # 5px 3/4 top face (y=14..18)
    cv.rect(22, 14, 27, 18, fill=cn3, outline=k0)
    cv.hline(23, 26, 14, cn4)
    cv.rect(24, 15, 25, 16, fill=k0)  # hollow cinderblock cell
    # 1px front top edge (y=19) + front vertical block face (y=20..28)
    cv.hline(22, 27, 19, cn4)
    cv.rect(22, 20, 27, 28, fill=cn2, outline=k0)
    cv.vline(26, 20, 27, cn1)
    cv.hline(22, 27, 24, pv1)
    cv.vline(22, 20, 27, or3)         # warm inner firelight rim!

    # Glowing charcoal, embers & flames inside front firebox (x=10..21, y=21..28)
    cv.rect(10, 24, 21, 27, fill=rd3)
    cv.rect(11, 23, 20, 26, fill=or4)
    cv.hline(12, 19, 25, yl4)
    cv.set(14, 24, yl5)
    cv.set(17, 25, cr6)
    cv.set(12, 22, or5)
    cv.set(15, 21, yl4)
    cv.set(18, 22, rd4)
    # Charred firewood sticks poking out front onto ground (y=27..29)
    cv.line(11, 29, 14, 27, dw3)
    cv.line(19, 29, 17, 27, dw2)
    cv.hline(10, 21, 28, pv2)

    # Iron rebar grill bars laid across cinderblocks (x=6..25, y=17..19)
    cv.hline(6, 25, 17, st3)
    cv.hline(6, 25, 19, st4)

    # -----------------------------------------------------------------------
    # Soot-Blackened Soup Pot on Grate (x=8..23, y=6..19 — Class A Cylinder!)
    # -----------------------------------------------------------------------
    # Loop side handles of pot (x=7..8 and x=23..24, y=11..14)
    cv.rect(7, 11, 8, 13, fill=st3, outline=k0)
    cv.rect(23, 11, 24, 13, fill=st2, outline=k0)

    # Cylindrical soot-blackened steel pot body (x=9..22, y=9..18)
    for y in range(9, 19):
        for x in range(9, 23):
            if x == 9 or x == 22:
                col = k0
            elif x in (10, 11):
                col = st2 if y < 15 else k2
            elif x in (12, 13, 14):
                col = k3 if y < 15 else k1
            elif x in (15, 16, 17, 18):
                col = k2 if y < 15 else k1
            else:
                col = k1 if y < 15 else k0
            cv.set(x, y, col)
    # Rounded bottom rim of pot sitting on grate with warm fire under-glow (y=18..19)
    cv.hline(10, 21, 18, or3)
    cv.hline(12, 19, 18, or4)
    cv.hline(10, 21, 19, k0)
    # Specular vertical metallic glint on upper-left of pot
    cv.vline(11, 10, 14, st3)

    # 6px tall 3/4 Elliptical Pot Opening & Bubbling Slum Stew (x=9..22, y=6..11)
    cv.ellipse(15.5, 8.5, 6.6, 2.6, fill=or3, outline=st3)
    cv.hline(11, 20, 6, st5)
    cv.hline(11, 20, 11, st4)
    # Rich bubbling spiced soup inside pot (x=11..20, y=7..10)
    cv.rect(11, 8, 20, 10, fill=or4)
    cv.hline(12, 19, 7, or3)
    # Scallion greens, tofu/noodle bits & bright boiling bubbles
    cv.set(13, 8, gr4)
    cv.set(17, 9, gr3)
    cv.set(15, 8, yl5)
    cv.set(14, 9, cr6)
    cv.set(18, 8, cr5)

    # Wooden ladle handle resting out of pot toward top-right (x=19..25, y=3..8)
    cv.line(18, 8, 24, 3, cd5)
    cv.line(19, 8, 25, 4, cd3)
    cv.set(24, 3, cd6)

    # Crisp pixel steam wisps rising above pot (y=1..4)
    cv.set(12, 4, cw4)
    cv.set(13, 3, cw5)
    cv.set(12, 2, cw4)
    cv.set(16, 4, cw5)
    cv.set(17, 3, cw4)
    cv.set(16, 1, cw4)

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w03-slm-dish.png (32x48, 2x3, Class A)
#    불법 해적 방송 개조 위성 안테나:
#    Scrap-welded rooftop pirate radio dish wrapped in copper wire and duct tape.
# ---------------------------------------------------------------------------
def draw_slm_dish(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(32, 48, pal)
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    as0 = pal.c("asphalt", 0)
    st1, st2, st3, st4, st5, st6 = [pal.c("steel", i) for i in range(1, 7)]
    ti1, ti2, ti3, ti4, ti5 = [pal.c("tile", i) for i in range(1, 6)]
    ch2, ch3, ch4 = pal.c("cha", 2), pal.c("cha", 3), pal.c("cha", 4)
    cn1, cn2, cn3, cn4, cn5 = [pal.c("concrete", i) for i in range(1, 6)]
    or2, or3, or4, or5 = [pal.c("orange", i) for i in range(2, 6)]
    cw2, cw3, cw4, cw5 = [pal.c("coolwhite", i) for i in range(2, 6)]
    tl3, tl4, tl5 = pal.c("teal", 3), pal.c("teal", 4), pal.c("teal", 5)
    pk3, pk4, pk5 = pal.c("pink", 3), pal.c("pink", 4), pal.c("pink", 5)
    yl4 = pal.c("yellow", 4)
    rd4 = pal.c("red", 4)
    gl6 = pal.c("glass", 6)

    # Ground shadow (x=4..29, y=43..46)
    cv.rect(5, 44, 28, 46, fill=as0)
    cv.ellipse(16.0, 44.5, 11.5, 2.0, fill=as0)

    # -----------------------------------------------------------------------
    # Base Structure: Tripod Steel Mount + Cinderblock Weight + Pirate Radio Box
    # -----------------------------------------------------------------------
    # Steel tripod crossbar & splayed legs (x=5..26, y=35..45)
    cv.line(14, 34, 6, 44, st3)
    cv.line(15, 34, 7, 44, k0)
    cv.line(16, 34, 25, 44, st2)
    cv.line(15, 34, 24, 44, k0)
    cv.hline(6, 25, 43, st2)
    cv.hline(6, 25, 44, k0)

    # Cinderblock ballast weight holding left tripod foot (x=4..11, y=36..44 — Class A!)
    # 4px 3/4 top face (y=36..39) + 5px front face (y=40..44)
    cv.rect(4, 36, 11, 39, fill=cn4, outline=k0)
    cv.hline(5, 10, 37, cn5)
    cv.set(6, 38, k0)
    cv.set(9, 38, k0)
    cv.rect(4, 40, 11, 44, fill=cn2, outline=k0)
    cv.hline(5, 10, 40, cn3)

    # Hacked Pirate Transmitter Box on Right (x=17..27, y=32..44 — Class A!)
    # 4px 3/4 top face (y=32..35)
    cv.rect(17, 32, 27, 35, fill=st4, outline=k0)
    cv.hline(18, 26, 33, st5)
    cv.rect(20, 33, 23, 34, fill=cw4)  # duct tape strip on box top
    # 1px front bezel lip (y=36) + front transceiver panel (y=37..44)
    cv.hline(17, 27, 36, st5)
    cv.rect(17, 37, 27, 44, fill=st2, outline=k0)
    # Glowing cyan frequency display & status LEDs
    cv.rect(19, 38, 23, 40, fill=k0)
    cv.hline(19, 22, 39, tl5)
    cv.set(25, 38, rd4)
    cv.set(25, 40, yl4)
    cv.hline(19, 25, 42, st1)

    # Central Vertical Scrap Mast wrapped in spiral copper wire (x=13..16, y=22..42)
    cv.rect(13, 22, 16, 42, fill=st3, outline=k0)
    cv.vline(14, 23, 41, st5)
    # Spiral copper coil wrapping & coax cable feeding into transmitter box
    for wy in (25, 28, 31, 34, 37):
        cv.hline(13, 16, wy, or4)
        cv.set(14, wy, or5)
    cv.line(16, 36, 18, 38, or3)
    # Silver duct-tape splice collar on mast (y=29..30)
    cv.rect(13, 29, 16, 30, fill=cw4)

    # -----------------------------------------------------------------------
    # 3/4 Parabolic Pirate Satellite Dish (x=4..27, y=3..25)
    # Tilted upward-right: visible 3px outer rim/back lip at top-left + concave bowl!
    # -----------------------------------------------------------------------
    # Outer back-left thickness rim (shifted -1,-1) for unmistakable 3/4 solid depth
    cv.ellipse(14.5, 13.5, 11.2, 9.8, fill=st2, outline=k0)
    cv.ellipse(15.0, 14.0, 11.0, 9.6, fill=st3, outline=k0)

    # Concave parabolic dish interior (cx=16.0, cy=14.5, rx=10.2, ry=8.8)
    for y in range(5, 25):
        for x in range(5, 28):
            nx = (x - 16.0) / 10.2
            ny = (y - 14.5) / 8.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Concave bowl lighting: top-left inner wall is shadowed, bottom-right inner curve catches light!
                dot = nx * 0.65 + ny * 0.75
                if d2 > 0.84:
                    col = st5 if (nx < 0 and ny < 0) else st4
                elif dot < -0.35:
                    col = ti1
                elif dot < 0.0:
                    col = ti2
                elif dot < 0.35:
                    col = ti3
                elif dot < 0.68:
                    col = ti4
                else:
                    col = ti5
                cv.set(x, y, col)
    # Clean outer rim outline of inner dish face
    cv.ellipse(16.0, 14.5, 10.3, 8.9, fill=None, outline=k0)
    # Top-left rim catchlight along outer dish lip
    for x in range(10, 20):
        for y in range(4, 8):
            if cv.get(x, y) == st3:
                cv.set(x, y, st5)

    # Radial stamped ribs & rust patches on parabolic dish
    cv.line(15, 14, 8, 9, ti1)
    cv.line(15, 14, 24, 18, ti3)
    cv.line(15, 14, 12, 22, ti2)
    # Rust patch on upper-right rim & lower-left edge
    cv.rect(20, 7, 23, 9, fill=ch3)
    cv.set(21, 8, ch4)
    cv.rect(7, 17, 9, 19, fill=ch2)

    # Duct-tape X-repair patch inside left bowl (x=8..12, y=12..15)
    cv.line(8, 12, 12, 15, cw4)
    cv.line(8, 13, 12, 16, cw3)
    cv.line(12, 12, 8, 15, cw5)

    # Neon-magenta pirate broadcast lightning/skull stencil on lower-right bowl (x=18..22, y=15..20)
    cv.line(21, 15, 18, 18, pk5)
    cv.hline(18, 21, 18, pk4)
    cv.line(21, 18, 19, 21, pk5)

    # Central dish hub mounting boss (x=14..16, y=13..15)
    cv.rect(14, 13, 16, 15, fill=st2, outline=k0)
    cv.set(15, 14, or4)

    # Three Feedhorn Struts + Copper-Wrapped LNB Waveguide Can & Neon Beacon (x=18..24, y=7..13)
    cv.line(9, 8, 20, 10, st4)
    cv.line(12, 22, 20, 11, st4)
    cv.line(25, 15, 21, 11, st3)
    # Tin-can improvised LNB feedhorn wrapped with copper coils (x=19..23, y=8..11)
    cv.rect(19, 8, 23, 11, fill=st4, outline=k0)
    cv.vline(20, 8, 11, or4)
    cv.vline(22, 8, 11, or5)
    cv.set(19, 9, st6)
    # Glowing pirate cyan/white broadcast tip
    cv.set(23, 8, tl5)
    cv.set(24, 7, gl6)
    cv.set(24, 8, tl4)
    cv.set(23, 7, tl4)

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w03-slm-bar.png (48x32, 3x2, Class A)
#    폐타이어·철근 용접 빈민가 바리케이드:
#    Ramshackle street barricade built from tires, corrugated steel, and warning signs.
# ---------------------------------------------------------------------------
def draw_slm_bar(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    k0, k1, k2 = pal.c("kuro", 0), pal.c("kuro", 1), pal.c("kuro", 2)
    as0, as1, as2, as3, as4 = [pal.c("asphalt", i) for i in range(5)]
    st1, st2, st3, st4, st5 = [pal.c("steel", i) for i in range(1, 6)]
    ch1, ch2, ch3, ch4, ch5 = [pal.c("cha", i) for i in range(1, 6)]
    wd2, wd3, wd4, wd5 = [pal.c("wood", i) for i in range(2, 6)]
    yl2, yl3, yl4, yl5 = [pal.c("yellow", i) for i in range(2, 6)]
    or3, or4, or5 = pal.c("orange", 3), pal.c("orange", 4), pal.c("orange", 5)
    rd3, rd4, rd5 = pal.c("red", 3), pal.c("red", 4), pal.c("red", 5)
    pk4, pk5 = pal.c("pink", 4), pal.c("pink", 5)
    cr6 = pal.c("cream", 6)

    # Ground opaque shadow across full 3-tile width (x=2..46, y=27..30)
    cv.rect(3, 28, 45, 30, fill=as0)
    cv.hline(5, 44, 27, k0)

    def draw_tire(cx: int, top_y: int, rx: int) -> None:
        """Draw a thick 3/4 cylindrical rubber truck tire (6px top ellipse + 6px tread front)."""
        # Sidewall / front tread cylinder (y = top_y+3 .. top_y+9)
        for ty in range(top_y + 3, top_y + 10):
            for tx in range(cx - rx, cx + rx + 1):
                if tx == cx - rx or tx == cx + rx:
                    c_t = k0
                elif tx < cx - rx // 2:
                    c_t = as3
                elif tx <= cx + rx // 3:
                    c_t = as2
                else:
                    c_t = as1
                cv.set(tx, ty, c_t)
        cv.hline(cx - rx + 1, cx + rx - 1, top_y + 10, k0)
        # Vertical tire tread blocks across front wall
        for tx in range(cx - rx + 2, cx + rx - 1, 2):
            cv.vline(tx, top_y + 6, top_y + 9, k0)
        # 6px tall 3/4 elliptical top face
        cv.ellipse(float(cx), float(top_y + 3), float(rx), 2.8, fill=as3, outline=k0)
        cv.hline(cx - rx + 2, cx + 1, top_y + 1, as4)
        # Dark hollow rim opening in center
        cv.ellipse(float(cx), float(top_y + 3), float(max(2, rx - 3)), 1.3, fill=k0)

    # -----------------------------------------------------------------------
    # Right Stacked Tire Buttress (x=34..45, y=14..28)
    # -----------------------------------------------------------------------
    draw_tire(39, 18, 6)
    draw_tire(38, 12, 5)

    # -----------------------------------------------------------------------
    # Central Corrugated Steel & Timber Barricade Wall (x=12..36, y=4..29 — Class A!)
    # -----------------------------------------------------------------------
    # Jagged welded rebar spikes jutting upward along top back (y=3..9)
    for sx, top_sy in ((15, 4), (19, 3), (24, 4), (29, 3), (33, 5)):
        cv.line(sx, 9, sx - 1, top_sy, ch4)
        cv.line(sx + 1, 9, sx, top_sy + 1, ch2)
        cv.set(sx - 1, top_sy, st4)

    # Thick 5px 3/4 Top Beam / Header Cap of Barricade (x=12..36, y=8..12)
    cv.rect(12, 8, 36, 12, fill=wd4, outline=k0)
    cv.hline(13, 35, 9, wd5)
    cv.hline(13, 35, 11, wd3)
    # Welded steel angle-brackets & bolts clamping the top beam
    for bx in (14, 24, 34):
        cv.rect(bx, 8, bx + 1, 12, fill=st4)
        cv.set(bx, 9, st5)

    # Blinking Amber Hazard Beacon mounted on right of top beam (x=30..33, y=5..8)
    cv.rect(30, 5, 33, 7, fill=or4, outline=k0)
    cv.set(31, 5, cr6)
    cv.set(32, 6, yl5)
    cv.hline(30, 33, 8, st2)

    # 1px front lip (y=13) + Front Corrugated Iron Shield (x=12..36, y=13..28)
    cv.hline(12, 36, 13, st4)
    cv.rect(12, 14, 36, 28, fill=st2, outline=k0)
    for cx in range(14, 35, 3):
        cv.vline(cx, 14, 27, st4)
        cv.vline(cx + 1, 14, 27, st2)
        cv.vline(cx + 2, 14, 27, st1)
    # Rust patches on corrugated shield
    cv.rect(13, 21, 18, 27, fill=ch3)
    cv.vline(15, 21, 27, ch4)
    cv.rect(31, 15, 35, 20, fill=ch2)

    # Welded diagonal rebar brace & front stabilizer steel feet (y=25..29)
    cv.line(13, 14, 35, 27, ch3)
    cv.line(13, 15, 34, 27, ch1)
    for fx in (15, 32):
        cv.rect(fx, 25, fx + 2, 29, fill=st3, outline=k0)
        cv.set(fx + 1, 26, st5)

    # Bolted Yellow/Black Hazard Warning Sign + Neon-Pink Graffiti "X" (x=18..31, y=14..24)
    cv.rect(18, 14, 31, 24, fill=yl4, outline=k0)
    cv.hline(19, 30, 15, yl5)
    # Diagonal dark hazard stripes along top & bottom border of sign
    for hx in range(19, 30, 3):
        cv.set(hx, 15, k1)
        cv.set(hx + 1, 16, k1)
        cv.set(hx, 22, k1)
        cv.set(hx + 1, 23, k1)
    # Bold red/neon-magenta warning "X" stenciled across center of sign
    cv.line(21, 16, 28, 22, rd4)
    cv.line(22, 16, 28, 21, pk5)
    cv.line(28, 16, 21, 22, rd4)
    cv.line(27, 16, 21, 21, pk4)

    # -----------------------------------------------------------------------
    # Left Heavy Stacked Truck Tires & Barbed Scrap Coil (x=2..15, y=10..28)
    # -----------------------------------------------------------------------
    draw_tire(8, 18, 6)
    draw_tire(9, 11, 6)

    # Coiled barbed/scrap wire looped across right tire & shield junction (x=35..43, y=9..15)
    cv.ellipse(38.0, 12.0, 3.0, 2.5, fill=None, outline=st4)
    cv.ellipse(41.0, 13.0, 2.8, 2.2, fill=None, outline=st3)
    cv.set(38, 9, st5)
    cv.set(42, 11, st5)

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w03-slm-plank.png (48x32, 3x2, Class C, decal=true)
#     진흙 위 깐 철판·합판 임시 발판(바닥):
#     Walkable mismatched steel plate and weathered plywood laid over muddy alley ground.
#     NOTE: Calm walkable floor contrast so characters read crisply on top!
# ---------------------------------------------------------------------------
def draw_slm_plank(pal: Palette) -> PixelCanvas:
    cv = PixelCanvas(48, 32, pal)
    so0, so1, so2, so3 = [pal.c("soil", i) for i in range(4)]
    ea0, ea1, ea2 = pal.c("earth", 0), pal.c("earth", 1), pal.c("earth", 2)
    wd2, wd3, wd4 = pal.c("wood", 2), pal.c("wood", 3), pal.c("wood", 4)
    dw2, dw3, dw4, dw5 = [pal.c("darkwood", i) for i in range(2, 6)]
    tm0, tm1, tm2, tm3, tm4, tm5 = [pal.c("tarmac", i) for i in range(6)]
    st1, st2, st3 = pal.c("steel", 1), pal.c("steel", 2), pal.c("steel", 3)
    ti1, ti2 = pal.c("tile", 1), pal.c("tile", 2)
    ch2, ch3 = pal.c("cha", 2), pal.c("cha", 3)
    sw2, sw3 = pal.c("straw", 2), pal.c("straw", 3)

    # -----------------------------------------------------------------------
    # 1) Organic Muddy Alley Footprint & Wet Puddle Pockets (x=1..46, y=2..29)
    # -----------------------------------------------------------------------
    mud_pts = [
        (5, 3), (20, 2), (37, 4), (45, 7), (46, 17), (44, 27),
        (30, 29), (14, 29), (3, 27), (1, 18), (2, 7),
    ]
    cv.poly_fill(mud_pts, so1)
    # Inner wet rutted mud variation (2~4px calm clusters, no 1px noisy speckles)
    for mx, my, mw, mh, mc in (
        (4, 5, 10, 4, so2), (18, 3, 12, 4, ea0), (33, 5, 9, 4, so2),
        (6, 25, 14, 3, so0), (26, 25, 15, 3, so0), (2, 14, 6, 4, ea0),
    ):
        cv.rect(mx, my, mx + mw - 1, my + mh - 1, fill=mc)

    # Small rainwater puddle peeking through mud gap at top-center & bottom-left
    cv.rect(19, 14, 24, 17, fill=ti1)
    cv.hline(20, 23, 15, ti2)
    cv.rect(5, 26, 9, 27, fill=ti1)
    cv.hline(6, 8, 26, ti2)

    # -----------------------------------------------------------------------
    # 2) Weathered Salvaged Plywood & Timber Planks on Left (x=3..26, y=4..26)
    # -----------------------------------------------------------------------
    # Upper wide plywood board (x=4..25, y=4..14)
    cv.rect(4, 4, 25, 13, fill=wd3, outline=dw2)
    cv.hline(5, 24, 5, wd4)
    # Calm horizontal wood-grain bands (8px-style plank courses)
    cv.hline(5, 24, 8, dw4)
    cv.hline(6, 18, 9, wd4)
    cv.hline(9, 23, 11, ea1)
    cv.hline(5, 24, 13, dw3)
    # 1px south thickness lip of upper board sitting in mud (y=14)
    cv.hline(4, 25, 14, so0)
    # Broken notched corner at top-right of plywood
    cv.rect(23, 4, 25, 5, fill=so1)
    # Corner nail heads
    for nx, ny in ((6, 6), (6, 12), (22, 7), (22, 12)):
        cv.set(nx, ny, tm1)

    # Lower salvaged twin timber planks (x=3..24, y=16..26)
    # Plank A (y=16..20)
    cv.rect(3, 16, 24, 20, fill=dw5, outline=dw2)
    cv.hline(4, 23, 17, wd4)
    cv.hline(7, 19, 18, ea2)
    cv.hline(3, 24, 21, so0)  # 1px gap/mud groove between planks
    # Plank B (y=22..25 + 1px south thickness bevel at y=26)
    cv.rect(4, 22, 25, 25, fill=wd3, outline=dw2)
    cv.hline(5, 23, 23, wd4)
    cv.hline(10, 21, 24, dw4)
    cv.hline(4, 25, 26, so0)
    for nx, ny in ((5, 18), (22, 18), (6, 24), (23, 24)):
        cv.set(nx, ny, tm1)

    # -----------------------------------------------------------------------
    # 3) Overlapping Salvaged Diamond-Tread Steel Deck Plate on Right (x=22..44, y=6..25)
    # -----------------------------------------------------------------------
    # Cast overlap shadow onto plywood at x=21, y=7..25
    cv.vline(21, 7, 25, dw2)

    # Steel deck plate top surface (x=22..44, y=6..24) + 1px front thickness bevel (y=25)
    cv.rect(22, 6, 44, 24, fill=tm3, outline=tm0)
    cv.hline(23, 43, 7, tm5)
    cv.vline(23, 7, 23, tm4)
    # 1px south thickness edge of heavy steel plate (y=25) + mud contact (y=26)
    cv.hline(22, 44, 25, st1)
    cv.hline(23, 44, 26, so0)

    # Calm 2px staggered diamond-tread lugs across steel plate
    for ty in range(9, 23, 3):
        offset = 0 if ((ty - 9) // 3) % 2 == 0 else 2
        for tx in range(25 + offset, 41, 4):
            cv.set(tx, ty, st3)
            cv.set(tx + 1, ty, tm2)

    # Weathered rust patches along left weld seam & bottom corner
    cv.rect(23, 13, 26, 16, fill=ch3)
    cv.hline(24, 25, 14, so3)
    cv.rect(34, 21, 39, 23, fill=ch2)
    cv.hline(35, 38, 22, ch3)

    # Faded yellow industrial hazard stripe remnant along right edge of steel plate (x=41..43)
    for hy in range(8, 23, 4):
        cv.rect(41, hy, 42, hy + 1, fill=sw3)
        cv.rect(41, hy + 2, 42, hy + 3, fill=tm1)
    cv.set(41, 21, sw2)

    # Corner bolt holes in steel plate
    for bx, by in ((24, 8), (42, 7), (24, 23), (42, 23)):
        cv.set(bx, by, tm0)

    return cv


# ---------------------------------------------------------------------------
# Batch manifest & 5x2 preview_4x.png builder (4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[Palette], PixelCanvas]]] = [
    ("cp-w03-slm-shack.png", 64, 48, "Class A", draw_slm_shack),
    ("cp-w03-slm-fire.png", 32, 32, "Class A", draw_slm_fire),
    ("cp-w03-slm-water.png", 32, 48, "Class A", draw_slm_water),
    ("cp-w03-slm-scrap.png", 48, 32, "Class A", draw_slm_scrap),
    ("cp-w03-slm-bed.png", 32, 32, "Class A", draw_slm_bed),
    ("cp-w03-slm-wash.png", 48, 32, "Class A", draw_slm_wash),
    ("cp-w03-slm-stove.png", 32, 32, "Class A", draw_slm_stove),
    ("cp-w03-slm-dish.png", 32, 48, "Class A", draw_slm_dish),
    ("cp-w03-slm-bar.png", 48, 32, "Class A", draw_slm_bar),
    ("cp-w03-slm-plank.png", 48, 32, "Class C decal", draw_slm_plank),
]


def build_preview_4x(saved_paths: list[tuple[Path, str]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 24, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (sp, cls_label) in enumerate(saved_paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(36, 36, 54, 255),
            outline=(72, 78, 104, 255),
        )
        st_x0, st_y0, st_x1, st_y1 = x0 + 12, y0 + 28, x0 + cell_w - 13, y0 + cell_h - 13
        tile = 12
        for ty in range(st_y0, st_y1, tile):
            for tx in range(st_x0, st_x1, tile):
                even = ((tx - st_x0) // tile + (ty - st_y0) // tile) % 2 == 0
                fill_c = (44, 46, 66, 255) if even else (38, 40, 58, 255)
                draw.rectangle([tx, ty, min(tx + tile - 1, st_x1), min(ty + tile - 1, st_y1)], fill=fill_c)
        draw.rectangle([st_x0, st_y0, st_x1, st_y1], outline=(62, 68, 92, 255))

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        header = f"{idx + 1}. {sp.stem} ({w}x{h}, {cls_label})"
        draw.text((x0 + 12, y0 + 11), header[:40], fill=(228, 234, 246, 255))

        # 4x NEAREST centered in main stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px4 = st_x0 + ((st_x1 - st_x0) - im4.width) // 2
        py4 = st_y0 + ((st_y1 - st_y0) - im4.height) // 2
        sheet.alpha_composite(im4, (px4, py4))

        # 1x inset box in top-right corner of stage
        in_w, in_h = w + 10, h + 16
        ix0 = st_x1 - in_w - 4
        iy0 = st_y0 + 4
        draw.rectangle(
            [ix0, iy0, ix0 + in_w, iy0 + in_h],
            fill=(26, 28, 42, 255),
            outline=(92, 138, 168, 255),
        )
        draw.text((ix0 + 3, iy0 + 1), "1x", fill=(164, 220, 192, 255))
        sheet.alpha_composite(im, (ix0 + 5, iy0 + 12))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")


def main() -> None:
    pal = Palette(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[Path, str]] = []
    for fname, exp_w, exp_h, cls_label, builder in ITEMS:
        cv = builder(pal)
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}"
        out_p = PIECES_DIR / fname
        cv.save(out_p)
        saved.append((out_p, cls_label))
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(saved, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
