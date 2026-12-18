#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for sky_island-b01 (10 items).

Every sprite is individually hand-authored with bespoke non-boxy geometry,
clear 3/4 orthographic top-down depth (visible top planes / elliptical caps,
upper-left directional sunlight, material-keyed dark contours, grounded
bottom-right contact shadows), and luminous celestial sky-island materials
(carved alabaster & ivory marble, gilded sun-brass filigree, glowing cyan
aether crystals, azure banners, observatory star-globes, airship dock gear,
woven golden beehives, and flowering silver-jade sky foliage).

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
OUT_DIR = Path(__file__).resolve().parent / "sky_island-b01_out"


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
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Bounds-safe RGBA pixel canvas locked strictly to sky-island palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def row_pixels(
        self, y: int, x0: int, cols: list[tuple[int, int, int, int]]
    ) -> None:
        for i, col in enumerate(cols):
            if col != TRANSPARENT:
                self.px(x0 + i, y, col)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. si-banner (16x48) — Celestial Sanctuary Winged-Aether Banner Pole
# ---------------------------------------------------------------------------
def draw_banner() -> None:
    c = Canvas(16, 48)
    white = R["white"]
    stone = R["stone"]
    brass = R["orange"]
    gold = R["yellow"]
    blue = R["blue"]
    navy = R["navy"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Grounded contact shadow extending bottom-right from octagonal marble base
    c.hline(3, 12, 44, kuro[1])
    c.hline(2, 13, 45, kuro[0])
    c.hline(4, 12, 46, kuro[0])

    # Stepped octagonal alabaster pedestal at base (x=1..8, y=35..45)
    # 3/4 elliptical marble cap (4px deep: y=35..38)
    c.row_pixels(35, 2, [stone[1], white[4], white[5], white[5], white[4], stone[1]])
    c.row_pixels(36, 1, [stone[1], white[6], white[6], white[5], white[4], white[3], stone[2], stone[0]])
    c.row_pixels(37, 1, [stone[1], white[5], white[6], white[5], white[4], white[3], stone[2], stone[0]])
    c.row_pixels(38, 1, [stone[1], white[6], white[5], white[4], white[3], white[2], stone[1], stone[0]])
    # Gilded collar molding under cap (y=39)
    c.row_pixels(39, 1, [brass[1], gold[5], brass[5], brass[4], brass[3], brass[2], brass[1], stone[0]])
    # Fluted marble pedestal drum (y=40..43)
    for py in range(40, 44):
        c.row_pixels(py, 1, [stone[0], white[4], white[6], white[3], white[5], white[3], stone[2], stone[0]])
    # Wide stepped stone plinth foot (y=44..45)
    c.row_pixels(44, 1, [stone[0], white[5], white[4], brass[4], brass[3], white[3], stone[2], stone[0]])
    c.row_pixels(45, 1, [stone[0], stone[2], stone[2], stone[1], stone[1], stone[1], stone[0], stone[0]])

    # Tall gilded-bronze vertical mast (x=4..5, y=6..36)
    for my in range(6, 36):
        if my in (16, 26, 34):
            c.row_pixels(my, 3, [brass[1], gold[5], brass[4], brass[1]])
        else:
            c.px(4, my, gold[5] if my % 4 == 0 else brass[4])
            c.px(5, my, brass[1])

    # Winged glowing aether-crystal finial at pole summit (y=1..6)
    c.px(4, 1, gold[5])
    c.px(5, 1, brass[3])
    c.row_pixels(2, 3, [brass[2], glass[6], glass[4], brass[1]])
    c.row_pixels(3, 1, [gold[5], brass[4], glass[6], white[6], glass[4], brass[4], gold[4]])
    c.row_pixels(4, 2, [brass[3], brass[4], glass[5], glass[3], brass[3], brass[2]])
    c.row_pixels(5, 3, [brass[1], gold[5], brass[3], brass[1]])

    # Horizontal gilded banner arm projecting right with wing scroll tip (y=7..8, x=2..15)
    c.row_pixels(7, 2, [gold[5], brass[4], gold[5], brass[5], brass[4], gold[5], brass[4], brass[4], gold[5], brass[4], brass[4], gold[5], gold[4]])
    c.row_pixels(8, 2, [brass[1], brass[2], brass[4], brass[2], brass[2], brass[1], brass[2], brass[1], brass[2], brass[1], brass[2], brass[3], brass[1]])

    # Hanging golden rings attaching azure banner to brass arm (y=9)
    for lx in (7, 9, 11, 13):
        c.px(lx, 9, gold[4])
    for gx in (8, 10, 12):
        c.px(gx, 9, navy[1])

    # Flowing 9px-wide celestial azure & gold brocade banner (x=6..14, y=10..33)
    # Continuous smooth drape with subtle vertical pleat shading
    c.row_pixels(10, 6, [brass[2], gold[5], brass[4], gold[4], brass[4], gold[4], brass[3], brass[2], navy[0]])
    c.row_pixels(11, 6, [navy[1], gold[4], white[6], white[5], white[4], white[5], white[3], brass[3], navy[0]])
    for by in range(12, 31):
        c.row_pixels(
            by,
            6,
            [
                navy[1],      # x=6: left cloth contour
                gold[4],      # x=7: left gold brocade border
                blue[4],      # x=8: sun-lit left azure fold
                blue[4],      # x=9: upper-left royal azure
                blue[3],      # x=10: center royal azure
                blue[2],      # x=11: soft vertical fold valley
                blue[3],      # x=12: right secondary pleat
                brass[3],     # x=13: right gold brocade border
                navy[0],      # x=14: right deep shadow edge
            ],
        )

    # Crisp Celestial Winged-Aether Sun-Star Crest centered at x=10 (x=8..12, y=15..24)
    c.px(10, 15, gold[5])
    c.row_pixels(16, 9, [gold[4], white[6], gold[4]])
    c.row_pixels(17, 8, [gold[5], white[6], glass[6], white[5], brass[4]])
    c.row_pixels(18, 8, [brass[4], glass[5], white[6], glass[4], gold[4]])
    c.row_pixels(19, 8, [gold[5], white[5], glass[5], white[5], brass[4]])
    c.row_pixels(20, 9, [brass[4], gold[5], brass[4]])
    c.px(10, 21, gold[5])
    # Delicate lower chevron filigree (y=24..25)
    c.row_pixels(24, 8, [gold[4], blue[4], gold[5], blue[3], brass[4]])
    c.row_pixels(25, 9, [gold[5], brass[4], gold[4]])

    # White & gold celestial border band before swallowtail split (y=31..32)
    c.row_pixels(31, 6, [navy[1], gold[4], white[6], white[5], white[4], white[5], white[4], brass[3], navy[0]])
    c.row_pixels(32, 6, [navy[1], brass[3], gold[5], brass[4], gold[4], brass[4], gold[4], brass[2], navy[0]])

    # Twin fluttering swallowtail tails + golden tassels (y=33..38, x=6..9 & x=11..14)
    c.row_pixels(33, 6, [navy[1], gold[4], blue[4], navy[1], TRANSPARENT, navy[1], blue[3], brass[3], navy[0]])
    c.row_pixels(34, 6, [navy[1], blue[4], blue[3], navy[0], TRANSPARENT, navy[1], blue[2], brass[2], navy[0]])
    c.row_pixels(35, 6, [navy[1], gold[4], navy[0], TRANSPARENT, TRANSPARENT, TRANSPARENT, navy[1], brass[3], navy[0]])
    c.row_pixels(36, 7, [gold[5], brass[3], TRANSPARENT, TRANSPARENT, TRANSPARENT, TRANSPARENT, gold[4], brass[2]])
    c.px(7, 37, gold[4])
    c.px(13, 37, brass[3])

    c.save("si-banner")


# ---------------------------------------------------------------------------
# 2. si-barrel (16x16) — Airship Sky-Dock Brass-Hooped Provision Barrel
# ---------------------------------------------------------------------------
def draw_barrel() -> None:
    c = Canvas(16, 16)
    cha = R["cha"]
    darkwood = R["darkwood"]
    steel = R["steel"]
    brass = R["orange"]
    gold = R["yellow"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(4, 13, 13, kuro[1])
    c.hline(3, 14, 14, kuro[0])
    c.hline(5, 12, 15, kuro[0])

    # 3/4 Elliptical top lid & raised chime rim (5px oval top: y=1..5, per view34-guide OK barrel)
    c.row_pixels(1, 5, [cha[1], cha[5], cha[6], cha[6], cha[5], cha[4], cha[1]])
    c.row_pixels(2, 3, [cha[1], cha[6], cha[7], cha[5], cha[6], cha[5], cha[5], cha[4], cha[3], cha[0]])
    c.row_pixels(3, 2, [cha[1], cha[6], cha[4], cha[6], cha[6], cha[5], glass[6], glass[4], cha[4], cha[3], cha[3], cha[0]])
    c.row_pixels(4, 2, [cha[1], cha[6], cha[5], cha[5], cha[5], cha[4], cha[4], cha[4], cha[4], cha[3], cha[2], cha[0]])
    c.row_pixels(5, 3, [cha[1], cha[7], cha[7], cha[6], cha[6], cha[5], cha[5], cha[4], cha[2], cha[0]])

    # Upper stave neck + curved gilded-brass hoop (y=6..7, seamless cylinder curve!)
    c.row_pixels(6, 2, [brass[1], gold[5], cha[3], cha[2], cha[2], cha[2], cha[2], cha[2], cha[2], cha[2], brass[2], darkwood[0]])
    c.row_pixels(7, 2, [brass[1], brass[4], gold[5], brass[4], steel[6], brass[4], brass[4], gold[4], brass[3], brass[2], brass[1], darkwood[0]])

    # Bulging wooden stave belly (y=8..10, widest x=2..13 with distinct vertical stave seams)
    c.row_pixels(8, 2, [cha[1], cha[5], cha[6], cha[3], cha[6], cha[5], cha[4], cha[2], cha[4], cha[3], cha[2], darkwood[0]])
    c.row_pixels(9, 2, [cha[1], cha[5], cha[7], cha[3], cha[6], cha[5], cha[4], cha[2], cha[4], cha[3], cha[1], darkwood[0]])
    c.row_pixels(10, 2, [brass[1], brass[4], cha[6], cha[3], cha[5], cha[5], cha[4], cha[2], cha[3], cha[2], brass[1], darkwood[0]])

    # Lower curved gilded-brass hoop (y=11)
    c.row_pixels(11, 2, [brass[0], brass[3], gold[5], brass[4], steel[5], gold[4], brass[3], brass[3], brass[2], brass[1], brass[0], darkwood[0]])

    # Tapered lower stave skirt & bottom rim (y=12..13)
    c.row_pixels(12, 3, [cha[0], cha[4], cha[5], cha[2], cha[4], cha[4], cha[3], cha[2], cha[1], darkwood[0]])
    c.row_pixels(13, 4, [darkwood[0], cha[2], cha[3], cha[2], cha[2], cha[1], darkwood[0], darkwood[0]])

    c.save("si-barrel")


# ---------------------------------------------------------------------------
# 3. si-basin (16x16) — Sky-Cabin Wooden Tripod Washstand & Oval Porcelain Basin
# ---------------------------------------------------------------------------
def draw_basin() -> None:
    c = Canvas(16, 16)
    white = R["white"]
    stone = R["stone"]
    glass = R["glass"]
    blue = R["blue"]
    cha = R["cha"]
    darkwood = R["darkwood"]
    brass = R["orange"]
    kuro = R["kuro"]

    # Grounded shadow under open tripod stand legs
    c.hline(3, 13, 14, kuro[1])
    c.hline(4, 14, 15, kuro[0])

    # Smooth 3/4 oval porcelain washbowl filled with shimmering sky-water (y=1..6)
    c.row_pixels(1, 4, [stone[2], white[5], white[6], white[6], white[5], white[5], white[4], stone[2]])
    c.row_pixels(2, 3, [stone[2], white[6], white[5], glass[4], glass[5], glass[4], glass[3], white[5], white[4], stone[1]])
    c.row_pixels(3, 2, [stone[1], white[6], glass[5], white[6], glass[6], glass[5], glass[4], glass[5], glass[3], white[5], white[3], stone[0]])
    c.row_pixels(4, 2, [stone[1], white[5], glass[4], glass[5], glass[5], white[6], glass[5], glass[4], glass[2], white[5], white[3], stone[0]])
    c.row_pixels(5, 3, [stone[1], white[5], white[6], white[6], white[5], white[5], white[4], white[4], stone[2], stone[0]])
    # Curved white ceramic exterior belly sitting in wooden/brass ring cradle (y=6..7)
    c.row_pixels(6, 4, [stone[1], white[4], white[5], white[4], white[3], white[3], stone[2], stone[0]])
    c.row_pixels(7, 2, [cha[1], brass[4], brass[5], cha[5], cha[5], cha[4], brass[4], white[6], blue[5], blue[3], cha[2], darkwood[0]])

    # Recessed back wooden leg (center-back x=7..8, y=8..12, darker for 3/4 depth)
    for ry in range(8, 13):
        c.px(7, ry, cha[2])
        c.px(8, ry, darkwood[1])

    # Lower wooden stretcher shelf with small golden soap bar (y=11)
    c.row_pixels(11, 4, [cha[2], cha[5], brass[5], brass[4], cha[4], cha[3], cha[2], darkwood[1]])

    # Left & right turned wooden front legs (y=8..14)
    for ly in range(8, 15):
        c.px(3, ly, cha[5] if ly < 13 else cha[4])
        c.px(4, ly, cha[2] if ly < 14 else darkwood[0])
        c.px(11, ly, cha[4] if ly < 13 else cha[3])
        c.px(12, ly, darkwood[0])

    # Draped azure-and-white linen washcloth hanging neatly over front-right rail (x=9..11, y=8..11)
    c.row_pixels(8, 9, [white[6], blue[5], blue[3]])
    c.row_pixels(9, 9, [white[5], blue[4], blue[2]])
    c.row_pixels(10, 9, [white[6], white[4], blue[2]])
    c.row_pixels(11, 9, [blue[4], blue[3]])

    c.save("si-basin")


# ---------------------------------------------------------------------------
# 4. si-bed (16x32) — Sky-Sanctuary Carved Timber & Cloud-Quilt Bed
# ---------------------------------------------------------------------------
def draw_bed() -> None:
    c = Canvas(16, 32)
    cha = R["cha"]
    darkwood = R["darkwood"]
    white = R["white"]
    blue = R["blue"]
    navy = R["navy"]
    brass = R["orange"]
    gold = R["yellow"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Grounded shadow around bed legs & right base
    c.hline(2, 14, 30, kuro[0])
    c.hline(4, 15, 31, kuro[0])
    for sy in range(10, 30):
        c.px(15, sy, kuro[1] if sy < 24 else kuro[0])

    # Carved arched sky-wood headboard with 3/4 top bevel & gilded finials (y=1..7, x=1..14)
    c.row_pixels(1, 6, [cha[2], gold[5], brass[4], cha[2]])
    c.px(2, 2, gold[5])
    c.px(13, 2, brass[4])
    c.row_pixels(2, 4, [cha[2], cha[6], cha[7], gold[5], brass[4], cha[6], cha[5], cha[2]])
    # Full 14px width (x=1..14) headboard arch + brass post caps (y=3..4)
    c.row_pixels(3, 1, [cha[1], brass[4], cha[6], cha[7], cha[6], cha[5], glass[6], glass[4], cha[5], cha[6], cha[5], cha[4], brass[3], darkwood[0]])
    c.row_pixels(4, 1, [cha[1], cha[5], cha[3], cha[4], cha[5], cha[4], brass[5], brass[3], cha[4], cha[4], cha[3], cha[4], cha[3], darkwood[0]])
    # Headboard vertical carved panel behind pillow (y=5..7)
    for hy in range(5, 8):
        c.row_pixels(hy, 1, [cha[1], cha[5], cha[2], cha[4], cha[5], cha[4], cha[4], cha[4], cha[3], cha[3], cha[2], cha[4], cha[2], darkwood[0]])

    # Plump cloud-white feather pillow sitting on upper mattress (y=6..10, x=3..12)
    c.row_pixels(6, 4, [white[2], white[5], white[6], white[6], white[6], white[5], white[4], white[2]])
    c.row_pixels(7, 3, [white[2], white[6], white[6], white[6], white[5], white[5], white[6], white[5], white[3], white[1]])
    c.row_pixels(8, 3, [white[2], white[6], white[5], white[4], white[5], white[5], white[4], white[5], white[3], white[1]])
    c.row_pixels(9, 3, [white[1], white[5], white[6], white[6], white[5], white[5], white[5], white[4], white[3], white[1]])
    c.row_pixels(10, 4, [white[1], white[3], white[4], white[3], white[3], white[3], white[2], white[1]])

    # Side wooden bed rails flanking pillow/sheet (y=8..12)
    for fy in range(8, 13):
        c.px(1, fy, cha[1])
        c.px(2, fy, cha[5])
        c.px(13, fy, cha[3])
        c.px(14, fy, darkwood[0])

    # Crisp folded white & gold top sheet collar (y=11..13, x=2..13)
    c.row_pixels(11, 2, [white[3], white[6], white[6], white[6], white[5], white[5], white[5], white[5], white[4], white[4], white[3], white[2]])
    c.row_pixels(12, 2, [white[4], white[5], gold[5], gold[5], gold[4], gold[5], gold[4], gold[4], gold[5], gold[4], white[4], white[2]])
    c.row_pixels(13, 2, [navy[1], blue[3], blue[2], blue[2], blue[2], blue[2], blue[2], blue[2], blue[2], blue[2], blue[1], navy[0]])

    # Lush celestial-azure quilted blanket top plane (y=14..21, strictly vertical sides x=1..14)
    for qy in range(14, 22):
        c.px(1, qy, navy[0])
        c.px(14, qy, navy[0])
        if qy == 16:
            c.row_pixels(qy, 2, [blue[4], blue[5], blue[4], blue[4], gold[5], brass[4], blue[3], blue[3], blue[2], blue[2], blue[1], navy[1]])
        elif qy == 17:
            # Embroidered golden winged-sun motif across quilt center
            c.row_pixels(qy, 2, [blue[4], blue[5], gold[5], white[6], glass[6], glass[4], white[5], gold[4], blue[3], blue[2], blue[1], navy[1]])
        elif qy == 18:
            c.row_pixels(qy, 2, [blue[4], blue[4], blue[3], gold[4], gold[5], brass[4], gold[4], blue[3], blue[3], blue[2], blue[1], navy[1]])
        elif qy == 21:
            # Gold-piped front quilt border before footboard
            c.row_pixels(qy, 2, [blue[3], gold[4], gold[5], gold[5], gold[4], gold[5], gold[4], gold[4], gold[3], brass[3], blue[2], navy[1]])
        else:
            stitch = (qy % 2 == 0)
            c.row_pixels(
                qy,
                2,
                [
                    blue[4],
                    blue[5],
                    blue[5] if stitch else blue[4],
                    blue[4],
                    blue[4] if stitch else blue[3],
                    blue[4],
                    blue[3],
                    blue[3] if stitch else blue[2],
                    blue[3],
                    blue[2],
                    blue[1],
                    navy[1],
                ],
            )

    # Carved sky-wood footboard in crisp 3/4 view (y=22..29, x=1..14)
    c.row_pixels(22, 1, [cha[1], gold[5], cha[6], cha[7], cha[6], cha[6], cha[6], cha[6], cha[5], cha[5], cha[5], cha[4], brass[4], darkwood[0]])
    c.row_pixels(23, 1, [cha[1], brass[4], cha[5], cha[5], cha[4], brass[4], gold[5], brass[4], cha[4], cha[4], cha[3], cha[3], brass[2], darkwood[0]])
    c.row_pixels(24, 1, [cha[1], cha[5], cha[2], cha[1], cha[1], cha[2], cha[2], cha[2], cha[1], cha[1], cha[1], cha[2], cha[3], darkwood[0]])
    c.row_pixels(25, 1, [cha[1], cha[5], cha[2], cha[4], cha[5], cha[4], gold[4], brass[3], cha[4], cha[3], cha[3], cha[2], cha[3], darkwood[0]])
    c.row_pixels(26, 1, [cha[1], cha[4], cha[2], cha[4], cha[4], cha[3], brass[4], brass[2], cha[3], cha[3], cha[2], cha[2], cha[3], darkwood[0]])
    c.row_pixels(27, 1, [cha[0], cha[4], cha[3], cha[2], cha[2], cha[2], cha[2], cha[2], cha[2], cha[2], cha[2], cha[2], cha[2], darkwood[0]])
    c.row_pixels(28, 1, [cha[0], cha[4], cha[2], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], cha[1], cha[3], darkwood[0]])
    c.row_pixels(29, 1, [darkwood[0], brass[4], cha[1], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], darkwood[0], brass[3], darkwood[0]])

    c.save("si-bed")


# ---------------------------------------------------------------------------
# 5. si-beehive (16x16) — Sky-Garden Coiled Golden-Straw Skep Beehive
# ---------------------------------------------------------------------------
def draw_beehive() -> None:
    c = Canvas(16, 16)
    gold = R["yellow"]
    honey = R["orange"]
    cha = R["cha"]
    darkwood = R["darkwood"]
    white = R["white"]
    ink = R["ink"]
    kuro = R["kuro"]

    # Grounded bottom-right shadow under low hive stand
    c.hline(3, 14, 14, kuro[1])
    c.hline(4, 14, 15, kuro[0])

    # Top woven straw handle ring / cap knob (y=1..2)
    c.row_pixels(1, 6, [gold[1], gold[5], gold[4], gold[1]])
    c.row_pixels(2, 5, [gold[1], gold[5], honey[5], gold[4], gold[3], gold[1]])

    # Tier 1: 3/4 domed upper straw coil + curved coil groove (y=3..4)
    c.row_pixels(3, 4, [gold[1], gold[5], honey[5], honey[5], gold[4], gold[3], gold[2], gold[0]])
    c.row_pixels(4, 3, [gold[1], honey[5], gold[3], gold[2], gold[2], gold[2], gold[2], honey[2], gold[1], gold[0]])

    # Tier 2: plump middle straw ring + downward-curved 3/4 groove (y=5..6)
    c.row_pixels(5, 3, [gold[1], gold[5], honey[5], honey[5], honey[4], gold[4], honey[3], gold[2], gold[1], gold[0]])
    c.row_pixels(6, 2, [gold[1], honey[5], gold[4], gold[2], honey[2], honey[2], honey[2], gold[2], gold[2], honey[2], gold[1], gold[0]])

    # Tier 3: widest lower-belly straw coil + arched entrance top (y=7..8)
    c.row_pixels(7, 2, [gold[1], gold[5], honey[5], honey[5], honey[4], honey[4], gold[4], honey[3], honey[3], gold[2], gold[1], gold[0]])
    c.row_pixels(8, 2, [gold[1], honey[4], gold[3], honey[2], darkwood[0], darkwood[0], honey[2], gold[2], gold[2], honey[2], gold[1], gold[0]])

    # Tier 4: base straw coil with dark bee doorway & golden honey drip (y=9..10)
    c.row_pixels(9, 2, [gold[1], honey[4], honey[5], gold[4], darkwood[0], darkwood[0], honey[5], gold[4], honey[3], gold[2], gold[1], gold[0]])
    c.row_pixels(10, 2, [gold[0], gold[3], gold[4], honey[4], darkwood[0], honey[5], honey[4], gold[3], gold[3], gold[2], gold[1], gold[0]])

    # 3/4 wooden hive platform base & stubby timber legs (y=11..14)
    c.row_pixels(11, 1, [cha[1], cha[5], cha[6], cha[7], cha[6], honey[5], cha[6], cha[5], cha[5], cha[4], cha[4], cha[3], cha[2], darkwood[0]])
    c.row_pixels(12, 1, [darkwood[0], cha[3], cha[4], cha[3], cha[3], cha[4], cha[3], cha[3], cha[2], cha[2], cha[2], cha[1], cha[1], darkwood[0]])
    c.row_pixels(13, 2, [cha[0], cha[4], cha[2], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], cha[3], cha[1], darkwood[0]])
    c.px(3, 14, darkwood[0])
    c.px(11, 14, darkwood[0])

    # Two subtle hovering golden sky-bees near hive
    c.px(1, 5, white[5])
    c.px(1, 6, honey[4])
    c.px(2, 6, ink[1])

    c.px(14, 4, white[5])
    c.px(13, 5, ink[1])
    c.px(14, 5, honey[4])

    c.save("si-beehive")


