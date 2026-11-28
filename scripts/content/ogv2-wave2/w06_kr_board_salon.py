#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 6 — Korean Board-Game/Escape Cafe & Hair/Nail Salon (6 sprites).

Pure 1-Pass generator locked strictly to `harness/object-gen-v2/palettes/fable-city.json`:
  1. kr2-boardgame-shelf.png    (48x32, wall)  — Board-Game Cafe Box Library Shelf
  2. kr2-boardgame-table.png    (48x32, floor) — Board-Game Cafe Recessed Felt Play Table
  3. kr2-escape-puzzle-wall.png (48x48, wall)  — Escape-Room Mystery Cipher Safe & Brass Gear Wall
  4. kr2-salon-mirror-station.png (48x48, floor) — K-Beauty Arch LED Mirror & Hydraulic Chair
  5. kr2-salon-shampoo-bed.png  (32x48, floor) — Hair Salon Reclining Shampoo Wash Bed
  6. kr2-nail-bar-station.png   (48x32, floor) — Gel Nail Art Manicure Table & Swatch Stand
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata" / "modern-city" / "ogv2-wave2-venues" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def rrect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int] | None = None,
        cut: int = 1,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = min(x - x0, x1 - x)
                dy = min(y - y0, y1 - y)
                if dx + dy < cut:
                    continue
                is_edge = (
                    x == x0
                    or x == x1
                    or y == y0
                    or y == y1
                    or (dx + dy == cut)
                )
                self.set(x, y, border if (border and is_edge) else fill)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int] | None = None,
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    if border is not None:
                        # Check 4-neighbors outside ellipse for crisp 1px contour
                        edge = False
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                            if ((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2 > 1.0:
                                edge = True
                                break
                        self.set(x, y, border if edge else fill)
                    else:
                        self.set(x, y, fill)


# ==============================================================================
# 1. kr2-boardgame-shelf.png (48x32, 3x2 tiles, wall)
# ==============================================================================
def gen_boardgame_shelf() -> Image.Image:
    c = Canvas(48, 32)
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    kr = R["kuro"]

    # Ground contact shadow & carved walnut base plinth (y=28..31)
    c.hline(2, 45, 30, kr[0])
    c.hline(3, 12, 31, kr[0])
    c.hline(35, 44, 31, kr[0])
    # Main bookcase silhouette (x=2..45, y=5..30)
    c.rect(2, 5, 45, 29, wd[3])
    # Soft walnut outer contour
    c.hline(2, 45, 4, wd[0])
    c.vline(1, 5, 29, wd[0])
    c.vline(46, 5, 29, wd[0])
    c.hline(2, 45, 29, dw[0])
    # Left & right bracket feet (y=29..30)
    c.rect(2, 29, 11, 30, wd[2])
    c.hline(2, 11, 29, wd[3])
    c.vline(1, 29, 30, dw[0])
    c.vline(12, 29, 30, dw[0])
    c.rect(36, 29, 45, 30, wd[2])
    c.hline(36, 45, 29, wd[3])
    c.vline(35, 29, 30, dw[0])
    c.vline(46, 29, 30, dw[0])
    # Center kickplate recess
    c.rect(13, 29, 34, 29, dw[1])

    # 3/4 Top plane of walnut bookcase (x=2..45, y=5..8)
    c.rect(2, 5, 45, 7, cd[3])
    c.hline(3, 43, 5, cd[5])  # top-left daylight catch
    c.hline(2, 45, 6, cd[4])
    for gx in (8, 17, 26, 34, 41):
        c.hline(gx, gx + 3, 6, wd[4])  # subtle wood grain
    # Overhanging front cornice lip (x=1..46, y=8..9)
    c.hline(1, 46, 8, cd[5])
    c.set(1, 8, wd[0])
    c.set(46, 8, wd[0])
    c.hline(1, 46, 9, wd[1])
    c.set(0, 8, wd[0])
    c.set(47, 8, wd[0])

    # Side stiles & center shelf dividers
    c.rect(2, 10, 3, 28, wd[4])
    c.vline(2, 10, 28, cd[4])
    c.rect(44, 10, 45, 28, wd[2])
    # Vertical dividers at x=15..16 and x=31..32
    for dx in (15, 31):
        c.vline(dx, 10, 28, wd[4])
        c.vline(dx + 1, 10, 28, wd[2])
    # Middle horizontal shelf (y=19..20) & bottom shelf (y=28)
    c.hline(3, 44, 19, cd[4])
    c.hline(3, 44, 20, wd[1])
    c.hline(3, 44, 28, cd[3])

    # Deep dark cubby interiors (3 cols x 2 rows)
    cubbies = [
        (4, 10, 14, 18),
        (17, 10, 30, 18),
        (33, 10, 43, 18),
        (4, 21, 14, 27),
        (17, 21, 30, 27),
        (33, 21, 43, 27),
    ]
    for x0, y0, x1, y1 in cubbies:
        c.rect(x0, y0, x1, y1, dw[0])
        c.hline(x0, x1, y0, dw[0])
        c.rect(x0, y0 + 1, x1, y1, dw[1])

    # --- Cubby (0,0) x=4..14, y=10..18: Face-out crimson hex-island box + 2 spines ---
    # Face-out 7x7 square game box (x=4..10, y=11..18)
    c.rect(4, 11, 10, 18, R["red"][2])
    c.hline(4, 10, 11, R["red"][4])
    c.vline(4, 11, 18, R["red"][3])
    c.vline(10, 11, 18, R["red"][0])
    # Geometric island illustration inside box
    c.rect(5, 13, 9, 17, R["blue"][3])
    c.set(6, 14, R["yellow"][4])
    c.set(7, 14, R["foliage"][4])
    c.set(8, 14, R["orange"][4])
    c.set(6, 15, R["cream"][5])
    c.set(7, 15, R["yellow"][5])
    c.set(8, 15, R["foliage"][5])
    c.hline(5, 9, 12, R["yellow"][5])  # title banner geometric strip
    # Two upright spines beside it (x=11..14)
    c.rect(11, 11, 12, 18, R["teal"][3])
    c.vline(11, 11, 18, R["teal"][4])
    c.set(11, 13, R["cream"][5])
    c.set(11, 16, R["yellow"][4])
    c.rect(13, 12, 14, 18, R["yellow"][3])
    c.vline(13, 12, 18, R["yellow"][5])
    c.set(13, 14, R["red"][3])

    # --- Cubby (1,0) x=17..30, y=10..18: Upright colorful board-game spines + leaned box ---
    spines_top = [
        (17, 18, 11, R["blue"], R["cream"][6]),
        (19, 20, 11, R["orange"], R["yellow"][5]),
        (21, 22, 12, R["pink"], R["white"][6]),
        (23, 24, 11, R["teal"], R["yellow"][4]),
        (25, 26, 11, R["green"], R["cream"][5]),
    ]
    for sx0, sx1, sy0, ramp, pip in spines_top:
        c.vline(sx0, sy0, 18, ramp[4])
        c.vline(sx1, sy0, 18, ramp[2])
        c.set(sx0, sy0 + 2, pip)
        c.set(sx0, sy0 + 5, ramp[5])
    # Slightly tilted yellow box leaning right (x=27..30, y=12..18)
    c.line(27, 12, 29, 18, R["yellow"][4])
    c.line(28, 12, 30, 18, R["yellow"][2])
    c.set(28, 14, R["red"][3])

    # --- Cubby (2,0) x=33..43, y=10..18: Upright spines + Face-out Azure Gem box ---
    c.vline(33, 11, 18, R["orange"][4])
    c.vline(34, 11, 18, R["orange"][2])
    c.set(33, 13, R["white"][6])
    c.vline(35, 12, 18, R["pink"][4])
    c.vline(36, 12, 18, R["pink"][2])
    # Face-out Azure Gem box (x=37..43, y=11..18)
    c.rect(37, 11, 43, 18, R["blue"][2])
    c.hline(37, 43, 11, R["blue"][5])
    c.vline(37, 11, 18, R["blue"][4])
    c.vline(43, 11, 18, R["navy"][0])
    # Diamond gem motif
    c.set(40, 13, R["yellow"][5])
    c.hline(39, 41, 14, R["teal"][5])
    c.set(40, 14, R["white"][6])
    c.set(40, 15, R["pink"][4])
    c.hline(38, 42, 17, R["yellow"][4])

    # --- Cubby (0,1) x=4..14, y=21..27: Big-box spines + horizontal small card-game stack ---
    for sx0, ramp, pip in (
        (4, R["navy"], R["yellow"][5]),
        (6, R["red"], R["cream"][6]),
        (8, R["teal"], R["white"][6]),
    ):
        c.vline(sx0, 21, 27, ramp[4])
        c.vline(sx0 + 1, 21, 27, ramp[2])
        c.set(sx0, 23, pip)
    # Horizontal stacked small boxes (x=10..14, y=22..27)
    c.rect(10, 22, 14, 23, R["yellow"][4])
    c.hline(10, 14, 23, R["yellow"][2])
    c.rect(10, 24, 14, 25, R["pink"][4])
    c.hline(10, 14, 25, R["pink"][2])
    c.rect(10, 26, 14, 27, R["blue"][4])
    c.set(12, 26, R["white"][6])

    # --- Cubby (1,1) x=17..30, y=21..27: Face-out Emerald Route box + spines ---
    # Face-out Emerald box (x=17..24, y=21..27)
    c.rect(17, 21, 24, 27, R["teal"][2])
    c.hline(17, 24, 21, R["teal"][5])
    c.vline(17, 21, 27, R["teal"][4])
    c.vline(24, 21, 27, R["teal"][0])
    # Mini route map lines & nodes
    c.rect(18, 22, 23, 26, R["midori"][3])
    c.line(18, 25, 21, 23, R["yellow"][5])
    c.line(21, 23, 23, 25, R["orange"][4])
    c.set(18, 25, R["red"][4])
    c.set(21, 23, R["white"][6])
    c.set(23, 25, R["pink"][4])
    # Upright spines (x=25..30)
    for sx0, ramp in ((25, R["orange"]), (27, R["pink"]), (29, R["yellow"])):
        c.vline(sx0, 21, 27, ramp[4])
        c.vline(sx0 + 1, 21, 27, ramp[2])
        c.set(sx0, 24, R["white"][6])

    # --- Cubby (2,1) x=33..43, y=21..27: Deluxe Collector Boxes ---
    deluxe = [
        (33, 35, R["red"], R["yellow"][4]),
        (36, 38, R["teal"], R["cream"][5]),
        (39, 41, R["navy"], R["orange"][4]),
        (42, 43, R["yellow"], R["red"][3]),
    ]
    for sx0, sx1, ramp, band in deluxe:
        c.rect(sx0, 21, sx1, 27, ramp[3])
        c.vline(sx0, 21, 27, ramp[4])
        c.vline(sx1, 21, 27, ramp[1])
        c.hline(sx0, sx1, 23, band)
        c.set(sx0, 25, R["white"][5])

    # --- Organic Top Props (y=0..6) breaking the top silhouette ---
    # 1) Left stacked expansion boxes (x=6..14, y=2..6)
    c.rect(6, 4, 14, 6, R["teal"][3])
    c.hline(6, 14, 4, R["teal"][5])
    c.vline(5, 4, 6, R["teal"][0])
    c.vline(15, 4, 6, R["teal"][0])
    c.rect(7, 2, 13, 3, R["orange"][4])
    c.hline(7, 13, 1, R["orange"][0])
    c.vline(6, 2, 3, R["orange"][0])
    c.vline(14, 2, 3, R["orange"][0])
    c.hline(8, 12, 2, R["yellow"][5])

    # 2) Center-left Hourglass (x=20..24, y=0..6)
    c.hline(20, 24, 0, wd[0])
    c.hline(20, 24, 1, cd[4])
    c.set(19, 1, wd[0])
    c.set(25, 1, wd[0])
    # Upper & lower glass bulbs + golden sand
    c.set(21, 2, R["glass"][5])
    c.set(22, 2, R["yellow"][4])
    c.set(23, 2, R["glass"][3])
    c.set(20, 2, R["glass"][1])
    c.set(24, 2, R["glass"][1])
    c.set(22, 3, R["yellow"][5])  # narrow waist sand trickle
    c.set(21, 3, R["glass"][2])
    c.set(23, 3, R["glass"][2])
    c.set(21, 4, R["yellow"][5])
    c.set(22, 4, R["yellow"][4])
    c.set(23, 4, R["yellow"][3])
    c.set(20, 4, R["glass"][1])
    c.set(24, 4, R["glass"][1])
    c.hline(20, 24, 5, cd[3])
    c.set(19, 5, wd[0])
    c.set(25, 5, wd[0])
    c.hline(20, 24, 6, dw[1])

    # 3) Center-right Golden Meeple Trophy (x=28..33, y=0..6)
    yl = R["yellow"]
    # Meeple star/person silhouette in gold
    c.hline(30, 31, 0, yl[1])
    c.hline(30, 31, 1, yl[5])  # meeple head
    c.set(29, 1, yl[1])
    c.set(32, 1, yl[1])
    c.hline(28, 33, 2, yl[4])  # outstretched meeple arms
    c.set(28, 2, yl[1])
    c.set(33, 2, yl[1])
    c.set(30, 2, yl[5])
    c.hline(29, 32, 3, yl[3])  # torso
    c.set(29, 4, yl[4])        # left leg
    c.set(32, 4, yl[3])        # right leg
    c.set(28, 4, yl[1])
    c.set(33, 4, yl[1])
    # Darkwood trophy plinth
    c.hline(28, 33, 5, dw[2])
    c.set(30, 5, yl[4])
    c.set(31, 5, yl[3])
    c.hline(28, 33, 6, dw[0])

    # 4) Right Jumbo Red D6 Die (x=37..42, y=1..6)
    rd = R["red"]
    c.rrect(37, 1, 42, 6, rd[3], border=rd[0], cut=1)
    c.hline(38, 41, 2, rd[4])  # 3/4 top face of die
    c.set(39, 2, R["white"][6])  # top pip
    c.set(38, 4, R["white"][6])  # front pips
    c.set(41, 5, R["white"][6])

    return c.im


# ==============================================================================
# 2. kr2-boardgame-table.png (48x32, 3x2 tiles, floor)
# ==============================================================================
def gen_boardgame_table() -> Image.Image:
    c = Canvas(48, 32)
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    md = R["midori"]
    tl = R["teal"]
    kr = R["kuro"]

    # --- 4 Tucked Cushioned Chairs (2 on left x=1..8, 2 on right x=39..46) ---
    def draw_side_chair(side: str, y0: int) -> None:
        # y0..y0+8 chair height
        if side == "left":
            # Contact shadow & legs
            c.hline(2, 7, y0 + 8, kr[0])
            c.vline(2, y0 + 5, y0 + 7, wd[1])
            c.vline(3, y0 + 5, y0 + 7, cd[3])
            c.vline(6, y0 + 6, y0 + 7, wd[1])
            # Plush teal/cream cushion peeking out (x=3..8, y=y0+3..y0+5)
            c.rrect(3, y0 + 3, 8, y0 + 6, R["cream"][4], border=wd[0], cut=1)
            c.hline(4, 7, y0 + 3, R["cream"][6])
            # Curved walnut backrest on outer left (x=1..4, y=y0..y0+6)
            c.rrect(1, y0, 4, y0 + 6, cd[3], border=wd[0], cut=1)
            c.vline(2, y0 + 1, y0 + 4, cd[5])
            c.vline(3, y0 + 1, y0 + 5, cd[4])
        else:
            c.hline(40, 45, y0 + 8, kr[0])
            c.vline(45, y0 + 5, y0 + 7, wd[1])
            c.vline(44, y0 + 5, y0 + 7, cd[2])
            c.vline(41, y0 + 6, y0 + 7, wd[1])
            # Cushion peeking out (x=39..44)
            c.rrect(39, y0 + 3, 44, y0 + 6, R["cream"][3], border=wd[0], cut=1)
            c.hline(40, 43, y0 + 3, R["cream"][5])
            # Curved walnut backrest on outer right (x=43..46, y=y0..y0+6)
            c.rrect(43, y0, 46, y0 + 6, cd[2], border=wd[0], cut=1)
            c.vline(44, y0 + 1, y0 + 4, cd[4])
            c.vline(45, y0 + 1, y0 + 5, cd[2])

    draw_side_chair("left", 7)
    draw_side_chair("left", 17)
    draw_side_chair("right", 7)
    draw_side_chair("right", 17)

    # --- Floor contact shadows & sturdy Oak Table Legs (y=24..30) ---
    c.hline(8, 13, 30, kr[0])
    c.hline(34, 39, 30, kr[0])
    c.hline(14, 33, 27, kr[0])  # subtle under-table shadow bar
    # Rear inner leg hints
    c.rect(13, 25, 14, 27, wd[1])
    c.rect(33, 25, 34, 27, wd[1])
    # Front tapered oak legs (left x=9..12, right x=35..38, y=24..29)
    for lx in (9, 35):
        c.rect(lx, 24, lx + 3, 29, cd[2])
        c.vline(lx, 24, 29, wd[0])
        c.vline(lx + 3, 24, 29, wd[0])
        c.vline(lx + 1, 24, 29, cd[4])
        c.vline(lx + 2, 24, 29, fw[3])
        c.hline(lx + 1, lx + 2, 29, wd[1])

    # --- Front Table Apron & Rulebook Under-Shelf (x=7..40, y=22..25) ---
    c.rect(7, 22, 40, 25, fw[2])
    c.vline(7, 22, 24, wd[0])
    c.vline(40, 22, 24, wd[0])
    c.hline(8, 39, 25, wd[0])
    c.hline(8, 39, 22, cd[4])
    c.hline(8, 39, 23, fw[3])
    # Center rulebook storage slot in front apron (x=18..29, y=23..24)
    c.rect(18, 23, 29, 24, wd[0])
    c.hline(19, 23, 23, tl[4])          # teal rulebook spine
    c.hline(25, 28, 23, R["yellow"][4])  # yellow scorepad

    # --- Warm Oak 3/4 Top Rail Frame (x=7..40, y=5..22) ---
    c.rrect(7, 5, 40, 22, cd[4], border=wd[0], cut=2)
    # Top-left oak rail highlights & subtle grain
    c.hline(9, 38, 6, cd[6])
    c.hline(8, 39, 7, cd[5])
    c.vline(8, 7, 20, cd[5])
    c.vline(9, 7, 20, cd[4])
    c.vline(38, 7, 20, fw[3])
    c.vline(39, 7, 20, fw[2])
    c.hline(8, 39, 20, cd[5])
    c.hline(8, 39, 21, fw[3])
    # Sculpted card-holder grooves on north & south oak rails
    c.hline(16, 22, 6, wd[2])
    c.hline(25, 31, 6, wd[2])
    c.hline(16, 22, 20, wd[2])
    c.hline(25, 31, 20, wd[2])

    # --- 4 Corner Inset Cup-Holders (2 with cafe drinks!) ---
    st = R["steel"]
    # Top-left cup holder (x=9..11, y=6..8) with Iced Americano + straw
    c.rect(9, 6, 11, 8, st[2])
    c.set(10, 7, R["cha"][1])
    c.set(10, 6, R["white"][6])  # dome lid/ice
    c.set(9, 5, R["red"][4])     # tiny straw tip
    # Top-right cup holder (x=36..38, y=6..8) — empty brushed steel
    c.rect(36, 6, 38, 8, st[3])
    c.set(37, 7, kr[1])
    # Bottom-left cup holder (x=9..11, y=19..21) — empty brushed steel
    c.rect(9, 19, 11, 21, st[3])
    c.set(10, 20, kr[1])
    # Bottom-right cup holder (x=36..38, y=19..21) with Pink Grapefruit Ade
    c.rect(36, 19, 38, 21, st[2])
    c.set(37, 20, R["pink"][4])
    c.set(37, 19, R["pink"][5])
    c.set(38, 18, R["green"][4])  # mint/straw accent

    # --- Recessed Emerald/Teal Felt Vault (x=11..36, y=8..19) ---
    c.rect(11, 8, 36, 19, wd[0])  # crisp inner vault lip
    # 3/4 inner oak vault north/west wall depth (y=9..10, x=12)
    c.hline(12, 35, 9, fw[1])
    c.hline(12, 35, 10, wd[1])
    c.vline(12, 9, 18, fw[1])
    # Deep emerald/teal baize play mat (x=13..35, y=10..18)
    for y in range(10, 19):
        for x in range(13, 36):
            shade = tl[2] if (x + y) % 2 == 0 else md[3]
            if y == 10 or x == 13:
                shade = md[1]  # inner vault cast shadow
            c.set(x, y, shade)

    # --- Hex-Island Board Game in Center (x=18..28, y=11..17) ---
    # Azure sea hex-board mat
    c.rrect(18, 11, 28, 17, R["blue"][3], border=R["blue"][1], cut=1)
    # 7 colorful mini island hex tiles (2x2 / 3x2 clusters)
    c.rect(20, 12, 21, 13, R["yellow"][4])   # wheat
    c.rect(22, 12, 24, 13, R["foliage"][4])  # forest
    c.rect(25, 12, 26, 13, R["brick"][5])    # clay
    c.rect(19, 14, 21, 15, R["midori"][5])   # pasture
    c.rect(22, 14, 24, 15, R["cream"][5])    # desert robber center
    c.set(23, 14, kr[2])                     # robber pawn
    c.rect(25, 14, 27, 15, R["stone"][4])    # mountain ore
    c.rect(21, 16, 23, 16, R["yellow"][5])   # south wheat
    c.rect(24, 16, 25, 16, R["foliage"][5])  # south woods
    # Crisp white road/settlement pips
    c.set(22, 13, R["white"][6])
    c.set(24, 15, R["white"][6])
    c.set(21, 14, R["red"][4])     # red settlement
    c.set(25, 13, R["orange"][4])  # orange settlement

    # --- Tiny Wooden Meeples, Player Card Hands & Dice Tray ---
    # Left & north player tokens + mini cards (x=14..17)
    c.rect(14, 11, 16, 12, R["cream"][5])  # resource cards
    c.set(15, 14, R["red"][4])             # red meeple
    c.set(15, 15, R["red"][2])
    c.set(16, 16, R["blue"][5])            # blue meeple
    c.set(16, 17, R["blue"][3])
    c.rect(14, 17, 15, 18, R["yellow"][4])

    # Right wooden dice tray (x=30..34, y=11..15) + 2 tiny white dice
    c.rect(30, 11, 34, 15, cd[3])
    c.rect(31, 12, 33, 14, R["red"][2])  # crimson velvet tray lining
    c.set(31, 12, R["white"][6])         # die 1
    c.set(33, 14, R["white"][6])         # die 2
    # South-right meeples (pink & yellow)
    c.set(30, 17, R["pink"][4])
    c.set(32, 17, R["yellow"][5])
    c.rect(33, 16, 34, 17, R["cream"][6])

    return c.im


# ==============================================================================
# 3. kr2-escape-puzzle-wall.png (48x48, 3x3 tiles, wall)
# ==============================================================================
def gen_escape_puzzle_wall() -> Image.Image:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    ch = R["cha"]
    br = R["brick"]
    ak = R["aka"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]

    # --- Ground shadow & 3/4 Stepped Iron/Stone Plinth (x=2..45, y=40..46) ---
    c.hline(3, 44, 46, kr[0])
    c.rect(2, 40, 45, 45, kr[1])
    c.vline(2, 40, 45, kr[0])
    c.vline(45, 40, 45, kr[0])
    c.hline(2, 45, 45, kr[0])
    # Top ledge of base plinth (y=40..41) catching warm light
    c.hline(3, 44, 40, st[3])
    c.hline(3, 44, 41, st[2])
    c.rect(3, 42, 44, 44, kr[2])
    # Brass floor grate & dropped golden skeleton key on left ledge (x=10..17, y=41..43)
    c.rect(9, 42, 16, 44, kr[0])
    for gx in range(10, 16, 2):
        c.vline(gx, 42, 44, st[2])
    # Tiny golden clue key glinting on plinth (x=19..23, y=41)
    c.hline(19, 22, 41, yl[4])
    c.set(19, 41, yl[5])
    c.set(22, 42, yl[3])

    # --- Main Mystery Wall Body (x=3..44, y=5..39) ---
    c.rect(3, 5, 44, 39, br[1])
    c.vline(2, 5, 39, dw[0])
    c.vline(45, 5, 39, dw[0])

    # 3/4 Top Cornice Molding & Wall Thickness Plane (x=2..45, y=4..8)
    c.rect(2, 4, 45, 6, ch[3])
    c.hline(2, 45, 4, dw[0])
    c.hline(3, 44, 5, ch[5])  # 3/4 top edge highlight
    c.hline(2, 45, 7, ch[4])
    c.hline(2, 45, 8, dw[0])
    c.set(1, 7, dw[0])
    c.set(46, 7, dw[0])

    # Carved Mahogany End Pilasters (left x=3..5, right x=42..44, y=9..39)
    for px0 in (3, 42):
        c.rect(px0, 9, px0 + 2, 39, ch[2])
        c.vline(px0, 9, 39, ch[4])
        c.vline(px0 + 2, 9, 39, dw[1])
        for ry in (11, 24, 37):
            c.hline(px0, px0 + 2, ry, yl[3])  # brass band accents

    # Staggered Dark Mystery Brickwork (x=6..41, y=9..39)
    for y in range(9, 40):
        row = (y - 9) // 3
        is_mortar = ((y - 9) % 3 == 0)
        for x in range(6, 42):
            if is_mortar:
                c.set(x, y, dw[1])
            else:
                offset = 3 if (row % 2 == 1) else 0
                if (x + offset) % 6 == 0:
                    c.set(x, y, dw[1])
                else:
                    # Subtle varied antique brick tones
                    tone = br[2] if ((x // 6 + row) % 3 != 0) else ak[2]
                    if (y - 9) % 3 == 1 and (x + offset) % 6 in (1, 2):
                        tone = br[3]
                    c.set(x, y, tone)

    # --- Top Center Antique Brass Clue Clock (cx=23.5, cy=6.5, breaking silhouette y=1..12) ---
    c.disc(23.5, 6.5, 5.6, 5.6, yl[3], border=dw[0])
    c.disc(23.5, 6.5, 4.6, 4.6, yl[4], border=yl[1])
    c.disc(23.5, 6.5, 3.6, 3.6, R["cream"][5], border=yl[2])
    # Clock cardinal ticks & secret clue hands (10:10 / secret angle)
    c.set(23, 3, dw[2])
    c.set(24, 10, dw[2])
    c.set(20, 6, dw[2])
    c.set(27, 6, dw[2])
    c.line(23, 6, 21, 5, kr[0])        # hour hand
    c.line(24, 6, 26, 4, R["red"][3])  # crimson clue minute hand
    c.set(23, 6, yl[3])

    # Flanking Warm Amber Edison Cage Sconces (left x=9..12, right x=35..38, y=9..14)
    for sx in (9, 35):
        c.rect(sx, 9, sx + 3, 10, st[1])
        c.rect(sx, 11, sx + 3, 13, og[3])
        c.rect(sx + 1, 11, sx + 2, 12, yl[5])  # glowing filament core
        c.hline(sx, sx + 3, 14, st[0])

    # --- Left Zone: Recessed Steampunk Brass & Copper Cogwheel Mechanism (x=7..22, y=15..37) ---
    c.rrect(7, 15, 22, 37, kr[0], border=st[1], cut=1)
    c.rect(8, 16, 21, 36, kr[1])
    # Copper steam pipe & pressure gauge along top-left of gear box
    c.vline(9, 16, 25, og[3])
    c.vline(10, 16, 25, og[4])
    c.hline(9, 18, 17, og[4])
    c.hline(9, 18, 18, og[2])
    # Mini round pressure gauge (x=17..20, y=16..19)
    c.rect(17, 16, 20, 19, yl[3])
    c.rect(18, 17, 19, 18, R["white"][6])
    c.set(18, 17, R["red"][4])

    def draw_cog(cx: int, cy: int, r: int, ramp: list[tuple[int, int, int, int]]) -> None:
        # 8-way gear teeth
        teeth = [
            (0, -r - 1), (0, r + 1), (-r - 1, 0), (r + 1, 0),
            (-r, -r), (r, -r), (-r, r), (r, r),
        ]
        for tx, ty in teeth:
            c.set(cx + tx, cy + ty, ramp[4] if ty <= 0 else ramp[2])
        c.disc(cx, cy, r, r, ramp[3], border=ramp[1])
        if r >= 4:
            c.disc(cx, cy, r - 2, r - 2, kr[0])
            # Cross spokes
            c.hline(cx - r + 1, cx + r - 1, cy, ramp[4])
            c.vline(cx, cy - r + 1, cy + r - 1, ramp[4])
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, ramp[5])
        c.set(cx, cy, kr[1])

    # 3 Interlocking Gears: Large Brass (13,24,r=5), Medium Copper (18,31,r=3), Small Steel/Gold (10,32,r=2)
    draw_cog(13, 24, 4, yl)
    draw_cog(18, 31, 3, og)
    draw_cog(10, 32, 2, st)
    c.set(10, 32, yl[4])

    # Brass conduit pipes linking Gear Box -> Cipher Keypad -> Vault Safe
    c.hline(21, 26, 24, yl[4])
    c.hline(21, 26, 25, yl[2])
    c.vline(24, 26, 33, yl[3])
    c.hline(24, 27, 33, yl[4])

    # --- Center Cipher Keypad Unit (x=21..27, y=14..23) ---
    c.rrect(21, 14, 27, 23, st[2], border=kr[0], cut=1)
    c.hline(22, 26, 14, st[4])
    # Glowing 4-digit cyan LED cipher screen (x=22..26, y=15..17)
    c.rect(22, 15, 26, 17, gl[0])
    c.set(22, 16, gl[6])
    c.set(23, 16, R["teal"][5])
    c.set(25, 16, gl[6])
    c.set(26, 16, yl[5])
    # Illuminated 3x2 cipher buttons (y=19..22)
    btn_cols = [yl[4], yl[5], R["teal"][4], yl[4], R["red"][4], R["green"][5]]
    idx = 0
    for by in (19, 21):
        for bx in (22, 24, 26):
            c.set(bx, by, btn_cols[idx])
            idx += 1

    # --- Right Zone: Heavy Riveted Iron Vault Safe Door (x=27..41, y=15..38) ---
    # Outer 3/4 iron vault frame
    c.rrect(27, 15, 41, 38, st[2], border=kr[0], cut=1)
    c.hline(28, 40, 15, st[5])  # top bevel catch
    c.vline(27, 16, 37, st[4])
    # Inner heavy steel vault door slab (x=29..39, y=17..36)
    c.rect(29, 17, 39, 36, st[3])
    c.hline(29, 39, 17, st[5])
    c.vline(29, 17, 36, st[4])
    c.vline(39, 17, 36, st[1])
    c.hline(29, 39, 36, st[1])
    # Corner rivets on vault door
    for rx, ry in ((30, 18), (38, 18), (30, 35), (38, 35), (30, 26), (38, 26)):
        c.set(rx, ry, st[6])
    # Heavy external barrel hinges on right stile (x=40..41)
    for hy in (19, 32):
        c.rect(40, hy, 41, hy + 3, st[5])
        c.hline(40, 41, hy + 3, st[1])
    # Sliding steel locking bolts on left edge (x=27..29)
    for by in (21, 31):
        c.hline(27, 29, by, st[6])
        c.hline(27, 29, by + 1, st[2])
    # Status LEDs at top of safe door
    c.set(33, 19, R["red"][4])
    c.set(35, 19, R["green"][5])

    # Spoked Brass Ship-Style Vault Wheel (cx=34, cy=27, r=4)
    c.disc(34, 28, 4.2, 4.2, kr[0])  # cast drop shadow on steel door
    c.disc(34, 27, 4.0, 4.0, yl[3], border=yl[1])
    c.disc(34, 27, 2.5, 2.5, st[2])
    # 4 brass spokes + handle pegs
    c.hline(30, 38, 27, yl[4])
    c.vline(34, 23, 31, yl[4])
    for hx, hy in ((30, 27), (38, 27), (34, 23), (34, 31)):
        c.set(hx, hy, yl[5])
    # Center brass hub cap
    c.rect(33, 26, 35, 28, yl[5])
    c.set(34, 27, og[3])

    return c.im


# ==============================================================================
# 4. kr2-salon-mirror-station.png (48x48, 3x3 tiles, floor)
# ==============================================================================
def gen_salon_mirror_station() -> Image.Image:
    c = Canvas(48, 48)
    yl = R["yellow"]
    cr = R["cream"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    og = R["orange"]
    st = R["steel"]
    kr = R["kuro"]
    pk = R["pink"]

    # --- 1) Glowing Warm-Halo Arched Vanity Mirror (x=8..35, y=2..26) ---
    # Helper to check arch shape: semicircular top (cx=21.5, cy=13, rx=13.5, ry=11) + straight sides y=13..25
    def in_arch(x: int, y: int, pad: float = 0.0) -> bool:
        rx = 13.5 + pad
        ry = 11.0 + pad
        if y <= 13:
            return ((x - 21.5) / rx) ** 2 + ((y - 13.0) / ry) ** 2 <= 1.0
        return (21.5 - rx) <= x <= (21.5 + rx) and y <= (25 + pad)

    # Soft outer warm halo rim + dark champagne outer contour for clean reading on any floor
    for y in range(1, 26):
        for x in range(7, 37):
            if in_arch(x, y, 0.8) and not in_arch(x, y, -0.2):
                c.set(x, y, cd[1])
            elif in_arch(x, y, -0.2) and not in_arch(x, y, -1.5):
                # Warm LED backlight halo!
                c.set(x, y, cr[6] if (x + y) % 2 == 0 else yl[5])
            elif in_arch(x, y, -1.5) and not in_arch(x, y, -2.6):
                # Brushed champagne-gold arch bezel
                c.set(x, y, yl[4] if x < 22 else yl[3])
            elif in_arch(x, y, -2.6):
                # Crisp mirror glass surface with gradient & diagonal reflections
                diag = x + y
                if diag in (22, 23, 30, 31, 32):
                    col = wh[6] if diag in (22, 31) else gl[6]
                elif diag in (24, 29, 33):
                    col = gl[5]
                elif y < 9:
                    col = gl[4]
                elif y < 17:
                    col = gl[3]
                else:
                    col = R["tile"][4]
                c.set(x, y, col)

    # Subtle reflected pendant lights inside upper mirror glass
    c.rect(17, 6, 18, 7, yl[5])
    c.set(17, 5, st[3])
    c.rect(25, 7, 26, 8, cr[6])
    c.set(25, 6, st[3])

    # --- 2) White Carrara Marble Vanity Counter Ledge (x=6..36, y=23..30) ---
    # Side brass support legs under vanity shelf
    c.vline(8, 29, 36, yl[2])
    c.vline(9, 29, 36, yl[4])
    c.vline(33, 29, 36, yl[2])
    c.vline(34, 29, 36, yl[3])
    # 3/4 Top white marble slab (x=6..36, y=23..26)
    c.rrect(6, 23, 36, 28, wh[5], border=cw[0], cut=1)
    c.hline(7, 35, 24, wh[6])
    c.hline(7, 35, 25, wh[5])
    # Delicate grey-blue Carrara veins on marble top
    c.line(10, 24, 13, 26, cw[3])
    c.line(26, 24, 29, 26, cw[3])
    # Front marble fascia & champagne-gold under-trim (y=27..28)
    c.hline(7, 35, 27, wh[3])
    c.hline(7, 35, 28, yl[3])
    c.hline(7, 35, 29, cd[0])

    # Vanity Counter Props:
    # Left: Pink & Chrome Pro Hairdryer (x=8..12, y=21..25)
    c.rect(8, 21, 11, 23, pk[3])
    c.hline(8, 11, 21, pk[5])
    c.set(12, 22, st[5])       # concentrator nozzle
    c.vline(9, 23, 25, pk[2])  # handle
    c.set(7, 22, pk[0])
    # Right: Bristle Brush Cup & Gold Serum Pump (x=30..35, y=20..25)
    c.rect(31, 22, 34, 25, st[4])
    c.vline(31, 22, 25, st[5])
    c.set(31, 20, kr[2])       # round brush head 1
    c.set(32, 21, cd[4])
    c.set(33, 20, pk[4])       # pink comb
    c.set(34, 21, cd[3])
    c.rect(28, 22, 29, 25, yl[4])  # gold hair-oil pump bottle
    c.set(28, 21, wh[6])

    # --- 3) Cognac-Leather Hydraulic Styling Chair (x=12..30, y=26..46) ---
    # Round brushed-chrome disc base on floor (cx=21, cy=43.5, rx=7, ry=2.5)
    c.disc(21.0, 44.0, 7.2, 2.4, kr[0])  # floor contact shadow
    c.disc(21.0, 43.2, 6.8, 2.2, st[4], border=st[0])
    c.hline(16, 25, 42, st[6])  # chrome specular gleam across disc
    c.hline(17, 26, 44, st[2])
    # Chrome U-footrest extending south-east/front (x=17..25, y=44..45)
    c.hline(17, 25, 45, st[5])
    c.set(16, 44, st[3])
    c.set(26, 44, st[3])
    # Central chrome hydraulic pump column (x=20..22, y=38..42)
    c.rect(20, 38, 22, 42, st[3])
    c.vline(20, 38, 42, st[6])
    c.vline(22, 38, 42, st[1])
    c.hline(18, 19, 40, st[4])  # foot-pump pedal

    # Sculpted Cognac-Tan Leather Chair Shell (x=12..30, y=26..38)
    # Rounded backrest (x=14..28, y=26..34)
    c.rrect(14, 26, 28, 34, cd[3], border=cd[0], cut=2)
    c.hline(16, 26, 27, cd[5])  # top leather highlight
    # Vertical channel-tufted backrest cushions
    for tx in (18, 21, 24):
        c.vline(tx, 28, 33, cd[1])
        c.vline(tx - 1, 28, 33, cd[4])
    # Curved cognac padded armrests (left x=12..15, right x=27..30, y=29..37)
    c.rrect(12, 29, 15, 37, cd[4], border=cd[0], cut=1)
    c.vline(13, 30, 35, cd[5])
    c.rrect(27, 29, 30, 37, cd[3], border=cd[0], cut=1)
    c.vline(28, 30, 35, og[3])
    # Plush seat cushion (x=15..27, y=33..38)
    c.rrect(15, 33, 27, 38, og[3], border=cd[0], cut=1)
    c.hline(16, 26, 34, cd[5])
    c.hline(16, 26, 35, cd[4])
    c.hline(16, 26, 37, cd[2])

    # --- 4) Slim Rolling Hair-Color Trolley on Right (x=37..46, y=23..44) ---
    # Caster wheels & contact shadow (y=42..44)
    c.rect(38, 42, 39, 44, kr[0])
    c.set(38, 42, st[4])
    c.rect(44, 42, 45, 44, kr[0])
    c.set(44, 42, st[4])
    # Vertical chrome/matte-black side rails (x=38 and x=45, y=25..42)
    c.vline(38, 25, 42, kr[1])
    c.vline(45, 25, 42, kr[0])
    # Top colorist tray (x=37..46, y=23..27)
    c.rrect(37, 23, 46, 27, kr[2], border=kr[0], cut=1)
    c.hline(38, 45, 24, kr[4])
    # Hair-dye mixing bowls & silver foil roll on top tray
    c.rect(39, 24, 40, 25, pk[4])       # pink dye bowl
    c.rect(42, 24, 43, 25, R["teal"][4])  # teal dye bowl
    c.hline(44, 45, 25, st[6])          # aluminum foil roll
    # Middle tray (y=31..34) with developer & color tubes
    c.rect(38, 31, 45, 34, kr[2])
    c.hline(38, 45, 31, st[3])
    c.vline(39, 29, 32, wh[5])
    c.vline(41, 29, 32, pk[4])
    c.vline(43, 30, 32, yl[4])
    # Lower tray (y=37..40) with rolled salon towels
    c.rect(38, 37, 45, 40, kr[2])
    c.hline(38, 45, 37, st[3])
    c.rect(39, 36, 41, 38, wh[5])
    c.rect(42, 36, 44, 38, R["teal"][4])

    return c.im


# ==============================================================================
# 5. kr2-salon-shampoo-bed.png (32x48, 2x3 tiles, floor)
# ==============================================================================
def gen_salon_shampoo_bed() -> Image.Image:
    c = Canvas(32, 48)
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    st = R["steel"]
    kr = R["kuro"]
    kw = R["kawara"]
    cd = R["cedar"]

    # --- 1) North Glossy White Ceramic Tilting Shampoo Neck-Basin (x=7..24, y=3..17) ---
    # Porcelain pedestal column beneath basin (x=11..20, y=13..18)
    c.rect(11, 13, 20, 18, cw[2])
    c.vline(10, 14, 17, cw[0])
    c.vline(21, 14, 17, cw[0])
    c.vline(12, 14, 17, wh[5])

    # Deep sculpted ceramic shampoo bowl (cx=15.5, cy=9.5, rx=8.5, ry=6.0)
    c.disc(15.5, 9.5, 8.5, 6.0, wh[5], border=cw[0])
    c.disc(15.5, 9.2, 7.2, 4.8, cw[4])
    # Glossy inner porcelain hollow
    c.disc(15.5, 9.4, 6.2, 3.8, cw[3])
    c.disc(15.5, 9.8, 4.8, 2.8, gl[6])  # clean water-glaze sheen
    c.hline(11, 19, 5, wh[6])           # bright north porcelain rim highlight
    # Central chrome drain strainer (x=15..16, y=9..10)
    c.rect(15, 9, 16, 10, st[2])
    c.set(15, 9, st[5])
    # Left chrome single-lever mixer faucet (x=10..12, y=6..8)
    c.rect(10, 6, 11, 8, st[5])
    c.set(12, 6, st[6])
    c.set(10, 8, st[2])
    # Right handheld chrome sprayer head + coiled black hose (x=19..22, y=6..12)
    c.rect(19, 6, 21, 8, st[5])
    c.set(20, 7, st[2])
    c.set(21, 9, kr[1])
    c.set(22, 10, kr[2])
    c.set(21, 11, kr[1])
    # Ergonomic dark-gel U-shaped neck rest cushion on south lip (x=13..18, y=13..15)
    c.rrect(13, 13, 18, 15, kr[2], border=kr[0], cut=1)
    c.hline(14, 17, 13, kr[4])

    # --- 2) Full-Recline Quilted Charcoal Leather Shampoo Massage Bed (x=5..26, y=16..45) ---
    # Ground contact shadow & sleek matte-dark shroud base with chrome trim (x=7..24, y=42..45)
    c.hline(7, 24, 45, kr[0])
    c.rrect(7, 41, 24, 44, kr[1], border=kr[0], cut=1)
    c.hline(8, 23, 43, st[4])  # luxury brushed-chrome base strip
    c.hline(9, 16, 43, st[6])

    # Tiny chrome foot-control switch pedal on right floor for organic silhouette (x=25..28, y=40..43)
    c.rrect(25, 40, 28, 43, st[3], border=kr[0], cut=1)
    c.set(26, 41, st[6])
    c.set(27, 41, R["teal"][4])

    # Plush ergonomic head/neck bolster (x=8..23, y=16..20)
    c.rrect(8, 16, 23, 20, kr[3], border=kr[0], cut=1)
    c.hline(10, 20, 17, kw[5])
    c.hline(9, 22, 18, kw[3])
    c.hline(13, 18, 16, kr[2])  # gentle neck cradle dip

    # Sculpted Curved Side Armrest Bolsters (left x=5..8, right x=23..26, y=19..35)
    # Warm champagne/wood outer trim accent like Korean premium head-spa beds
    c.rrect(5, 19, 8, 35, kr[3], border=kr[0], cut=1)
    c.vline(6, 20, 33, kw[5])
    c.vline(7, 20, 34, kw[3])
    c.vline(5, 22, 32, cd[4])  # warm walnut/champagne side accent strip
    c.vline(5, 19, 21, kr[0])
    c.vline(5, 33, 35, kr[0])

    c.rrect(23, 19, 26, 35, kr[2], border=kr[0], cut=1)
    c.vline(24, 20, 33, kw[4])
    c.vline(25, 20, 34, kr[2])
    c.vline(26, 22, 32, cd[3])
    c.vline(26, 19, 21, kr[0])
    c.vline(26, 33, 35, kr[0])

    # Reclined Quilted Charcoal Leather Backrest & Seat (x=9..22, y=20..34)
    c.rect(9, 20, 22, 34, kr[2])
    # 3 plush horizontal channel-tufted pillow sections
    for py0, py1 in ((20, 24), (25, 29), (30, 34)):
        c.hline(9, 22, py0, kw[4])
        c.hline(10, 20, py0 + 1, kw[3])
        c.hline(9, 22, py1, kr[0])
        # Subtle center stitch dimple
        c.vline(15, py0 + 1, py1 - 1, kr[1])
        c.set(14, py0 + 1, kw[4])

    # Neatly draped mint-teal & white spa blanket/towel across waist (x=9..22, y=28..31)
    c.rect(9, 28, 22, 31, R["teal"][3])
    c.hline(9, 22, 28, R["white"][6])
    c.hline(9, 22, 29, R["teal"][5])
    c.hline(9, 22, 31, R["teal"][1])

    # Elevated Leg-Rest Ottoman Cushion (x=8..23, y=34..42)
    c.rrect(8, 34, 23, 42, kr[2], border=kr[0], cut=1)
    c.hline(9, 22, 35, kw[4])
    c.hline(9, 22, 36, kw[3])
    c.hline(9, 22, 38, kr[1])  # knee-roll seam
    c.hline(9, 22, 39, kw[4])  # rounded ankle bolster highlight
    c.hline(10, 21, 40, kw[3])
    c.hline(9, 22, 41, kr[1])

    return c.im


# ==============================================================================
# 6. kr2-nail-bar-station.png (48x32, 3x2 tiles, floor)
# ==============================================================================
def gen_nail_bar_station() -> Image.Image:
    c = Canvas(48, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    pk = R["pink"]
    kn = R["kinari"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    gl = R["glass"]

    # --- 1) Technician Stool (North/Behind Manicure Desk, x=14..21, y=3..9) ---
    c.rrect(14, 3, 21, 8, pk[3], border=pk[0], cut=1)
    c.hline(15, 20, 4, pk[5])
    c.hline(15, 20, 5, pk[4])
    c.hline(15, 20, 7, pk[2])

    # --- 2) Curved White-Marble & Blush-Pink Manicure Desk (x=2..33, y=8..26) ---
    # Left & right fluted blush-pink rounded pedestal cabinets (x=3..11 & x=24..32, y=16..26)
    for px0 in (3, 24):
        c.hline(px0 + 1, px0 + 7, 26, kr[0])  # contact shadow
        c.rrect(px0, 16, px0 + 8, 25, pk[3], border=pk[0], cut=1)
        # Vertical boutique fluted ribs
        for rx in range(px0 + 1, px0 + 8):
            col = pk[5] if (rx - px0) % 2 == 1 else pk[2]
            if rx == px0 + 1:
                col = kn[5]
            c.vline(rx, 17, 23, col)
        # Gleaming gold/brass toe-kick band (y=24..25)
        c.hline(px0 + 1, px0 + 7, 24, yl[4])
        c.hline(px0 + 1, px0 + 7, 25, yl[2])
    # Modesty panel under center knee-well (x=12..23, y=17..21)
    c.rect(12, 17, 23, 21, pk[1])
    c.hline(12, 23, 21, pk[0])

    # Kidney/Curved 3/4 White Carrara Marble Tabletop (x=2..33, y=8..17)
    c.rrect(2, 8, 33, 17, wh[5], border=pk[0], cut=2)
    c.hline(4, 31, 9, wh[6])
    c.hline(3, 32, 10, wh[6])
    # Subtle Carrara marble veining
    c.line(6, 9, 9, 12, cw[3])
    c.line(26, 9, 29, 11, cw[3])
    # Brass edge trim along curved front lip of tabletop (y=16..17)
    c.hline(3, 32, 16, yl[4])
    c.hline(4, 31, 17, yl[2])

    # --- Manicure Tabletop Props ---
    # a) Pink Dome UV/LED Gel Nail Lamp on left (x=4..10, y=10..15)
    c.rrect(4, 10, 10, 14, pk[4], border=pk[1], cut=1)
    c.hline(5, 8, 10, pk[5])
    c.set(6, 11, wh[6])  # glossy dome specular dot
    # Glowing cyan/blue UV curing opening facing center!
    c.rect(6, 13, 9, 14, gl[1])
    c.hline(7, 9, 13, gl[6])
    c.set(8, 14, R["blue"][5])

    # b) Plush Blush-Pink Hand/Wrist Cushion & Dust Collector Grate in center (x=13..22, y=11..15)
    c.rect(15, 10, 20, 11, st[4])  # silver nail-dust collector grille
    c.set(16, 10, st[2])
    c.set(18, 10, st[2])
    # Pillowy pink hand rest cushion (x=13..22, y=12..14)
    c.rrect(13, 12, 22, 14, pk[4], border=pk[1], cut=1)
    c.hline(14, 21, 12, pk[5])
    c.set(16, 13, wh[6])
    c.set(19, 13, wh[6])

    # c) Pastel Nail Tip Swatch Fan & Acetone Dispenser on right (x=24..31, y=9..15)
    # Fan of pastel nail-art tips on brass ring
    c.set(25, 13, yl[4])  # ring
    c.set(24, 12, wh[6])
    c.set(25, 11, pk[5])
    c.set(26, 11, R["teal"][5])
    c.set(27, 12, yl[5])
    c.set(27, 13, R["orange"][5])
    # Pink pump bottle & teal buffer file
    c.rect(29, 10, 30, 13, pk[3])
    c.hline(29, 30, 9, wh[6])
    c.hline(25, 28, 14, R["teal"][4])

    # --- 3) Client Velvet Petal Chair (South/Front, x=12..23, y=19..30) ---
    # Gold 4-star legs & contact shadow (y=26..30)
    c.hline(13, 15, 30, kr[0])
    c.hline(20, 22, 30, kr[0])
    c.line(15, 26, 13, 29, yl[4])
    c.line(20, 26, 22, 29, yl[3])
    c.vline(15, 27, 29, yl[2])
    c.vline(20, 27, 29, yl[2])
    # Scalloped blush-pink velvet shell back (facing desk, seen from back-3/4, x=12..23, y=19..26)
    c.rrect(12, 19, 23, 26, pk[3], border=pk[0], cut=1)
    # Scalloped petal top edge (y=18..19)
    for sx in (13, 16, 19, 21):
        c.hline(sx, sx + 1, 19, pk[5])
    # Vertical velvet petal channel flutes
    for fx in (15, 18, 20):
        c.vline(fx, 20, 25, pk[1])
        c.vline(fx - 1, 20, 25, pk[4])
    c.hline(13, 22, 25, pk[2])

    # --- 4) Right-Side Tiered Pastel Gel-Polish Bottle Display Stand (x=35..46, y=3..29) ---
    c.hline(36, 45, 29, kr[0])  # floor shadow
    # Brass feet (y=28..29)
    c.vline(36, 27, 28, yl[3])
    c.vline(45, 27, 28, yl[3])
    # Arched white & brass boutique display rack (x=35..46, y=3..27)
    c.rrect(35, 3, 46, 27, wh[5], border=R["stone"][0], cut=2)
    # Brass arch frame rim
    c.hline(37, 44, 4, yl[4])
    c.vline(36, 5, 26, yl[4])
    c.vline(45, 5, 26, yl[3])
    # White back panel inside arch (x=37..44, y=5..21)
    c.rect(37, 5, 44, 21, wh[6])

    # 4 Stepped Tiers of Tiny Gel-Polish Bottles (each bottle: 1px white/gold brush cap + 2px color body)
    shelf_rows = [
        (6, [pk[5], pk[3], R["red"][4], R["orange"][4]]),
        (10, [yl[5], R["teal"][5], R["teal"][3], R["blue"][5]]),
        (14, [kn[4], pk[4], R["green"][5], R["blue"][3]]),
        (18, [R["red"][3], R["orange"][5], yl[4], pk[5]]),
    ]
    for sy, bottles in shelf_rows:
        for i, bcol in enumerate(bottles):
            bx = 37 + i * 2
            c.set(bx, sy, wh[4] if i % 2 == 0 else yl[4])  # tiny brush cap
            c.rect(bx, sy + 1, bx + 1, sy + 2, bcol)       # gel-polish glass bottle
            c.set(bx, sy + 1, wh[6])                       # glossy glass highlight
        c.hline(37, 44, sy + 3, cw[3])                     # clear acrylic/brass shelf lip

    # Lower blush-pink storage drawer cabinet (x=37..44, y=22..26)
    c.rect(37, 22, 44, 26, pk[4])
    c.hline(37, 44, 22, wh[6])
    c.hline(37, 44, 26, pk[2])
    c.hline(40, 41, 24, yl[5])  # brass drawer pull

    return c.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("kr2-boardgame-shelf.png", (48, 32), gen_boardgame_shelf),
        ("kr2-boardgame-table.png", (48, 32), gen_boardgame_table),
        ("kr2-escape-puzzle-wall.png", (48, 48), gen_escape_puzzle_wall),
        ("kr2-salon-mirror-station.png", (48, 48), gen_salon_mirror_station),
        ("kr2-salon-shampoo-bed.png", (32, 48), gen_salon_shampoo_bed),
        ("kr2-nail-bar-station.png", (48, 32), gen_nail_bar_station),
    ]

    print(
        f"{'Sprite':<30} {'Dim':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Blk':>4} {'Status':<6} {'SHA256[:12]'}"
    )
    print("-" * 92)

    all_ok = True
    for filename, expected_dim, builder in specs:
        im = builder()
        assert im.size == expected_dim, f"{filename}: expected {expected_dim}, got {im.size}"
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            all_ok = False
        print(
            f"{filename:<30} {f'{rep.width}x{rep.height}':<8} {rep.opaque_pixels:>7} "
            f"{rep.unique_colors:>7} {rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>4} {status:<6} {rep.pixel_sha256[:12]}"
        )
        if rep.errors:
            for err in rep.errors:
                print(f"  ERROR: {err}")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
