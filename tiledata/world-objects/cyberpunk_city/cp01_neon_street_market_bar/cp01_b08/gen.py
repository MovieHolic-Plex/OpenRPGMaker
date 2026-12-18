#!/usr/bin/env python3
"""Strict 1-pass generator for cp01_b08 — Cyberpunk Capsule Hotel & Micro-Apartment Furniture (10 items).

World: cyberpunk_city
Wave:  cp01_neon_street_market_bar
Batch: cp01_b08
Locked Palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def _find_palette_path() -> Path:
    rel = Path("harness/object-gen-v2/palettes/fable-city.json")
    for anc in [BATCH_DIR, *BATCH_DIR.parents]:
        cand = anc / rel
        if cand.exists():
            return cand
    raise FileNotFoundError(f"Could not locate {rel} from {BATCH_DIR}")


PALETTE_PATH = _find_palette_path()


def _hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    s = hx.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


class Palette:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[tuple[int, int, int, int]]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for name, hexes in raw["ramps"].items():
            cols = [_hex_to_rgba(h) for h in hexes]
            self.ramps[name] = cols
            for r, g, b, _ in cols:
                assert (r, g, b) != (0, 0, 0), f"Pure black in palette ramp {name}"
                self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Strict binary-alpha pixel canvas locked to Palette colors."""

    def __init__(self, w: int, h: int, pal: Palette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.px: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None or not (0 <= x < self.w and 0 <= y < self.h):
            return
        if col[3] == 0:
            self.px[y][x] = (0, 0, 0, 0)
        else:
            rgb = (col[0], col[1], col[2])
            if rgb not in self.pal.allowed_rgb:
                raise ValueError(f"Color {rgb} not in locked palette")
            self.px[y][x] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[y][x] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y0, col)
            self.set(x, y1, col)
        for y in range(y0, y1 + 1):
            self.set(x0, y, col)
            self.set(x1, y, col)

    def chamfer_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.set(x, y, fill)
        if outline is not None:
            for x in range(x0 + 1, x1):
                self.set(x, y0, outline)
                self.set(x, y1, outline)
            for y in range(y0 + 1, y1):
                self.set(x0, y, outline)
                self.set(x1, y, outline)
            self.set(x0 + 1, y0 + 1, outline)
            self.set(x1 - 1, y0 + 1, outline)
            self.set(x0 + 1, y1 - 1, outline)
            self.set(x1 - 1, y1 - 1, outline)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        return im

    def save(self, path: Path) -> Image.Image:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w01-apt-caps.png — 48x48 (3x3, Class A)
#    2층 모듈러 수면 캡슐 호텔 유닛
# ---------------------------------------------------------------------------
def draw_apt_caps(pal: Palette) -> Canvas:
    cv = Canvas(48, 48, pal)
    out = pal.c("kuro", 0)

    # 3/4 Top roof plane (y=2..12), slight perspective taper at back y=2..4
    for y in range(2, 13):
        inset = 2 if y == 2 else (1 if y == 3 else 0)
        lx, rx = 2 + inset, 45 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 2:
                cv.set(x, y, out)
            elif y == 3:
                cv.set(x, y, pal.c("coolwhite", 2))
            elif y == 11:
                cv.set(x, y, pal.c("coolwhite", 5))
            elif y == 12:
                cv.set(x, y, pal.c("kuro", 2))
            else:
                shade = 4 if x < 34 else 3
                cv.set(x, y, pal.c("coolwhite", shade))

    # Roof panel expansion seam & twin HVAC modules
    cv.vline(36, 3, 11, pal.c("coolwhite", 1))
    for vx0 in (6, 21):
        cv.rect(vx0, 4, vx0 + 11, 9, pal.c("kawara", 2))
        cv.frame(vx0, 4, vx0 + 11, 9, pal.c("coolwhite", 1))
        for ly in (5, 7):
            cv.hline(vx0 + 2, vx0 + 9, ly, pal.c("kuro", 1))
        cv.hline(vx0 + 2, vx0 + 9, 6, pal.c("kawara", 4))
    # Roof telemetry beacon box on right
    cv.rect(38, 5, 42, 9, pal.c("kuro", 2))
    cv.set(39, 6, pal.c("teal", 5))
    cv.set(41, 6, pal.c("orange", 4))
    cv.hline(39, 41, 8, pal.c("steel", 4))

    # Front body housing (y=13..46, x=2..45)
    cv.rect(2, 13, 45, 46, pal.c("coolwhite", 3))
    cv.vline(3, 13, 44, pal.c("coolwhite", 5))
    cv.vline(4, 13, 44, pal.c("coolwhite", 4))
    cv.vline(43, 13, 44, pal.c("coolwhite", 2))
    cv.vline(44, 13, 44, pal.c("coolwhite", 1))
    cv.frame(2, 13, 45, 46, out)

    # Right service & ladder column (x=37..44, y=14..44)
    cv.rect(37, 14, 44, 44, pal.c("kuro", 2))
    cv.vline(37, 14, 44, pal.c("kuro", 1))
    cv.vline(44, 14, 44, pal.c("kuro", 1))

    # Helper to draw each sleeping pod hatch (upper & lower)
    def draw_pod(y0: int, pod_idx: int) -> None:
        y1 = y0 + 13
        # Outer dark gasket & glowing cyan chamfered hatch ring (x=5..35)
        cv.chamfer_box(5, y0, 35, y1, pal.c("kuro", 1), out)
        cv.chamfer_box(6, y0 + 1, 34, y1 - 1, pal.c("glass", 1), pal.c("glass", 5))
        # Bright neon cyan top-left specular glow on ring
        cv.hline(8, 28, y0 + 1, pal.c("glass", 6))
        cv.vline(6, y0 + 3, y1 - 3, pal.c("glass", 6))
        cv.hline(8, 32, y1 - 1, pal.c("teal", 4))

        # Interior smoked-glass cabin (x=7..33, y0+2..y1-2)
        iy0, iy1 = y0 + 2, y1 - 2
        cv.rect(7, iy0, 33, iy1, pal.c("glass", 0))
        # Angled interior right bulkhead for 3/4 depth inside pod
        cv.rect(29, iy0, 33, iy1, pal.c("kawara", 1))
        cv.vline(29, iy0, iy1, pal.c("kawara", 2))
        # Interior LED ceiling strip
        cv.hline(10, 27, iy0, pal.c("glass", 6))
        cv.hline(11, 26, iy0 + 1, pal.c("glass", 3))

        # Interior wall readout screen
        cv.rect(22, iy0 + 2, 27, iy0 + 4, pal.c("kuro", 1))
        if pod_idx == 1:
            cv.hline(23, 26, iy0 + 3, pal.c("teal", 5))
            cv.set(25, iy0 + 2, pal.c("pink", 4))
        else:
            cv.hline(23, 26, iy0 + 3, pal.c("orange", 4))
            cv.set(24, iy0 + 2, pal.c("yellow", 5))

        # Ergonomic pillow on left + sleeping mattress/quilt
        cv.rect(8, iy1 - 3, 13, iy1 - 1, pal.c("coolwhite", 4))
        cv.hline(8, 12, iy1 - 3, pal.c("coolwhite", 5))
        if pod_idx == 1:
            cv.rect(14, iy1 - 2, 31, iy1, pal.c("glass", 3))
            cv.hline(14, 30, iy1 - 2, pal.c("teal", 4))
        else:
            cv.rect(14, iy1 - 3, 31, iy1, pal.c("kawara", 3))
            cv.hline(14, 29, iy1 - 3, pal.c("kawara", 4))
            cv.hline(16, 20, iy1 - 2, pal.c("pink", 4))
        cv.hline(8, 32, iy1, pal.c("kuro", 1))

        # Smoked glass diagonal reflection streaks
        cv.line(11, iy0 + 2, 16, iy0 + 7, pal.c("glass", 4))
        cv.line(12, iy0 + 2, 17, iy0 + 7, pal.c("glass", 5))
        cv.line(19, iy0 + 3, 22, iy0 + 6, pal.c("glass", 3))

        # Hatch handle latch on right bezel
        cv.vline(34, y0 + 5, y0 + 8, pal.c("steel", 5))

    draw_pod(14, 1)
    # Mid structural separator beam (y=28..29)
    cv.hline(3, 36, 28, pal.c("coolwhite", 5))
    cv.hline(3, 36, 29, pal.c("coolwhite", 2))
    draw_pod(30, 2)

    # Biometric pod number badges & chrome access ladder on right column (x=38..43)
    cv.rect(38, 15, 43, 18, pal.c("kuro", 0))
    cv.set(39, 16, pal.c("teal", 5))
    cv.set(40, 16, pal.c("glass", 6))
    cv.set(42, 16, pal.c("pink", 4))
    cv.hline(39, 42, 17, pal.c("teal", 3))

    cv.rect(38, 31, 43, 34, pal.c("kuro", 0))
    cv.set(39, 32, pal.c("orange", 5))
    cv.set(40, 32, pal.c("yellow", 5))
    cv.set(42, 32, pal.c("teal", 4))
    cv.hline(39, 42, 33, pal.c("orange", 3))

    # Chrome ladder side rails & rungs
    cv.vline(38, 20, 43, pal.c("steel", 3))
    cv.vline(43, 20, 43, pal.c("steel", 2))
    for ry in (21, 25, 29, 36, 40, 43):
        cv.hline(38, 43, ry, pal.c("steel", 5))
        if ry + 1 <= 44:
            cv.hline(39, 42, ry + 1, pal.c("kuro", 0))

    # Base shock-absorber plinth (y=44..46)
    cv.rect(3, 44, 44, 45, pal.c("kuro", 1))
    cv.hline(3, 44, 44, pal.c("kuro", 3))
    for vx in range(6, 35, 4):
        cv.hline(vx, vx + 1, 45, out)
    cv.hline(8, 12, 45, pal.c("teal", 4))
    cv.hline(25, 29, 45, pal.c("teal", 4))
    cv.clear_rect(0, 0, 1, 47)
    cv.clear_rect(46, 0, 47, 47)
    cv.set(2, 2, (0, 0, 0, 0))
    cv.set(45, 2, (0, 0, 0, 0))
    return cv


