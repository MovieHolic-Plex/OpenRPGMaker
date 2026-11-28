#!/usr/bin/env python3
"""OGv2 Wave-2 Agent 10: 6 Hero Centerpieces for Lowest-Density Genre Bundles.

Pure 1-Pass procedural pixel-art generator strictly locked to `fable-city.json`
(pv == 0, av == 0, pure_black == 0).

Outputs (1x PNGs into tiledata/genre-boost-ogv2/pieces/):
  1. wr-ogv2-scrap-generator.png     (48x48, wasteland_ruins)
  2. sk-ogv2-aether-waystone.png     (48x48, sky_island)
  3. pr-ogv2-mammoth-totem-fire.png  (48x48, prehistoric)
  4. sp-ogv2-brass-boiler-engine.png (48x48, steampunk_city)
  5. gm-ogv2-pipe-organ-altar.png    (48x48, gothic_manor)
  6. pi-ogv2-captain-chart-chest.png (48x32, pirate_isles)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata" / "genre-boost-ogv2" / "pieces"

sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black found in ramp {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, width: int, height: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = width
        self.h = height
        self.ramps = ramps
        self.buf: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (width * height)

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r = self.ramps[ramp]
        i = max(0, min(len(r) - 1, idx))
        return r[i]

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = self.c(ramp, idx)

    def erase(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = (0, 0, 0, 0)

    def get_opaque(self, x: int, y: int) -> bool:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x][3] == 255
        return False

    def hline(self, x1: int, x2: int, y: int, ramp: str, idx: int) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, ramp, idx)

    def vline(self, x: int, y1: int, y2: int, ramp: str, idx: int) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, ramp, idx)

    def rect(self, x1: int, y1: int, x2: int, y2: int, ramp: str, idx: int) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, ramp, idx)

    def box_outline(self, x1: int, y1: int, x2: int, y2: int, ramp: str, idx: int, bevel: bool = False) -> None:
        if bevel:
            self.hline(x1 + 1, x2 - 1, y1, ramp, idx)
            self.hline(x1 + 1, x2 - 1, y2, ramp, idx)
            self.vline(x1, y1 + 1, y2 - 1, ramp, idx)
            self.vline(x2, y1 + 1, y2 - 1, ramp, idx)
        else:
            self.hline(x1, x2, y1, ramp, idx)
            self.hline(x1, x2, y2, ramp, idx)
            self.vline(x1, y1, y2, ramp, idx)
            self.vline(x2, y1, y2, ramp, idx)

    def line(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, ramp, idx)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, ramp: str, idx: int) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, ramp, idx)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        im.save(path, format="PNG")


# ============================================================================
# 1. wr-ogv2-scrap-generator.png (48x48, wasteland_ruins)
# ============================================================================
def build_scrap_generator(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, ramps)

    # Ground contact shadow under skid rails and oil drums
    cv.ellipse_fill(18.0, 44.0, 15.5, 2.2, "kuro", 0)
    cv.ellipse_fill(38.5, 43.0, 7.0, 2.2, "kuro", 0)
    cv.hline(5, 31, 45, "asphalt", 0)
    cv.hline(34, 44, 44, "asphalt", 0)

    # --- Dark diesel exhaust smoke puffs (y=2..12) ---
    smoke_puffs = [
        (10.5, 9.5, 2.4, 1.8),
        (13.5, 6.8, 3.2, 2.3),
        (18.0, 4.5, 4.0, 2.4),
        (22.0, 3.3, 2.5, 1.5),
    ]
    for cx, cy, rx, ry in smoke_puffs:
        cv.ellipse_fill(cx, cy, rx, ry, "kuro", 2)
    for cx, cy, rx, ry in smoke_puffs:
        cv.ellipse_fill(cx - 0.5, cy - 0.4, rx * 0.78, ry * 0.75, "asphalt", 3)
        cv.ellipse_fill(cx - 0.9, cy - 0.7, rx * 0.45, ry * 0.45, "kuro", 4)
    # Crisp upper smoke highlights & dispersed soot pixels
    cv.px(16, 2, "kuro", 5)
    cv.px(17, 2, "kuro", 5)
    cv.px(12, 5, "kuro", 4)
    cv.px(24, 3, "asphalt", 2)

    # --- Tall rusted exhaust pipe on left-rear (x=8..11, y=9..20) ---
    cv.rect(8, 10, 11, 19, "rooftile", 1)
    cv.vline(8, 10, 19, "kuro", 0)
    cv.vline(9, 10, 19, "rooftile", 3)
    cv.vline(10, 11, 19, "steel", 3)
    cv.vline(11, 10, 19, "steel", 0)
    # Hinged angled rain-flapper cap at top of stack
    cv.hline(7, 11, 9, "steel", 4)
    cv.px(7, 8, "steel", 5)
    cv.px(12, 10, "steel", 2)
    # Perforated muffler heat-shield cage (y=13..18)
    cv.rect(7, 13, 12, 18, "rooftile", 2)
    cv.vline(7, 13, 18, "rooftile", 0)
    cv.vline(12, 13, 18, "kuro", 0)
    cv.vline(8, 13, 18, "rooftile", 4)
    for yy in (14, 16, 17):
        cv.px(9, yy, "kuro", 0)
        cv.px(11, yy, "kuro", 0)

    # --- Bolted steel skid rails at base (x=2..32, y=38..44) ---
    # Angled sled runners
    cv.hline(3, 31, 39, "steel", 4)
    cv.hline(2, 32, 40, "steel", 3)
    cv.hline(2, 32, 41, "kuro", 1)
    cv.hline(3, 31, 42, "steel", 2)
    cv.hline(4, 30, 43, "kuro", 0)
    cv.px(2, 39, "steel", 2)
    cv.px(32, 39, "steel", 1)
    # Rust patches & heavy bolts along skid rail
    for rx in (8, 9, 19, 20, 21, 27, 28):
        cv.px(rx, 40, "rooftile", 3)
        cv.px(rx, 42, "rooftile", 2)
    for bx in (5, 11, 16, 23, 29):
        cv.px(bx, 40, "steel", 6)
        cv.px(bx, 41, "kuro", 0)

    # --- Main Diesel Generator Body (x=4..30, y=14..39) ---
    # 3/4 Top Hood Plane (x=5..29, y=14..22)
    cv.rect(5, 15, 29, 22, "steel", 3)
    cv.hline(6, 28, 14, "steel", 1)
    cv.vline(4, 16, 22, "steel", 0)
    cv.vline(30, 16, 22, "kuro", 0)
    # Top-left bright bevel & corrugated ribs
    cv.hline(6, 28, 15, "steel", 5)
    cv.vline(5, 16, 21, "steel", 4)
    for gy in (17, 19):
        cv.hline(6, 17, gy, "steel", 2)
        cv.hline(6, 17, gy + 1, "steel", 4)
    # Welded scrap-iron rust patch plate on top hood (x=15..26, y=16..21)
    cv.rect(15, 16, 25, 20, "rooftile", 3)
    cv.hline(15, 25, 16, "rooftile", 5)
    cv.vline(15, 16, 20, "rooftile", 4)
    cv.hline(15, 25, 20, "rooftile", 1)
    for rx, ry in ((16, 17), (24, 17), (16, 19), (24, 19)):
        cv.px(rx, ry, "steel", 6)
    # Brass radiator cap on front-left of hood
    cv.rect(6, 16, 8, 18, "yellow", 3)
    cv.px(7, 16, "yellow", 5)
    cv.px(8, 18, "rooftile", 1)
    # Cylindrical air-intake canister on upper-right of hood (x=22..29, y=12..17)
    cv.rect(22, 12, 28, 16, "steel", 2)
    cv.hline(23, 27, 11, "steel", 0)
    cv.hline(23, 27, 12, "steel", 5)
    cv.vline(21, 13, 16, "steel", 0)
    cv.vline(29, 13, 16, "kuro", 0)
    for xx in range(23, 28, 2):
        cv.vline(xx, 13, 15, "kuro", 1)
    cv.hline(22, 28, 16, "rooftile", 2)

    # Front / Side Vertical Casing (x=4..30, y=22..38)
    cv.hline(5, 29, 22, "steel", 5)
    cv.rect(5, 23, 29, 38, "steel", 2)
    cv.vline(4, 22, 38, "kuro", 0)
    cv.vline(30, 22, 38, "kuro", 0)
    cv.hline(5, 29, 38, "kuro", 1)

    # Left Bay: Weathered Rusted Radiator Frame & Louvers (x=5..15, y=23..37)
    cv.rect(5, 23, 15, 37, "rooftile", 2)
    cv.vline(5, 23, 37, "rooftile", 4)
    cv.hline(5, 15, 23, "rooftile", 4)
    cv.vline(15, 23, 37, "rooftile", 1)
    # Recessed dark radiator louver grille
    cv.rect(7, 25, 13, 35, "kuro", 0)
    for ly in range(26, 35, 2):
        cv.hline(7, 13, ly, "steel", 3)
        cv.px(7, ly, "steel", 4)
        cv.px(12, ly, "rooftile", 3)
    # Vertical center grille bar & rust streak below radiator
    cv.vline(10, 25, 35, "steel", 1)
    cv.vline(9, 36, 38, "rooftile", 1)
    cv.px(10, 36, "rooftile", 3)

    # Right Bay: Yellow/Black Hazard Panel, Gauges & Switchgear (x=16..29, y=23..37)
    cv.vline(16, 23, 38, "kuro", 0)
    # Top hazard chevron band (y=23..24) & lower hazard band (y=36..37)
    for hx in range(17, 30):
        is_yel = ((hx + 0) % 4) < 2
        cv.px(hx, 23, "yellow" if is_yel else "kuro", 4 if is_yel else 0)
        is_yel2 = ((hx + 1) % 4) < 2
        cv.px(hx, 24, "yellow" if is_yel2 else "kuro", 3 if is_yel2 else 1)
        cv.px(hx, 36, "yellow" if is_yel else "kuro", 4 if is_yel else 0)
        cv.px(hx, 37, "yellow" if is_yel2 else "kuro", 2 if is_yel2 else 0)

    # Recessed dark control box (x=17..28, y=25..35)
    cv.rect(17, 25, 28, 35, "kuro", 1)
    cv.box_outline(17, 25, 28, 35, "steel", 1)
    # Left analog gauge (x=18..21, y=26..29)
    cv.rect(18, 26, 21, 29, "white", 5)
    cv.px(18, 26, "steel", 2)
    cv.px(21, 26, "steel", 2)
    cv.px(18, 29, "steel", 1)
    cv.px(21, 29, "steel", 1)
    cv.px(19, 27, "white", 6)
    cv.px(20, 27, "red", 3)
    cv.px(19, 28, "kuro", 1)
    # Right analog gauge (x=23..26, y=26..29)
    cv.rect(23, 26, 26, 29, "white", 5)
    cv.px(23, 26, "steel", 2)
    cv.px(26, 26, "steel", 2)
    cv.px(23, 29, "steel", 1)
    cv.px(26, 29, "steel", 1)
    cv.px(24, 27, "white", 6)
    cv.px(25, 28, "red", 3)
    cv.px(24, 28, "kuro", 1)
    # Emergency red stop button, indicator lamp & toggle breakers
    cv.rect(18, 31, 19, 32, "red", 4)
    cv.px(18, 31, "red", 5)
    cv.px(21, 31, "green", 4)
    cv.px(22, 31, "steel", 5)
    cv.px(22, 32, "steel", 3)
    # Copper output busbar lugs (x=24..27, y=32..34)
    cv.rect(24, 32, 25, 34, "orange", 4)
    cv.rect(26, 32, 27, 34, "rooftile", 4)

    # --- Two Dented Red / Rusted Fuel Drums on Right (x=31..45, y=18..43) ---
    # Drum 1 (Rear-right weathered rusted iron drum: x=31..41, y=18..36)
    cv.rect(32, 20, 40, 35, "rooftile", 2)
    cv.vline(31, 21, 34, "kuro", 0)
    cv.vline(41, 21, 34, "kuro", 0)
    cv.vline(32, 21, 34, "rooftile", 4)
    cv.vline(33, 21, 34, "rooftile", 3)
    cv.vline(34, 21, 34, "steel", 3)
    cv.vline(35, 21, 34, "steel", 2)
    cv.vline(39, 21, 34, "rooftile", 1)
    cv.vline(40, 21, 34, "kuro", 1)
    # Rear drum 3/4 elliptical top (y=18..21)
    cv.ellipse_fill(36.0, 19.8, 4.8, 2.0, "steel", 1)
    cv.ellipse_fill(36.0, 19.8, 3.8, 1.3, "rooftile", 3)
    cv.hline(33, 39, 18, "steel", 4)
    cv.px(35, 19, "kuro", 0)
    cv.px(38, 20, "steel", 5)
    # Rear drum horizontal rib
    cv.hline(32, 40, 25, "steel", 4)
    cv.hline(32, 40, 26, "rooftile", 1)

    # Drum 2 (Front-right dented red & rusted oil drum: x=34..45, y=24..43)
    for yy in range(27, 43):
        # Dented profile at y=33..35 on left side
        dent = 1 if 33 <= yy <= 35 else 0
        lx = 34 + dent
        rx = 45
        cv.px(lx, yy, "red", 0)
        cv.px(lx + 1, yy, "red", 3)
        cv.px(lx + 2, yy, "red", 4)
        cv.px(lx + 3, yy, "red", 4)
        for mx in range(lx + 4, 42):
            cv.px(mx, yy, "red", 2)
        cv.px(42, yy, "red", 1)
        cv.px(43, yy, "rooftile", 1)
        cv.px(44, yy, "red", 0)
        cv.px(rx, yy, "kuro", 0)

    # Rust scrapes & dent shadow on red drum
    cv.rect(36, 33, 39, 36, "rooftile", 3)
    cv.px(36, 33, "rooftile", 5)
    cv.px(38, 35, "rooftile", 1)
    cv.rect(41, 38, 43, 41, "rooftile", 2)
    # Drum rolling ribs (y=31..32 and y=37..38)
    cv.hline(35, 44, 31, "red", 5)
    cv.hline(35, 44, 32, "red", 1)
    cv.hline(35, 44, 37, "red", 4)
    cv.hline(35, 44, 38, "red", 0)
    # Hazard yellow stencil diamond on front of red drum
    cv.px(40, 33, "yellow", 5)
    cv.hline(39, 41, 34, "yellow", 4)
    cv.px(40, 34, "kuro", 0)
    cv.px(40, 35, "yellow", 3)
    # Bottom curved rim of front drum
    cv.hline(35, 44, 42, "red", 1)
    cv.hline(36, 43, 43, "kuro", 0)

    # Front drum 3/4 elliptical top lid (x=34..45, y=24..28)
    cv.ellipse_fill(39.5, 26.0, 5.5, 2.3, "red", 0)
    cv.ellipse_fill(39.5, 26.0, 4.6, 1.6, "red", 2)
    cv.hline(36, 43, 24, "red", 5)
    cv.hline(35, 44, 27, "steel", 4)
    cv.px(37, 26, "kuro", 0)
    cv.px(42, 26, "steel", 5)

    # --- Braided Fuel Hose & Heavy Copper Jumper Cables ---
    # Fuel transfer hose from front drum bung (37,26) into generator side manifold (30,28)
    cv.line(37, 26, 34, 24, "kuro", 1)
    cv.line(34, 24, 30, 27, "kuro", 1)
    cv.px(35, 24, "steel", 4)
    cv.px(32, 25, "steel", 3)
    cv.rect(29, 26, 30, 28, "yellow", 3)

    # Thick copper jumper cables snaking from panel lugs (24..27, 34) across front & to drum ground
    cable1 = [(24, 34), (24, 37), (25, 40), (27, 42), (30, 42), (33, 40), (35, 38)]
    for i in range(len(cable1) - 1):
        cv.line(cable1[i][0], cable1[i][1], cable1[i + 1][0], cable1[i + 1][1], "orange", 4)
    for cx, cy in ((25, 39), (28, 42), (32, 41)):
        cv.px(cx, cy, "orange", 5)
    for cx, cy in ((25, 41), (29, 43), (33, 41)):
        cv.px(cx, cy, "rooftile", 1)

    cable2 = [(27, 34), (28, 37), (30, 39), (32, 38), (34, 35)]
    for i in range(len(cable2) - 1):
        cv.line(cable2[i][0], cable2[i][1], cable2[i + 1][0], cable2[i + 1][1], "rooftile", 4)
    cv.px(28, 36, "rooftile", 5)
    cv.px(35, 38, "red", 4)  # Alligator clamp

    return cv


# ============================================================================
# 2. sk-ogv2-aether-waystone.png (48x48, sky_island)
# ============================================================================
def build_aether_waystone(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, ramps)

    # Soft ground contact shadow under stepped marble altar
    cv.ellipse_fill(23.5, 43.8, 17.5, 2.6, "kuro", 0)
    cv.hline(9, 38, 45, "pavement", 0)

    # --- Tier 1: Lower Stepped White-Marble & Gold Pedestal (x=6..41, y=36..44) ---
    # Octagonal 3/4 top step plane (y=36..39)
    for yy in range(36, 40):
        inset = max(0, 38 - yy) * 2
        x1, x2 = 6 + inset, 41 - inset
        cv.hline(x1, x2, yy, "white", 5 if yy <= 37 else 4)
        cv.px(x1, yy, "white", 0)
        cv.px(x2, yy, "white", 0)
    cv.hline(10, 37, 36, "white", 1)
    cv.hline(10, 28, 37, "white", 6)
    cv.hline(29, 38, 37, "coolwhite", 4)
    # Gold trim inlay band along step edge (y=39)
    cv.hline(7, 40, 39, "yellow", 4)
    cv.hline(8, 22, 39, "yellow", 5)
    cv.hline(34, 40, 39, "yellow", 2)

    # Vertical carved marble plinth face (x=6..41, y=40..44)
    cv.rect(7, 40, 40, 43, "white", 3)
    cv.vline(6, 39, 43, "white", 0)
    cv.vline(41, 39, 43, "kuro", 1)
    cv.hline(7, 40, 44, "white", 0)
    # Directional lighting across marble blocks
    cv.rect(7, 40, 16, 43, "white", 4)
    cv.rect(31, 40, 40, 43, "white", 1)
    cv.rect(36, 40, 40, 43, "white", 0)
    cv.vline(40, 40, 43, "coolwhite", 0)
    # Masonry joints & corner gold pilaster brackets
    for jx in (14, 20, 27, 33):
        cv.vline(jx, 40, 43, "white", 1)
    for gx in (7, 8, 39, 40):
        cv.px(gx, 40, "yellow", 3)
        cv.px(gx, 43, "yellow", 2)
    # Central golden sky-wing crest on front step (x=21..26, y=40..42)
    cv.hline(21, 26, 41, "yellow", 4)
    cv.px(23, 40, "yellow", 5)
    cv.px(24, 40, "yellow", 5)
    cv.px(22, 42, "yellow", 3)
    cv.px(25, 42, "yellow", 3)
    cv.px(23, 41, "teal", 4)
    cv.px(24, 41, "glass", 6)

    # --- Tier 2: Upper Sanctum Altar & Glowing Aether Basin (x=10..37, y=28..36) ---
    # Fluted marble waist (x=11..36, y=32..36)
    cv.rect(11, 32, 36, 36, "white", 3)
    cv.vline(10, 30, 36, "white", 0)
    cv.vline(37, 30, 36, "white", 0)
    for fx in range(12, 36):
        if fx % 3 == 0:
            cv.vline(fx, 33, 36, "white", 1)
        elif fx < 24:
            cv.vline(fx, 33, 36, "white", 4)
        else:
            cv.vline(fx, 33, 36, "coolwhite", 2)
    # Gold collar molding & glowing cyan runes on waist
    cv.hline(11, 36, 32, "yellow", 4)
    cv.hline(11, 23, 32, "yellow", 5)
    cv.hline(29, 36, 32, "yellow", 2)
    cv.hline(11, 36, 36, "yellow", 2)
    for rx in (16, 20, 27, 31):
        cv.px(rx, 34, "teal", 4)
        cv.px(rx, 35, "glass", 5)

    # Upper 3/4 marble altar table & luminous Aether Basin (x=10..37, y=28..31)
    cv.hline(12, 35, 28, "white", 1)
    cv.hline(11, 36, 29, "white", 6)
    cv.hline(11, 36, 30, "white", 5)
    cv.hline(11, 36, 31, "white", 4)
    # Gold inner bezel around energy basin
    cv.box_outline(14, 29, 33, 31, "yellow", 3)
    cv.hline(15, 26, 29, "yellow", 5)
    # Luminous cyan aether pool inside basin
    cv.hline(15, 32, 30, "teal", 4)
    cv.hline(18, 29, 30, "glass", 6)
    cv.hline(21, 26, 30, "white", 6)

    # Rising aether light motes between basin and levitating crystal (y=26..29)
    cv.px(23, 28, "glass", 6)
    cv.px(24, 27, "teal", 5)
    cv.px(20, 28, "teal", 4)
    cv.px(27, 27, "glass", 5)

    # --- Levitating Multifaceted Luminous Cyan/Sky-Blue Aether Crystal (x=16..31, y=3..26) ---
    # Symmetrical bipyramid crystal widths per y row (y=3..26)
    for yy in range(3, 27):
        if yy <= 11:
            half = int(round(0.5 + (yy - 3) * (7.0 / 8.0)))
        elif yy <= 17:
            half = 7
        else:
            half = int(round(0.5 + (26 - yy) * (7.0 / 9.0)))
        x_left = 24 - half
        x_right = 23 + half
        if x_left > x_right:
            x_left, x_right = 23, 24

        for xx in range(x_left, x_right + 1):
            # Outer crystalline contour
            if xx == x_left or xx == x_right or yy in (3, 26):
                if xx <= 23 and yy <= 15:
                    cv.px(xx, yy, "glass", 2)
                else:
                    cv.px(xx, yy, "glass", 1)
                continue

            # Faceted interior shading:
            # Central diamond facet: |xx - 23.5| * 1.4 + |yy - 14.5| * 0.55 <= 5.2
            dx = xx - 23.5
            dy = yy - 14.5
            in_center_facet = abs(dx) <= 3.6 and abs(dy) <= 6.5 and (abs(dx) * 1.3 + abs(dy) * 0.55 <= 5.8)

            if in_center_facet:
                dist_core = math.hypot(dx * 1.2, dy * 0.75)
                if dist_core <= 2.2:
                    cv.px(xx, yy, "white", 6)
                elif dist_core <= 3.6:
                    cv.px(xx, yy, "glass", 6)
                else:
                    cv.px(xx, yy, "teal", 5)
            else:
                # 4 surrounding bevel facets (UL, UR, LL, LR)
                if xx < 23 and yy <= 14:
                    # Upper-left sun-kissed sky facet
                    cv.px(xx, yy, "glass", 6 if (xx + yy) % 3 != 0 else 5)
                elif xx >= 24 and yy <= 14:
                    # Upper-right turquoise facet
                    cv.px(xx, yy, "teal", 4 if xx < 28 else 3)
                elif xx < 23 and yy > 14:
                    # Lower-left luminous cyan facet
                    cv.px(xx, yy, "teal", 5 if xx <= 19 else 4)
                else:
                    # Lower-right deep cerulean facet
                    cv.px(xx, yy, "glass", 3 if xx < 28 else 2)

    # Crisp geometric facet ridge lines in white[6] / glass[6]
    cv.line(23, 4, 20, 11, "white", 6)
    cv.line(24, 4, 27, 11, "glass", 6)
    cv.line(17, 14, 20, 14, "white", 6)
    cv.line(27, 14, 30, 14, "glass", 5)
    cv.line(20, 18, 23, 25, "glass", 6)
    cv.line(27, 18, 24, 25, "teal", 4)
    # 4-point star glint near upper-left crystal shoulder
    cv.px(15, 8, "white", 6)
    cv.px(14, 8, "glass", 6)
    cv.px(16, 8, "glass", 6)
    cv.px(15, 7, "glass", 6)
    cv.px(15, 9, "glass", 6)

    # --- 3 Tiny Floating Rune-Carved Stone Shards ---
    def draw_rune_shard(sx: int, sy: int, flip: bool = False) -> None:
        # 6x9 floating ancient marble shard with gold cap and glowing teal rune
        rows = [
            "  ##  ",
            " #GG# ",
            "#WWWW#",
            "#WRRW#",
            "#WRww#",
            "#WRww#",
            " #ss# ",
            "  ##  ",
        ]
        for r_idx, row in enumerate(rows):
            line_str = row[::-1] if flip else row
            for c_idx, ch in enumerate(line_str):
                if ch == " ":
                    continue
                px_x, px_y = sx + c_idx, sy + r_idx
                if ch == "#":
                    cv.px(px_x, px_y, "white", 0)
                elif ch == "G":
                    cv.px(px_x, px_y, "yellow", 4 if c_idx <= 2 else 3)
                elif ch == "W":
                    cv.px(px_x, px_y, "white", 5)
                elif ch == "w":
                    cv.px(px_x, px_y, "white", 3)
                elif ch == "s":
                    cv.px(px_x, px_y, "stone", 3)
                elif ch == "R":
                    cv.px(px_x, px_y, "glass" if r_idx == 3 else "teal", 6 if r_idx == 3 else 4)

    # Shard 1: Left orbit (x=5..10, y=14..21)
    draw_rune_shard(5, 14, flip=False)
    # Shard 2: Upper-right orbit (x=37..42, y=9..16)
    draw_rune_shard(37, 9, flip=True)
    # Shard 3: Lower-right orbit (x=36..41, y=20..27)
    draw_rune_shard(36, 20, flip=True)

    return cv


# ============================================================================
# 3. pr-ogv2-mammoth-totem-fire.png (48x48, prehistoric)
# ============================================================================
def build_mammoth_totem_fire(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, ramps)

    # Ground shadow under stone fire ring and wooden spit stakes
    cv.ellipse_fill(23.5, 41.5, 16.0, 4.2, "kuro", 0)
    cv.hline(6, 11, 42, "kuro", 0)
    cv.hline(36, 41, 42, "kuro", 0)

    # --- Tribal Carved Wood & Ochre Chieftain Totem Pillar (x=19..28, y=3..28) ---
    cv.rect(20, 5, 27, 27, "wood", 2)
    cv.vline(19, 6, 27, "darkwood", 0)
    cv.vline(28, 6, 27, "darkwood", 0)
    cv.vline(20, 6, 26, "cedar", 4)
    cv.vline(21, 6, 26, "wood", 4)
    cv.vline(26, 6, 26, "wood", 1)
    cv.vline(27, 6, 26, "darkwood", 1)

    # Painted tribal ochre, crimson & bone-white chevron bands on totem shaft (y=15..24)
    for tx in range(20, 28):
        chevron = abs(tx - 23) // 2
        cv.px(tx, 15 + chevron, "cream", 5)
        cv.px(tx, 16 + chevron, "red", 3)
        cv.px(tx, 17 + chevron, "orange", 4)
        cv.px(tx, 20 + chevron, "red", 2)
        cv.px(tx, 21 + chevron, "cream", 4)

    # --- Prehistoric Mammoth Skull Crown at Top of Totem (x=17..30, y=2..15) ---
    # Domed ivory cranium (y=2..9)
    cv.ellipse_fill(23.5, 6.5, 6.2, 4.5, "cream", 0)
    cv.ellipse_fill(23.5, 6.5, 5.2, 3.6, "cream", 4)
    cv.hline(21, 26, 3, "white", 5)
    cv.hline(20, 25, 4, "cream", 6)
    # Tribal red-ochre sun warpaint on skull forehead
    cv.px(23, 4, "red", 3)
    cv.px(24, 4, "red", 3)
    cv.hline(22, 25, 5, "red", 4)
    cv.px(23, 6, "orange", 4)
    cv.px(24, 6, "orange", 4)
    # Cheekbones, nasal cavity & tusk sockets (y=8..14)
    cv.rect(18, 8, 29, 12, "cream", 3)
    cv.vline(17, 8, 12, "cream", 0)
    cv.vline(30, 8, 12, "cream", 0)
    cv.rect(20, 11, 27, 14, "cream", 4)
    cv.hline(20, 27, 14, "cream", 1)
    # Hollow dark eye sockets & nasal hole
    cv.rect(19, 8, 21, 10, "kuro", 0)
    cv.rect(26, 8, 28, 10, "kuro", 0)
    cv.px(20, 9, "red", 3)
    cv.px(27, 9, "red", 3)
    cv.rect(23, 10, 24, 12, "kuro", 1)
    # Rawhide lashings & hanging feather/bone fetishes under cheekbones
    cv.hline(18, 29, 13, "rooftile", 1)
    cv.vline(16, 12, 16, "red", 3)
    cv.px(16, 17, "cream", 5)
    cv.vline(31, 12, 16, "red", 3)
    cv.px(31, 17, "cream", 5)

    # --- Dramatic Pair of Curved Ivory Mammoth Tusks (left x=3..19, right x=28..44, y=6..26) ---
    # Parametric sweeping tusk curve from socket (18,13) down to (10,23) and sweeping UP to sharp tip (4,8)!
    for side in (-1, 1):
        steps = 44
        pts: list[tuple[float, float, float]] = []
        for s in range(steps + 1):
            t = s / steps
            # Cubic Bezier in half-space
            p0 = (18.5 if side < 0 else 28.5, 13.0)
            p1 = (14.5 if side < 0 else 32.5, 25.5)
            p2 = (6.0 if side < 0 else 41.0, 25.0)
            p3 = (4.0 if side < 0 else 43.0, 7.5)
            u = 1.0 - t
            bx = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
            by = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
            rad = 2.1 * (1.0 - 0.72 * t)
            pts.append((bx, by, rad))

        # Pass 1: Dark bone contour
        for bx, by, rad in pts:
            cv.ellipse_fill(bx, by, rad + 0.75, rad + 0.75, "cream", 0)
        # Pass 2: Warm ivory body
        for idx_p, (bx, by, rad) in enumerate(pts):
            t = idx_p / steps
            # Tribal ochre & leather bands at t in [0.14..0.22] and [0.48..0.55]
            if 0.14 <= t <= 0.22 or 0.48 <= t <= 0.55:
                cv.ellipse_fill(bx, by, rad, rad, "red", 3)
                cv.px(int(round(bx)), int(round(by - rad * 0.4)), "yellow", 4)
            else:
                cv.ellipse_fill(bx, by, rad, rad, "cream", 4)
                # Specular ivory highlight along upper curve
                cv.px(int(round(bx)), int(round(by - max(0.0, rad - 0.4))), "cream", 6)
        # Sharp gleaming ivory tip
        tip_x = 4 if side < 0 else 43
        cv.px(tip_x, 7, "white", 6)
        cv.px(tip_x, 8, "cream", 6)

    # --- Stone-Ringed Tribal Hearth & Bonfire (x=8..39, y=21..45) ---
    # Hearth ash & glowing coal bed (x=11..36, y=33..42)
    cv.ellipse_fill(23.5, 38.0, 12.5, 4.0, "darkwood", 0)
    cv.ellipse_fill(23.5, 38.0, 10.0, 3.0, "red", 2)
    # Back ring of river stones (y=31..35)
    back_stones = [(12, 34, 2.6, 1.8), (17, 32, 2.8, 1.8), (30, 32, 2.8, 1.8), (35, 34, 2.6, 1.8)]
    for sx, sy, rx, ry in back_stones:
        cv.ellipse_fill(sx, sy, rx, ry, "stone", 0)
        cv.ellipse_fill(sx, sy, rx - 0.8, ry - 0.6, "stone", 3)
        cv.px(int(sx), int(sy + 1), "orange", 3)  # Inner firelight rim

    # Charred criss-cross firewood logs in firepit (x=14..33, y=35..40)
    cv.line(14, 39, 32, 35, "darkwood", 1)
    cv.line(14, 40, 32, 36, "darkwood", 0)
    cv.line(15, 35, 33, 39, "darkwood", 2)
    cv.line(15, 36, 33, 40, "darkwood", 0)
    for ex, ey in ((19, 37), (22, 38), (25, 37), (27, 38)):
        cv.px(ex, ey, "red", 4)
        cv.px(ex, ey - 1, "orange", 5)

    # Roaring Multi-Layered Tribal Bonfire Flames (x=15..32, y=20..39)
    # Outer crimson licking tongues
    flame_cols = [
        (16, 32, 37), (17, 29, 38), (18, 26, 38), (19, 28, 39),
        (20, 23, 39), (21, 21, 39), (22, 24, 39), (23, 19, 39),
        (24, 20, 39), (25, 23, 39), (26, 21, 39), (27, 24, 39),
        (28, 28, 39), (29, 25, 38), (30, 29, 38), (31, 33, 37),
    ]
    for fx, y_top, y_bot in flame_cols:
        for fy in range(y_top, y_bot + 1):
            frac = (fy - y_top) / max(1, y_bot - y_top)
            center_dist = abs(fx - 23.5)
            if frac < 0.22 or center_dist > 6.2:
                cv.px(fx, fy, "red", 3 if frac < 0.12 else 4)
            elif frac < 0.52 or center_dist > 4.2:
                cv.px(fx, fy, "orange", 4 if frac < 0.38 else 5)
            elif center_dist > 2.2 or frac < 0.72:
                cv.px(fx, fy, "yellow", 4 if center_dist > 3.0 else 5)
            else:
                cv.px(fx, fy, "white", 6)

    # Rising ember sparks above flames
    for sx, sy, rmp, idx in ((18, 22, "orange", 4), (21, 18, "yellow", 5), (26, 18, "orange", 5), (29, 22, "red", 4)):
        cv.px(sx, sy, rmp, idx)

    # --- Wooden Y-Fork Spit & Sizzling Prehistoric Roast Meat (x=6..41, y=24..42) ---
    # Horizontal wooden spit rod (x=6..41, y=27)
    cv.hline(6, 41, 27, "cedar", 4)
    cv.hline(6, 41, 28, "wood", 1)
    # Juicy skewered haunch of meat over the flames (x=18..29, y=24..30)
    # Protruding white marrow bones on left & right of meat
    cv.rect(16, 26, 18, 28, "cream", 5)
    cv.px(16, 26, "white", 6)
    cv.px(16, 28, "cream", 3)
    cv.rect(29, 26, 31, 28, "cream", 5)
    cv.px(31, 26, "white", 6)
    cv.px(31, 28, "cream", 3)
    # Plump seared meat haunch
    cv.ellipse_fill(23.5, 27.2, 5.8, 3.6, "rooftile", 0)
    cv.ellipse_fill(23.5, 27.2, 4.9, 2.8, "brick", 3)
    cv.ellipse_fill(23.0, 26.5, 3.6, 1.8, "rooftile", 4)
    cv.hline(21, 25, 25, "orange", 5)  # Sizzling fat glaze highlight
    # Charred grill/sear stripes on meat
    for gx in (20, 23, 26):
        cv.line(gx, 25, gx + 1, 29, "rooftile", 1)
    # Licking foreground flame tips overlapping bottom of meat for depth
    cv.px(22, 29, "orange", 5)
    cv.px(23, 28, "yellow", 5)
    cv.px(25, 29, "orange", 4)

    # Left & Right Y-fork wooden support stakes (front-standing at x=8..9 and x=38..39)
    for st_x in (8, 38):
        cv.vline(st_x, 28, 41, "wood", 0)
        cv.vline(st_x + 1, 28, 41, "wood", 4)
        cv.vline(st_x + 2, 29, 41, "darkwood", 1)
        # Y-fork arms cradling the spit pole
        cv.line(st_x, 28, st_x - 1, 25, "wood", 3)
        cv.px(st_x - 2, 25, "wood", 0)
        cv.line(st_x + 1, 28, st_x + 3, 25, "wood", 4)
        cv.px(st_x + 3, 26, "darkwood", 0)
        # Cord lashing knot
        cv.hline(st_x, st_x + 2, 29, "straw", 3)

    # Front ring of chunky river boulders (y=37..45)
    front_stones = [
        (11.0, 38.5, 3.2, 2.4),
        (16.0, 40.8, 3.4, 2.5),
        (21.5, 41.8, 3.5, 2.5),
        (26.8, 41.6, 3.5, 2.5),
        (32.0, 40.5, 3.4, 2.5),
        (36.2, 38.2, 3.0, 2.3),
    ]
    for sx, sy, rx, ry in front_stones:
        cv.ellipse_fill(sx, sy, rx, ry, "stone", 0)
        cv.ellipse_fill(sx, sy - 0.3, rx - 0.9, ry - 0.7, "stone", 3)
        # Warm firelight glow along top-inner rim of each boulder!
        cv.hline(int(sx - 1), int(sx + 1), int(sy - ry + 1), "rooftile", 4)
        cv.px(int(sx), int(sy - ry + 1), "orange", 4)
        cv.hline(int(sx - 1), int(sx + 1), int(sy + 1), "stone", 1)

    return cv


# ============================================================================
# 4. sp-ogv2-brass-boiler-engine.png (48x48, steampunk_city)
# ============================================================================
def build_brass_boiler_engine(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, ramps)

    # Ground contact shadow
    cv.ellipse_fill(24.0, 44.0, 20.5, 2.2, "kuro", 0)
    cv.hline(5, 43, 45, "asphalt", 0)

    # --- Heavy Riveted Victorian Cast-Iron Plinth (x=3..44, y=37..44) ---
    cv.rect(4, 38, 43, 43, "kuro", 2)
    cv.box_outline(3, 37, 44, 44, "kuro", 0, bevel=True)
    cv.hline(4, 43, 37, "steel", 4)
    cv.hline(4, 28, 38, "steel", 5)
    cv.hline(29, 43, 38, "steel", 3)
    cv.hline(4, 43, 39, "kuro", 3)
    # Brass anchor bolts & Victorian builder's plaque
    for bx in (6, 11, 24, 30, 36, 41):
        cv.px(bx, 41, "yellow", 4)
        cv.px(bx, 42, "yellow", 2)
    cv.rect(14, 40, 20, 42, "yellow", 3)
    cv.hline(14, 19, 40, "yellow", 5)
    cv.hline(15, 19, 41, "rooftile", 2)

    # --- White Steam Wisps at Top & Side Exhaust (y=1..15) ---
    steam_top = [(14.5, 4.5, 2.2, 1.5), (17.5, 2.8, 3.0, 1.7), (21.5, 2.2, 2.4, 1.3)]
    for cx, cy, rx, ry in steam_top:
        cv.ellipse_fill(cx, cy, rx, ry, "coolwhite", 3)
        cv.ellipse_fill(cx - 0.4, cy - 0.3, rx * 0.7, ry * 0.7, "white", 6)
    steam_side = [(43.5, 13.5, 2.2, 1.5), (45.2, 11.2, 1.8, 1.3)]
    for cx, cy, rx, ry in steam_side:
        cv.ellipse_fill(cx, cy, rx, ry, "coolwhite", 3)
        cv.ellipse_fill(cx - 0.3, cy - 0.3, rx * 0.65, ry * 0.65, "white", 6)

    # --- Gleaming Domed Copper-and-Brass Riveted Pressure Boiler (x=6..26, y=6..37) ---
    # Brass crown relief whistle at apex (x=15..17, y=5..9)
    cv.rect(15, 6, 17, 9, "yellow", 3)
    cv.vline(15, 6, 9, "yellow", 5)
    cv.px(16, 5, "yellow", 4)

    # Hemispherical copper dome (x=7..25, y=9..16)
    for yy in range(9, 17):
        t = (16.5 - yy) / 7.5
        half = int(round(math.sqrt(max(0.0, 1.0 - t * t)) * 9.5))
        x1, x2 = 16 - half, 16 + half
        for xx in range(x1, x2 + 1):
            if xx == x1 or xx == x2 or yy == 9:
                cv.px(xx, yy, "rooftile", 0)
            else:
                rel = (xx - 16) / max(1.0, half)
                if rel < -0.55:
                    cv.px(xx, yy, "rooftile", 3)
                elif rel < -0.2:
                    cv.px(xx, yy, "orange", 5)
                elif rel < 0.15:
                    cv.px(xx, yy, "orange", 4)
                elif rel < 0.55:
                    cv.px(xx, yy, "rooftile", 3)
                else:
                    cv.px(xx, yy, "rooftile", 1)

    # Cylindrical copper boiler body (x=6..26, y=16..37)
    col_shade = [
        ("rooftile", 0),  # 6
        ("rooftile", 2),  # 7
        ("rooftile", 3),  # 8
        ("orange", 3),    # 9
        ("orange", 4),    # 10
        ("orange", 5),    # 11 specular
        ("rooftile", 5),  # 12 specular
        ("orange", 4),    # 13
        ("rooftile", 4),  # 14
        ("rooftile", 3),  # 15
        ("rooftile", 3),  # 16
        ("rooftile", 3),  # 17
        ("rooftile", 2),  # 18
        ("rooftile", 2),  # 19
        ("rooftile", 2),  # 20
        ("rooftile", 1),  # 21
        ("rooftile", 1),  # 22
        ("rooftile", 1),  # 23
        ("brick", 1),     # 24
        ("rooftile", 0),  # 25
        ("kuro", 0),      # 26
    ]
    for yy in range(16, 38):
        for i, (rmp, idx) in enumerate(col_shade):
            cv.px(6 + i, yy, rmp, idx)

    # Three polished riveted brass boiler bands (y=16..17, y=25..26, y=35..36)
    for by in (16, 25, 35):
        for xx in range(6, 27):
            if xx in (6, 26):
                cv.px(xx, by, "kuro", 0)
                cv.px(xx, by + 1, "kuro", 0)
                continue
            if 10 <= xx <= 12:
                b_idx = 5
            elif 8 <= xx <= 15:
                b_idx = 4
            elif xx <= 20:
                b_idx = 3
            elif xx <= 23:
                b_idx = 2
            else:
                b_idx = 1
            cv.px(xx, by, "yellow", b_idx)
            cv.px(xx, by + 1, "yellow", max(1, b_idx - 1))
            # Rivet heads along band
            if (xx - 7) % 3 == 0 and xx < 25:
                cv.px(xx, by, "white" if xx == 10 else "yellow", 6 if xx == 10 else min(5, b_idx + 1))

    # --- Twin Round White-Face Pressure Gauges (x=9..15, y=18..24 & x=17..23, y=18..24) ---
    for gx in (9, 17):
        # Brass circular bezel (6x6)
        cv.rect(gx + 1, 18, gx + 4, 23, "yellow", 3)
        cv.rect(gx, 19, gx + 5, 22, "yellow", 3)
        cv.hline(gx + 1, gx + 3, 18, "yellow", 5)
        cv.vline(gx, 19, 21, "yellow", 4)
        cv.hline(gx + 2, gx + 4, 23, "yellow", 1)
        cv.vline(gx + 5, 20, 22, "yellow", 1)
        # Crisp white dial face (4x4 interior)
        cv.rect(gx + 1, 19, gx + 4, 22, "white", 6)
        cv.px(gx + 4, 22, "white", 4)
        # Red & dark indicator needle
        cv.px(gx + 2, 21, "kuro", 1)
        cv.px(gx + 3, 20, "red", 3)
        if gx == 17:
            cv.px(gx + 2, 19, "red", 3)
            cv.px(gx + 3, 20, "white", 6)

    # --- Arched Cast-Iron Firebox Door with Live Coal Glow (x=11..21, y=28..34) ---
    cv.rect(11, 29, 21, 34, "kuro", 1)
    cv.hline(12, 20, 28, "kuro", 0)
    cv.vline(11, 29, 34, "kuro", 0)
    cv.vline(21, 29, 34, "kuro", 0)
    cv.hline(12, 20, 29, "steel", 3)
    # Glowing coal grate slots
    for sx in (13, 16, 19):
        cv.px(sx, 31, "orange", 4)
        cv.px(sx, 32, "yellow", 5)
        cv.px(sx, 33, "red", 3)
    cv.px(15, 32, "orange", 5)
    cv.px(17, 32, "orange", 5)

    # --- Overhead Curved Copper Pipe & Red Valve Wheel (x=18..32, y=7..28) ---
    # Pipe arch from boiler dome (18,8) across to (30,9) and down to steam chest (30,28)
    cv.rect(18, 8, 30, 10, "rooftile", 3)
    cv.hline(18, 29, 8, "orange", 5)
    cv.hline(19, 29, 10, "rooftile", 1)
    cv.rect(29, 9, 31, 28, "rooftile", 3)
    cv.vline(29, 9, 28, "orange", 5)
    cv.vline(31, 9, 28, "rooftile", 1)
    # Brass pipe flange collars
    cv.hline(28, 32, 15, "yellow", 4)
    cv.hline(28, 32, 22, "yellow", 4)
    # Red cast-iron handwheel valve at (24..27, 5..7)
    cv.hline(23, 27, 5, "red", 4)
    cv.px(25, 6, "yellow", 4)
    cv.px(25, 7, "yellow", 3)
    cv.px(23, 6, "red", 2)
    cv.px(27, 6, "red", 2)

    # Secondary copper exhaust pipe on right side (x=40..43, y=14..22)
    cv.vline(42, 15, 22, "orange", 4)
    cv.vline(43, 15, 22, "rooftile", 1)
    cv.hline(41, 44, 15, "yellow", 4)

    # --- Horizontal Steam Cylinder & Brass Valve Chest (x=26..34, y=28..36) ---
    cv.rect(26, 29, 33, 36, "steel", 2)
    cv.hline(26, 33, 29, "steel", 4)
    cv.hline(26, 33, 36, "kuro", 0)
    cv.vline(26, 28, 36, "yellow", 4)
    cv.vline(33, 28, 36, "yellow", 4)

    # --- Heavy Spoked Cast-Iron Flywheel on Right (x=29..45, y=16..39) ---
    cx_w, cy_w = 37.0, 27.5
    rx_w, ry_w = 7.8, 10.8
    for yy in range(16, 40):
        for xx in range(29, 46):
            nx = (xx - cx_w) / rx_w
            ny = (yy - cy_w) / ry_w
            d = math.hypot(nx, ny)
            if 0.74 <= d <= 1.03:
                # Heavy machined flywheel rim
                if d > 0.93 or d < 0.80:
                    cv.px(xx, yy, "kuro", 0 if xx > 37 or yy > 28 else 1)
                else:
                    if xx <= 36 and yy <= 27:
                        cv.px(xx, yy, "steel", 5)
                    elif xx <= 40 and yy <= 31:
                        cv.px(xx, yy, "steel", 3)
                    else:
                        cv.px(xx, yy, "kuro", 2)

    # 6 Radial cast-iron spokes inside flywheel
    spoke_targets = [(37, 18), (43, 22), (43, 33), (37, 37), (31, 33), (31, 22)]
    for tx, ty in spoke_targets:
        cv.line(37, 27, tx, ty, "kuro", 2)
        cv.line(37, 28, tx, ty, "steel", 2)

    # Central A-frame bearing stanchion & gleaming brass flywheel hub
    cv.line(36, 29, 34, 37, "kuro", 1)
    cv.line(38, 29, 40, 37, "kuro", 0)
    cv.vline(37, 29, 37, "steel", 2)
    cv.rect(35, 25, 39, 29, "yellow", 3)
    cv.box_outline(35, 25, 39, 29, "kuro", 0, bevel=True)
    cv.rect(36, 26, 38, 28, "yellow", 4)
    cv.px(36, 26, "white", 6)
    cv.px(37, 27, "yellow", 5)

    # Gleaming steel connecting piston rod from cylinder (33,32) to flywheel crankpin (36,28)
    cv.line(32, 32, 36, 28, "steel", 6)
    cv.line(32, 33, 36, 29, "steel", 3)
    cv.px(36, 28, "yellow", 5)

    return cv


# ============================================================================
# 5. gm-ogv2-pipe-organ-altar.png (48x48, gothic_manor)
# ============================================================================
def build_pipe_organ_altar(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 48, ramps)

    # Stepped gothic stone dais & crimson velvet altar runner at base (x=4..43, y=41..46)
    cv.hline(5, 42, 46, "kuro", 0)
    cv.rect(4, 42, 43, 45, "stone", 1)
    cv.hline(5, 42, 41, "stone", 3)
    cv.hline(5, 24, 42, "stone", 2)
    cv.vline(4, 42, 45, "kuro", 0)
    cv.vline(43, 42, 45, "kuro", 0)
    cv.hline(4, 43, 45, "kuro", 0)
    # Crimson runner carpet down center steps (x=16..31, y=41..45)
    cv.rect(16, 41, 31, 45, "red", 2)
    cv.rect(18, 41, 29, 44, "red", 3)
    cv.vline(16, 41, 45, "yellow", 3)
    cv.vline(31, 41, 45, "yellow", 3)
    cv.hline(16, 31, 45, "yellow", 2)

    # --- Towering Carved Dark-Mahogany Gothic Triptych Case (x=5..42, y=2..41) ---
    # Main mahogany case backing (x=6..41, y=11..41)
    cv.rect(6, 11, 41, 41, "darkwood", 2)
    cv.vline(5, 8, 41, "darkwood", 0)
    cv.vline(42, 8, 41, "darkwood", 0)

    # Pointed Gothic Spire Finials & Gables (y=2..13)
    # Central tall gable & spire finial (x=17..30, peak at x=23..24, y=2)
    cv.vline(23, 2, 5, "yellow", 4)
    cv.vline(24, 2, 5, "yellow", 3)
    cv.hline(22, 25, 3, "yellow", 5)  # Gothic finial cross
    for dy in range(0, 7):
        yy = 5 + dy
        x1 = 23 - dy
        x2 = 24 + dy
        cv.hline(x1, x2, yy, "darkwood", 3)
        cv.px(x1, yy, "darkwood", 0)
        cv.px(x2, yy, "darkwood", 0)
        if x1 + 1 <= x2 - 1:
            cv.px(x1 + 1, yy, "wood", 4)
            cv.px(x2 - 1, yy, "darkwood", 1)
    # Gold rose-tracery medallion in central gable (x=22..25, y=7..9)
    cv.rect(22, 7, 25, 9, "yellow", 3)
    cv.px(23, 8, "red", 3)
    cv.px(24, 8, "red", 2)

    # Left gable (x=6..16, peak at x=10..11, y=6) & Right gable (x=31..41, peak at x=36..37, y=6)
    for g_cx in (10, 36):
        cv.vline(g_cx, 5, 6, "yellow", 4)
        cv.vline(g_cx + 1, 5, 6, "yellow", 3)
        for dy in range(0, 6):
            yy = 7 + dy
            x1 = g_cx - dy
            x2 = g_cx + 1 + dy
            cv.hline(x1, x2, yy, "darkwood", 3)
            cv.px(x1, yy, "darkwood", 0)
            cv.px(x2, yy, "darkwood", 0)
            if x1 + 1 < x2:
                cv.px(x1 + 1, yy, "wood", 4)

    # Side gothic pinnacles on piers (x=5..6, x=16..17, x=30..31, x=41..42)
    for px_p, top_y in ((5, 6), (17, 4), (30, 4), (41, 6)):
        cv.px(px_p, top_y, "yellow", 4)
        cv.vline(px_p, top_y + 1, 30, "darkwood", 0 if px_p in (5, 42) else 4)
        cv.vline(px_p + (1 if px_p < 24 else 0), top_y + 2, 30, "darkwood", 3)

    # Recessed dark pipe chambers for high contrast behind silver/brass pipes
    cv.rect(7, 12, 15, 28, "kuro", 0)
    cv.rect(19, 10, 28, 27, "kuro", 0)
    cv.rect(32, 12, 40, 28, "kuro", 0)

    # --- Symmetrical Ranks of Gleaming Silver-and-Brass Organ Pipes ---
    def draw_pipe(px_x: int, y_top: int, y_bot: int, mouth_y: int, is_brass: bool) -> None:
        rmp = "yellow" if is_brass else "steel"
        hi_idx = 5 if is_brass else 6
        sh_idx = 2 if is_brass else 3
        # Conical top cap
        cv.px(px_x, y_top, rmp, hi_idx)
        cv.px(px_x + 1, y_top, rmp, sh_idx)
        for yy in range(y_top + 1, y_bot + 1):
            if yy == mouth_y:
                cv.px(px_x, yy, "kuro", 0)
                cv.px(px_x + 1, yy, "kuro", 1)
            elif yy == mouth_y - 1:
                cv.px(px_x, yy, "white" if not is_brass else "yellow", 6 if not is_brass else 5)
                cv.px(px_x + 1, yy, rmp, hi_idx - 1)
            else:
                cv.px(px_x, yy, rmp, hi_idx)
                cv.px(px_x + 1, yy, rmp, sh_idx)
        # Tapered pipe foot
        cv.px(px_x, y_bot, rmp, sh_idx)
        cv.px(px_x + 1, y_bot, "kuro", 1)

    # Central Cathedral Rank: 5 graduated 2px pipes (x=19..28)
    central_pipes = [
        (19, 13, 26, 23, False),
        (21, 11, 26, 22, True),
        (23, 9,  26, 21, True),   # Central King Brass Pipe
        (25, 11, 26, 22, True),
        (27, 13, 26, 23, False),
    ]
    for px_x, yt, yb, my, br in central_pipes:
        draw_pipe(px_x, yt, yb, my, br)

    # Left & Right Wing Ranks: 4 graduated 2px pipes each (x=7..14 and x=33..40)
    left_pipes = [
        (7,  16, 27, 25, False),
        (9,  14, 27, 24, True),
        (11, 13, 27, 24, False),
        (13, 15, 27, 25, True),
    ]
    right_pipes = [
        (33, 15, 27, 25, True),
        (35, 13, 27, 24, False),
        (37, 14, 27, 24, True),
        (39, 16, 27, 25, False),
    ]
    for px_x, yt, yb, my, br in left_pipes + right_pipes:
        draw_pipe(px_x, yt, yb, my, br)

    # Carved gothic wooden pipe-shades across tops of chambers
    for arch_x1, arch_x2, arch_y in ((7, 14, 12), (19, 28, 10), (33, 40, 12)):
        cv.hline(arch_x1, arch_x2, arch_y, "darkwood", 4)
        cv.px(arch_x1, arch_y + 1, "darkwood", 3)
        cv.px(arch_x2, arch_y + 1, "darkwood", 3)

    # Horizontal carved mahogany impost molding above console (y=27..28)
    cv.hline(6, 41, 27, "wood", 4)
    cv.hline(6, 41, 28, "darkwood", 1)

    # --- Projecting 3/4 Console, Crimson Music Rack & Dual Keyboards (x=10..37, y=26..42) ---
    cv.rect(10, 29, 37, 41, "darkwood", 2)
    cv.vline(9, 30, 41, "darkwood", 0)
    cv.vline(38, 30, 41, "darkwood", 0)
    cv.vline(10, 30, 40, "darkwood", 4)
    cv.vline(37, 30, 40, "darkwood", 1)

    # Crimson velvet music rack with open parchment score (x=19..28, y=26..30)
    cv.rect(19, 26, 28, 30, "red", 2)
    cv.box_outline(19, 26, 28, 30, "yellow", 3)
    cv.rect(20, 27, 27, 29, "red", 3)
    # Open music book pages
    cv.rect(21, 27, 23, 29, "cream", 6)
    cv.rect(24, 27, 26, 29, "cream", 5)
    cv.px(22, 28, "cream", 2)
    cv.px(25, 28, "cream", 2)

    # Ivory stop-knobs on left & right console jambs (x=11..12 and x=35..36, y=31..35)
    for sy in (31, 33, 35):
        cv.px(11, sy, "white", 6)
        cv.px(12, sy + 1, "cream", 4)
        cv.px(35, sy + 1, "cream", 4)
        cv.px(36, sy, "white", 5)

    # Dual Black-and-Ivory Keyboards (Upper Manual y=31..33, Lower Manual y=34..36, x=14..33)
    for ky_base in (31, 34):
        # Ivory natural keys
        cv.hline(14, 33, ky_base, "white", 5)
        cv.hline(14, 33, ky_base + 1, "white", 6)
        cv.hline(14, 33, ky_base + 2, "cream", 3)  # Key lip shadow
        # Ebony sharp keys in 2-3 octave groupings
        for kx in range(15, 33):
            mod = (kx - 15) % 7
            if mod in (0, 2, 4, 5):
                cv.px(kx, ky_base, "kuro", 0)
        # Mahogany cheek blocks
        cv.vline(13, ky_base, ky_base + 2, "darkwood", 4)
        cv.vline(34, ky_base, ky_base + 2, "darkwood", 1)

    # Carved gothic panels under keyboard & foot pedalboard (y=37..42)
    cv.hline(10, 37, 37, "wood", 3)
    for px_pan in (12, 15, 32, 35):
        cv.vline(px_pan, 38, 40, "darkwood", 0)
    # Recessed wooden & brass organ pedalboard (x=18..29, y=38..41)
    cv.rect(18, 38, 29, 41, "darkwood", 0)
    for ped_x in range(19, 29, 2):
        cv.vline(ped_x, 39, 41, "cedar", 4)
    cv.hline(21, 26, 38, "yellow", 3)  # Brass swell pedals

    # --- Twin Lit 3-Branch Brass Candelabras on Console Wings (x=6..10 & x=37..41, y=22..31) ---
    for c_cx in (8, 39):
        # Gilded stem & curved 3-branch arms
        cv.vline(c_cx, 26, 31, "yellow", 4)
        cv.hline(c_cx - 1, c_cx + 1, 31, "yellow", 3)
        cv.hline(c_cx - 2, c_cx + 2, 27, "yellow", 4)
        for arm_x in (c_cx - 2, c_cx, c_cx + 2):
            cv.px(arm_x, 26, "yellow", 5)
            # White wax candle taper
            cv.vline(arm_x, 24, 25, "white", 6)
            # Warm flickering flame
            cv.px(arm_x, 23, "yellow", 5)
            cv.px(arm_x, 22, "orange", 4)

    return cv


# ============================================================================
# 6. pi-ogv2-captain-chart-chest.png (48x32, pirate_isles)
# ============================================================================
def build_captain_chart_chest(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    cv = Canvas(48, 32, ramps)

    # Ground contact shadows under table (left 2 tiles) & treasure chest (right tile)
    cv.ellipse_fill(16.5, 29.5, 14.2, 1.8, "kuro", 0)
    cv.ellipse_fill(39.0, 29.5, 7.2, 1.8, "kuro", 0)

    # =========================================================================
    # LEFT 2 TILES (x=2..31, y=4..30): Pirate Captain's Sea-Chart Table
    # =========================================================================
    # Rear table legs & lower H-stretcher beam (y=21..29)
    cv.rect(6, 21, 7, 27, "darkwood", 1)
    cv.rect(25, 21, 26, 27, "darkwood", 1)
    cv.hline(5, 28, 26, "wood", 2)
    cv.hline(5, 28, 27, "darkwood", 0)

    # Carved nautical front apron under tabletop (x=4..29, y=21..23)
    cv.rect(4, 21, 29, 22, "darkwood", 3)
    cv.hline(4, 29, 23, "darkwood", 0)
    # Brass drawer pulls on apron
    cv.px(11, 22, "yellow", 4)
    cv.px(22, 22, "yellow", 4)

    # Sturdy turned ship-timber front legs (x=3..5 and x=28..30, y=21..29)
    for lx in (3, 28):
        cv.vline(lx, 21, 29, "darkwood", 0)
        cv.vline(lx + 1, 21, 29, "wood", 4)
        cv.vline(lx + 2, 21, 29, "darkwood", 2)
        cv.px(lx + 1, 24, "wood", 5)  # Turned wood knop
        cv.hline(lx, lx + 2, 29, "darkwood", 0)

    # Broad 3/4 Ship-Timber Plank Tabletop (x=2..31, y=8..20)
    cv.rect(3, 9, 30, 18, "wood", 4)
    cv.box_outline(2, 8, 31, 20, "darkwood", 0, bevel=True)
    # Warm sunlit top-left planks & horizontal plank seams
    cv.rect(3, 9, 18, 12, "wood", 5)
    cv.hline(3, 24, 9, "cedar", 5)
    cv.hline(3, 30, 12, "wood", 2)
    cv.hline(3, 30, 15, "wood", 2)
    cv.hline(3, 30, 16, "wood", 5)
    # Thick beveled front tabletop lip (y=19..20)
    cv.hline(3, 30, 19, "wood", 3)
    cv.hline(3, 30, 20, "darkwood", 1)
    # Riveted brass corner brackets on tabletop corners
    for bx in (2, 3, 4, 29, 30, 31):
        if 3 <= bx <= 4 or 29 <= bx <= 30:
            cv.px(bx, 9, "yellow", 4)
            cv.px(bx, 19, "yellow", 4)
    cv.px(3, 19, "yellow", 5)
    cv.px(30, 19, "yellow", 3)

    # --- Unrolled Parchment Sea Map (x=6..23, y=9..19) ---
    # Main parchment sheet with slight front overhang (x=13..18, y=19)
    cv.rect(7, 10, 22, 17, "cream", 5)
    cv.hline(8, 21, 9, "straw", 2)
    cv.hline(7, 22, 18, "straw", 2)
    cv.rect(13, 18, 18, 19, "cream", 4)
    cv.hline(13, 18, 20, "straw", 1)
    # Rolled scroll cylinders on left (x=6..7) & right (x=22..23)
    cv.vline(6, 10, 17, "straw", 2)
    cv.vline(7, 10, 17, "cream", 6)
    cv.vline(22, 10, 17, "cream", 4)
    cv.vline(23, 10, 17, "straw", 1)
    # Hand-drawn sea routes, islands & red 'X' treasure mark on map
    cv.rect(10, 11, 14, 13, "tile", 4)
    cv.rect(16, 14, 20, 16, "tile", 4)
    cv.px(11, 12, "foliage", 4)
    cv.px(12, 12, "straw", 3)
    cv.px(18, 15, "foliage", 3)
    # Dotted route & crimson 'X' mark at (14..16, 12..14)
    cv.px(12, 14, "straw", 2)
    cv.px(13, 14, "straw", 2)
    cv.px(14, 12, "red", 3)
    cv.px(16, 12, "red", 3)
    cv.px(15, 13, "red", 4)
    cv.px(14, 14, "red", 3)
    cv.px(16, 14, "red", 3)

    # --- Steel Dagger Pinning Upper-Right Corner of Sea Map (x=19..23, y=4..12) ---
    # Gold pommel & dark leather grip (y=4..6)
    cv.hline(20, 21, 4, "yellow", 4)
    cv.rect(20, 5, 21, 6, "darkwood", 2)
    cv.px(20, 5, "wood", 4)
    # Brass crossguard (x=19..22, y=7)
    cv.hline(19, 22, 7, "yellow", 4)
    cv.px(19, 7, "yellow", 5)
    # Glinting vertical steel blade driven into map at (20..21, 8..11)
    cv.vline(20, 8, 11, "steel", 6)
    cv.vline(21, 8, 10, "steel", 3)
    cv.px(20, 11, "kuro", 1)  # Pinned puncture shadow

    # --- Gleaming Brass Compass on Lower-Left of Table (x=7..11, y=14..18) ---
    cv.rect(8, 14, 10, 18, "yellow", 3)
    cv.rect(7, 15, 11, 17, "yellow", 3)
    cv.px(8, 14, "yellow", 5)
    cv.px(7, 15, "yellow", 5)
    cv.rect(8, 15, 10, 17, "white", 6)
    cv.px(9, 15, "red", 3)   # Red North needle
    cv.px(9, 16, "kuro", 1)

    # --- Green Glass Rum Bottle on Right Side of Table (x=25..29, y=6..16) ---
    # Cork stopper & narrow glass neck (x=26..28, y=6..9)
    cv.px(27, 6, "cedar", 5)
    cv.hline(26, 28, 7, "foliage", 2)
    cv.vline(26, 8, 9, "green", 4)
    cv.vline(27, 8, 9, "foliage", 3)
    cv.vline(28, 8, 9, "foliage", 0)
    # Emerald glass bottle body (x=25..29, y=10..16)
    cv.rect(25, 10, 29, 16, "foliage", 2)
    cv.vline(25, 10, 15, "foliage", 0)
    cv.vline(29, 10, 15, "foliage", 0)
    cv.hline(26, 28, 16, "foliage", 0)
    cv.vline(26, 10, 15, "green", 4)
    cv.px(26, 10, "white", 6)  # Crisp glass shoulder glint
    cv.px(26, 11, "green", 5)
    # Aged parchment rum label (x=26..28, y=12..14)
    cv.rect(26, 12, 28, 14, "cream", 5)
    cv.px(27, 13, "kuro", 1)  # Tiny skull/X mark on rum bottle!

    # =========================================================================
    # RIGHT TILE (x=32..46, y=10..30): Open Iron-Bound Pirate Treasure Chest
    # =========================================================================
    # Tilted-open curved oak & iron-strapped chest lid at back (x=32..46, y=10..16)
    cv.rect(33, 11, 45, 16, "darkwood", 2)
    cv.hline(34, 44, 10, "darkwood", 0)
    cv.vline(32, 11, 16, "darkwood", 0)
    cv.vline(46, 11, 16, "darkwood", 0)
    cv.hline(34, 44, 11, "wood", 4)
    cv.hline(33, 45, 12, "wood", 3)
    # Recessed crimson/dark inner lid lining
    cv.rect(34, 13, 44, 16, "maple", 1)
    # Forged iron straps on open lid
    for ix in (34, 43):
        cv.vline(ix, 10, 15, "steel", 3)
        cv.px(ix, 11, "steel", 5)

    # Overflowing Mound of Glittering Gold Coins, Ruby Gems & Emerald (x=33..45, y=14..21)
    cv.ellipse_fill(39.0, 18.0, 6.2, 3.6, "yellow", 2)
    cv.ellipse_fill(39.0, 17.6, 5.4, 2.8, "yellow", 4)
    # Coin texture, orange-gold shadows & white-hot sparkles
    for gx, gy in ((35, 16), (37, 15), (39, 15), (41, 16), (36, 18), (40, 19), (43, 18)):
        cv.px(gx, gy, "yellow", 5)
    for ox, oy in ((34, 18), (38, 17), (42, 17), (44, 19), (37, 20)):
        cv.px(ox, oy, "orange", 4)
    cv.px(38, 15, "white", 6)
    cv.px(42, 16, "white", 6)
    cv.px(35, 17, "white", 6)

    # Faceted Crimson Ruby Gems & Bright Emerald nestled in gold!
    # Ruby 1 (left-center: x=36..37, y=16..17)
    cv.rect(36, 16, 37, 17, "red", 3)
    cv.px(36, 16, "pink", 4)
    cv.px(37, 17, "red", 2)
    # Ruby 2 (right-prominent: x=40..41, y=16..18)
    cv.rect(40, 16, 41, 18, "red", 4)
    cv.px(40, 16, "pink", 5)
    cv.px(41, 18, "red", 2)
    # Emerald gem (center-front: x=38..39, y=18..19)
    cv.rect(38, 18, 39, 19, "green", 4)
    cv.px(38, 18, "green", 5)

    # Heavy Iron-Bound Oak Chest Box Front (x=32..46, y=20..29)
    cv.rect(33, 20, 45, 28, "wood", 3)
    cv.box_outline(32, 20, 46, 29, "darkwood", 0)
    cv.hline(33, 45, 20, "wood", 5)  # Chest front rim
    cv.hline(33, 45, 24, "darkwood", 2)  # Plank seam
    cv.hline(33, 45, 28, "darkwood", 1)
    # Forged iron vertical corner & strap bands (x=33..34 and x=44..45)
    for sx in (33, 44):
        cv.vline(sx, 20, 28, "steel", 3)
        cv.vline(sx + 1, 20, 28, "steel", 1)
        cv.px(sx, 21, "steel", 5)
        cv.px(sx, 26, "steel", 5)

    # Ornate brass lockplate & keyhole on chest front (x=37..41, y=21..25)
    cv.rect(37, 21, 41, 24, "yellow", 4)
    cv.hline(38, 40, 25, "yellow", 3)
    cv.hline(37, 40, 21, "yellow", 5)
    cv.vline(39, 22, 23, "kuro", 0)  # Keyhole

    # Gold chain / coins spilling over front-right lip of chest (x=42..43, y=20..23)
    cv.px(42, 20, "yellow", 5)
    cv.px(43, 21, "yellow", 4)
    cv.px(42, 22, "orange", 4)
    cv.px(43, 23, "yellow", 5)

    return cv


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("wr-ogv2-scrap-generator.png", "wasteland_ruins", build_scrap_generator),
        ("sk-ogv2-aether-waystone.png", "sky_island", build_aether_waystone),
        ("pr-ogv2-mammoth-totem-fire.png", "prehistoric", build_mammoth_totem_fire),
        ("sp-ogv2-brass-boiler-engine.png", "steampunk_city", build_brass_boiler_engine),
        ("gm-ogv2-pipe-organ-altar.png", "gothic_manor", build_pipe_organ_altar),
        ("pi-ogv2-captain-chart-chest.png", "pirate_isles", build_captain_chart_chest),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    failed = False

    print(f"{'Sprite':<34} {'Bundle':<17} {'Size':<7} {'Opaque':>6} {'Colors':>6} {'PV':>3} {'AV':>3} {'PB':>3} {'Status'}")
    print("-" * 95)
    for filename, bundle, builder in targets:
        out_path = OUT_DIR / filename
        canvas = builder(ramps)
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        if not rep.ok:
            failed = True
        print(
            f"{filename:<34} {bundle:<17} {f'{rep.width}x{rep.height}':<7} "
            f"{rep.opaque_pixels:>6} {rep.unique_colors:>6} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>3} {status}"
        )

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