# ---------------------------------------------------------------------------
# 6. si-bench (32x16) — Celestial Plaza Carved Sky-Wood & Alabaster Bench
# ---------------------------------------------------------------------------
def draw_bench() -> None:
    c = Canvas(32, 16)
    cha = R["cha"]
    darkwood = R["darkwood"]
    white = R["white"]
    stone = R["stone"]
    brass = R["orange"]
    gold = R["yellow"]
    glass = R["glass"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow beneath open bench frame
    c.hline(4, 29, 14, kuro[1])
    c.hline(5, 30, 15, kuro[0])

    # Symmetrical sculpted crest top rail of backrest (x=4..27 = 24px, y=1..3)
    c.row_pixels(1, 13, [brass[2], gold[5], glass[6], glass[4], brass[4], brass[2]])
    c.row_pixels(
        2,
        4,
        [
            brass[2], gold[5], cha[6], cha[6], cha[6], cha[6], cha[6], cha[6], cha[6],
            brass[4], gold[5], glass[5], brass[4], gold[4], brass[3],
            cha[5], cha[5], cha[5], cha[5], cha[5], cha[5], cha[4], brass[4], brass[1],
        ],
    )
    c.row_pixels(
        3,
        4,
        [
            cha[1], cha[5], cha[4], cha[3], cha[4], cha[3], cha[4], cha[3], cha[4],
            cha[4], brass[3], brass[4], brass[3], brass[2], cha[3],
            cha[3], cha[3], cha[3], cha[3], cha[3], cha[3], cha[2], cha[4], darkwood[0],
        ],
    )

    # Open vertical backrest slats with transparent sky gaps (y=4..5, x=4..27)
    for sy in (4, 5):
        c.px(4, sy, cha[1])
        c.px(5, sy, cha[5])
        c.px(26, sy, cha[4])
        c.px(27, sy, darkwood[0])
        for sx in (7, 10, 13, 17, 20, 23):
            c.px(sx, sy, cha[5] if sx < 18 else cha[4])
            c.px(sx + 1, sy, cha[2])
        c.px(15, sy, brass[4])
        c.px(16, sy, brass[2])

    # Curved armrests at left (x=2..4) and right (x=27..29) projecting forward (y=5..10)
    for ay in range(5, 10):
        c.px(2, ay, cha[1])
        c.px(3, ay, gold[5] if ay == 5 else cha[6])
        c.px(4, ay, brass[3] if ay == 5 else cha[3])
        c.px(27, ay, cha[2])
        c.px(28, ay, gold[4] if ay == 5 else cha[5])
        c.px(29, ay, darkwood[0])
    c.row_pixels(10, 2, [cha[1], gold[5], brass[3]])
    c.row_pixels(10, 27, [brass[2], gold[4], darkwood[0]])

    # Deep 5px 3/4 horizontal wooden seat plane (y=6..10, x=5..26, per view34-guide OK seat top 5 + legs)
    for x in range(5, 27):
        c.px(x, 6, cha[5] if x < 19 else cha[4])
        c.px(x, 7, cha[6] if x < 18 else cha[5])
        c.px(x, 8, cha[3] if x < 18 else cha[2])
        c.px(x, 9, cha[6] if x < 18 else cha[5])
        c.px(x, 10, cha[7] if x < 16 else cha[6])

    # Front seat apron & gilded center keystone + under-seat shadow (y=11, x=3..28)
    c.px(3, 11, stone[1])
    c.px(28, 11, stone[0])
    for x in range(4, 28):
        c.px(x, 11, cha[2] if x in (4, 5, 26, 27) else darkwood[0])
    c.px(15, 11, brass[4])
    c.px(16, 11, brass[2])

    # Recessed darker back legs (x=6..7 and x=24..25, y=12..13) for unmistakable 3/4 depth
    for by in (12, 13):
        c.row_pixels(by, 6, [stone[1], stone[0]])
        c.row_pixels(by, 24, [stone[1], stone[0]])

    # Carved alabaster-stone winged front bench legs (left x=3..5, right x=26..28, y=12..14)
    for ly in (12, 13, 14):
        c.row_pixels(ly, 3, [stone[1], white[6] if ly == 12 else white[5], stone[2]])
        c.row_pixels(ly, 26, [stone[1], white[5] if ly == 12 else white[4], stone[0]])

    c.save("si-bench")


# ---------------------------------------------------------------------------
# 7. si-birdbath (16x16) — Sculpted Alabaster Birdbath with Perched Sky-Bird
# ---------------------------------------------------------------------------
def draw_birdbath() -> None:
    c = Canvas(16, 16)
    white = R["white"]
    stone = R["stone"]
    glass = R["glass"]
    teal = R["teal"]
    blue = R["blue"]
    brass = R["orange"]
    moss = R["moss"]
    ink = R["ink"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(4, 13, 14, kuro[1])
    c.hline(5, 14, 15, kuro[0])

    # Balanced scalloped alabaster marble basin top (6px 3/4 ellipse: y=2..7)
    c.row_pixels(2, 4, [stone[2], white[5], white[6], white[6], white[5], white[5], white[4], stone[2]])
    c.row_pixels(3, 2, [stone[2], white[6], white[5], teal[3], glass[5], glass[5], teal[3], glass[4], white[5], white[4], stone[2], stone[1]])
    c.row_pixels(4, 1, [stone[1], white[6], glass[5], glass[6], white[6], glass[5], teal[4], glass[5], white[6], glass[4], glass[3], white[5], stone[2], stone[0]])
    c.row_pixels(5, 1, [stone[1], white[5], white[6], glass[4], glass[5], glass[6], white[6], glass[5], glass[4], teal[2], white[5], white[4], stone[2], stone[0]])
    c.row_pixels(6, 2, [stone[1], white[5], white[6], white[6], white[5], white[5], white[4], white[4], white[3], stone[2], stone[1], stone[0]])
    # Fluted chalice bowl underside & gilded brass neck ring (y=7..8)
    c.row_pixels(7, 3, [stone[1], white[4], white[5], white[5], white[4], white[3], stone[2], stone[1], stone[1], stone[0]])
    c.row_pixels(8, 5, [stone[1], brass[5], brass[4], brass[3], brass[2], stone[0]])

    # Fluted alabaster pedestal column (x=5..10, y=9..11)
    for py in (9, 10, 11):
        c.row_pixels(py, 5, [stone[1], white[5], white[3], white[4], stone[2], stone[0]])

    # Stepped octagonal stone plinth with tiny silver-green moss tufts (y=12..14)
    c.row_pixels(12, 4, [stone[1], moss[4], white[6], white[5], white[4], white[3], stone[2], stone[0]])
    c.row_pixels(13, 3, [stone[1], moss[3], moss[2], white[4], white[3], stone[3], stone[2], moss[3], stone[1], stone[0]])
    c.row_pixels(14, 4, [stone[0], stone[1], stone[1], stone[1], stone[0], stone[0], stone[0], stone[0]])

    # Tiny azure-and-white sky songbird perched on upper-left marble rim (x=1..5, y=0..2)
    c.px(1, 1, blue[4])       # lifted tail feather
    c.px(2, 1, blue[5])       # azure back
    c.px(3, 0, blue[5])       # head crown
    c.px(4, 0, white[6])      # forehead
    c.px(3, 1, white[6])      # cheek
    c.px(4, 1, ink[0])        # dark eye
    c.px(5, 1, brass[5])      # golden beak peering into basin
    c.px(2, 2, blue[3])       # folded wing
    c.px(3, 2, white[6])      # white breast
    c.px(4, 2, white[4])      # lower chest resting on rim

    c.save("si-birdbath")


# ---------------------------------------------------------------------------
# 8. si-bollard (16x16) — Airship Dock Brass-Capped Mooring Bollard & Hawser
# ---------------------------------------------------------------------------
def draw_bollard() -> None:
    c = Canvas(16, 16)
    steel = R["steel"]
    brass = R["orange"]
    gold = R["yellow"]
    stone = R["stone"]
    white = R["white"]
    cha = R["cha"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(3, 14, 14, kuro[1])
    c.hline(4, 15, 15, kuro[0])

    # Heavy dock stone & bolted steel mounting plinth in 3/4 view (y=11..14, x=2..13)
    c.row_pixels(11, 3, [stone[1], white[4], white[5], steel[4], steel[3], steel[3], steel[2], white[3], stone[2], stone[0]])
    c.row_pixels(12, 2, [stone[1], white[5], steel[5], white[4], white[4], white[3], white[3], stone[3], steel[4], stone[2], stone[1], stone[0]])
    c.row_pixels(13, 2, [stone[0], stone[2], stone[3], stone[3], stone[2], stone[2], stone[2], stone[1], stone[1], stone[1], stone[0], stone[0]])
    c.hline(3, 11, 14, stone[0])

    # Domed gilded-brass mushroom cap (5px 3/4 elliptical dome: y=1..5, x=4..11)
    c.row_pixels(1, 5, [brass[2], gold[5], gold[5], brass[4], brass[3], brass[1]])
    c.row_pixels(2, 4, [brass[2], gold[5], white[6], gold[5], brass[5], brass[4], brass[2], brass[0]])
    c.row_pixels(3, 4, [brass[1], brass[5], gold[5], brass[5], brass[4], brass[3], brass[2], brass[0]])
    c.row_pixels(4, 4, [brass[1], brass[4], brass[5], brass[4], brass[3], brass[2], brass[1], brass[0]])
    c.row_pixels(5, 5, [steel[0], brass[2], brass[3], brass[2], brass[1], steel[0]])

    # Projecting left & right forged-steel T-horns so airship cables stay locked (y=4..6)
    c.row_pixels(4, 2, [steel[2], steel[6]])
    c.row_pixels(5, 1, [steel[1], steel[6], steel[5], steel[3]])
    c.row_pixels(6, 2, [steel[0], steel[2], steel[1]])
    c.row_pixels(4, 12, [steel[5], steel[2]])
    c.row_pixels(5, 11, [steel[4], steel[5], steel[3], steel[0]])
    c.row_pixels(6, 11, [steel[1], steel[1], steel[0]])

    # Forged sky-steel cylindrical column waist (x=5..10, y=6..11)
    for cy in range(6, 12):
        c.row_pixels(cy, 5, [steel[1], steel[5], steel[6], steel[4], steel[2], steel[0]])

    # Two distinct braided airship mooring hawser coils + trailing tail (y=7..13)
    c.row_pixels(7, 4, [cha[2], gold[5], gold[5], cha[5], gold[5], gold[4], cha[4], cha[1]])
    c.row_pixels(8, 4, [cha[1], cha[4], cha[3], cha[2], cha[3], cha[2], cha[2], cha[0]])
    c.row_pixels(9, 4, [cha[2], gold[5], cha[5], gold[5], gold[4], cha[5], gold[3], cha[1]])
    c.row_pixels(10, 4, [cha[1], cha[4], gold[4], cha[3], gold[3], cha[3], gold[4], cha[2]])
    c.row_pixels(11, 10, [gold[4], gold[5], cha[4]])
    c.row_pixels(12, 11, [cha[3], gold[5], gold[3], cha[2]])
    c.row_pixels(13, 12, [cha[2], gold[4], cha[3], cha[1]])

    c.save("si-bollard")


# ---------------------------------------------------------------------------
# 9. si-bookshelf (16x32) — Celestial Observatory Tall Bookcase & Star-Globe
# ---------------------------------------------------------------------------
def draw_bookshelf() -> None:
    c = Canvas(16, 32)
    cha = R["cha"]
    darkwood = R["darkwood"]
    brass = R["orange"]
    gold = R["yellow"]
    white = R["white"]
    cream = R["cream"]
    blue = R["blue"]
    navy = R["navy"]
    glass = R["glass"]
    teal = R["teal"]
    aka = R["aka"]
    foliage = R["foliage"]
    kuro = R["kuro"]

    # Grounded bottom-right contact shadow
    c.hline(2, 14, 31, kuro[0])
    for sy in range(8, 31):
        c.px(15, sy, kuro[1] if sy < 24 else kuro[0])

    # Class A 3/4 Top Cabinet Plane (6px clean flat top surface: y=1..6, x=1..14, per view34-pairs RIGHT!)
    c.hline(1, 14, 0, cha[1])
    for ty in range(1, 7):
        c.px(1, ty, cha[1])
        c.px(14, ty, darkwood[0])
        for tx in range(2, 14):
            # Clean bevelled miter frame + warm polished sky-walnut grain
            if ty == 1:
                tone = cha[5] if tx < 10 else cha[4]
            elif tx == 2:
                tone = cha[7] if ty < 5 else cha[6]
            elif tx == 13:
                tone = cha[4]
            elif ty == 3 and tx in (5, 6):
                tone = cha[5]
            elif ty == 5 and tx in (9, 10):
                tone = cha[4]
            else:
                tone = cha[6] if tx < 9 else cha[5]
            c.px(tx, ty, tone)
    # Subtle inlaid brass corner studs on top corners
    c.px(2, 1, gold[5])
    c.px(13, 1, brass[4])

    # Bright 1px gilded cornice front edge (y=7) + 1px eave shadow (y=8)
    c.row_pixels(7, 1, [cha[1], gold[5], cha[7], cha[7], cha[7], gold[5], brass[4], gold[5], cha[7], cha[6], cha[6], cha[6], brass[4], darkwood[0]])
    c.row_pixels(8, 1, [cha[1], cha[4], cha[2], cha[2], cha[2], brass[2], brass[2], brass[2], cha[2], cha[2], cha[2], cha[2], cha[3], darkwood[0]])

    # Outer vertical wooden stiles framing all 3 shelves (y=9..29, strictly straight x=1..2 & x=13..14)
    for wy in range(9, 30):
        c.px(1, wy, cha[1])
        c.px(2, wy, cha[5] if wy % 7 != 0 else brass[4])
        c.px(13, wy, cha[4] if wy % 7 != 0 else brass[3])
        c.px(14, wy, darkwood[0])

    # Deep recessed interior shadow fill for all 3 shelf cavities before placing books
    for ry in list(range(9, 15)) + list(range(16, 22)) + list(range(23, 29)):
        c.hline(3, 12, ry, darkwood[0])

    # --- Shelf 1 (y=9..14): Celestial star-atlases & gilded codices ---
    c.vline(3, 10, 14, blue[4])
    c.vline(4, 10, 14, blue[2])
    c.px(3, 11, gold[5])

    c.vline(5, 9, 14, white[6])
    c.vline(6, 9, 14, cream[3])
    c.px(5, 10, brass[4])
    c.px(5, 13, brass[4])

    c.vline(7, 10, 14, aka[5])
    c.vline(8, 10, 14, aka[2])
    c.px(7, 12, gold[5])

    c.vline(9, 11, 14, foliage[5])
    c.px(9, 12, gold[4])

    # Leaning twilight-navy volume (x=10..12, y=10..14)
    c.px(10, 10, navy[5])
    c.px(11, 10, navy[3])
    c.px(10, 11, navy[5])
    c.px(11, 11, gold[5])
    c.px(11, 12, navy[4])
    c.px(12, 12, navy[2])
    c.px(11, 13, navy[4])
    c.px(12, 13, navy[2])
    c.px(11, 14, gold[4])
    c.px(12, 14, navy[1])

    # Horizontal Shelf Plank 1 (y=15)
    c.row_pixels(15, 2, [cha[6], cha[6], cha[6], cha[6], cha[6], cha[5], cha[5], cha[5], cha[5], cha[4], cha[4], cha[3]])

    # --- Shelf 2 (y=16..21): Books on left + Glowing Aether Celestial Globe on right ---
    c.vline(3, 17, 21, cha[6])
    c.vline(4, 17, 21, cha[3])
    c.px(3, 18, gold[5])

    c.vline(5, 16, 21, teal[4])
    c.px(5, 17, white[6])
    c.px(5, 20, gold[4])

    c.vline(6, 18, 21, blue[5])
    c.vline(7, 18, 21, blue[2])
    c.px(6, 19, gold[5])

    # Miniature Aether Celestial Globe in Brass Meridian Cradle (x=9..12, y=17..21)
    c.row_pixels(17, 9, [glass[5], white[6], brass[4]])
    c.row_pixels(18, 9, [glass[6], glass[5], glass[3], gold[5]])
    c.row_pixels(19, 9, [glass[4], teal[4], brass[4]])
    c.row_pixels(20, 9, [brass[4], gold[5], brass[3]])
    c.row_pixels(21, 9, [brass[2], gold[5], brass[2]])

    # Horizontal Shelf Plank 2 (y=22)
    c.row_pixels(22, 2, [cha[6], cha[6], cha[6], cha[6], cha[6], cha[5], cha[5], cha[5], cha[5], cha[4], cha[4], cha[3]])

    # --- Shelf 3 (y=23..28): Heavy lower folios & stacked star scrolls ---
    c.vline(3, 23, 28, aka[4])
    c.vline(4, 23, 28, aka[2])
    c.px(3, 24, gold[5])
    c.px(3, 27, gold[4])

    c.vline(5, 24, 28, blue[4])
    c.vline(6, 24, 28, navy[2])
    c.px(5, 25, white[6])

    c.vline(7, 23, 28, cream[6])
    c.vline(8, 23, 28, cream[3])
    c.px(7, 24, brass[4])
    c.px(7, 27, brass[3])

    c.row_pixels(25, 9, [gold[5], gold[4], gold[4], brass[3]])
    c.row_pixels(26, 9, [brass[3], brass[2], brass[2], brass[1]])
    c.row_pixels(27, 9, [teal[4], teal[4], teal[3], teal[1]])
    c.row_pixels(28, 9, [white[5], cream[4], cream[3], cream[1]])

    # Bottom base plinth & carved bracket feet (y=29..30)
    c.row_pixels(29, 1, [cha[1], cha[6], cha[6], cha[5], cha[5], brass[4], gold[5], brass[3], cha[5], cha[4], cha[4], cha[3], cha[4], darkwood[0]])
    c.row_pixels(30, 1, [darkwood[0], brass[4], cha[3], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0], cha[2], brass[3], darkwood[0]])

    c.save("si-bookshelf")


# ---------------------------------------------------------------------------
# 10. si-bush (16x16) — Multi-Lobed Flowering Silver-Jade Sky-Island Shrub
# ---------------------------------------------------------------------------
def draw_bush() -> None:
    c = Canvas(16, 16)
    foliage = R["foliage"]
    moss = R["moss"]
    white = R["white"]
    pink = R["pink"]
    gold = R["yellow"]
    glass = R["glass"]
    cha = R["cha"]
    kuro = R["kuro"]

    # Grounded 2-tone contact shadow (y=13..15)
    c.hline(3, 13, 13, kuro[1])
    c.hline(2, 14, 14, kuro[0])
    c.hline(5, 13, 15, kuro[0])

    # Asymmetric multi-lobed leaf clusters (distinct upper-center crown, protruding left lobe, lower-right lobe)
    rows: list[tuple[int, int, list[tuple[int, int, int, int]]]] = [
        # y=1..2: tall upper-center crown peak (x=5..10)
        (1, 5, [foliage[2], foliage[6], moss[5], foliage[5], foliage[3]]),
        (2, 4, [foliage[2], foliage[6], foliage[6], moss[5], foliage[5], foliage[4], foliage[2]]),
        # y=3..4: sprouting upper-left leaflet + cleft before upper-right lobe
        (3, 2, [foliage[2], foliage[6], foliage[5], foliage[5], foliage[4], foliage[3], foliage[2], foliage[5], foliage[4], foliage[2]]),
        (4, 1, [foliage[2], foliage[6], moss[5], foliage[5], foliage[4], foliage[2], foliage[4], foliage[5], moss[4], foliage[4], foliage[3], foliage[1]]),
        # y=5..7: wide billowing left lobe + bright central-front puff + protruding right lobe
        (5, 1, [foliage[1], foliage[6], foliage[5], foliage[4], foliage[2], foliage[5], foliage[6], foliage[5], foliage[3], foliage[4], foliage[5], foliage[3], foliage[2], foliage[0]]),
        (6, 0, [foliage[1], foliage[5], foliage[4], foliage[3], foliage[2], foliage[5], foliage[6], moss[5], foliage[4], foliage[2], foliage[4], foliage[4], foliage[3], foliage[2], foliage[0]]),
        (7, 1, [foliage[1], foliage[4], foliage[4], foliage[3], foliage[4], foliage[5], foliage[4], foliage[4], foliage[2], foliage[3], foliage[4], foliage[3], foliage[2], foliage[1], foliage[0]]),
        # y=8..9: scalloped lower-left indent + full lower-front & lower-right lobes
        (8, 1, [foliage[0], foliage[3], foliage[4], foliage[3], foliage[2], foliage[4], foliage[4], foliage[3], foliage[2], foliage[4], foliage[3], foliage[2], foliage[1], foliage[0]]),
        (9, 2, [foliage[0], foliage[3], foliage[2], foliage[1], foliage[4], foliage[3], foliage[2], foliage[1], foliage[3], foliage[3], foliage[2], foliage[1], foliage[0]]),
        # y=10..12: deep under-leaf shadow skirt & glimpsed woody root stems
        (10, 2, [foliage[0], foliage[2], foliage[2], foliage[1], foliage[2], foliage[3], foliage[2], foliage[1], foliage[2], foliage[2], foliage[1], foliage[0]]),
        (11, 3, [foliage[0], foliage[1], cha[3], foliage[1], foliage[2], foliage[1], cha[2], foliage[1], foliage[1], foliage[0]]),
        (12, 4, [foliage[0], cha[4], cha[2], foliage[0], foliage[1], cha[2], foliage[0]]),
    ]
    for ry, rx0, rcols in rows:
        c.row_pixels(ry, rx0, rcols)

    # Luminous celestial sky-blossoms nestled on sunny leaf lobes
    c.px(3, 4, white[6])
    c.px(4, 4, pink[5])
    c.px(3, 5, pink[4])
    c.px(4, 5, gold[5])

    c.px(7, 5, white[6])
    c.px(8, 5, glass[6])
    c.px(7, 6, glass[5])
    c.px(8, 6, white[6])

    c.px(10, 4, white[6])
    c.px(11, 4, pink[5])
    c.px(10, 5, gold[5])

    c.px(11, 7, glass[6])
    c.px(12, 7, white[5])

    c.save("si-bush")


def main() -> None:
    draw_banner()
    draw_barrel()
    draw_basin()
    draw_bed()
    draw_beehive()
    draw_bench()
    draw_birdbath()
    draw_bollard()
    draw_bookshelf()
    draw_bush()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
