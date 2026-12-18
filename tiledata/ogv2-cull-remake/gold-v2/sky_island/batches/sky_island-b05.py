#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for sky_island-b05 (10 items).

Every sprite is individually hand-authored with bespoke non-boxy geometry,
clear 3/4 orthographic top-down depth (visible top planes / elliptical caps /
northern basin inner walls, upper-left directional sunlight, material-keyed
dark contours, grounded bottom-right contact shadows), and luminous celestial
sky-island materials (carved alabaster & ivory marble, gilded sun-brass
filigree, glowing cyan aether crystals, royal sapphire temple textiles,
mossy sky-crag boulders, aerial cliff roots, and flowering silver-jade flora).

Strictly uses colors from sky-island.json (pv=0), binary alpha 0/255 (av=0),
and zero pure black #000000 (pure_black=0).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sky-island.json"
OUT_DIR = Path(__file__).resolve().parent / "sky_island-b05_out"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps()
T = (0, 0, 0, 0)


class Canvas:
    """Bounds-safe RGBA pixel canvas locked strictly to sky-island palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [T for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and c != T:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return T

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h and c != T:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and c != T:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def row_pixels(
        self, y: int, x0: int, cols: list[tuple[int, int, int, int]]
    ) -> None:
        for i, col in enumerate(cols):
            if col != T:
                self.px(x0 + i, y, col)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. si-lamppost (16x32) — Celestial Swan-Neck Winged Aether Lamppost
# ---------------------------------------------------------------------------
def draw_lamppost() -> None:
    c = Canvas(16, 32)
    white = R["white"]
    stone = R["stone"]
    brass = R["orange"]
    gold = R["yellow"]
    cha = R["cha"]
    glass = R["glass"]
    teal = R["teal"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow under pedestal + lantern projection
    c.hline(3, 11, 29, kuro[1])
    c.hline(2, 13, 30, kuro[0])
    c.hline(5, 12, 31, kuro[0])

    # Stepped octagonal alabaster marble pedestal (x=1..9, y=21..29)
    # 3/4 elliptical marble cap (y=21..23, 3px deep)
    c.row_pixels(21, 3, [stone[1], white[5], white[6], white[4], stone[1]])
    c.row_pixels(22, 2, [stone[1], white[6], white[6], white[5], white[3], glass[6], stone[0]])
    c.row_pixels(23, 2, [stone[1], white[5], white[4], white[3], white[2], stone[1], stone[0]])
    # Gilded brass collar band (y=24)
    c.row_pixels(24, 2, [cha[1], gold[5], brass[5], brass[4], brass[3], cha[2], stone[0]])
    # Fluted alabaster pedestal drum (y=25..27)
    for y in (25, 26, 27):
        c.row_pixels(y, 2, [stone[1], white[5], white[6], white[4], white[3], stone[2], stone[0]])
    # Wide plinth foot (y=28..29)
    c.row_pixels(28, 1, [stone[1], white[5], white[6], white[5], white[4], white[3], white[2], stone[2], stone[0]])
    c.row_pixels(29, 2, [stone[0], stone[2], stone[3], stone[2], stone[1], stone[1], stone[0]])

    # Slender gilded brass lamppost shaft (x=4..6, y=5..20)
    for y in range(5, 21):
        c.row_pixels(y, 4, [cha[1], brass[5] if y % 5 != 0 else gold[5], cha[3]])
    # Decorative mid-shaft brass winglet ring (y=14..15)
    c.row_pixels(14, 3, [gold[4], gold[5], brass[5], brass[4], cha[2]])
    c.row_pixels(15, 3, [cha[2], brass[4], brass[3], cha[2], cha[1]])

    # Clean graceful swan-neck gilded scroll arm arching right (y=1..5, x=4..12)
    c.row_pixels(1, 6, [cha[2], gold[5], brass[5], brass[4], cha[2]])
    c.row_pixels(2, 5, [gold[5], brass[5], cha[2], T, brass[5], brass[4], cha[1]])
    c.row_pixels(3, 4, [gold[5], brass[5], cha[3], T, T, T, brass[5], cha[2]])
    c.row_pixels(4, 4, [cha[1], gold[5], cha[3], T, T, T, cha[2], brass[4]])
    c.row_pixels(5, 11, [gold[5], cha[2]])

    # Carved alabaster wing finial flourishing off the upper-left pole shoulder (x=2..4, y=2..4)
    c.row_pixels(2, 2, [white[6], white[5], gold[4]])
    c.row_pixels(3, 2, [white[4], stone[3]])

    # Suspended 3/4 hexagonal glowing aether-crystal lantern (x=8..14, y=6..15)
    # 3/4 stepped domed brass lantern hood (y=6..8)
    c.row_pixels(6, 10, [cha[2], gold[5], brass[4], cha[1]])
    c.row_pixels(7, 9, [cha[2], gold[5], brass[5], brass[4], brass[3], cha[1]])
    c.row_pixels(8, 8, [cha[1], gold[5], brass[5], brass[4], brass[3], brass[2], cha[2], cha[0]])
    # Luminous cyan-aether glass chamber with central dark-brass mullion accent (y=9..12)
    c.row_pixels(9, 9, [glass[2], glass[6], white[6], cha[3], glass[5], glass[1]])
    c.row_pixels(10, 9, [glass[2], white[6], glass[6], cha[2], teal[5], glass[1]])
    c.row_pixels(11, 9, [glass[2], glass[6], white[6], cha[2], glass[4], glass[1]])
    c.row_pixels(12, 9, [glass[1], glass[5], glass[5], cha[2], glass[3], glass[0]])
    # Lower gilded basin & drop finial (y=13..15)
    c.row_pixels(13, 9, [cha[1], gold[5], brass[5], brass[4], brass[2], cha[0]])
    c.row_pixels(14, 10, [cha[1], brass[4], brass[3], cha[0]])
    c.row_pixels(15, 11, [cha[2], cha[0]])

    c.save("si-lamppost")


# ---------------------------------------------------------------------------
# 2. si-offering (16x16) — Sanctuary Gilded Alabaster & Sapphire Offering Coffer
# ---------------------------------------------------------------------------
def draw_offering() -> None:
    c = Canvas(16, 16)
    white = R["white"]
    stone = R["stone"]
    brass = R["orange"]
    gold = R["yellow"]
    cha = R["cha"]
    navy = R["navy"]
    blue = R["blue"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(3, 14, 14, kuro[1])
    c.hline(2, 14, 15, kuro[0])

    # Class A 3/4 offering coffer: 5px deep 3/4 top lid plane (y=2..6)
    # Continuous dark horizontal coin-offering slit (x=5..10, y=4) rimmed in gold bezel!
    c.row_pixels(
        2,
        2,
        [cha[1], gold[5], brass[4], brass[4], brass[4], brass[4], brass[4], brass[4], brass[3], brass[3], gold[4], cha[1]],
    )
    c.row_pixels(
        3,
        1,
        [cha[1], gold[5], white[6], blue[4], gold[5], gold[5], gold[5], gold[4], gold[4], gold[4], blue[3], white[4], brass[4], cha[0]],
    )
    # Uninterrupted 6px dark coin slot (x=5..10) so it reads unmistakably as a coffer slit
    c.row_pixels(
        4,
        1,
        [cha[1], brass[5], white[5], gold[5], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], gold[4], white[3], brass[3], cha[0]],
    )
    c.row_pixels(
        5,
        1,
        [cha[1], brass[4], white[5], blue[3], gold[4], brass[4], brass[4], brass[4], brass[3], gold[3], blue[2], white[3], brass[3], cha[0]],
    )
    # 1px bright front bevel edge of overhanging lid (y=6)
    c.row_pixels(
        6,
        1,
        [cha[1], gold[5], gold[5], brass[5], brass[5], gold[5], gold[5], brass[5], brass[4], brass[4], brass[4], brass[3], brass[3], cha[0]],
    )
    # 1px under-lid eave shadow (y=7)
    c.row_pixels(
        7,
        2,
        [navy[0], cha[1], navy[1], navy[1], cha[1], cha[2], cha[2], cha[1], navy[0], navy[0], cha[0], navy[0]],
    )

    # South vertical front face (y=8..11): Alabaster pilasters, sapphire enamel & cyan sun-clasp
    c.row_pixels(
        8,
        2,
        [stone[1], white[5], blue[3], navy[3], gold[5], glass[6], white[6], brass[4], navy[2], blue[2], white[3], stone[0]],
    )
    c.row_pixels(
        9,
        2,
        [stone[1], white[5], blue[4], navy[3], brass[5], glass[5], glass[6], brass[3], navy[2], blue[2], white[3], stone[0]],
    )
    c.row_pixels(
        10,
        2,
        [stone[1], white[4], blue[3], navy[2], cha[2], gold[5], brass[4], cha[1], navy[1], blue[1], white[2], stone[0]],
    )
    c.row_pixels(
        11,
        2,
        [stone[1], white[4], white[5], blue[2], blue[2], brass[4], brass[3], blue[1], blue[1], white[3], white[2], stone[0]],
    )
    # Stepped gilded base plinth & carved bracket feet (y=12..14)
    c.row_pixels(
        12,
        1,
        [cha[1], gold[5], brass[5], brass[4], brass[4], brass[4], brass[4], brass[3], brass[3], brass[3], brass[2], brass[3], cha[2], cha[0]],
    )
    c.row_pixels(
        13,
        1,
        [cha[1], gold[5], brass[4], cha[1], kuro[1], kuro[1], kuro[1], kuro[1], kuro[1], kuro[1], cha[1], brass[3], brass[2], cha[0]],
    )
    c.px(2, 14, cha[1])
    c.px(13, 14, cha[0])

    c.save("si-offering")


# ---------------------------------------------------------------------------
# 3. si-plant (16x16) — Celestial Potted Silver-Jade Fern & Sky-Lily Urn
# ---------------------------------------------------------------------------
def draw_plant() -> None:
    c = Canvas(16, 16)
    white = R["white"]
    stone = R["stone"]
    brass = R["orange"]
    gold = R["yellow"]
    cha = R["cha"]
    fol = R["foliage"]
    teal = R["teal"]
    pink = R["pink"]
    soil = R["soil"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(5, 12, 14, kuro[1])
    c.hline(4, 13, 15, kuro[0])

    # Fluted alabaster & gilded-rim urn pot (y=8..14, x=3..12)
    c.row_pixels(8, 4, [stone[2], white[5], soil[1], soil[2], soil[1], soil[0], white[3], stone[1]])
    c.row_pixels(9, 3, [stone[1], white[6], white[5], gold[5], brass[5], brass[4], brass[3], white[3], stone[2], stone[0]])
    c.row_pixels(10, 4, [stone[1], white[6], white[5], white[5], white[4], white[3], stone[2], stone[0]])
    c.row_pixels(11, 4, [stone[1], white[5], white[6], white[4], white[3], white[2], stone[1], stone[0]])
    c.row_pixels(12, 5, [stone[1], white[5], white[4], white[3], stone[2], stone[0]])
    c.row_pixels(13, 4, [stone[1], gold[4], brass[4], brass[3], brass[2], cha[2], stone[1], stone[0]])
    c.row_pixels(14, 5, [stone[1], white[4], white[3], stone[2], stone[1], stone[0]])

    # Sculptural arching fronds with distinct pointed leaf silhouettes & 2 sky-lilies
    c.row_pixels(1, 6, [white[6], pink[5], T, fol[5], fol[4]])
    c.row_pixels(2, 2, [fol[5], fol[6], T, pink[5], gold[5], white[6], fol[5], fol[6], teal[5], T, fol[4]])
    c.row_pixels(3, 1, [fol[4], fol[6], fol[5], fol[4], pink[4], fol[5], fol[4], teal[5], fol[4], fol[3], fol[5], fol[3]])
    c.row_pixels(4, 1, [fol[2], T, fol[5], fol[6], fol[4], fol[3], fol[5], fol[3], white[6], pink[5], fol[4], fol[3], fol[2]])
    c.row_pixels(5, 2, [fol[4], fol[5], fol[3], fol[4], fol[6], fol[5], fol[2], pink[4], gold[5], white[5], fol[3], fol[2], fol[1]])
    c.row_pixels(6, 1, [fol[3], fol[5], fol[3], fol[2], fol[4], fol[5], fol[4], fol[3], fol[4], fol[3], fol[2], T, fol[2], fol[0]])
    c.row_pixels(7, 1, [fol[1], fol[2], T, fol[2], fol[5], fol[6], fol[3], fol[2], fol[3], fol[4], fol[2], T, fol[1]])
    # Front-draping leaf overlapping the urn rim for 3/4 depth
    c.px(6, 8, fol[5])
    c.px(7, 8, fol[6])
    c.px(8, 8, fol[3])
    c.px(7, 9, fol[4])

    c.save("si-plant")


# ---------------------------------------------------------------------------
# 4. si-pond (48x32) — Celestial Sanctuary Spring Pond (3x2)
# ---------------------------------------------------------------------------
def draw_pond() -> None:
    c = Canvas(48, 32)
    white = R["white"]
    cool = R["coolwhite"]
    stone = R["stone"]
    moss = R["moss"]
    fol = R["foliage"]
    glass = R["glass"]
    teal = R["teal"]
    blue = R["blue"]
    pink = R["pink"]
    gold = R["yellow"]
    brass = R["orange"]
    cha = R["cha"]
    kuro = R["kuro"]

    def pond_field(x: float, y: float) -> float:
        d1 = ((x - 19.5) / 14.8) ** 2 + ((y - 16.5) / 8.8) ** 2
        d2 = ((x - 32.0) / 11.2) ** 2 + ((y - 17.2) / 7.8) ** 2
        k = 0.28
        h = max(k - abs(d1 - d2), 0.0) / k
        u = min(d1, d2) - h * h * k * 0.25
        return u + 0.035 * math.sin(x * 0.42 + y * 0.25)

    # 1) Clean grounded bottom-right contact shadow beneath the stone curb
    for y in range(13, 31):
        for x in range(4, 46):
            f_here = pond_field(x, y)
            f_sh = pond_field(x - 1.4, y - 1.8)
            if f_here > 1.38 and f_sh <= 1.38 and y >= 16:
                c.px(x, y, kuro[0] if y >= 26 else kuro[1])

    # 2) Hand-placed overlapping coping boulder centers around the perimeter for natural block masonry
    boulders = [
        # (bx, by, rx, ry, mossy)
        (8.0, 12.0, 3.8, 2.8, False),
        (6.0, 16.8, 3.5, 3.0, True),
        (7.8, 21.5, 4.0, 2.8, False),
        (13.2, 24.5, 4.6, 2.7, False),
        (20.0, 25.6, 4.8, 2.6, True),
        (27.0, 25.2, 4.5, 2.6, False),
        (33.8, 24.6, 4.6, 2.7, False),
        (39.6, 22.0, 4.0, 2.9, True),
        (42.0, 17.2, 3.4, 3.0, False),
        (39.5, 12.5, 4.0, 2.7, False),
        (33.5, 9.8, 4.6, 2.4, True),
        (26.5, 8.8, 4.8, 2.3, False),
        (19.5, 8.4, 4.8, 2.4, True),
    ]

    # Base outer stone curb ring + 3/4 south vertical stone faces
    for y in range(5, 30):
        for x in range(2, 46):
            f = pond_field(x, y)
            if 0.84 <= f <= 1.40:
                # Find closest boulder center to carve natural rounded mortar seams
                dists = sorted(
                    (((x - bx) / brx) ** 2 + ((y - by) / bry) ** 2, idx, mossy)
                    for idx, (bx, by, brx, bry, mossy) in enumerate(boulders)
                )
                d_min, b_idx, is_mossy = dists[0]
                d_second = dists[1][0]
                is_seam = abs(math.sqrt(d_second) - math.sqrt(d_min)) < 0.14

                is_outer = f > 1.30
                is_south_front = y >= 23 and f > 1.12

                if is_outer:
                    c.px(x, y, stone[0] if (y > 19 or x > 32) else stone[1])
                elif is_seam:
                    c.px(x, y, stone[1] if is_south_front else stone[2])
                elif is_south_front:
                    # 3/4 vertical front face of southern alabaster boulders
                    c.px(x, y, stone[1] if y >= 27 else (stone[3] if x < 25 else stone[2]))
                else:
                    # 3/4 sunlit top face of coping boulders
                    if is_mossy and d_min < 0.72 and ((x + y) % 4 != 0):
                        c.px(x, y, fol[5] if (x < 24 and y < 18) else moss[4])
                    elif x < 23 and y < 18:
                        c.px(x, y, white[6] if d_min < 0.35 else white[5])
                    elif x < 35 and y < 23:
                        c.px(x, y, white[5] if d_min < 0.38 else cool[4])
                    else:
                        c.px(x, y, cool[4] if d_min < 0.4 else stone[4])

    # 3) Interior basin: 4px 3/4 northern inner stone wall + shimmering sky-aether water
    for y in range(6, 26):
        for x in range(5, 43):
            f = pond_field(x, y)
            if f < 0.84:
                f_up1 = pond_field(x, y - 1)
                f_up2 = pond_field(x, y - 2)
                f_up3 = pond_field(x, y - 3)
                f_up4 = pond_field(x, y - 4)

                if f_up1 >= 0.84:
                    c.px(x, y, stone[1])
                elif f_up2 >= 0.84:
                    c.px(x, y, stone[3] if x < 28 else stone[2])
                elif f_up3 >= 0.84:
                    c.px(x, y, glass[6] if (x % 4 != 0) else white[6])
                elif f_up4 >= 0.84:
                    c.px(x, y, glass[3] if x < 26 else glass[2])
                else:
                    if f < 0.30:
                        col = blue[2] if (x + y) % 7 == 0 else glass[2]
                    elif f < 0.56:
                        col = glass[3] if y < 18 else teal[2]
                    else:
                        col = teal[3] if x < 28 else glass[3]
                    c.px(x, y, col)

    # 4) Upper-left carved alabaster & gilded lotus spring spout pouring water (x=8..16, y=3..13)
    c.row_pixels(3, 10, [stone[1], moss[4], fol[5], white[5], stone[2]])
    c.row_pixels(4, 8, [stone[1], white[5], white[6], moss[4], moss[3], white[4], stone[2], stone[0]])
    c.row_pixels(5, 8, [stone[1], white[6], white[5], white[4], stone[3], stone[2], stone[1], stone[0]])
    c.row_pixels(6, 9, [stone[1], white[4], gold[5], brass[5], brass[4], cha[2], stone[1]])
    c.row_pixels(7, 10, [stone[1], gold[5], white[6], glass[6], brass[4], cha[2]])
    c.row_pixels(8, 11, [brass[3], white[6], glass[6], glass[5]])
    c.row_pixels(9, 12, [white[6], glass[6], white[5]])
    c.row_pixels(10, 12, [glass[6], white[6], glass[5]])
    c.row_pixels(11, 11, [glass[5], white[6], white[6], glass[6]])
    c.row_pixels(12, 10, [white[6], glass[5], glass[6], white[6], glass[5], white[6]])
    c.row_pixels(13, 9, [glass[5], T, white[6], glass[4], glass[4], white[6], T, glass[5]])

    # 5) Submerged glowing cyan aether crystal cluster in center basin (x=21..24, y=17..19)
    c.row_pixels(17, 22, [glass[5], white[6]])
    c.row_pixels(18, 21, [glass[4], glass[6], teal[5], glass[4]])
    c.row_pixels(19, 22, [teal[3], glass[5]])

    # 6) Crisp horizontal water-shimmer ripples
    c.hline(17, 21, 14, glass[5])
    c.hline(26, 30, 15, glass[5])
    c.px(28, 15, white[6])
    c.hline(14, 18, 20, teal[4])
    c.hline(23, 27, 21, glass[5])

    # 7) Floating jade lily pads & blooming celestial sky-lotus
    c.row_pixels(16, 32, [fol[4], white[6], pink[5], fol[3]])
    c.row_pixels(17, 31, [fol[5], pink[5], gold[5], white[6], fol[4], fol[2]])
    c.row_pixels(18, 32, [fol[3], fol[4], fol[3], fol[1]])

    c.row_pixels(18, 15, [fol[5], fol[6], fol[4], fol[3]])
    c.row_pixels(19, 16, [fol[3], fol[4], fol[2]])

    c.save("si-pond")


# ---------------------------------------------------------------------------
# 5. si-rock-big (32x32) — Monolithic Angular Mossy Sky-Crag Boulder (2x2)
# ---------------------------------------------------------------------------
def draw_rock_big() -> None:
    c = Canvas(32, 32)
    white = R["white"]
    cool = R["coolwhite"]
    stone = R["stone"]
    kawara = R["kawara"]
    moss = R["moss"]
    fol = R["foliage"]
    glass = R["glass"]
    teal = R["teal"]
    pink = R["pink"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow under wide irregular monolith base
    c.hline(5, 29, 27, kuro[1])
    c.hline(3, 30, 28, kuro[0])
    c.hline(7, 28, 29, kuro[0])

    # Unified asymmetric polygonal crag silhouette (one cohesive monolith, wider at base, angular stepped skyline)
    spans: dict[int, tuple[int, int]] = {
        5: (10, 15),
        6: (8, 18),
        7: (7, 20),
        8: (6, 22),
        9: (6, 23),
        10: (5, 24),
        11: (5, 26),
        12: (4, 27),
        13: (4, 28),
        14: (3, 28),
        15: (3, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 30),
        19: (2, 30),
        20: (2, 30),
        21: (1, 30),
        22: (1, 30),
        23: (2, 29),
        24: (2, 29),
        25: (3, 28),
        26: (5, 26),
        27: (8, 22),
    }

    # Sculpt cohesive chiseled 3/4 rock planes via value shifts (NO interior black dividers)
    for y, (xl, xr) in spans.items():
        prev_s = spans.get(y - 1, (99, -1))
        next_s = spans.get(y + 1, (99, -1))
        for x in range(xl, xr + 1):
            is_top_out = y == 5 or x < prev_s[0] or x > prev_s[1]
            is_bot_out = y == 27 or x < next_s[0] or x > next_s[1]
            if is_bot_out or x == xr:
                c.px(x, y, stone[0])
                continue
            if is_top_out or x == xl:
                c.px(x, y, stone[2] if (x < 19 and y < 18) else stone[1])
                continue

            # Polygonal 3/4 top table boundary:
            # Left/center main table sits at y <= 11 + (x - 6)//5, stepping down on right ledge to y <= 15
            top_brow_y = (11 + (x - 6) // 4) if x <= 19 else (14 + (x - 20) // 4)

            # Diagonal primary ridge separating sunlit SW cliff facets from shaded SE cliff facets
            main_ridge_x = 16 - (y - 12) // 4
            # Secondary lower-left facet step
            left_facet_y = 18 + (x - 3) // 3

            if y < top_brow_y:
                # 3/4 sunlit top rock table
                c.px(x, y, cool[5] if x < 16 else cool[4])
            elif y == top_brow_y:
                # Sharp chiseled front brow of 3/4 rock shelf
                c.px(x, y, white[5] if x < 16 else cool[4])
            elif x < main_ridge_x:
                # Sunlit south-west vertical/angled stone facets
                if y == left_facet_y and x < 12:
                    # Crisp stepped ledge highlight on lower-left rock face
                    c.px(x, y, cool[5])
                elif y > 24:
                    c.px(x, y, stone[3])
                elif x < 8 and y < left_facet_y:
                    c.px(x, y, cool[4])
                else:
                    c.px(x, y, stone[4] if (x + y) % 7 != 0 else cool[3])
            elif x == main_ridge_x:
                # Crisp chiseled vertical ridge edge (value shift, not black line)
                c.px(x, y, stone[3] if y < 21 else stone[2])
            else:
                # Shaded south-east cliff planes
                east_ridge_x = 23 + (y - 15) // 4
                if x < east_ridge_x:
                    c.px(x, y, stone[2] if y < 23 else stone[1])
                else:
                    c.px(x, y, stone[1] if y < 22 else kawara[1])

    # Short chiseled diagonal rock cracks for authentic crag grit
    c.row_pixels(15, 11, [stone[2], stone[3]])
    c.row_pixels(16, 12, [stone[1], stone[2]])
    c.row_pixels(19, 21, [stone[1], kawara[1]])
    c.row_pixels(20, 22, [stone[0], stone[1]])
    c.row_pixels(22, 7, [stone[2], stone[2], stone[3]])

    # Cohesive organic sky-moss mantle blanketing the upper 3/4 crown & spilling down onto the right shelf
    moss_rows = [
        (5, 10, [moss[3], fol[5], fol[6], moss[5], fol[4]]),
        (6, 9, [moss[3], fol[5], fol[6], fol[6], white[6], pink[5], fol[5], moss[4], moss[3]]),
        (7, 7, [moss[3], fol[4], fol[6], fol[5], pink[4], fol[5], fol[5], fol[4], moss[4], fol[3], moss[2]]),
        (8, 7, [fol[2], fol[4], fol[5], fol[4], fol[3], fol[4], fol[5], fol[5], fol[4], moss[3], fol[3], moss[2]]),
        (9, 8, [fol[2], fol[3], fol[3], T, T, fol[3], fol[4], fol[5], fol[4], fol[3], moss[3], moss[2]]),
        (10, 15, [fol[2], fol[4], fol[5], white[6], fol[4], moss[4], fol[3], moss[2]]),
        (11, 17, [fol[2], fol[3], fol[5], fol[4], fol[4], fol[3], moss[3], fol[2]]),
        (12, 19, [fol[2], fol[3], fol[4], fol[3], fol[2], moss[2]]),
        (13, 21, [fol[1], fol[3], fol[2]]),
    ]
    for y, x0, cols in moss_rows:
        c.row_pixels(y, x0, cols)

    # Small mossy cushion on lower-left stepped ledge (y=17..19, x=3..8)
    c.row_pixels(17, 4, [moss[4], fol[5], fol[4]])
    c.row_pixels(18, 3, [fol[3], fol[5], fol[4], fol[3], moss[2]])
    c.row_pixels(19, 4, [fol[2], fol[3]])

    # Glowing cyan aether-crystal cluster emerging from the central-right rock cleft (x=15..20, y=16..22)
    c.row_pixels(16, 17, [glass[5], white[6]])
    c.row_pixels(17, 16, [glass[4], white[6], glass[6], glass[3]])
    c.row_pixels(18, 15, [glass[5], glass[6], teal[5], glass[5], glass[3]])
    c.row_pixels(19, 15, [glass[3], white[6], glass[5], teal[4], glass[2]])
    c.row_pixels(20, 16, [glass[4], glass[5], glass[3]])
    c.row_pixels(21, 17, [glass[2], glass[4]])

    # Base moss tufts hugging bottom rock crevices
    c.row_pixels(25, 12, [fol[2], fol[4], fol[5], fol[3], moss[2]])
    c.row_pixels(26, 11, [fol[1], fol[3], fol[4], fol[2], fol[1]])

    c.save("si-rock-big")


# ---------------------------------------------------------------------------
# 6. si-rock-small (16x16) — Small Angular Sky-Stone Cluster with Moss & Glint
# ---------------------------------------------------------------------------
def draw_rock_small() -> None:
    c = Canvas(16, 16)
    white = R["white"]
    cool = R["coolwhite"]
    stone = R["stone"]
    moss = R["moss"]
    fol = R["foliage"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(3, 14, 13, kuro[1])
    c.hline(2, 14, 14, kuro[0])

    # Angular main sky-stone (wider at base than crown!) + smaller lower-right stone wedge
    c.row_pixels(4, 5, [stone[2], cool[5], white[5], fol[5], moss[3]])
    c.row_pixels(5, 4, [stone[2], white[5], cool[5], fol[6], fol[5], fol[4], stone[1]])
    c.row_pixels(6, 3, [stone[2], white[5], cool[4], cool[4], fol[4], fol[3], stone[3], stone[1]])
    c.row_pixels(7, 2, [stone[1], cool[5], cool[4], stone[4], stone[3], fol[2], stone[2], stone[2], stone[1]])
    # Chiseled vertical facets + small cyan crystal glint + wider lower-right companion wedge
    c.row_pixels(8, 2, [stone[1], stone[4], stone[4], stone[3], stone[2], glass[6], stone[2], cool[4], stone[3], stone[1]])
    c.row_pixels(9, 1, [stone[1], stone[4], stone[4], stone[3], stone[2], glass[5], white[6], stone[1], cool[4], stone[4], stone[2], stone[0]])
    c.row_pixels(10, 1, [stone[1], stone[3], stone[3], stone[3], stone[2], stone[1], stone[2], stone[1], stone[3], stone[3], stone[2], stone[1], stone[0]])
    c.row_pixels(11, 2, [stone[0], stone[3], stone[2], stone[2], stone[1], stone[1], stone[0], stone[2], stone[2], stone[1], stone[1], stone[0]])
    c.row_pixels(12, 3, [stone[0], stone[1], stone[1], stone[0], stone[0], stone[1], stone[1], stone[1], stone[0]])

    c.save("si-rock-small")


# ---------------------------------------------------------------------------
# 7. si-roots-hang (16x32) — Hanging Cliff-Underside Roots & Trapped Aether Shard
# ---------------------------------------------------------------------------
def draw_roots_hang() -> None:
    c = Canvas(16, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    darkw = R["darkwood"]
    soil = R["soil"]
    stone = R["stone"]
    white = R["white"]
    moss = R["moss"]
    fol = R["foliage"]
    glass = R["glass"]
    teal = R["teal"]

    # Broad cliff-underside root collar with clinging sky-stone & mossy earth clods (y=0..5, x=1..14)
    c.row_pixels(0, 1, [stone[1], stone[3], soil[2], wood[3], cedar[4], wood[3], soil[2], stone[3], white[4], stone[2], soil[2], wood[3], stone[2], stone[1]])
    c.row_pixels(1, 1, [stone[1], white[4], stone[3], cedar[4], cedar[5], wood[4], soil[2], stone[3], stone[2], wood[4], cedar[4], wood[3], stone[1], darkw[1]])
    c.row_pixels(2, 2, [stone[1], moss[3], cedar[4], cedar[5], wood[4], wood[2], stone[1], wood[3], cedar[4], wood[3], fol[3], darkw[1]])
    c.row_pixels(3, 2, [fol[2], moss[4], wood[3], cedar[4], wood[3], darkw[1], wood[2], cedar[4], wood[3], wood[2], fol[2]])
    c.row_pixels(4, 3, [wood[2], cedar[4], wood[4], cedar[4], wood[3], darkw[1], cedar[4], wood[3], darkw[1]])
    c.row_pixels(5, 3, [wood[1], cedar[4], wood[2], cedar[5], cedar[4], wood[3], wood[2], wood[3], wood[1]])

    # Left secondary aerial root (x=2..5, y=6..21)
    left_pts = [
        (6, 3, [wood[2], cedar[4], wood[1]]),
        (7, 2, [wood[2], cedar[4], wood[2]]),
        (8, 2, [cedar[4], wood[3], darkw[1]]),
        (9, 2, [wood[2], cedar[4], wood[1]]),
        (10, 3, [cedar[4], wood[3], darkw[1]]),
        (11, 3, [wood[2], cedar[3], wood[1]]),
        (12, 2, [wood[2], cedar[4], wood[1]]),
        (13, 2, [cedar[3], wood[2]]),
        (14, 2, [wood[3], darkw[1]]),
        (15, 3, [wood[3], darkw[1]]),
        (16, 3, [wood[2], darkw[1]]),
        (17, 2, [wood[3], wood[1]]),
        (18, 2, [wood[2]]),
        (19, 3, [wood[2]]),
        (20, 3, [wood[1]]),
    ]
    for y, x0, cols in left_pts:
        c.row_pixels(y, x0, cols)

    # Primary central gnarled root trunk winding down to y=30 + trapped glowing aether crystal!
    main_pts = [
        (6, 6, [cedar[5], cedar[4], wood[3], darkw[1]]),
        (7, 6, [cedar[4], wood[4], wood[2], darkw[1]]),
        (8, 7, [cedar[5], cedar[4], wood[3], darkw[1]]),
        (9, 7, [wood[2], cedar[5], wood[4], wood[2]]),
        (10, 6, [cedar[4], cedar[5], wood[3], darkw[1]]),
        (11, 6, [cedar[5], wood[4], wood[2], T, wood[2], cedar[4], wood[1]]),
        (12, 5, [wood[2], cedar[4], wood[2], glass[4], white[6], cedar[4], wood[2], darkw[1]]),
        (13, 5, [cedar[4], wood[3], glass[5], white[6], glass[6], teal[4], wood[3], darkw[1]]),
        (14, 5, [wood[2], cedar[4], glass[4], glass[6], teal[5], glass[3], cedar[3], wood[1]]),
        (15, 6, [cedar[4], wood[3], glass[3], glass[5], wood[3], wood[2], darkw[1]]),
        (16, 6, [wood[2], cedar[5], cedar[4], wood[3], cedar[3], wood[1]]),
        (17, 7, [cedar[4], wood[4], wood[2], darkw[1], wood[2], darkw[1]]),
        (18, 7, [cedar[5], wood[3], darkw[1], T, wood[2], darkw[1]]),
        (19, 6, [wood[2], cedar[4], wood[3], darkw[1], T, wood[2]]),
        (20, 6, [cedar[4], wood[3], darkw[1], T, T, wood[1]]),
        (21, 7, [cedar[4], wood[3], darkw[1], T, wood[1]]),
        (22, 7, [wood[2], cedar[4], wood[2]]),
        (23, 8, [cedar[4], wood[3], darkw[1]]),
        (24, 7, [cedar[4], wood[3], darkw[1]]),
        (25, 7, [wood[3], wood[2]]),
        (26, 8, [cedar[3], wood[1]]),
        (27, 8, [wood[3], darkw[1]]),
        (28, 7, [wood[2], darkw[1]]),
        (29, 7, [wood[2]]),
        (30, 8, [wood[1]]),
    ]
    for y, x0, cols in main_pts:
        c.row_pixels(y, x0, cols)

    # Right outer root strand feeding into the crystal cradle
    c.row_pixels(6, 10, [cedar[4], wood[3], darkw[1]])
    c.row_pixels(7, 11, [cedar[4], wood[3], darkw[1]])
    c.row_pixels(8, 11, [wood[2], cedar[4], wood[1]])
    c.row_pixels(9, 11, [cedar[4], wood[3], darkw[1]])
    c.row_pixels(10, 10, [cedar[4], wood[3], darkw[1]])

    # Sprouting silver-jade aerial leaf tufts
    c.row_pixels(9, 5, [fol[5], fol[3]])
    c.row_pixels(10, 4, [fol[6], fol[4]])
    c.row_pixels(17, 12, [fol[4], fol[5]])
    c.row_pixels(18, 13, [fol[3]])
    c.row_pixels(23, 6, [fol[5], fol[3]])

    c.save("si-roots-hang")


# ---------------------------------------------------------------------------
# 8. si-rug (32x32) — Round Celestial Star-Compass Sanctuary Rug (2x2)
# ---------------------------------------------------------------------------
def draw_rug() -> None:
    c = Canvas(32, 32)
    navy = R["navy"]
    blue = R["blue"]
    cream = R["cream"]
    gold = R["yellow"]
    brass = R["orange"]
    cha = R["cha"]
    glass = R["glass"]
    white = R["white"]
    kuro = R["kuro"]

    # Crisp 3/4 foreshortened elliptical medallion rug (clean braided rim, zero noisy stray dots)
    cx, cy = 15.5, 15.5
    rx, ry = 14.2, 12.2

    for y in range(2, 30):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.hypot(dx, dy)
            if d > 1.00:
                continue

            # Outer 1px woven dark binding rim
            if d >= 0.92:
                if y >= 19:
                    c.px(x, y, navy[0] if d >= 0.96 else cha[2])
                else:
                    c.px(x, y, cha[3] if x < 16 else cha[2])
                continue

            # Burnished gold & alabaster braided border ring (0.74 <= d < 0.92)
            if d >= 0.74:
                ang = math.atan2(dy, dx)
                bead = int(((ang + math.pi) / (2 * math.pi)) * 24) % 2 == 0
                if 0.80 <= d <= 0.86:
                    c.px(x, y, cream[5] if bead else gold[4])
                else:
                    c.px(x, y, gold[4] if (x + y < 32) else gold[3])
                continue

            # Inner thin dark-sapphire separator ring (0.67 <= d < 0.74)
            if d >= 0.67:
                c.px(x, y, navy[1])
                continue

            # Calm royal sapphire wool field
            weave = (x * 3 + y * 5) % 7 == 0
            if (x - cx) + (y - cy) < -4:
                c.px(x, y, blue[3] if not weave else blue[4])
            elif (x - cx) + (y - cy) < 5:
                c.px(x, y, navy[3] if not weave else blue[3])
            else:
                c.px(x, y, navy[2] if not weave else navy[3])

            # Subtle inner azure compass circle
            px_dx = x - cx
            px_dy = (y - cy) * (rx / ry)
            r_plane = math.hypot(px_dx, px_dy)
            if 5.2 <= r_plane <= 6.1:
                c.px(x, y, blue[4])

    # Hand-authored razor-sharp symmetrical 8-point celestial compass star in rug center!
    # Vertical N-S star ray (x=15..16, y=8..23)
    for y in range(8, 24):
        col = cream[5] if y < 16 else cream[4]
        if y in (8, 23):
            col = gold[4]
        c.px(15, y, col)
        c.px(16, y, col if y < 16 else gold[4])

    # Horizontal W-E star ray (x=6..25, y=15..16)
    for x in range(6, 26):
        col = cream[5] if x < 16 else cream[4]
        if x in (6, 25):
            col = gold[4]
        c.px(x, 15, col)
        c.px(x, 16, col if x < 16 else gold[4])

    # Four 45-degree diagonal gold rays (foreshortened cleanly by 1px step)
    diag_offsets = [(3, 2), (4, 3), (5, 4), (6, 5)]
    for ox, oy in diag_offsets:
        c.px(15 - ox, 15 - oy, gold[5])
        c.px(16 + ox, 15 - oy, gold[4])
        c.px(15 - ox, 16 + oy, gold[4])
        c.px(16 + ox, 16 + oy, gold[3])

    # Central gold bezel & glowing cyan aether star-gem (x=13..18, y=13..18)
    c.row_pixels(13, 14, [gold[5], gold[5], gold[4], gold[4]])
    c.row_pixels(14, 13, [gold[5], gold[5], white[6], glass[6], brass[4], gold[4]])
    c.row_pixels(15, 13, [gold[5], white[6], white[6], glass[6], glass[5], brass[4]])
    c.row_pixels(16, 13, [gold[4], glass[6], glass[5], glass[5], glass[4], brass[4]])
    c.row_pixels(17, 13, [gold[4], brass[4], glass[5], glass[4], brass[4], brass[3]])
    c.row_pixels(18, 14, [gold[4], brass[4], brass[3], brass[3]])

    # Grounded 1px woven pile thickness & contact shadow along south curve
    for x in range(4, 28):
        for y in range(20, 30):
            if c.get(x, y) == T and c.get(x, y - 1) != T and c.get(x, y - 1) != kuro[1]:
                c.px(x, y, kuro[1])

    c.save("si-rug")


# ---------------------------------------------------------------------------
# 9. si-rug-long (16x32) — Sanctuary Temple Aisle Runner Rug (1x2)
# ---------------------------------------------------------------------------
def draw_rug_long() -> None:
    c = Canvas(16, 32)
    navy = R["navy"]
    blue = R["blue"]
    cream = R["cream"]
    gold = R["yellow"]
    cha = R["cha"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Top knotted ivory-gold fringe tassels (y=0..1, x=2..13)
    for x in range(2, 14):
        if x % 2 == 0:
            c.px(x, 0, cream[4])
            c.px(x, 1, gold[4])
        else:
            c.px(x, 1, cha[3])

    # Bottom knotted ivory-gold fringe tassels + 1px pile shadow (y=29..31, x=2..13)
    for x in range(2, 14):
        if x % 2 == 0:
            c.px(x, 29, gold[4])
            c.px(x, 30, cream[3])
            c.px(x, 31, kuro[1])
        else:
            c.px(x, 29, cha[2])
            c.px(x, 30, kuro[1])

    # Top & bottom horizontal gold end-bands (y=2..3 and y=27..28)
    c.hline(2, 13, 2, cha[3])
    c.row_pixels(3, 2, [cha[2], gold[5], cream[5], gold[4], cream[5], gold[4], gold[4], cream[5], gold[4], cream[5], gold[4], cha[2]])
    c.row_pixels(27, 2, [cha[2], gold[4], cream[4], gold[3], cream[4], gold[3], gold[3], cream[4], gold[3], cream[4], gold[3], cha[1]])
    c.hline(2, 13, 28, navy[0])

    # Main runner body (y=4..26, x=2..13): Gilded side borders + sapphire velvet aisle
    for y in range(4, 27):
        c.px(2, y, cha[3] if y < 18 else cha[2])
        c.px(3, y, gold[4] if y % 3 != 0 else cream[5])
        c.px(4, y, navy[1])
        c.px(11, y, navy[1])
        c.px(12, y, gold[3] if y % 3 != 0 else cream[4])
        c.px(13, y, cha[2] if y < 18 else navy[0])

        for x in range(5, 11):
            weave = (x + y * 2) % 5 == 0
            if x + y < 22:
                c.px(x, y, blue[3] if not weave else blue[4])
            else:
                c.px(x, y, navy[3] if not weave else blue[3])

    # Central golden spine & two celestial winged-diamond medallions (at y=9 and y=20)
    for y in range(5, 26):
        if y not in (9, 10, 20, 21):
            c.px(7, y, blue[4])
            c.px(8, y, blue[4])

    for cy_m in (9, 20):
        c.row_pixels(cy_m - 2, 7, [gold[4], gold[4]])
        c.row_pixels(cy_m - 1, 6, [gold[4], cream[5], cream[5], gold[3]])
        c.row_pixels(cy_m, 5, [gold[5], cream[5], glass[6], glass[5], cream[4], gold[3]])
        c.row_pixels(cy_m + 1, 5, [gold[4], cream[4], glass[5], glass[4], cream[4], gold[3]])
        c.row_pixels(cy_m + 2, 6, [gold[4], cream[4], cream[4], gold[3]])
        c.row_pixels(cy_m + 3, 7, [gold[3], gold[3]])

    c.save("si-rug-long")


# ---------------------------------------------------------------------------
# 10. si-signpost (16x32) — Crossroads Pictogram Direction Signpost (1x2)
# ---------------------------------------------------------------------------
def draw_signpost() -> None:
    c = Canvas(16, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    darkw = R["darkwood"]
    cream = R["cream"]
    white = R["white"]
    stone = R["stone"]
    moss = R["moss"]
    fol = R["foliage"]
    brass = R["orange"]
    gold = R["yellow"]
    cha = R["cha"]
    blue = R["blue"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(4, 13, 29, kuro[1])
    c.hline(3, 14, 30, kuro[0])

    # Base sky-stone & mossy collar around post foot (y=24..29, x=3..12)
    c.row_pixels(24, 5, [stone[2], white[5], T, T, moss[4], stone[2]])
    c.row_pixels(25, 4, [stone[1], white[5], white[4], wood[3], wood[2], fol[4], moss[3], stone[1]])
    c.row_pixels(26, 4, [stone[1], white[4], stone[3], wood[3], darkw[2], moss[3], stone[3], stone[2], stone[0]])
    c.row_pixels(27, 3, [stone[1], moss[4], stone[3], stone[4], stone[3], stone[2], white[4], stone[3], stone[1], stone[0]])
    c.row_pixels(28, 3, [stone[0], fol[2], stone[2], stone[2], stone[2], stone[1], stone[2], stone[1], stone[0]])
    c.row_pixels(29, 5, [stone[0], stone[1], stone[1], stone[0]])

    # Sturdy chamfered cedar post (x=7..9, y=4..25)
    for y in range(4, 26):
        c.row_pixels(y, 7, [wood[1], cedar[4], wood[3]])
    # Post finial: 3/4 gilded brass pyramid cap with cyan jewel tip (y=1..4, x=6..10)
    c.px(8, 1, glass[6])
    c.row_pixels(2, 7, [gold[5], brass[5], cha[3]])
    c.row_pixels(3, 6, [cha[2], gold[5], brass[5], brass[4], cha[1]])
    c.row_pixels(4, 6, [cha[1], brass[4], brass[3], cha[2], cha[0]])

    # Upper RIGHT-pointing chevron pictogram arrow board (x=4..15, y=6..11)
    # 3/4 sunlit top plank edge (y=6) + sharp '>' arrow tip on right (x=12..15)
    c.row_pixels(6, 4, [wood[1], cedar[5], cedar[5], cedar[5], cedar[5], cedar[5], cedar[4], cedar[4], wood[2]])
    c.row_pixels(7, 4, [wood[1], cream[6], cream[5], blue[4], cream[5], blue[3], blue[4], cream[5], cedar[4], wood[1]])
    c.row_pixels(8, 4, [wood[1], cream[5], blue[3], blue[4], blue[3], blue[2], cream[5], gold[5], cream[4], cedar[4], wood[1]])
    c.row_pixels(9, 4, [wood[1], cream[5], cream[4], brass[4], brass[3], cream[4], cream[4], cream[4], cream[3], cream[3], cedar[3], darkw[1]])
    c.row_pixels(10, 4, [wood[1], cream[4], cream[4], cream[4], cream[4], cream[3], cream[3], cream[3], wood[2], wood[1], darkw[1]])
    c.row_pixels(11, 4, [darkw[1], wood[2], wood[2], wood[2], wood[2], wood[2], wood[1], wood[1], darkw[1]])
    c.row_pixels(12, 7, [darkw[0], darkw[1], darkw[0]])

    # Lower LEFT-pointing chevron pictogram arrow board (x=0..11, y=14..19)
    # 3/4 sunlit top plank edge (y=14) + sharp '<' arrow tip on left (x=0..3)
    c.row_pixels(14, 3, [wood[2], cedar[5], cedar[5], cedar[5], cedar[5], cedar[4], cedar[4], cedar[3], wood[1]])
    c.row_pixels(15, 2, [wood[2], cedar[5], cream[6], cream[5], glass[5], white[6], cream[5], gold[5], cream[4], darkw[1]])
    c.row_pixels(16, 1, [wood[2], cedar[5], cream[5], cream[5], glass[4], glass[6], glass[3], cream[4], cream[4], cream[3], darkw[1]])
    c.row_pixels(17, 0, [wood[2], cedar[5], cream[5], cream[4], cream[4], glass[3], cream[4], cream[4], cream[3], cream[3], cream[3], darkw[1]])
    c.row_pixels(18, 1, [darkw[1], wood[2], cream[4], cream[4], cream[3], cream[3], cream[3], cream[3], cream[3], cream[2], darkw[1]])
    c.row_pixels(19, 2, [darkw[1], wood[2], wood[2], wood[2], wood[2], wood[2], wood[1], wood[1], darkw[1], darkw[0]])
    c.row_pixels(20, 7, [darkw[0], darkw[1], darkw[0]])

    c.save("si-signpost")


def main() -> None:
    draw_lamppost()
    draw_offering()
    draw_plant()
    draw_pond()
    draw_rock_big()
    draw_rock_small()
    draw_roots_hang()
    draw_rug()
    draw_rug_long()
    draw_signpost()
    print(f"Generated 10 bespoke sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