# ---------------------------------------------------------------------------
# 2. cp-w01-apt-bed.png — 32x48 (2x3, Class A)
#    벽면 접이식 소형 아파트 네온 침대
# ---------------------------------------------------------------------------
def draw_apt_bed(pal: Palette) -> Canvas:
    cv = Canvas(32, 48, pal)
    out = pal.c("kuro", 0)

    # Murphy wall-cabinet headboard top plane (x=2..29, y=2..8)
    for y in range(2, 9):
        inset = 1 if y == 2 else 0
        lx, rx = 2 + inset, 29 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 2:
                cv.set(x, y, out)
            elif y == 8:
                cv.set(x, y, pal.c("kuro", 4))
            else:
                cv.set(x, y, pal.c("kuro", 3 if x < 22 else 2))

    # Recessed organizer tray on top of wall cabinet
    cv.rect(5, 4, 18, 6, pal.c("kuro", 1))
    cv.hline(6, 9, 5, pal.c("teal", 4))
    cv.rect(11, 4, 13, 5, pal.c("pink", 4))
    cv.rect(15, 4, 17, 5, pal.c("coolwhite", 4))
    cv.hline(21, 26, 5, pal.c("glass", 5))

    # Headboard front elevation alcove (x=2..29, y=9..18)
    cv.rect(2, 9, 29, 18, pal.c("kuro", 1))
    cv.vline(2, 9, 18, out)
    cv.vline(29, 9, 18, out)
    # Left & right fold-down frame cheek pillars + hydraulic hinge pistons
    cv.rect(3, 9, 4, 18, pal.c("kuro", 3))
    cv.rect(27, 9, 28, 18, pal.c("kuro", 2))
    cv.vline(4, 15, 18, pal.c("steel", 5))
    cv.vline(27, 15, 18, pal.c("steel", 4))

    # Glowing wall biometric/clock readout screen (x=6..18, y=10..14)
    cv.rect(6, 10, 18, 14, pal.c("glass", 0))
    cv.frame(6, 10, 18, 14, pal.c("glass", 2))
    # Vital waveform in neon cyan
    wave = [(7, 12), (8, 12), (9, 11), (10, 13), (11, 11), (12, 12), (13, 12)]
    for wx, wy in wave:
        cv.set(wx, wy, pal.c("glass", 6))
    # Amber digital clock digits on right of readout
    cv.rect(15, 11, 17, 13, pal.c("orange", 4))
    cv.set(16, 12, pal.c("yellow", 5))

    # Secondary smart-home switch module (x=20..25, y=10..14)
    cv.rect(20, 10, 25, 14, pal.c("kuro", 2))
    cv.set(21, 11, pal.c("pink", 4))
    cv.set(23, 11, pal.c("teal", 5))
    cv.hline(21, 24, 13, pal.c("orange", 4))

    # Neon headboard reading light strip (y=16)
    cv.hline(6, 25, 16, pal.c("glass", 6))
    cv.hline(6, 25, 17, pal.c("glass", 3))

    # Folded-down bed platform (x=3..28, y=18..46)
    cv.rect(3, 18, 28, 45, pal.c("kuro", 2))
    cv.vline(3, 18, 44, out)
    cv.vline(28, 18, 44, out)
    # Metallic side bed rails
    cv.vline(4, 18, 40, pal.c("kuro", 4))
    cv.vline(27, 18, 40, pal.c("kuro", 2))

    # Upper fitted sheet & sculpted ergonomic pillow (x=5..26, y=18..24)
    cv.rect(5, 18, 26, 24, pal.c("kawara", 3))
    cv.chamfer_box(7, 18, 24, 23, pal.c("coolwhite", 4), pal.c("coolwhite", 2))
    cv.hline(8, 22, 19, pal.c("coolwhite", 5))
    cv.hline(10, 21, 21, pal.c("coolwhite", 3))
    cv.hline(8, 23, 22, pal.c("teal", 4))

    # Turned-down sheet cuff with neon magenta/cyan tech trim (y=24..26)
    cv.rect(5, 24, 26, 25, pal.c("coolwhite", 4))
    cv.hline(5, 20, 24, pal.c("coolwhite", 5))
    cv.hline(5, 26, 26, pal.c("pink", 4))
    cv.hline(9, 16, 26, pal.c("glass", 5))

    # Rumpled cyber blanket top plane (x=5..26, y=27..39) — directional diagonal folds
    cv.rect(5, 27, 26, 39, pal.c("glass", 2))
    # Top-left lit blanket zones & diagonal rumpled ridges (NO pillow shading)
    cv.rect(5, 27, 18, 34, pal.c("glass", 3))
    cv.line(6, 28, 15, 31, pal.c("glass", 4))
    cv.line(6, 29, 14, 32, pal.c("glass", 5))
    cv.line(7, 30, 16, 33, pal.c("glass", 1))
    cv.line(13, 28, 23, 33, pal.c("glass", 4))
    cv.line(14, 29, 24, 34, pal.c("glass", 1))
    cv.line(6, 34, 19, 38, pal.c("glass", 4))
    cv.line(8, 35, 17, 38, pal.c("glass", 5))
    cv.line(10, 36, 22, 39, pal.c("glass", 1))
    # Right side falloff shadow of blanket
    cv.vline(25, 27, 39, pal.c("glass", 1))
    cv.vline(26, 27, 39, pal.c("kawara", 1))

    # Footboard front elevation & hover under-glow (x=3..28, y=40..46)
    cv.hline(4, 27, 40, pal.c("kuro", 4))
    cv.rect(4, 41, 27, 44, pal.c("kuro", 2))
    cv.hline(4, 27, 44, pal.c("kuro", 1))
    # Murphy bed fold-lock handle plate in center of footboard
    cv.rect(12, 42, 19, 43, pal.c("steel", 3))
    cv.hline(13, 18, 42, pal.c("steel", 5))
    cv.set(10, 42, pal.c("orange", 4))
    cv.set(21, 42, pal.c("orange", 4))

    # Recessed under-bed neon cyan ambient light bar (y=45..46)
    cv.hline(4, 27, 45, pal.c("teal", 3))
    cv.hline(7, 24, 45, pal.c("glass", 5))
    cv.hline(10, 21, 45, pal.c("glass", 6))
    cv.hline(4, 27, 46, out)
    return cv


