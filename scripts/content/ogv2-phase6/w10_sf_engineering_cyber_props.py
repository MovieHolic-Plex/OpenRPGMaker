#!/usr/bin/env python3
"""OGv2 Phase 6 Wave 10 — Starship Quantum Teleporter, EVA Suit Rack, Drone Hive,
Plasma Armory, Holo Arcade Table & Fusion Conduit Valve for sf_station.

Pure 1-Pass Carbon Medium pixel architect script.
Strictly uses fable-city.json locked RGBs, binary alpha (0/255), zero #000000,
zero English text, and clear 3/4 top-down planes.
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

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


RAMPS = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> RGBA:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return CLEAR

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, c)

    def panel(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        out: RGBA,
        fill: RGBA,
        hi: RGBA,
        sh: RGBA,
        chamfer: bool = True,
    ) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if chamfer and (x in (x1, x2)) and (y in (y1, y2)):
                    continue
                if x == x1 or x == x2 or y == y1 or y == y2:
                    self.px(x, y, out)
                elif y == y1 + 1 or x == x1 + 1:
                    self.px(x, y, hi)
                elif y == y2 - 1 or x == x2 - 1:
                    self.px(x, y, sh)
                else:
                    self.px(x, y, fill)
        if chamfer:
            self.px(x1 + 1, y1 + 1, out)
            self.px(x2 - 1, y1 + 1, out)
            self.px(x1 + 1, y2 - 1, out)
            self.px(x2 - 1, y2 - 1, out)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ---------------------------------------------------------------------------
# 1. sf-ogv2-quantum-teleport-pad.png (64x48, 4x3 tiles)
# ---------------------------------------------------------------------------
def build_quantum_teleport_pad() -> Path:
    cv = Canvas(64, 48)
    cx, cy = 24.0, 23.0

    # Ground contact shadow under circular pad + side console + conduit
    cv.ellipse_fill(25.0, 29.5, 22.0, 13.5, C("kuro", 0))
    cv.rect(42, 33, 50, 37, C("kuro", 0))
    cv.panel(48, 36, 62, 43, C("kuro", 0), C("kuro", 0), C("kuro", 0), C("kuro", 0), chamfer=True)

    # Outer stepped base cylinder (cx=24, cy_top=26, rx=21, ry=12.5, extruded 5px)
    rx1, ry1, h1 = 21.0, 12.5, 5
    for dy in range(h1, -1, -1):
        cy_s = 25.0 + dy
        for y in range(int(cy_s - ry1 - 1), int(cy_s + ry1 + 2)):
            for x in range(int(cx - rx1 - 1), int(cx + rx1 + 2)):
                d = ((x - cx) / rx1) ** 2 + ((y - cy_s) / ry1) ** 2
                if d <= 1.0:
                    nx = (x - cx) / rx1
                    if d > 0.90:
                        col = C("kuro", 0)
                    elif dy == 0:
                        # Top bevel step of lower tier
                        if nx < -0.25 and y < cy_s:
                            col = C("steel", 5)
                        elif nx < 0.25:
                            col = C("tile", 3)
                        else:
                            col = C("kuro", 3)
                    else:
                        # Vertical cylindrical riser wall
                        if -0.65 < nx < -0.20:
                            col = C("steel", 4)
                        elif nx <= -0.65:
                            col = C("kuro", 2)
                        elif nx < 0.30:
                            col = C("tile", 2)
                        elif nx < 0.72:
                            col = C("kuro", 2)
                        else:
                            col = C("kuro", 1)
                        if dy == h1:
                            col = C("kuro", 0)
                    cv.px(x, y, col)

    # Vertical ribs & glowing cyan under-vents on front circular riser
    for rx_rib in (9, 15, 24, 33, 39):
        for y in range(34, 42):
            if cv.get(rx_rib, y) != CLEAR and cv.get(rx_rib, y + 1) != CLEAR:
                cv.px(rx_rib, y, C("kuro", 1))
                cv.px(rx_rib + 1, y, C("steel", 3))
    for vx in (11, 12, 35, 36):
        cv.px(vx, 37, C("glass", 5))
        cv.px(vx, 38, C("teal", 4))

    # Front boarding ramp step (x=17..31, y=37..44) with hazard stripes
    cv.panel(17, 37, 31, 44, C("kuro", 0), C("kuro", 2), C("steel", 4), C("kuro", 1), chamfer=True)
    for sx in range(19, 30):
        stripe = ((sx + 0) // 2) % 2 == 0
        cv.px(sx, 39, C("orange", 4) if stripe else C("kuro", 1))
        cv.px(sx, 40, C("yellow", 4) if ((sx + 1) // 2) % 2 == 0 else C("kuro", 1))
    cv.hline(19, 29, 42, C("steel", 3))

    # Upper platform cylinder (cx=24, cy=23, rx=17.5, ry=10.2, extruded 3px)
    rx2, ry2 = 17.5, 10.2
    for dy in range(3, 0, -1):
        cy_s = cy + dy
        for y in range(int(cy_s - ry2 - 1), int(cy_s + ry2 + 2)):
            for x in range(int(cx - rx2 - 1), int(cx + rx2 + 2)):
                d = ((x - cx) / rx2) ** 2 + ((y - cy_s) / ry2) ** 2
                if d <= 1.0:
                    nx = (x - cx) / rx2
                    if d > 0.89 or dy == 3:
                        cv.px(x, y, C("kuro", 0))
                    elif nx < -0.2:
                        cv.px(x, y, C("steel", 4))
                    elif nx < 0.35:
                        cv.px(x, y, C("tile", 3))
                    else:
                        cv.px(x, y, C("kuro", 2))

    # Clear 3/4 Top Deck with concentric glowing cyan/white quantum phase rings
    for y in range(int(cy - ry2 - 1), int(cy + ry2 + 2)):
        for x in range(int(cx - rx2 - 1), int(cx + rx2 + 2)):
            d_sq = ((x - cx) / rx2) ** 2 + ((y - cy) / ry2) ** 2
            if d_sq <= 1.0:
                r = math.sqrt(d_sq)
                nx, ny = (x - cx) / rx2, (y - cy) / ry2
                if r > 0.92:
                    col = C("kuro", 0)
                elif r > 0.80:
                    # Metallic outer collar of emitter deck
                    if nx + ny < -0.35:
                        col = C("steel", 6)
                    elif nx + ny < 0.25:
                        col = C("steel", 4)
                    else:
                        col = C("kuro", 3)
                elif r > 0.67:
                    # Outer glowing cyan phase ring
                    col = C("glass", 6) if r < 0.74 else C("glass", 4)
                elif r > 0.54:
                    # Dark waveguide divider
                    col = C("glass", 1) if (abs(x - 24) <= 1 or abs(y - 23) <= 1) else C("kuro", 2)
                elif r > 0.40:
                    # Middle high-phase teal/cyan ring
                    col = C("white", 6) if 0.45 < r < 0.49 else C("teal", 5)
                elif r > 0.25:
                    # Inner dark containment ring
                    col = C("glass", 2) if (x + y) % 2 == 0 else C("glass", 0)
                elif r > 0.13:
                    col = C("glass", 6)
                else:
                    # Blazing white quantum core
                    col = C("white", 6)
                cv.px(x, y, col)

    # 8 radial emitter nodes around the phase ring
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        nx = int(round(cx + math.cos(rad) * 13.0))
        ny = int(round(cy + math.sin(rad) * 7.6))
        cv.px(nx, ny, C("white", 6))
        cv.px(nx + 1, ny, C("glass", 5))

    # 3 perimeter phase-field pylons (back-left, back-center, back-right)
    for px_c, py_b in ((8, 20), (24, 13), (40, 20)):
        cv.panel(px_c - 2, py_b - 7, px_c + 2, py_b, C("kuro", 0), C("tile", 3), C("steel", 5), C("kuro", 2))
        cv.px(px_c - 1, py_b - 6, C("steel", 6))
        cv.px(px_c, py_b - 5, C("glass", 6))
        cv.px(px_c, py_b - 4, C("white", 6))
        cv.px(px_c, py_b - 3, C("teal", 4))

    # Subtle vertical quantum shimmer particles rising above pad (binary alpha = 255)
    shimmers = [
        (17, 15, C("glass", 5)), (17, 14, C("white", 6)),
        (24, 17, C("white", 6)), (24, 16, C("glass", 6)), (24, 9, C("teal", 5)),
        (31, 16, C("glass", 6)), (31, 15, C("white", 6)),
        (20, 11, C("teal", 5)), (28, 12, C("glass", 5)),
    ]
    for sx, sy, sc in shimmers:
        cv.px(sx, sy, sc)

    # Heavy armored power conduit connecting pad to operator console (x=41..49, y=30..35)
    cv.rect(41, 30, 49, 35, C("kuro", 0))
    cv.hline(41, 49, 31, C("steel", 5))
    cv.hline(41, 49, 32, C("glass", 6))
    cv.hline(41, 49, 33, C("teal", 4))
    cv.hline(41, 49, 34, C("kuro", 2))
    for cx_r in (43, 46):
        cv.vline(cx_r, 30, 35, C("steel", 3))

    # Side Operator Control Console (x=47..61, y=14..42)
    # Front/side armored pedestal housing (y=23..42)
    cv.panel(47, 23, 61, 42, C("kuro", 0), C("tile", 2), C("tile", 4), C("kuro", 2), chamfer=True)
    # Left side depth cheek (x=47..50) brighter in 3/4 view
    cv.rect(48, 24, 50, 40, C("tile", 3))
    cv.vline(50, 24, 40, C("steel", 4))
    # Front recessed tech panel (x=52..59, y=26..39)
    cv.rect(52, 26, 59, 39, C("kuro", 1))
    # Glowing cyan plasma core window in console base
    cv.rect(53, 27, 58, 30, C("glass", 2))
    cv.hline(54, 57, 28, C("glass", 6))
    cv.hline(54, 56, 29, C("teal", 4))
    # Cooling louver slots
    for ly in (33, 35, 37):
        cv.hline(53, 58, ly, C("kuro", 0))
        cv.hline(53, 58, ly + 1, C("steel", 3))
    # Sloped 3/4 Top Control Deck (x=47..61, y=14..24)
    cv.panel(47, 14, 61, 24, C("kuro", 0), C("steel", 3), C("steel", 6), C("tile", 2), chamfer=True)
    # Recessed holo-monitor screen on top deck
    cv.rect(49, 16, 59, 20, C("glass", 0))
    cv.rect(50, 17, 58, 19, C("glass", 2))
    # Miniature target ring & waveform (zero letters)
    cv.px(52, 17, C("glass", 6))
    cv.px(53, 18, C("white", 6))
    cv.px(52, 19, C("glass", 5))
    cv.px(51, 18, C("glass", 5))
    cv.px(56, 17, C("teal", 5))
    cv.px(57, 18, C("orange", 4))
    cv.px(56, 19, C("green", 4))
    # Physical slider levers & amber activation button on front lip (y=21..22)
    cv.px(50, 22, C("teal", 5))
    cv.px(52, 22, C("teal", 5))
    cv.px(54, 22, C("yellow", 4))
    cv.px(57, 21, C("orange", 4))
    cv.px(58, 21, C("yellow", 5))
    cv.px(57, 22, C("orange", 3))
    cv.px(58, 22, C("orange", 4))

    out = OUT_DIR / "sf-ogv2-quantum-teleport-pad.png"
    cv.save(out)
    return out


# ---------------------------------------------------------------------------
# 2. sf-ogv2-eva-suit-rack-duo.png (48x48, 3x3 tiles)
# ---------------------------------------------------------------------------
def _draw_eva_suit(cv: Canvas, cx: int, y_top: int, accent_led: RGBA) -> None:
    # PLSS Oxygen Life-Support Backpack visible behind/above shoulders (3/4 depth)
    cv.panel(cx - 6, y_top - 1, cx + 6, y_top + 11, C("kuro", 0), C("coolwhite", 2), C("coolwhite", 4), C("steel", 2))
    # Twin top oxygen tank caps peeking above shoulders
    for tx in (cx - 5, cx + 3):
        cv.rect(tx, y_top - 2, tx + 2, y_top, C("kuro", 0))
        cv.px(tx + 1, y_top - 1, C("steel", 5))
        cv.px(tx + 1, y_top, accent_led)

    # Pressurized Bubble Helmet (cx-4..cx+4, y_top..y_top+8)
    for y in range(y_top, y_top + 9):
        for x in range(cx - 4, cx + 5):
            dx, dy = abs(x - cx), y - y_top
            if (dx == 4 and dy in (0, 1, 8)) or (dx == 3 and dy == 0):
                continue
            if dx == 4 or dy in (0, 8) or (dx == 3 and dy in (1, 7)):
                cv.px(x, y, C("kuro", 0))
            else:
                if x < cx and dy <= 2:
                    cv.px(x, y, C("white", 6))
                elif x <= cx + 1:
                    cv.px(x, y, C("coolwhite", 5))
                else:
                    cv.px(x, y, C("coolwhite", 3))

    # Reflective Golden-Amber Visor (cx-3..cx+3, y_top+2..y_top+6)
    for y in range(y_top + 2, y_top + 7):
        for x in range(cx - 3, cx + 4):
            if abs(x - cx) == 3 and y in (y_top + 2, y_top + 6):
                continue
            rel = (x - (cx - 3)) + (y - (y_top + 2))
            if rel in (1, 2):
                col = C("white", 6) if rel == 1 else C("yellow", 5)
            elif rel <= 4:
                col = C("yellow", 4)
            elif rel <= 6:
                col = C("orange", 4)
            elif rel <= 8:
                col = C("orange", 3)
            else:
                col = C("yellow", 1)
            cv.px(x, y, col)

    # Metallic Neck Ring (y_top+8..y_top+9)
    cv.hline(cx - 3, cx + 3, y_top + 8, C("steel", 3))
    cv.px(cx - 2, y_top + 8, C("steel", 5))

    # Hard Upper Torso & EVA Orange Stripes (y_top+9..y_top+17)
    cv.panel(cx - 5, y_top + 9, cx + 5, y_top + 17, C("kuro", 0), C("coolwhite", 4), C("white", 6), C("coolwhite", 2))
    # International EVA Orange shoulder & chest stripes
    cv.rect(cx - 4, y_top + 10, cx - 2, y_top + 11, C("orange", 4))
    cv.rect(cx + 2, y_top + 10, cx + 4, y_top + 11, C("orange", 3))
    cv.px(cx - 4, y_top + 10, C("orange", 5))
    cv.hline(cx - 4, cx + 4, y_top + 15, C("orange", 3))
    cv.px(cx - 3, y_top + 15, C("orange", 4))

    # Chest DCM Life-Support Control Unit (zero letters)
    cv.rect(cx - 2, y_top + 11, cx + 2, y_top + 14, C("kuro", 1))
    cv.rect(cx - 1, y_top + 12, cx + 1, y_top + 13, C("steel", 3))
    cv.px(cx - 1, y_top + 12, C("glass", 6))
    cv.px(cx + 1, y_top + 12, C("orange", 4))
    cv.px(cx, y_top + 13, accent_led)

    # Articulated Arms & Insulated Gloves (cx-7..cx-5 and cx+5..cx+7)
    for side in (-1, 1):
        ax1 = cx - 7 if side < 0 else cx + 5
        ax2 = cx - 5 if side < 0 else cx + 7
        hi_c = C("coolwhite", 5) if side < 0 else C("coolwhite", 3)
        mid_c = C("coolwhite", 3) if side < 0 else C("coolwhite", 2)
        cv.panel(ax1, y_top + 10, ax2, y_top + 19, C("kuro", 0), mid_c, hi_c, C("coolwhite", 1), chamfer=False)
        # Orange shoulder/elbow band
        cv.px(ax1 + 1, y_top + 11, C("orange", 4 if side < 0 else 3))
        cv.px(ax1 + 1, y_top + 14, C("orange", 4 if side < 0 else 3))
        # Dark pressurized EVA glove
        cv.rect(ax1, y_top + 17, ax2, y_top + 19, C("kuro", 0))
        cv.px(ax1 + 1, y_top + 17, C("steel", 3))
        cv.px(ax1 + 1, y_top + 18, C("kuro", 2))

    # Waist Ring (y_top+17..y_top+18)
    cv.rect(cx - 4, y_top + 17, cx + 4, y_top + 18, C("kuro", 2))
    cv.px(cx - 2, y_top + 17, C("steel", 4))
    cv.px(cx, y_top + 17, C("orange", 4))

    # Twin Pressurized Legs & Heavy Magnetic Boots (y_top+19..y_top+28)
    for lx1, lx2, is_left in ((cx - 4, cx - 1, True), (cx + 1, cx + 4, False)):
        cv.rect(lx1, y_top + 19, lx2, y_top + 28, C("kuro", 0))
        for ly in range(y_top + 19, y_top + 26):
            cv.px(lx1 + 1, ly, C("coolwhite", 5 if is_left else 4))
            cv.px(lx1 + 2, ly, C("coolwhite", 3 if is_left else 2))
        # Orange thigh band & dark knee pad
        cv.hline(lx1 + 1, lx1 + 2, y_top + 20, C("orange", 4 if is_left else 3))
        cv.hline(lx1 + 1, lx1 + 2, y_top + 23, C("steel", 3))
        # Heavy Mag-Boot (y_top+25..y_top+28)
        cv.hline(lx1 + 1, lx1 + 2, y_top + 26, C("steel", 4))
        cv.hline(lx1 + 1, lx1 + 2, y_top + 27, C("kuro", 3))
        cv.hline(lx1, lx2, y_top + 28, C("kuro", 0))


def build_eva_suit_rack_duo() -> Path:
    cv = Canvas(48, 48)

    # Ground contact shadow
    cv.rect(4, 44, 45, 46, C("kuro", 0))
    cv.px(3, 45, C("kuro", 0))
    cv.px(45, 45, C("kuro", 0))

    # 3/4 Airlock Prep Platform Base (x=3..44, y=34..45)
    # Top grating plane (y=34..40)
    cv.panel(3, 34, 44, 41, C("kuro", 0), C("steel", 3), C("steel", 5), C("steel", 2), chamfer=True)
    for gy in (36, 38):
        for gx in range(6, 42, 3):
            cv.px(gx, gy, C("kuro", 1))
            cv.px(gx + 1, gy, C("steel", 4))
    # Front hazard trim + armored steel riser (y=41..45)
    cv.rect(3, 41, 44, 45, C("kuro", 0))
    for hx in range(5, 43):
        cv.px(hx, 41, C("orange", 4) if (hx // 2) % 2 == 0 else C("kuro", 1))
    cv.hline(5, 42, 42, C("tile", 3))
    cv.hline(5, 42, 43, C("kuro", 2))
    cv.hline(5, 42, 44, C("kuro", 1))

    # Recessed gantry bay backboards (x=6..41, y=9..35)
    cv.rect(6, 9, 41, 35, C("kuro", 0))
    for bx1, bx2 in ((8, 22), (25, 39)):
        cv.rect(bx1, 10, bx2, 34, C("kuro", 1))
        for ry in range(13, 33, 5):
            cv.hline(bx1 + 1, bx2 - 1, ry, C("kuro", 2))

    # Gantry Uprights: Left (x=4..7), Center Spine (x=23..24), Right (x=40..43)
    cv.panel(4, 8, 7, 40, C("kuro", 0), C("tile", 3), C("steel", 5), C("kuro", 2), chamfer=False)
    cv.panel(40, 8, 43, 40, C("kuro", 0), C("tile", 2), C("tile", 4), C("kuro", 1), chamfer=False)
    cv.rect(23, 9, 24, 39, C("kuro", 2))
    cv.vline(23, 10, 38, C("steel", 3))
    for ry in (14, 22, 30, 37):
        cv.px(5, ry, C("steel", 6))
        cv.px(41, ry, C("steel", 4))
        cv.px(23, ry, C("glass", 5))

    # Clear 3/4 Overhead Gantry Canopy Beam (x=3..44, y=2..10)
    # Visible top plane (y=2..6)
    cv.panel(3, 2, 44, 7, C("kuro", 0), C("tile", 3), C("steel", 6), C("tile", 2), chamfer=True)
    # Overhead oxygen manifold pipes along top plane
    cv.hline(7, 40, 4, C("steel", 5))
    cv.hline(7, 40, 5, C("teal", 4))
    for mx in (11, 19, 28, 36):
        cv.vline(mx, 3, 6, C("kuro", 2))
    # Front gantry fascia (y=7..9) with readiness beacons
    cv.rect(3, 7, 44, 9, C("kuro", 0))
    cv.hline(5, 42, 8, C("kuro", 2))
    # Bay 1 & Bay 2 status lights
    cv.hline(13, 17, 8, C("green", 4))
    cv.px(15, 8, C("green", 5))
    cv.hline(30, 34, 8, C("teal", 5))
    cv.px(32, 8, C("white", 6))

    # Hanging umbilical hoses from gantry into suits
    for ux in (9, 26):
        for uy in range(10, 21):
            cv.px(ux + (uy % 2), uy, C("orange", 3) if uy % 3 == 0 else C("teal", 4))

    # Draw the two pressurized EVA spacesuits
    _draw_eva_suit(cv, cx=15, y_top=11, accent_led=C("green", 4))
    _draw_eva_suit(cv, cx=32, y_top=11, accent_led=C("teal", 5))

    out = OUT_DIR / "sf-ogv2-eva-suit-rack-duo.png"
    cv.save(out)
    return out


# ---------------------------------------------------------------------------
# 3. sf-ogv2-drone-charging-hive.png (48x48, 3x3 tiles)
# ---------------------------------------------------------------------------
def _draw_quad_drone(cv: Canvas, cx: int, cy: int, status_c: RGBA) -> None:
    # 4 quad-rotor pods around center body
    pods = [(cx - 5, cy - 2), (cx + 5, cy - 2), (cx - 6, cy + 2), (cx + 6, cy + 2)]
    for px_c, py_c in pods:
        # Rotor guard ring
        for dx in range(-2, 3):
            for dy in (-1, 0, 1):
                if abs(dx) == 2 and abs(dy) == 1:
                    continue
                if abs(dx) == 2 or abs(dy) == 1:
                    cv.px(px_c + dx, py_c + dy, C("kuro", 2))
                else:
                    cv.px(px_c + dx, py_c + dy, C("glass", 5) if dx <= 0 else C("steel", 5))
        cv.px(px_c, py_c, C("white", 6))

    # Strut arms connecting pods to drone core
    cv.hline(cx - 4, cx + 4, cy - 1, C("kuro", 2))
    cv.hline(cx - 4, cx + 4, cy + 1, C("kuro", 1))

    # Compact white/cyan spherical-hex drone core (cx-3..cx+3, cy-2..cy+2)
    cv.panel(cx - 3, cy - 2, cx + 3, cy + 2, C("kuro", 0), C("coolwhite", 4), C("white", 6), C("coolwhite", 2), chamfer=True)
    # Glowing cyan optic visor + status LED + orange utility micro-clamp
    cv.hline(cx - 1, cx + 1, cy, C("glass", 6))
    cv.px(cx, cy, C("white", 6))
    cv.px(cx, cy - 1, status_c)
    cv.px(cx - 1, cy + 2, C("orange", 4))
    cv.px(cx + 1, cy + 2, C("orange", 3))


def build_drone_charging_hive() -> Path:
    cv = Canvas(48, 48)

    # Hexagonal ground shadow
    for y in range(39, 47):
        span = 19 - max(0, y - 42) * 2
        cv.hline(24 - span, 24 + span, y, C("kuro", 0))

    # Hexagonal Stepped Base Plinth (x=6..41, y=36..45)
    for y in range(36, 46):
        inset = max(0, 39 - y) + max(0, y - 42) * 2
        x1, x2 = 6 + inset, 41 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (36, 45):
                cv.px(x, y, C("kuro", 0))
            elif y <= 38:
                # Visible 3/4 top bevel of hexagonal plinth
                cv.px(x, y, C("steel", 5) if x < 20 else C("tile", 3) if x < 32 else C("kuro", 3))
            elif y == 41:
                # Glowing inductive power ring around base
                cv.px(x, y, C("glass", 6) if 14 <= x <= 33 else C("teal", 4))
            else:
                cv.px(x, y, C("tile", 3) if x < 16 else C("kuro", 3) if x < 32 else C("kuro", 1))

    # Hexagonal Dark-Titanium Column Body (x=9..38, y=11..39)
    # 3 vertical facets: Left (x=9..15), Center (x=16..31), Right (x=32..38)
    for y in range(11, 40):
        bot_cut = max(0, y - 36) * 2
        x1, x2 = 9 + bot_cut, 38 - bot_cut
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                cv.px(x, y, C("kuro", 0))
            elif x == 16:
                cv.px(x, y, C("steel", 4))
            elif x == 31:
                cv.px(x, y, C("kuro", 1))
            elif x < 16:
                cv.px(x, y, C("tile", 3) if y % 6 != 0 else C("tile", 2))
            elif x < 31:
                cv.px(x, y, C("kuro", 3) if y % 6 != 0 else C("kuro", 2))
            else:
                cv.px(x, y, C("kuro", 2) if y % 6 != 0 else C("kuro", 1))

    # Clear 3/4 Hexagonal Top Roof Plane (x=9..38, y=4..12)
    for y in range(4, 13):
        dy = abs(y - 8)
        inset = dy * 2
        x1, x2 = 9 + inset, 38 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (4, 12):
                cv.px(x, y, C("kuro", 0))
            elif y == 5 or x <= x1 + 2:
                cv.px(x, y, C("steel", 6))
            elif y == 11 or x >= x2 - 2:
                cv.px(x, y, C("tile", 4) if x < 24 else C("kuro", 3))
            else:
                cv.px(x, y, C("kuro", 4) if (x + y) % 5 != 0 else C("tile", 3))

    # Central glowing beacon dome + micro comms mast on top hexagonal plane
    cv.ellipse_fill(23.5, 8.0, 4.5, 2.5, C("kuro", 1))
    cv.ellipse_fill(23.5, 8.0, 3.2, 1.7, C("glass", 5))
    cv.px(23, 7, C("white", 6))
    cv.px(24, 8, C("glass", 6))
    # Comms antenna on back-right roof corner
    cv.vline(32, 1, 6, C("steel", 4))
    cv.px(32, 1, C("teal", 5))
    cv.px(33, 2, C("white", 6))

    # Central vertical plasma charge bus on lower spine (x=22..25, y=23..38)
    cv.rect(22, 23, 25, 38, C("kuro", 1))
    cv.vline(23, 24, 37, C("glass", 6))
    cv.vline(24, 24, 37, C("teal", 4))

    # --- Bay 1: Upper-Center Lit Alcove (x=16..31, y=13..22) ---
    cv.panel(16, 13, 31, 22, C("kuro", 0), C("glass", 1), C("glass", 4), C("teal", 3), chamfer=True)
    cv.rect(18, 15, 29, 20, C("glass", 2))
    cv.hline(19, 28, 16, C("glass", 5))
    cv.hline(16, 31, 22, C("steel", 5))  # Projecting landing lip
    _draw_quad_drone(cv, cx=24, cy=18, status_c=C("teal", 5))

    # --- Bay 2: Lower-Left Cantilevered Docking Bay (x=5..21, y=25..35) ---
    cv.panel(10, 24, 21, 33, C("kuro", 0), C("glass", 1), C("teal", 4), C("kuro", 2), chamfer=True)
    # 3/4 projecting inductive cradle pad
    cv.ellipse_fill(13.0, 32.0, 7.5, 3.2, C("kuro", 0))
    cv.ellipse_fill(13.0, 31.0, 7.0, 2.8, C("steel", 4))
    cv.ellipse_fill(13.0, 31.0, 5.0, 1.8, C("teal", 5))
    _draw_quad_drone(cv, cx=13, cy=29, status_c=C("green", 5))

    # --- Bay 3: Lower-Right Cantilevered Docking Bay (x=26..42, y=25..35) ---
    cv.panel(26, 24, 37, 33, C("kuro", 0), C("glass", 1), C("glass", 4), C("kuro", 2), chamfer=True)
    cv.ellipse_fill(34.0, 32.0, 7.5, 3.2, C("kuro", 0))
    cv.ellipse_fill(34.0, 31.0, 7.0, 2.8, C("tile", 3))
    cv.ellipse_fill(34.0, 31.0, 5.0, 1.8, C("glass", 6))
    _draw_quad_drone(cv, cx=34, cy=29, status_c=C("orange", 4))

    out = OUT_DIR / "sf-ogv2-drone-charging-hive.png"
    cv.save(out)
    return out


# ---------------------------------------------------------------------------
# 4. sf-ogv2-plasma-armory-locker.png (48x48, 3x3 tiles)
# ---------------------------------------------------------------------------
def build_plasma_armory_locker() -> Path:
    cv = Canvas(48, 48)

    # Ground contact shadow
    cv.rect(5, 44, 45, 46, C("kuro", 0))
    cv.px(4, 45, C("kuro", 0))

    # Outer Armored Slate Cabinet Body (x=4..43, y=12..45)
    cv.panel(4, 12, 43, 45, C("kuro", 0), C("tile", 2), C("tile", 4), C("kuro", 2), chamfer=True)

    # Clear 3/4 Top Armor Roof Plane (x=4..43, y=3..12) — 10px visible depth
    for y in range(3, 13):
        inset = max(0, 6 - y)
        x1, x2 = 4 + inset, 43 - inset
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (3, 12):
                cv.px(x, y, C("kuro", 0))
            elif y == 4 or x == x1 + 1:
                cv.px(x, y, C("steel", 6))
            elif y == 11:
                cv.px(x, y, C("steel", 4))
            else:
                cv.px(x, y, C("tile", 4) if x < 30 else C("tile", 3))
    # Roof recessed armor ribs & front security lock brow
    for rx in range(10, 38, 6):
        cv.vline(rx, 5, 9, C("tile", 2))
        cv.vline(rx + 1, 5, 9, C("steel", 5))
    cv.panel(18, 9, 29, 13, C("kuro", 0), C("kuro", 2), C("steel", 5), C("kuro", 1), chamfer=False)
    cv.hline(20, 23, 11, C("teal", 5))
    cv.hline(25, 27, 11, C("orange", 4))

    # Heavy Left & Right Armor Pillars + Right Biometric Pad
    cv.rect(5, 13, 8, 37, C("tile", 3))
    cv.vline(5, 13, 37, C("steel", 5))
    cv.rect(39, 13, 42, 37, C("tile", 2))
    # Biometric scanner on right pillar (x=40..42, y=22..28)
    cv.rect(40, 22, 42, 28, C("kuro", 0))
    cv.rect(40, 23, 41, 25, C("glass", 5))
    cv.px(41, 24, C("white", 6))
    cv.px(40, 27, C("green", 4))
    cv.px(41, 27, C("orange", 4))

    # Lower Armored Ordnance Drawer (x=5..42, y=38..44)
    cv.panel(5, 38, 42, 44, C("kuro", 0), C("kuro", 3), C("tile", 4), C("kuro", 1), chamfer=False)
    cv.hline(11, 20, 41, C("steel", 5))
    cv.hline(27, 36, 41, C("steel", 5))
    for hx in (7, 8, 39, 40):
        cv.px(hx, 40, C("orange", 4))
        cv.px(hx, 42, C("yellow", 4))

    # Recessed Interior Weapon Bay (x=9..38, y=13..37)
    cv.rect(9, 13, 38, 37, C("kuro", 0))
    cv.rect(10, 14, 37, 31, C("navy", 0))
    # Horizontal weapon clamp rails on back wall
    cv.hline(10, 37, 18, C("kuro", 2))
    cv.hline(10, 37, 27, C("kuro", 2))
    # 3/4 Interior Shelf at bottom of bay (y=31..37)
    cv.rect(10, 31, 37, 33, C("tile", 2))
    cv.hline(10, 37, 33, C("steel", 4))
    cv.rect(10, 34, 37, 36, C("kuro", 2))

    # 4 Sci-Fi Pulse Rifles standing vertically in rack (x=12, 19, 26, 33)
    rifle_xs = [12, 19, 26, 33]
    for idx, rx in enumerate(rifle_xs):
        # Muzzle & plasma accelerator barrel (y=15..20)
        cv.vline(rx + 1, 14, 15, C("steel", 5))
        cv.rect(rx, 16, rx + 2, 20, C("kuro", 2))
        cv.vline(rx + 1, 16, 20, C("glass", 6) if idx % 2 == 0 else C("teal", 5))
        cv.px(rx + 1, 17, C("white", 6))
        # Sleek white/slate bullpup receiver + side optic (y=21..26)
        cv.rect(rx, 21, rx + 2, 26, C("coolwhite", 4))
        cv.vline(rx, 21, 25, C("white", 6))
        cv.px(rx + 2, 22, C("orange", 4) if idx < 2 else C("yellow", 4))
        cv.px(rx + 3, 23, C("red", 4))  # Side reflex optic glint
        cv.px(rx + 1, 24, C("glass", 5))
        # Heavy dark-titanium stock (y=27..31)
        cv.rect(rx, 27, rx + 2, 31, C("kuro", 3))
        cv.px(rx, 28, C("steel", 3))
        cv.px(rx + 2, 30, C("kuro", 1))

    # 5 Glowing Plasma Power Cells on lower shelf (y=32..36)
    cell_xs = [11, 16, 22, 28, 34]
    for idx, cx_p in enumerate(cell_xs):
        cv.rect(cx_p, 32, cx_p + 2, 36, C("kuro", 1))
        cv.hline(cx_p, cx_p + 2, 32, C("steel", 5))
        core_c = C("orange", 4) if idx == 2 else C("teal", 5) if idx % 2 == 0 else C("glass", 6)
        cv.vline(cx_p + 1, 33, 35, core_c)
        cv.px(cx_p + 1, 34, C("white", 6))
        cv.hline(cx_p, cx_p + 2, 36, C("steel", 3))

    # Binary-Alpha Translucent-Read Cyan Energy Barrier Field!
    # Top & bottom emitter strips + side jamb laser nodes
    cv.hline(9, 38, 13, C("glass", 5))
    cv.hline(9, 38, 37, C("glass", 5))
    barrier_ys = [16, 20, 24, 28, 33]
    for by in barrier_ys:
        # Bright emitter diodes on left/right inner jambs
        cv.px(9, by, C("white", 6))
        cv.px(10, by, C("glass", 6))
        cv.px(38, by, C("white", 6))
        cv.px(37, by, C("glass", 6))
        # Crisp dashed horizontal cyan force-field lines across bay & gaps
        for bx in range(11, 37):
            # Keep rifle silhouettes crisp while weaving field scanlines across gaps & edges
            on_rifle_core = any(bx == rx + 1 for rx in rifle_xs) and 15 <= by <= 30
            if not on_rifle_core and (bx + by) % 2 == 0:
                cv.px(bx, by, C("glass", 6) if bx % 6 == 0 else C("glass", 4))
    # Subtle diagonal force-field shimmer glint in upper corners of barrier
    for d in range(4):
        cv.px(14 + d, 15 + d, C("glass", 6))
        cv.px(31 + d, 15 + d, C("glass", 5))

    out = OUT_DIR / "sf-ogv2-plasma-armory-locker.png"
    cv.save(out)
    return out


# ---------------------------------------------------------------------------
# 5. sf-ogv2-holo-arcade-table.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------
def _draw_holo_stool(cv: Canvas, cx: float) -> None:
    # Ground shadow + weighted circular foot
    cv.ellipse_fill(cx + 0.5, 27.5, 4.5, 2.2, C("kuro", 0))
    cv.ellipse_fill(cx, 26.5, 3.8, 1.8, C("kuro", 3))
    cv.px(int(cx) - 1, 26, C("steel", 5))
    # Chrome stem
    ix = int(round(cx))
    cv.rect(ix - 1, 20, ix + 1, 26, C("kuro", 0))
    cv.vline(ix, 20, 25, C("steel", 5))
    # 3/4 Padded Seat (extruded 2px)
    cv.ellipse_fill(cx, 19.0, 4.5, 2.6, C("kuro", 0))
    cv.ellipse_fill(cx, 18.2, 4.0, 2.2, C("steel", 4))
    cv.ellipse_fill(cx, 17.5, 3.6, 1.9, C("coolwhite", 4))
    cv.ellipse_fill(cx, 17.3, 2.6, 1.3, C("orange", 4))
    cv.px(ix - 1, 17, C("orange", 5))


def build_holo_arcade_table() -> Path:
    cv = Canvas(48, 32)

    # Flanking 2 Futuristic Stools
    _draw_holo_stool(cv, 6.0)
    _draw_holo_stool(cv, 41.0)

    # Central Table Ground Shadow & Flared Pedestal (cx=23.5, y=22..30)
    cv.ellipse_fill(24.0, 28.5, 11.5, 3.2, C("kuro", 0))
    cv.ellipse_fill(23.5, 27.5, 9.5, 2.6, C("kuro", 2))
    cv.ellipse_fill(23.5, 27.0, 8.2, 2.0, C("tile", 3))
    cv.panel(18, 22, 29, 27, C("kuro", 0), C("kuro", 3), C("tile", 4), C("kuro", 1), chamfer=False)
    # Glowing cyan status ring around pedestal
    cv.hline(19, 28, 25, C("glass", 6))
    cv.px(22, 25, C("white", 6))

    # Oval Metallic Tabletop (cx=23.5, cy=17.5, rx=14.0, ry=6.8, extruded 3px rim)
    cx, cy, rx, ry = 23.5, 17.5, 14.0, 6.8
    for dy in range(3, 0, -1):
        cy_s = cy + dy
        for y in range(int(cy_s - ry - 1), int(cy_s + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy_s) / ry) ** 2
                if d <= 1.0:
                    nx = (x - cx) / rx
                    if d > 0.88 or dy == 3:
                        cv.px(x, y, C("kuro", 0))
                    elif nx < -0.25:
                        cv.px(x, y, C("steel", 5))
                    elif nx < 0.35:
                        cv.px(x, y, C("tile", 3))
                    else:
                        cv.px(x, y, C("kuro", 2))

    # Clear 3/4 Oval Top Surface + Recessed Holo-Projector Basin
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d_sq = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d_sq <= 1.0:
                r = math.sqrt(d_sq)
                nx, ny = (x - cx) / rx, (y - cy) / ry
                if r > 0.90:
                    col = C("kuro", 0)
                elif r > 0.72:
                    # Brushed metallic outer rim
                    if nx + ny < -0.30:
                        col = C("coolwhite", 5)
                    elif nx + ny < 0.25:
                        col = C("steel", 4)
                    else:
                        col = C("tile", 3)
                elif r > 0.64:
                    col = C("kuro", 1)
                else:
                    # Dark holo-emitter basin with cyan radial grid
                    if abs(r - 0.42) < 0.06 or x in (23, 24) or y == 17:
                        col = C("glass", 4) if r < 0.30 else C("glass", 3)
                    else:
                        col = C("glass", 1) if (x + y) % 3 == 0 else C("navy", 0)
                cv.px(x, y, col)

    # Tactile player touch buttons on left, right, and front metallic rim
    cv.px(11, 17, C("orange", 4))
    cv.px(11, 18, C("teal", 5))
    cv.px(35, 17, C("yellow", 4))
    cv.px(35, 18, C("teal", 5))
    cv.px(21, 22, C("teal", 5))
    cv.px(23, 22, C("orange", 4))
    cv.px(26, 22, C("yellow", 4))

    # Upward Hologram Projection Rays (crisp binary pixels)
    for rx_b, ry_top in ((16, 12), (20, 10), (23, 11), (27, 10), (31, 12)):
        for py in range(ry_top, 17, 2):
            cv.px(rx_b, py, C("glass", 4) if py > 13 else C("glass", 5))

    # --- Floating 3D Holograms Above Surface (y=3..15) ---
    # 1) Back arc of orbital ring around central amber planet
    for ox in range(18, 29):
        cv.px(ox, 7 if 20 <= ox <= 26 else 8, C("yellow", 3))

    # 2) Central Glowing Amber-Gold Planet (cx=23, cy=8, 5x5 sphere)
    for y in range(6, 11):
        for x in range(21, 26):
            if (x in (21, 25)) and (y in (6, 10)):
                continue
            rel = (x - 21) + (y - 6)
            if rel <= 2:
                col = C("white", 6) if rel == 1 else C("yellow", 5)
            elif rel <= 4:
                col = C("yellow", 4)
            elif rel <= 6:
                col = C("orange", 4)
            else:
                col = C("orange", 2)
            cv.px(x, y, col)

    # Front arc of tilted orbital ring in front of planet
    for ox, oy in ((18, 9), (19, 10), (20, 10), (21, 10), (25, 9), (26, 9), (27, 8), (28, 8)):
        cv.px(ox, oy, C("yellow", 5) if ox < 24 else C("orange", 4))

    # 3) Secondary Cyan Holo-Moon (x=15..17, y=4..6)
    cv.rect(15, 4, 17, 6, C("glass", 5))
    cv.px(15, 4, C("white", 6))
    cv.px(17, 6, C("teal", 3))

    # 4) Left 3D Cyan Wedge Starship (x=13..17, y=11..13) + tactical dotted vector
    cv.hline(13, 17, 12, C("glass", 6))
    cv.hline(14, 16, 11, C("white", 6))
    cv.hline(13, 15, 13, C("teal", 4))
    cv.px(12, 12, C("orange", 4))  # Thruster glow
    cv.px(19, 12, C("glass", 5))

    # 5) Right 3D Amber/White Starfighter banking around planet (x=29..34, y=10..12)
    cv.hline(29, 33, 11, C("yellow", 5))
    cv.px(30, 11, C("white", 6))
    cv.hline(31, 33, 10, C("orange", 4))
    cv.hline(31, 34, 12, C("yellow", 3))
    cv.px(34, 11, C("teal", 5))  # Engine ion point

    out = OUT_DIR / "sf-ogv2-holo-arcade-table.png"
    cv.save(out)
    return out


# ---------------------------------------------------------------------------
# 6. sf-ogv2-fusion-conduit-valve.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------
def build_fusion_conduit_valve() -> Path:
    cv = Canvas(48, 32)

    # Ground contact shadow along conduit & floor stanchions
    cv.rect(3, 28, 44, 30, C("kuro", 0))
    cv.hline(5, 42, 27, C("kuro", 0))

    # Twin Heavy Deck Mounting Saddles (Left x=6..12, Right x=36..42, y=21..29)
    for sx1, sx2 in ((6, 12), (36, 42)):
        cv.panel(sx1, 21, sx2, 29, C("kuro", 0), C("kuro", 3), C("steel", 4), C("kuro", 1), chamfer=False)
        # Flanged floor footplate + yellow/orange anchor bolts
        cv.rect(sx1 - 1, 26, sx2 + 1, 29, C("kuro", 0))
        cv.hline(sx1, sx2, 27, C("tile", 3))
        cv.px(sx1, 27, C("orange", 4))
        cv.px(sx2, 27, C("yellow", 4))

    # Heavy Armored Horizontal Conduit Pipe (x=1..46, y=11..23)
    # Clear 3/4 cylindrical top plane (y=12..15) + shadowed belly (y=19..22)
    pipe_rows = [
        (11, C("kuro", 0)),
        (12, C("steel", 4)),
        (13, C("steel", 6)),
        (14, C("coolwhite", 4)),
        (15, C("tile", 4)),
        (16, C("tile", 3)),
        (17, C("tile", 2)),
        (18, C("kuro", 3)),
        (19, C("kuro", 2)),
        (20, C("kuro", 1)),
        (21, C("tile", 2)),
        (22, C("kuro", 0)),
    ]
    for py, pcol in pipe_rows:
        cv.hline(2, 45, py, pcol)

    # Heavy Bolted End-Flanges (x=1..4 and x=43..46, y=9..24) + Reinforcing Collars
    for fx1, fx2 in ((1, 4), (43, 46)):
        cv.panel(fx1, 9, fx2, 24, C("kuro", 0), C("tile", 3), C("steel", 6), C("kuro", 2), chamfer=False)
        for ry in (11, 15, 19, 22):
            cv.px(fx1 + 2, ry, C("kuro", 1))
    for cx_ring in (7, 22, 40):
        cv.rect(cx_ring, 10, cx_ring + 1, 23, C("kuro", 0))
        cv.vline(cx_ring, 11, 15, C("steel", 5))
        cv.vline(cx_ring, 16, 22, C("kuro", 3))

    # --- Glowing Cyan Plasma Sight-Tube (x=9..21, y=12..21) ---
    cv.panel(9, 12, 21, 21, C("kuro", 0), C("glass", 2), C("steel", 5), C("kuro", 2), chamfer=False)
    sight_rows = [
        (13, C("glass", 4)),
        (14, C("glass", 6)),
        (15, C("white", 6)),
        (16, C("glass", 6)),
        (17, C("teal", 5)),
        (18, C("teal", 4)),
        (19, C("glass", 3)),
    ]
    for sy, scol in sight_rows:
        cv.hline(10, 20, sy, scol)
    # Plasma bubbles & specular glass streak
    cv.hline(11, 15, 13, C("white", 6))
    cv.px(12, 16, C("white", 6))
    cv.px(18, 15, C("teal", 5))
    cv.px(19, 17, C("glass", 6))
    # Protective steel cage ribs across sight-tube
    for gx in (13, 17):
        cv.vline(gx, 13, 20, C("kuro", 2))
        cv.px(gx, 14, C("steel", 5))

    # --- Twin Top Pressure Gauges Assembly (x=10..22, y=2..11) ---
    # Brass/steel manifold stems
    cv.rect(13, 8, 15, 11, C("orange", 3))
    cv.vline(13, 8, 11, C("yellow", 4))
    cv.rect(19, 8, 20, 11, C("steel", 4))
    # Left Main Pressure Gauge (x=10..16, y=2..8) — zero letters
    cv.panel(10, 2, 16, 8, C("kuro", 0), C("white", 6), C("steel", 5), C("kuro", 2), chamfer=True)
    cv.px(12, 4, C("green", 4))
    cv.px(14, 4, C("red", 4))
    cv.px(13, 5, C("kuro", 1))
    cv.px(14, 5, C("kuro", 1))
    # Right Secondary Gauge (x=17..22, y=3..8)
    cv.panel(17, 3, 22, 8, C("kuro", 0), C("coolwhite", 5), C("yellow", 4), C("orange", 3), chamfer=True)
    cv.px(19, 5, C("teal", 4))
    cv.px(20, 6, C("kuro", 1))

    # --- Central Manifold Housing & Red Manual Shutoff Wheel (x=24..39, y=4..25) ---
    # 3/4 Central Valve Block (visible top cap y=8..12 + front body y=13..24)
    cv.panel(24, 8, 39, 13, C("kuro", 0), C("tile", 4), C("steel", 6), C("tile", 3), chamfer=True)
    cv.panel(24, 13, 39, 24, C("kuro", 0), C("tile", 2), C("tile", 4), C("kuro", 2), chamfer=True)
    # Top pressure relief cap (x=29..34, y=4..8)
    cv.panel(29, 4, 34, 8, C("kuro", 0), C("steel", 4), C("steel", 6), C("kuro", 2), chamfer=False)
    cv.hline(30, 33, 6, C("orange", 4))

    # Cast shadow of shutoff wheel on valve block
    cv.ellipse_fill(32.5, 18.0, 6.2, 6.2, C("kuro", 0))

    # Circular Red Manual Shutoff Handwheel (cx=31.5, cy=17.0, r=6.2)
    wcx, wcy, wr = 31.5, 17.0, 6.2
    for y in range(10, 25):
        for x in range(25, 39):
            dx, dy = x - wcx, y - wcy
            dist = math.hypot(dx, dy)
            if dist <= wr:
                light = dx + dy
                if dist > 5.3:
                    cv.px(x, y, C("red", 0))
                elif dist >= 3.8:
                    # Outer red rim with directional shading
                    if light < -3.0:
                        cv.px(x, y, C("red", 5))
                    elif light < 0.5:
                        cv.px(x, y, C("red", 4))
                    elif light < 3.5:
                        cv.px(x, y, C("red", 3))
                    else:
                        cv.px(x, y, C("red", 1))
                elif dist <= 1.9:
                    # Central brass/steel stem nut
                    cv.px(x, y, C("yellow", 5) if light < 0 else C("orange", 3))
                elif abs(dx) <= 0.9 or abs(dy) <= 0.9:
                    # 4 sturdy cross-spokes
                    cv.px(x, y, C("red", 3) if light < 0 else C("red", 2))
    cv.px(31, 17, C("kuro", 1))

    out = OUT_DIR / "sf-ogv2-fusion-conduit-valve.png"
    cv.save(out)
    return out


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_quantum_teleport_pad,
        build_eva_suit_rack_duo,
        build_drone_charging_hive,
        build_plasma_armory_locker,
        build_holo_arcade_table,
        build_fusion_conduit_valve,
    ]
    all_ok = True
    for fn in builders:
        out_path = fn()
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({','.join(rep.errors)})"
        print(
            f"{rep.path.name:36s} {rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256} [{status}]"
        )
        if not rep.ok:
            all_ok = False
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
