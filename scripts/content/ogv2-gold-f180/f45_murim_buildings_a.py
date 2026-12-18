#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F45) — Murim-Wuxia Hero Buildings A.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/murim-wuxia.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
sweeping celadon-indigo `청기와` fluted roofs, crisp Jiangnan Huizhou `백회벽` whitewash
(ZERO yellow sepia!), vermilion `주칠` lacquer columns & dark rosewood (`자단목`), rich
3/4 roof planes (45-56% of building height) with north-receding pediments, centered south
entrances, 2-tone ground contact shadows, and strict Mode-1 (`방식 1`) Carved Wuxia
Pictogram Plaques (ZERO Hanja/Hangul/English text anywhere).

Generates 4 Hero Buildings (280-420 lines per sprite):
  1. mu-f18-bld-orthodox-master-hall.png  (8x7 tiles = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  2. mu-f18-bld-divine-sword-forge.png    (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  3. mu-f18-bld-jianghu-money-house.png   (6x6 tiles =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  4. mu-f18-bld-bamboo-hermit-cottage.png (5x5 tiles =  80x80px)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "meta_f45.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_jiangnan_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Soft 2-tone cool blue-slate contact shadow anchored beneath stone plinths."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge_dist = min(x - x0, x1 - x, y1 - y)
            if x in (x0, x1) and y in (y0, y1):
                continue
            if (x - x0 + y - y0 < 2) or (x1 - x + y1 - y < 2):
                continue
            tone = 0 if (y <= y0 + 2 and edge_dist >= 2) else 1
            cv.p_under(x, y, C("pavement", tone))


def draw_silk_palace_lantern(cv: Canvas, cx: int, top_y: int) -> None:
    """Hanging vermilion silk wuxia lantern with gilded caps and crimson tassel."""
    cv.vline(cx, top_y, top_y + 1, C("darkwood", 1))
    cv.hline(cx - 1, cx + 1, top_y + 2, C("orange", 3))
    for dy in range(3, 8):
        half = 3 if dy in (4, 5, 6) else 2
        for dx in range(-half, half + 1):
            dist = abs(dx)
            if dist == half:
                cv.p(cx + dx, top_y + dy, C("red", 1))
            elif dist == 0 and dy in (4, 5):
                cv.p(cx + dx, top_y + dy, C("orange", 5))
            elif dist <= 1 and dy in (4, 5, 6):
                cv.p(cx + dx, top_y + dy, C("orange", 4))
            else:
                cv.p(cx + dx, top_y + dy, C("red", 3 if dx < 0 else 2))
    cv.hline(cx - 1, cx + 1, top_y + 8, C("orange", 3))
    cv.vline(cx, top_y + 9, top_y + 11, C("red", 3))
    cv.p(cx, top_y + 11, C("orange", 4))


# ==============================================================================
# 1. GRAND ORTHODOX SECT PATRIARCH HALL (8x7 tiles = 128x112px)
#    signSlot: {"dx": 2, "dy": 4, "w": 4, "h": 1} -> x=32..95, y=64..79
# ==============================================================================
def build_orthodox_master_hall() -> Canvas:
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. Ground Shadow & Carved White Marble Terrace (`백옥 월대`, y=89..110)
    # ------------------------------------------------------------------
    draw_jiangnan_shadow(cv, 4, 104, 123, 110)

    for y in range(96, 108):
        inset = 1 if y >= 106 else 0
        x0, x1 = 6 + inset, 121 - inset
        course = (y - 96) // 4
        ry = (y - 96) % 4
        stagger = 7 if course % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 107:
                cv.p(x, y, C("stone", 0))
            elif y == 96:
                cv.p(x, y, C("white", 6 if x < 88 else 5))
            elif y == 106:
                cv.p(x, y, C("coolwhite", 1))
            elif ry == 0 or (x + stagger) % 14 == 0:
                cv.p(x, y, C("coolwhite", 2 if x < 90 else 1))
            else:
                sun = 1 if (x < 84 and ry == 1) else 0
                shade = -1 if x > 98 else 0
                tone = max(3, min(6, 4 + sun + shade + (_hnoise(x // 5, course, 7) % 2)))
                cv.p(x, y, C("white", tone))

    # Carved marble drain spouts (`이수`) & lotus-post marble balustrades (`백옥 난간`)
    for sx in (18, 34, 93, 109):
        cv.rect(sx - 1, 101, sx + 1, 103, C("coolwhite", 1))
        cv.p(sx, 101, C("white", 6 if sx < 64 else 5))
        cv.p(sx, 102, C("coolwhite", 3))

    for bx0, bx1 in ((8, 44), (83, 119)):
        cv.hline(bx0, bx1, 91, C("coolwhite", 1))
        cv.hline(bx0, bx1, 92, C("white", 6 if bx0 < 50 else 5))
        cv.hline(bx0, bx1, 95, C("coolwhite", 2))
        for x in range(bx0 + 1, bx1):
            panel_pos = (x - bx0) % 9
            if panel_pos in (3, 4, 5):
                cv.p(x, 93, C("teal", 4) if panel_pos == 4 else C("coolwhite", 3))
                cv.p(x, 94, C("white", 5))
            elif panel_pos in (2, 6):
                cv.vline(x, 93, 94, C("stone", 2))
        for px in range(bx0, bx1 + 1, 9):
            cv.rect(px - 1, 90, px + 1, 96, C("coolwhite", 1))
            cv.vline(px, 90, 95, C("white", 6 if px < 88 else 5))
            cv.p(px, 89, C("white", 6))

    # Central 4-step white marble grand stair + carved dragon-cloud spirit ramp (`답도`)
    for step_i, sy in enumerate((96, 99, 102, 105)):
        sx0, sx1 = 46 - step_i, 81 + step_i
        cv.rect(sx0, sy, sx1, sy + 3, C("stone", 1))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("white", 6))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("white", 4))
        cv.hline(sx0 + 1, sx1 - 1, sy + 2, C("coolwhite", 2))

    cv.rect(58, 97, 69, 107, C("coolwhite", 1))
    cv.rect(59, 98, 68, 106, C("coolwhite", 3))
    cv.vline(59, 98, 106, C("white", 5))
    for cx_cloud, cy_cloud in ((62, 99), (65, 101), (61, 103), (65, 105)):
        cv.p(cx_cloud, cy_cloud, C("white", 6))
        cv.p(cx_cloud + 1, cy_cloud, C("white", 5))
        cv.p(cx_cloud, cy_cloud + 1, C("teal", 4))
    cv.line(62, 100, 65, 104, C("white", 6))

    for i in range(11):
        ly = 95 + i
        lx, rx = 47 - (i // 3), 80 + (i // 3)
        cv.rect(lx - 1, ly, lx + 1, ly + 1, C("coolwhite", 1))
        cv.p(lx, ly, C("white", 6))
        cv.rect(rx - 1, ly, rx + 1, ly + 1, C("coolwhite", 1))
        cv.p(rx, ly, C("white", 5))
    for nx in (44, 83):
        cv.rect(nx - 1, 104, nx + 1, 108, C("coolwhite", 1))
        cv.vline(nx, 103, 107, C("white", 6))
        cv.p(nx, 102, C("orange", 4))

    # Pair of gilded bronze tripod sect censers (`청동 삼족향로`) on marble terrace flanks
    for cx in (22, 105):
        for lx in (cx - 2, cx, cx + 2):
            cv.vline(lx, 93, 95, C("cha", 1 if lx != cx else 2))
        cv.hline(cx - 2, cx + 2, 92, C("orange", 3))
        cv.rect(cx - 3, 88, cx + 3, 91, C("cha", 2))
        cv.rect(cx - 2, 88, cx + 2, 90, C("orange", 4))
        cv.hline(cx - 2, cx + 1, 88, C("orange", 5))
        cv.p(cx - 4, 88, C("orange", 4))
        cv.p(cx + 4, 88, C("orange", 3))
        cv.p(cx, 86, C("white", 6))
        cv.p(cx + 1, 85, C("coolwhite", 4))

    # ------------------------------------------------------------------
    # B. Crisp Huizhou `백회벽` Facade, Vermilion `주칠` Colonnade & Portal (y=60..95)
    # ------------------------------------------------------------------
    for y in range(62, 96):
        for x in range(11, 117):
            if x in (11, 116):
                cv.p(x, y, C("stone", 0))
            elif y <= 65:
                cv.p(x, y, C("coolwhite", 1 if y <= 63 else 2))
            elif y >= 90:
                dado_mod = (x + (4 if y >= 93 else 0)) % 10
                cv.p(
                    x,
                    y,
                    C("stone", 1 if (y in (90, 93) or dado_mod == 0) else (4 if x < 86 else 3)),
                )
            else:
                dapple = _hnoise(x // 4, y // 4, 21) % 3
                tone = 5 + (1 if (dapple == 0 and x < 84) else 0) - (1 if x > 96 else 0)
                cv.p(x, y, C("white", max(3, min(6, tone))))

    # Octagonal celadon-jade & rosewood lattice windows (`팔각 화창`) in outer bays
    for wx in (21, 106):
        wy = 77
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                if abs(dx) + abs(dy) > 8:
                    continue
                if abs(dx) + abs(dy) >= 7 or abs(dx) == 6 or abs(dy) == 6:
                    cv.p(wx + dx, wy + dy, C("darkwood", 0 if dy > 2 else 1))
                elif abs(dx) + abs(dy) == 6:
                    cv.p(wx + dx, wy + dy, C("red", 2))
                elif dx == 0 or dy == 0 or abs(dx) == abs(dy):
                    cv.p(wx + dx, wy + dy, C("teal", 4 if dx + dy <= 0 else 3))
                else:
                    cv.p(wx + dx, wy + dy, C("glass", 2 if dy < 0 else 3))
        cv.rect(wx - 1, wy - 1, wx + 1, wy + 1, C("orange", 4))
        cv.p(wx, wy, C("orange", 5))

    # Grand Central Vermilion & Rosewood Palace Double Doors (x=49..78, y=79..95)
    cv.rect(48, 78, 79, 95, C("darkwood", 0))
    for side, (dx0, dx1) in enumerate(((50, 62), (65, 77))):
        for y in range(79, 95):
            for x in range(dx0, dx1 + 1):
                if x in (dx0, dx1) or y in (79, 94):
                    cv.p(x, y, C("red", 0))
                elif y <= 84:
                    if (x - dx0) % 3 == 0 or (y - 79) % 2 == 0:
                        cv.p(x, y, C("red", 2))
                    else:
                        cv.p(x, y, C("orange", 5 if y <= 81 else 4))
                else:
                    cv.p(x, y, C("red", 3 if (x - dx0 < 6 and side == 0) else 2))
        for sy in (86, 89, 92):
            for sx in range(dx0 + 2, dx1, 3):
                cv.p(sx, sy, C("orange", 5 if sy == 86 else 4))
    cv.vline(63, 79, 95, C("darkwood", 0))
    cv.vline(64, 79, 95, C("darkwood", 1))
    for kx in (60, 67):
        cv.rect(kx - 1, 87, kx + 1, 89, C("orange", 4))
        cv.p(kx, 87, C("orange", 5))
        cv.p(kx, 89, C("cha", 2))

    # 6 Cylindrical Vermilion `주칠` Columns (`홍주`) + Stepped `단청` Capital Brackets (`공포`)
    col_spans = ((11, 15), (28, 31), (44, 48), (79, 83), (96, 99), (112, 116))
    for px0, px1 in col_spans:
        for y in range(63, 94):
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    cv.p(x, y, C("red", 0))
                elif x == px0 + 1:
                    cv.p(x, y, C("red", 4 if y > 66 else 2))
                else:
                    cv.p(x, y, C("red", 3 if x == px0 + 2 else 2))
        cv.hline(px0 + 1, px1 - 1, 65, C("orange", 4))
        cv.rect(px0 - 1, 94, px1 + 1, 95, C("stone", 1))
        cv.hline(px0, px1, 93, C("white", 5))
        cv.hline(px0 - 1, px1 + 1, 94, C("coolwhite", 4))

    for rx0, rx1, lcx in ((32, 43, 37), (84, 95, 90)):
        cv.rect(rx0, 80, rx1, 94, C("darkwood", 1))
        for y in range(81, 94, 3):
            cv.hline(rx0 + 1, rx1 - 1, y, C("wood", 2))
        for x in range(rx0 + 2, rx1 - 1, 3):
            cv.vline(x, 81, 93, C("darkwood", 2))
        draw_silk_palace_lantern(cv, lcx, 79)

    cv.rect(9, 60, 118, 63, C("darkwood", 0))
    for x in range(10, 118):
        m = x % 6
        if m in (0, 1):
            cv.p(x, 61, C("red", 3))
            cv.p(x, 62, C("orange", 4))
        elif m in (2, 3):
            cv.p(x, 61, C("teal", 4))
            cv.p(x, 62, C("foliage", 4))
        else:
            cv.p(x, 61, C("navy", 2))
            cv.p(x, 62, C("teal", 2))
    for px0, px1 in col_spans:
        cx = (px0 + px1) // 2
        cv.hline(cx - 3, cx + 3, 60, C("red", 3))
        cv.hline(cx - 2, cx + 2, 61, C("teal", 5))
        cv.p(cx, 62, C("orange", 5))

    # ------------------------------------------------------------------
    # C. Mode-1 Carved Wuxia Plaque (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Pictogram: Gilded Twin-Swords & Blooming Cloud-Lotus (ZERO text!)
    # ------------------------------------------------------------------
    cv.rect(35, 65, 92, 78, C("darkwood", 0))
    cv.rect(36, 66, 91, 77, C("orange", 2))
    cv.hline(36, 91, 66, C("orange", 5))
    cv.vline(36, 66, 77, C("orange", 4))
    cv.hline(37, 90, 77, C("cha", 3))
    cv.rect(38, 68, 89, 75, C("navy", 0))
    cv.rect(39, 69, 88, 74, C("navy", 1))
    for cx, cy in ((37, 67), (90, 67), (37, 76), (90, 76), (63, 66), (64, 66)):
        cv.p(cx, cy, C("orange", 5))

    # Crossed Orthodox Twin Jian Swords (`쌍검`, crisp diagonal blades + gilded guards)
    cv.line(48, 74, 78, 69, C("steel", 5))
    cv.line(49, 73, 78, 68, C("white", 6))
    cv.line(79, 74, 49, 69, C("steel", 5))
    cv.line(78, 73, 49, 68, C("white", 6))
    for hx, hy, sx_dir in ((48, 74, -1), (79, 74, 1)):
        cv.rect(hx - 1, hy - 1, hx + 1, hy, C("orange", 4))
        cv.p(hx, hy - 1, C("orange", 5))
        cv.p(hx + sx_dir * 2, hy, C("orange", 5))
        cv.p(hx + sx_dir * 2, hy + 1, C("red", 4))

    # Central Blooming Golden & Celadon Cloud-Lotus (`운연화`, cx=63..64, y=69..74)
    cv.hline(60, 67, 74, C("teal", 4))
    cv.hline(58, 69, 73, C("teal", 3))
    for px, py, col in (
        (63, 69, C("orange", 5)),
        (64, 69, C("orange", 5)),
        (62, 70, C("orange", 5)),
        (63, 70, C("white", 6)),
        (64, 70, C("white", 6)),
        (65, 70, C("orange", 5)),
        (60, 71, C("orange", 4)),
        (61, 71, C("orange", 5)),
        (62, 71, C("orange", 4)),
        (65, 71, C("orange", 4)),
        (66, 71, C("orange", 5)),
        (67, 71, C("orange", 4)),
        (59, 72, C("orange", 3)),
        (61, 72, C("orange", 4)),
        (63, 72, C("orange", 5)),
        (64, 72, C("orange", 5)),
        (66, 72, C("orange", 4)),
        (68, 72, C("orange", 3)),
    ):
        cv.p(px, py, col)

    for base_x, mirror in ((41, 1), (86, -1)):
        cv.p(base_x, 71, C("orange", 4))
        cv.p(base_x + mirror, 70, C("orange", 5))
        cv.p(base_x + mirror * 2, 70, C("orange", 5))
        cv.p(base_x + mirror * 3, 71, C("orange", 4))
        cv.p(base_x + mirror * 2, 72, C("teal", 4))

    # ------------------------------------------------------------------
    # D. Sweeping Double-Eave Celadon-Indigo `청기와` Roof + Golden `치미` (y=1..60)
    # ------------------------------------------------------------------
    # 1) Lower Eave Skirt (`하층 겹처마 청기와`, y=39..59, solid pinhole-free upturned `비첨`)
    for y in range(39, 60):
        t = (y - 39) / 20.0
        flare = int(round(4 + t * 8 + (t ** 2) * 3))
        rx0, rx1 = 15 - flare, 112 + flare
        for x in range(rx0, rx1 + 1):
            wing = max(0, (rx0 + 6) - x, x - (rx1 - 6))
            lift = wing // 2
            flute = (x - 64) % 4
            if x in (rx0, rx1) or y == 39:
                col = C("kawara", 0)
            elif y == 59:
                col = C("tile", 5 if flute in (1, 2) else 1)
            elif y == 58:
                col = C("kawara", 6 if flute == 1 else 2)
            else:
                sun = 1 if x < 72 else 0
                if flute == 0:
                    col = C("tile", 0 if y % 4 == 0 else 1)
                elif flute == 1:
                    col = C("tile", 3 if y % 5 == 0 else min(6, 4 + sun + (1 if y < 46 else 0)))
                elif flute == 2:
                    col = C("rooftile", 3 + sun)
                else:
                    col = C("kawara", 2)
            cv.p(x, y - lift, col)
            if lift > 0 and y < 59:
                cv.p_under(x, y - lift + 1, col)

    for step in range(20):
        ly = 40 + step
        lx, rx = 15 - int(round(step * 0.65)), 112 + int(round(step * 0.65))
        cv.rect(lx - 1, ly - 1, lx + 1, ly, C("tile", 5 if step % 3 == 0 else 3))
        cv.rect(rx - 1, ly - 1, rx + 1, ly, C("tile", 4 if step % 3 == 0 else 2))
        if step in (12, 15, 18):
            cv.p(lx, ly - 2, C("orange", 4))
            cv.p(rx, ly - 2, C("orange", 4))

    # Central Front Pediment Gable (`정면 박공 합각`, x=43..84, y=38..59)
    cv.rect(62, 38, 65, 43, C("kawara", 0))
    cv.vline(63, 38, 43, C("tile", 5))
    cv.vline(64, 38, 43, C("tile", 4))
    cv.rect(63, 36, 64, 38, C("orange", 4))
    cv.p(63, 36, C("orange", 5))
    for gy in range(42, 60):
        half = int(round((gy - 42) * 1.15)) + 2
        gx0, gx1 = 64 - half, 63 + half
        for x in range(gx0, gx1 + 1):
            dist_edge = min(x - gx0, gx1 - x)
            if dist_edge == 0:
                cv.p(x, gy, C("kawara", 0))
            elif dist_edge <= 2:
                cv.p(x, gy, C("tile", 5 if dist_edge == 1 else 3))
            elif gy == 59:
                cv.p(x, gy, C("darkwood", 0))
            elif gy == 58:
                cv.p(x, gy, C("red", 3))
            else:
                d_center = abs(x - 63.5) + abs(gy - 53)
                if d_center <= 3.2:
                    cv.p(x, gy, C("orange", 5 if d_center <= 1.6 else 4))
                elif d_center <= 5.2:
                    cv.p(x, gy, C("teal", 4))
                else:
                    cv.p(x, gy, C("wood", 3 if gy % 2 == 0 else 2))

    # 2) Upper Clerestory Wall, Vermilion Pillars & Dancheong Brackets (x=17..110, y=31..39)
    cv.rect(17, 31, 110, 39, C("darkwood", 0))
    for y in range(32, 39):
        for x in range(18, 110):
            if y <= 33:
                cv.p(x, y, C("teal", 4 if (x % 4 < 2) else 2))
            elif (x - 18) % 10 in (0, 1):
                cv.p(x, y, C("red", 3 if (x - 18) % 10 == 0 else 2))
            elif y in (35, 37) and (x % 3 != 0):
                cv.p(x, y, C("orange", 4 if y == 35 else 3))
            else:
                cv.p(x, y, C("darkwood", 2))

    # 3) Upper Main Hip-and-Gable `청기와` Roof (`상층 팔작 대지붕`, y=7..31, pinhole-free)
    for y in range(7, 32):
        t = (y - 7) / 24.0
        flare = int(round(t * 9 + (t ** 2) * 3))
        rx0, rx1 = 22 - flare, 105 + flare
        for x in range(rx0, rx1 + 1):
            wing = max(0, (rx0 + 6) - x, x - (rx1 - 6))
            lift = wing // 2
            flute = (x - 64) % 4
            if x in (rx0, rx1):
                col = C("kawara", 0)
            elif y == 31:
                col = C("tile", 5 if flute in (1, 2) else 1)
            elif y == 30:
                col = C("kawara", 6 if flute == 1 else 2)
            elif y <= 9:
                col = C("kawara", 0 if y == 7 else (6 if y == 8 and x % 3 != 0 else 3))
            else:
                sun = 1 if (x < 74 and y < 22) else 0
                if flute == 0:
                    col = C("tile", 0 if y % 4 == 0 else 1)
                elif flute == 1:
                    col = C("tile", 3 if y % 5 == 0 else min(6, 4 + sun + (1 if y <= 14 else 0)))
                elif flute == 2:
                    col = C("rooftile", 3 + sun)
                else:
                    col = C("kawara", 2 if x < 86 else 1)
            cv.p(x, y - lift, col)
            if lift > 0 and y < 31:
                cv.p_under(x, y - lift + 1, col)

    for step in range(22):
        ly = 9 + step
        lx, rx = 22 - int(round(step * 0.52)), 105 + int(round(step * 0.52))
        cv.rect(lx - 1, ly, lx + 1, ly + 1, C("tile", 5 if step % 3 == 0 else 3))
        cv.rect(rx - 1, ly, rx + 1, ly + 1, C("tile", 4 if step % 3 == 0 else 2))
        if step in (14, 18, 21):
            cv.p(lx, ly - 1, C("orange", 4))
            cv.p(rx, ly - 1, C("orange", 4))

    # Left (`x=17..23`) & Right (`x=104..110`) Golden `치미` Dragon-Carp Finials + Central Pearl
    for base_x, tail_dir in ((21, -1), (106, 1)):
        cv.rect(base_x - 2, 5, base_x + 2, 9, C("cha", 2))
        cv.rect(base_x - 1, 5, base_x + 1, 8, C("orange", 4))
        cv.p(base_x, 4, C("orange", 5))
        cv.p(base_x + tail_dir, 3, C("orange", 5))
        cv.p(base_x + tail_dir * 2, 2, C("orange", 5))
        cv.p(base_x + tail_dir * 3, 1, C("cha", 7))
        cv.p(base_x + tail_dir * 2, 1, C("orange", 5))
        cv.p(base_x + tail_dir * 2, 3, C("orange", 4))
        cv.p(base_x - tail_dir, 6, C("white", 6))

    cv.rect(61, 6, 66, 7, C("teal", 3))
    cv.rect(62, 5, 65, 6, C("orange", 3))
    cv.rect(63, 3, 64, 5, C("orange", 5))
    cv.p(63, 2, C("white", 6))
    cv.p(64, 2, C("orange", 4))

    return cv


# ==============================================================================
# 2. JIANGHU MASTER SWORDSMITH PAVILION (7x6 tiles = 112x96px)
#    signSlot: {"dx": 2, "dy": 3, "w": 3, "h": 1} -> x=32..79, y=48..63
# ==============================================================================
def build_divine_sword_forge() -> Canvas:
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. Ground Shadow & Heavy Granite Forge Plinth + Steps (y=83..94)
    # ------------------------------------------------------------------
    draw_jiangnan_shadow(cv, 3, 88, 109, 94)

    for y in range(83, 92):
        x0, x1 = 5, 107
        course = (y - 83) // 4
        ry = (y - 83) % 4
        stagger = 6 if course % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 91:
                cv.p(x, y, C("stone", 0))
                continue
            bx = (x + stagger) % 12
            if ry == 0 or bx == 0:
                cv.p(x, y, C("stone", 1))
            else:
                warm = 1 if (84 <= x <= 104 and y <= 88) else 0
                if warm and ry == 1:
                    cv.p(x, y, C("brick", 4))
                else:
                    tone = 4 if (x < 72 and ry == 1) else (3 if x < 84 else 2)
                    cv.p(x, y, C("stone", tone))

    # Stepped granite forge threshold aligned with `door` (dx=2..3 -> x=32..63, dy=5 -> y=80..95)
    for step_i, sy in enumerate((85, 88, 91)):
        sx0 = 35 - step_i
        sx1 = 60 + step_i
        cv.rect(sx0, sy, sx1, sy + 2, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("stone", 5 - step_i))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("stone", 3))
        for jx in range(sx0 + 7, sx1 - 4, 8):
            cv.vline(jx, sy, sy + 1, C("stone", 1))

    # ------------------------------------------------------------------
    # B. Pavilion Walls, Open Anvil Hearth Bay, Trough & Weapon Rack (y=48..84)
    # ------------------------------------------------------------------
    for y in range(48, 84):
        for x in range(7, 85):
            if x in (7, 84):
                cv.p(x, y, C("darkwood", 0))
            elif y <= 50:
                cv.p(x, y, C("darkwood", 1))
            elif y >= 76:
                cv.p(x, y, C("stone", 2 if (x + y) % 7 == 0 else 3))
            else:
                n = _hnoise(x // 4, y // 4, 33) % 3
                cv.p(x, y, C("white", 5 if (n == 0 and x < 68) else 4))

    for px0, px1 in ((7, 10), (31, 34), (61, 64), (81, 84)):
        for y in range(48, 84):
            cv.p(px0, y, C("darkwood", 0))
            cv.p(px0 + 1, y, C("red", 3 if y > 51 else 1))
            cv.p(px0 + 2, y, C("red", 2))
            cv.p(px1, y, C("darkwood", 0))
        for by in (56, 70):
            cv.hline(px0, px1, by, C("steel", 2))
        cv.rect(px0 - 1, 82, px1 + 1, 84, C("stone", 1))
        cv.hline(px0, px1, 82, C("stone", 5))

    # Left wing circular iron-barred forge window (`x=14..26, y=52..64`) + grindstone below
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 > 29:
                continue
            wx, wy = 20 + dx, 58 + dy
            if d2 >= 19:
                cv.p(wx, wy, C("darkwood", 1))
            elif dx in (-2, 0, 2) or dy == 0:
                cv.p(wx, wy, C("steel", 3))
            else:
                cv.p(wx, wy, C("orange", 4 if dy > 0 else 2))

    # Rotary Whetstone / Sword Grinding Wheel (`연마 숫돌`, x=22..30, y=66..74) behind trough
    cv.disc(26, 69, 3.2, C("stone", 1))
    cv.disc(26, 69, 2.3, C("stone", 5))
    cv.p(26, 69, C("darkwood", 1))
    cv.rect(23, 71, 29, 73, C("wood", 3))

    # Open Central Swordsmith Forge Bay (`x=35..60, y=63..84`)
    cv.rect(35, 63, 60, 84, C("darkwood", 0))
    cv.rect(36, 64, 59, 83, C("darkwood", 1))
    for hx, hlen in ((38, 4), (40, 5), (56, 5), (58, 4)):
        cv.vline(hx, 65, 65 + hlen, C("steel", 4))
        cv.p(hx, 65 + hlen, C("steel", 6))

    # Back brick forge fire-hood inside bay (`x=42..54, y=66..78`)
    cv.rect(42, 66, 54, 78, C("brick", 1))
    for by in range(67, 78, 2):
        cv.hline(43, 53, by, C("brick", 3))
    cv.rect(45, 71, 51, 77, C("red", 2))
    cv.rect(46, 72, 50, 77, C("orange", 4))
    cv.rect(47, 74, 49, 76, C("orange", 5))
    cv.p(48, 75, C("white", 6))

    # Foreground Master Anvil on oak stump + heavy forging hammer (`x=40..52, y=77..83`)
    cv.rect(44, 80, 48, 83, C("wood", 3))
    cv.vline(45, 80, 83, C("wood", 4))
    cv.rect(41, 78, 51, 79, C("steel", 4))
    cv.hline(40, 52, 77, C("steel", 6))
    cv.rect(43, 79, 49, 80, C("steel", 2))
    cv.hline(44, 48, 76, C("orange", 5))
    cv.p(49, 76, C("steel", 5))
    cv.line(50, 75, 52, 73, C("cha", 5))

    # Outdoor Sword-Cooling Stone Trough (`담금질 석조 수조`, x=6..30, y=74..90)
    cv.rect(6, 74, 30, 90, C("stone", 0))
    cv.rect(7, 75, 29, 89, C("stone", 3))
    cv.hline(7, 29, 75, C("stone", 5))
    cv.hline(8, 28, 83, C("stone", 4))
    for jx in (14, 22):
        cv.vline(jx, 84, 89, C("stone", 1))
    for wy in range(76, 83):
        for wx in range(9, 28):
            cv.p(wx, wy, C("glass", 5 if (wx + wy) % 5 == 0 else (4 if wy <= 78 else 3)))
    cv.line(12, 80, 25, 74, C("steel", 5))
    cv.line(13, 80, 19, 77, C("orange", 5))
    cv.p(15, 78, C("red", 4))
    cv.rect(25, 73, 27, 75, C("orange", 4))
    for sx, sy, c_idx in (
        (15, 73, 6),
        (16, 71, 5),
        (14, 69, 6),
        (17, 68, 4),
        (15, 66, 5),
        (18, 72, 5),
    ):
        cv.p(sx, sy, C("white", c_idx))

    # Outdoor Upright Wuxia Weapon Rack (`명검·신병 거치대`, x=65..82, y=66..90)
    cv.rect(66, 86, 81, 89, C("darkwood", 0))
    cv.hline(67, 80, 87, C("wood", 4))
    cv.vline(67, 71, 88, C("darkwood", 1))
    cv.vline(80, 71, 88, C("darkwood", 1))
    cv.hline(66, 81, 75, C("wood", 3))
    cv.hline(66, 81, 82, C("wood", 2))
    for bx, tip_y, guard_c in (
        (70, 67, C("orange", 4)),
        (73, 65, C("teal", 4)),
        (76, 66, C("orange", 5)),
        (79, 64, C("red", 4)),
    ):
        cv.vline(bx, tip_y, 85, C("steel", 5))
        cv.vline(bx, tip_y, tip_y + 4, C("white", 6))
        cv.hline(bx - 1, bx + 1, 79, guard_c)
        cv.vline(bx, 80, 85, C("darkwood", 2))
    cv.p(69, 68, C("steel", 4))
    cv.p(69, 69, C("steel", 4))
    cv.p(80, 65, C("steel", 6))
    cv.p(80, 66, C("red", 3))

    # ------------------------------------------------------------------
    # C. Towering Stone Blast Furnace & Glowing Crimson Chimney (x=83..108, y=1..90)
    # ------------------------------------------------------------------
    for y in range(4, 90):
        taper = max(0, (56 - y) // 9)
        fx0 = 83 + taper
        fx1 = 107 - taper
        course = y // 4
        ry = y % 4
        stagger = 5 if course % 2 == 1 else 0
        for x in range(fx0, fx1 + 1):
            if x in (fx0, fx1) or y == 4:
                cv.p(x, y, C("stone", 0))
                continue
            bx = (x + stagger) % 9
            if ry == 0 or bx == 0:
                cv.p(x, y, C("brick", 1) if y >= 58 else C("stone", 1))
            elif y >= 60:
                dist_mouth = abs(x - 95) + abs(y - 75)
                if dist_mouth < 12:
                    cv.p(x, y, C("brick", 5 if dist_mouth < 8 else 3))
                else:
                    cv.p(x, y, C("stone", 3 if x < 97 else 2))
            else:
                cv.p(x, y, C("stone", 4 if (x < 95 and ry == 1) else (3 if x < 99 else 2)))

    for by in (16, 30, 44, 58):
        taper = max(0, (56 - by) // 9)
        bx0, bx1 = 83 + taper, 107 - taper
        cv.hline(bx0, bx1, by, C("steel", 0))
        cv.hline(bx0 + 1, bx1 - 1, by + 1, C("steel", 3))
        for rx in range(bx0 + 2, bx1 - 1, 4):
            cv.p(rx, by + 1, C("steel", 5))
    cv.rect(80, 62, 85, 65, C("steel", 1))
    cv.hline(80, 85, 63, C("steel", 4))

    cv.rect(102, 83, 108, 89, C("darkwood", 0))
    cv.rect(103, 84, 107, 88, C("kuro", 2))
    cv.p(104, 83, C("red", 3))
    cv.p(106, 83, C("orange", 4))

    # Crimson-glowing chimney crown & ember sparks (`x=87..103, y=1..10`)
    cv.rect(87, 5, 103, 9, C("kuro", 0))
    cv.hline(88, 102, 6, C("brick", 4))
    cv.hline(90, 100, 5, C("orange", 4))
    cv.hline(92, 98, 4, C("orange", 5))
    cv.hline(94, 96, 4, C("white", 6))
    for sx, sy, col in (
        (93, 2, C("orange", 5)),
        (97, 1, C("aka", 5)),
        (91, 1, C("kuro", 3)),
        (95, 1, C("kuro", 4)),
        (99, 2, C("orange", 4)),
        (94, 3, C("red", 4)),
    ):
        cv.p(sx, sy, col)

    # Roaring Crimson Blast-Furnace Hearth Arch (`x=88..102, y=66..86`)
    cv.rect(88, 68, 102, 86, C("brick", 0))
    cv.rect(89, 66, 101, 69, C("brick", 2))
    for y in range(69, 86):
        for x in range(89, 102):
            d = abs(x - 95) + max(0, 74 - y)
            if x in (89, 101) or y == 69:
                cv.p(x, y, C("red", 1))
            elif d <= 2 and y >= 75:
                cv.p(x, y, C("white", 6))
            elif d <= 4:
                cv.p(x, y, C("orange", 5))
            elif d <= 6:
                cv.p(x, y, C("orange", 4))
            else:
                cv.p(x, y, C("red", 3))
    for gx in range(91, 100, 2):
        cv.vline(gx, 79, 85, C("steel", 0))

    # ------------------------------------------------------------------
    # D. Mode-1 Carved Wuxia Plaque (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Pictogram: Flaming Jian-Sword & Forged Anvil (ZERO text!)
    # ------------------------------------------------------------------
    cv.rect(33, 49, 78, 62, C("steel", 0))
    cv.rect(34, 50, 77, 61, C("orange", 2))
    cv.hline(34, 77, 50, C("orange", 5))
    cv.vline(34, 50, 61, C("orange", 4))
    cv.rect(36, 51, 75, 60, C("darkwood", 0))
    for rx, ry in ((35, 51), (76, 51), (35, 60), (76, 60)):
        cv.p(rx, ry, C("steel", 5))

    # Left Forged Steel Horned Anvil (`철모루`, x=38..52, y=54..59)
    cv.hline(39, 52, 54, C("white", 6))
    cv.hline(38, 51, 55, C("steel", 5))
    cv.rect(42, 56, 48, 57, C("steel", 3))
    cv.hline(40, 50, 58, C("steel", 4))

    # Right Flaming Divine Jian-Sword (`화염신검`, connected flame tongues + gleaming blade)
    cv.hline(60, 71, 53, C("red", 3))
    cv.hline(61, 69, 54, C("orange", 4))
    cv.hline(61, 68, 57, C("red", 3))
    for fx, fy, fc in (
        (61, 52, C("orange", 5)),
        (64, 52, C("red", 4)),
        (65, 53, C("orange", 5)),
        (68, 52, C("orange", 5)),
        (70, 54, C("orange", 4)),
        (63, 58, C("orange", 4)),
        (67, 58, C("red", 4)),
    ):
        cv.p(fx, fy, fc)
    cv.hline(55, 57, 55, C("orange", 4))
    cv.vline(58, 53, 57, C("orange", 5))
    cv.hline(59, 72, 55, C("white", 6))
    cv.hline(59, 71, 56, C("steel", 5))
    cv.p(73, 55, C("white", 6))

    # ------------------------------------------------------------------
    # E. Dark `Kawara` 3/4 Tiled Forge Roof + Smoke-Vent Monitor Gable (y=4..48)
    # ------------------------------------------------------------------
    for y in range(9, 48):
        t = (y - 9) / 38.0
        flare_l = int(round(t * 10 + (t ** 2) * 3))
        rx0 = 15 - flare_l
        rx1 = min(87, 79 + int(round(t * 8)))
        for x in range(rx0, rx1 + 1):
            wing = max(0, (rx0 + 5) - x)
            lift = wing // 2
            flute = (x - 46) % 4
            if x == rx0 or y == 9:
                col = C("kawara", 0)
            elif y == 47:
                col = C("kawara", 6 if flute in (1, 2) else 1)
            elif y == 46:
                col = C("ibushi", 5 if flute == 1 else 2)
            elif y <= 11:
                col = C("kawara", 6 if (y == 10 and x % 3 != 0) else 2)
            else:
                soot = -1 if x > 70 else 0
                if flute == 0:
                    col = C("kawara", 0 if y % 4 == 0 else 1)
                elif flute == 1:
                    col = C("kawara", 3 if y % 5 == 0 else max(2, min(6, 5 + soot - (1 if y > 32 else 0))))
                elif flute == 2:
                    col = C("ibushi", max(2, 4 + soot))
                else:
                    col = C("kawara", 2)
            cv.p(x, y - lift, col)
            if lift > 0 and y < 47:
                cv.p_under(x, y - lift + 1, col)

    # Forged iron sword-blade ridge finial on left roof peak (`x=14..18, y=4..10`)
    cv.rect(14, 7, 17, 10, C("steel", 1))
    cv.vline(15, 4, 9, C("steel", 5))
    cv.p(15, 4, C("white", 6))
    cv.hline(14, 16, 6, C("orange", 4))

    # Raised North-Receding Forge Clerestory Smoke-Vent Gable (`환기 박공창`, x=36..61, y=20..38)
    cv.rect(48, 18, 49, 23, C("kawara", 5))
    for gy in range(21, 38):
        half = int(round((gy - 21) * 0.72)) + 2
        gx0, gx1 = 48 - half, 49 + half
        for x in range(gx0, gx1 + 1):
            d = min(x - gx0, gx1 - x)
            if d == 0:
                cv.p(x, gy, C("kawara", 0))
            elif d <= 2:
                cv.p(x, gy, C("kawara", 5 if d == 1 else 3))
            elif gy >= 35:
                cv.p(x, gy, C("darkwood", 1))
            elif gy % 2 == 0:
                cv.p(x, gy, C("darkwood", 2))
            else:
                cv.p(x, gy, C("orange", 4 if abs(x - 48.5) < 4 else 3))

    return cv


# ==============================================================================
# 3. FORTIFIED HUIZHOU JIANGHU MONEY HOUSE / BANK (6x6 tiles = 96x96px)
#    signSlot: {"dx": 1, "dy": 3, "w": 4, "h": 1} -> x=16..79, y=48..63
# ==============================================================================
def build_jianghu_money_house() -> Canvas:
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Ground Shadow, Fortified Granite Vault Plinth & Steps (y=82..94)
    # ------------------------------------------------------------------
    draw_jiangnan_shadow(cv, 3, 88, 92, 94)

    for y in range(82, 92):
        x0, x1 = 5, 90
        course = (y - 82) // 4
        ry = (y - 82) % 4
        stagger = 5 if course % 2 == 1 else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 91:
                cv.p(x, y, C("stone", 0))
                continue
            bx = (x + stagger) % 11
            if ry == 0 or bx == 0:
                cv.p(x, y, C("stone", 1))
            else:
                cv.p(x, y, C("stone", 5 if (x < 64 and ry == 1) else (4 if x < 72 else 3)))

    # Iron cellar-vault grating & bronze corner bosses embedded into granite plinth flanks
    for gx0 in (13, 76):
        cv.rect(gx0, 86, gx0 + 5, 89, C("steel", 0))
        for gx in range(gx0 + 1, gx0 + 5, 2):
            cv.vline(gx, 87, 88, C("steel", 4))
    for bx in (8, 87):
        cv.rect(bx - 1, 84, bx + 1, 86, C("cha", 3))
        cv.p(bx, 84, C("orange", 4))

    # Central 3-step granite bank stair aligned with `door` (dx=2..3 -> x=32..63, dy=5 -> y=80..95)
    for step_i, sy in enumerate((85, 88, 91)):
        sx0 = 34 - step_i
        sx1 = 61 + step_i
        cv.rect(sx0, sy, sx1, sy + 2, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("white", 5 - step_i))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("stone", 3))
        for jx in range(sx0 + 7, sx1 - 4, 7):
            cv.vline(jx, sy, sy + 1, C("stone", 1))

    # ------------------------------------------------------------------
    # B. Crisp Huizhou `백회벽` Walls, Iron-Lattice Vault Windows & Doors (y=47..84)
    # ------------------------------------------------------------------
    for y in range(47, 83):
        for x in range(6, 90):
            if x in (6, 89):
                cv.p(x, y, C("stone", 0))
                continue
            if x <= 10 or x >= 85:
                q_mod = (y - 47) % 6
                cv.p(x, y, C("stone", 1 if q_mod == 0 else (4 if x <= 10 else 3)))
                continue
            if y <= 49:
                cv.p(x, y, C("coolwhite", 2))
            elif y == 62:
                cv.p(x, y, C("coolwhite", 3 if x < 64 else 2))
            else:
                n = _hnoise(x // 4, y // 4, 51) % 3
                tone = 6 if (n == 0 and x < 62) else (5 if x < 74 else 4)
                cv.p(x, y, C("white", tone))

    # Carved rosewood & gilded bracket corbels + Huizhou brick-carved frieze (`전조`)
    for bx in (14, 20, 65, 75, 81):
        cv.rect(bx - 1, 47, bx + 1, 49, C("darkwood", 1))
        cv.p(bx, 48, C("orange", 4))
    for fx0, fx1 in ((12, 18), (77, 83)):
        cv.rect(fx0, 52, fx1, 58, C("coolwhite", 2))
        cv.rect(fx0 + 1, 53, fx1 - 1, 57, C("white", 5))
        cv.p((fx0 + fx1) // 2, 55, C("stone", 3))
        cv.hline((fx0 + fx1) // 2 - 1, (fx0 + fx1) // 2 + 1, 55, C("coolwhite", 3))

    # Hanging Gilded Linked-Coin Exchange Pennant on right wall (`동전 꿰미 표식`, x=88..94, y=50..71)
    cv.hline(86, 94, 50, C("steel", 1))
    cv.p(94, 49, C("orange", 4))
    for cy_coin in (54, 60, 66):
        cv.disc(91, cy_coin, 2.2, C("orange", 4))
        cv.p(90, cy_coin - 1, C("orange", 5))
        cv.p(91, cy_coin, C("darkwood", 0))
        cv.vline(91, cy_coin - 3, cy_coin - 2, C("red", 3))
    cv.vline(91, 69, 71, C("red", 3))

    # Left (`x=12..25`) & Right (`x=70..83`) Heavy Iron-Lattice Vault Windows (`철격자 금고창`)
    for wx0, wx1 in ((12, 25), (70, 83)):
        cv.rect(wx0, 63, wx1, 77, C("stone", 1))
        cv.hline(wx0, wx1, 63, C("stone", 5))
        cv.hline(wx0, wx1, 77, C("stone", 4))
        cv.rect(wx0 + 1, 65, wx1 - 1, 75, C("ink", 0))
        # Stacked silver/gold sycee ingots glinting deep inside vault
        cv.rect(wx0 + 2, 72, wx0 + 5, 74, C("orange", 4))
        cv.hline(wx0 + 3, wx0 + 4, 72, C("orange", 5))
        cv.rect(wx1 - 5, 72, wx1 - 2, 74, C("steel", 5))
        cv.hline(wx1 - 4, wx1 - 3, 72, C("white", 6))
        for bx in range(wx0 + 3, wx1 - 1, 3):
            cv.vline(bx, 65, 75, C("steel", 4 if bx % 2 == 0 else 3))
            cv.p(bx, 66, C("steel", 5))
        for by in (68, 72):
            cv.hline(wx0 + 1, wx1 - 1, by, C("steel", 2))
            for bx in range(wx0 + 3, wx1 - 1, 3):
                cv.p(bx, by, C("steel", 5))

    # Central Fortified Iron-Bound Vault Double Portal (`x=34..61, y=64..85`)
    cv.rect(32, 63, 63, 85, C("stone", 1))
    cv.hline(32, 63, 63, C("stone", 5))
    cv.vline(33, 64, 84, C("stone", 4))
    cv.vline(62, 64, 84, C("stone", 3))
    cv.rect(34, 64, 61, 85, C("darkwood", 0))
    for dx0, dx1 in ((35, 46), (49, 60)):
        for y in range(65, 85):
            for x in range(dx0, dx1 + 1):
                if x in (dx0, dx1) or y in (65, 84):
                    cv.p(x, y, C("darkwood", 0))
                elif y in (69, 75, 81):
                    cv.p(x, y, C("steel", 3 if (x - dx0) % 3 != 0 else 5))
                else:
                    cv.p(x, y, C("red", 2 if x < 48 else 1))
        kx = (dx0 + dx1) // 2
        cv.rect(kx - 1, 71, kx + 1, 73, C("orange", 4))
        cv.p(kx, 71, C("orange", 5))

    # Central iron lock-bar & heavy brass vault padlock (`황동 자물쇠`)
    cv.vline(47, 65, 85, C("steel", 1))
    cv.vline(48, 65, 85, C("steel", 3))
    cv.rect(46, 73, 49, 77, C("orange", 4))
    cv.hline(46, 49, 73, C("orange", 5))
    cv.p(47, 75, C("darkwood", 0))

    # Twin Sculpted Bronze Guardian Lions (`청동 수호 사자상`, cx=27 and cx=68, y=72..91)
    for lx, facing in ((27, 1), (68, -1)):
        # Carved lotus-waisted granite pedestal (`수미좌 석대`, y=84..91)
        cv.rect(lx - 4, 84, lx + 4, 91, C("stone", 0))
        cv.hline(lx - 4, lx + 4, 84, C("white", 5))
        cv.rect(lx - 3, 85, lx + 3, 90, C("stone", 4))
        cv.hline(lx - 4, lx + 4, 87, C("stone", 2))
        cv.hline(lx - 3, lx + 3, 88, C("stone", 5))
        # Sculpted seated lion haunches, chest & muscular forelegs (`y=77..83`)
        cv.rect(lx - 3, 78, lx + 3, 83, C("cha", 2))
        cv.rect(lx - 2, 78, lx + 2, 83, C("cha", 5))
        cv.vline(lx - 2, 79, 83, C("orange", 4))
        # Rounded curly-maned lion head, ears, snout & bell collar (`y=72..78`)
        cv.disc(lx, 75, 3.2, C("cha", 2))
        cv.disc(lx, 75, 2.3, C("orange", 4))
        cv.p(lx - 3, 73, C("cha", 5))
        cv.p(lx + 3, 73, C("cha", 4))
        cv.p(lx - 1, 73, C("orange", 5))
        cv.p(lx, 73, C("cha", 7))
        cv.p(lx - 1, 75, C("white", 6))
        cv.p(lx + 1, 75, C("white", 6))
        cv.hline(lx - 1, lx + 1, 76, C("cha", 6))
        cv.hline(lx - 2, lx + 2, 78, C("red", 3))
        cv.p(lx, 78, C("orange", 5))
        # Inner forepaw resting on gilded brocade ball (`수구`)
        cv.disc(lx + facing * 2.5, 82, 1.4, C("orange", 5))
        cv.p(lx + facing * 3, 83, C("cha", 3))

    # ------------------------------------------------------------------
    # C. Mode-1 Carved Wuxia Plaque (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63)
    #    Pictogram: Square-Hole Gold Coin & Silver Sycee-Ingot (`엽전·은원보`, ZERO text!)
    # ------------------------------------------------------------------
    cv.rect(20, 49, 75, 62, C("darkwood", 0))
    cv.rect(21, 50, 74, 61, C("orange", 2))
    cv.hline(21, 74, 50, C("orange", 5))
    cv.vline(21, 50, 61, C("orange", 4))
    cv.rect(23, 51, 72, 60, C("darkwood", 0))
    for cx, cy in ((22, 51), (73, 51), (22, 60), (73, 60)):
        cv.p(cx, cy, C("orange", 5))

    # Left & Right Golden Auspicious Cloud Scrolls (`상운`) framing the bank emblems
    for sx, sdir in ((25, 1), (70, -1)):
        cv.p(sx, 56, C("orange", 4))
        cv.p(sx + sdir, 55, C("orange", 5))
        cv.p(sx + sdir * 2, 55, C("orange", 5))
        cv.p(sx + sdir * 2, 56, C("cha", 6))
        cv.p(sx + sdir, 57, C("orange", 3))

    # 1) Left Pictogram: Gleaming Round Gold Coin with Crisp Square Hole (`방공동전`, cx=36, cy=55.5)
    for dy in range(-3, 5):
        for dx in range(-4, 5):
            cy_rel = dy - 0.5
            d2 = dx * dx + cy_rel * cy_rel
            if d2 > 15.5:
                continue
            px, py = 36 + dx, 55 + dy
            if -1 <= dx <= 1 and 0 <= dy <= 1:
                cv.p(px, py, C("darkwood", 0))
            elif d2 >= 9.5:
                cv.p(px, py, C("orange", 5 if (dx + dy <= 0) else 3))
            else:
                cv.p(px, py, C("cha", 7) if (dx <= 0 and dy <= 0) else C("orange", 4))

    # Central gilded prosperity diamond separator between coin & sycee
    cv.p(44, 55, C("orange", 5))
    cv.p(44, 56, C("orange", 4))
    cv.p(43, 55, C("cha", 6))
    cv.p(45, 55, C("cha", 6))

    # 2) Right Pictogram: Boat-Shaped Gleaming Silver Sycee Ingot (`백은 원보`, x=48..66, y=53..59)
    cv.hline(54, 59, 53, C("white", 6))
    cv.hline(53, 60, 54, C("steel", 5))
    for wx0, wx1, horn_x in ((48, 52, 48), (62, 66, 66)):
        cv.hline(wx0, wx1, 54, C("white", 6))
        cv.hline(wx0, wx1, 55, C("steel", 6))
        cv.p(horn_x, 53, C("white", 6))
    cv.hline(49, 65, 56, C("white", 6))
    cv.hline(50, 64, 57, C("steel", 5))
    cv.hline(51, 63, 58, C("steel", 4))
    cv.hline(53, 61, 59, C("steel", 3))

    # ------------------------------------------------------------------
    # D. Stepped Huizhou Horse-Head Fire-Gables (`마두장`) & 3/4 `청기와` Roof (y=3..47)
    # ------------------------------------------------------------------
    for y in range(8, 48):
        for x in range(13, 83):
            flute = (x - 48) % 4
            if y == 8:
                cv.p(x, y, C("kawara", 0))
            elif y in (9, 10):
                cv.p(x, y, C("kawara", 6 if (y == 9 and x % 3 != 0) else 2))
            elif y == 47:
                cv.p(x, y, C("tile", 5 if flute in (1, 2) else 1))
            elif y == 46:
                cv.p(x, y, C("kawara", 6 if flute == 1 else 2))
            else:
                sun = 1 if (x < 56 and y < 28) else 0
                if flute == 0:
                    cv.p(x, y, C("tile", 0 if y % 4 == 0 else 1))
                elif flute == 1:
                    cv.p(x, y, C("tile", 3 if y % 5 == 0 else min(6, 4 + sun + (1 if y < 18 else 0))))
                elif flute == 2:
                    cv.p(x, y, C("rooftile", 3 + sun))
                else:
                    cv.p(x, y, C("kawara", 2))

    # Central North-Receding Treasury Attic Gable (`정면 박공`, x=35..60, y=23..46)
    cv.rect(47, 20, 48, 25, C("tile", 5))
    cv.rect(46, 5, 49, 8, C("cha", 3))
    cv.rect(47, 4, 48, 7, C("orange", 5))
    cv.p(47, 3, C("white", 6))
    for gy in range(23, 46):
        half = int(round((gy - 23) * 0.52)) + 2
        gx0, gx1 = 48 - half, 47 + half
        for x in range(gx0, gx1 + 1):
            d = min(x - gx0, gx1 - x)
            if d == 0:
                cv.p(x, gy, C("kawara", 0))
            elif d <= 2:
                cv.p(x, gy, C("tile", 5 if d == 1 else 3))
            elif gy >= 44:
                cv.p(x, gy, C("darkwood", 1))
            else:
                if abs(x - 47.5) <= 3.0 and 32 <= gy <= 38:
                    is_hole = abs(x - 47.5) <= 0.8 and 34 <= gy <= 36
                    cv.p(x, gy, C("darkwood", 0) if is_hole else C("orange", 5))
                else:
                    cv.p(x, gy, C("white", 5))

    # Iconic 3-Tier Stepped Huizhou Horse-Head Fire-Gables (`마두장`, Left x=4..15 & Right x=80..91)
    tiers = (
        (4, 18, 7, 13, 82, 88),
        (16, 32, 5, 14, 81, 90),
        (29, 47, 4, 15, 80, 91),
    )
    for ty0, ty1, lx0, lx1, rx0, rx1 in tiers:
        for side_i, (sx0, sx1, curl_x) in enumerate(((lx0, lx1, lx0 - 1), (rx0, rx1, rx1 + 1))):
            for y in range(ty0 + 3, ty1 + 1):
                for x in range(sx0, sx1 + 1):
                    if x in (sx0, sx1):
                        cv.p(x, y, C("stone", 0))
                    elif y == ty0 + 3:
                        cv.p(x, y, C("coolwhite", 2))
                    elif y == ty1:
                        cv.p(x, y, C("coolwhite", 3))
                    else:
                        cv.p(x, y, C("white", 6 if (side_i == 0 and x < sx1 - 1) else 5))
            cv.rect(sx0 - 1, ty0, sx1 + 1, ty0 + 2, C("kawara", 0))
            cv.hline(sx0, sx1, ty0 + 1, C("kawara", 6 if side_i == 0 else 5))
            cv.hline(sx0, sx1, ty0 + 2, C("ibushi", 3))
            cv.p(curl_x, ty0 - 1, C("kawara", 6))
            cv.p(curl_x, ty0, C("kawara", 2))

    return cv


# ==============================================================================
# 4. RECLUSIVE BAMBOO-GROVE HERMITAGE (`죽림초당`, 5x5 tiles = 80x80px)
#    South bamboo-framed door aligned with dx=2, dy=4 (x=32..47, y=64..79)
# ==============================================================================
def build_bamboo_hermit_cottage() -> Canvas:
    cv = Canvas(80, 80)

    # ------------------------------------------------------------------
    # A. Ground Shadow, Mossy Mountain River-Stone Plinth & Stepping Stones (y=68..78)
    # ------------------------------------------------------------------
    draw_jiangnan_shadow(cv, 4, 72, 75, 78)

    for y in range(69, 76):
        x0, x1 = 9, 73
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 75:
                cv.p(x, y, C("stone", 0))
                continue
            cobble = ((x + (4 if y >= 72 else 0)) % 8 == 0) or (y == 72)
            if cobble:
                cv.p(x, y, C("stone", 1))
            elif _hnoise(x // 3, y // 2, 71) % 5 == 0:
                cv.p(x, y, C("moss", 3 if y > 71 else 4))
            else:
                cv.p(x, y, C("stone", 4 if (x < 52 and y <= 71) else 3))

    # Bamboo spring-water basin (`죽통 석수반`, x=4..10, y=66..74) at left bamboo corner
    cv.rect(5, 69, 10, 74, C("stone", 1))
    cv.rect(6, 70, 9, 73, C("stone", 4))
    cv.rect(6, 70, 9, 71, C("glass", 5))
    cv.line(4, 66, 7, 69, C("midori", 6))
    cv.p(7, 70, C("white", 6))

    # South garden stepping flagstones (`징검 디딤돌`, x=31..48, y=71..78 -> dx=2, dy=4)
    for sy, sx0, sx1 in ((71, 32, 47), (74, 31, 48), (77, 33, 46)):
        cv.rect(sx0, sy, sx1, sy + 1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("stone", 5))
        if sy < 77:
            cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("stone", 3))

    # ------------------------------------------------------------------
    # B. Flanking Emerald Bamboo Grove Culms (`청죽 수풀`, Left & Right Rear)
    # ------------------------------------------------------------------
    bamboo_stalks = (
        (3, 12, 68, 4),
        (6, 4, 68, 5),
        (9, 14, 68, 3),
        (73, 8, 70, 4),
        (76, 14, 69, 3),
    )
    for bx, top_y, bot_y, brightness in bamboo_stalks:
        for y in range(top_y, bot_y + 1):
            is_node = (y - top_y) % 6 == 0
            if is_node:
                cv.hline(bx - 1, bx + 1, y, C("foliage", 2))
                cv.p(bx, y, C("green", min(5, brightness + 1)))
            else:
                cv.p(bx - 1, y, C("foliage", 1))
                cv.p(bx, y, C("green", brightness))
                cv.p(bx + 1, y, C("foliage", 3))

    leaf_clusters = (
        (3, 12),
        (6, 4),
        (10, 11),
        (2, 20),
        (7, 25),
        (73, 8),
        (76, 14),
        (71, 17),
        (75, 24),
    )
    for cx, cy in leaf_clusters:
        for dx, dy, tone in (
            (0, 0, 4),
            (-1, 0, 5),
            (-2, 1, 4),
            (-3, 2, 3),
            (1, 0, 3),
            (2, 1, 4),
            (3, 2, 2),
            (0, -1, 5),
            (-1, -1, 4),
            (1, 2, 3),
            (-1, 2, 2),
        ):
            cv.p(cx + dx, cy + dy, C("green", tone) if tone >= 4 else C("foliage", tone + 1))

    # ------------------------------------------------------------------
    # C. Hermitage Walls, Celadon Window, South Bamboo Door & Tea Veranda (y=42..70)
    # ------------------------------------------------------------------
    for y in range(43, 70):
        for x in range(10, 51):
            if x in (10, 50):
                cv.p(x, y, C("midori", 1))
            elif y <= 45:
                cv.p(x, y, C("coolwhite", 2))
            elif y == 61:
                cv.p(x, y, C("midori", 4))
            elif y >= 62:
                weave = ((x + y) % 2 == 0)
                cv.p(x, y, C("cha", 5 if weave else 3))
            else:
                n = _hnoise(x // 3, y // 3, 83) % 3
                cv.p(x, y, C("white", 6 if n == 0 else 5))

    # Open Right Veranda (`죽정 툇마루`, x=50..71, y=43..70) — sealed eave tie-beam at y=43..45!
    cv.rect(50, 43, 70, 63, C("darkwood", 1))
    cv.hline(50, 70, 43, C("darkwood", 0))
    cv.hline(50, 70, 44, C("midori", 4))
    cv.hline(50, 70, 45, C("wood", 2))

    # Segmented green bamboo structural corner & door posts (`x=10..11, 31..32, 48..49, 70..71`)
    for px in (10, 31, 48, 70):
        for y in range(43, 70):
            if (y - 44) % 5 == 0:
                cv.p(px, y, C("midori", 6))
                cv.p(px + 1, y, C("midori", 4))
            else:
                cv.p(px, y, C("green", 3))
                cv.p(px + 1, y, C("foliage", 2))

    # Circular Celadon Lattice Moon-Window (`청자 격자 원창`, cx=21, cy=53, r=5)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if d2 > 28:
                continue
            wx, wy = 21 + dx, 53 + dy
            if d2 >= 18:
                cv.p(wx, wy, C("teal", 2 if (dx + dy > 0) else 4))
            elif dx == 0 or dy == 0 or abs(dx) == 3 or abs(dy) == 3:
                cv.p(wx, wy, C("teal", 5 if (dx + dy <= 0) else 3))
            else:
                cv.p(wx, wy, C("glass", 5 if dy < 0 else 3))

    # South Bamboo-Framed Door (`남향 죽세공 사립문`, x=33..47, y=47..70 -> dx=2, dy=4)
    cv.rect(33, 47, 47, 70, C("darkwood", 0))
    cv.hline(33, 47, 47, C("midori", 5))
    for y in range(48, 70):
        for x in range(34, 47):
            if x in (34, 40, 46) or y in (48, 58, 69):
                cv.p(x, y, C("wood", 2))
            elif y < 58:
                if (x - 34) % 2 == 0 or (y - 48) % 2 == 0:
                    cv.p(x, y, C("cha", 5))
                else:
                    cv.p(x, y, C("orange", 5 if y <= 52 else 4))
            else:
                cv.p(x, y, C("cha", 6 if (x % 2 == 0) else 4))
    cv.p(39, 60, C("teal", 5))
    cv.p(42, 60, C("teal", 5))

    # Hanging bamboo-landscape scroll & leaning silk-wrapped hermit sword (`포검`) in alcove
    cv.rect(56, 48, 62, 56, C("white", 5))
    cv.hline(55, 63, 47, C("teal", 3))
    cv.hline(55, 63, 57, C("teal", 3))
    cv.vline(58, 49, 54, C("foliage", 3))
    cv.p(59, 51, C("green", 4))
    cv.p(60, 52, C("foliage", 4))
    cv.line(52, 62, 54, 51, C("teal", 4))
    cv.p(54, 50, C("orange", 4))
    cv.p(55, 51, C("red", 3))

    # Rolled bamboo sun-blind (`죽렴`) tucked under veranda lintel (`x=51..69, y=45..46`)
    for x in range(51, 70):
        cv.p(x, 45, C("cha", 6 if x % 3 != 0 else 4))
        cv.p(x, 46, C("cha", 4 if x % 2 == 0 else 3))

    # Wooden/bamboo veranda deck floor (`y=63..69`) & low green bamboo balustrade
    for y in range(63, 70):
        for x in range(50, 72):
            cv.p(x, y, C("floorwood", 4 if (x % 4 != 0 and y < 67) else 2))
    cv.hline(64, 71, 61, C("midori", 6))
    cv.hline(64, 71, 64, C("midori", 4))
    for rx in (65, 68, 71):
        cv.vline(rx, 61, 68, C("green", 3))

    # Carved Round Blue-Stone Tea-Table + Celadon Teapot, Cups & Clay Brazier (`석조 다탁`)
    for sx in (53, 65):
        cv.rect(sx - 1, 61, sx + 1, 65, C("stone", 1))
        cv.hline(sx - 1, sx + 1, 61, C("stone", 5))
        cv.p(sx, 62, C("stone", 4))
    cv.rect(58, 62, 60, 66, C("stone", 2))
    cv.hline(57, 61, 66, C("stone", 1))
    for dy in range(-2, 3):
        for dx in range(-4, 5):
            if (dx * dx) / 18.0 + (dy * dy) / 5.0 <= 1.0:
                cv.p(59 + dx, 60 + dy, C("stone", 5 if dy <= 0 else 3))
    cv.rect(58, 57, 60, 59, C("teal", 4))
    cv.p(59, 57, C("teal", 5))
    cv.p(57, 58, C("teal", 5))
    cv.p(62, 59, C("teal", 5))
    cv.p(56, 60, C("teal", 4))
    cv.p(58, 55, C("white", 6))
    cv.p(59, 53, C("coolwhite", 4))

    cv.rect(67, 65, 69, 68, C("brick", 3))
    cv.p(68, 66, C("orange", 5))
    cv.p(68, 64, C("steel", 4))

    # ------------------------------------------------------------------
    # D. 3/4 Mountain Thatch & Celadon-Ridge Roof + Bamboo Rafters + Gourd (y=5..44)
    # ------------------------------------------------------------------
    for y in range(9, 41):
        t = (y - 9) / 31.0
        flare = int(round(t * 9 + (t ** 2) * 2))
        rx0, rx1 = 16 - flare, 63 + flare
        tier_idx = 0 if y <= 19 else (1 if y <= 29 else 2)
        tier_edge = y in (19, 29, 40)
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.p(x, y, C("cha", 1))
                continue
            bundle_shift = (tier_idx * 2) + (_hnoise(x // 3, tier_idx, 61) % 2)
            reed = (x + bundle_shift) % 3
            n = _hnoise(x // 2, y // 3, 97) % 7
            if tier_edge:
                cv.p(x, y, C("cha", 2 if (x + tier_idx) % 2 == 0 else 4))
            elif y in (20, 30):
                cv.p(x, y, C("earth", 1 if x % 3 == 0 else 3))
            elif n == 0 and 14 <= y <= 35 and x < 46:
                cv.p(x, y, C("moss", 4 if y < 25 else 3))
            else:
                sun = 1 if (x < 48 and y < 27) else 0
                if reed == 0:
                    cv.p(x, y, C("cha", min(7, 5 + sun)))
                elif reed == 1:
                    cv.p(x, y, C("earth", min(5, 3 + sun)))
                else:
                    cv.p(x, y, C("cha", 3 + sun))

    # Celadon `청기와` & Split-Bamboo Bound Main Ridge (`용마루`, x=15..64, y=5..10)
    cv.rect(15, 6, 64, 9, C("kawara", 0))
    for x in range(16, 64):
        cv.p(x, 6, C("tile", 5 if x % 3 != 0 else 2))
        cv.p(x, 7, C("tile", 3))
        cv.p(x, 8, C("midori", 5 if x % 4 != 0 else 2))
    for rx in range(20, 61, 10):
        cv.p(rx - 1, 5, C("midori", 6))
        cv.p(rx + 1, 5, C("midori", 5))
        cv.p(rx, 6, C("green", 4))

    # Small North-Receding Bamboo & Celadon Entrance Gable Hood (`사립문 처마 박공`, x=30..49, y=25..40)
    cv.rect(39, 23, 40, 26, C("tile", 5))
    for gy in range(25, 41):
        half = int(round((gy - 25) * 0.58)) + 1
        gx0, gx1 = 40 - half, 39 + half
        for x in range(gx0, gx1 + 1):
            d = min(x - gx0, gx1 - x)
            if d == 0:
                cv.p(x, gy, C("midori", 1))
            elif d == 1:
                cv.p(x, gy, C("midori", 6))
            elif gy >= 39:
                cv.p(x, gy, C("darkwood", 1))
            else:
                cv.p(x, gy, C("cha", 6 if (x + gy) % 2 == 0 else 4))

    # Exposed Round Green Bamboo Rafters (`청죽 서까래`, y=41..42, x=6..73, solid shadow backing)
    cv.hline(6, 73, 41, C("darkwood", 0))
    cv.hline(8, 72, 42, C("darkwood", 1))
    for rx in range(7, 73, 3):
        cv.p(rx, 41, C("green", 4))
        cv.p(rx + 1, 41, C("midori", 6))
        cv.p(rx, 42, C("midori", 5))
        cv.p(rx + 1, 42, C("foliage", 2))

    # Scholar's celadon brush-pot (`청자 필통`) on rear alcove shelf (`x=65..67, y=53..57`)
    cv.hline(64, 68, 57, C("wood", 3))
    cv.rect(65, 54, 67, 56, C("teal", 4))
    cv.p(65, 54, C("teal", 5))
    cv.p(66, 52, C("cha", 6))
    cv.p(67, 53, C("white", 6))

    # Hanging Golden Bottle-Gourd (`처마 밑 조롱박/술호리병`, x=27..31, y=42..51)
    cv.vline(29, 42, 43, C("red", 3))
    cv.rect(28, 44, 30, 45, C("cha", 6))
    cv.p(28, 44, C("cha", 7))
    cv.hline(28, 30, 46, C("red", 4))
    for dy, hw in ((47, 2), (48, 2), (49, 2), (50, 1)):
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw:
                cv.p(29 + dx, dy, C("cha", 3))
            elif dx < 0 and dy <= 48:
                cv.p(29 + dx, dy, C("cha", 7))
            else:
                cv.p(29 + dx, dy, C("orange", 4 if dy <= 49 else 3))
    cv.p(29, 51, C("red", 4))

    return cv


# ==============================================================================
# METADATA (`meta_f45.json`) & CLI VERIFICATION PIPELINE
# ==============================================================================
METADATA_F45 = [
    {
        "id": "mu-f18-bld-orthodox-master-hall",
        "name": "명문정파 장문인 대전",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "murim-wuxia",
            "murim",
            "wuxia",
            "building",
            "orthodox",
            "master-hall",
            "palace",
            "sect",
        ],
        "description": "비첨이 치솟은 중층 청기와 팔작지붕과 황금 치미·단청 두공, 주칠 열주와 백옥 월대 난간, 교차 쌍검·운연화 픽토그램 대현판을 갖춘 명문정파 장문인 대전",
    },
    {
        "id": "mu-f18-bld-divine-sword-forge",
        "name": "강호 신병단조방 주검각",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "murim-wuxia",
            "murim",
            "wuxia",
            "building",
            "forge",
            "smithy",
            "swordsmith",
            "furnace",
        ],
        "description": "중후한 흑기와 지붕과 진홍빛 화염이 타오르는 석조 고로 용광로 굴뚝, 김이 피어오르는 야외 담금질 수조와 명검 거치대, 화염신검·철모루 픽토그램 현판을 갖춘 신병단조방",
    },
    {
        "id": "mu-f18-bld-jianghu-money-house",
        "name": "강호 휘주 전장 표호",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "murim-wuxia",
            "murim",
            "wuxia",
            "building",
            "bank",
            "money-house",
            "huizhou",
            "vault",
        ],
        "description": "3단 계단식 마두장 방화벽과 정갈한 강남 백회벽, 철격자 금고창과 한 쌍의 청동 수호 사자상, 방공동전·백은 원보 픽토그램 현판을 갖춘 강호 전장·표호",
    },
    {
        "id": "mu-f18-bld-bamboo-hermit-cottage",
        "name": "은거 고수 죽림초당",
        "type": "building",
        "w": 5,
        "h": 5,
        "tags": [
            "murim-wuxia",
            "murim",
            "wuxia",
            "building",
            "hermitage",
            "bamboo",
            "cottage",
            "tea",
        ],
        "description": "청죽 수풀에 둘러싸인 억새 초가·청기와 용마루 지붕과 청죽 서까래, 청자 격자 원창과 처마 밑 조롱박, 석조 다탁 툇마루와 남향 죽세공 사립문을 갖춘 은거 고수의 죽림초당",
    },
]

BUILDERS = [
    ("mu-f18-bld-orthodox-master-hall.png", build_orthodox_master_hall, (128, 112)),
    ("mu-f18-bld-divine-sword-forge.png", build_divine_sword_forge, (112, 96)),
    ("mu-f18-bld-jianghu-money-house.png", build_jianghu_money_house, (96, 96)),
    ("mu-f18-bld-bamboo-hermit-cottage.png", build_bamboo_hermit_cottage, (80, 80)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_f45.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f45_mu_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_F45, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_F45)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