# ---------------------------------------------------------------------------
# 3. cp-w01-apt-desk.png — 48x32 (3x2, Class A)
#    트리플 모니터 해커·프리랜서 책상
# ---------------------------------------------------------------------------
def draw_apt_desk(pal: Palette) -> Canvas:
    cv = Canvas(48, 32, pal)
    out = pal.c("kuro", 0)

    # Desktop 3/4 top surface (x=2..45, y=12..22)
    for y in range(12, 23):
        inset = 1 if y == 12 else 0
        lx, rx = 2 + inset, 45 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 12:
                cv.set(x, y, out)
            elif y == 13:
                cv.set(x, y, pal.c("kuro", 4))
            else:
                cv.set(x, y, pal.c("kuro", 3 if x < 36 else 2))

    # Extended hacker mousepad mat on desk top
    cv.rect(13, 16, 33, 21, pal.c("ink", 0))
    cv.frame(13, 16, 33, 21, pal.c("teal", 2))

    # Center 27" main monitor (x=16..31, y=1..12) + stand (y=12..15)
    cv.rect(22, 12, 25, 15, pal.c("steel", 3))
    cv.hline(20, 27, 15, pal.c("kuro", 1))
    cv.rect(16, 1, 31, 12, pal.c("kuro", 1))
    cv.frame(16, 1, 31, 12, out)
    cv.hline(17, 30, 2, pal.c("kuro", 4))  # 3/4 visible top bezel thickness
    cv.rect(18, 3, 29, 10, pal.c("navy", 0))
    # Glowing wireframe UI & pink alert chart
    cv.frame(19, 4, 25, 8, pal.c("glass", 5))
    cv.hline(20, 24, 5, pal.c("glass", 6))
    cv.hline(20, 23, 7, pal.c("teal", 4))
    cv.vline(27, 5, 9, pal.c("pink", 4))
    cv.vline(28, 4, 9, pal.c("pink", 5))
    cv.set(23, 11, pal.c("teal", 5))

    # Left angled wing monitor (x=3..15, y=2..14) — stepped top/bottom for inward curve
    for x in range(3, 16):
        ty = 3 if x < 9 else 2
        by = 14 if x < 9 else 13
        cv.vline(x, ty, by, pal.c("kuro", 1))
        cv.set(x, ty, out)
        cv.set(x, ty + 1, pal.c("kuro", 4))
        cv.set(x, by, out)
        if 4 < x < 15:
            cv.vline(x, ty + 2, by - 1, pal.c("glass", 0))
    cv.vline(3, 3, 14, out)
    cv.vline(15, 2, 13, out)
    # Cascading green/cyan matrix code lines on left monitor
    for cx, c0, c1 in ((6, 6, 11), (8, 5, 10), (10, 6, 11), (12, 4, 9), (13, 7, 10)):
        cv.vline(cx, c0, c1, pal.c("green", 3))
        cv.set(cx, c1, pal.c("green", 5))
        cv.set(cx, c0, pal.c("teal", 4))

    # Right angled wing monitor (x=32..44, y=2..14) — amber system telemetry
    for x in range(32, 45):
        ty = 2 if x < 39 else 3
        by = 13 if x < 39 else 14
        cv.vline(x, ty, by, pal.c("kuro", 1))
        cv.set(x, ty, out)
        cv.set(x, ty + 1, pal.c("kuro", 3))
        cv.set(x, by, out)
        if 32 < x < 43:
            cv.vline(x, ty + 2, by - 1, pal.c("ink", 0))
    cv.vline(32, 2, 13, out)
    cv.vline(44, 3, 14, out)
    for bx, bh in ((34, 8), (36, 6), (38, 9), (40, 7), (41, 10)):
        cv.vline(bx, bh, 11, pal.c("orange", 4))
        cv.set(bx, bh, pal.c("yellow", 5))
    cv.hline(34, 41, 5, pal.c("teal", 4))

    # Compact 65% RGB Mechanical Keyboard (x=15..27, y=17..20) & Mouse (x=30..31, y=18..20)
    cv.rect(15, 17, 27, 20, pal.c("kuro", 1))
    cv.set(16, 18, pal.c("orange", 5))  # artisan Esc key
    for kx in range(17, 27):
        cv.set(kx, 18, pal.c("coolwhite", 4) if kx % 2 == 0 else pal.c("teal", 4))
        cv.set(kx, 19, pal.c("pink", 4) if kx in (18, 25) else pal.c("coolwhite", 3))
    cv.hline(19, 23, 19, pal.c("teal", 5))  # glowing spacebar
    # Gaming mouse
    cv.rect(30, 18, 31, 20, pal.c("kuro", 3))
    cv.set(30, 18, pal.c("teal", 5))

    # Instant Ramen Cup + Wooden Chopsticks on left of desk (x=6..10, y=16..21)
    cv.rect(7, 17, 10, 21, pal.c("coolwhite", 5))
    cv.hline(7, 10, 19, pal.c("red", 4))
    cv.hline(7, 10, 20, pal.c("red", 3))
    cv.hline(7, 10, 17, pal.c("white", 6))
    cv.hline(8, 9, 17, pal.c("orange", 4))  # broth peek
    cv.line(5, 16, 11, 16, pal.c("cedar", 5))  # chopsticks across rim

    # Mini eGPU / DAC tower on right of desk (x=37..43, y=16..20)
    cv.rect(37, 16, 43, 20, pal.c("kuro", 1))
    cv.hline(37, 43, 16, pal.c("kuro", 4))
    cv.set(38, 18, pal.c("pink", 4))
    cv.set(40, 18, pal.c("teal", 5))
    cv.hline(38, 42, 19, pal.c("steel", 3))

    # Front desk bevel with embedded neon cyan LED strip (y=22..23)
    cv.hline(3, 44, 22, pal.c("glass", 5))
    cv.hline(10, 36, 22, pal.c("glass", 6))
    cv.hline(2, 45, 23, pal.c("kuro", 1))
    cv.set(2, 22, out)
    cv.set(45, 22, out)
    cv.set(2, 23, out)
    cv.set(45, 23, out)

    # Left steel leg post (x=3..7, y=24..30)
    cv.rect(3, 24, 7, 30, pal.c("kuro", 2))
    cv.vline(4, 24, 29, pal.c("kuro", 3))
    cv.frame(3, 24, 7, 30, out)
    cv.hline(4, 6, 30, pal.c("steel", 4))

    # Under-desk modesty cable bar across knee-well (x=8..32, y=24..25) — open below y=25
    cv.rect(8, 24, 32, 25, pal.c("kuro", 1))
    cv.hline(8, 32, 25, out)
    # Braided power cables looping under knee-well
    cv.set(13, 26, out)
    cv.set(14, 26, out)
    cv.set(27, 26, out)
    cv.set(28, 26, out)

    # Right 2-drawer hacker storage pedestal (x=33..44, y=24..30)
    cv.rect(33, 24, 44, 30, pal.c("kuro", 2))
    cv.frame(33, 24, 44, 30, out)
    cv.hline(34, 43, 27, out)
    cv.hline(37, 40, 25, pal.c("steel", 5))
    cv.hline(37, 40, 28, pal.c("steel", 5))
    cv.set(42, 25, pal.c("orange", 4))
    return cv


