#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — c04_b03 (변기·비데·위생 설비 10종).

All colors strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
Follows Form-Class A/B/C physical-depth 3/4 orthographic perspective rules.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
PREVIEW_PATH = Path(__file__).resolve().parent / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, col)

    def save(self, item_id: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        p = OUT_DIR / f"{item_id}.png"
        self.img.save(p)
        return p


def build_toilet_bidet_kr() -> Path:
    """1x2 (16x32) Class A: 한국형 스마트 비데 변기."""
    c = Canvas(1, 2)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    pv = R["pavement"]
    bl = R["blue"]
    gl = R["glass"]
    or_ = R["orange"]

    # Ground cast shadow (bottom-right bias, top-left warm light)
    c.ellipse_fill(8.0, 29.5, 5.2, 1.8, pv[1])
    c.hline(4, 12, 30, pv[0])

    # Back tank (Class A: 5px flat-rounded top y=5..9, front collar y=10..13)
    c.rect(2, 5, 11, 13, cw[0])
    c.hline(3, 10, 4, cw[0])
    c.rect(3, 5, 10, 8, wh[5])
    c.hline(3, 9, 5, wh[6])
    c.vline(3, 5, 8, wh[6])
    c.hline(3, 10, 9, wh[6])  # bright front tank lip
    # Chrome dual flush button on tank top
    c.put(6, 6, st[5])
    c.put(7, 6, st[6])
    c.put(6, 7, st[3])
    c.put(7, 7, st[4])
    # Tank front vertical collar & bidet manifold
    c.rect(3, 10, 10, 13, cw[4])
    c.hline(3, 10, 10, cw[3])
    c.vline(10, 10, 13, cw[2])

    # Korean smart bidet side control panel wing on right (x=11..14, y=13..20)
    c.rect(11, 13, 14, 20, cw[0])
    c.rect(12, 14, 13, 18, wh[5])
    c.vline(13, 14, 18, cw[4])
    # Tactile buttons + glowing cyan-blue LED
    c.put(12, 14, gl[5])  # glowing blue power/bidet LED
    c.put(13, 14, bl[4])
    c.put(12, 16, st[5])  # wash silver button
    c.put(13, 16, st[3])
    c.put(12, 18, or_[4])  # heated seat button
    c.hline(12, 13, 19, cw[2])  # control wing thickness

    # Smooth skirted porcelain bowl pedestal (y=18..29, x=2..11 tapering to x=3..10)
    row_spans = {
        18: (2, 11),
        19: (2, 11),
        20: (2, 11),
        21: (2, 11),
        22: (2, 11),
        23: (3, 10),
        24: (3, 10),
        25: (3, 10),
        26: (3, 10),
        27: (3, 10),
        28: (3, 10),
        29: (4, 9),
    }
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 29:
                c.put(x, y, cw[0])
            elif y == 28 and (x == x0 + 1 or x == x1 - 1):
                c.put(x, y, cw[0])
            elif x == x0 + 1:
                c.put(x, y, wh[5])
            elif x <= 6:
                c.put(x, y, cw[5] if y < 25 else cw[4])
            elif x == x1 - 1:
                c.put(x, y, cw[2])
            else:
                c.put(x, y, cw[3])

    # 3/4 elliptical glossy closed bidet lid (y=12..23, x=2..11)
    lid_spans = {
        12: (4, 9),
        13: (3, 10),
        14: (2, 11),
        15: (2, 11),
        16: (2, 11),
        17: (2, 11),
        18: (2, 11),
        19: (2, 11),
        20: (2, 11),
        21: (3, 10),
        22: (4, 9),
    }
    for y, (x0, x1) in lid_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (12, 22):
                c.put(x, y, cw[0])
            elif (y == 13 or y == 21) and (x == x0 + 1 or x == x1 - 1):
                # Smooth inner bevel near corners
                c.put(x, y, cw[4] if y == 13 else wh[6])
            else:
                # Smooth left-top glossy porcelain highlight to coolwhite bottom-right
                if x + y <= 20:
                    c.put(x, y, wh[6])
                elif x + y <= 24:
                    c.put(x, y, wh[5])
                else:
                    c.put(x, y, cw[4])

    # Bidet rear hinge bar + center status blue LED + front lid lip shine
    c.hline(4, 9, 13, cw[3])
    c.put(6, 13, gl[5])
    c.hline(4, 8, 21, wh[6])
    c.hline(4, 9, 23, cw[2])  # soft shadow beneath lid rim

    return c.save("mo2k-c04-toilet-bidet-kr")


def build_toilet_tankless() -> Path:
    """1x2 (16x32) Class A: 직수형 일체형 도기 변기 (seamless continuous capsule silhouette)."""
    c = Canvas(1, 2)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    pv = R["pavement"]

    # Ground shadow
    c.ellipse_fill(8.2, 29.5, 5.2, 1.8, pv[1])
    c.hline(4, 12, 30, pv[0])

    # Seamless designer capsule silhouette (x=3..12 continuous, no side ears!)
    body_spans = {
        8: (5, 10),
        9: (4, 11),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (3, 12),
        14: (3, 12),
        15: (3, 12),
        16: (3, 12),
        17: (3, 12),
        18: (3, 12),
        19: (3, 12),
        20: (3, 12),
        21: (3, 12),
        22: (3, 12),
        23: (3, 12),
        24: (3, 12),
        25: (3, 12),
        26: (3, 12),
        27: (4, 11),
        28: (4, 11),
        29: (5, 10),
    }
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (8, 29):
                c.put(x, y, cw[0])
            elif y in (9, 28) and (x == x0 or x == x1):
                c.put(x, y, cw[0])
            elif y <= 20:
                # Seamless 3/4 top deck + curved oval lid (y=9..20)
                if x + y <= 20:
                    c.put(x, y, wh[6])
                elif x + y <= 25:
                    c.put(x, y, wh[5])
                else:
                    c.put(x, y, cw[4])
            else:
                # Monolithic full-skirted lower ceramic bowl (y=21..28)
                if x == x0 + 1:
                    c.put(x, y, wh[5])
                elif x == x0 + 2:
                    c.put(x, y, wh[6] if y < 26 else wh[5])
                elif x <= 8:
                    c.put(x, y, cw[5] if y < 25 else cw[4])
                elif x == x1 - 1:
                    c.put(x, y, cw[2])
                else:
                    c.put(x, y, cw[3])

    # Subtle rear deck seam & metallic dual-flush bar flush in ceramic crown (y=10..12)
    c.hline(5, 10, 12, cw[3])
    c.put(6, 10, st[5])
    c.put(7, 10, st[6])
    c.put(8, 10, st[4])
    c.put(9, 10, st[2])

    # Curved front lid lip + brushed metallic trim band at y=20..22
    c.hline(5, 10, 19, wh[6])
    c.put(4, 18, wh[6])
    c.hline(4, 11, 20, cw[0])
    c.put(4, 19, cw[0])
    c.put(11, 19, cw[0])
    # Brushed chrome accent strip right below lid
    c.hline(5, 10, 21, st[5])
    c.put(6, 21, st[6])
    c.put(9, 21, st[4])
    c.put(10, 21, st[3])
    c.hline(5, 10, 22, cw[2])

    return c.save("mo2k-c04-toilet-tankless")


def build_toilet_wall_hung() -> Path:
    """1x2 (16x32) Class A: 호텔식 벽걸이 변기."""
    c = Canvas(1, 2)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ib = R["ibushi"]
    ku = R["kuro"]
    pv = R["pavement"]

    # Concealed-cistern matte-slate wall boxing behind toilet (x=2..13, y=2..22)
    c.rect(2, 2, 13, 22, ku[1])
    # Class A 5px 3/4 slate ledge top (y=3..7)
    c.rect(3, 3, 12, 6, ib[5])
    c.hline(3, 11, 3, ib[6])
    c.vline(3, 3, 6, ib[6])
    c.hline(3, 12, 7, ib[7])  # crisp front slate edge
    # Matte-slate front wall housing face (y=8..21)
    c.rect(3, 8, 12, 21, ib[2])
    c.hline(3, 12, 8, ku[1])  # eave shadow under ledge
    c.vline(3, 9, 21, ib[3])

    # Recessed dual-flush actuator plate (x=5..10, y=9..13)
    c.rect(5, 9, 10, 13, ku[0])
    c.rect(6, 10, 7, 12, st[5])  # full-flush chrome paddle
    c.put(6, 10, st[6])
    c.rect(8, 10, 9, 11, st[4])  # eco half-flush paddle
    c.hline(8, 9, 12, ku[2])

    # Detached floor shadow beneath floating wall-hung bowl (y=28..30 — clear 3px floating air gap!)
    c.ellipse_fill(7.8, 29.2, 4.8, 1.5, pv[0])
    c.hline(5, 11, 28, pv[1])

    # Smooth D-shaped floating white ceramic bowl & soft-close lid (y=14..25)
    # Lower floating sculpted bowl (y=20..25)
    bowl_spans = {
        20: (3, 12),
        21: (3, 12),
        22: (4, 11),
        23: (4, 11),
        24: (5, 10),
        25: (6, 9),
    }
    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 25:
                c.put(x, y, cw[0])
            elif y == 24 and (x == x0 + 1 or x == x1 - 1):
                c.put(x, y, cw[0])
            elif x == x0 + 1:
                c.put(x, y, wh[5])
            elif x <= 8:
                c.put(x, y, cw[4] if y < 23 else cw[3])
            else:
                c.put(x, y, cw[2])

    # D-shaped hotel lid projecting from wall (y=14..21)
    lid_spans = {
        14: (3, 12),
        15: (3, 12),
        16: (3, 12),
        17: (3, 12),
        18: (3, 12),
        19: (3, 12),
        20: (4, 11),
        21: (5, 10),
    }
    for y, (x0, x1) in lid_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (14, 21):
                c.put(x, y, cw[0])
            elif y == 20 and (x == x0 or x == x1):
                c.put(x, y, cw[0])
            elif y == 20:
                c.put(x, y, wh[6])
            elif x + y <= 22:
                c.put(x, y, wh[6])
            elif x + y <= 26:
                c.put(x, y, wh[5])
            else:
                c.put(x, y, cw[5])

    c.hline(5, 10, 22, cw[1])  # crisp overhang shadow onto floating bowl

    return c.save("mo2k-c04-toilet-wall-hung")


def build_urinal_modern() -> Path:
    """1x2 (16x32) Class A: 공용 센서형 소변기."""
    c = Canvas(1, 2)
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    pv = R["pavement"]
    gl = R["glass"]
    rd = R["red"]

    # Subtle floor/lower-wall drop shadow below floating urinal
    c.ellipse_fill(8.0, 29.5, 4.2, 1.3, pv[1])

    # Top chrome infrared auto-flush sensor box (x=5..10, y=2..7)
    c.rect(5, 2, 10, 7, st[1])
    c.rect(6, 3, 9, 4, st[5])
    c.put(6, 3, st[6])
    # Dark IR sensor window + red infrared lens glint
    c.rect(6, 5, 9, 6, ku[0])
    c.put(7, 5, rd[3])
    c.put(8, 6, ku[2])
    # Chrome vertical flush pipe entering top of urinal (y=8..10)
    c.vline(6, 8, 10, st[1])
    c.vline(7, 8, 10, st[6])
    c.vline(8, 8, 10, st[3])
    c.vline(9, 8, 10, st[1])

    # Contoured porcelain urinal body (tapered upper hood y=10..15 flaring to lower catch basin y=16..27)
    urinal_spans = {
        10: (5, 10),
        11: (4, 11),
        12: (4, 11),
        13: (3, 12),
        14: (3, 12),
        15: (3, 12),
        16: (3, 12),
        17: (3, 12),
        18: (3, 12),
        19: (3, 12),
        20: (3, 12),
        21: (3, 12),
        22: (3, 12),
        23: (3, 12),
        24: (3, 12),
        25: (4, 11),
        26: (4, 11),
        27: (5, 10),
    }
    for y, (x0, x1) in urinal_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (10, 27):
                c.put(x, y, cw[0])
            elif x <= x0 + 1:
                c.put(x, y, wh[6] if y < 22 else wh[5])
            elif x <= 7:
                c.put(x, y, wh[5])
            elif x == x1 - 1:
                c.put(x, y, cw[2] if y > 15 else cw[3])
            else:
                c.put(x, y, cw[4])

    # Class A 4px top porcelain hood shine (y=11..14)
    c.hline(5, 9, 11, wh[6])
    c.hline(4, 9, 12, wh[6])
    c.hline(5, 10, 14, wh[6])

    # Sculpted recessed inner porcelain basin (narrows at top spreader, widens at bottom catch bowl)
    for y in range(15, 24):
        ix0, ix1 = (6, 9) if y <= 16 else (5, 10)
        for x in range(ix0, ix1 + 1):
            if y == 15:
                c.put(x, y, cw[1])  # spreader hood overhang shadow
            elif x == ix0:
                c.put(x, y, cw[2])
            elif x == ix1 - 1:
                c.put(x, y, gl[6] if y < 22 else cw[4])  # glazed wet sheen
            else:
                c.put(x, y, cw[3])

    # Porcelain drain grate dots at bottom of basin (y=22..23)
    c.put(7, 22, cw[0])
    c.put(8, 22, cw[0])
    c.put(7, 23, st[3])
    c.put(8, 23, cw[1])

    # Projecting rounded lower catch-bowl rim (y=24..26)
    c.hline(4, 10, 24, wh[6])
    c.put(11, 24, cw[4])
    c.hline(5, 10, 25, cw[4])
    c.put(5, 25, wh[5])
    c.hline(5, 10, 26, cw[2])

    return c.save("mo2k-c04-urinal-modern")


def build_toilet_stall_part() -> Path:
    """2x3 (32x48) Class B: 공용 화장실 칸막이 문 (slim phenolic partition + indicator lock)."""
    c = Canvas(2, 3)
    ib = R["ibushi"]
    ku = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    pv = R["pavement"]
    rd = R["red"]
    gr = R["green"]

    # Ground shadows under left & right pilaster pedestals + recessed dark stall interior shadow
    c.rect(2, 44, 29, 46, pv[0])
    c.rect(8, 41, 23, 45, pv[0])  # under-door open foot clearance
    # Subtle hint of white porcelain toilet base inside stall
    c.rect(14, 41, 18, 42, cw[2])
    c.hline(14, 18, 43, cw[1])

    # Top brushed-aluminum anti-sag headrail brace (Class B slim: 2px top y=3..4 + 2px front y=5..6)
    c.rect(1, 2, 30, 7, st[1])
    c.hline(2, 29, 3, st[6])
    c.hline(2, 29, 4, st[5])
    c.hline(2, 29, 5, st[4])
    c.hline(2, 29, 6, st[2])

    # Left pilaster column (x=2..7, y=7..41) & Right pilaster column (x=24..29, y=7..41)
    for px0, px1 in ((2, 7), (24, 29)):
        c.rect(px0, 7, px1, 41, ku[1])
        c.rect(px0 + 1, 8, px1 - 1, 40, ib[4])
        c.vline(px0 + 1, 8, 40, ib[5])
        c.vline(px1 - 1, 8, 40, ib[3])
        c.hline(px0 + 1, px1 - 1, 8, ku[2])
        # Stainless steel pedestal leg & floor shoe mount (y=41..46)
        c.rect(px0 + 1, 41, px1 - 1, 46, st[1])
        c.vline(px0 + 2, 41, 45, st[6])
        c.vline(px0 + 3, 41, 45, st[4])
        c.hline(px0 + 1, px1 - 1, 45, st[5])

    # Center cubicle door panel (x=8..23, y=8..40 — Class B slim laminate panel)
    c.rect(8, 8, 23, 40, ku[1])
    c.hline(9, 22, 9, ib[6])  # slim 1px top door bevel
    for y in range(10, 40):
        for x in range(9, 23):
            if x == 9:
                col = ib[5]
            elif x == 22 or y == 39:
                col = ib[3]
            elif x + (y // 3) < 22:
                col = ib[5]
            else:
                col = ib[4]
            c.put(x, y, col)

    # Brushed steel restroom pictogram plaque on upper center door (x=13..18, y=13..19)
    c.rect(13, 13, 18, 19, st[1])
    c.rect(14, 14, 17, 18, st[5])
    # Tiny dark person pictogram inside plaque (head + torso)
    c.put(15, 15, ku[1])
    c.put(16, 15, st[6])
    c.hline(15, 16, 17, ku[1])

    # Two brushed-chrome barrel hinges on left door gap (x=7..8)
    for hy in (13, 32):
        c.rect(7, hy, 8, hy + 2, st[1])
        c.put(7, hy + 1, st[6])
        c.put(8, hy + 1, st[4])

    # Red/Green Occupancy Indicator Lock & Rotary Latch on right edge (x=18..23, y=23..27)
    c.rect(18, 23, 23, 27, st[1])
    c.rect(19, 24, 22, 26, st[5])
    c.put(19, 24, st[6])
    # Split green/red occupancy status window
    c.put(20, 25, gr[4])
    c.put(21, 25, rd[3])
    # Brushed steel lever handle extending left
    c.hline(16, 19, 25, st[6])
    c.hline(16, 19, 26, st[2])

    return c.save("mo2k-c04-toilet-stall-part")


def build_hand_dryer_jet() -> Path:
    """1x2 (16x32) Class A: 고속 제트 핸드드라이어 (Dyson Airblade hands-in vertical trough)."""
    c = Canvas(1, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    ku = R["kuro"]
    bl = R["blue"]
    gl = R["glass"]
    pv = R["pavement"]

    # Lower wall cast shadow
    c.rect(4, 28, 13, 29, pv[1])
    c.hline(5, 12, 30, pv[0])

    # Rear silver motor backplate rising at top (x=3..12, y=3..12)
    c.rect(3, 3, 12, 12, st[1])
    # Class A 4px 3/4 angled silver top hood (y=4..7)
    c.rect(4, 4, 11, 7, st[5])
    c.hline(4, 10, 4, st[6])
    c.hline(4, 11, 7, wh[5])  # front hood lip
    # Status panel + glowing cyan-blue ready LEDs
    c.rect(4, 8, 11, 9, st[3])
    c.put(6, 8, gl[5])
    c.put(7, 8, bl[4])
    c.put(9, 8, gl[5])

    # Outer casing + dark vertical hands-in air-blade trough (x=2..13, y=10..28)
    c.rect(2, 10, 13, 28, st[1])
    c.rect(4, 10, 11, 15, ku[0])
    # Laser-blue air-blade nozzle slits inside trough
    c.hline(4, 11, 10, bl[4])
    c.hline(5, 10, 14, gl[5])
    # Brushed silver side fins flanking hand-insertion trough
    c.vline(3, 10, 15, st[5])
    c.vline(12, 10, 15, st[3])
    c.put(3, 10, st[6])

    # Iconic Dyson U-curved front polycarbonate white-silver shield (side peaks y=14, center dip y=16)
    c.put(3, 14, wh[6])
    c.put(4, 15, wh[6])
    c.hline(5, 10, 16, wh[6])
    c.put(11, 15, cw[5])
    c.put(12, 14, st[4])

    for y in range(16, 27):
        c.put(3, y, st[4])
        c.put(4, y, wh[6])
        if y >= 17:
            c.put(5, y, wh[6] if y < 23 else wh[5])
            c.put(6, y, wh[5])
            c.put(7, y, wh[5])
            c.put(8, y, cw[5])
            c.put(9, y, cw[4])
            c.put(10, y, cw[3])
        c.put(11, y, st[3])
        c.put(12, y, st[2])

    # Center metallic badge bar & vertical sculpted ridge
    c.hline(6, 9, 19, st[3])
    c.vline(7, 21, 25, cw[4])
    # Brushed silver bottom drip-guard apron (y=26..27)
    c.hline(3, 12, 26, st[4])
    c.hline(3, 12, 27, st[2])
    c.put(4, 26, st[6])
    c.put(5, 26, st[5])

    return c.save("mo2k-c04-hand-dryer-jet")


def build_tp_stand_holder() -> Path:
    """1x2 (16x32) Class C: 스탠드 휴지걸이 & 예비롤 (matte-black tubular pole + 3 spare rolls)."""
    c = Canvas(1, 2)
    ku = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    sw = R["straw"]
    pv = R["pavement"]

    # Ground shadow + weighted matte-black elliptical disc base (y=26..30)
    c.ellipse_fill(8.5, 29.3, 5.2, 1.8, pv[0])
    c.ellipse_fill(7.5, 28.2, 4.8, 2.1, ku[0])
    c.ellipse_fill(7.5, 27.8, 3.8, 1.4, ku[2])
    c.hline(5, 8, 27, ku[4])

    # Main left vertical matte-black tubular pole (x=3..4, y=6..28)
    c.vline(3, 6, 28, ku[3])
    c.vline(4, 6, 28, ku[0])
    # Top horizontal dispenser arm passing into roll core (x=4..13, y=6..7)
    c.hline(4, 6, 6, ku[3])
    c.hline(4, 6, 7, ku[0])

    # Active round white toilet paper roll on bar (x=6..12, y=4..9)
    c.rect(6, 4, 12, 9, cw[0])
    c.rect(7, 5, 11, 8, wh[5])
    c.hline(7, 10, 5, wh[6])  # bright top curve of cylinder
    c.hline(7, 10, 6, wh[6])
    c.hline(7, 11, 8, cw[4])  # underside roll shadow curve
    # Right circular end of roll showing cardboard core & black bar tip
    c.vline(11, 5, 8, cw[3])
    c.put(11, 6, sw[2])
    c.put(12, 6, ku[3])
    c.put(13, 6, ku[4])  # black stopper finial poking through

    # Loose white toilet-paper sheet hanging down from front of roll (x=6..10, y=9..13)
    c.hline(7, 10, 9, cw[2])  # crease where sheet leaves roll
    c.vline(6, 9, 12, cw[0])
    c.vline(10, 9, 12, cw[0])
    c.rect(7, 10, 9, 12, wh[6])
    c.put(8, 10, cw[4])  # subtle perforation dot
    # Crisp angled/serrated bottom paper tear edge
    c.put(7, 13, cw[0])
    c.put(8, 12, wh[5])
    c.put(8, 13, cw[0])
    c.put(9, 13, cw[0])

    # Reserve spindle holding 3 stacked spare white rolls at base (x=7..12, y=15..27)
    c.put(9, 14, ku[3])
    c.put(10, 14, ku[0])

    for idx, ry0 in enumerate((15, 19, 23)):
        ry1 = ry0 + 4
        c.rect(7, ry0, 12, ry1, cw[0])
        c.rect(8, ry0 + 1, 11, ry1 - 1, wh[5])
        c.vline(8, ry0 + 1, ry1 - 1, wh[6])
        c.vline(11, ry0 + 1, ry1 - 1, cw[3])
        if idx == 0:
            c.hline(8, 11, ry0, cw[0])
            c.hline(8, 11, ry0 + 1, wh[6])
            c.put(9, ry0 + 1, sw[2])  # top roll hollow cardboard core
            c.put(10, ry0 + 1, sw[1])
        else:
            c.hline(8, 11, ry0, cw[2])

    return c.save("mo2k-c04-tp-stand-holder")


def build_toilet_brush_bin() -> Path:
    """1x1 (16x16) Class A: 욕실 휴지통 & 솔 세트."""
    c = Canvas(1, 1)
    st = R["steel"]
    ku = R["kuro"]
    wh = R["white"]
    pv = R["pavement"]

    # Ground shadow tying the two brushed-steel cylinders
    c.hline(2, 14, 14, pv[1])
    c.hline(3, 13, 15, pv[0])

    # Left: Brushed-steel lidded mini pedal wastebasket (x=1..9, y=2..14)
    c.hline(3, 7, 2, st[1])
    c.rect(2, 3, 8, 6, st[1])
    c.vline(1, 4, 13, st[1])
    c.vline(9, 4, 13, st[1])
    c.hline(2, 8, 14, st[1])
    # Domed 3/4 elliptical lid cap (y=3..6)
    c.hline(3, 7, 3, st[5])
    c.put(4, 3, st[6])
    c.hline(2, 8, 4, st[6])
    c.put(7, 4, st[5])
    c.put(8, 4, st[4])
    c.hline(2, 8, 5, wh[5])  # crisp front lid rim
    c.hline(2, 8, 6, st[2])  # lid overhang seam

    # Cylindrical brushed-steel bin body (y=7..13, x=2..8)
    for y in range(7, 14):
        c.put(2, y, st[4])
        c.put(3, y, st[6])
        c.put(4, y, wh[5] if y < 11 else st[6])
        c.put(5, y, st[5])
        c.put(6, y, st[4])
        c.put(7, y, st[3])
        c.put(8, y, st[2])
    # Mini foot pedal at front bottom
    c.put(4, 14, ku[3])
    c.put(5, 14, st[5])
    c.put(6, 14, ku[1])

    # Right: Cylindrical toilet brush holder + vertical brush handle (x=10..14, y=1..13)
    c.put(12, 1, ku[2])
    c.put(12, 2, ku[1])
    c.vline(12, 3, 6, st[6])
    c.vline(13, 3, 5, st[2])

    c.rect(10, 6, 14, 13, st[1])
    c.hline(11, 13, 6, st[5])
    c.put(12, 6, st[6])
    c.hline(11, 13, 7, ku[1])
    c.hline(11, 13, 8, st[6])

    for y in range(9, 13):
        c.put(11, y, st[6])
        c.put(12, y, st[4])
        c.put(13, y, st[3])

    return c.save("mo2k-c04-toilet-brush-bin")


def build_baby_changing_tbl() -> Path:
    """2x2 (32x32) Class A: 벽접이식 기저귀 교환대 (fold-down cream station + safety strap)."""
    c = Canvas(2, 2)
    cr = R["cream"]
    wh = R["white"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    or_ = R["orange"]
    tl = R["teal"]
    pv = R["pavement"]

    # Cast shadow on wall/floor below folded-down tray
    c.rect(4, 27, 28, 29, pv[1])
    c.hline(6, 27, 30, pv[0])

    # Rear wall-mounted molded housing (x=4..27, y=2..14)
    c.rect(4, 3, 27, 14, cr[0])
    c.hline(5, 26, 2, cr[0])
    # Class A 4px rounded wall-unit top cap (y=3..6)
    c.hline(5, 26, 3, wh[6])
    c.rect(5, 4, 26, 5, cr[6])
    c.hline(5, 26, 6, wh[6])
    # Rear housing face with dual sanitary bed-liner dispensers + teal baby emblem
    c.rect(5, 7, 26, 13, cr[5])
    c.hline(5, 26, 7, cr[3])
    for lx0 in (7, 19):
        c.rect(lx0, 8, lx0 + 5, 11, cr[2])
        c.rect(lx0 + 1, 9, lx0 + 4, 10, wh[6])
    c.rect(14, 8, 17, 11, tl[3])
    c.put(15, 9, wh[6])
    c.put(16, 10, wh[6])

    # Folded-down horizontal contoured changing tray (x=2..29, y=13..27)
    c.rect(2, 14, 29, 26, cr[0])
    c.hline(3, 28, 13, cr[0])
    c.hline(3, 28, 27, cr[0])

    # Deep 3/4 horizontal bed top surface (y=14..22)
    c.rect(3, 14, 28, 22, cr[6])
    c.hline(3, 28, 14, wh[6])
    c.rect(3, 15, 4, 21, wh[6])
    c.rect(27, 15, 28, 21, cr[5])

    # Ergonomic rounded-corner concave mattress well (x=5..26, y=15..21)
    c.rect(5, 15, 26, 21, cr[5])
    c.hline(6, 25, 15, cr[3])
    c.vline(5, 16, 20, cr[4])
    c.put(5, 15, cr[6])  # rounded concave corners
    c.put(26, 15, cr[6])
    c.put(5, 21, cr[6])
    c.put(26, 21, cr[6])
    c.put(6, 16, cr[4])
    c.put(25, 16, cr[4])
    c.hline(6, 25, 21, wh[6])
    for rx in range(8, 24, 3):
        c.put(rx, 16, cr[3])

    # Steel side hinge arms connecting rear wall unit to tray bolsters
    c.rect(4, 11, 5, 15, st[2])
    c.vline(4, 11, 14, st[5])
    c.rect(26, 11, 27, 15, st[2])
    c.vline(26, 11, 14, st[4])

    # Front rounded polyethylene lip & apron (y=22..26)
    c.hline(3, 28, 22, wh[6])
    c.hline(3, 28, 23, cr[5])
    c.rect(3, 24, 28, 26, cr[3])
    c.hline(4, 27, 26, cr[2])
    c.rect(22, 24, 25, 25, yl[4])
    c.put(22, 24, or_[4])
    c.put(3, 25, st[4])
    c.put(28, 25, st[3])

    # High-contrast black safety restraint strap + quick-release yellow/orange buckle
    c.rect(14, 14, 17, 23, ku[1])
    c.vline(15, 14, 23, ku[2])
    c.rect(14, 17, 17, 19, ku[0])
    c.put(15, 18, yl[4])
    c.put(16, 18, or_[4])

    return c.save("mo2k-c04-baby-changing-tbl")


def build_paper_towel_disp() -> Path:
    """1x2 (16x32) Class A: 벽걸이 페이퍼타월 디스펜서."""
    c = Canvas(1, 2)
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    pv = R["pavement"]

    # Wall drop shadow below cabinet & protruding towel
    c.rect(3, 24, 14, 28, pv[1])
    c.hline(4, 13, 29, pv[0])

    # Brushed stainless steel wall cabinet (x=2..13, y=4..23)
    c.rect(2, 4, 13, 23, st[0])

    # Class A 5px 3/4 top face (y=5..9)
    c.rect(3, 5, 12, 8, st[5])
    c.hline(3, 11, 5, st[6])
    c.vline(3, 5, 8, st[6])
    c.put(7, 6, st[2])  # key-lock cylinder
    c.put(8, 6, st[3])
    c.hline(3, 12, 9, wh[5])  # crisp front top bevel

    # Brushed stainless front door face (y=10..22, x=3..12)
    c.hline(3, 12, 10, st[3])
    for y in range(11, 22):
        for x in range(3, 13):
            s = x + (y - 11) // 2
            if x == 3:
                col = st[6]
            elif s <= 8:
                col = st[5]
            elif s <= 12:
                col = st[4]
            else:
                col = st[3]
            c.put(x, y, col)

    # Vertical paper-level sight window on right (x=10, y=12..18)
    c.vline(10, 12, 14, ku[1])
    c.vline(10, 15, 18, wh[5])
    c.vline(11, 12, 18, st[2])

    # Bottom dispense slot recess (y=21..23, x=4..11)
    c.rect(4, 21, 11, 23, st[1])
    c.hline(4, 11, 21, ku[0])

    # Crisp white C-fold paper towel sheet peeking/angling out (x=4..11, y=22..27)
    c.rect(4, 22, 11, 24, cw[0])
    c.rect(5, 22, 10, 24, wh[6])
    c.vline(9, 22, 24, cw[5])
    c.vline(10, 22, 24, cw[4])
    # Angled triangular folded towel flap peeking down on left-center
    c.hline(4, 10, 25, cw[0])
    c.hline(5, 9, 25, wh[6])
    c.put(9, 25, cw[4])
    c.hline(5, 9, 26, cw[0])
    c.hline(6, 8, 26, wh[5])
    c.hline(6, 8, 27, cw[0])

    return c.save("mo2k-c04-paper-towel-disp")


def render_preview_4x(paths: list[Path]) -> None:
    """Render a clean 4x inspection contact sheet on mid-dark neutral checkerboard."""
    scale = 4
    pad = 16
    cols = 5
    cell_w = 32 * scale + pad * 2
    cell_h = 48 * scale + pad * 2
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (46, 48, 62, 255))

    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        gx = (idx % cols) * cell_w
        gy = (idx // cols) * cell_h
        ox = gx + (cell_w - up.width) // 2
        oy = gy + (cell_h - up.height) // 2
        grid_bg = Image.new("RGBA", (up.width, up.height), (58, 60, 76, 255))
        gpx = grid_bg.load()
        for yy in range(up.height):
            for xx in range(up.width):
                if ((xx // (16 * scale)) + (yy // (16 * scale))) % 2 == 1:
                    gpx[xx, yy] = (66, 68, 86, 255)
        sheet.alpha_composite(grid_bg, (ox, oy))
        sheet.alpha_composite(up, (ox, oy))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    builders = [
        build_toilet_bidet_kr,
        build_toilet_tankless,
        build_toilet_wall_hung,
        build_urinal_modern,
        build_toilet_stall_part,
        build_hand_dryer_jet,
        build_tp_stand_holder,
        build_toilet_brush_bin,
        build_baby_changing_tbl,
        build_paper_towel_disp,
    ]
    paths = [fn() for fn in builders]
    render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites and {PREVIEW_PATH.name}")


if __name__ == "__main__":
    main()
