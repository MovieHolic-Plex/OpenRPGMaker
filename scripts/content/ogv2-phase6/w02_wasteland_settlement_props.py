#!/usr/bin/env python3
"""OGv2 Phase-6 P6-02: Wasteland Settlement, Tinkering Workbench, Decon Arch & Specimen Lab Props.

Pure 1-Pass generation of 6 16px-grid 3/4 top-down pixel-art objects locked to
harness/object-gen-v2/palettes/fable-city.json (zero #000000, binary alpha 0/255):
  1. wl-ogv2-weapon-armor-bench.png  (48x32, 3x2) - Survivor weapon & armor modding workbench
  2. wl-ogv2-rad-decon-arch.png      (48x48, 3x3) - Radiation decontamination misting arch (tile 1,2 transparent)
  3. wl-ogv2-mutant-specimen-vat.png (32x48, 2x3) - Ruined lab bioluminescent stasis cylinder
  4. wl-ogv2-scrap-barter-stall.png  (64x48, 4x3) - Wasteland bazaar trader stall
  5. wl-ogv2-drum-stove-camp.png     (48x32, 3x2) - 55-gallon oil-drum wood stove & salvaged car-seat couch
  6. wl-ogv2-solar-wind-rig.png      (32x64, 2x4) - Salvaged vertical Savonius drum wind-turbine & battery bank
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"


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


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.dot(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.dot(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.dot(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.dot(x, y, col)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / name
        self.im.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# 1. wl-ogv2-weapon-armor-bench.png (48x32, 3x2)
# Survivor weapon & armor modding workbench
# ---------------------------------------------------------------------------
def build_weapon_armor_bench() -> Path:
    cv = Canvas(48, 32)

    # Ground contact shadows under bench & gas cylinder
    cv.hline(3, 38, 30, c("asphalt", 0))
    cv.hline(4, 37, 29, c("asphalt", 1))
    cv.ellipse(42.0, 29.5, 4.2, 1.6, c("asphalt", 0))

    # Rear steel pegboard frame (x=4..36, y=1..12)
    cv.box(4, 1, 36, 12, c("steel", 0), c("asphalt", 2))
    cv.hline(5, 35, 2, c("steel", 3))  # top bevel highlight
    cv.vline(5, 2, 11, c("steel", 2))
    cv.vline(35, 2, 11, c("steel", 1))
    # Perforated pegboard dot matrix + rust patches
    for py in range(4, 11, 2):
        for px in range(7, 34, 2):
            cv.dot(px, py, c("kuro", 0) if (px + py) % 4 == 0 else c("asphalt", 1))
    cv.rect(20, 3, 23, 5, c("brick", 2))
    cv.dot(21, 4, c("orange", 2))

    # Hung tools on pegboard:
    # 1) Open-end wrench (x=7..10, y=3..10)
    cv.vline(8, 4, 9, c("steel", 4))
    cv.vline(9, 4, 9, c("steel", 2))
    cv.dot(7, 3, c("steel", 5))
    cv.dot(10, 3, c("steel", 4))
    cv.dot(7, 4, c("steel", 3))
    cv.dot(10, 4, c("steel", 2))
    cv.dot(8, 10, c("steel", 5))

    # 2) Hacksaw (x=12..19, y=3..9)
    cv.hline(13, 18, 3, c("orange", 3))
    cv.hline(13, 18, 4, c("orange", 1))
    cv.vline(12, 4, 7, c("orange", 3))
    cv.vline(13, 5, 7, c("brick", 1))
    cv.vline(19, 4, 7, c("steel", 3))
    cv.hline(13, 19, 8, c("steel", 5))
    for sx in range(14, 19, 2):
        cv.dot(sx, 9, c("steel", 3))

    # 3) Salvaged riveted pauldron / scrap chest armor plate on hooks (x=25..34, y=2..10)
    cv.dot(27, 2, c("steel", 4))
    cv.dot(32, 2, c("steel", 4))
    cv.ellipse(29.5, 6.5, 4.5, 3.6, c("steel", 0))
    cv.ellipse(29.5, 6.3, 3.6, 2.7, c("steel", 3))
    cv.hline(27, 31, 4, c("steel", 5))
    cv.hline(26, 32, 6, c("brick", 3))  # rusted stripe / battle scar
    cv.dot(27, 5, c("steel", 6))
    cv.dot(32, 5, c("steel", 4))
    cv.dot(27, 8, c("brick", 1))
    cv.dot(31, 8, c("steel", 2))

    # Under-bench legs & slatted storage shelf (x=4..36, y=20..29)
    cv.rect(5, 20, 35, 28, c("darkwood", 0))
    # Lower shelf planks (y=24..27)
    cv.rect(6, 24, 34, 26, c("wood", 2))
    cv.hline(6, 34, 24, c("wood", 4))
    cv.hline(6, 34, 27, c("wood", 0))
    # Olive-drab ammo/parts crate on lower shelf (x=8..16, y=21..26)
    cv.box(8, 21, 16, 26, c("moss", 0), c("moss", 2))
    cv.hline(9, 15, 22, c("moss", 4))
    cv.dot(11, 24, c("yellow", 3))
    cv.dot(13, 24, c("yellow", 3))
    # Scrap coil & rusted oil can on lower shelf (x=20..31, y=21..26)
    cv.ellipse(23.0, 24.0, 2.8, 2.0, c("orange", 1))
    cv.ellipse(23.0, 23.6, 2.0, 1.3, c("orange", 3))
    cv.dot(23, 24, c("darkwood", 0))
    cv.box(28, 21, 32, 26, c("brick", 0), c("brick", 3))
    cv.hline(29, 31, 22, c("orange", 4))

    # Heavy bolted steel & timber bench legs
    for lx in (4, 34):
        cv.rect(lx, 20, lx + 2, 29, c("steel", 1))
        cv.vline(lx, 20, 29, c("steel", 0))
        cv.vline(lx + 1, 20, 28, c("steel", 3))
        cv.dot(lx + 1, 22, c("steel", 5))
        cv.dot(lx + 1, 27, c("brick", 3))

    # 3/4 Top-down heavy scarred timber workbench top (x=2..37, y=12..20)
    cv.box(2, 12, 37, 19, c("wood", 0), c("wood", 4))
    cv.hline(3, 36, 13, c("cedar", 5))  # top-left lit plank highlight
    cv.hline(3, 36, 15, c("wood", 2))   # plank seam 1
    cv.hline(3, 36, 16, c("cedar", 4))
    cv.hline(3, 36, 18, c("wood", 3))
    # Front thick plank edge + bolted iron corner brackets (y=19..21)
    cv.rect(2, 19, 37, 21, c("wood", 2))
    cv.hline(2, 37, 19, c("wood", 5))
    cv.hline(2, 37, 21, c("wood", 0))
    cv.rect(2, 19, 5, 21, c("steel", 2))
    cv.dot(3, 20, c("steel", 5))
    cv.rect(34, 19, 37, 21, c("steel", 2))
    cv.dot(36, 20, c("steel", 5))

    # Dark grease stain & saw scars on tabletop
    cv.ellipse(26.0, 16.5, 2.5, 1.3, c("darkwood", 2))
    cv.line(13, 14, 15, 16, c("wood", 1))

    # Disassembled wasteland rifle receiver & barrel on bench (x=14..27, y=13..17)
    cv.hline(14, 25, 14, c("kuro", 2))
    cv.hline(14, 21, 15, c("steel", 4))
    cv.rect(14, 15, 17, 17, c("cha", 3))  # wooden rifle stock
    cv.dot(15, 16, c("cha", 5))
    cv.rect(18, 14, 21, 16, c("steel", 2))
    cv.dot(19, 14, c("steel", 5))
    # Brass shell casings & small hammer
    cv.dot(23, 17, c("yellow", 4))
    cv.dot(25, 17, c("yellow", 3))
    cv.dot(24, 18, c("yellow", 5))
    cv.line(28, 14, 30, 17, c("cedar", 4))
    cv.rect(27, 13, 29, 14, c("steel", 4))

    # Front-left cast-iron bench vise (x=5..12, y=13..22)
    cv.box(6, 13, 11, 18, c("tile", 0), c("tile", 2))
    cv.hline(7, 10, 14, c("steel", 5))  # steel jaws
    cv.hline(7, 10, 16, c("steel", 4))
    cv.hline(5, 12, 15, c("brick", 3))  # clamped rusted pipe piece
    cv.rect(7, 18, 10, 21, c("tile", 1))
    cv.vline(8, 19, 22, c("steel", 4))  # vise screw
    cv.hline(6, 11, 22, c("steel", 5))  # T-handle bar
    cv.dot(6, 22, c("steel", 6))
    cv.dot(11, 22, c("steel", 3))

    # Right side: Pressurized welding gas cylinder + regulator + hose + torch (x=38..46, y=7..29)
    # Cylinder body (teal/blue weathered steel with rust patches)
    cv.box(39, 11, 45, 28, c("teal", 0), c("teal", 2))
    cv.ellipse(42.0, 11.5, 3.2, 2.2, c("teal", 0))
    cv.ellipse(42.0, 11.3, 2.4, 1.5, c("teal", 3))
    cv.dot(41, 10, c("teal", 4))
    cv.vline(40, 12, 27, c("teal", 3))
    cv.vline(41, 13, 26, c("teal", 4))
    cv.vline(44, 12, 27, c("teal", 1))
    # Rust streaks & chain strap securing tank to bench
    cv.rect(42, 18, 44, 21, c("brick", 2))
    cv.dot(43, 19, c("orange", 2))
    cv.hline(36, 45, 22, c("steel", 2))
    cv.hline(37, 44, 22, c("steel", 4))
    # Brass valve & dual pressure gauges at top (y=6..10)
    cv.rect(41, 7, 43, 9, c("yellow", 2))
    cv.dot(42, 7, c("yellow", 4))
    cv.box(39, 6, 41, 8, c("steel", 1), c("white", 5))
    cv.box(43, 6, 45, 8, c("steel", 1), c("white", 5))
    # Dark rubber hose curving onto right bench edge + brass torch & pilot spark
    cv.line(39, 9, 37, 13, c("kuro", 1))
    cv.line(37, 13, 35, 16, c("brick", 2))
    cv.line(34, 16, 32, 15, c("yellow", 3))
    cv.dot(31, 14, c("glass", 6))
    cv.dot(30, 14, c("coolwhite", 5))
    cv.dot(31, 13, c("glass", 4))

    return cv.save("wl-ogv2-weapon-armor-bench.png")


# ---------------------------------------------------------------------------
# 2. wl-ogv2-rad-decon-arch.png (48x48, 3x3)
# Radiation decontamination misting arch — tile (1,2) x=16..31, y=32..47 MUST be alpha=0!
# ---------------------------------------------------------------------------
def build_rad_decon_arch() -> Path:
    cv = Canvas(48, 48)

    # Left & Right floor footpad shadows (strictly outside x=16..31, y=32..47)
    cv.rect(1, 43, 15, 46, c("asphalt", 0))
    cv.rect(32, 43, 46, 46, c("asphalt", 0))

    # --- Overhead 3/4 arch bridge (x=7..40, y=1..18) ---
    # Top rotating/flashing orange hazmat beacon (x=21..26, y=1..5)
    cv.box(21, 4, 26, 6, c("steel", 0), c("steel", 2))
    cv.box(22, 1, 25, 4, c("orange", 1), c("orange", 4))
    cv.dot(23, 2, c("yellow", 5))
    cv.dot(24, 2, c("orange", 5))

    # Arch 3/4 top horizontal girder plane (x=8..39, y=5..10)
    cv.box(8, 5, 39, 10, c("steel", 0), c("steel", 3))
    cv.hline(9, 38, 6, c("steel", 5))
    cv.hline(9, 38, 7, c("steel", 4))
    # Pressurized top manifold pipe running across top girder
    cv.hline(10, 37, 8, c("ibushi", 5))
    cv.hline(10, 37, 9, c("ibushi", 2))

    # Front header fascia with yellow/charcoal hazard chevrons (x=8..39, y=10..15)
    cv.box(8, 10, 39, 15, c("kuro", 0), c("kuro", 1))
    for x in range(9, 39):
        stripe = ((x + 0) // 3) % 2 == 0
        for y in range(11, 15):
            on_yel = ((x + y) // 3) % 2 == 0
            cv.dot(x, y, c("yellow", 3 if y < 13 else 2) if on_yel else c("kuro", 1))
    # Rust weathering on header corners
    cv.rect(9, 11, 11, 13, c("brick", 2))
    cv.dot(36, 13, c("brick", 3))

    # Underside soffit of arch + 3 brass misting nozzles (y=15..18)
    cv.rect(14, 15, 33, 16, c("steel", 1))
    cv.hline(15, 32, 16, c("steel", 0))
    for nx in (18, 23, 29):
        cv.rect(nx, 15, nx + 1, 17, c("yellow", 2))
        cv.dot(nx, 16, c("yellow", 4))
        cv.dot(nx, 18, c("steel", 5))

    # Fine decontamination mist spray droplets strictly in y=19..29 (well above y=32!)
    mist_pts = [
        (17, 20, "glass", 6), (19, 21, "teal", 4), (16, 23, "glass", 5), (18, 25, "teal", 5), (17, 28, "glass", 4),
        (23, 19, "glass", 6), (22, 22, "teal", 5), (24, 21, "glass", 5), (23, 25, "glass", 6), (21, 27, "teal", 4), (25, 28, "glass", 5),
        (29, 20, "glass", 6), (30, 22, "teal", 4), (28, 24, "glass", 5), (30, 26, "teal", 5), (29, 29, "glass", 4),
    ]
    for mx, my, mr, mi in mist_pts:
        cv.dot(mx, my, c(mr, mi))

    # --- Left Pier & Chemical Neutralizer Drum (x=1..15, y=9..45) ---
    # Steel H-beam pier (x=9..15, y=9..43)
    cv.box(9, 9, 15, 43, c("steel", 0), c("steel", 2))
    cv.vline(10, 10, 42, c("steel", 4))
    cv.vline(12, 10, 42, c("asphalt", 1))  # H-beam web recess
    cv.vline(13, 10, 42, c("asphalt", 2))
    cv.vline(14, 10, 42, c("steel", 3))
    # Diagonal gusset brace at inner upper corner (x=15, y=16..20 -> stays <=15!)
    cv.rect(13, 15, 15, 19, c("yellow", 2))
    cv.dot(14, 16, c("kuro", 1))
    cv.dot(15, 17, c("kuro", 1))
    # Yellow/charcoal hazard band mid-pier
    for y in range(24, 30):
        for x in range(10, 15):
            cv.dot(x, y, c("yellow", 3) if (x + y) % 3 != 0 else c("kuro", 1))
    # Left bolted steel footplate (x=7..15, y=41..45)
    cv.box(7, 41, 15, 45, c("steel", 0), c("steel", 3))
    cv.hline(8, 14, 42, c("yellow", 3))
    cv.dot(8, 43, c("steel", 5))
    cv.dot(14, 43, c("steel", 5))

    # Blue/teal chemical neutralizer drum on outer left (x=1..9, y=24..44)
    cv.box(1, 27, 9, 44, c("blue", 0), c("blue", 2))
    cv.ellipse(5.0, 27.0, 4.0, 2.2, c("blue", 0))
    cv.ellipse(5.0, 26.8, 3.2, 1.5, c("blue", 4))
    cv.dot(4, 26, c("steel", 5))  # bung cap
    cv.vline(2, 28, 43, c("blue", 3))
    cv.vline(3, 29, 42, c("blue", 4))
    cv.vline(8, 28, 43, c("blue", 1))
    cv.hline(2, 8, 33, c("blue", 4))  # drum rib 1
    cv.hline(2, 8, 38, c("blue", 4))  # drum rib 2
    # Hazmat yellow diamond band & rust streak on drum
    cv.rect(4, 34, 6, 36, c("yellow", 3))
    cv.dot(5, 35, c("orange", 2))
    cv.rect(6, 39, 8, 42, c("brick", 2))
    # Supply hose from drum up into left pier manifold
    cv.line(6, 26, 8, 20, c("teal", 2))
    cv.line(8, 20, 10, 14, c("teal", 3))

    # --- Right Pier, Geiger Dial Box & Pressurized Tank (x=32..46, y=9..45) ---
    # Steel H-beam pier (x=32..38, y=9..43)
    cv.box(32, 9, 38, 43, c("steel", 0), c("steel", 2))
    cv.vline(33, 10, 42, c("steel", 4))
    cv.vline(34, 10, 42, c("asphalt", 2))
    cv.vline(35, 10, 42, c("asphalt", 1))
    cv.vline(37, 10, 42, c("steel", 1))
    cv.rect(32, 15, 34, 19, c("yellow", 2))
    cv.dot(32, 17, c("kuro", 1))
    cv.dot(33, 16, c("kuro", 1))
    for y in range(24, 30):
        for x in range(33, 38):
            cv.dot(x, y, c("yellow", 3) if (x + y) % 3 != 0 else c("kuro", 1))
    # Right bolted steel footplate (x=32..40, y=41..45)
    cv.box(32, 41, 40, 45, c("steel", 0), c("steel", 3))
    cv.hline(33, 39, 42, c("yellow", 3))
    cv.dot(33, 43, c("steel", 5))
    cv.dot(39, 43, c("steel", 5))

    # Analog Geiger counter dial box mounted on right pier (x=36..45, y=18..31)
    cv.box(36, 18, 45, 31, c("yellow", 0), c("yellow", 3))
    cv.hline(37, 44, 19, c("yellow", 5))  # 3/4 top lid highlight of control box
    cv.hline(37, 44, 20, c("yellow", 2))
    # Circular white analog Geiger dial face (x=38..43, y=21..26)
    cv.box(38, 21, 43, 26, c("kuro", 1), c("cream", 5))
    cv.dot(40, 25, c("kuro", 1))          # dial pivot
    cv.line(40, 25, 42, 22, c("red", 3))  # orange-red radiation needle
    cv.dot(39, 22, c("green", 3))         # safe arc tick
    cv.dot(42, 23, c("orange", 3))        # hot arc tick
    # Status lamps & toggle switch below dial
    cv.dot(38, 28, c("green", 4))
    cv.dot(40, 28, c("red", 4))
    cv.rect(42, 28, 43, 29, c("steel", 4))

    # Outer-right pressurized orange/rust canister (x=40..46, y=31..44)
    cv.box(40, 32, 46, 44, c("brick", 0), c("orange", 2))
    cv.hline(41, 45, 31, c("orange", 4))
    cv.vline(41, 33, 43, c("orange", 3))
    cv.vline(45, 33, 43, c("brick", 1))
    cv.hline(41, 45, 37, c("steel", 3))

    # Enforce 100% transparent walk-through tile (1,2) x=16..31, y=32..47
    cv.clear_rect(16, 32, 31, 47)

    return cv.save("wl-ogv2-rad-decon-arch.png")


# ---------------------------------------------------------------------------
# 3. wl-ogv2-mutant-specimen-vat.png (32x48, 2x3)
# Ruined lab bioluminescent stasis cylinder
# ---------------------------------------------------------------------------
def build_mutant_specimen_vat() -> Path:
    cv = Canvas(32, 48)

    # Tangled floor cables & base shadow (y=40..46)
    cv.ellipse(15.5, 43.0, 12.0, 3.2, c("asphalt", 0))
    # Thick power/coolant floor cables snaking out left & right
    cv.line(1, 44, 7, 42, c("kuro", 1))
    cv.line(1, 45, 7, 43, c("kuro", 2))
    cv.line(2, 46, 9, 45, c("orange", 2))
    cv.line(24, 42, 30, 44, c("teal", 1))
    cv.line(24, 43, 30, 45, c("teal", 3))
    cv.line(22, 45, 29, 46, c("kuro", 1))

    # Heavy rusted steel lower containment pedestal (x=5..26, y=34..44)
    cv.box(5, 36, 26, 44, c("steel", 0), c("steel", 2))
    cv.ellipse(15.5, 36.0, 10.5, 2.8, c("steel", 0))
    cv.ellipse(15.5, 35.8, 9.5, 2.0, c("steel", 3))
    cv.vline(7, 37, 43, c("steel", 4))
    cv.vline(24, 37, 43, c("steel", 1))
    # Rust corrosion & cracked dark bio-monitor plaque on base front
    cv.rect(6, 39, 9, 43, c("brick", 2))
    cv.dot(7, 41, c("orange", 2))
    cv.box(12, 38, 19, 42, c("kuro", 0), c("kuro", 1))
    cv.dot(14, 40, c("green", 4))
    cv.dot(16, 40, c("red", 3))
    cv.dot(17, 39, c("foliage", 5))
    cv.rect(21, 38, 24, 42, c("cha", 2))

    # Glass stasis cylinder filled with glowing lime-emerald fluid (x=7..24, y=10..35)
    for y in range(10, 36):
        for x in range(7, 25):
            if x in (7, 24):
                cv.dot(x, y, c("teal", 0))
            elif x in (8, 23):
                cv.dot(x, y, c("teal", 2))
            elif x in (9, 22):
                cv.dot(x, y, c("green", 2))
            elif x in (10, 11, 20, 21):
                cv.dot(x, y, c("green", 3))
            else:
                # Bright bioluminescent lime-emerald core
                cv.dot(x, y, c("foliage", 5) if (x + y) % 5 != 0 else c("green", 4))

    # Elliptical meniscus of glowing fluid at top inside tank (y=11..14)
    cv.ellipse(15.5, 12.5, 7.2, 1.8, c("foliage", 6))
    cv.ellipse(15.5, 12.5, 5.0, 1.0, c("yellow", 5))

    # Suspended mutant spore-pod & curling tendrils inside vat (x=11..20, y=15..31)
    # Tendrils reaching up & down
    cv.line(15, 14, 13, 18, c("maple", 2))
    cv.line(16, 15, 19, 19, c("pink", 2))
    cv.line(15, 25, 12, 31, c("maple", 2))
    cv.line(16, 25, 19, 30, c("pink", 1))
    cv.line(15, 26, 15, 32, c("maple", 3))
    # Bulbous mutant spore core (x=12..19, y=18..25)
    cv.ellipse(15.5, 21.5, 3.6, 3.8, c("maple", 1))
    cv.ellipse(15.2, 21.2, 2.7, 2.8, c("pink", 3))
    # Glowing spore pustules on specimen
    cv.dot(14, 20, c("yellow", 5))
    cv.dot(17, 21, c("foliage", 6))
    cv.dot(15, 23, c("yellow", 4))
    cv.dot(13, 22, c("pink", 4))

    # Rising oxygen/stasis bubbles & specular left glass highlight
    for bx, by in ((11, 16), (19, 15), (12, 27), (18, 28), (14, 31)):
        cv.dot(bx, by, c("coolwhite", 5))
    cv.vline(9, 13, 33, c("green", 5))
    cv.vline(10, 14, 26, c("coolwhite", 5))

    # Jagged crack in reinforced glass (front-right) + glowing ooze seepage trickle!
    cv.line(18, 17, 21, 21, c("teal", 0))
    cv.line(21, 21, 19, 25, c("teal", 0))
    cv.line(21, 21, 23, 23, c("glass", 6))
    cv.dot(20, 22, c("coolwhite", 5))
    # Bioluminescent green leak trickling down outer glass & pedestal
    cv.vline(20, 25, 36, c("foliage", 5))
    cv.dot(20, 37, c("foliage", 6))
    cv.dot(21, 37, c("green", 4))

    # External rusted steel vertical tie-rods flanking cylinder
    cv.vline(6, 11, 35, c("steel", 1))
    cv.vline(25, 11, 35, c("brick", 1))

    # Top heavy rusted steel end-cap in 3/4 top-down view (x=5..26, y=2..11)
    cv.box(5, 7, 26, 11, c("steel", 0), c("steel", 2))
    cv.ellipse(15.5, 6.0, 10.5, 3.6, c("steel", 0))
    cv.ellipse(15.5, 5.8, 9.4, 2.8, c("steel", 3))
    cv.ellipse(15.5, 5.5, 6.0, 1.7, c("ibushi", 2))
    cv.hline(9, 21, 4, c("steel", 5))
    # Rust patches, rivets & broken top coolant pipe stub
    cv.rect(19, 5, 23, 8, c("brick", 2))
    cv.dot(21, 6, c("orange", 2))
    for rx in (8, 12, 16, 20, 23):
        cv.dot(rx, 9, c("steel", 5) if rx < 18 else c("brick", 3))
    cv.rect(13, 1, 16, 5, c("steel", 1))
    cv.dot(14, 2, c("steel", 4))
    cv.line(16, 2, 20, 1, c("orange", 2))

    return cv.save("wl-ogv2-mutant-specimen-vat.png")


# ---------------------------------------------------------------------------
# 4. wl-ogv2-scrap-barter-stall.png (64x48, 4x3)
# Wasteland bazaar trader stall
# ---------------------------------------------------------------------------
def build_scrap_barter_stall() -> Path:
    cv = Canvas(64, 48)

    # Ground contact shadow across stall footprint
    cv.rect(2, 44, 61, 46, c("asphalt", 0))
    cv.rect(3, 43, 60, 45, c("soil", 0))

    # Corner timber/scrap-pipe support posts (left x=5..7, right x=56..58)
    for px in (5, 56):
        cv.rect(px, 6, px + 2, 43, c("wood", 1))
        cv.vline(px, 6, 43, c("wood", 0))
        cv.vline(px + 1, 6, 43, c("wood", 3))

    # Shadowed interior backdrop & back storage shelf (x=8..55, y=18..28)
    cv.rect(8, 18, 55, 28, c("darkwood", 0))
    cv.rect(9, 22, 54, 24, c("wood", 2))
    cv.hline(9, 54, 22, c("wood", 4))
    # Back-shelf goods: glass water carboys, wooden crate, rolled tarp
    cv.box(11, 18, 16, 22, c("glass", 1), c("teal", 3))
    cv.dot(12, 19, c("glass", 5))
    cv.box(18, 18, 25, 22, c("wood", 0), c("cedar", 3))
    cv.hline(19, 24, 19, c("cedar", 5))
    cv.box(28, 19, 36, 22, c("moss", 0), c("moss", 2))
    cv.box(40, 18, 46, 22, c("brick", 1), c("brick", 3))
    cv.box(48, 18, 53, 22, c("glass", 1), c("glass", 4))

    # --- Patched Canvas & Corrugated Tin Lean-To Awning (x=2..61, y=2..20) ---
    # Left & center stitched canvas tarp (x=2..38, y=2..19)
    for y in range(2, 20):
        # Slight step-in at top ridge for authentic 3/4 roof slope
        inset = max(0, (8 - y) // 2)
        x_start = 2 + inset
        for x in range(x_start, 39):
            if y == 2 or x == x_start:
                cv.dot(x, y, c("soil", 0))
            elif y == 19:
                # Scalloped canvas valance edge
                cv.dot(x, y, c("cream", 1) if (x // 3) % 2 == 0 else c("soil", 0))
            else:
                # Base sun-bleached canvas with diagonal shade gradient
                shade = 4 if y < 8 else (3 if y < 14 else 2)
                cv.dot(x, y, c("cream", shade))

    # Sewn olive-drab & tan patches on canvas + cross-stitch marks
    cv.box(10, 5, 20, 12, c("moss", 1), c("moss", 3))
    cv.hline(11, 19, 6, c("moss", 4))
    for sx in (10, 14, 18):
        cv.dot(sx, 5, c("straw", 4))
        cv.dot(sx, 12, c("straw", 4))
    cv.box(24, 9, 34, 16, c("straw", 1), c("straw", 3))
    cv.hline(25, 33, 10, c("straw", 4))

    # Right overlapping corrugated rusted tin sheets (x=37..61, y=3..19)
    for y in range(3, 20):
        inset = max(0, (9 - y) // 2)
        x_end = 61 - inset
        for x in range(37, x_end + 1):
            if y == 3 or x == x_end or x == 37:
                cv.dot(x, y, c("steel", 0))
            elif y == 19:
                cv.dot(x, y, c("steel", 1) if x % 3 != 0 else c("brick", 1))
            else:
                rib = (x - 37) % 3
                col = c("steel", 4 if y < 10 else 3) if rib == 0 else (c("steel", 2) if rib == 1 else c("ibushi", 1))
                cv.dot(x, y, col)
    # Rust patches across corrugated tin roof
    cv.rect(41, 6, 46, 11, c("brick", 3))
    cv.rect(42, 7, 45, 9, c("orange", 2))
    cv.rect(50, 12, 56, 17, c("brick", 2))
    cv.dot(52, 14, c("orange", 3))

    # Hanging trade lantern under left awning (x=11..15, y=19..25)
    cv.vline(13, 19, 20, c("steel", 2))
    cv.box(11, 20, 15, 24, c("orange", 1), c("yellow", 4))
    cv.dot(13, 22, c("yellow", 5))
    cv.hline(11, 15, 24, c("steel", 1))

    # --- Front Barter Counter (x=4..59, y=26..44) ---
    # 3/4 Countertop plank plane (x=4..59, y=26..34)
    cv.box(4, 26, 59, 34, c("wood", 0), c("wood", 4))
    cv.hline(5, 58, 27, c("cedar", 5))
    cv.hline(5, 58, 30, c("wood", 2))
    cv.hline(5, 58, 31, c("cedar", 4))
    # Riveted metal patch plate on countertop
    cv.box(32, 27, 46, 33, c("steel", 1), c("steel", 3))
    cv.dot(33, 28, c("steel", 5))
    cv.dot(45, 28, c("steel", 5))

    # Countertop Props (left to right, ZERO letters):
    # 1) Olive-drab & rusted steel ammo boxes + brass shells (x=7..19, y=24..32)
    cv.box(7, 25, 15, 31, c("moss", 0), c("moss", 2))
    cv.hline(8, 14, 26, c("moss", 4))
    cv.dot(10, 28, c("yellow", 3))
    cv.dot(12, 28, c("yellow", 3))
    cv.box(14, 27, 19, 32, c("steel", 0), c("brick", 2))
    cv.hline(15, 18, 28, c("orange", 3))
    cv.dot(17, 33, c("yellow", 4))
    cv.dot(19, 33, c("yellow", 5))

    # 2) Stacked tin canned rations with colored paper bands (x=22..30, y=24..32)
    for cx, cy, band in ((22, 28, "red"), (26, 28, "blue"), (24, 24, "orange")):
        cv.box(cx, cy, cx + 3, cy + 4, c("steel", 1), c("steel", 4))
        cv.hline(cx + 1, cy, cx + 2, c("steel", 6))
        cv.hline(cx + 1, cy + 2, cx + 2, c(band, 3))

    # 3) Two-pan brass barter scale (x=35..44, y=22..32)
    cv.rect(38, 30, 41, 32, c("cha", 2))
    cv.vline(39, 22, 30, c("yellow", 3))
    cv.hline(35, 43, 23, c("yellow", 4))
    cv.dot(39, 22, c("yellow", 5))
    # Left & right suspended brass pans
    cv.vline(36, 24, 27, c("steel", 3))
    cv.hline(34, 38, 28, c("yellow", 3))
    cv.dot(36, 27, c("orange", 4))  # scrap copper piece in pan
    cv.vline(42, 24, 27, c("steel", 3))
    cv.hline(40, 44, 28, c("yellow", 3))
    cv.dot(42, 27, c("steel", 5))

    # 4) Warm glowing kerosene lantern on right counter (x=50..55, y=23..32)
    cv.box(50, 29, 55, 32, c("brick", 0), c("brick", 3))
    cv.box(51, 25, 54, 29, c("orange", 2), c("yellow", 4))
    cv.dot(52, 27, c("yellow", 5))
    cv.dot(53, 26, c("white", 6))
    cv.hline(51, 54, 24, c("steel", 2))
    # Warm lantern glow on wood around base
    cv.hline(49, 56, 32, c("orange", 4))

    # Counter Front Apron: corrugated scrap metal & nailed boards (x=4..59, y=34..44)
    cv.box(4, 34, 59, 44, c("wood", 0), c("wood", 2))
    # Left wood planks (x=5..24)
    for py in (36, 39, 42):
        cv.hline(5, 24, py, c("floorwood", 3))
        cv.hline(5, 24, py + 1, c("wood", 1))
    # Center corrugated tin patch (x=25..44, y=35..43)
    for x in range(25, 45):
        col = c("steel", 3) if x % 2 == 0 else c("steel", 1)
        cv.vline(x, 35, 43, col)
    cv.rect(28, 38, 33, 42, c("brick", 2))
    cv.dot(30, 40, c("orange", 2))
    # Right painted hazard metal panel (x=45..58, y=35..43)
    cv.rect(45, 35, 58, 43, c("kawara", 2))
    cv.hline(46, 57, 36, c("kawara", 4))
    cv.rect(48, 38, 55, 41, c("yellow", 2))
    cv.hline(49, 54, 39, c("brick", 2))

    # Small burlap sack & crate resting at front-left foot of counter (x=2..11, y=37..45)
    cv.box(2, 38, 8, 45, c("straw", 0), c("straw", 2))
    cv.hline(3, 7, 39, c("straw", 4))
    cv.hline(3, 7, 41, c("soil", 1))

    return cv.save("wl-ogv2-scrap-barter-stall.png")


# ---------------------------------------------------------------------------
# 5. wl-ogv2-drum-stove-camp.png (48x32, 3x2)
# 55-gallon oil-drum wood stove & salvaged car-seat couch
# ---------------------------------------------------------------------------
def build_drum_stove_camp() -> Path:
    cv = Canvas(48, 32)

    # Contact shadows under firewood, stove, and car-seat couch
    cv.ellipse(11.0, 29.0, 8.5, 2.0, c("asphalt", 0))
    cv.rect(20, 28, 45, 30, c("asphalt", 0))
    cv.rect(21, 27, 44, 29, c("asphalt", 1))

    # --- Left: 55-Gallon Oil-Drum Wood Stove & Stovepipe (x=1..18, y=1..30) ---
    # Tall sheet-metal stovepipe rising at back-center of drum (x=9..13, y=2..13)
    cv.box(9, 2, 13, 13, c("kuro", 0), c("steel", 2))
    cv.vline(10, 3, 12, c("steel", 4))
    cv.vline(12, 3, 12, c("kuro", 1))
    cv.hline(9, 13, 7, c("brick", 2))   # rusted pipe joint collar
    cv.hline(8, 10, 9, c("steel", 3))   # damper key handle
    # Subtle rising ember & smoke dots at pipe mouth (y=0..2)
    cv.dot(11, 1, c("orange", 4))
    cv.dot(13, 0, c("concrete", 3))
    cv.dot(14, 1, c("concrete", 4))

    # Welded rebar stove legs (y=26..30)
    cv.vline(6, 26, 29, c("kuro", 1))
    cv.vline(16, 26, 29, c("kuro", 1))
    cv.vline(11, 27, 30, c("kuro", 0))

    # 55-gallon rusted barrel body (x=4..18, y=11..27)
    cv.box(4, 13, 18, 27, c("brick", 0), c("brick", 2))
    cv.vline(5, 14, 26, c("brick", 3))
    cv.vline(6, 14, 26, c("orange", 2))
    cv.vline(16, 14, 26, c("cha", 1))
    cv.vline(17, 14, 26, c("kuro", 1))
    # Scorched dark soot & stamped barrel ribs
    cv.rect(7, 14, 15, 17, c("asphalt", 2))
    cv.hline(5, 17, 17, c("brick", 4))
    cv.hline(5, 17, 25, c("brick", 3))

    # 3/4 Top circular barrel lid (x=4..18, y=10..15) + battered tin coffee pot!
    cv.ellipse(11.0, 12.5, 6.8, 2.3, c("kuro", 0))
    cv.ellipse(11.0, 12.3, 5.8, 1.6, c("asphalt", 2))
    cv.hline(7, 14, 11, c("steel", 3))
    # Small tin coffee pot warming on front-right of stove lid (x=13..16, y=9..13)
    cv.box(13, 9, 16, 13, c("steel", 1), c("steel", 4))
    cv.dot(14, 9, c("steel", 6))
    cv.dot(17, 10, c("steel", 2))  # pot handle

    # Cut firebox window with iron grate bars & bright glowing fire (x=7..15, y=18..24)
    cv.box(7, 18, 15, 24, c("kuro", 0), c("red", 3))
    cv.rect(8, 19, 14, 23, c("orange", 4))
    cv.rect(9, 20, 13, 22, c("yellow", 4))
    cv.dot(11, 21, c("yellow", 5))
    cv.dot(10, 21, c("white", 6))
    # Vertical iron grate bars over fire
    cv.vline(9, 18, 24, c("kuro", 1))
    cv.vline(11, 18, 24, c("kuro", 1))
    cv.vline(13, 18, 24, c("kuro", 1))

    # Small stack of split firewood logs at front-left of stove (x=1..6, y=24..29)
    cv.box(1, 25, 6, 29, c("wood", 0), c("wood", 3))
    cv.hline(2, 5, 26, c("cedar", 5))
    cv.dot(6, 26, c("cedar", 6))
    cv.dot(6, 28, c("cedar", 5))

    # --- Right: Salvaged Car Bench-Seat Couch on Cinderblocks (x=20..46, y=9..29) ---
    # Concrete cinderblock & rusted car-frame base (y=24..29)
    cv.box(21, 25, 27, 29, c("concrete", 0), c("concrete", 2))
    cv.hline(22, 26, 25, c("concrete", 4))
    cv.dot(23, 27, c("asphalt", 0))  # cinderblock core hole
    cv.dot(25, 27, c("asphalt", 0))
    cv.box(38, 25, 44, 29, c("concrete", 0), c("concrete", 2))
    cv.hline(39, 43, 25, c("concrete", 4))
    cv.dot(40, 27, c("asphalt", 0))
    cv.dot(42, 27, c("asphalt", 0))
    # Rusted steel car-seat frame rail spanning between cinderblocks
    cv.rect(22, 24, 43, 25, c("brick", 1))
    cv.hline(27, 38, 25, c("steel", 2))

    # 3/4 Top backrest roll & pleated maroon-brown leather backrest (x=21..44, y=9..18)
    cv.box(21, 9, 44, 18, c("cha", 0), c("cha", 3))
    cv.hline(22, 43, 10, c("cha", 5))  # top bolster highlight
    cv.hline(22, 43, 11, c("cha", 4))
    # Vertical car-seat tuck pleats
    for vx in range(25, 42, 4):
        cv.vline(vx, 11, 17, c("cha", 1))
        cv.vline(vx + 1, 11, 17, c("cha", 4))

    # Patched cream/straw canvas & silver duct-tape repairs + foam peek
    cv.box(27, 11, 32, 15, c("straw", 1), c("cream", 3))
    cv.hline(28, 31, 12, c("cream", 5))
    # Silver duct-tape X-strips on right backrest tear
    cv.line(37, 12, 41, 16, c("steel", 5))
    cv.line(41, 12, 37, 16, c("steel", 4))
    cv.dot(39, 14, c("yellow", 3))  # exposed yellow foam peek

    # Side bolstered armrests (left x=20..22 warmed by stove firelight!, right x=43..45)
    cv.box(20, 15, 23, 24, c("cha", 0), c("orange", 3))  # warm firelight rim on left armrest!
    cv.vline(20, 16, 23, c("orange", 4))
    cv.vline(21, 16, 23, c("cha", 4))
    cv.box(42, 15, 45, 24, c("cha", 0), c("cha", 2))
    cv.hline(43, 44, 16, c("cha", 4))

    # Deep 3/4 horizontal seat cushion plane (x=22..43, y=18..24)
    cv.box(22, 18, 43, 24, c("cha", 0), c("cha", 4))
    cv.hline(23, 42, 19, c("cha", 5))
    for vx in range(25, 42, 4):
        cv.vline(vx, 19, 22, c("cha", 2))
    # Warm stove firelight reflection along left half of seat front lip
    cv.hline(22, 30, 22, c("orange", 3))
    cv.hline(23, 42, 23, c("cha", 2))

    return cv.save("wl-ogv2-drum-stove-camp.png")


# ---------------------------------------------------------------------------
# 6. wl-ogv2-solar-wind-rig.png (32x64, 2x4)
# Salvaged vertical Savonius drum wind-turbine & battery bank
# ---------------------------------------------------------------------------
def build_solar_wind_rig() -> Path:
    cv = Canvas(32, 64)

    # Ground shadow & heavy timber/steel battery pallet (x=2..29, y=54..62)
    cv.rect(2, 60, 29, 62, c("asphalt", 0))
    cv.box(3, 55, 28, 61, c("wood", 0), c("wood", 3))
    cv.hline(4, 27, 56, c("cedar", 4))
    cv.hline(4, 27, 59, c("wood", 1))
    # Fork/skid blocks under pallet
    for sx in (5, 15, 24):
        cv.rect(sx, 59, sx + 2, 61, c("steel", 1))

    # --- Central Steel Lattice Mast & Alternator Hub (x=10..21, y=27..56) ---
    # Alternator / dynamo drum directly under rotor (x=11..20, y=28..35)
    cv.box(11, 28, 20, 35, c("steel", 0), c("ibushi", 2))
    cv.hline(12, 19, 29, c("steel", 4))
    cv.vline(12, 29, 34, c("steel", 4))
    # Visible copper stator coil vents inside alternator
    cv.hline(13, 18, 31, c("orange", 3))
    cv.hline(13, 18, 32, c("brick", 3))

    # Steel lattice tripod mast legs (y=35..55)
    cv.line(13, 35, 10, 55, c("steel", 1))
    cv.line(14, 35, 11, 55, c("steel", 3))
    cv.line(18, 35, 21, 55, c("steel", 1))
    cv.line(17, 35, 20, 55, c("steel", 2))
    # Cross-bracing struts
    cv.line(12, 39, 19, 43, c("steel", 2))
    cv.line(19, 39, 12, 43, c("steel", 3))
    cv.hline(11, 20, 46, c("steel", 3))

    # Tilted salvaged mini solar trickle-panel mounted left of mast (x=2..13, y=36..45)
    cv.box(2, 36, 13, 44, c("steel", 0), c("navy", 2))
    cv.hline(3, 12, 37, c("steel", 5))  # bright aluminum top bezel
    # 3/4 solar cell grid lines & sky reflection
    cv.rect(3, 38, 12, 43, c("blue", 2))
    cv.vline(6, 38, 43, c("steel", 4))
    cv.vline(9, 38, 43, c("steel", 4))
    cv.hline(3, 12, 40, c("steel", 3))
    cv.line(4, 39, 5, 38, c("blue", 4))
    cv.line(10, 42, 11, 41, c("blue", 4))

    # --- Upper Half: Vertical Savonius Split-Barrel Rotor (x=5..26, y=2..28) ---
    # Central steel drive shaft
    cv.vline(15, 2, 28, c("steel", 4))
    cv.vline(16, 2, 28, c("steel", 1))

    # Left half-drum scoop (concave/convex weathered teal/blue barrel half, x=5..16, y=5..26)
    cv.box(5, 7, 15, 26, c("teal", 0), c("teal", 2))
    # 3/4 elliptical curved top opening showing hollow scoop interior!
    cv.ellipse(10.0, 7.0, 5.0, 2.2, c("teal", 0))
    cv.ellipse(10.2, 7.0, 4.0, 1.4, c("kuro", 1))     # shadowed hollow interior of scoop
    cv.hline(6, 13, 5, c("teal", 4))                  # lit back rim of scoop
    cv.vline(6, 8, 25, c("teal", 4))                  # sunlit left outer curve
    cv.vline(7, 8, 25, c("teal", 3))
    cv.vline(14, 9, 25, c("teal", 1))
    # Barrel ribs & rust patch on left scoop
    cv.hline(6, 14, 13, c("teal", 4))
    cv.hline(6, 14, 20, c("teal", 3))
    cv.rect(8, 15, 12, 18, c("brick", 2))
    cv.dot(9, 16, c("orange", 2))

    # Right half-drum scoop (offset forward/right in faded hazard yellow/orange, x=15..26, y=6..27)
    cv.box(16, 8, 26, 27, c("yellow", 0), c("yellow", 3))
    # 3/4 elliptical curved top rim showing S-rotor offset
    cv.ellipse(21.0, 8.0, 5.0, 2.2, c("yellow", 0))
    cv.ellipse(20.8, 8.2, 3.8, 1.3, c("orange", 1))   # warm curved inner face
    cv.hline(17, 25, 10, c("yellow", 5))              # bright front-top rim
    cv.vline(17, 10, 26, c("yellow", 4))
    cv.vline(24, 10, 26, c("orange", 2))
    cv.vline(25, 10, 26, c("brick", 2))
    # Barrel ribs & chipped hazard stripe on right scoop
    cv.hline(17, 25, 15, c("yellow", 5))
    cv.hline(17, 25, 21, c("yellow", 4))
    cv.rect(19, 16, 23, 19, c("brick", 3))
    cv.dot(21, 17, c("steel", 3))

    # Top rotor spider brace & spinning 3-cup anemometer (x=11..20, y=1..6)
    cv.hline(10, 21, 6, c("steel", 4))
    cv.rect(14, 2, 17, 4, c("steel", 3))
    cv.dot(15, 1, c("steel", 5))
    cv.hline(11, 20, 2, c("steel", 2))
    cv.dot(11, 2, c("red", 3))  # left anemometer cup
    cv.dot(20, 2, c("red", 4))  # right anemometer cup

    # --- Base: Wired Car Battery Bank & Charge Controller Box (x=4..28, y=43..58) ---
    # Charge controller cabinet on right (x=19..28, y=43..56)
    cv.box(19, 43, 28, 56, c("steel", 0), c("concrete", 2))
    cv.hline(20, 27, 44, c("concrete", 5))  # 3/4 top lid of box
    cv.hline(20, 27, 45, c("concrete", 3))
    # Analog voltmeter face + glowing green/yellow charge LED bar
    cv.box(21, 46, 26, 50, c("kuro", 1), c("cream", 5))
    cv.line(23, 49, 25, 47, c("red", 3))
    cv.dot(21, 52, c("green", 5))
    cv.dot(22, 52, c("green", 4))
    cv.dot(23, 52, c("yellow", 4))
    cv.dot(25, 52, c("orange", 3))
    cv.rect(21, 54, 26, 55, c("steel", 1))

    # Two salvaged lead-acid car batteries in 3/4 top-down view (x=4..18, y=48..57)
    # Battery 1 (left: x=4..10, y=49..57)
    cv.box(4, 49, 10, 57, c("kuro", 0), c("kuro", 2))
    cv.rect(5, 50, 9, 52, c("asphalt", 3))  # 3/4 battery top plane
    cv.dot(5, 50, c("red", 4))              # + terminal
    cv.dot(9, 50, c("blue", 4))             # - terminal
    cv.hline(5, 9, 54, c("yellow", 3))      # hazard stripe band

    # Battery 2 (center: x=11..18, y=49..57)
    cv.box(11, 49, 18, 57, c("kuro", 0), c("kuro", 2))
    cv.rect(12, 50, 17, 52, c("teal", 1))   # teal-topped marine battery
    cv.hline(12, 17, 50, c("teal", 3))
    cv.dot(12, 51, c("red", 4))             # + terminal
    cv.dot(16, 51, c("blue", 4))            # - terminal
    cv.hline(12, 17, 54, c("white", 4))

    # Heavy red & copper/black jumper cables linking alternator -> controller -> batteries
    cv.line(16, 35, 22, 43, c("kuro", 1))
    cv.line(9, 44, 19, 47, c("orange", 3))  # solar feed into controller
    cv.line(5, 50, 12, 51, c("red", 3))     # parallel red jumper
    cv.line(12, 51, 19, 51, c("red", 3))    # red lead into charge box
    cv.line(9, 50, 16, 51, c("blue", 3))    # negative bus

    return cv.save("wl-ogv2-solar-wind-rig.png")


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_weapon_armor_bench,
        build_rad_decon_arch,
        build_mutant_specimen_vat,
        build_scrap_barter_stall,
        build_drum_stove_camp,
        build_solar_wind_rig,
    ]

    all_ok = True
    for fn in builders:
        out_path = fn()
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        # Extra programmatic check for walk-through tile (1,2) on rad-decon-arch
        extra = ""
        if out_path.name == "wl-ogv2-rad-decon-arch.png":
            im = Image.open(out_path).convert("RGBA")
            px = im.load()
            non_trans = sum(
                1 for y in range(32, 48) for x in range(16, 32) if px[x, y][3] != 0
            )
            extra = f" walkthrough_tile_1_2_alpha_nonzero={non_trans}"
            if non_trans != 0:
                all_ok = False
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} {out_path.name:32s} {rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}{extra}"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