# ---------------------------------------------------------------------------
# 4. cp-w01-apt-chair.png — 32x32 (2x2, Class A)
#    인체공학 메쉬 게이밍·해커 체어
# ---------------------------------------------------------------------------
def draw_apt_chair(pal: Palette) -> Canvas:
    cv = Canvas(32, 32, pal)
    out = pal.c("kuro", 0)

    # Headrest with 3/4 top edge (x=10..21, y=1..6)
    cv.chamfer_box(10, 1, 21, 6, pal.c("kuro", 2), out)
    cv.hline(12, 19, 2, pal.c("kuro", 4))  # top thickness plane
    cv.rect(12, 3, 19, 5, pal.c("teal", 3))
    cv.hline(13, 18, 3, pal.c("glass", 5))
    # Harness pass-through slots at y=6
    cv.rect(11, 6, 20, 7, pal.c("kuro", 1))
    cv.vline(11, 6, 7, out)
    cv.vline(20, 6, 7, out)
    cv.set(13, 6, pal.c("glass", 6))
    cv.set(18, 6, pal.c("glass", 5))

    # High-back winged mesh backrest (x=8..23, y=7..18)
    cv.chamfer_box(8, 7, 23, 18, pal.c("kuro", 2), out)
    # Left & right sculpted bolsters + neon cyan racing piping
    cv.vline(9, 8, 17, pal.c("kuro", 4))
    cv.vline(10, 8, 17, pal.c("glass", 5))
    cv.vline(21, 8, 17, pal.c("teal", 3))
    cv.vline(22, 8, 17, pal.c("kuro", 1))

    # Breathable ergonomic mesh grid center (x=11..20, y=8..17)
    for y in range(8, 18):
        for x in range(11, 21):
            mesh_col = pal.c("kuro", 1) if (x + y) % 2 == 0 else pal.c("asphalt", 2)
            cv.set(x, y, mesh_col)
    # Adjustable lumbar support band across backrest (y=14..15)
    cv.hline(11, 20, 14, pal.c("kuro", 3))
    cv.hline(13, 18, 14, pal.c("teal", 4))
    cv.hline(11, 20, 15, pal.c("kuro", 1))

    # Left & Right 3D T-Armrests (x=5..8 and x=23..26, y=14..21)
    for ax0, lit in ((5, True), (23, False)):
        cv.rect(ax0, 14, ax0 + 3, 16, pal.c("kuro", 4 if lit else 3))
        cv.frame(ax0, 14, ax0 + 3, 16, out)
        cv.hline(ax0 + 1, ax0 + 2, 15, pal.c("kuro", 4 if lit else 3))
        cv.set(ax0 + 1, 15, pal.c("glass", 5))
        # Vertical stem into seat base
        sx = ax0 + 1 if lit else ax0 + 2
        cv.vline(sx, 17, 21, pal.c("kuro", 2))
        cv.vline(sx - 1 if lit else sx + 1, 17, 20, out)

    # Bolstered 3/4 Seat Cushion Top Plane (x=7..24, y=17..23)
    cv.chamfer_box(7, 17, 24, 23, pal.c("kuro", 2), out)
    # Seat top plane (y=18..21)
    cv.rect(8, 18, 23, 21, pal.c("kuro", 3))
    cv.rect(11, 18, 20, 20, pal.c("asphalt", 2))
    # Thigh bolster cyan seams
    cv.vline(10, 18, 21, pal.c("glass", 5))
    cv.vline(21, 18, 21, pal.c("teal", 4))
    cv.hline(11, 20, 21, pal.c("kuro", 4))
    # Seat front thickness apron (y=22)
    cv.hline(9, 22, 22, pal.c("kuro", 1))
    cv.hline(14, 17, 22, pal.c("glass", 5))

    # Pneumatic chrome gas cylinder (x=15..16, y=24..27)
    cv.vline(14, 24, 27, out)
    cv.vline(15, 24, 27, pal.c("steel", 5))
    cv.vline(16, 24, 27, pal.c("steel", 3))
    cv.vline(17, 24, 27, out)

    # 5-Star Brushed Chrome Spider Legs & Dual-Wheel Casters (y=26..30)
    # Back-left & Back-right legs
    cv.line(14, 26, 7, 26, pal.c("steel", 4))
    cv.line(14, 25, 8, 25, out)
    cv.line(17, 26, 24, 26, pal.c("steel", 3))
    cv.line(17, 25, 23, 25, out)
    # Front-left & Front-right legs
    cv.line(15, 27, 8, 28, pal.c("steel", 6))
    cv.line(15, 28, 9, 29, pal.c("steel", 3))
    cv.line(16, 27, 23, 28, pal.c("steel", 5))
    cv.line(16, 28, 22, 29, pal.c("steel", 2))

    # 5 caster wheel pods: back-L, front-L, center-front, front-R, back-R
    casters = [(6, 26), (8, 28), (15, 28), (22, 28), (24, 26)]
    for cx, cy in casters:
        cv.rect(cx, cy, cx + 1, cy + 2, out)
        cv.set(cx, cy + 1, pal.c("kuro", 2))
        cv.set(cx + 1, cy, pal.c("steel", 5))
    return cv


