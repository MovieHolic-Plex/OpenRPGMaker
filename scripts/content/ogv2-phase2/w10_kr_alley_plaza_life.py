#!/usr/bin/env python3
"""OGv2 Phase-2 P2-10: Korean Alley, Sidewalk, Campus & Riverside Street Props (Pure 1-Pass).

Generates 6 1x pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-prop-kr-kickboard-row.png       (32x32) - Row of 4 Parked Shared Electric Kickboards
  2. mc-prop-kr-pocha-table-set.png     (32x32) - Sangga Alley Outdoor Stainless Table & 4 Stools
  3. mc-prop-kr-ac-stack-wall.png       (16x32) - Double-Stacked Outdoor AC Condenser Rack
  4. mc-prop-kr-lpg-twin-cage.png       (16x32) - Twin 20kg Restaurant LPG Cylinders & Regulator
  5. mc-prop-kr-campus-banner-stand.png (32x32) - University Club Poster Wall & Festival Easel
  6. mc-prop-kr-river-pergola-bench.png (48x32) - Cheonbyeon Wooden Shade Pergola & Park Bench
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
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.dot(x, y, col)


# ==============================================================================
# 1. mc-prop-kr-kickboard-row.png (32x32, 2x2 tiles)
#    Row of 4 Parked Korean Shared Electric Kickboards (공유 전동킥보드 거치열)
# ==============================================================================
def gen_kickboard_row() -> Canvas:
    cv = Canvas(32, 32)

    # --- 3/4 Rubber Shared-Mobility Parking Mat & Contact Shadow (x=1..30, y=19..30) ---
    cv.hline(2, 30, 30, c("pavement", 0))
    cv.hline(3, 29, 29, c("kuro", 0))

    # Mat 3/4 top surface (slanted slightly: rear x=3..30 at y=19 -> front x=1..29 at y=28)
    for y in range(19, 29):
        shift = (28 - y) // 5  # subtle 3/4 perspective skew
        x_left = 1 + shift
        x_right = 29 + (1 if y <= 23 else 0)
        for x in range(x_left, x_right + 1):
            if y == 19:
                col = c("asphalt", 3)
            elif y == 28 or x == x_right:
                col = c("kuro", 0)
            elif x == x_left:
                col = c("asphalt", 3)
            else:
                # Subtle textured rubber anti-slip pad
                col = c("asphalt", 1 if (x + y) % 3 == 0 else 2)
            cv.dot(x, y, col)

    # Crisp yellow painted parking-zone boundary lines & 4 angled bay dividers
    cv.hline(3, 29, 20, c("yellow", 4))
    cv.hline(2, 28, 27, c("yellow", 3))
    cv.vline(2, 21, 27, c("yellow", 4))
    cv.vline(29, 20, 26, c("yellow", 2))
    for div_x in (9, 16, 23):
        for dy in range(21, 27):
            ox = 1 if dy <= 23 else 0
            cv.dot(div_x + ox, dy, c("asphalt", 4) if dy % 2 == 0 else c("yellow", 2))

    # --- 4 Parked E-Scooters: 2 Mint-Teal + 2 Bright-Yellow ---
    # Each kickboard angled in 3/4 (front-left wheel & stem, deck receding back-right)
    bases = [
        (2, "teal"),
        (9, "teal"),
        (16, "yellow"),
        (23, "yellow"),
    ]

    for idx, (bx, fleet) in enumerate(bases):
        if fleet == "teal":
            c_edge = c("teal", 0)
            c_dark = c("teal", 2)
            c_mid = c("teal", 3)
            c_brt = c("teal", 4)
            c_hi = c("teal", 5)
            c_spec = c("coolwhite", 5)
        else:
            c_edge = c("yellow", 0)
            c_dark = c("orange", 2)
            c_mid = c("yellow", 3)
            c_brt = c("yellow", 4)
            c_hi = c("yellow", 5)
            c_spec = c("cream", 6)

        # 1) Rear Wheel & Fender (back-right, bx+4..bx+6, y=18..22)
        cv.rect(bx + 5, 19, bx + 6, 22, c("kuro", 0))
        cv.dot(bx + 5, 20, c("kuro", 2))
        cv.dot(bx + 5, 21, c("steel", 4))  # rear hub
        cv.hline(bx + 4, bx + 6, 18, c_brt)
        cv.dot(bx + 4, 18, c_hi)
        cv.dot(bx + 6, 19, c("red", 4))    # glowing red rear brake taillight

        # 2) 3/4 Standing Deck / Footboard (receding from front-left to back-right)
        # Deck underside shadow on rubber mat
        cv.hline(bx + 2, bx + 5, 25, c("kuro", 0))
        cv.hline(bx + 3, bx + 6, 23, c("kuro", 0))

        # Stepped 3/4 footboard slices: unmistakable flat grip-tape top + colored chassis rail
        # Rear deck join (y=20..21)
        cv.hline(bx + 4, bx + 5, 20, c("kuro", 2))
        cv.hline(bx + 3, bx + 5, 21, c("asphalt", 3))
        cv.dot(bx + 5, 21, c_dark)
        # Mid deck (y=22..23)
        cv.hline(bx + 2, bx + 5, 22, c("kuro", 2))
        cv.dot(bx + 3, 22, c_hi)           # colored anti-slip stripe on top plane
        cv.dot(bx + 5, 22, c_mid)
        cv.hline(bx + 2, bx + 4, 23, c("asphalt", 3))
        cv.dot(bx + 2, 23, c_hi)
        cv.dot(bx + 4, 23, c_mid)
        # Front deck nose & colored side rail (y=24..25)
        cv.hline(bx + 1, bx + 3, 24, c("kuro", 1))
        cv.dot(bx + 2, 24, c("asphalt", 4))
        cv.dot(bx + 1, 25, c_hi)
        cv.dot(bx + 2, 25, c_brt)
        cv.dot(bx + 3, 25, c_dark)
        # Folded kickstand touching mat
        cv.dot(bx + 3, 26, c("steel", 3))
        cv.dot(bx + 3, 27, c("kuro", 0))

        # 3) Front Wheel & Fork (front-left, bx..bx+2, y=23..27)
        cv.rect(bx, 24, bx + 2, 27, c("kuro", 0))
        cv.rect(bx, 25, bx + 1, 26, c("kuro", 1))
        cv.dot(bx + 1, 25, c("steel", 5))  # alloy wheel hub
        # Front fender & fork shroud
        cv.hline(bx, bx + 2, 23, c_hi)
        cv.dot(bx + 2, 23, c_mid)
        cv.dot(bx + 1, 24, c_brt)

        # 4) Raked Steering Stem & Swappable Battery Column (y=7..22)
        # Neck gusset
        cv.dot(bx + 1, 22, c_mid)
        cv.dot(bx + 2, 22, c_edge)
        cv.dot(bx + 1, 21, c_brt)
        cv.dot(bx + 2, 21, c("kuro", 1))

        # Thick cylindrical battery pack on stem (bx+1..bx+2, y=12..20)
        cv.hline(bx + 1, bx + 2, 12, c("kuro", 1))
        for sy in range(13, 20):
            cv.dot(bx + 1, sy, c_hi if sy <= 15 else c_brt)
            cv.dot(bx + 2, sy, c_mid if sy <= 16 else c_dark)
        cv.dot(bx + 1, 13, c("green", 5))  # green battery status LED
        cv.hline(bx + 1, bx + 2, 20, c("kuro", 1))

        # Upper stem mast (y=7..11) + curved brake cable + LED headlight
        for sy in range(7, 12):
            cv.dot(bx + 1, sy, c_hi if sy <= 8 else c_brt)
            cv.dot(bx + 2, sy, c("kuro", 2))
        cv.dot(bx + 1, 7, c_spec)
        # Front LED headlamp
        cv.dot(bx, 8, c("white", 6))
        cv.dot(bx, 9, c("glass", 5))
        # Subtle curved brake cable
        cv.dot(bx, 11, c("kuro", 1))
        cv.dot(bx, 12, c("kuro", 1))

        # Compact front hook / mini basket detail on alternate units for natural variety
        if idx in (0, 2):
            cv.rect(bx, 10, bx, 11, c("kuro", 2))

        # 5) 3/4 Angled Handlebars, Rubber Grips & IoT QR Dashboard (y=4..7)
        # Left rubber grip (foreground, slightly lower)
        cv.hline(bx - 1, bx, 7, c("kuro", 0))
        cv.hline(bx - 1, bx, 6, c("kuro", 2))
        cv.dot(bx - 1, 6, c("kuro", 3))
        # Center IoT smart-lock & QR pad
        cv.rect(bx + 1, 5, bx + 2, 6, c("kuro", 0))
        cv.dot(bx + 1, 5, c("white", 6))   # micro QR code tile
        cv.dot(bx + 2, 5, c("glass", 5))   # speedometer OLED dot
        # Right rubber grip (background, slightly higher in 3/4)
        cv.hline(bx + 3, bx + 4, 5, c("kuro", 1))
        cv.dot(bx + 3, 4, c("kuro", 2))
        cv.dot(bx + 3, 6, c("steel", 5))   # silver brake lever glint

    return cv


# ==============================================================================
# 2. mc-prop-kr-pocha-table-set.png (32x32, 2x2 tiles)
#    Korean Sangga Alley Outdoor Stainless Table & 4 Plastic Stools (야장 테이블 세트)
# ==============================================================================
def draw_plastic_stool(cv: Canvas, sx: int, sy: int, ramp: str) -> None:
    """Draw an 8x10 3/4 stackable Korean molded plastic stool (간이의자)."""
    # Ground contact shadow
    cv.hline(sx + 1, sx + 7, sy + 9, c("pavement", 0))

    # Rear inner legs peeking through in 3/4 (gives authentic 4-leg depth)
    cv.vline(sx + 2, sy + 5, sy + 7, c(ramp, 1))
    cv.vline(sx + 5, sy + 5, sy + 7, c(ramp, 0))

    # Molded under-seat apron arch (characteristic cutout arch between legs)
    cv.hline(sx + 1, sx + 6, sy + 4, c(ramp, 2))
    cv.dot(sx + 1, sy + 5, c(ramp, 3))
    cv.dot(sx + 6, sy + 5, c(ramp, 1))

    # Front-left splayed plastic leg
    cv.vline(sx, sy + 4, sy + 8, c(ramp, 0))
    cv.vline(sx + 1, sy + 4, sy + 8, c(ramp, 3))
    cv.dot(sx + 1, sy + 8, c(ramp, 2))

    # Front-right splayed plastic leg
    cv.vline(sx + 6, sy + 4, sy + 8, c(ramp, 2))
    cv.vline(sx + 7, sy + 4, sy + 8, c(ramp, 0))

    # 3/4 Molded Square-Rounded Top Seat Plane (sy..sy+3)
    cv.hline(sx + 1, sx + 6, sy, c(ramp, 5))
    cv.dot(sx + 6, sy, c(ramp, 3))
    for y in range(sy + 1, sy + 4):
        for x in range(sx, sx + 8):
            if x == sx:
                col = c(ramp, 2 if y == sy + 1 else 1)
            elif x == sx + 7:
                col = c(ramp, 0)
            elif y == sy + 3:
                col = c(ramp, 3 if x <= sx + 4 else 2)
            else:
                col = c(ramp, 4 if x <= sx + 3 else 3)
            cv.dot(x, y, col)

    # Glossy plastic corner highlight + center oval finger-hole slot
    cv.dot(sx + 1, sy + 1, c("white", 6) if ramp == "red" else c("blue", 5))
    cv.dot(sx + 2, sy + 1, c(ramp, 5))
    cv.hline(sx + 3, sx + 4, sy + 2, c("kuro", 0))


def gen_pocha_table_set() -> Canvas:
    cv = Canvas(32, 32)

    # --- 1) Two Back Stackable Plastic Stools (Red top-left, Blue top-right) ---
    draw_plastic_stool(cv, sx=2, sy=3, ramp="red")
    draw_plastic_stool(cv, sx=22, sy=3, ramp="blue")

    # --- 2) Center Folding Tubular Steel Legs & Ground Shadow ---
    cv.ellipse_fill(15.8, 26.2, 6.8, 2.0, c("pavement", 0))
    # Rear steel legs & cross-stretcher
    cv.vline(13, 20, 24, c("steel", 1))
    cv.vline(18, 20, 24, c("steel", 1))
    cv.hline(11, 20, 23, c("steel", 2))
    # Front left & right chrome/galvanized folding legs
    cv.vline(10, 20, 26, c("steel", 4))
    cv.vline(11, 20, 26, c("steel", 1))
    cv.dot(10, 26, c("kuro", 0))  # black rubber foot cap
    cv.vline(20, 20, 26, c("steel", 3))
    cv.vline(21, 20, 26, c("steel", 0))
    cv.dot(21, 26, c("kuro", 0))

    # --- 3) Shiny Round Brushed-Stainless Tabletop (3/4 Ellipse cx=15.5, cy=14.2) ---
    tcx, tcy = 15.5, 14.2
    trx, try_ = 9.6, 6.3

    # Rolled stainless steel rim skirt (2px thickness)
    for shift_y, is_bottom in ((1.7, True), (0.9, False)):
        for y in range(int(tcy - try_ - 1), int(tcy + try_ + 3)):
            for x in range(int(tcx - trx - 1), int(tcx + trx + 2)):
                dx = (x - tcx) / trx
                dy = (y - (tcy + shift_y)) / try_
                if dx * dx + dy * dy <= 1.0:
                    if is_bottom:
                        cv.dot(x, y, c("steel", 0))
                    else:
                        col = c("steel", 5 if dx < -0.35 else (3 if dx < 0.25 else 1))
                        cv.dot(x, y, col)

    # Brushed silver top surface with radial metallic specular sheen
    for y in range(int(tcy - try_ - 1), int(tcy + try_ + 2)):
        for x in range(int(tcx - trx - 1), int(tcx + trx + 2)):
            dx = (x - tcx) / trx
            dy = (y - tcy) / try_
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                diag = 0.68 * dx + 0.72 * dy
                cross = -0.70 * dx + 0.70 * dy
                if d2 > 0.82:
                    # Rolled bright stainless lip
                    if diag < -0.25:
                        col = c("white", 6)
                    elif diag < 0.35:
                        col = c("steel", 5)
                    else:
                        col = c("steel", 2)
                else:
                    # Anisotropic brushed stainless sheen bands
                    if -0.38 <= diag <= -0.14 or (0.12 <= diag <= 0.24 and abs(cross) < 0.55):
                        col = c("white", 6) if diag < 0 else c("coolwhite", 5)
                    elif diag < -0.38:
                        col = c("steel", 6)
                    elif diag < 0.12:
                        col = c("steel", 5)
                    elif diag < 0.45:
                        col = c("coolwhite", 3)
                    else:
                        col = c("steel", 4)
                cv.dot(x, y, col)

    # --- 4) Green Soju Bottles, Shot Glasses, Anju Dish & Chopsticks ---
    # Contact shadows on stainless tabletop
    cv.hline(10, 15, 13, c("steel", 2))
    cv.hline(15, 22, 18, c("steel", 2))

    # Green Soju Bottle #1 (left, red cap — classic Korean pocha icon)
    cv.rect(10, 9, 12, 13, c("green", 3))
    cv.vline(10, 9, 13, c("green", 4))
    cv.vline(12, 9, 13, c("green", 1))
    cv.dot(10, 9, c("green", 5))
    cv.rect(10, 11, 11, 12, c("white", 6))  # white label band
    cv.dot(11, 11, c("green", 3))
    cv.vline(11, 7, 8, c("green", 3))       # bottle neck
    cv.dot(11, 6, c("red", 4))              # red twist cap

    # Green Soju Bottle #2 (beside #1, white cap)
    cv.rect(13, 10, 15, 14, c("green", 3))
    cv.vline(13, 10, 14, c("green", 4))
    cv.vline(15, 10, 14, c("green", 0))
    cv.rect(13, 12, 14, 12, c("white", 5))  # label band
    cv.vline(14, 8, 9, c("green", 2))
    cv.dot(14, 7, c("white", 6))            # white twist cap

    # Two tiny clear glass soju cups
    cv.rect(8, 13, 9, 14, c("glass", 5))
    cv.dot(8, 13, c("white", 6))
    cv.rect(21, 11, 22, 12, c("glass", 5))
    cv.dot(21, 11, c("white", 6))

    # Savory Korean Anju Plate (spicy red stir-fry + golden rolled egg + scallion)
    cv.rect(16, 14, 21, 17, c("white", 5))
    cv.hline(15, 22, 15, c("white", 6))
    cv.hline(15, 22, 16, c("coolwhite", 3))
    cv.rect(16, 14, 19, 16, c("red", 4))
    cv.dot(17, 14, c("orange", 4))
    cv.dot(18, 15, c("red", 2))
    cv.rect(20, 15, 21, 16, c("yellow", 5))  # yellow garnish / egg roll
    cv.dot(18, 14, c("foliage", 5))          # green scallion

    # Glinting stainless chopsticks on left side of tabletop
    cv.hline(10, 13, 16, c("white", 6))
    cv.hline(11, 14, 17, c("steel", 4))

    # --- 5) Two Front Stackable Plastic Stools (Blue bottom-left, Red bottom-right) ---
    draw_plastic_stool(cv, sx=1, sy=20, ramp="blue")
    draw_plastic_stool(cv, sx=23, sy=20, ramp="red")

    return cv


# ==============================================================================
# 3. mc-prop-kr-ac-stack-wall.png (16x32, 1x2 tiles)
#    Double-Stacked Korean Outdoor AC Condenser Units (골목 2단 실외기 앵글)
# ==============================================================================
def draw_ac_unit(cv: Canvas, y_top: int, is_upper: bool) -> None:
    """Draw one 3/4 off-white Korean HVAC condenser unit inside the angle-iron rack."""
    # 3/4 Top sheet-metal lid plane
    if is_upper:
        # Full 4px-tall 3/4 top lid visible on upper unit (y=1..4)
        cv.hline(4, 13, y_top, c("steel", 1))
        cv.hline(3, 13, y_top + 1, c("cream", 6))
        cv.hline(3, 8, y_top + 1, c("white", 6))
        cv.hline(2, 12, y_top + 2, c("cream", 5))
        cv.dot(11, y_top + 2, c("kinari", 3))
        cv.hline(2, 11, y_top + 3, c("white", 6))
        y_face = y_top + 4  # y=5..13 (9px front face)
    else:
        # 2px recessed 3/4 top rim visible beneath middle rack shelf (ambient occlusion)
        cv.hline(2, 13, y_top, c("coolwhite", 1))
        cv.hline(2, 11, y_top + 1, c("white", 5))
        y_face = y_top + 2  # y=18..26 (9px front face)

    # Front cabinet face (x=2..10, 9px tall)
    cv.rect(2, y_face, 10, y_face + 8, c("white", 5))
    cv.hline(2, 10, y_face + 7, c("coolwhite", 3))
    cv.hline(2, 10, y_face + 8, c("coolwhite", 1))
    cv.vline(9, y_face, y_face + 7, c("coolwhite", 2))  # compressor service panel seam
    cv.vline(10, y_face, y_face + 7, c("cream", 5))

    # Tiny non-text geometric brand color dots on right compartment + louvers
    cv.dot(9, y_face + 1, c("red", 4) if is_upper else c("blue", 4))
    cv.dot(10, y_face + 1, c("blue", 3) if is_upper else c("teal", 4))
    for ly in (y_face + 4, y_face + 6):
        cv.hline(9, 10, ly, c("coolwhite", 2))

    # Circular dark fan grille (x=3..8, y_face+1..y_face+6 -> 6x6 round shroud)
    gx0, gy0 = 3, y_face + 1
    for dy in range(6):
        for dx in range(6):
            is_corner = dx in (0, 5) and dy in (0, 5)
            if is_corner:
                cv.dot(gx0 + dx, gy0 + dy, c("coolwhite", 2))
            elif dx in (0, 5) or dy in (0, 5):
                # Outer circular bezel + wire guard rim
                cv.dot(
                    gx0 + dx,
                    gy0 + dy,
                    c("steel", 2) if (dx + dy) % 2 == 0 else c("kuro", 1),
                )
            else:
                # Deep dark fan cavity + 3 curved impeller blades
                cv.dot(gx0 + dx, gy0 + dy, c("kuro", 0))

    # Fan blades & central motor cap inside circular grille
    cv.dot(gx0 + 2, gy0 + 1, c("kuro", 3))
    cv.dot(gx0 + 1, gy0 + 3, c("kuro", 3))
    cv.dot(gx0 + 4, gy0 + 2, c("steel", 2))
    cv.dot(gx0 + 3, gy0 + 4, c("kuro", 3))
    # Center hub + wire guard cross-glint
    cv.rect(gx0 + 2, gy0 + 2, gx0 + 3, gy0 + 3, c("steel", 3))
    cv.dot(gx0 + 2, gy0 + 2, c("white", 5))

    # 3/4 Shaded Right Side Panel (x=11..13) with heat-exchanger fin vents & brass valves
    y_side_top = y_top + 1 if is_upper else y_top
    y_side_bot = y_face + 7
    cv.rect(11, y_side_top, 13, y_side_bot, c("coolwhite", 2))
    cv.vline(13, y_side_top, y_side_bot, c("steel", 1))
    for vy in range(y_side_top + 1, y_side_bot - 1):
        cv.dot(12, vy, c("kuro", 2) if vy % 2 == 0 else c("steel", 2))
    # Brass refrigerant service valves protruding on lower-right side
    cv.dot(13, y_side_bot - 2, c("yellow", 4))
    cv.dot(13, y_side_bot - 1, c("orange", 3))


def gen_ac_stack_wall() -> Canvas:
    cv = Canvas(16, 32)

    # --- Ground Contact Shadow & Anti-Vibration Rubber Foot Pads (y=29..31) ---
    cv.hline(1, 15, 30, c("pavement", 0))
    cv.hline(2, 14, 31, c("asphalt", 0))
    cv.rect(1, 29, 2, 30, c("kuro", 0))
    cv.rect(10, 29, 11, 30, c("kuro", 0))
    cv.dot(13, 28, c("kuro", 0))

    # --- Rear-right Galvanized Angle-Iron Post (x=13, y=2..27) ---
    for y in range(2, 28):
        cv.dot(13, y, c("steel", 1) if y % 3 == 0 else c("steel", 3))

    # --- Upper & Lower Off-White AC Condenser Units ---
    draw_ac_unit(cv, y_top=1, is_upper=True)    # occupies y=1..13
    draw_ac_unit(cv, y_top=16, is_upper=False)  # occupies y=16..26

    # --- Galvanized Slotted Angle-Iron Rack Frame (Front Posts, Shelves & Gussets) ---
    # Middle horizontal shelf bar (y=14..15)
    for x in range(1, 12):
        cv.dot(x, 14, c("steel", 2) if x % 3 == 0 else c("steel", 5))
    cv.hline(1, 11, 15, c("steel", 1))
    cv.dot(12, 13, c("steel", 4))
    cv.dot(12, 14, c("steel", 2))

    # Bottom horizontal shelf bar (y=27..28)
    for x in range(1, 12):
        cv.dot(x, 27, c("steel", 2) if x % 3 == 0 else c("steel", 4))
    cv.hline(1, 11, 28, c("steel", 1))
    cv.dot(12, 26, c("steel", 3))
    cv.dot(12, 27, c("steel", 1))

    # Front-left slotted angle-iron upright (x=1, y=3..29)
    for y in range(3, 29):
        cv.dot(1, y, c("steel", 2) if y % 3 == 1 else c("steel", 5))
    cv.dot(2, 4, c("steel", 4))    # corner triangular gusset plate
    cv.dot(2, 15, c("steel", 4))
    cv.dot(2, 26, c("steel", 4))

    # Front-right slotted angle-iron upright (x=11, y=3..29)
    for y in range(3, 29):
        cv.dot(11, y, c("steel", 1) if y % 3 == 1 else c("steel", 4))
    cv.dot(10, 15, c("steel", 4))  # corner gusset plate
    cv.dot(10, 26, c("steel", 3))

    # --- Insulated Copper Refrigerant Pipes & Grey Drain Hose (x=13..15, y=8..30) ---
    # Bare glinting copper pipe bends from upper & lower brass valves
    cv.dot(13, 10, c("orange", 4))
    cv.dot(14, 9, c("orange", 4))
    cv.dot(14, 10, c("brick", 5))
    cv.dot(13, 24, c("orange", 4))
    cv.dot(14, 23, c("brick", 5))

    # Cream vinyl-tape wrapped insulated pipe bundle running down right edge
    for y in range(10, 30):
        is_wrap = y % 3 == 0
        cv.dot(14, y, c("kinari", 2) if is_wrap else c("cream", 5))
        cv.dot(15, y, c("concrete", 1) if is_wrap else c("cream", 3))
    # Corrugated grey condensate drain hose tip at bottom
    cv.dot(14, 30, c("steel", 3))
    cv.dot(15, 30, c("kuro", 1))

    return cv


# ==============================================================================
# 4. mc-prop-kr-lpg-twin-cage.png (16x32, 1x2 tiles)
#    Twin 20kg Grey Korean Restaurant LPG Propane Cylinders (식당 프로판 가스통 2연속)
# ==============================================================================
def draw_lpg_cylinder(cv: Canvas, tx: int) -> None:
    """Draw one 7px-wide (tx..tx+6) 20kg grey steel LPG cylinder in 3/4 view."""
    # 1) Protective U-shaped steel collar guard (y=10..13)
    cv.hline(tx + 2, tx + 4, 10, c("steel", 5))
    cv.dot(tx + 5, 10, c("steel", 2))
    cv.vline(tx + 1, 11, 13, c("steel", 4))
    cv.vline(tx + 5, 11, 13, c("steel", 1))
    cv.hline(tx + 2, tx + 4, 11, c("steel", 1))  # rear collar shadow
    # Brass shutoff valve & red/gold valve handwheel inside collar cutout
    cv.dot(tx + 2, 11, c("red", 4))
    cv.dot(tx + 3, 11, c("yellow", 5))
    cv.dot(tx + 3, 12, c("yellow", 4))
    cv.dot(tx + 4, 12, c("orange", 3))

    # 2) 3/4 Rounded Top Shoulder Dome (y=13..15)
    shoulder_rows = [
        (13, [None, c("steel", 4), c("white", 5), c("steel", 5), c("steel", 3), c("steel", 1), None]),
        (14, [c("steel", 2), c("white", 5), c("steel", 6), c("steel", 4), c("ibushi", 4), c("steel", 2), c("kuro", 0)]),
        (15, [c("steel", 1), c("steel", 5), c("steel", 5), c("ibushi", 4), c("steel", 3), c("steel", 1), c("kuro", 0)]),
    ]
    for y, cols in shoulder_rows:
        for dx, col in enumerate(cols):
            if col is not None:
                cv.dot(tx + dx, y, col)

    # 3) Cylindrical Grey Steel Body (y=16..25)
    body_shade = [
        c("steel", 1),
        c("steel", 5),
        c("steel", 4),
        c("ibushi", 4),
        c("steel", 2),
        c("steel", 1),
        c("kuro", 0),
    ]
    weld_shade = [
        c("kuro", 1),
        c("steel", 6),
        c("steel", 5),
        c("steel", 3),
        c("steel", 1),
        c("kuro", 1),
        c("kuro", 0),
    ]
    for y in range(16, 26):
        row_cols = weld_shade if y == 21 else body_shade
        for dx, col in enumerate(row_cols):
            cv.dot(tx + dx, y, col)

    # Non-text orange/red diamond hazard emblem on tank front (zero English letters)
    cv.dot(tx + 3, 17, c("orange", 4))
    cv.dot(tx + 2, 18, c("orange", 4))
    cv.dot(tx + 3, 18, c("yellow", 5))
    cv.dot(tx + 4, 18, c("red", 3))
    cv.dot(tx + 3, 19, c("red", 4))

    # 4) Rounded Bottom & Steel Foot Skirt Ring (y=26..28)
    cv.hline(tx + 1, tx + 5, 26, c("steel", 2))
    cv.dot(tx + 2, 26, c("steel", 4))
    cv.dot(tx + 5, 26, c("kuro", 0))
    for y in (27, 28):
        cv.dot(tx + 1, y, c("steel", 2))
        cv.dot(tx + 2, y, c("steel", 4))
        cv.dot(tx + 3, y, c("kuro", 0) if y == 28 else c("steel", 2))  # drain/vent cutout
        cv.dot(tx + 4, y, c("steel", 1))
        cv.dot(tx + 5, y, c("kuro", 0))


def gen_lpg_twin_cage() -> Canvas:
    cv = Canvas(16, 32)

    # --- 1) Concrete Base Pad & Contact Shadow (x=1..15, y=28..31) ---
    cv.hline(2, 15, 31, c("pavement", 0))
    cv.hline(1, 14, 28, c("concrete", 4))
    cv.hline(1, 14, 29, c("concrete", 3))
    cv.hline(1, 8, 29, c("concrete", 4))
    cv.hline(1, 14, 30, c("concrete", 1))
    cv.dot(14, 29, c("concrete", 2))

    # --- 2) Wall-Mounted Gas Meter Box (x=4..11, y=1..6) ---
    # 3/4 Sloped steel rain hood
    cv.hline(5, 11, 1, c("white", 5))
    cv.hline(4, 11, 2, c("steel", 5))
    cv.dot(11, 2, c("steel", 2))
    # Meter enclosure front (x=4..10) & 3/4 right side (x=11)
    cv.rect(4, 3, 10, 5, c("cream", 5))
    cv.vline(4, 3, 5, c("white", 6))
    cv.vline(11, 3, 5, c("coolwhite", 2))
    cv.hline(4, 11, 6, c("steel", 1))
    # Glass counter window with white counter ticks & red dial dot
    cv.hline(5, 9, 4, c("kuro", 0))
    cv.dot(6, 4, c("white", 6))
    cv.dot(7, 4, c("white", 5))
    cv.dot(9, 4, c("red", 4))

    # --- 3) Orange Twin Changeover Pressure Regulator & Pigtail Hoses (y=6..10) ---
    cv.vline(7, 6, 7, c("steel", 4))
    cv.vline(8, 6, 7, c("steel", 2))
    # Vivid orange regulator housing (x=6..9, y=7..9)
    cv.rect(6, 7, 9, 9, c("orange", 4))
    cv.dot(6, 7, c("orange", 5))
    cv.dot(9, 8, c("orange", 2))
    cv.hline(6, 9, 9, c("red", 3))
    cv.dot(7, 8, c("white", 6))  # pressure gauge dial

    # Curved high-pressure orange pigtail hoses feeding left & right tank valves
    cv.dot(5, 8, c("orange", 4))
    cv.dot(4, 9, c("orange", 4))
    cv.dot(4, 10, c("orange", 3))
    cv.dot(10, 8, c("orange", 4))
    cv.dot(11, 9, c("orange", 3))
    cv.dot(11, 10, c("orange", 2))

    # --- 4) Twin 20kg Grey Steel LPG Cylinders (Left x=1..7, Right x=8..14) ---
    draw_lpg_cylinder(cv, tx=1)
    draw_lpg_cylinder(cv, tx=8)

    # --- 5) Galvanized Safety Chain & Anchor Brackets (x=0..15, y=19..22) ---
    cv.rect(0, 19, 0, 20, c("steel", 2))
    cv.rect(15, 19, 15, 20, c("kuro", 1))
    chain_y = [20, 20, 21, 21, 21, 20, 20, 20, 21, 21, 21, 20, 20, 20]
    for idx, cy in enumerate(chain_y):
        cx = 1 + idx
        cv.dot(cx, cy + 1, c("kuro", 0))  # contact shadow of chain on cylinder
        cv.dot(cx, cy, c("white", 5) if idx % 2 == 0 else c("steel", 3))

    return cv


# ==============================================================================
# 5. mc-prop-kr-campus-banner-stand.png (32x32, 2x2 tiles)
#    Korean University Plaza Club Poster Wall & Festival Easel (대학가 대자보·홍보판)
# ==============================================================================
def gen_campus_banner_stand() -> Canvas:
    cv = Canvas(32, 32)

    # --- Ground Contact Shadows (y=28..30) ---
    cv.rect(1, 29, 5, 30, c("pavement", 0))
    cv.rect(17, 28, 21, 29, c("pavement", 0))
    cv.hline(21, 30, 30, c("pavement", 0))
    cv.hline(27, 30, 28, c("pavement", 0))

    # ==========================================================================
    # LEFT-TO-CENTER (x=1..21, y=2..29): Timber Campus Daejabo Notice Board
    # ==========================================================================
    # 1) 3/4 Sloped Warm Cedar Shingle Rain Roof (x=1..21, y=2..6)
    cv.hline(3, 20, 2, c("cedar", 6))
    cv.hline(14, 20, 2, c("cedar", 5))
    for ry in (3, 4, 5):
        x_start = 2 if ry < 5 else 1
        cv.hline(x_start, 19, ry, c("cedar", 5 if ry == 3 else 4))
        # Staggered cedar shingle joints
        for sx in range(x_start + (ry % 2) * 2, 19, 4):
            cv.dot(sx, ry, c("wood", 3))
    # Right 3/4 roof gable end thickness
    cv.vline(20, 3, 6, c("wood", 2))
    cv.vline(21, 4, 6, c("wood", 0))
    # Front roof overhang fascia + eave shadow
    cv.hline(1, 19, 6, c("cedar", 3))
    cv.hline(3, 18, 7, c("wood", 1))

    # 2) Heavy Timber Posts, Cork Backing & Lower Ledge (x=2..20, y=7..29)
    # Left post (x=2..3) with dark steel ground boot
    cv.vline(2, 7, 26, c("cedar", 4))
    cv.vline(3, 7, 26, c("wood", 2))
    cv.rect(2, 27, 3, 29, c("kuro", 1))
    cv.dot(2, 27, c("steel", 3))

    # Right post in 3/4 (front x=18..19, right face x=20)
    cv.vline(18, 7, 25, c("cedar", 3))
    cv.vline(19, 7, 25, c("wood", 2))
    cv.vline(20, 7, 25, c("wood", 0))
    cv.rect(18, 26, 20, 28, c("kuro", 1))
    cv.dot(18, 26, c("steel", 3))

    # Corkboard backing surface (x=4..17, y=8..22)
    cv.rect(4, 8, 17, 22, c("cedar", 2))
    cv.vline(4, 8, 22, c("wood", 1))

    # Lower horizontal wooden ledge rail (y=23..24)
    cv.hline(2, 19, 23, c("cedar", 5))
    cv.hline(2, 19, 24, c("wood", 2))
    cv.dot(20, 23, c("wood", 1))
    cv.dot(20, 24, c("wood", 0))

    # 3) Overlapping Colorful Korean Club Posters & Handwritten Daejabo (ZERO Latin text)
    # Poster 1 (Top-left: large white handwritten 대자보 sheet, x=4..10, y=8..16)
    cv.rect(4, 8, 10, 16, c("white", 6))
    cv.vline(10, 8, 16, c("coolwhite", 3))
    cv.dot(7, 8, c("red", 4))  # red thumbtack
    # Korean syllabic block brush strokes (non-Latin pixel clusters)
    cv.rect(5, 9, 6, 10, c("red", 4))
    cv.rect(8, 9, 9, 10, c("red", 3))
    for py in (12, 14):
        cv.dot(5, py, c("kuro", 2))
        cv.dot(6, py, c("kuro", 1))
        cv.dot(8, py, c("kuro", 2))
        cv.dot(9, py, c("kuro", 1))
    cv.hline(5, 8, 15, c("kuro", 2))

    # Poster 2 (Top-right: bright yellow campus band/music poster, x=11..17, y=8..15)
    cv.rect(11, 8, 17, 15, c("yellow", 5))
    cv.hline(11, 17, 15, c("yellow", 3))
    cv.dot(14, 8, c("blue", 4))  # blue thumbtack
    # Circular vinyl/drum emblem + Korean block dots
    cv.rect(13, 10, 15, 12, c("navy", 2))
    cv.dot(14, 11, c("teal", 5))
    cv.dot(12, 9, c("navy", 2))
    cv.dot(15, 9, c("navy", 2))
    cv.dot(12, 14, c("orange", 4))
    cv.dot(15, 14, c("orange", 4))
    cv.dot(17, 15, c("white", 6))  # dog-eared corner

    # Poster 3 (Bottom-left: mint-teal academic/reading club flyer, x=5..9, y=16..22)
    cv.rect(5, 16, 9, 22, c("teal", 5))
    cv.hline(5, 9, 17, c("teal", 2))
    cv.dot(7, 16, c("yellow", 5))
    cv.dot(6, 19, c("white", 6))
    cv.dot(8, 19, c("white", 6))
    cv.hline(6, 8, 21, c("teal", 1))

    # Poster 4 (Bottom-center overlapping: coral-pink theater/dance poster, x=8..13, y=14..22)
    cv.vline(14, 15, 22, c("wood", 1))  # subtle overlap shadow
    cv.rect(8, 14, 13, 22, c("pink", 5))
    cv.hline(8, 13, 15, c("red", 3))
    # Golden star/stage spotlight motif
    cv.rect(10, 17, 11, 18, c("yellow", 5))
    cv.dot(9, 18, c("orange", 4))
    cv.dot(12, 18, c("orange", 4))
    cv.dot(9, 20, c("red", 3))
    cv.dot(11, 20, c("red", 3))
    cv.dot(10, 21, c("white", 6))

    # Poster 5 (Bottom-right: white & emerald flyer with tear-off contact tabs, x=14..17, y=15..22)
    cv.rect(14, 15, 17, 21, c("white", 5))
    cv.hline(14, 17, 16, c("green", 4))
    cv.rect(15, 18, 16, 19, c("blue", 4))
    # Tiny vertical tear-off contact tabs at bottom edge (y=22)
    for tx in range(14, 18):
        cv.dot(tx, 22, c("white", 6) if tx % 2 == 0 else c("coolwhite", 2))

    # ==========================================================================
    # RIGHT (x=21..30, y=10..30): Wooden Tripod Easel with Festival Poster
    # ==========================================================================
    # Rear 3rd tripod leg extending back-right + brass spreader bar
    cv.vline(28, 17, 20, c("wood", 2))
    cv.vline(29, 21, 25, c("wood", 1))
    cv.vline(30, 25, 28, c("wood", 0))
    cv.hline(26, 29, 24, c("yellow", 3))

    # Upper cedar easel spine clamp (x=24..25, y=10..11)
    cv.rect(24, 10, 25, 11, c("cedar", 5))
    cv.dot(25, 11, c("wood", 2))

    # Framed Festival Poster Board (x=21..28, y=12..23)
    cv.box(21, 12, 28, 23, c("cedar", 4), c("navy", 1))
    cv.vline(28, 12, 23, c("wood", 2))
    cv.hline(21, 27, 12, c("cedar", 5))

    # Night-Festival Fireworks & Korean Syllabic Poster Art inside (x=22..27, y=13..22)
    cv.dot(24, 15, c("yellow", 5))
    cv.dot(25, 15, c("white", 6))
    cv.dot(23, 14, c("orange", 4))
    cv.dot(26, 14, c("pink", 4))
    cv.dot(22, 16, c("teal", 5))
    cv.dot(27, 16, c("yellow", 4))
    cv.dot(24, 17, c("pink", 5))
    # Two crisp 2x2 Korean syllabic blocks (e.g. 축제 motif, zero English letters)
    cv.rect(22, 19, 23, 20, c("cream", 6))
    cv.dot(23, 19, c("yellow", 4))
    cv.rect(25, 19, 26, 20, c("cream", 6))
    cv.dot(25, 20, c("yellow", 4))
    cv.dot(23, 21, c("teal", 5))
    cv.dot(26, 21, c("teal", 5))

    # Easel lower wooden shelf ledge (x=20..29, y=24..25)
    cv.hline(20, 28, 24, c("cedar", 5))
    cv.hline(20, 28, 25, c("wood", 1))

    # Two splayed front cedar easel legs (y=25..30)
    cv.vline(22, 25, 27, c("cedar", 4))
    cv.vline(21, 27, 30, c("cedar", 4))
    cv.vline(22, 28, 30, c("wood", 1))
    cv.vline(26, 25, 27, c("cedar", 3))
    cv.vline(27, 27, 30, c("cedar", 3))
    cv.vline(28, 28, 30, c("wood", 0))

    return cv


# ==============================================================================
# 6. mc-prop-kr-river-pergola-bench.png (48x32, 3x2 tiles)
#    Korean Cheonbyeon Stream-Side Wooden Shade Pergola & Bench (천변 그늘막 파고라)
# ==============================================================================
def gen_river_pergola_bench() -> Canvas:
    cv = Canvas(48, 32)

    # --- 1) Ground Granite Anchor Plinths & Contact Shadows (y=25..30) ---
    # Rear post anchor pads
    cv.rect(7, 25, 10, 26, c("concrete", 3))
    cv.hline(7, 11, 26, c("pavement", 0))
    cv.rect(37, 25, 40, 26, c("concrete", 3))
    cv.hline(37, 41, 26, c("pavement", 0))

    # Bench & dappled trellis ground shadow
    cv.hline(10, 37, 28, c("pavement", 0))
    for sx in range(12, 36, 4):
        cv.hline(sx, sx + 1, 27, c("pavement", 1))

    # Front post granite anchor blocks & shadows
    cv.rect(3, 28, 7, 29, c("concrete", 4))
    cv.hline(3, 7, 29, c("concrete", 2))
    cv.hline(3, 8, 30, c("pavement", 0))
    cv.rect(40, 28, 44, 29, c("concrete", 3))
    cv.hline(40, 44, 29, c("concrete", 1))
    cv.hline(40, 45, 30, c("pavement", 0))

    # --- 2) Two Rear Dark-Steel & Wood Composite Posts (x=8..9, x=38..39, y=11..25) ---
    for rpx in (8, 38):
        cv.rect(rpx, 11, rpx + 1, 13, c("kuro", 1))
        cv.vline(rpx, 14, 21, c("cedar", 3))
        cv.vline(rpx + 1, 14, 21, c("wood", 2))
        cv.rect(rpx, 22, rpx + 1, 25, c("kuro", 1))
        cv.dot(rpx, 23, c("steel", 3))

    # --- 3) Wide Slatted Park Bench with Steel Armrests (x=10..37, y=16..28) ---
    # Dark-steel rear/center/side bench legs below seat (y=25..28)
    for lx in (11, 23, 35):
        cv.vline(lx, 25, 28, c("kuro", 2))
        cv.vline(lx + 1, 25, 28, c("kuro", 0))
    cv.hline(12, 35, 25, c("wood", 0))  # under-seat shadow bar

    # Slatted Warm Cedar Backrest (x=11..36, y=16..20)
    # Vertical dark-steel backrest spine straps (visible in gaps y=17, 19)
    for bx in (11, 23, 24, 36):
        cv.vline(bx, 16, 20, c("kuro", 1))
    # 3 horizontal backrest slats
    for sy, c_left, c_right in (
        (16, c("cedar", 5), c("cedar", 4)),
        (18, c("cedar", 4), c("cedar", 3)),
        (20, c("cedar", 3), c("wood", 3)),
    ):
        cv.hline(11, 25, sy, c_left)
        cv.hline(26, 36, sy, c_right)
        # Subtle dappled pergola louver shade ticks across backrest
        for dx in (15, 20, 29, 34):
            cv.dot(dx, sy, c("wood", 3))

    # 3/4 Slatted Wooden Bench Seat Plane (x=10..37, y=21..24 -> 4px deep)
    cv.hline(11, 36, 21, c("cedar", 3))
    cv.hline(10, 24, 22, c("cedar", 5))
    cv.hline(25, 37, 22, c("cedar", 4))
    cv.hline(10, 24, 23, c("cedar", 6))
    cv.hline(25, 37, 23, c("cedar", 5))
    # Plank joint grooves on seat top
    for jx in (17, 24, 31):
        cv.vline(jx, 22, 23, c("cedar", 3))
    # Warm bullnose front edge of bench seat
    cv.hline(10, 37, 24, c("floorwood", 3))
    cv.hline(10, 22, 24, c("cedar", 4))

    # Curved dark-steel bench armrests at left (x=10..11) & right (x=36..37)
    cv.hline(10, 11, 19, c("steel", 3))
    cv.vline(10, 20, 24, c("kuro", 2))
    cv.hline(36, 37, 19, c("steel", 2))
    cv.vline(37, 20, 24, c("kuro", 0))

    # --- 4) Two Foreground Dark-Steel & Cedar Posts (x=4..6, x=41..43, y=12..29) ---
    # Front-Left Post
    cv.rect(4, 25, 6, 29, c("kuro", 1))
    cv.vline(4, 25, 29, c("kuro", 2))
    cv.vline(6, 25, 29, c("kuro", 0))
    cv.dot(5, 26, c("steel", 5))  # steel anchor bolts
    cv.dot(5, 28, c("steel", 4))
    cv.vline(4, 14, 24, c("cedar", 5))
    cv.vline(5, 14, 24, c("cedar", 4))
    cv.vline(6, 14, 24, c("wood", 2))
    cv.rect(4, 12, 6, 13, c("kuro", 2))
    cv.dot(5, 13, c("steel", 5))

    # Front-Right Post
    cv.rect(41, 25, 43, 29, c("kuro", 1))
    cv.vline(41, 25, 29, c("steel", 2))
    cv.vline(43, 25, 29, c("kuro", 0))
    cv.dot(42, 26, c("steel", 4))
    cv.dot(42, 28, c("steel", 3))
    cv.vline(41, 14, 24, c("cedar", 4))
    cv.vline(42, 14, 24, c("cedar", 3))
    cv.vline(43, 14, 24, c("wood", 1))
    cv.rect(41, 12, 43, 13, c("kuro", 1))
    cv.dot(42, 13, c("steel", 4))

    # --- 5) Slatted Warm Cedar/Teak 3/4 Roof Trellis (x=2..45, y=1..13) ---
    # 3/4 Perspective Cross-Beams & Purlins (narrower at rear y=2, wider at front y=12)
    # Rear header beam (y=2..3)
    cv.hline(5, 42, 2, c("cedar", 4))
    cv.hline(5, 42, 3, c("wood", 2))
    # Two intermediate horizontal purlins (y=5 and y=8)
    cv.hline(4, 43, 5, c("wood", 2))
    cv.hline(3, 44, 8, c("wood", 2))
    # Side recessed soffits over side girders (left & right)
    for gy in range(2, 12):
        lx = 4 + (11 - gy) // 3
        rx = 43 - (11 - gy) // 3
        cv.rect(lx, gy, lx + 2, gy, c("wood", 3))
        cv.rect(rx - 2, gy, rx, gy, c("wood", 1))

    # Front main header beam (x=2..45, y=11..13)
    cv.hline(2, 24, 11, c("cedar", 6))
    cv.hline(25, 45, 11, c("cedar", 5))
    cv.hline(2, 24, 12, c("cedar", 4))
    cv.hline(25, 45, 12, c("cedar", 3))
    cv.hline(2, 45, 13, c("wood", 0))

    # Dark-steel structural tie brackets at front & rear beam-post joints
    cv.rect(4, 11, 6, 12, c("kuro", 2))
    cv.dot(5, 11, c("steel", 5))
    cv.rect(41, 11, 43, 12, c("kuro", 1))
    cv.dot(42, 11, c("steel", 4))
    cv.rect(8, 2, 9, 3, c("kuro", 2))
    cv.rect(38, 2, 39, 3, c("kuro", 1))

    # 11 Perspective-Fanned Cedar Louver Rafters running back-to-front (y=1..13)
    for i in range(11):
        rx_rear = 6.0 + i * 3.4
        rx_front = 3.0 + i * 4.0
        for y in range(1, 14):
            rx = int(round(rx_rear + (rx_front - rx_rear) * (y - 1) / 12.0))
            if y == 1:
                # Rear protruding rafter tail
                cv.dot(rx, 1, c("cedar", 5))
                cv.dot(rx + 1, 1, c("cedar", 4))
                cv.dot(rx + 2, 1, c("wood", 1))
            elif y <= 11:
                # Sunlit 3/4 top edge of slatted cedar rafter + shaded right thickness
                top_l = c("cedar", 6) if (i <= 5 or y <= 4) else c("cedar", 5)
                top_r = c("cedar", 5) if i <= 4 else c("cedar", 4)
                cv.dot(rx, y, top_l)
                cv.dot(rx + 1, y, top_r)
                cv.dot(rx + 2, y, c("wood", 2) if y in (2, 5, 8, 11) else c("wood", 1))
                # Deep recessed trellis louver shadow in alternate open rows (keeps airy slats crisp)
                if y in (6, 9) and i < 10:
                    cv.dot(rx + 3, y, c("wood", 0))
            elif y == 12:
                # Protruding front rafter upper lip
                cv.dot(rx, 12, c("cedar", 6) if i <= 5 else c("cedar", 5))
                cv.dot(rx + 1, 12, c("cedar", 4))
                cv.dot(rx + 2, 12, c("wood", 1))
            else:
                # Carved front rafter end-grain tail at y=13
                cv.dot(rx, 13, c("floorwood", 4))
                cv.dot(rx + 1, 13, c("cedar", 3))
                cv.dot(rx + 2, 13, c("kuro", 0))

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-prop-kr-kickboard-row.png", gen_kickboard_row),
        ("mc-prop-kr-pocha-table-set.png", gen_pocha_table_set),
        ("mc-prop-kr-ac-stack-wall.png", gen_ac_stack_wall),
        ("mc-prop-kr-lpg-twin-cage.png", gen_lpg_twin_cage),
        ("mc-prop-kr-campus-banner-stand.png", gen_campus_banner_stand),
        ("mc-prop-kr-river-pergola-bench.png", gen_river_pergola_bench),
    ]

    failed = False
    print(
        f"{'Sprite':<34} {'Size':<8} {'Opaque':>7} {'Colors':>7} "
        f"{'PV':>4} {'AV':>4} {'Black':>6} {'Status':<6} {'SHA256'}"
    )
    print("-" * 136)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status:<6} {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
