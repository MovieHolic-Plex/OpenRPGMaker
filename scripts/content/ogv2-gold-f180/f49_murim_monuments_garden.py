#!/usr/bin/env python3
"""
Subagent F49 — Murim-Wuxia Part 2: Bell/Drum Towers, Martial Statues & Taihu Rocks (6 Gold Standard Sprites)
Target pack: tiledata/murim-wuxia/ogv2-f180/
Locked palette: harness/object-gen-v2/palettes/murim-wuxia.json (pv=0, av=0, #000000=0, ZERO Hanja/Hangul/English text)

Sprites authored at 1x (16px grid):
  1. mu-f18-str-bronze-bell-pavilion.png     (4x5 = 64x80px, structure) Open Vermilion-Pillared Celadon-Tile Bell Pavilion
  2. mu-f18-prop-patriarch-jade-statue.png   (3x5 = 48x80px, prop) Carved Pale-Jade Sword Immortal Statue on Lotus Plinth
  3. mu-f18-prop-guardian-stone-lion-pair.png (4x3 = 64x48px, prop) Pair of Carved Blue-Granite Guardian Lions (Brocade Ball & Cub)
  4. mu-f18-prop-taihu-scholar-rock.png      (4x4 = 64x64px, prop) Perforated Jiangnan Taihu Scholar's Rock & Bonsai Pine in Basin
  5. mu-f18-prop-plum-blossom-tree.png       (4x5 = 64x80px, prop) Gnarled Ancient Wuxia Crimson Plum-Blossom Tree & Mossy Stone
  6. mu-f18-prop-wooden-man-alley-dummies.png (4x3 = 64x48px, prop) Pair of Shaolin/Sect Mechanical Wooden Dummy Peg-Frames
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import tempfile
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = REPO_ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ==============================================================================
# Palette Bank & Strict Binary-Alpha Pixel Canvas
# ==============================================================================


class PaletteBank:
    """Strict lookup helper over `murim-wuxia.json` material ramps."""

    def __init__(self, palette_path: Path = PALETTE_PATH) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        self.allowed_rgb: set[tuple[int, int, int]] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            parsed: list[RGBA] = []
            for hx in hex_list:
                s = hx.strip().lstrip("#")
                if len(s) != 6:
                    raise ValueError(f"Invalid hex {hx} in {ramp_name}")
                r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
                parsed.append((r, g, b, 255))
                self.allowed_rgb.add((r, g, b))
            self.ramps[ramp_name] = parsed

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Deterministic integer-grid RGBA canvas enforcing locked palette & binary alpha."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.buf[y][x][3] == 255

    def get(self, x: int, y: int) -> RGBA:
        return self.buf[y][x] if self.in_bounds(x, y) else TRANSPARENT

    def put(self, x: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        if color[3] == 0:
            if not only_if_empty:
                self.buf[y][x] = TRANSPARENT
            return
        if only_if_empty and self.buf[y][x][3] != 0:
            return
        r, g, b, _ = color
        if (r, g, b) == (0, 0, 0) or (r, g, b) not in self.pal.allowed_rgb:
            raise ValueError(f"Illegal pixel RGB {(r, g, b)} at ({x}, {y})")
        self.buf[y][x] = (r, g, b, 255)

    def erase(self, x: int, y: int) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color, only_if_empty=only_if_empty)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_if_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color, only_if_empty=only_if_empty)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_trapezoid(self, y0: int, y1: int, x0_top: float, x1_top: float, x0_bot: float, x1_bot: float, color: RGBA) -> set[tuple[int, int]]:
        """Inclusive integer scanline trapezoid fill (zero bottom-row slit)."""
        pts: set[tuple[int, int]] = set()
        span = max(1, y1 - y0)
        for py in range(y0, y1 + 1):
            t = (py - y0) / span
            xa = max(0, int(round(x0_top + (x0_bot - x0_top) * t)))
            xb = min(self.w - 1, int(round(x1_top + (x1_bot - x1_top) * t)))
            for px in range(xa, xb + 1):
                self.put(px, py, color)
                pts.add((px, py))
        return pts

    def fill_polygon(self, verts: Sequence[tuple[float, float]], color: RGBA) -> set[tuple[int, int]]:
        ys = [v[1] for v in verts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        filled: set[tuple[int, int]] = set()
        n = len(verts)
        for py in range(y_min, y_max + 1):
            sample_y = py + 0.01 if py == y_max else py + 0.5
            x_hits: list[float] = []
            for i in range(n):
                x0, y0 = verts[i]
                x1, y1 = verts[(i + 1) % n]
                if (y0 <= sample_y <= y1 and y0 != y1) or (y1 <= sample_y <= y0 and y0 != y1):
                    t = (sample_y - y0) / (y1 - y0)
                    if 0.0 <= t <= 1.0:
                        x_hits.append(x0 + t * (x1 - x0))
            x_hits.sort()
            for k in range(0, len(x_hits) - 1, 2):
                xa = max(0, int(round(x_hits[k])))
                xb = min(self.w - 1, int(round(x_hits[k + 1])))
                for px in range(xa, xb + 1):
                    self.put(px, py, color)
                    filled.add((px, py))
        return filled

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, color: RGBA, *, only_if_empty: bool = False) -> set[tuple[int, int]]:
        pts: set[tuple[int, int]] = set()
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                d = ((px - cx) / max(0.5, rx)) ** 2 + ((py - cy) / max(0.5, ry)) ** 2
                if d <= 1.0:
                    self.put(px, py, color, only_if_empty=only_if_empty)
                    pts.add((px, py))
        return pts

    def soft_outline(self, pts: Iterable[tuple[int, int]], outline_col: RGBA) -> None:
        for px, py in list(pts):
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if self.in_bounds(nx, ny) and not self.is_opaque(nx, ny):
                    self.put(nx, ny, outline_col)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = []
        for row in self.buf:
            flat.extend(row)
        im.putdata(flat)
        return im


def _hash2d(x: int, y: int, seed: int = 17) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


# ==============================================================================
# Sprite 1: mu-f18-str-bronze-bell-pavilion.png (4x5 tiles = 64x80px, structure)
# Open Vermilion-Pillared Celadon-Tile Bell Pavilion (종루) + Bronze Bell & Striker
# ==============================================================================


def build_bronze_bell_pavilion(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(64, 80, pal)
    asp = pal.ramp("asphalt")
    ink = pal.ramp("ink")
    kaw = pal.ramp("kawara")
    st = pal.ramp("stone")
    pav = pal.ramp("pavement")
    tl = pal.ramp("teal")
    mid = pal.ramp("midori")
    red = pal.ramp("red")
    brk = pal.ramp("brick")
    mp = pal.ramp("maple")
    cha = pal.ramp("cha")
    org = pal.ramp("orange")
    wd = pal.ramp("wood")
    ced = pal.ramp("cedar")
    ms = pal.ramp("moss")

    # 1) Grounded Contact Shadow beneath stepped blue-granite foundation (y=73..78)
    cv.fill_ellipse(32.0, 75.5, 28.5, 3.2, asp[0])
    cv.fill_rect(6, 74, 57, 77, asp[0])
    cv.hline(9, 54, 78, asp[1])

    # 2) 3/4 Stepped Blue-Granite Platform (기단, y=56..75)
    deck_pts = cv.fill_trapezoid(56, 65, 10, 53, 6, 57, pav[4])
    for px, py in deck_pts:
        if py == 56:
            cv.put(px, py, st[2])
        elif py == 65:
            cv.put(px, py, st[6] if px < 42 else st[5])
        elif px in (6, 57):
            cv.put(px, py, st[1])
        else:
            gx, gy = (px - 8) % 8, (py - 56) % 4
            if gy == 0 or gx == 0:
                cv.put(px, py, pav[2] if px > 32 else pav[3])
            else:
                cv.put(px, py, st[5] if (px < 30 and py < 61) else (st[4] if px < 44 else pav[3]))

    # Bell drop shadow on center of granite deck
    cv.fill_ellipse(31.5, 61.5, 9.5, 2.5, pav[1])
    cv.fill_ellipse(31.5, 61.5, 6.5, 1.6, pav[0])

    # Front ashlar granite retaining wall (x=6..57, y=66..75)
    for py in range(66, 76):
        for px in range(6, 58):
            if py == 66:
                cv.put(px, py, st[1])
            elif py == 75 or px in (6, 57):
                cv.put(px, py, st[0] if (py == 75 or px == 57) else st[1])
            else:
                course = (py - 67) // 3
                if (py - 67) % 3 == 2 or ((px + course * 5) % 10 == 0):
                    cv.put(px, py, pav[1] if px > 34 else pav[2])
                else:
                    cv.put(px, py, st[4 if (py <= 69 and px < 32) else (3 if px < 44 else 2)])

    for mx, my in ((8, 74), (9, 73), (10, 74), (53, 74), (54, 73), (55, 74)):
        cv.put(mx, my, ms[2] if my == 74 else ms[3])

    # Central 3-step stone stairs with cheek-blocks (소맷돌, x=22..41, y=65..76)
    for py in range(65, 77):
        cv.put(22, py, st[1])
        cv.put(23, py, st[5] if py < 73 else st[3])
        cv.put(40, py, st[4] if py < 73 else st[2])
        cv.put(41, py, st[0])
    for step_i, sy in enumerate((66, 69, 72)):
        cv.hline(24, 39, sy, st[6] if step_i < 2 else st[5])
        cv.hline(24, 39, sy + 1, st[3])
        cv.hline(24, 39, sy + 2, pav[1])
    cv.hline(23, 40, 75, st[1])
    cv.hline(23, 40, 76, asp[0])

    # 3) Recessed Open Pavilion Ceiling & Rear Vermilion Columns (y=33..58)
    cv.fill_rect(13, 33, 50, 42, ink[0])
    cv.fill_rect(15, 42, 48, 50, asp[1])
    for rx0 in (17, 43):
        for py in range(35, 57):
            cv.put(rx0, py, mp[0])
            cv.put(rx0 + 1, py, red[2] if py > 40 else mp[1])
            cv.put(rx0 + 2, py, mp[2] if py > 40 else mp[1])
            cv.put(rx0 + 3, py, mp[0])
        cv.fill_rect(rx0 - 1, 56, rx0 + 4, 58, st[2])
        cv.hline(rx0, rx0 + 3, 56, st[4])

    # Rear low wooden balustrade (난간) glimpsed left and right of bell
    for bx0, bx1 in ((14, 21), (42, 49)):
        cv.hline(bx0, bx1, 51, brk[3])
        cv.hline(bx0, bx1, 52, mp[1])
        cv.hline(bx0, bx1, 55, mp[1])
        for px in range(bx0 + 1, bx1, 2):
            cv.vline(px, 53, 54, red[2])

    # 4) Giant Cast-Bronze Temple Bell (범종, x=21..42, y=34..59)
    cv.fill_rect(30, 34, 33, 38, cha[2])
    cv.vline(30, 34, 38, org[4])
    cv.vline(31, 35, 38, org[5])
    cv.put(29, 37, cha[5])
    cv.put(34, 37, cha[3])

    for py in range(39, 59):
        half_w = 5 if py == 39 else (7 if py == 40 else (8 if py <= 44 else (9 if py <= 52 else (10 if py <= 55 else 11))))
        x_left, x_right = 31 - half_w, 32 + half_w
        for px in range(x_left, x_right + 1):
            nx = (px - 31.5) / max(1.0, half_w)
            if px == x_left:
                col = cha[1]
            elif px == x_right:
                col = cha[0]
            elif nx < -0.58:
                col = cha[4]
            elif nx < -0.20:
                col = org[5] if py <= 46 else cha[6]
            elif nx < 0.15:
                col = cha[5]
            elif nx < 0.52:
                col = cha[4] if py < 53 else cha[3]
            else:
                col = cha[2]
            if py in (41, 55) and x_left + 1 < px < x_right - 1:
                col = tl[3] if (px + py) % 3 == 0 else cha[5]
            elif py in (42, 56) and x_left + 1 < px < x_right - 1:
                col = cha[2] if px % 2 == 0 else ms[3]
            cv.put(px, py, col)

    # Raised bronze 9-stud boss panels (유곽) & circular lotus striking medallion (당좌)
    for px0 in (25, 34):
        cv.fill_rect(px0, 44, px0 + 4, 48, cha[2])
        for bx in (px0 + 1, px0 + 3):
            for by in (45, 47):
                cv.put(bx, by, org[5] if px0 == 25 else cha[6])
    cv.vline(31, 43, 54, org[4])
    cv.vline(32, 43, 54, cha[3])
    for py in range(49, 54):
        for px in range(35, 40):
            if (px - 37) ** 2 + (py - 51) ** 2 <= 4:
                cv.put(px, py, org[5] if (px == 37 and py == 51) else cha[5])
    for vx, vy in ((24, 50), (25, 53), (39, 53), (28, 54)):
        cv.put(vx, vy, tl[2])
    for px in range(21, 43):
        if px in (21, 42):
            cv.put(px, 58, cha[1])
        elif 24 <= px <= 39:
            cv.put(px, 58, ink[0] if 26 <= px <= 37 else cha[1])
            if 25 <= px <= 38:
                cv.put(px, 57, cha[6] if px < 32 else cha[4])
    cv.hline(26, 37, 59, ink[1])

    # 5) Front Vermilion Columns (x=10..14 and x=49..53) & Suspended Striker Beam (당목)
    for cx0 in (10, 49):
        for py in range(32, 63):
            cv.put(cx0, py, mp[0])
            cv.put(cx0 + 1, py, red[4] if py > 36 else mp[2])
            cv.put(cx0 + 2, py, red[3] if py > 35 else mp[1])
            cv.put(cx0 + 3, py, brk[2] if py > 35 else mp[0])
            cv.put(cx0 + 4, py, mp[0])
        cv.fill_rect(cx0 - 1, 62, cx0 + 5, 65, st[3])
        cv.hline(cx0, cx0 + 4, 61, st[6])
        cv.hline(cx0 - 1, cx0 + 5, 62, st[5])
        cv.hline(cx0 - 1, cx0 + 5, 65, st[1])

    for rx in (46, 55):
        for ry in range(33, 49):
            cv.put(rx, ry, st[3] if ry % 2 == 0 else st[1])
    for py in range(48, 53):
        for px in range(41, 60):
            if py == 48:
                col = ced[4] if 43 <= px <= 57 else wd[1]
            elif py == 52:
                col = wd[0]
            elif px in (41, 42):
                col = org[5] if py == 49 else org[3]
            elif px in (58, 59):
                col = cha[5] if py == 49 else cha[2]
            elif px in (46, 55):
                col = st[5] if py == 49 else st[2]
            else:
                col = ced[3] if py == 49 else (wd[4] if py == 50 else wd[2])
            cv.put(px, py, col)

    # Under-eave shadow band, Dancheong tie-beam & bracket sets (창방/두공, y=29..33)
    cv.hline(9, 54, 29, ink[0])
    cv.fill_rect(9, 30, 54, 33, mid[1])
    cv.hline(9, 54, 31, tl[3])
    cv.hline(9, 54, 32, brk[3])
    cv.hline(9, 54, 33, mp[0])
    for bx in (12, 20, 28, 35, 43, 51):
        cv.fill_rect(bx - 1, 29, bx + 1, 31, brk[4])
        cv.put(bx, 30, org[5])

    # 6) Sweeping 3/4 Celadon-Glazed Hip-and-Gable Roof (청기와 팔작지붕, y=1..28)
    for py in range(7, 29):
        t = (py - 7) / 21.0
        flare = int(round(13.0 * (t ** 1.28)))
        x0, x1 = 15 - flare, 48 + flare
        y_shift_outer = -2 if abs(t - 1.0) < 0.12 else 0
        for px in range(x0, x1 + 1):
            dist_edge = min(px - x0, x1 - px)
            ey = py + (y_shift_outer if dist_edge <= 2 and py >= 24 else 0)
            if dist_edge == 0:
                cv.put(px, ey, kaw[0])
            elif dist_edge == 1:
                cv.put(px, ey, kaw[4] if px < 32 else kaw[3])
            else:
                rib_phase = (px - 32) % 3
                sun_side = px < 32
                if py == 28:
                    col = tl[5] if rib_phase == 1 else (mid[2] if rib_phase == 0 else kaw[0])
                elif rib_phase == 0:
                    col = mid[1] if sun_side else mid[0]
                elif rib_phase == 1:
                    col = tl[4] if (sun_side and py < 19) else (mid[5] if sun_side else mid[4])
                else:
                    col = mid[4] if sun_side else tl[2]
                cv.put(px, ey, col)

    for step in range(21):
        py = 8 + step
        lx = 15 - int(round(13.0 * ((step / 20.0) ** 1.28)))
        rx = 48 + int(round(13.0 * ((step / 20.0) ** 1.28)))
        cv.plot_row = ((lx, kaw[0]), (lx + 1, kaw[5]), (lx + 2, kaw[2]), (rx, kaw[0]), (rx - 1, kaw[4]), (rx - 2, kaw[1]))
        for rpx, rcol in cv.plot_row:
            cv.put(rpx, py, rcol)
    for ux, uy, col in ((2, 25, kaw[0]), (3, 24, kaw[5]), (4, 25, tl[4]), (61, 25, kaw[0]), (60, 24, kaw[4]), (59, 25, tl[3])):
        cv.put(ux, uy, col)

    # Main top ridge beam (용마루, x=15..48, y=4..7) + ridge horns (치미) + sacred finial (보주)
    cv.fill_rect(15, 4, 48, 7, kaw[2])
    cv.hline(15, 48, 4, kaw[0])
    cv.hline(16, 47, 5, kaw[6])
    cv.hline(16, 47, 6, kaw[4])
    cv.hline(15, 48, 7, kaw[1])
    for hx0, dir_s in ((13, -1), (50, 1)):
        cv.vline(hx0, 2, 6, kaw[0])
        cv.vline(hx0 - dir_s, 3, 6, kaw[5])
        cv.put(hx0, 2, tl[4])
    cv.fill_rect(30, 2, 33, 4, org[4])
    cv.put(31, 1, org[5])
    cv.put(32, 1, cha[6])
    cv.put(30, 2, org[5])
    cv.put(33, 3, cha[2])
    cv.hline(29, 34, 4, kaw[0])

    return cv


# ==============================================================================
# Sprite 2: mu-f18-prop-patriarch-jade-statue.png (3x5 tiles = 48x80px, prop)
# Carved Pale-Jade / Granite Statue of a Flowing-Robed Sword Immortal on Lotus Plinth
# ==============================================================================


def build_patriarch_jade_statue(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(48, 80, pal)
    asp = pal.ramp("asphalt")
    st = pal.ramp("stone")
    pav = pal.ramp("pavement")
    cw = pal.ramp("coolwhite")
    wh = pal.ramp("white")
    ms = pal.ramp("moss")
    tl = pal.ramp("teal")
    cha = pal.ramp("cha")
    org = pal.ramp("orange")
    red = pal.ramp("red")

    # 1) Grounded Contact Shadow beneath stepped pedestal (y=73..78)
    cv.fill_ellipse(23.5, 75.5, 20.0, 2.8, asp[0])
    cv.fill_rect(5, 74, 42, 77, asp[0])
    cv.hline(8, 39, 78, asp[1])

    # 2) 3/4 Stepped Blue-Granite Lower Plinth (하대석, x=4..43, y=63..75)
    plinth_top = cv.fill_trapezoid(63, 66, 8, 39, 5, 42, st[5])
    for px, py in plinth_top:
        if py == 63:
            cv.put(px, py, st[1])
        elif py == 66:
            cv.put(px, py, st[6] if px < 30 else st[5])
        elif px in (5, 42):
            cv.put(px, py, st[1])
        else:
            cv.put(px, py, st[5] if px < 26 else st[4])

    for py in range(67, 76):
        x0 = 5 if py < 72 else 4
        x1 = 42 if py < 72 else 43
        for px in range(x0, x1 + 1):
            if py == 75 or px in (x0, x1):
                cv.put(px, py, st[0])
            elif py == 67:
                cv.put(px, py, st[2])
            elif py == 72:
                cv.put(px, py, st[5] if px < 28 else st[4])
            elif (py in (69, 70)) and (9 <= px <= 38) and (px not in (23, 24)):
                cv.put(px, py, pav[2] if (px + py) % 2 == 0 else st[3])
            else:
                cv.put(px, py, st[4] if px < 26 else (st[3] if px < 36 else st[2]))

    # Moss cushions & bronze incense burner + celadon wine cups on front altar ledge
    for mx, my in ((6, 74), (7, 73), (8, 74), (39, 74), (40, 73), (41, 74), (11, 66)):
        cv.put(mx, my, ms[3] if my < 74 else ms[2])
    cv.fill_rect(22, 64, 25, 66, cha[4])
    cv.hline(22, 25, 64, org[5])
    cv.put(21, 65, cha[2])
    cv.put(26, 65, cha[2])
    for cx0 in (16, 30):
        cv.fill_rect(cx0, 65, cx0 + 1, 66, tl[4])
        cv.put(cx0, 65, wh[5])

    # 3) Recessed Waist & 3/4 Carved Pale-Jade Lotus Throne (연화대, y=49..63)
    for py in range(59, 64):
        for px in range(12, 36):
            if px in (12, 35) or py == 63:
                cv.put(px, py, ms[1])
            elif py == 59:
                cv.put(px, py, st[1])
            else:
                bead = (px - 14) % 4 in (1, 2) and py in (60, 61)
                cv.put(px, py, ms[4] if bead else ms[2])

    lotus_top = cv.fill_trapezoid(49, 52, 13, 34, 9, 38, cw[4])
    for px, py in lotus_top:
        cv.put(px, py, st[1] if py == 49 else (wh[5] if px < 26 else cw[3]))

    # Ring of 7 sculpted upturned pale-jade lotus petals (앙련, y=52..59)
    for pcx in (11, 15, 19, 24, 28, 32, 36):
        for py in range(52, 60):
            t = (py - 52) / 7.0
            hw = 2 if 0.15 <= t <= 0.85 else 1
            for px in range(pcx - hw, pcx + hw + 1):
                if px in (pcx - hw, pcx + hw) or py == 59:
                    cv.put(px, py, ms[1] if px > 24 else st[2])
                elif py == 52:
                    cv.put(px, py, wh[6] if pcx <= 24 else cw[5])
                elif px < pcx:
                    cv.put(px, py, wh[5] if pcx <= 26 else cw[4])
                elif px == pcx:
                    cv.put(px, py, cw[4] if py < 56 else ms[4])
                else:
                    cv.put(px, py, ms[3] if pcx > 24 else cw[2])

    # 4) Carved Pale-Jade Flowing-Robed Sword Immortal Figure (백옥 검선상, y=3..50)
    jade_pts: set[tuple[int, int]] = set()

    def put_jade(px: int, py: int, col: RGBA) -> None:
        cv.put(px, py, col)
        jade_pts.add((px, py))

    # Wind-swept celestial jade sash ribbons (표대) billowing left & right of robes
    ribbon_left = [(13, 28), (10, 31), (8, 35), (7, 40), (9, 44), (11, 46), (11, 42), (10, 37), (12, 32)]
    ribbon_right = [(34, 27), (38, 30), (40, 35), (41, 41), (39, 46), (37, 47), (38, 42), (38, 36), (35, 31)]
    for px, py in cv.fill_polygon(ribbon_left, cw[4]):
        put_jade(px, py, wh[5] if px <= 9 else ms[4])
    for px, py in cv.fill_polygon(ribbon_right, ms[4]):
        put_jade(px, py, cw[4] if py < 35 else ms[3])

    # Cascading pleated lower martial robe skirt (도포 하단 주름, x=11..36, y=30..50)
    for px, py in cv.fill_trapezoid(30, 50, 17, 30, 12, 35, cw[3]):
        fold = (px - 14) % 4
        sun_left = px < 24
        if py >= 49:
            col = wh[5] if sun_left else cw[3]
        elif fold == 0:
            col = ms[2] if not sun_left else ms[3]
        elif fold == 1:
            col = wh[6] if (sun_left and py < 42) else (wh[5] if sun_left else cw[4])
        elif fold == 2:
            col = cw[4] if sun_left else ms[4]
        else:
            col = ms[4] if sun_left else ms[3]
        put_jade(px, py, col)

    # Torso, crossed Daoist/martial collar & wide draping sleeves (x=11..36, y=16..31)
    torso_poly = [(18, 16), (29, 16), (36, 22), (35, 31), (12, 31), (11, 22)]
    for px, py in cv.fill_polygon(torso_poly, cw[4]):
        if py <= 18:
            col = wh[6] if px < 26 else cw[5]
        elif px < 17:
            col = wh[5] if px <= 14 else (ms[3] if py > 27 else cw[4])
        elif px > 30:
            col = cw[4] if py < 22 else (ms[2] if py > 27 else ms[3])
        else:
            col = cw[4] if px < 24 else ms[4]
        put_jade(px, py, col)

    for step in range(7):
        put_jade(20 + step, 16 + step, wh[6])
        put_jade(27 - step, 16 + step, cw[5])
        put_jade(21 + step, 17 + step, ms[2])
    for px in range(17, 31):
        put_jade(px, 29, wh[5] if px < 24 else cw[3])
        put_jade(px, 30, tl[4] if 22 <= px <= 25 else ms[3])

    # Noble Immortal Head, Jade Hairpin Topknot, Long Brows & Flowing Beard (y=3..22)
    for rx, ry in ((27, 7), (28, 7), (29, 8), (30, 9), (31, 10), (32, 11), (33, 12)):
        put_jade(rx, ry, cw[4] if ry < 10 else ms[3])
    for py in range(3, 8):
        hw = 2 if py >= 5 else 1
        for px in range(23 - hw, 25 + hw):
            put_jade(px, py, wh[6] if px <= 23 else (tl[4] if py == 6 else cw[4]))
    for hx, hcol in ((20, wh[6]), (21, wh[5]), (26, cw[4]), (27, ms[4])):
        put_jade(hx, 5, hcol)

    # Rounded sculpted head & cheekbones (x=20..27, y=8..15)
    for py in range(8, 16):
        xa = 21 if py in (8, 15) else 20
        xb = 26 if py in (8, 15) else 27
        for px in range(xa, xb + 1):
            if py == 9 and px in (21, 22, 25, 26):
                col = wh[6]  # Swept immortal white-jade eyebrows (장미)
            elif py == 10 and px in (21, 25):
                col = ms[2]  # Serene eyes
            elif px == 23 and py in (10, 11, 12):
                col = wh[6]  # Sculpted nose bridge
            elif px <= 23:
                col = wh[5]
            else:
                col = cw[4] if px < 26 else ms[4]
            put_jade(px, py, col)

    for py in range(13, 22):
        half = 2 if py < 18 else (1 if py < 20 else 0)
        for px in range(23 - half, 25 + half):
            put_jade(px, py, wh[6] if (px <= 23 and py % 2 == 1) else cw[4])

    cv.soft_outline(jade_pts, st[1])

    # 5) Upright Double-Edged Jian Sword (장검) & Clasped Hands in Sword-Seal (y=15..45)
    cv.fill_rect(23, 15, 24, 16, org[5])
    cv.put(22, 16, cha[4])
    cv.put(25, 16, cha[3])
    for py in range(17, 23):
        cv.put(23, py, cha[6] if py % 2 == 0 else cha[4])
        cv.put(24, py, cha[3])

    for py in range(20, 25):
        for px in range(19, 23):
            cv.put(px, py, wh[6] if py == 20 else wh[5])
        for px in range(25, 29):
            cv.put(px, py, cw[4] if py == 20 else ms[4])
    cv.hline(19, 28, 25, ms[2])
    cv.hline(20, 27, 23, org[5])
    cv.put(19, 22, org[5])
    cv.put(28, 22, cha[5])
    cv.hline(21, 26, 24, cha[3])

    for py in range(25, 44):
        cv.put(22, py, st[2])
        cv.put(23, py, wh[6] if py < 38 else cw[5])
        cv.put(24, py, tl[5] if py % 3 == 0 else cw[3])
        cv.put(25, py, st[1])
    cv.put(23, 44, wh[6])
    cv.put(24, 44, st[2])
    cv.put(23, 45, st[1])
    for ty in range(17, 23):
        cv.put(26, ty, red[4] if ty < 20 else red[2])

    return cv


# ==============================================================================
# Sprite 3: mu-f18-prop-guardian-stone-lion-pair.png (4x3 tiles = 64x48px, prop)
# Pair of Carved Blue-Granite Guardian Lions (석사자: Male + Brocade Ball, Female + Cub)
# ==============================================================================


def build_guardian_stone_lion_pair(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(64, 48, pal)
    kaw = pal.ramp("kawara")
    wh = pal.ramp("white")
    red = pal.ramp("red")
    cha = pal.ramp("cha")
    org = pal.ramp("orange")
    ms = pal.ramp("moss")
    asp = pal.ramp("asphalt")

    def draw_spiral_curl(cx: int, cy: int, sun_left: bool) -> None:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    cv.put(cx, cy, kaw[7] if sun_left else kaw[6])
                elif dy == -1:
                    cv.put(cx + dx, cy + dy, kaw[6] if dx <= 0 else kaw[4])
                elif dy == 1:
                    cv.put(cx + dx, cy + dy, kaw[1])
                else:
                    cv.put(cx + dx, cy + dy, kaw[5] if dx < 0 else kaw[2])

    # 1) Twin Carved 3/4 Blue-Granite Pedestals (Left x=3..28, Right x=35..60; 6px center gap)
    for x0, x1 in ((3, 28), (35, 60)):
        cv.fill_rect(x0 - 1, 44, x1 + 1, 46, asp[0])
        cv.hline(x0 + 1, x1 - 1, 47, asp[1])
        mid_x = (x0 + x1) // 2
        for px, py in cv.fill_trapezoid(30, 33, x0 + 2, x1 - 2, x0, x1, kaw[5]):
            if py == 30 or px in (x0, x1):
                cv.put(px, py, kaw[1])
            elif py == 33:
                cv.put(px, py, kaw[7] if px < mid_x + 4 else kaw[6])
            else:
                cv.put(px, py, kaw[6] if px < mid_x else kaw[5])

        for py in range(34, 45):
            xa = x0 + 1 if 36 <= py <= 40 else x0
            xb = x1 - 1 if 36 <= py <= 40 else x1
            for px in range(xa, xb + 1):
                if py == 44 or px in (xa, xb):
                    cv.put(px, py, kaw[0])
                elif py == 34:
                    cv.put(px, py, kaw[2])
                elif py == 35:
                    cv.put(px, py, kaw[4] if (px - x0) % 3 != 0 else kaw[2])
                elif 36 <= py <= 40:
                    panel = (xa + 2 <= px <= xb - 2) and (37 <= py <= 39)
                    cv.put(px, py, (kaw[5] if ((px - xa) + (py - 37)) % 3 == 0 else kaw[2]) if panel else kaw[3])
                elif py == 41:
                    cv.put(px, py, kaw[6] if px < mid_x + 3 else kaw[4])
                else:
                    cv.put(px, py, kaw[4] if px < mid_x else kaw[2])
        cv.put(x0 + 1, 43, ms[2])
        cv.put(x0 + 2, 43, ms[3])
        cv.put(x1 - 2, 43, ms[2])

    # 2) LEFT GUARDIAN LION — Male Lion (수사자) + Carved Openwork Brocade Ball (수구)
    left_pts: set[tuple[int, int]] = set()

    def put_l(px: int, py: int, col: RGBA) -> None:
        cv.put(px, py, col)
        left_pts.add((px, py))

    for tx, ty in ((7, 29), (6, 28), (5, 26), (5, 24), (6, 22), (7, 20), (6, 19), (7, 27), (6, 25)):
        put_l(tx, ty, kaw[5] if tx <= 6 else kaw[3])

    for px, py in cv.fill_polygon([(9, 16), (22, 16), (23, 23), (18, 31), (8, 31), (7, 24)], kaw[4]):
        if px <= 12 and py >= 21:
            col = kaw[6] if px <= 10 else kaw[4]
        elif py <= 19:
            col = kaw[5] if px < 17 else kaw[4]
        else:
            col = kaw[4] if px < 16 else kaw[2]
        put_l(px, py, col)
    for px in range(8, 14):
        put_l(px, 31, kaw[6] if px % 2 == 0 else kaw[2])

    # Openwork brocade ball (수구, x=18..25, y=24..31) + carved silk ribbons on pedestal
    for py in range(24, 32):
        for px in range(18, 26):
            if (px - 21.5) ** 2 + (py - 27.5) ** 2 <= 14.5:
                lat = ((px + py) % 2 == 0)
                if py <= 25:
                    col = kaw[7] if lat else kaw[4]
                elif px >= 24 or py >= 30:
                    col = kaw[1]
                else:
                    col = kaw[6] if lat else kaw[2]
                put_l(px, py, col)
    # Carved stone brocade ribbon tails draping onto pedestal front edge
    for rx, ry, rcol in ((16, 30, red[3]), (17, 30, red[4]), (15, 31, red[2]), (25, 30, red[2]), (26, 31, red[1])):
        cv.put(rx, ry, rcol)
    for py in range(19, 25):
        for px in range(18, 23):
            put_l(px, py, kaw[6] if px <= 20 else kaw[4])
    for px in (19, 21, 23):
        put_l(px, 24, kaw[7])

    for px in range(10, 23):
        put_l(px, 18, red[3] if px < 18 else red[1])
    put_l(17, 19, org[5])
    put_l(18, 19, cha[5])
    put_l(17, 20, cha[3])

    for px, py in cv.fill_polygon([(10, 4), (22, 4), (25, 9), (25, 15), (21, 17), (10, 17), (8, 11)], kaw[4]):
        put_l(px, py, kaw[6] if (py <= 7 and px <= 19) else (kaw[5] if px <= 16 else kaw[3]))
    for cx, cy in ((11, 6), (15, 5), (19, 5), (10, 10), (10, 14), (13, 15)):
        draw_spiral_curl(cx, cy, True)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                left_pts.add((cx + dx, cy + dy))

    cv.hline(14, 24, 8, kaw[7])
    for ex, ecol in ((16, kaw[1]), (17, wh[6]), (22, kaw[1]), (23, wh[5])):
        cv.put(ex, 9, ecol)
    cv.fill_rect(19, 10, 23, 12, kaw[6])
    cv.put(20, 12, kaw[1])
    cv.put(22, 12, kaw[1])
    cv.fill_rect(16, 13, 23, 15, kaw[0])
    cv.put(17, 13, wh[5])
    cv.put(22, 13, wh[5])
    cv.put(17, 15, wh[4])
    cv.put(22, 15, wh[4])
    cv.fill_rect(19, 14, 20, 15, kaw[5])
    cv.hline(16, 23, 16, kaw[5])
    cv.soft_outline(left_pts, kaw[0])

    # 3) RIGHT GUARDIAN LION — Female Lion (암사자) + Playful Upturned Stone Cub (새끼 사자)
    right_pts: set[tuple[int, int]] = set()

    def put_r(px: int, py: int, col: RGBA) -> None:
        cv.put(px, py, col)
        right_pts.add((px, py))

    for tx, ty in ((56, 29), (57, 28), (58, 26), (58, 24), (57, 22), (56, 20), (57, 19), (56, 27), (57, 25)):
        put_r(tx, ty, kaw[4] if tx <= 57 else kaw[2])

    for px, py in cv.fill_polygon([(41, 16), (54, 16), (56, 24), (55, 31), (45, 31), (40, 23)], kaw[4]):
        if px >= 51 and py >= 21:
            col = kaw[5] if px <= 53 else kaw[3]
        elif py <= 19:
            col = kaw[5] if px < 49 else kaw[3]
        else:
            col = kaw[4] if px < 46 else kaw[2]
        put_r(px, py, col)
    for px in range(50, 56):
        put_r(px, 31, kaw[5] if px % 2 == 0 else kaw[2])

    # Mother's raised left foreleg (x=42..46, y=19..24) & clearly separated upturned stone cub (x=37..46, y=24..31)
    for py in range(19, 24):
        for px in range(42, 47):
            put_r(px, py, kaw[6] if px <= 44 else kaw[4])
    for py in range(25, 32):
        for px in range(38, 47):
            if (px - 42.2) ** 2 + ((py - 28.5) * 1.2) ** 2 <= 16.0:
                put_r(px, py, kaw[6] if py <= 27 else (kaw[5] if px <= 42 else kaw[3]))
    # Crisp 1px dark groove separating cub from mother's chest + cub's upturned head, ears & paws!
    for gx, gy in ((42, 24), (43, 24), (44, 24), (46, 26), (46, 27)):
        put_r(gx, gy, kaw[1])
    for cx_p, cy_p, ccol in ((38, 24, kaw[6]), (39, 25, kaw[7]), (40, 26, wh[5]), (41, 26, kaw[1]), (43, 25, kaw[7]), (45, 25, kaw[7])):
        put_r(cx_p, cy_p, ccol)

    for px in range(41, 54):
        put_r(px, 18, red[3] if px < 48 else red[1])
    put_r(45, 19, org[5])
    put_r(46, 19, cha[5])
    put_r(46, 20, cha[3])

    for px, py in cv.fill_polygon([(41, 4), (53, 4), (55, 11), (53, 17), (42, 17), (38, 15), (38, 9)], kaw[4]):
        put_r(px, py, kaw[6] if (py <= 7 and px <= 49) else (kaw[5] if px <= 46 else kaw[3]))
    for cx, cy in ((44, 5), (48, 5), (52, 6), (53, 10), (53, 14), (50, 15)):
        draw_spiral_curl(cx, cy, False)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                right_pts.add((cx + dx, cy + dy))

    cv.hline(39, 49, 8, kaw[7])
    for ex, ecol in ((40, wh[6]), (41, kaw[1]), (46, wh[5]), (47, kaw[1])):
        cv.put(ex, 9, ecol)
    cv.fill_rect(40, 10, 44, 12, kaw[6])
    cv.put(41, 12, kaw[1])
    cv.put(43, 12, kaw[1])
    cv.hline(39, 47, 13, kaw[6])
    cv.hline(39, 47, 14, kaw[1])
    cv.hline(40, 46, 15, kaw[5])
    cv.hline(41, 45, 16, kaw[3])
    cv.soft_outline(right_pts, kaw[0])

    return cv


# ==============================================================================
# Sprite 4: mu-f18-prop-taihu-scholar-rock.png (4x4 tiles = 64x64px, prop)
# Sculptural Perforated Jiangnan Taihu Scholar's Rock + Bonsai Pine in Stone Basin
# ==============================================================================


def build_taihu_scholar_rock(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(64, 64, pal)
    asp = pal.ramp("asphalt")
    st = pal.ramp("stone")
    pav = pal.ramp("pavement")
    cw = pal.ramp("coolwhite")
    wh = pal.ramp("white")
    tl = pal.ramp("teal")
    gl = pal.ramp("glass")
    ms = pal.ramp("moss")
    fol = pal.ramp("foliage")
    grn = pal.ramp("green")
    ced = pal.ramp("cedar")
    wd = pal.ramp("wood")

    # 1) Grounded Contact Shadow beneath Jiangnan stone basin (y=57..62)
    cv.fill_ellipse(31.5, 59.5, 25.0, 2.8, asp[0])
    cv.fill_rect(9, 58, 54, 61, asp[0])
    cv.hline(12, 51, 62, asp[1])

    # 2) 3/4 Carved Jiangnan Bluestone Water Basin (청석 수반, x=7..56, y=42..60)
    for py in range(42, 52):
        if py <= 47:
            t = (py - 42) / 5.0
            xa, xb = int(round(13 - 6 * t)), int(round(50 + 6 * t))
        else:
            t = (py - 47) / 4.0
            xa, xb = int(round(7 + 2 * t)), int(round(56 - 2 * t))
        for px in range(xa, xb + 1):
            if py == 42 or px in (xa, xb):
                cv.put(px, py, st[1])
            elif py == 51:
                cv.put(px, py, st[6] if px < 38 else st[5])
            else:
                cv.put(px, py, st[5] if px < 34 else st[4])

    for py in range(44, 50):
        xa = 15 - (py - 44) if py <= 47 else 11 + (py - 47)
        xb = 48 + (py - 44) if py <= 47 else 52 - (py - 47)
        for px in range(xa, xb + 1):
            if py == 44:
                cv.put(px, py, st[2])
            elif ((px + py * 2) % 7 == 0) and py >= 46:
                cv.put(px, py, gl[6] if px < 34 else tl[4])
            else:
                cv.put(px, py, tl[1] if (22 <= px <= 40 and py <= 47) else tl[2])

    # Miniature mossy companion stone sitting in left side of water basin (x=14..21, y=44..49)
    for py in range(44, 50):
        for px in range(14, 22):
            if (px - 17.5) ** 2 + ((py - 46.8) * 1.4) ** 2 <= 12.0:
                cv.put(px, py, ms[4] if py <= 45 else (st[4] if px < 18 else st[2]))
    cv.hline(15, 20, 49, gl[5])

    # Carved front stone basin wall & 4 sculpted corner cloud-feet (y=52..60)
    for py in range(52, 58):
        for px in range(9, 55):
            if px in (9, 54) or py == 57:
                cv.put(px, py, st[0])
            elif py == 52:
                cv.put(px, py, st[2])
            elif 53 <= py <= 55 and 14 <= px <= 49 and px not in (31, 32):
                cv.put(px, py, pav[2] if (px + py) % 3 == 0 else st[3])
            else:
                cv.put(px, py, st[4] if px < 32 else st[2])
    for fx0 in (11, 22, 38, 49):
        cv.fill_rect(fx0, 57, fx0 + 3, 59, st[3])
        cv.hline(fx0, fx0 + 3, 57, st[5])
        cv.hline(fx0, fx0 + 3, 60, st[0])

    # 3) Sculptural Perforated Jiangnan Taihu Scholar's Rock (태호석: 瘦·皺·漏·透, y=3..48)
    rock_lobes = [
        (29.5, 42.5, 7.2, 6.2),
        (26.0, 36.5, 6.8, 5.8),
        (35.0, 35.5, 6.8, 5.5),
        (19.5, 25.5, 8.2, 7.2),
        (31.0, 25.0, 8.5, 7.8),
        (41.5, 27.5, 7.5, 6.5),
        (24.0, 15.5, 8.8, 7.2),
        (34.5, 12.0, 9.5, 8.2),
        (30.5, 6.8, 6.5, 4.2),
        (42.0, 16.5, 6.5, 5.5),
        (14.5, 21.0, 4.8, 4.2),
    ]
    rock_pts: set[tuple[int, int]] = set()
    for cx, cy, rx, ry in rock_lobes:
        for px, py in cv.fill_ellipse(cx, cy, rx, ry, st[4]):
            rock_pts.add((px, py))

    # Carve 3 genuine water-worn THROUGH-PERFORATIONS (투공, transparent interior!)
    holes = [
        (31.0, 17.5, 3.3, 3.8),
        (20.5, 25.0, 2.3, 2.8),
        (36.5, 32.5, 2.6, 3.0),
    ]
    hole_set: set[tuple[int, int]] = set()
    for hcx, hcy, hrx, hry in holes:
        for py in range(int(hcy - hry - 2), int(hcy + hry + 2) + 1):
            for px in range(int(hcx - hrx - 2), int(hcx + hrx + 2) + 1):
                if ((px - hcx) / hrx) ** 2 + ((py - hcy) / hry) ** 2 <= 1.0 and (px, py) in rock_pts:
                    cv.erase(px, py)
                    rock_pts.remove((px, py))
                    hole_set.add((px, py))

    # Organic curved crag fissure paths (주름 결, replacing artificial dot grid!)
    fissure_set: set[tuple[int, int]] = set()
    fissure_curves = [
        [(26, 7), (25, 9), (25, 11), (26, 13)],
        [(37, 8), (38, 10), (38, 13), (37, 15)],
        [(16, 18), (15, 20), (15, 23), (16, 26)],
        [(27, 23), (26, 26), (27, 29), (28, 33), (27, 37), (26, 41)],
        [(43, 23), (44, 26), (43, 29), (42, 32)],
        [(32, 36), (31, 39), (31, 43), (32, 46)],
    ]
    for curve in fissure_curves:
        for fpx, fpy in curve:
            fissure_set.add((fpx, fpy))

    for px, py in sorted(rock_pts):
        up_empty = (px, py - 1) not in rock_pts
        up2_empty = (px, py - 2) not in rock_pts
        dn_empty = (px, py + 1) not in rock_pts
        lf_empty = (px - 1, py) not in rock_pts
        rt_empty = (px + 1, py) not in rock_pts

        adj_hole_below = (px, py + 1) in hole_set or (px, py + 2) in hole_set
        adj_hole_above = (px, py - 1) in hole_set
        adj_hole_right = (px + 1, py) in hole_set
        adj_hole_left = (px - 1, py) in hole_set

        if up_empty and (px, py - 1) not in hole_set:
            col = st[1]
        elif dn_empty or rt_empty:
            col = st[0] if not adj_hole_below else st[1]
        elif lf_empty and not adj_hole_left:
            col = st[2]
        elif adj_hole_above:
            col = wh[5] if px < 35 else cw[4]
        elif adj_hole_below or adj_hole_right:
            col = st[1]
        elif adj_hole_left:
            col = cw[4]
        elif up2_empty:
            col = wh[5] if px < 34 else cw[4]
        elif (px, py) in fissure_set:
            col = st[2] if px < 30 else st[1]
        elif (px - 1, py) in fissure_set:
            col = cw[4] if px < 34 else st[5]
        else:
            sun_bias = (33 - px) * 0.06 + (28 - py) * 0.05
            if sun_bias > 0.85:
                col = cw[4]
            elif sun_bias > 0.15:
                col = st[5]
            elif sun_bias > -0.55:
                col = st[4]
            else:
                col = st[3]
        cv.put(px, py, col)

    cv.hline(23, 36, 48, gl[5])
    # Tiny miniature white river pebbles & floating duckweed in right basin corner
    for pbx, pby, pbcol in ((41, 47, cw[4]), (42, 47, st[4]), (45, 48, fol[4]), (46, 48, ms[4])):
        cv.put(pbx, pby, pbcol)

    # 4) Velvety Moss Cushions & Gnarled Bonsai Pine Shoot (분재 소나무 가지, x=39..60, y=9..23)
    moss_spots = (
        (15, 19), (16, 19), (22, 11), (23, 11), (24, 12),
        (27, 39), (28, 40), (38, 22), (39, 22), (34, 38),
    )
    for mx, my in moss_spots:
        if (mx, my) in rock_pts:
            cv.put(mx, my, ms[4] if (mx + my) % 2 == 0 else fol[3])

    pine_bough = (
        (39, 21), (40, 21), (41, 20), (42, 20), (43, 19), (44, 18), (45, 18),
        (46, 17), (47, 17), (48, 17), (49, 16), (50, 16), (51, 16), (52, 15),
        (45, 19), (46, 20), (47, 20), (48, 21),
    )
    for bx, by in pine_bough:
        cv.put(bx, by, ced[3] if by <= 17 else wd[1])
        cv.put(bx, by + 1, wd[0])

    pine_pts: set[tuple[int, int]] = set()
    pine_pads = (
        (48.0, 12.0, 5.5, 2.8),
        (54.5, 15.0, 5.2, 2.6),
        (49.0, 19.5, 4.8, 2.4),
    )
    for pcx, pcy, prx, pry in pine_pads:
        for py in range(int(pcy - pry - 1), int(pcy + pry + 1) + 1):
            for px in range(int(pcx - prx - 1), int(pcx + prx + 1) + 1):
                jag = 0.18 * (((px * 3 + py * 5) % 4) - 1.5)
                if ((px - pcx) / prx) ** 2 + ((py - pcy) / pry) ** 2 <= 1.0 + jag:
                    if py <= pcy - 1:
                        col = grn[4] if (px + py) % 2 == 0 else fol[5]
                    elif py <= pcy:
                        col = fol[4] if px < pcx + 1 else fol[3]
                    else:
                        col = fol[2] if (px + py) % 2 == 0 else fol[1]
                    cv.put(px, py, col)
                    pine_pts.add((px, py))
    cv.soft_outline(pine_pts, fol[0])

    return cv


# ==============================================================================
# Sprite 5: mu-f18-prop-plum-blossom-tree.png (4x5 tiles = 64x80px, prop)
# Gnarled Ancient Wuxia Crimson Plum-Blossom Tree (홍매화) & Fallen Petals on Stone
# ==============================================================================


def build_plum_blossom_tree(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(64, 80, pal)
    asp = pal.ramp("asphalt")
    st = pal.ramp("stone")
    pav = pal.ramp("pavement")
    ms = pal.ramp("moss")
    fol = pal.ramp("foliage")
    dw = pal.ramp("darkwood")
    wd = pal.ramp("wood")
    ced = pal.ramp("cedar")
    mp = pal.ramp("maple")
    red = pal.ramp("red")
    pnk = pal.ramp("pink")
    wh = pal.ramp("white")
    org = pal.ramp("orange")

    # 1) Grounded Contact Shadow beneath root mound & mossy garden boulder (y=71..78)
    cv.fill_ellipse(32.5, 74.5, 25.5, 3.4, asp[0])
    cv.fill_rect(10, 73, 55, 76, asp[0])
    cv.hline(14, 51, 77, asp[1])

    # 2) Mossy Jiangnan Garden Boulder & Root Mound at Tree Base (y=56..74)
    for px, py in cv.fill_ellipse(26.5, 69.5, 15.5, 4.5, ms[2]):
        if py >= 73:
            cv.put(px, py, ms[0])
        elif py <= 67:
            cv.put(px, py, ms[4] if (px + py) % 3 == 0 else ms[3])
        else:
            cv.put(px, py, ms[2] if (px * 3 + py) % 4 != 0 else fol[2])

    # Companion smaller garden stepping stone on left of trunk roots (x=9..18, y=67..73)
    left_stone = cv.fill_polygon([(11, 67), (16, 67), (18, 70), (17, 73), (9, 73), (9, 70)], st[3])
    for px, py in left_stone:
        if py == 67:
            cv.put(px, py, st[1])
        elif py == 68:
            cv.put(px, py, st[5] if px < 15 else ms[3])
        elif py == 73 or px in (9, 18):
            cv.put(px, py, st[0])
        else:
            cv.put(px, py, st[4] if px < 14 else st[2])

    boulder_poly = [(39, 57), (49, 57), (54, 62), (55, 69), (51, 73), (37, 73), (35, 66)]
    boulder_pts = cv.fill_polygon(boulder_poly, st[4])
    boulder_cracks = {
        (43, 62), (44, 63), (44, 64), (45, 65),
        (45, 66), (48, 66), (49, 67), (49, 68),
    }
    for px, py in boulder_pts:
        edge = any(
            (px + dx, py + dy) not in boulder_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if edge:
            cv.put(px, py, st[0] if (py >= 71 or px >= 53) else st[1])
        elif py <= 61:
            is_moss = (38 <= px <= 47 and py <= 60) or ((px + py) % 5 == 0 and py == 61)
            if is_moss and py <= 59:
                cv.put(px, py, ms[4])
            elif is_moss:
                cv.put(px, py, ms[3])
            else:
                cv.put(px, py, st[5])
        elif (px, py) in boulder_cracks:
            cv.put(px, py, pav[1])
        else:
            cv.put(px, py, st[4] if px < 46 else st[2])

    # 3) Gnarled Dragon-Twisted Ancient Plum Trunk & Spreading Boughs (용트림 고목 줄기, y=15..73)
    trunk_pts: set[tuple[int, int]] = set()

    def draw_gnarled_limb(pts_seq: Sequence[tuple[int, int, int]]) -> None:
        for i in range(len(pts_seq) - 1):
            x0, y0, r0 = pts_seq[i]
            x1, y1, r1 = pts_seq[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
            for s in range(steps + 1):
                t = s / steps
                cx = x0 + (x1 - x0) * t
                cy = y0 + (y1 - y0) * t
                rr = r0 + (r1 - r0) * t
                for py in range(int(cy - rr - 1), int(cy + rr + 1) + 1):
                    for px in range(int(cx - rr - 1), int(cx + rr + 1) + 1):
                        if (px - cx) ** 2 + (py - cy) ** 2 <= rr ** 2:
                            trunk_pts.add((px, py))

    draw_gnarled_limb([(27, 68, 4), (25, 60, 4), (28, 51, 4), (31, 43, 3), (28, 34, 3), (27, 24, 2)])
    draw_gnarled_limb([(25, 66, 3), (19, 69, 2), (14, 71, 1)])
    draw_gnarled_limb([(27, 67, 2), (26, 71, 2), (25, 73, 1)])
    draw_gnarled_limb([(29, 66, 3), (35, 69, 2), (39, 71, 1)])
    draw_gnarled_limb([(29, 41, 3), (21, 35, 2), (13, 30, 2), (9, 26, 1)])
    draw_gnarled_limb([(20, 35, 2), (15, 39, 1), (11, 41, 1)])
    draw_gnarled_limb([(30, 38, 3), (39, 31, 2), (47, 26, 2), (52, 22, 1)])
    draw_gnarled_limb([(43, 29, 2), (48, 34, 1), (52, 37, 1)])
    draw_gnarled_limb([(28, 28, 2), (34, 20, 2), (38, 15, 1)])

    # Shade longitudinal twisted plum bark ridges (no regular checkerboard!)
    for px, py in sorted(trunk_pts):
        lf_out = (px - 1, py) not in trunk_pts
        rt_out = (px + 1, py) not in trunk_pts
        up_out = (px, py - 1) not in trunk_pts
        dn_out = (px, py + 1) not in trunk_pts
        if rt_out or (dn_out and py > 65):
            col = dw[0]
        elif lf_out or up_out:
            col = dw[1]
        elif 27 <= px <= 29 and 50 <= py <= 53:
            col = dw[0] if (px == 28 and 51 <= py <= 52) else dw[2]
        else:
            twist = int(round(px + math.sin(py * 0.25) * 2.0)) % 3
            if px <= 27:
                col = ced[2] if twist == 0 else (wd[3] if twist == 1 else wd[2])
            else:
                col = wd[2] if twist == 0 else dw[2]
        cv.put(px, py, col)

    # 4) Multi-Lobed Clustered Crimson Plum-Blossom Canopy (홍매화 군락, 10 jagged clusters)
    blossom_clusters = [
        (15.0, 26.0, 10.5, 7.5, 0),
        (11.5, 37.5, 7.8, 5.5, -1),
        (48.5, 22.5, 10.2, 7.2, 0),
        (50.5, 34.5, 8.2, 5.8, -1),
        (24.0, 14.5, 10.8, 7.8, 1),
        (36.5, 13.0, 10.0, 7.2, 1),
        (29.5, 8.5, 8.5, 5.5, 2),
        (21.5, 23.5, 8.0, 6.0, 1),
        (36.0, 24.5, 7.8, 5.8, 0),
        (29.0, 18.5, 7.5, 5.5, 2),
    ]

    canopy_pts: set[tuple[int, int]] = set()
    for li, (cx, cy, rx, ry, bias) in enumerate(blossom_clusters):
        x0, x1 = max(1, int(cx - rx - 2)), min(62, int(cx + rx + 2))
        y0, y1 = max(1, int(cy - ry - 2)), min(46, int(cy + ry + 2))
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                dx, dy = (px - cx) / rx, (py - cy) / ry
                ang_mod = 0.22 * math.sin(px * 0.85 + li) + 0.18 * math.cos(py * 0.95 - li)
                d2 = dx * dx + dy * dy
                if d2 > 1.0 + ang_mod:
                    continue
                light = (-dx * 0.55 - dy * 0.72) + bias * 0.18
                tuft = _hash2d(px // 2, py // 2, seed=31 + li) % 5
                if dy > 0.58 or d2 > 0.88 + ang_mod * 0.7:
                    col = mp[1] if light < -0.1 else mp[2]
                elif light > 0.45:
                    col = pnk[5] if tuft == 0 else (pnk[4] if tuft < 3 else red[4])
                elif light > 0.08:
                    col = red[4] if tuft < 2 else (pnk[3] if tuft == 2 else red[3])
                elif light > -0.28:
                    col = red[3] if tuft < 3 else mp[3]
                else:
                    col = mp[2] if tuft < 3 else mp[1]
                cv.put(px, py, col)
                canopy_pts.add((px, py))

    cv.soft_outline(canopy_pts, mp[0])

    # Crisp 5-petal hero plum blossoms with blush petals & golden-amber stamens!
    hero_blossoms = [
        (26, 7), (32, 9), (20, 12), (28, 15), (38, 12), (13, 22),
        (22, 22), (34, 22), (47, 19), (53, 23), (10, 35), (49, 32), (30, 20),
    ]
    for bx, by in hero_blossoms:
        cv.put(bx, by, org[5])
        cv.put(bx, by - 1, wh[6])
        cv.put(bx - 1, by, pnk[5])
        cv.put(bx + 1, by, pnk[4])
        cv.put(bx, by + 1, red[4])

    for tx, ty in ((4, 26), (5, 39), (58, 21), (57, 35), (24, 4), (39, 6)):
        cv.put(tx, ty, dw[1])
        cv.put(tx, ty - 1, pnk[4])
        cv.put(tx + (1 if tx > 32 else -1), ty - 1, red[3])

    # 5) Scattered Fallen Crimson & Blush Plum Petals on Mossy Stone, Mound & Air
    drifting_and_fallen = [
        (17, 48, pnk[5]), (18, 48, red[3]), (44, 46, pnk[4]),
        (41, 58, pnk[5]), (42, 58, red[4]), (46, 60, pnk[4]), (49, 63, red[3]),
        (39, 65, pnk[5]), (44, 68, red[4]), (45, 68, pnk[4]), (51, 70, red[3]),
        (16, 68, pnk[5]), (17, 68, red[3]), (21, 70, pnk[4]), (23, 72, red[4]),
        (30, 71, pnk[5]), (33, 69, red[3]), (13, 71, red[4]),
    ]
    for fx, fy, fcol in drifting_and_fallen:
        cv.put(fx, fy, fcol)

    return cv


# ==============================================================================
# Sprite 6: mu-f18-prop-wooden-man-alley-dummies.png (4x3 tiles = 64x48px, prop)
# Pair of Shaolin/Sect Mechanical Wooden Dummy Peg-Frames (목인장 2기) on Bluestone
# ==============================================================================


def build_wooden_man_alley_dummies(pal: PaletteBank) -> PixelCanvas:
    cv = PixelCanvas(64, 48, pal)
    st = pal.ramp("stone")
    pav = pal.ramp("pavement")
    asp = pal.ramp("asphalt")
    stl = pal.ramp("steel")
    wd = pal.ramp("wood")
    dw = pal.ramp("darkwood")
    ced = pal.ramp("cedar")
    cha = pal.ramp("cha")
    org = pal.ramp("orange")
    stw = pal.ramp("straw")
    red = pal.ramp("red")

    # 1) Twin 3/4 Bluestone Training Bases (Left x=3..29, Right x=34..60; 4px center gap)
    for x0, x1 in ((3, 29), (34, 60)):
        cv.fill_rect(x0 - 1, 44, x1 + 1, 46, asp[0])
        cv.hline(x0 + 2, x1 - 2, 47, asp[1])
        mid_x = (x0 + x1) // 2
        for px, py in cv.fill_trapezoid(34, 39, x0 + 3, x1 - 3, x0, x1, st[4]):
            if py == 34 or px in (x0, x1):
                cv.put(px, py, st[1])
            elif py == 39:
                cv.put(px, py, st[6] if px < mid_x + 4 else st[5])
            else:
                joint = ((px - x0) % 8 == 0)
                cv.put(px, py, pav[2] if joint else (st[5] if px < mid_x else st[4]))

        for py in range(40, 45):
            for px in range(x0, x1 + 1):
                if py == 44 or px in (x0, x1):
                    cv.put(px, py, st[0])
                elif py == 40:
                    cv.put(px, py, st[2])
                elif (px - x0) % 9 == 0:
                    cv.put(px, py, pav[1])
                else:
                    cv.put(px, py, st[4] if px < mid_x + 2 else st[2])

    cv.fill_ellipse(16.5, 37.5, 5.5, 1.5, pav[1])
    cv.fill_ellipse(47.0, 37.5, 6.2, 1.7, pav[1])

    # 2) LEFT DUMMY — Cantilevered Slat-Frame Shaolin Wooden Dummy (현수식 목인장)
    for fx0 in (5, 24):
        cv.fill_rect(fx0 - 1, 36, fx0 + 4, 38, st[2])
        cv.hline(fx0 - 1, fx0 + 4, 36, st[5])
        for py in range(8, 37):
            cv.put(fx0, py, dw[1])
            cv.put(fx0 + 1, py, ced[4] if py > 9 else ced[5])
            cv.put(fx0 + 2, py, wd[3])
            cv.put(fx0 + 3, py, dw[0])
        cv.hline(fx0, fx0 + 3, 7, dw[1])
        cv.hline(fx0 + 1, fx0 + 2, 8, ced[6])

    for sy in (12, 27):
        for px in range(4, 29):
            cv.put(px, sy, ced[5] if 8 < px < 24 else dw[1])
            cv.put(px, sy + 1, cha[5] if 8 < px < 24 else wd[3])
            cv.put(px, sy + 2, dw[1])
        cv.vline(4, sy, sy + 2, cha[6])
        cv.vline(28, sy, sy + 2, cha[4])

    for py in range(4, 35):
        for px in range(13, 20):
            col = dw[1] if px == 13 else (dw[0] if px == 19 else (cha[6] if px == 14 else ((cha[7] if py < 16 else cha[6]) if px == 15 else (cha[5] if px == 16 else (cha[4] if px == 17 else cha[2])))))
            cv.put(px, py, col)
    cv.hline(14, 18, 2, dw[1])
    cv.hline(13, 19, 3, cha[7])
    cv.hline(14, 18, 4, org[5])
    cv.hline(14, 18, 35, dw[0])

    for iy in (9, 24):
        for px in range(13, 20):
            cv.put(px, iy, stl[5] if px in (14, 15) else (stl[3] if px < 18 else stl[1]))
            cv.put(px, iy + 1, stl[1])
        cv.put(15, iy, stl[6])
        cv.put(17, iy, stl[4])

    for py in range(17, 23):
        for px in range(13, 20):
            if px in (13, 19):
                cv.put(px, py, stw[0])
            else:
                weave = (px + py) % 2 == 0
                cv.put(px, py, (stw[4] if weave else stw[3]) if px <= 16 else (stw[2] if weave else stw[1]))

    # Three staggered striking peg-arms + lower bent knee-sweep leg
    cv.line(14, 14, 9, 15, cha[6])
    cv.line(14, 15, 9, 16, cha[4])
    cv.line(14, 16, 10, 17, dw[1])
    cv.put(8, 15, org[5])
    cv.put(8, 16, dw[1])

    cv.line(18, 15, 23, 16, cha[6])
    cv.line(18, 16, 23, 17, cha[3])
    cv.line(18, 17, 22, 18, dw[0])
    cv.put(24, 16, cha[7])
    cv.put(24, 17, dw[0])

    cv.fill_rect(15, 20, 17, 22, cha[5])
    cv.put(16, 21, org[5])
    cv.hline(15, 17, 23, dw[0])

    for step, (lx, ly) in enumerate(((16, 30), (16, 31), (17, 32), (18, 33), (18, 34), (18, 35), (18, 36))):
        cv.put(lx - 1, ly, dw[1])
        cv.put(lx, ly, cha[6] if step < 4 else cha[5])
        cv.put(lx + 1, ly, cha[3])
        cv.put(lx + 2, ly, dw[0])
    cv.hline(17, 19, 37, dw[0])

    # 3) RIGHT DUMMY — Sect Mechanical Pivoting Wooden Man (기관 회전 목인장)
    cv.fill_ellipse(46.5, 35.5, 6.0, 2.2, stl[2])
    cv.fill_ellipse(46.5, 34.5, 5.2, 1.8, org[3])
    for gx in range(42, 52, 2):
        cv.put(gx, 36, org[5] if gx < 47 else cha[4])
        cv.put(gx + 1, 36, stl[1])

    for py in range(26, 35):
        for dx, dcol in enumerate((dw[1], cha[6], cha[5], cha[4], cha[2], dw[0])):
            cv.put(44 + dx, py, dcol)

    for py in range(12, 26):
        for px in range(41, 53):
            if px == 41:
                col = dw[1]
            elif px == 52:
                col = dw[0]
            elif py in (13, 24):
                col = stl[5] if px in (43, 46, 49) else (stl[3] if px < 48 else stl[1])
            else:
                col = cha[6] if px <= 43 else (cha[5] if px <= 46 else (cha[4] if px <= 49 else cha[2]))
            cv.put(px, py, col)
    cv.hline(42, 51, 11, cha[7])
    cv.hline(41, 52, 10, dw[1])
    cv.hline(42, 51, 26, dw[0])

    for py in range(16, 21):
        for px in range(45, 49):
            dist = abs(px - 46.5) + abs(py - 18.0)
            if dist <= 1.2:
                cv.put(px, py, org[5])
            elif dist <= 2.6:
                cv.put(px, py, red[3] if px <= 46 else red[2])

    cv.hline(44, 49, 2, dw[1])
    cv.hline(44, 49, 3, cha[7])
    for py in range(4, 11):
        for px in range(43, 51):
            if px == 43:
                col = dw[1]
            elif px == 50:
                col = dw[0]
            elif py == 6 and 45 <= px <= 48:
                col = dw[2]
            elif px == 46 and py in (7, 8):
                col = org[5]
            else:
                col = cha[6] if px <= 45 else (cha[5] if px <= 47 else cha[3])
            cv.put(px, py, col)

    for px in range(35, 42):
        pad = 36 <= px <= 39
        cv.put(px, 15, dw[1])
        cv.put(px, 16, stw[4] if pad else cha[6])
        cv.put(px, 17, stw[2] if pad else cha[4])
        cv.put(px, 18, dw[0])
    cv.put(35, 16, org[5])

    cv.fill_rect(52, 15, 56, 17, cha[5])
    cv.hline(52, 56, 15, dw[1])
    cv.fill_rect(56, 16, 58, 18, stl[4])
    cv.put(57, 17, stl[6])
    for py in range(18, 22):
        cv.put(55, py, dw[1])
        cv.put(56, py, stw[4] if py < 21 else org[5])
        cv.put(57, py, stw[2] if py < 21 else cha[5])
        cv.put(58, py, dw[0])
    cv.hline(55, 58, 22, dw[0])

    for kx, ky in ((44, 28), (43, 29), (42, 30), (41, 31), (40, 32)):
        cv.put(kx - 1, ky, dw[1])
        cv.put(kx, ky, cha[6])
        cv.put(kx + 1, ky, cha[4])
        cv.put(kx + 2, ky, dw[0])
    cv.put(39, 32, org[5])
    cv.hline(39, 41, 33, dw[0])

    return cv


# ==============================================================================
# Verification, Staging in TemporaryDirectory & Final Export
# ==============================================================================


SPRITE_BUILDERS = [
    ("mu-f18-str-bronze-bell-pavilion.png", (64, 80), build_bronze_bell_pavilion),
    ("mu-f18-prop-patriarch-jade-statue.png", (48, 80), build_patriarch_jade_statue),
    ("mu-f18-prop-guardian-stone-lion-pair.png", (64, 48), build_guardian_stone_lion_pair),
    ("mu-f18-prop-taihu-scholar-rock.png", (64, 64), build_taihu_scholar_rock),
    ("mu-f18-prop-plum-blossom-tree.png", (64, 80), build_plum_blossom_tree),
    ("mu-f18-prop-wooden-man-alley-dummies.png", (64, 48), build_wooden_man_alley_dummies),
]


def verify_png_strict(png_path: Path, pal: PaletteBank, expected_size: tuple[int, int]) -> dict[str, int]:
    """Verify exact pixel dimensions, pv=0, av=0, and #000000=0 against murim-wuxia.json."""
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        if rgba.size != expected_size:
            raise AssertionError(f"{png_path.name}: size {rgba.size} != {expected_size}")
        pv = 0
        av = 0
        black = 0
        opaque = 0
        raw_bytes = rgba.tobytes()
        for i in range(0, len(raw_bytes), 4):
            r, g, b, a = raw_bytes[i], raw_bytes[i + 1], raw_bytes[i + 2], raw_bytes[i + 3]
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in pal.allowed_rgb:
                    pv += 1
        if pv != 0 or av != 0 or black != 0:
            raise AssertionError(
                f"{png_path.name} FAILED gate: pv={pv}, av={av}, pure_black={black}"
            )
        return {"opaque": opaque, "pv": pv, "av": av, "black": black}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate F49 murim-wuxia bell pavilion, statues, rocks & dummies.")
    parser.add_argument("--out-dir", type=Path, default=PIECES_DIR, help="Destination 1x pieces directory")
    parser.add_argument("--x4-dir", type=Path, default=None, help="Optional 4x NEAREST preview directory")
    args = parser.parse_args()

    pal = PaletteBank(PALETTE_PATH)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.x4_dir is not None:
        args.x4_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f49_murim_") as tmp:
        stage_dir = Path(tmp)
        print(f"Staging 6 F49 Murim-Wuxia sprites in {stage_dir} ...")
        for fname, exp_dims, builder_fn in SPRITE_BUILDERS:
            canvas = builder_fn(pal)
            staged_png = stage_dir / fname
            img = canvas.to_image()
            img.save(staged_png, format="PNG")

            stats = verify_png_strict(staged_png, pal, exp_dims)
            dest_png = args.out_dir / fname
            shutil.copy2(staged_png, dest_png)

            if args.x4_dir is not None:
                im4 = img.resize((exp_dims[0] * 4, exp_dims[1] * 4), resample=Image.Resampling.NEAREST)
                im4.save(args.x4_dir / fname, format="PNG")

            print(
                f"  [PASS] {fname:44s} {exp_dims[0]:2d}x{exp_dims[1]:<2d} "
                f"opaque={stats['opaque']:4d} pv={stats['pv']} av={stats['av']} #000000={stats['black']}"
            )


if __name__ == "__main__":
    main()