# ---------------------------------------------------------------------------
# 5. cp-w01-apt-kitch.png — 48x32 (3x2, Class A)
#    초소형 원룸 인덕션·싱크대 키친유닛
# ---------------------------------------------------------------------------
def draw_apt_kitch(pal: Palette) -> Canvas:
    cv = Canvas(48, 32, pal)
    out = pal.c("kuro", 0)

    # Low Backsplash Rail (x=2..45, y=3..7)
    cv.rect(2, 3, 45, 7, pal.c("kuro", 2))
    cv.frame(2, 3, 45, 7, out)
    cv.hline(3, 44, 4, pal.c("steel", 5))  # top ledge of backsplash
    # Under-rail neon cyan task light & magnetic spice/utensil dots
    cv.hline(5, 22, 6, pal.c("glass", 6))
    cv.set(25, 5, pal.c("orange", 4))
    cv.set(27, 5, pal.c("pink", 4))

    # Countertop 3/4 Top Plane (x=2..45, y=8..17)
    cv.rect(2, 8, 45, 17, pal.c("coolwhite", 4))
    cv.vline(2, 8, 17, out)
    cv.vline(45, 8, 17, out)
    cv.hline(3, 44, 8, pal.c("coolwhite", 5))
    cv.vline(3, 8, 17, pal.c("coolwhite", 5))
    cv.vline(44, 8, 17, pal.c("coolwhite", 3))

    # Left: Flush Black-Glass Induction Cooktop (x=5..21, y=9..16)
    cv.rect(5, 9, 21, 16, out)
    cv.frame(5, 9, 21, 16, pal.c("kuro", 3))
    cv.rect(6, 10, 20, 15, pal.c("kuro", 0))
    # Main active glowing neon-amber induction burner ring (x=7..13, y=10..14)
    ring_pts = [
        (8, 10), (9, 10), (10, 10), (11, 10),
        (7, 11), (12, 11),
        (7, 12), (9, 12), (10, 12), (12, 12),
        (7, 13), (12, 13),
        (8, 14), (9, 14), (10, 14), (11, 14),
    ]
    for rx, ry in ring_pts:
        cv.set(rx, ry, pal.c("orange", 5))
    cv.set(9, 12, pal.c("yellow", 5))
    cv.set(10, 12, pal.c("yellow", 5))
    # Secondary standby cyan induction ring (x=15..19, y=10..13)
    cv.frame(15, 10, 19, 13, pal.c("glass", 5))
    cv.set(15, 10, pal.c("kuro", 0))
    cv.set(19, 10, pal.c("kuro", 0))
    cv.set(15, 13, pal.c("kuro", 0))
    cv.set(19, 13, pal.c("kuro", 0))
    # Touch slider LEDs
    cv.hline(8, 12, 15, pal.c("orange", 4))
    cv.set(17, 15, pal.c("teal", 5))
    cv.set(19, 15, pal.c("pink", 4))

    # Center small wooden prep board & cyber kettle/mug (x=23..25, y=10..15)
    cv.rect(23, 11, 25, 15, pal.c("cedar", 4))
    cv.hline(23, 25, 11, pal.c("cedar", 5))

    # Right: Recessed Stainless Sink Basin (x=27..42, y=9..16)
    cv.rect(27, 9, 42, 16, pal.c("steel", 3))
    cv.frame(27, 9, 42, 16, pal.c("steel", 2))
    # Visible 3/4 inner top & left sink wall shadow
    cv.rect(28, 10, 41, 11, pal.c("steel", 1))
    cv.vline(28, 10, 15, pal.c("steel", 2))
    # Sink floor + drain + cyan water droplet sheen
    cv.rect(29, 12, 41, 15, pal.c("steel", 4))
    cv.rect(34, 13, 35, 14, out)
    cv.hline(30, 32, 14, pal.c("glass", 5))

    # Chrome Gooseneck Faucet arching over sink (x=33..36, y=2..9)
    cv.vline(35, 3, 9, pal.c("steel", 5))
    cv.vline(36, 4, 9, out)
    cv.hline(33, 35, 2, out)
    cv.hline(33, 35, 3, pal.c("steel", 6))
    cv.set(33, 4, pal.c("steel", 5))
    cv.set(33, 5, pal.c("glass", 6))  # water drop glint at spout!
    # Neon-green dish soap dispenser bottle (x=40..41, y=7..9)
    cv.rect(40, 7, 41, 9, pal.c("green", 4))
    cv.set(40, 6, pal.c("steel", 5))

    # Countertop Front Lip (y=18)
    cv.hline(2, 45, 18, pal.c("coolwhite", 5))
    cv.set(2, 18, out)
    cv.set(45, 18, out)

    # Lower Cabinetry & Mini-Fridge Elevation (x=2..45, y=19..30)
    cv.rect(2, 19, 45, 30, pal.c("kuro", 2))
    cv.frame(2, 19, 45, 30, out)

    # Left: Built-in Cyber Mini-Fridge (x=3..23, y=19..29)
    cv.rect(3, 19, 23, 29, pal.c("kawara", 2))
    cv.vline(4, 19, 28, pal.c("kawara", 4))
    cv.vline(23, 19, 29, out)
    # Chrome vertical fridge handle
    cv.vline(21, 20, 27, pal.c("steel", 5))
    cv.vline(20, 20, 27, pal.c("kawara", 1))
    # Digital 3°C cyan OLED badge
    cv.rect(6, 20, 11, 21, out)
    cv.hline(7, 10, 20, pal.c("teal", 5))
    # Smoked-glass beverage chiller window (x=6..18, y=23..28)
    cv.rect(6, 23, 18, 28, pal.c("glass", 0))
    cv.frame(6, 23, 18, 28, pal.c("kawara", 1))
    cv.hline(7, 17, 24, pal.c("glass", 5))  # interior cold LED
    # Synth-drink cans visible inside
    cv.rect(8, 25, 9, 27, pal.c("pink", 4))
    cv.rect(11, 25, 12, 27, pal.c("teal", 4))
    cv.rect(14, 25, 15, 27, pal.c("orange", 4))

    # Right: Utensil Drawer (y=19..22) + Twin Under-Sink Doors (y=23..29)
    cv.rect(24, 19, 44, 22, pal.c("kuro", 3))
    cv.hline(24, 44, 22, out)
    cv.hline(31, 37, 20, pal.c("steel", 5))
    cv.rect(24, 23, 44, 29, pal.c("kuro", 2))
    cv.vline(34, 23, 29, out)
    cv.vline(32, 24, 27, pal.c("steel", 4))
    cv.vline(36, 24, 27, pal.c("steel", 4))

    # Recessed plinth toe-kick with leak-sensor cyan LED (y=30)
    cv.hline(3, 44, 30, out)
    cv.hline(10, 14, 29, pal.c("teal", 4))
    return cv


# ---------------------------------------------------------------------------
# 6. cp-w01-apt-ward.png — 32x48 (2x3, Class A)
#    투명 LED 슬라이딩 옷장·신발장
# ---------------------------------------------------------------------------
def draw_apt_ward(pal: Palette) -> Canvas:
    cv = Canvas(32, 48, pal)
    out = pal.c("kuro", 0)

    # 3/4 Top Roof Plane (x=3..28, y=2..10)
    for y in range(2, 11):
        inset = 2 if y == 2 else (1 if y == 3 else 0)
        lx, rx = 3 + inset, 28 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 2:
                cv.set(x, y, out)
            elif y == 10:
                cv.set(x, y, pal.c("kuro", 4))
            else:
                cv.set(x, y, pal.c("kuro", 3 if x < 21 else 2))

    # Stowed hard-shell cyber courier case on top-left of roof for strong 3/4 cue
    cv.rect(6, 4, 15, 8, pal.c("kawara", 3))
    cv.frame(6, 4, 15, 8, out)
    cv.hline(7, 14, 5, pal.c("kawara", 5))
    cv.set(10, 7, pal.c("orange", 4))
    cv.set(11, 7, pal.c("orange", 4))
    cv.rect(18, 5, 24, 8, pal.c("kuro", 2))

    # Main Wardrobe Frame & Sliding Smoked-Glass Doors (x=3..28, y=11..35)
    cv.rect(3, 11, 28, 46, pal.c("kuro", 2))
    cv.frame(3, 11, 28, 46, out)
    cv.vline(4, 11, 44, pal.c("kuro", 3))
    cv.vline(27, 11, 44, pal.c("kuro", 1))

    # Smoked glass interior bays: Left (x=5..14, y=12..34) & Right (x=17..26, y=12..34)
    for bx0, bx1, is_left in ((5, 14, True), (17, 26, False)):
        cv.rect(bx0, 12, bx1, 34, pal.c("glass", 0))
        # Luminous interior cyan LED light strips (top ceiling + outer vertical strip)
        cv.hline(bx0, bx1, 12, pal.c("glass", 6))
        cv.hline(bx0 + 1, bx1 - 1, 13, pal.c("glass", 3))
        led_x = bx0 if is_left else bx1
        cv.vline(led_x, 12, 34, pal.c("glass", 5))
        cv.vline(led_x, 14, 28, pal.c("glass", 6))
        # Chrome hanging rod
        cv.hline(bx0 + 1, bx1 - 1, 15, pal.c("steel", 4))

        if is_left:
            # Neon-magenta cyber bomber jacket + coolwhite tech shirt
            cv.rect(7, 16, 10, 25, pal.c("pink", 2))
            cv.vline(7, 16, 24, pal.c("pink", 4))
            cv.hline(7, 10, 17, pal.c("pink", 4))
            cv.rect(11, 16, 13, 24, pal.c("coolwhite", 2))
            cv.vline(11, 16, 23, pal.c("coolwhite", 4))
            # Mid shelf & folded gear box
            cv.hline(bx0 + 1, bx1, 29, pal.c("steel", 3))
            cv.rect(7, 30, 12, 33, pal.c("kawara", 2))
            cv.hline(7, 12, 30, pal.c("teal", 4))
        else:
            # Long dark techwear trench coat w/ amber shoulder + teal hoodie
            cv.rect(18, 16, 21, 29, pal.c("kawara", 2))
            cv.vline(18, 16, 28, pal.c("kawara", 4))
            cv.hline(18, 21, 17, pal.c("orange", 4))
            cv.rect(22, 16, 24, 24, pal.c("teal", 2))
            cv.vline(22, 16, 23, pal.c("teal", 4))
            cv.hline(bx0, bx1 - 1, 30, pal.c("steel", 3))
            cv.rect(19, 31, 24, 33, pal.c("glass", 2))

        # Diagonal smoked-glass specular reflection streaks over interior clothes
        cv.line(bx0 + 2, 15, bx0 + 7, 20, pal.c("glass", 4))
        cv.line(bx0 + 3, 15, bx0 + 8, 20, pal.c("glass", 5))
        cv.line(bx0 + 2, 24, bx0 + 6, 28, pal.c("glass", 3))
        cv.hline(bx0, bx1, 34, pal.c("kuro", 1))

    # Center overlapping sliding-door frame & vertical brushed-steel pulls (x=15..16)
    cv.vline(15, 11, 35, pal.c("kuro", 3))
    cv.vline(16, 11, 35, out)
    cv.vline(14, 21, 26, pal.c("steel", 5))
    cv.vline(17, 21, 26, pal.c("steel", 4))

    # Horizontal divider & smart UV shoe-dryer status bar (y=35..36)
    cv.hline(4, 27, 35, out)
    cv.hline(4, 27, 36, pal.c("kuro", 4))
    cv.hline(13, 18, 36, pal.c("teal", 5))

    # Lower Shoe Rack Compartment (x=4..27, y=37..44)
    cv.rect(5, 38, 26, 43, pal.c("glass", 0))
    cv.hline(5, 26, 38, pal.c("teal", 3))
    # 3 pairs of cyber high-top sneakers sitting on illuminated shelf
    shoes = [
        (6, pal.c("coolwhite", 4), pal.c("pink", 4)),
        (13, pal.c("kuro", 4), pal.c("teal", 5)),
        (20, pal.c("orange", 4), pal.c("white", 5)),
    ]
    for sx, body_c, trim_c in shoes:
        cv.rect(sx, 40, sx + 1, 42, body_c)
        cv.rect(sx + 3, 40, sx + 4, 42, body_c)
        cv.set(sx, 42, trim_c)
        cv.set(sx + 3, 42, trim_c)
    cv.hline(5, 26, 43, pal.c("steel", 3))

    # Base plinth & corner leveling feet (y=45..46)
    cv.hline(4, 27, 45, pal.c("kuro", 1))
    cv.clear_rect(9, 46, 22, 46)
    cv.hline(4, 8, 46, out)
    cv.hline(23, 27, 46, out)
    cv.set(5, 45, pal.c("steel", 3))
    cv.set(26, 45, pal.c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# 7. cp-w01-apt-tv.png — 48x32 (3x2, Class A)
#    벽걸이 대형 홀로 TV·콘솔 장식장
# ---------------------------------------------------------------------------
def draw_apt_tv(pal: Palette) -> Canvas:
    cv = Canvas(48, 32, pal)
    out = pal.c("kuro", 0)

    # Widescreen Cyber Holo Display (x=5..42, y=1..15)
    # Ambilight side glow tabs (solid opaque cyan/magenta fins)
    cv.vline(4, 4, 13, pal.c("glass", 4))
    cv.vline(43, 4, 13, pal.c("pink", 3))
    cv.rect(5, 1, 42, 15, pal.c("kuro", 1))
    cv.frame(5, 1, 42, 15, out)
    # 2px visible 3/4 top bezel thickness
    cv.hline(6, 41, 2, pal.c("kuro", 4))

    # Vivid widescreen display canvas (x=7..40, y=3..13)
    cv.rect(7, 3, 40, 13, pal.c("navy", 0))
    cv.hline(7, 40, 4, pal.c("navy", 1))
    # Synthwave neon magenta/amber holo sun in center
    cv.rect(21, 5, 26, 9, pal.c("pink", 4))
    cv.hline(22, 25, 5, pal.c("pink", 5))
    cv.hline(21, 26, 7, pal.c("orange", 4))
    cv.hline(21, 26, 9, pal.c("yellow", 4))
    # Megacity dark skyline silhouettes across screen
    skyline = [
        (8, 8, 10), (11, 6, 13), (14, 9, 16), (17, 7, 19),
        (28, 7, 30), (31, 5, 34), (35, 8, 37), (38, 6, 39),
    ]
    for sx0, sy0, sx1 in skyline:
        cv.rect(sx0, sy0, sx1, 11, pal.c("ink", 0))
        cv.set(sx0, sy0 + 1, pal.c("glass", 5))
        if sy0 + 3 <= 11:
            cv.set(sx1, sy0 + 3, pal.c("yellow", 4))
    # Holo HUD ticker strip along bottom of display (y=12..13)
    cv.hline(7, 40, 12, pal.c("glass", 2))
    cv.hline(8, 22, 12, pal.c("glass", 6))
    cv.hline(25, 35, 12, pal.c("teal", 5))
    cv.hline(7, 40, 13, pal.c("glass", 1))
    # Diagonal screen glass reflection
    cv.line(9, 4, 14, 9, pal.c("glass", 4))
    cv.line(10, 4, 15, 9, pal.c("glass", 5))
    # Center bezel standby LED + dual mounting spines (y=15..16)
    cv.hline(23, 24, 14, pal.c("teal", 5))
    cv.rect(15, 15, 17, 16, pal.c("kuro", 2))
    cv.rect(30, 15, 32, 16, pal.c("kuro", 2))
    cv.vline(15, 15, 16, out)
    cv.vline(32, 15, 16, out)

    # Low Matte-Black Media Console 3/4 Top Plane (x=2..45, y=17..22)
    for y in range(17, 23):
        inset = 1 if y == 17 else 0
        lx, rx = 2 + inset, 45 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 17:
                cv.set(x, y, out)
            elif y == 22:
                cv.set(x, y, pal.c("kuro", 4))
            else:
                cv.set(x, y, pal.c("kuro", 3 if x < 35 else 2))

    # Left: Vertical white-and-black futuristic game console on console top (x=5..9, y=14..21)
    cv.rect(5, 14, 9, 21, pal.c("coolwhite", 4))
    cv.frame(5, 14, 9, 21, out)
    cv.vline(6, 15, 20, pal.c("coolwhite", 5))
    cv.vline(7, 15, 20, pal.c("kuro", 1))
    cv.vline(7, 15, 18, pal.c("blue", 5))  # blue LED core slit!
    cv.vline(8, 15, 20, pal.c("coolwhite", 3))

    # Center: Sleek Cyber Soundbar (x=14..33, y=19..21)
    cv.rect(14, 19, 33, 20, pal.c("kuro", 1))
    cv.hline(15, 32, 19, pal.c("steel", 3))
    cv.hline(22, 25, 20, pal.c("teal", 5))

    # Right: VR Visor & Controller Charging Dock (x=36..42, y=18..21)
    cv.rect(36, 18, 42, 20, pal.c("kuro", 1))
    cv.hline(37, 41, 18, pal.c("steel", 4))
    cv.set(37, 19, pal.c("pink", 4))
    cv.set(38, 19, pal.c("pink", 5))
    cv.set(40, 19, pal.c("teal", 5))

    # Front Console Credenza Elevation (x=2..45, y=23..29)
    cv.rect(2, 23, 45, 29, pal.c("kuro", 2))
    cv.frame(2, 23, 45, 29, out)
    # Left & Right matte-black push-latch doors
    cv.rect(4, 24, 14, 28, pal.c("kuro", 1))
    cv.hline(4, 14, 24, pal.c("kuro", 3))
    cv.rect(33, 24, 43, 28, pal.c("kuro", 1))
    cv.hline(33, 43, 24, pal.c("kuro", 3))
    cv.set(41, 26, pal.c("pink", 4))
    cv.set(42, 26, pal.c("teal", 4))

    # Center open AV media deck bay (x=16..31, y=24..28)
    cv.rect(16, 24, 31, 28, pal.c("ink", 0))
    cv.rect(18, 25, 29, 27, pal.c("kuro", 2))
    cv.hline(19, 23, 26, pal.c("glass", 5))  # glowing disc slot
    cv.set(25, 26, pal.c("orange", 5))
    cv.set(26, 26, pal.c("yellow", 5))
    cv.set(28, 26, pal.c("teal", 5))

    # Low dark-steel console legs at y=30
    for fx in (4, 22, 40):
        cv.rect(fx, 29, fx + 3, 30, out)
        cv.hline(fx + 1, fx + 2, 30, pal.c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# 8. cp-w01-apt-laund.png — 32x48 (2x3, Class A)
#    드럼 세탁기·건조기 적층 타워
# ---------------------------------------------------------------------------
def draw_apt_laund(pal: Palette) -> Canvas:
    cv = Canvas(32, 48, pal)
    out = pal.c("kuro", 0)

    # 3/4 Top Roof Plane (x=3..28, y=2..10)
    for y in range(2, 11):
        inset = 2 if y == 2 else (1 if y == 3 else 0)
        lx, rx = 3 + inset, 28 - inset
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 2:
                cv.set(x, y, out)
            elif y == 10:
                cv.set(x, y, pal.c("coolwhite", 5))
            else:
                cv.set(x, y, pal.c("coolwhite", 4 if x < 22 else 3))

    # Folded towels + cyan detergent canister on top-left of roof for 3/4 depth
    cv.rect(6, 5, 13, 8, pal.c("teal", 3))
    cv.hline(6, 13, 5, pal.c("teal", 5))
    cv.rect(7, 3, 12, 5, pal.c("pink", 3))
    cv.hline(7, 12, 3, pal.c("pink", 5))
    cv.rect(19, 4, 22, 8, pal.c("glass", 4))
    cv.hline(19, 22, 4, pal.c("orange", 4))

    # Main Appliance Tower Front Shell (x=3..28, y=11..46)
    cv.rect(3, 11, 28, 46, pal.c("coolwhite", 3))
    cv.vline(4, 11, 44, pal.c("coolwhite", 5))
    cv.vline(5, 11, 44, pal.c("coolwhite", 4))
    cv.vline(26, 11, 44, pal.c("coolwhite", 2))
    cv.vline(27, 11, 44, pal.c("coolwhite", 1))
    cv.frame(3, 11, 28, 46, out)

    # Upper Dryer Control Fascia (y=11..14)
    cv.rect(4, 11, 27, 14, pal.c("kuro", 1))
    cv.hline(4, 27, 14, out)
    # Dispenser seam, rotary chrome dial, amber OLED timer
    cv.hline(5, 10, 12, pal.c("kuro", 3))
    cv.rect(15, 12, 16, 13, pal.c("steel", 5))
    cv.hline(19, 23, 12, pal.c("orange", 5))
    cv.set(25, 12, pal.c("teal", 5))

    # Helper for glowing circular porthole doors
    def draw_porthole(cy: float, is_washer: bool) -> None:
        cx = 15.5
        for y in range(int(cy - 7), int(cy + 8)):
            for x in range(8, 24):
                d = math.hypot(x - cx, y - cy)
                if d <= 6.3:
                    if d > 5.3:
                        cv.set(x, y, out)
                    elif d > 4.1:
                        # Brushed chrome/slate outer door ring shaded top-left
                        lit = (x - cx) + (y - cy) < 0
                        cv.set(x, y, pal.c("steel", 5) if lit else pal.c("kuro", 2))
                    else:
                        if is_washer:
                            # Washer: dark upper drum + glowing cyan sloshing suds wave below
                            wave_y = cy + (0.6 if (x % 4 < 2) else -0.2)
                            if y < wave_y - 0.5:
                                cv.set(x, y, pal.c("glass", 0))
                            elif y < wave_y + 0.6:
                                cv.set(x, y, pal.c("glass", 6))
                            else:
                                cv.set(x, y, pal.c("glass", 4 if x < cx else 3))
                        else:
                            # Dryer: dark drum with warm amber/pink tumbling heat glow
                            if (x + y) % 5 == 0 and y >= cy - 1:
                                cv.set(x, y, pal.c("pink", 3))
                            elif y > cy:
                                cv.set(x, y, pal.c("orange", 3 if x < cx + 2 else 2))
                            else:
                                cv.set(x, y, pal.c("ink", 0))
        # Door latch handle on right side of porthole + glass reflection glint
        ly = int(cy)
        cv.rect(20, ly - 1, 21, ly + 1, pal.c("kuro", 3))
        cv.set(13, ly - 2, pal.c("white", 6))
        cv.set(12, ly - 1, pal.c("glass", 5))

    draw_porthole(20.5, is_washer=False)

    # Middle Stacking Coupler Belt (y=28)
    cv.hline(4, 27, 28, pal.c("kuro", 2))
    cv.hline(12, 19, 28, pal.c("teal", 4))

    # Lower Washer Control Fascia (y=29..32)
    cv.rect(4, 29, 27, 32, pal.c("coolwhite", 2))
    cv.rect(5, 30, 10, 31, pal.c("coolwhite", 4))  # detergent drawer pull
    cv.rect(12, 29, 27, 32, pal.c("kuro", 1))
    cv.hline(4, 27, 32, out)
    cv.rect(15, 30, 16, 31, pal.c("steel", 5))
    cv.hline(19, 24, 30, pal.c("glass", 6))
    cv.set(25, 30, pal.c("pink", 4))

    draw_porthole(38.5, is_washer=True)

    # Anti-vibration dark base plinth & drain filter hatch (y=44..46)
    cv.rect(4, 45, 27, 45, pal.c("kuro", 2))
    cv.rect(22, 43, 25, 45, pal.c("coolwhite", 2))
    cv.frame(22, 43, 25, 45, pal.c("kuro", 2))
    return cv


# ---------------------------------------------------------------------------
# 9. cp-w01-apt-ac.png — 16x32 (1x2, Class A)
#    실내 공기청정기·제습 모듈 타워
# ---------------------------------------------------------------------------
def draw_apt_ac(pal: Palette) -> Canvas:
    cv = Canvas(16, 32, pal)
    out = pal.c("kuro", 0)

    # Cylindrical body (x=2..13, y=5..30) with curved bottom contour
    col_shades = {
        2: out,
        3: pal.c("coolwhite", 3),
        4: pal.c("coolwhite", 4),
        5: pal.c("coolwhite", 5),
        6: pal.c("white", 6),
        7: pal.c("coolwhite", 4),
        8: pal.c("coolwhite", 4),
        9: pal.c("coolwhite", 3),
        10: pal.c("coolwhite", 2),
        11: pal.c("coolwhite", 1),
        12: pal.c("coolwhite", 0),
        13: out,
    }
    for x in range(2, 14):
        bot_y = 29 if x in (2, 13) else (30 if x in (3, 4, 11, 12) else 30)
        top_y = 6 if x in (2, 13) else 5
        for y in range(top_y, bot_y + 1):
            cv.set(x, y, col_shades[x])

    # Curved dark rubberized base plinth (y=28..30)
    for x in range(2, 14):
        if x in (2, 13):
            cv.set(x, 28, out)
            cv.set(x, 29, (0, 0, 0, 0))
        else:
            cv.set(x, 28, pal.c("kuro", 2 if x < 8 else 1))
            cv.set(x, 29, pal.c("kuro", 2 if x < 7 else 1))
            cv.set(x, 30, out if 4 <= x <= 11 else (0, 0, 0, 0))
    cv.set(3, 29, out)
    cv.set(12, 29, out)

    # 3/4 Elliptical Top Vent & Glowing Teal Ring Status Indicator (y=2..9)
    cx, cy = 7.5, 5.5
    for y in range(2, 10):
        for x in range(2, 14):
            d = math.hypot((x - cx) / 5.6, (y - cy) / 3.3)
            if d <= 1.05:
                if d > 0.86:
                    cv.set(x, y, out if y <= 4 or x in (2, 13) else pal.c("coolwhite", 2))
                elif d > 0.68:
                    cv.set(x, y, pal.c("coolwhite", 5 if x < 9 else 4))
                elif d > 0.45:
                    # Luminous glowing teal status ring
                    cv.set(x, y, pal.c("glass", 6) if (x < 8 and y < 6) else pal.c("teal", 4))
                else:
                    # Recessed dark turbine exhaust grille
                    cv.set(x, y, pal.c("kuro", 1) if (x + y) % 2 == 0 else pal.c("kuro", 2))
    cv.set(7, 5, pal.c("teal", 5))

    # Pill-shaped vertical OLED PM2.5 / Humidity Readout (x=6..9, y=11..16)
    cv.rect(6, 11, 9, 16, out)
    cv.set(7, 12, pal.c("glass", 6))
    cv.set(8, 12, pal.c("teal", 5))
    cv.hline(7, 8, 14, pal.c("teal", 4))
    cv.set(7, 15, pal.c("green", 4))  # clean AQI dot

    # Curved mid-body housing seam (y=18..19)
    for x in range(3, 13):
        sy = 18 if x in (3, 12) else 19
        cv.set(x, sy, pal.c("coolwhite", 1 if x > 8 else 2))

    # Lower 360-degree micro-perforated air intake matrix (y=21..26)
    for y in range(21, 27):
        for x in range(4, 12):
            if (x + y) % 2 == 0:
                cv.set(x, y, pal.c("kuro", 2 if x < 8 else 1))
    return cv


# ---------------------------------------------------------------------------
# 10. cp-w01-apt-rug.png — 48x32 (3x2, Class C, decal=true)
#     어두운 모노톤 미니멀 거실 러그(바닥)
# ---------------------------------------------------------------------------
def draw_apt_rug(pal: Palette) -> Canvas:
    cv = Canvas(48, 32, pal)

    # Walkable flat apartment rug (x=2..45, y=2..29) + subtle stitched end fringe (x=1, x=46)
    for y in range(3, 29, 2):
        cv.set(1, y, pal.c("asphalt", 2))
        cv.set(1, y + 1 if y + 1 < 29 else y, pal.c("kuro", 1))
        cv.set(46, y, pal.c("asphalt", 1))
        cv.set(46, y + 1 if y + 1 < 29 else y, pal.c("kuro", 1))

    # Outer dark slate binding hem
    cv.chamfer_box(2, 2, 45, 29, pal.c("asphalt", 1), pal.c("kuro", 1))
    cv.hline(4, 43, 3, pal.c("asphalt", 2))
    cv.vline(3, 4, 27, pal.c("asphalt", 2))

    # Calm woven dark charcoal field (x=4..43, y=4..27) — low contrast for walkable clarity
    weave_palette = [
        pal.c("asphalt", 1),  # #2a2838
        pal.c("kuro", 2),     # #2f2e42
        pal.c("asphalt", 2),  # #3a3848
        pal.c("kuro", 2),     # #2f2e42
    ]
    for y in range(4, 28):
        for x in range(4, 44):
            w_idx = (x + y * 2) % 4
            cv.set(x, y, weave_palette[w_idx])

    # Minimalist monotone architectural bands inside weave
    for bx in (13, 14, 33, 34):
        for y in range(7, 25):
            cv.set(bx, y, pal.c("tarmac", 2) if (bx + y) % 2 == 0 else pal.c("asphalt", 2))

    # Subtle inset cyber teal accent line (x=5..42, y=5..26) with circuit corner notches
    teal_calm = pal.c("teal", 2)
    teal_hi = pal.c("teal", 3)
    teal_dim = pal.c("teal", 1)

    cv.hline(7, 40, 5, teal_calm)
    cv.hline(7, 40, 26, teal_dim)
    cv.vline(5, 7, 24, teal_calm)
    cv.vline(42, 7, 24, teal_dim)

    # Chamfered circuit corner nodes
    corners = [
        (6, 6, 8, 5, 5, 8),
        (41, 6, 39, 5, 42, 8),
        (6, 25, 8, 26, 5, 23),
        (41, 25, 39, 26, 42, 23),
    ]
    for cx, cy, hx, hy, vx, vy in corners:
        cv.set(cx, cy, teal_hi)
        cv.set(hx, hy, teal_hi)
        cv.set(vx, vy, teal_hi)

    # Subtle cyber hash ticks along left-inner accent bar
    for tx in (10, 12, 14):
        cv.set(tx, 7, teal_calm)
        cv.set(tx, 24, teal_dim)
    return cv


# ---------------------------------------------------------------------------
# Batch Manifest & 5x2 Preview Sheet Builder (4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, Callable[[Palette], Canvas]]] = [
    ("cp-w01-apt-caps.png", 48, 48, draw_apt_caps),
    ("cp-w01-apt-bed.png", 32, 48, draw_apt_bed),
    ("cp-w01-apt-desk.png", 48, 32, draw_apt_desk),
    ("cp-w01-apt-chair.png", 32, 32, draw_apt_chair),
    ("cp-w01-apt-kitch.png", 48, 32, draw_apt_kitch),
    ("cp-w01-apt-ward.png", 32, 48, draw_apt_ward),
    ("cp-w01-apt-tv.png", 48, 32, draw_apt_tv),
    ("cp-w01-apt-laund.png", 32, 48, draw_apt_laund),
    ("cp-w01-apt-ac.png", 16, 32, draw_apt_ac),
    ("cp-w01-apt-rug.png", 48, 32, draw_apt_rug),
]


def build_preview_4x(rendered: list[tuple[str, Image.Image]], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 244, 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, im) in enumerate(rendered):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(32, 30, 48, 255),
            outline=(65, 66, 87, 255),
        )
        # Checkerboard stage inside cell
        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 26, x0 + cell_w - 12, y0 + cell_h - 12
        tile = 12
        for ty in range(sy0, sy1, tile):
            for tx in range(sx0, sx1, tile):
                even = ((tx - sx0) // tile + (ty - sy0) // tile) % 2 == 0
                bg = (42, 40, 56, 255) if even else (36, 34, 50, 255)
                draw.rectangle([tx, ty, min(tx + tile - 1, sx1), min(ty + tile - 1, sy1)], fill=bg)

        w, h = im.size
        stem = Path(fname).stem
        draw.text((x0 + 12, y0 + 10), f"{idx + 1}. {stem} ({w}x{h})", fill=(221, 226, 232, 255))

        # 4x NEAREST main preview centered
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right corner of stage
        ix0 = sx1 - w - 8
        iy0 = sy0 + 4
        draw.rectangle([ix0 - 2, iy0 - 2, ix0 + w + 2, iy0 + h + 2], fill=(20, 18, 31, 255), outline=(87, 90, 108, 255))
        sheet.alpha_composite(im, (ix0, iy0))

    sheet.save(out_path)


def main() -> None:
    pal = Palette(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []

    for fname, exp_w, exp_h, fn in ITEMS:
        cv = fn(pal)
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}"
        out_file = PIECES_DIR / fname
        im = cv.save(out_file)
        rendered.append((fname, im))
        print(f"Generated {out_file.relative_to(BATCH_DIR)} ({exp_w}x{exp_h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(rendered, preview_path)
    print(f"Built {preview_path.relative_to(BATCH_DIR)}")


if __name__ == "__main__":
    main()
