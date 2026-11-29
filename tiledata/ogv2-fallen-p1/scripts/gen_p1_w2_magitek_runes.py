#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator for Fallen Star P1 (Wave 2: Magitek, Monoliths & Starmap).

Generates 6 1x RGBA PNG sprites strictly locked to harness/object-gen-v2/palettes/fable-city.json:
  1. fs-p1-magitek-engine.png  (48x48)
  2. fs-p1-control-console.png (32x32)
  3. fs-p1-gauge-panel.png     (16x32)
  4. fs-p1-rune-stone.png      (16x32)
  5. fs-p1-seal-stone.png      (16x32)
  6. fs-p1-wizard-starmap.png  (32x32)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "ogv2-fallen-p1" / "pieces"


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            hx_clean = hx.lstrip("#")
            r = int(hx_clean[0:2], 16)
            g = int(hx_clean[2:4], 16)
            b = int(hx_clean[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black found in palette ramp {name}"
            cols.append((r, g, b, 255))
            allowed_rgb.add((r, g, b))
        ramps[name] = cols
    return ramps, allowed_rgb


RAMPS, ALLOWED_RGB = load_palette(PALETTE_PATH)
T = (0, 0, 0, 0)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), T)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return T

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# ==============================================================================
# 1. fs-p1-magitek-engine.png (48x48)
# ==============================================================================
def build_magitek_engine() -> Image.Image:
    cv = Canvas(48, 48)

    # --- Rear cross-connecting copper steam manifold (y=7..10, x=11..36) ---
    cv.hline(11, 36, 7, C("kuro", 0))
    cv.hline(11, 24, 8, C("orange", 4))
    cv.hline(25, 36, 8, C("orange", 3))
    cv.hline(11, 36, 9, C("orange", 2))
    cv.hline(11, 36, 10, C("orange", 0))
    for rx in (14, 33):
        cv.vline(rx, 7, 10, C("yellow", 3))
        cv.px(rx, 8, C("yellow", 5))

    # --- 3/4 Top Boiler Deck (y=9..18, stepping out from x=3..44 to x=1..46) ---
    for y in range(9, 19):
        inset = 3 if y <= 10 else (2 if y <= 13 else 1)
        xL, xR = inset, 47 - inset
        cv.px(xL, y, C("kuro", 0))
        cv.px(xR, y, C("kuro", 0))
        for x in range(xL + 1, xR):
            if y == 9:
                cv.px(x, y, C("kuro", 0))
            elif y == 10:
                cv.px(x, y, C("steel", 4) if x < 24 else C("steel", 3))
            else:
                # Subtle 3/4 top-left to bottom-right steel deck gradient
                t = (x / 47.0) * 0.65 + ((y - 10) / 10.0) * 0.35
                if t < 0.32:
                    cv.px(x, y, C("steel", 4))
                elif t < 0.62:
                    cv.px(x, y, C("kuro", 5))
                else:
                    cv.px(x, y, C("kuro", 4))
        # Crisp left highlight bevel & right shadow bevel on deck
        if y >= 10:
            cv.px(xL + 1, y, C("steel", 5))
            cv.px(xR - 1, y, C("kuro", 2))

    # Deck armor plate seams & brass deck bolts
    for sx in (13, 34):
        cv.vline(sx, 11, 18, C("kuro", 2))
        cv.vline(sx + 1, 11, 18, C("steel", 4))
    for bx, by in ((3, 15), (3, 17), (11, 17), (36, 17), (44, 15), (44, 17)):
        cv.px(bx, by, C("yellow", 4))

    # Central top deck vent grate with subtle cyan aether glow rising from core
    cv.rect(16, 14, 31, 17, C("kuro", 1))
    cv.hline(16, 31, 14, C("kuro", 2))
    cv.hline(16, 31, 17, C("steel", 4))
    for gx in (18, 20, 22, 25, 27, 29):
        cv.px(gx, 15, C("kuro", 0))
        cv.px(gx, 16, C("glass", 4) if 20 <= gx <= 27 else C("glass", 2))
    cv.px(23, 15, C("teal", 3))
    cv.px(24, 16, C("glass", 5))

    # --- Twin Curved Copper/Brass Exhaust Stacks (Left x=3..12, Right x=35..44) ---
    def draw_curved_exhaust(is_left: bool) -> None:
        # Curved elbow profile: top mouth slightly outboard, curving inward to deck flange
        for y in range(2, 14):
            if is_left:
                if y <= 4:
                    x0, x1 = 3, 11
                elif y <= 7:
                    x0, x1 = 4, 11
                elif y <= 10:
                    x0, x1 = 5, 12
                else:
                    x0, x1 = 4, 13
            else:
                if y <= 4:
                    x0, x1 = 36, 44
                elif y <= 7:
                    x0, x1 = 36, 43
                elif y <= 10:
                    x0, x1 = 35, 42
                else:
                    x0, x1 = 34, 43

            if y == 2:
                # Top flared brass lip
                cv.px(x0 + 1, y, C("kuro", 0))
                cv.px(x1 - 1, y, C("kuro", 0))
                for x in range(x0 + 2, x1 - 1):
                    cv.px(x, y, C("yellow", 4) if x < (x0 + x1) // 2 else C("yellow", 2))
            elif y == 3:
                # Dark flue opening inside brass crown
                cv.px(x0, y, C("kuro", 0))
                cv.px(x0 + 1, y, C("yellow", 5))
                for x in range(x0 + 2, x1 - 1):
                    cv.px(x, y, C("kuro", 0))
                cv.px(x1 - 1, y, C("yellow", 2))
                cv.px(x1, y, C("kuro", 0))
            elif y == 4:
                # Front brass crown collar
                cv.px(x0, y, C("kuro", 0))
                for x in range(x0 + 1, x1):
                    rel = (x - (x0 + 1)) / max(1, (x1 - x0 - 2))
                    if rel < 0.35:
                        cv.px(x, y, C("yellow", 5))
                    elif rel < 0.7:
                        cv.px(x, y, C("yellow", 3))
                    else:
                        cv.px(x, y, C("yellow", 1))
                cv.px(x1, y, C("kuro", 0))
            elif y == 8:
                # Mid-pipe brass reinforcement ring
                cv.px(x0, y, C("kuro", 0))
                for x in range(x0 + 1, x1):
                    rel = (x - (x0 + 1)) / max(1, (x1 - x0 - 2))
                    cv.px(x, y, C("yellow", 5) if rel < 0.3 else (C("yellow", 3) if rel < 0.7 else C("yellow", 1)))
                cv.px(x1, y, C("kuro", 0))
            elif y >= 11:
                # Heavy bolted brass deck flange
                cv.px(x0, y, C("kuro", 0))
                for x in range(x0 + 1, x1):
                    rel = (x - (x0 + 1)) / max(1, (x1 - x0 - 2))
                    if y == 11:
                        cv.px(x, y, C("yellow", 4) if rel < 0.5 else C("yellow", 2))
                    elif y == 12:
                        cv.px(x, y, C("yellow", 3) if rel < 0.6 else C("yellow", 1))
                    else:
                        cv.px(x, y, C("kuro", 1))
                if y == 12:
                    cv.px(x0 + 2, y, C("yellow", 5))
                    cv.px((x0 + x1) // 2, y, C("kuro", 0))
                    cv.px(x1 - 2, y, C("yellow", 4))
                cv.px(x1, y, C("kuro", 0))
            else:
                # Cylindrical burnished copper pipe body (top-left lit on both pipes)
                cv.px(x0, y, C("kuro", 0))
                for x in range(x0 + 1, x1):
                    rel = (x - (x0 + 1)) / max(1, (x1 - x0 - 2))
                    if rel < 0.18:
                        cv.px(x, y, C("orange", 3))
                    elif rel < 0.42:
                        cv.px(x, y, C("orange", 5))
                    elif rel < 0.68:
                        cv.px(x, y, C("orange", 3))
                    elif rel < 0.86:
                        cv.px(x, y, C("orange", 1))
                    else:
                        cv.px(x, y, C("orange", 0))
                cv.px(x1, y, C("kuro", 0))

    draw_curved_exhaust(True)
    draw_curved_exhaust(False)

    # --- Brass Pressure Dome (x=15..22, y=4..13) ---
    cv.px(18, 4, C("kuro", 0))
    cv.px(19, 4, C("yellow", 4))
    cv.px(18, 5, C("yellow", 5))
    cv.px(19, 5, C("yellow", 2))
    dome_rows = [
        (6, 16, 21),
        (7, 15, 22),
        (8, 15, 22),
        (9, 15, 22),
        (10, 15, 22),
        (11, 15, 22),
    ]
    for y, dx0, dx1 in dome_rows:
        cv.px(dx0, y, C("kuro", 0))
        cv.px(dx1, y, C("kuro", 0))
        for x in range(dx0 + 1, dx1):
            rel_x = (x - 16.8) / 4.0
            rel_y = (y - 7.2) / 4.0
            d = math.hypot(rel_x, rel_y)
            if d < 0.45:
                cv.px(x, y, C("cream", 6))
            elif d < 0.85:
                cv.px(x, y, C("yellow", 5))
            elif d < 1.25:
                cv.px(x, y, C("yellow", 4))
            elif d < 1.65:
                cv.px(x, y, C("yellow", 3))
            else:
                cv.px(x, y, C("yellow", 1))
    # Dome bolted base ring
    cv.hline(14, 23, 12, C("yellow", 2))
    cv.px(14, 12, C("kuro", 0))
    cv.px(23, 12, C("kuro", 0))
    for rx in (16, 19, 21):
        cv.px(rx, 12, C("yellow", 5))
    cv.hline(15, 22, 13, C("kuro", 1))

    # --- Heavy Brass & Steel Cogwheel in Top Deck Slot (x=25..33, y=4..13) ---
    cv.rect(25, 11, 33, 13, C("kuro", 0))
    gcx, gcy = 29, 8
    for y in range(4, 13):
        for x in range(25, 34):
            dx, dy = x - gcx, y - gcy
            dist = math.hypot(dx, dy)
            if 2.3 <= dist <= 3.6:
                lit = (dx + dy) <= 0
                cv.px(x, y, C("yellow", 4) if lit else C("yellow", 2))
            elif 1.3 < dist < 2.3:
                cv.px(x, y, C("kuro", 1))
            elif dist <= 1.3:
                cv.px(x, y, C("steel", 5) if (dx <= 0 and dy <= 0) else C("steel", 2))
    cv.px(gcx, gcy, C("kuro", 0))
    # Crisp gear teeth around perimeter
    teeth = [
        (29, 4, C("yellow", 5)),
        (26, 5, C("yellow", 5)),
        (32, 5, C("yellow", 3)),
        (25, 8, C("yellow", 4)),
        (33, 8, C("yellow", 2)),
        (26, 11, C("yellow", 3)),
        (32, 11, C("yellow", 1)),
    ]
    for tx, ty, tcol in teeth:
        cv.px(tx, ty, tcol)
    for ox, oy in ((28, 4), (30, 4), (25, 7), (25, 9), (33, 7), (33, 9)):
        if cv.get(ox, oy) == T:
            cv.px(ox, oy, C("kuro", 0))

    # --- Heavy Overhanging Upper Cornice (y=19..21, x=0..47) ---
    cv.px(0, 19, C("kuro", 0))
    cv.px(47, 19, C("kuro", 0))
    for x in range(1, 47):
        if 14 <= x <= 33:
            cv.px(x, 19, C("yellow", 5) if x < 24 else C("yellow", 4))
        else:
            cv.px(x, 19, C("steel", 5) if x < 24 else C("steel", 4))
    cv.px(0, 20, C("kuro", 0))
    cv.px(47, 20, C("kuro", 0))
    for x in range(1, 47):
        if 14 <= x <= 33:
            cv.px(x, 20, C("yellow", 3) if x < 26 else C("yellow", 2))
        else:
            cv.px(x, 20, C("kuro", 3) if x < 24 else C("kuro", 2))
    for rx in range(3, 45, 4):
        cv.px(rx, 20, C("yellow", 5) if 14 <= rx <= 33 else C("steel", 5))
    cv.hline(1, 46, 21, C("kuro", 0))

    # --- Main Reactor Front Chassis (y=22..41, x=1..46) ---
    for y in range(22, 42):
        cv.px(1, y, C("kuro", 0))
        cv.px(46, y, C("kuro", 0))
        cv.px(2, y, C("steel", 4) if y < 34 else C("steel", 3))  # Left lit bevel
        cv.px(45, y, C("kuro", 1))  # Right shadow edge
        for x in range(3, 45):
            if x < 14:
                cv.px(x, y, C("kuro", 3) if (x + y) < 42 else C("kuro", 2))
            elif x > 33:
                cv.px(x, y, C("kuro", 2) if y < 32 else C("kuro", 1))
            else:
                cv.px(x, y, C("kuro", 2))

    # Horizontal armor seam across left & right bays
    cv.hline(3, 10, 32, C("kuro", 1))
    cv.hline(3, 10, 33, C("steel", 3))
    cv.hline(37, 44, 31, C("kuro", 0))
    cv.hline(37, 44, 32, C("kuro", 3))

    # Left bay recessed exhaust/intake vent louvers (two banks)
    for vy0, vy1 in ((24, 30), (35, 40)):
        cv.rect(4, vy0, 9, vy1, C("kuro", 1))
        for ly in range(vy0 + 1, vy1, 2):
            cv.hline(5, 8, ly, C("kuro", 0))
            cv.px(8, ly, C("glass", 2))  # Subtle internal reactor glow
            if ly + 1 < vy1:
                cv.hline(5, 8, ly + 1, C("steel", 3))
    for rx, ry in ((3, 23), (10, 23), (3, 31), (10, 31), (3, 41), (10, 41)):
        cv.px(rx, ry, C("steel", 5))

    # Right bay round pressure dial (x=38..43, y=24..29) + lower vent louvers (y=34..40)
    for dy in range(24, 30):
        for dx in range(38, 44):
            if (dx in (38, 43)) and (dy in (24, 29)):
                continue
            is_rim = dx in (38, 43) or dy in (24, 29)
            if is_rim:
                cv.px(dx, dy, C("yellow", 4) if (dx + dy) < 67 else C("yellow", 2))
            else:
                cv.px(dx, dy, C("cream", 6) if (dx + dy) < 67 else C("cream", 4))
    cv.px(40, 27, C("red", 2))
    cv.px(41, 26, C("red", 3))

    cv.rect(38, 34, 43, 40, C("kuro", 0))
    for ly in (35, 37, 39):
        cv.hline(39, 42, ly, C("kuro", 4))
        cv.px(39, ly - 1, C("glass", 2))
    for rx, ry in ((37, 23), (44, 23), (37, 41), (44, 41)):
        cv.px(rx, ry, C("steel", 4))

    # Vertical copper conduits flanking the core chamber (x=11..13 and x=34..36)
    for y in range(22, 42):
        # Left conduit
        cv.px(11, y, C("orange", 4))
        cv.px(12, y, C("orange", 5))
        cv.px(13, y, C("orange", 1))
        # Right conduit
        cv.px(34, y, C("orange", 3))
        cv.px(35, y, C("orange", 4))
        cv.px(36, y, C("orange", 0))
    for cy in (24, 31, 38):
        for cx0 in (11, 34):
            cv.hline(cx0, cx0 + 2, cy, C("yellow", 4))
            cv.px(cx0 + 1, cy, C("yellow", 5))
            cv.hline(cx0, cx0 + 2, cy + 1, C("yellow", 2))

    # --- Central Arched Aether Crystal Core Window (x=14..33, y=22..41) ---
    acx, acy = 23.5, 29.0
    for y in range(22, 42):
        for x in range(14, 34):
            # Arch equation for y <= 29, vertical jambs for y > 29
            if y <= 29:
                dx = (x - acx) / 9.8
                dy = (y - 29.0) / 7.5
                r = math.hypot(dx, dy)
                in_outer = r <= 1.03
                in_inner = r <= 0.80
            else:
                in_outer = 14 <= x <= 33
                in_inner = (16 <= x <= 31) and (y <= 39)

            if not in_outer:
                continue

            if not in_inner:
                # Heavy arched brass reactor bezel
                if y == 41:
                    cv.px(x, y, C("kuro", 0))
                elif y == 40:
                    cv.px(x, y, C("yellow", 4) if 18 <= x <= 29 else C("yellow", 3))
                else:
                    lit = (x - acx) + (y - 31) * 0.7
                    if lit < -4:
                        cv.px(x, y, C("yellow", 5))
                    elif lit < 2:
                        cv.px(x, y, C("yellow", 4))
                    elif lit < 7:
                        cv.px(x, y, C("yellow", 3))
                    else:
                        cv.px(x, y, C("yellow", 1))
            else:
                # Glowing sapphire/cyan aether crystal chamber interior
                dx_c = abs(x - 23.5)
                dy_c = abs(y - 31.5)
                # Diamond/hexagonal crystal distance
                c_dist = dx_c * 0.95 + dy_c * 0.58
                rad = math.hypot(x - 23.5, (y - 31.5) * 0.85)
                if c_dist <= 1.6:
                    cv.px(x, y, C("white", 6))
                elif c_dist <= 2.7:
                    cv.px(x, y, C("coolwhite", 5))
                elif c_dist <= 3.9:
                    cv.px(x, y, C("glass", 6) if (x < 24) else C("teal", 5))
                elif c_dist <= 5.1:
                    cv.px(x, y, C("teal", 4) if ((x + y) % 2 == 0) else C("glass", 5))
                elif rad <= 6.2:
                    cv.px(x, y, C("glass", 4))
                elif rad <= 7.5:
                    cv.px(x, y, C("glass", 3) if y > 28 else C("teal", 2))
                elif rad <= 8.6:
                    cv.px(x, y, C("blue", 2))
                else:
                    cv.px(x, y, C("glass", 1))

    # Top & bottom brass crystal emitter prongs inside chamber
    for px_x in (23, 24):
        cv.px(px_x, 24, C("yellow", 3))
        cv.px(px_x, 25, C("yellow", 5))
        cv.px(px_x, 38, C("yellow", 4))
        cv.px(px_x, 39, C("yellow", 2))

    # Floating cyan energy sparks inside outer chamber
    for sx, sy, scol in (
        (18, 28, C("glass", 6)),
        (29, 27, C("teal", 5)),
        (17, 35, C("teal", 5)),
        (30, 34, C("glass", 6)),
    ):
        cv.px(sx, sy, scol)

    # Rivets around the brass arch bezel
    for rx, ry in ((15, 30), (15, 36), (17, 25), (21, 23), (26, 23), (30, 25), (32, 30), (32, 36)):
        cv.px(rx, ry, C("cream", 6) if rx < 25 else C("yellow", 4))

    # Protective vertical & horizontal brass containment bars in front of the glowing core
    cv.hline(16, 31, 32, C("yellow", 3))
    cv.hline(20, 27, 32, C("yellow", 5))  # Lit brightly where crossing the crystal core!
    for bx in (19, 28):
        y_top = 25 if bx in (19, 28) else 24
        for by in range(y_top, 40):
            dist_mid = abs(by - 31.5)
            if dist_mid < 3.0:
                cv.px(bx, by, C("yellow", 5))
            elif dist_mid < 5.5:
                cv.px(bx, by, C("yellow", 4))
            else:
                cv.px(bx, by, C("yellow", 2))
            # Subtle dark containment shadow on adjacent glass pixel
            if by != 32 and bx + 1 <= 30:
                cv.px(bx + 1, by, C("glass", 2) if dist_mid > 3.5 else C("teal", 3))

    # --- Heavy Bolted Plinth Base & 3 Cast-Iron Feet (y=42..47, x=0..47) ---
    cv.px(0, 42, C("kuro", 0))
    cv.px(47, 42, C("kuro", 0))
    for x in range(1, 47):
        if 18 <= x <= 29:
            # Cyan core light spilling onto plinth ledge!
            cv.px(x, 42, C("glass", 5) if 21 <= x <= 26 else C("steel", 5))
        else:
            cv.px(x, 42, C("steel", 5) if x < 18 else C("steel", 3))

    for y in (43, 44):
        cv.px(0, y, C("kuro", 0))
        cv.px(47, y, C("kuro", 0))
        for x in range(1, 47):
            cv.px(x, y, C("kuro", 3) if (y == 43 and x < 28) else C("kuro", 2))
    for bx in (3, 9, 16, 21, 26, 31, 38, 44):
        cv.px(bx, 43, C("steel", 5))
        cv.px(bx, 44, C("kuro", 0))

    # Three sturdy bolted plinth feet: Left (1..12), Center (18..29), Right (35..46)
    feet = [(1, 12), (18, 29), (35, 46)]
    # Dark under-chassis shadow in gaps on y=45..46
    cv.rect(13, 45, 17, 46, C("kuro", 0))
    cv.rect(30, 45, 34, 46, C("kuro", 0))
    for fx0, fx1 in feet:
        for y in range(45, 48):
            cv.px(fx0, y, C("kuro", 0))
            cv.px(fx1, y, C("kuro", 0))
            for x in range(fx0 + 1, fx1):
                if y == 47:
                    cv.px(x, y, C("kuro", 0))
                elif y == 45:
                    cv.px(x, y, C("steel", 4) if x <= fx0 + 3 else C("kuro", 2))
                else:
                    cv.px(x, y, C("kuro", 2) if x <= fx0 + 4 else C("kuro", 1))
        cv.px(fx0 + 2, 46, C("yellow", 4))
        cv.px(fx1 - 2, 46, C("yellow", 3))

    return cv.im


# ==============================================================================
# 2. fs-p1-control-console.png (32x32)
# ==============================================================================
def build_control_console() -> Image.Image:
    cv = Canvas(32, 32)

    # --- Back Brass Instrument Hood (y=7..8, x=2..29) ---
    cv.hline(3, 28, 7, C("kuro", 0))
    cv.px(2, 8, C("kuro", 0))
    cv.px(29, 8, C("kuro", 0))
    for x in range(3, 29):
        cv.px(x, 8, C("yellow", 5) if x < 14 else (C("yellow", 4) if x < 22 else C("yellow", 2)))

    # --- Slanted 3/4 Brass-Trimmed Steel Control Desk (y=9..16) ---
    for y in range(9, 17):
        xL = 2 if y <= 11 else 1
        xR = 29 if y <= 11 else 30
        cv.px(xL, y, C("kuro", 0))
        cv.px(xR, y, C("kuro", 0))
        # Brass slanted side cheeks
        cv.px(xL + 1, y, C("yellow", 5) if y < 14 else C("yellow", 4))
        cv.px(xL + 2, y, C("yellow", 3))
        cv.px(xR - 2, y, C("yellow", 3) if y < 13 else C("yellow", 2))
        cv.px(xR - 1, y, C("yellow", 1))
        # Brushed steel slanted panel interior
        for x in range(xL + 3, xR - 2):
            t = (x / 31.0) * 0.6 + ((y - 9) / 8.0) * 0.4
            if t < 0.38:
                cv.px(x, y, C("steel", 3))
            elif t < 0.68:
                cv.px(x, y, C("kuro", 4))
            else:
                cv.px(x, y, C("kuro", 3))

    # Recessed dark lever quadrant plate (x=4..17, y=10..15)
    cv.rect(4, 10, 17, 15, C("kuro", 2))
    cv.hline(4, 17, 10, C("kuro", 1))
    cv.hline(4, 17, 15, C("steel", 4))

    # --- 3 Vertical Brass Control Levers with Red / Cream Knobs ---
    levers = [
        (6, 6, "red"),    # Lever 1 (left): forward throw, red knob
        (11, 4, "cream"), # Lever 2 (mid): high throw, cream knob
        (16, 5, "red"),   # Lever 3 (right): mid throw, red knob
    ]
    for lx, ky, ktype in levers:
        # Dark vertical guide slot on desk
        cv.vline(lx, 11, 14, C("kuro", 0))
        cv.px(lx - 1, 13, C("steel", 4))
        cv.px(lx + 1, 14, C("yellow", 3))
        # Vertical brass shaft rising from slot up to knob
        for sy in range(ky + 3, 14):
            cv.px(lx, sy, C("yellow", 4) if sy > ky + 4 else C("yellow", 5))
            if sy >= 9:
                cv.px(lx + 1, sy, C("kuro", 0))
        # Crisp 3x3 knob with dark silhouette cap
        cv.px(lx, ky - 1, C("kuro", 0))
        for dy in range(3):
            y = ky + dy
            cv.px(lx - 2, y, C("kuro", 0) if dy == 1 else cv.get(lx - 2, y))
            cv.px(lx + 2, y, C("kuro", 0) if dy == 1 else cv.get(lx + 2, y))
            for dx in (-1, 0, 1):
                x = lx + dx
                if ktype == "red":
                    if dx <= 0 and dy == 0:
                        cv.px(x, y, C("ee" if False else "red", 5))
                    elif dx + dy <= 0:
                        cv.px(x, y, C("red", 4))
                    elif dx + dy == 1:
                        cv.px(x, y, C("red", 3))
                    else:
                        cv.px(x, y, C("red", 1))
                else:
                    if dx <= 0 and dy == 0:
                        cv.px(x, y, C("white", 6))
                    elif dx + dy <= 0:
                        cv.px(x, y, C("cream", 6))
                    elif dx + dy == 1:
                        cv.px(x, y, C("cream", 4))
                    else:
                        cv.px(x, y, C("cream", 2))
        if ktype == "red":
            cv.px(lx - 1, ky, C("cream", 6))  # Specular glint

    # --- Glowing Cyan Indicator Crystal (x=19..23, y=6..11) ---
    cv.hline(19, 23, 11, C("yellow", 3))
    cv.px(20, 11, C("yellow", 5))
    cv.px(21, 6, C("kuro", 0))
    cv.px(20, 7, C("kuro", 0))
    cv.px(21, 7, C("glass", 6))
    cv.px(22, 7, C("kuro", 0))
    cv.px(19, 8, C("kuro", 0))
    cv.px(20, 8, C("glass", 6))
    cv.px(21, 8, C("white", 6))
    cv.px(22, 8, C("teal", 4))
    cv.px(23, 8, C("kuro", 0))
    cv.px(19, 9, C("glass", 2))
    cv.px(20, 9, C("teal", 5))
    cv.px(21, 9, C("coolwhite", 5))
    cv.px(22, 9, C("teal", 3))
    cv.px(23, 9, C("glass", 1))
    cv.hline(20, 22, 10, C("teal", 4))
    cv.px(21, 10, C("glass", 6))
    # Subtle cyan glow spill onto adjacent steel
    cv.px(20, 12, C("glass", 4))
    cv.px(21, 12, C("glass", 5))

    # --- 2 Small Circular Pressure Dials on Right Instrument Cluster ---
    def draw_mini_dial(cx: int, cy: int, needle_dx: int, needle_dy: int) -> None:
        # 5x5 circular brass-bezel dial
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                x, y = cx + dx, cy + dy
                if abs(dx) == 2 or abs(dy) == 2:
                    cv.px(x, y, C("yellow", 4) if (dx + dy) <= 0 else C("yellow", 2))
                else:
                    cv.px(x, y, C("cream", 6) if (dx + dy) <= 0 else C("cream", 5))
        cv.px(cx, cy, C("red", 2))
        cv.px(cx + needle_dx, cy + needle_dy, C("red", 3))

    draw_mini_dial(26, 10, 1, -1)
    draw_mini_dial(21, 14, -1, -1)
    # Indicator pips at bottom-right of desk
    cv.px(25, 14, C("teal", 5))
    cv.px(27, 14, C("orange", 4))
    cv.hline(25, 27, 15, C("kuro", 1))

    # --- Front Overhanging Brass Desk Bullnose Lip (y=17..19, x=0..31) ---
    cv.px(0, 17, C("kuro", 0))
    cv.px(31, 17, C("kuro", 0))
    for x in range(1, 31):
        if 20 <= x <= 22:
            cv.px(x, 17, C("cream", 6))
        else:
            cv.px(x, 17, C("yellow", 5) if x < 16 else C("yellow", 4))
    cv.px(0, 18, C("kuro", 0))
    cv.px(31, 18, C("kuro", 0))
    for x in range(1, 31):
        cv.px(x, 18, C("yellow", 3) if x < 18 else C("yellow", 2))
    for rx in (3, 9, 15, 21, 27):
        cv.px(rx, 18, C("yellow", 5) if rx < 18 else C("yellow", 4))
    cv.hline(1, 30, 19, C("kuro", 0))

    # --- Lower Riveted Steel Cabinet (y=20..29, x=1..30) ---
    for y in range(20, 29):
        cv.px(1, y, C("kuro", 0))
        cv.px(30, y, C("kuro", 0))
        cv.px(2, y, C("steel", 4))  # Lit left cabinet corner
        cv.px(29, y, C("kuro", 1))  # Shadowed right corner
        for x in range(3, 29):
            cv.px(x, y, C("kuro", 3) if x < 16 else C("kuro", 2))

    # Left bolted steel access hatch (x=4..15, y=21..28)
    cv.rect(4, 21, 15, 28, C("kuro", 1))
    cv.rect(5, 22, 14, 27, C("steel", 2))
    cv.hline(5, 14, 22, C("steel", 4))
    cv.vline(5, 22, 27, C("steel", 3))
    for rx, ry in ((6, 23), (13, 23), (6, 26), (13, 26)):
        cv.px(rx, ry, C("steel", 5))
    # Brass hatch handle
    cv.vline(12, 24, 25, C("yellow", 5))
    cv.vline(13, 24, 25, C("yellow", 2))

    # Center vertical copper conduit strip
    cv.vline(16, 20, 28, C("orange", 4))
    cv.vline(17, 20, 28, C("orange", 1))
    cv.hline(16, 17, 24, C("yellow", 4))

    # Right cabinet cooling vent louvers (x=19..27, y=21..28)
    cv.rect(19, 21, 27, 28, C("kuro", 0))
    for ly in (22, 24, 26):
        cv.hline(20, 26, ly, C("steel", 3))
        cv.px(21, ly + 1, C("glass", 3))
        cv.px(22, ly + 1, C("teal", 2))
    cv.hline(19, 27, 28, C("steel", 3))

    # --- Stepped Plinth Base & Corner Feet (y=29..31, x=1..30) ---
    cv.px(1, 29, C("kuro", 0))
    cv.px(30, 29, C("kuro", 0))
    for x in range(2, 30):
        cv.px(x, 29, C("steel", 4) if x < 16 else C("steel", 3))
    cv.hline(9, 22, 30, C("kuro", 0))  # Under-cabinet shadow arch
    for fx0, fx1 in ((1, 8), (23, 30)):
        cv.px(fx0, 30, C("kuro", 0))
        cv.px(fx1, 30, C("kuro", 0))
        for x in range(fx0 + 1, fx1):
            cv.px(x, 30, C("kuro", 2) if x <= fx0 + 3 else C("kuro", 1))
        cv.px(fx0 + 2, 30, C("yellow", 4))
        cv.hline(fx0, fx1, 31, C("kuro", 0))

    return cv.im


# ==============================================================================
# 3. fs-p1-gauge-panel.png (16x32) — Hung cleanly on upper wall y=2..21
# ==============================================================================
def build_gauge_panel() -> Image.Image:
    cv = Canvas(16, 32)

    # --- Upper Copper Pipe Stubs entering from wall/ceiling (y=2..4) ---
    for px0 in (3, 10):
        cv.vline(px0, 2, 4, C("kuro", 0))
        cv.vline(px0 + 1, 2, 3, C("orange", 4))
        cv.vline(px0 + 2, 2, 3, C("orange", 2))
        cv.vline(px0 + 3, 2, 4, C("kuro", 0))
        # Brass hex union nut at y=4
        cv.px(px0 + 1, 4, C("yellow", 5))
        cv.px(px0 + 2, 4, C("yellow", 3))

    # --- Chamfered Riveted Cast-Iron Backing Board (x=1..14, y=4..18) ---
    for y in range(4, 19):
        for x in range(1, 15):
            # Chamfered octagonal corners
            if (x in (1, 14)) and (y in (4, 18)):
                continue
            is_edge = (
                (y == 4 and 2 <= x <= 13)
                or (y == 18 and 2 <= x <= 13)
                or (x == 1 and 5 <= y <= 17)
                or (x == 14 and 5 <= y <= 17)
            )
            if is_edge:
                if cv.get(x, y) == T:
                    cv.px(x, y, C("kuro", 0))
            else:
                if y == 5 or x == 2:
                    cv.px(x, y, C("steel", 3) if (x + y) < 15 else C("kuro", 4))
                elif y == 17 or x == 13:
                    cv.px(x, y, C("kuro", 1))
                else:
                    cv.px(x, y, C("kuro", 2) if x < 8 else C("kuro", 1))

    # 4 corner cast-iron rivets
    for rx, ry in ((2, 5), (13, 5), (2, 17), (13, 17)):
        cv.px(rx, ry, C("steel", 5))

    # --- Central Vertical Copper Manifold Spine (x=7..8, y=5..18) ---
    # Separates the two gauges mechanically so they never merge into "eyes"!
    cv.vline(7, 5, 18, C("orange", 4))
    cv.vline(8, 5, 18, C("orange", 2))

    # --- 2 Crisp Staggered 5x5 Round Cream Brass-Bezel Dial Gauges ---
    def draw_pressure_gauge(cx: int, cy: int, ndx: int, ndy: int) -> None:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                x, y = cx + dx, cy + dy
                if abs(dx) == 2 or abs(dy) == 2:
                    if dx + dy <= -1:
                        cv.px(x, y, C("yellow", 5))
                    elif dx + dy <= 1:
                        cv.px(x, y, C("yellow", 3))
                    else:
                        cv.px(x, y, C("yellow", 1))
                else:
                    cv.px(x, y, C("cream", 6) if (dx + dy) <= 0 else C("cream", 5))
        # Subtle scale tick & crisp red needle
        cv.px(cx - ndx, cy + 1, C("cream", 2))
        cv.px(cx, cy, C("red", 2))
        cv.px(cx + ndx, cy + ndy, C("red", 3))

    # Left gauge at y=6..10, Right gauge staggered 1px lower at y=7..11
    draw_pressure_gauge(4, 8, -1, -1)
    draw_pressure_gauge(11, 9, 1, -1)

    # Horizontal brass T-manifold connecting gauges into central spine (y=12)
    cv.hline(4, 11, 12, C("orange", 3))
    cv.px(4, 11, C("yellow", 3))
    cv.px(7, 12, C("yellow", 5))
    cv.px(8, 12, C("yellow", 3))

    # --- Tiny Red Turn-Valve Handwheel Below (center (7, 15), 5x5 spoked wheel) ---
    vcx, vcy = 7, 15
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            x, y = vcx + dx, vcy + dy
            if abs(dx) == 2 or abs(dy) == 2:
                cv.px(x, y, C("red", 5) if (dx + dy) <= -1 else (C("red", 3) if (dx + dy) <= 1 else C("red", 1)))
            elif abs(dx) == 1 and abs(dy) == 1:
                cv.px(x, y, C("kuro", 0))  # Open wheel gaps between spokes
            else:
                cv.px(x, y, C("red", 3))
    cv.px(vcx, vcy, C("yellow", 5))  # Brass center nut

    # Small side brass bleeder valve on right (x=11..12, y=14..15)
    cv.px(11, 14, C("yellow", 4))
    cv.px(12, 14, C("yellow", 2))
    cv.px(11, 15, C("orange", 2))

    # --- Bottom Copper Pipe Stubs (y=18..21; y=22..31 stays 100% transparent) ---
    cv.px(6, 18, C("yellow", 4))
    cv.px(7, 18, C("yellow", 5))
    cv.px(8, 18, C("yellow", 3))
    cv.px(9, 18, C("kuro", 0))
    for y in (19, 20):
        cv.px(6, y, C("kuro", 0))
        cv.px(7, y, C("orange", 4))
        cv.px(8, y, C("orange", 2))
        cv.px(9, y, C("kuro", 0))
    cv.hline(6, 9, 21, C("kuro", 0))

    # Left auxiliary copper drain stub (x=3..5, y=18..20)
    cv.px(3, 18, C("kuro", 0))
    cv.px(4, 18, C("yellow", 4))
    cv.px(5, 18, C("kuro", 0))
    cv.px(3, 19, C("kuro", 0))
    cv.px(4, 19, C("orange", 3))
    cv.px(5, 19, C("kuro", 0))
    cv.hline(3, 5, 20, C("kuro", 0))

    return cv.im


# ==============================================================================
# 4. fs-p1-rune-stone.png (16x32)
# ==============================================================================
def build_rune_stone() -> Image.Image:
    cv = Canvas(16, 32)

    # --- Bevelled 3/4 Pyramidion Cap (y=1..7) ---
    cv.hline(7, 8, 1, C("kuro", 1))
    pyr = [
        (2, 6, 9),
        (3, 5, 10),
        (4, 4, 11),
        (5, 3, 12),
        (6, 3, 12),
    ]
    for y, x0, x1 in pyr:
        cv.px(x0, y, C("kuro", 0))
        cv.px(x1, y, C("kuro", 0))
        for x in range(x0 + 1, x1):
            if x == x0 + 1:
                cv.px(x, y, C("ibushi", 7) if y <= 4 else C("ibushi", 6))
            elif x <= 8:
                cv.px(x, y, C("ibushi", 6) if y == 6 else C("kawara", 5))
            elif x == 9:
                cv.px(x, y, C("kawara", 4))
            else:
                # 3/4 right pyramid slope in shadow
                cv.px(x, y, C("kawara", 2) if x == 10 else C("kuro", 2))

    # Carved neck collar groove at y=7
    cv.px(3, 7, C("kuro", 0))
    cv.px(4, 7, C("kuro", 3))
    cv.hline(5, 9, 7, C("kuro", 1))
    cv.px(7, 7, C("teal", 1))
    cv.hline(10, 11, 7, C("kuro", 1))
    cv.px(12, 7, C("kuro", 0))

    # --- Tapered 3/4 Carved Granite/Slate Shaft (y=8..24) ---
    for y in range(8, 25):
        upper = y <= 15
        x0 = 3 if upper else 2
        x1 = 12 if upper else 13
        # Weathered chipped notch on upper-right edge at y=11..12
        if y in (11, 12):
            x1 = 11
        cv.px(x0, y, C("kuro", 0))
        cv.px(x1, y, C("kuro", 0))

        # Lit left granite bevel (broken by small weathered crack at y=13)
        cv.px(x0 + 1, y, C("kuro", 2) if y == 13 else (C("ibushi", 7) if y in (8, 16) else C("ibushi", 6)))

        # Front carved face (x=x0+2 .. 9) & 3/4 right side plane (x=10 .. x1-1)
        for x in range(x0 + 2, x1):
            if x <= 9:
                base_col = C("kawara", 4) if (y < 14 and x <= 6) else C("kawara", 3)
                cv.px(x, y, base_col)
            else:
                cv.px(x, y, C("kawara", 2) if x == 10 else C("kuro", 2))

    # Crisp light-catch below upper-right weathered chip & lower hairline stone crack
    cv.px(10, 13, C("ibushi", 5))
    cv.px(4, 20, C("kuro", 2))
    cv.px(5, 21, C("kuro", 2))
    cv.px(4, 21, C("ibushi", 5))

    # --- Deeply Carved Vivid Cyan-Teal Glowing Runes (y=9..23) ---
    # First carve recessed dark rune channels & crisp bottom-right stone edge catches
    rune_recess = [
        # Rune 1 recess
        (7, 8), (6, 9), (8, 9), (5, 10), (9, 10), (6, 11), (8, 11), (6, 13), (7, 13),
        # Rune 2 recess
        (6, 14), (8, 14), (5, 16), (9, 16), (6, 17), (8, 17), (6, 19),
        # Rune 3 recess
        (5, 20), (8, 20), (6, 21), (8, 22), (6, 23), (7, 24),
    ]
    for rx, ry in rune_recess:
        cv.px(rx, ry, C("teal", 0))

    # Crisp light-colored edge catches on carved granite lips
    edge_catches = [
        (8, 12, C("ibushi", 6)),
        (9, 11, C("glass", 5)),
        (8, 18, C("ibushi", 6)),
        (9, 15, C("glass", 5)),
        (8, 21, C("ibushi", 6)),
        (8, 23, C("glass", 5)),
    ]
    for ex, ey, ecol in edge_catches:
        cv.px(ex, ey, ecol)

    # Vivid glowing rune strokes (glass / teal / coolwhite)
    rune_glow = [
        # Rune 1: Astral Eye / Diamond (y=9..12)
        (7, 9, C("teal", 5)),
        (6, 10, C("glass", 6)),
        (7, 10, C("coolwhite", 5)),
        (8, 10, C("teal", 4)),
        (5, 11, C("teal", 3)),
        (7, 11, C("glass", 6)),
        (7, 12, C("teal", 5)),
        # Rune 2: Bound Arcane Trident/Cross (y=14..18)
        (7, 14, C("glass", 5)),
        (5, 15, C("teal", 4)),
        (7, 15, C("glass", 6)),
        (6, 16, C("teal", 5)),
        (7, 16, C("coolwhite", 5)),
        (8, 16, C("teal", 4)),
        (7, 17, C("glass", 6)),
        (6, 18, C("teal", 3)),
        (7, 18, C("teal", 5)),
        # Rune 3: Fallen-Star Chevron & Core (y=20..23)
        (6, 20, C("teal", 4)),
        (7, 20, C("glass", 6)),
        (5, 21, C("teal", 3)),
        (7, 21, C("teal", 5)),
        (6, 22, C("teal", 4)),
        (7, 22, C("coolwhite", 5)),
        (7, 23, C("glass", 6)),
    ]
    for gx, gy, gcol in rune_glow:
        cv.px(gx, gy, gcol)

    # --- Stepped Stone Base & Ruin Moss (y=25..31, x=1..14) ---
    # Upper pedestal step (y=25..27, x=2..13)
    for y in range(25, 28):
        cv.px(2, y, C("kuro", 0))
        cv.px(13, y, C("kuro", 0))
        for x in range(3, 13):
            if y == 25:
                if 6 <= x <= 8:
                    cv.px(x, y, C("glass", 5) if x == 7 else C("teal", 3))  # Cyan rune glow spill!
                elif x <= 5:
                    cv.px(x, y, C("ibushi", 6))
                elif x <= 9:
                    cv.px(x, y, C("ibushi", 5))
                else:
                    cv.px(x, y, C("kawara", 3))
            else:
                cv.px(x, y, C("ibushi", 4) if x <= 5 else (C("kawara", 3) if x <= 9 else C("kuro", 2)))

    # Lower wider pedestal step (y=28..31, x=1..14)
    for y in range(28, 32):
        cv.px(1, y, C("kuro", 0))
        cv.px(14, y, C("kuro", 0))
        for x in range(2, 14):
            if y == 31:
                cv.px(x, y, C("kuro", 0))
            elif y == 28:
                cv.px(x, y, C("ibushi", 6) if x <= 6 else (C("ibushi", 4) if x <= 10 else C("kawara", 2)))
            else:
                if x == 8:
                    cv.px(x, y, C("kuro", 1))  # Block mortar joint
                elif x < 8:
                    cv.px(x, y, C("ibushi", 4) if y == 29 else C("flagstone", 3))
                elif x <= 10:
                    cv.px(x, y, C("kawara", 3) if y == 29 else C("flagstone", 2))
                else:
                    cv.px(x, y, C("kuro", 2) if y == 29 else C("kuro", 1))

    # Organic ruin moss creeping on stepped stone base
    moss_pixels = [
        (3, 25, C("moss", 4)),
        (4, 25, C("moss", 3)),
        (3, 26, C("moss", 3)),
        (4, 26, C("moss", 2)),
        (5, 26, C("moss", 1)),
        (3, 27, C("moss", 2)),
        (2, 28, C("moss", 4)),
        (3, 28, C("moss", 3)),
        (4, 28, C("moss", 2)),
        (2, 29, C("moss", 2)),
        (3, 29, C("moss", 1)),
        (10, 28, C("moss", 3)),
        (11, 28, C("moss", 2)),
        (11, 29, C("moss", 1)),
    ]
    for mx, my, mcol in moss_pixels:
        cv.px(mx, my, mcol)

    return cv.im


# ==============================================================================
# 5. fs-p1-seal-stone.png (16x32)
# ==============================================================================
def build_seal_stone() -> Image.Image:
    cv = Canvas(16, 32)

    # --- Stepped / Arched Polished Obsidian Stele Crown (y=3..7, x=2..13) ---
    crown_rows = [
        (3, 5, 10),
        (4, 3, 12),
        (5, 2, 13),
        (6, 2, 13),
        (7, 2, 13),
    ]
    for y, x0, x1 in crown_rows:
        cv.px(x0, y, C("kuro", 0))
        cv.px(x1, y, C("kuro", 0))
        for x in range(x0 + 1, x1):
            if y == 3:
                cv.px(x, y, C("kawara", 6) if x <= 7 else C("kawara", 4))
            elif y == 4:
                cv.px(x, y, C("steel", 5) if x <= 6 else (C("kawara", 4) if x <= 9 else C("kuro", 2)))
            elif y == 5:
                cv.px(x, y, C("kawara", 5) if x == 3 else (C("kuro", 3) if x <= 10 else C("kuro", 1)))
            else:
                if x == 3:
                    cv.px(x, y, C("kuro", 4))
                elif x <= 10:
                    cv.px(x, y, C("navy", 0) if y == 7 else C("kuro", 2))
                else:
                    cv.px(x, y, C("kuro", 1))

    # --- Upper & Lower Golden Brass Collar Bands (y=8 and y=24) ---
    for by in (8, 24):
        cv.px(2, by, C("kuro", 0))
        cv.px(3, by, C("yellow", 5))
        cv.px(4, by, C("yellow", 5))
        cv.px(5, by, C("yellow", 4))
        cv.px(6, by, C("yellow", 4))
        cv.px(7, by, C("yellow", 3))
        cv.px(8, by, C("yellow", 3))
        cv.px(9, by, C("yellow", 2))
        cv.px(10, by, C("yellow", 2))
        cv.px(11, by, C("yellow", 1))
        cv.px(12, by, C("yellow", 0))
        cv.px(13, by, C("kuro", 0))

    # --- Framed Polished Dark Slate / Obsidian Pillar Body (y=9..23, x=2..13) ---
    # Front sunken face is x=4..10 (7px odd width centered on x=7!), 3/4 right side is x=11..12
    for y in range(9, 24):
        cv.px(2, y, C("kuro", 0))
        # Left carved obsidian bevel with sleek specular sheen at y=10..13
        cv.px(3, y, C("kawara", 5) if 10 <= y <= 13 else C("kuro", 4))
        for x in range(4, 11):
            cv.px(x, y, C("navy", 0) if ((x + y) % 3 != 0) else C("kuro", 1))
        # 3/4 right side bevel + shadow
        cv.px(11, y, C("kuro", 2) if y < 16 else C("kuro", 1))
        cv.px(12, y, C("kuro", 1) if y < 13 else C("kuro", 0))
        cv.px(13, y, C("kuro", 0))

    # --- Inset Golden Brass Astral Star-Disc Emblem (7x7 at x=4..10, y=10..16, center (7,13)) ---
    scx, scy = 7, 13
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) == 3 and abs(dy) >= 2:
                continue
            if abs(dy) == 3 and abs(dx) >= 2:
                continue
            x, y = scx + dx, scy + dy
            is_ring = (
                (abs(dx) == 3 and abs(dy) <= 1)
                or (abs(dy) == 3 and abs(dx) <= 1)
                or (abs(dx) == 2 and abs(dy) == 2)
            )
            if is_ring:
                cv.px(x, y, C("yellow", 4) if (dx + dy) <= -1 else (C("yellow", 3) if (dx + dy) <= 1 else C("yellow", 1)))
            else:
                cv.px(x, y, C("navy", 1))

    # Radiant 4-pointed golden astral star inside the medallion
    cv.px(7, 13, C("cream", 6))
    for rx, ry, rcol in (
        (7, 11, C("yellow", 5)),
        (7, 12, C("yellow", 5)),
        (7, 14, C("yellow", 4)),
        (7, 15, C("yellow", 3)),
        (5, 13, C("yellow", 5)),
        (6, 13, C("yellow", 5)),
        (8, 13, C("yellow", 4)),
        (9, 13, C("yellow", 3)),
        (6, 12, C("yellow", 3)),
        (8, 14, C("yellow", 2)),
    ):
        cv.px(rx, ry, rcol)

    # --- Engraved Sacred Geometric Linework Below (y=18..23, x=4..10) ---
    cv.hline(5, 9, 18, C("yellow", 2))
    cv.px(7, 18, C("yellow", 4))
    # Flanking engraved vertical channels
    cv.vline(4, 19, 22, C("kuro", 2))
    cv.vline(10, 19, 22, C("kuro", 2))
    # Sacred diamond & meridian seal
    geom = [
        (7, 19, C("yellow", 3)),
        (6, 20, C("yellow", 3)),
        (7, 20, C("kawara", 3)),
        (8, 20, C("yellow", 2)),
        (5, 21, C("yellow", 3)),
        (6, 21, C("navy", 2)),
        (7, 21, C("yellow", 5)),
        (8, 21, C("navy", 2)),
        (9, 21, C("yellow", 2)),
        (6, 22, C("yellow", 2)),
        (7, 22, C("kawara", 3)),
        (8, 22, C("yellow", 1)),
        (7, 23, C("yellow", 3)),
    ]
    for gx, gy, gcol in geom:
        cv.px(gx, gy, gcol)

    # --- Stepped Stone Pedestal Base (y=25..31, x=1..14) ---
    for y in range(25, 28):
        cv.px(2, y, C("kuro", 0))
        cv.px(13, y, C("kuro", 0))
        for x in range(3, 13):
            if y == 25:
                cv.px(x, y, C("kawara", 5) if x <= 6 else (C("kuro", 4) if x <= 10 else C("kuro", 2)))
            else:
                cv.px(x, y, C("kuro", 3) if x <= 6 else (C("kuro", 2) if x <= 10 else C("kuro", 1)))

    for y in range(28, 32):
        cv.px(1, y, C("kuro", 0))
        cv.px(14, y, C("kuro", 0))
        for x in range(2, 14):
            if y == 31:
                cv.px(x, y, C("kuro", 0))
            elif y == 28:
                cv.px(x, y, C("kawara", 5) if x <= 6 else (C("kuro", 4) if x <= 10 else C("kuro", 2)))
            else:
                if x == 7:
                    cv.px(x, y, C("yellow", 3) if y == 29 else C("yellow", 2))  # Brass keystone inlay
                elif x < 7:
                    cv.px(x, y, C("kuro", 3) if y == 29 else C("kuro", 2))
                elif x <= 10:
                    cv.px(x, y, C("kuro", 2))
                else:
                    cv.px(x, y, C("kuro", 1))

    return cv.im


# ==============================================================================
# 6. fs-p1-wizard-starmap.png (32x32)
# ==============================================================================
def build_wizard_starmap() -> Image.Image:
    cv = Canvas(32, 32)

    # --- Top Hanging Brass Rings & Ornate Carved Darkwood/Brass Pediment (y=5..7) ---
    for rx in (5, 25):
        cv.hline(rx, rx + 1, 6, C("kuro", 0))
        cv.px(rx, 7, C("yellow", 5))
        cv.px(rx + 1, 7, C("yellow", 2))

    # Central Sky-Tower astral crest pediment (x=11..20, y=5..7)
    cv.hline(13, 18, 5, C("darkwood", 0))
    cv.hline(11, 20, 6, C("darkwood", 0))
    cv.hline(13, 18, 6, C("wood", 4))
    cv.hline(10, 21, 7, C("darkwood", 3))
    cv.px(10, 7, C("darkwood", 0))
    cv.px(21, 7, C("darkwood", 0))
    # Golden sunburst boss in pediment
    cv.px(15, 6, C("cream", 6))
    cv.px(16, 6, C("yellow", 5))
    cv.px(14, 7, C("yellow", 4))
    cv.px(15, 7, C("yellow", 5))
    cv.px(16, 7, C("yellow", 4))
    cv.px(17, 7, C("yellow", 3))

    # --- Rich Carved Darkwood & Brass Outer Frame (x=0..31, y=8..30) ---
    # 3/4 overhanging carved darkwood cornice (y=8..10)
    cv.hline(0, 31, 8, C("darkwood", 0))
    cv.hline(1, 22, 8, C("wood", 5))
    cv.hline(23, 30, 8, C("wood", 3))
    cv.px(0, 8, C("darkwood", 0))
    cv.px(31, 8, C("darkwood", 0))

    cv.px(0, 9, C("darkwood", 0))
    cv.px(31, 9, C("darkwood", 0))
    for x in range(1, 31):
        cv.px(x, 9, C("wood", 4) if x < 18 else C("darkwood", 5))

    # Inner brass sight-edge bezel & side/bottom darkwood frame moldings (y=10..30)
    for y in range(10, 31):
        cv.px(0, y, C("darkwood", 0))
        cv.px(31, y, C("darkwood", 0))
        if y == 10:
            cv.px(1, y, C("wood", 4))
            cv.hline(2, 29, y, C("yellow", 3))
            cv.hline(4, 18, y, C("yellow", 4))
            cv.px(30, y, C("darkwood", 3))
        elif y == 28:
            cv.px(1, y, C("wood", 4))
            cv.hline(2, 29, y, C("yellow", 3))
            cv.hline(20, 29, y, C("yellow", 2))
            cv.px(30, y, C("darkwood", 2))
        elif y == 29:
            for x in range(1, 31):
                cv.px(x, y, C("wood", 3) if x < 16 else C("darkwood", 4))
            # Central brass title plaque on bottom frame rail
            cv.hline(13, 18, 29, C("yellow", 4))
            cv.px(18, 29, C("yellow", 2))
        elif y == 30:
            cv.hline(1, 30, y, C("darkwood", 1))
        else:
            # Side carved wood pillars + inner 1px brass sight edge
            cv.px(1, y, C("wood", 4) if y < 22 else C("wood", 3))
            cv.px(2, y, C("yellow", 3) if y < 20 else C("yellow", 2))
            cv.px(29, y, C("yellow", 2) if y < 18 else C("yellow", 1))
            cv.px(30, y, C("darkwood", 3) if y < 20 else C("darkwood", 2))

    # Ornate brass corner gusset brackets on all 4 corners
    corners = [
        (1, 9, True), (2, 9, True), (3, 10, True), (2, 11, True),
        (29, 9, False), (30, 9, False), (28, 10, False), (29, 11, False),
        (1, 29, True), (2, 29, True), (2, 27, True), (3, 28, True),
        (29, 29, False), (30, 29, False), (29, 27, False), (28, 28, False),
    ]
    for cx, cy, bright in corners:
        cv.px(cx, cy, C("yellow", 5) if bright else C("yellow", 3))

    # Subtle 1px wall drop shadow under bottom rail (y=31, x=2..29)
    cv.hline(2, 29, 31, C("kuro", 0))

    # --- Deep Midnight-Navy & Tile Celestial Map Field (x=3..28, y=11..27) ---
    for y in range(11, 28):
        for x in range(3, 29):
            # Top & left 1px frame overhang shadow
            if y == 11 or x == 3:
                cv.px(x, y, C("navy", 0))
                continue
            # Diagonal Milky-Way / celestial nebula band from bottom-left (6,25) to top-right (25,13)
            band_d = abs((x - 15.5) * 0.55 + (y - 19.0) * 0.85)
            radial = math.hypot((x - 15.5) / 12.5, (y - 19.0) / 8.5)
            if radial > 0.92:
                cv.px(x, y, C("navy", 0))
            elif band_d < 1.6:
                cv.px(x, y, C("tile", 1) if ((x + y) % 2 == 0) else C("navy", 2))
            elif band_d < 3.2:
                cv.px(x, y, C("navy", 2) if ((x * 3 + y) % 4 == 0) else C("navy", 1))
            else:
                cv.px(x, y, C("navy", 1) if ((x + y) % 3 != 0) else C("tile", 0))

    # --- Golden Armillary Orbit Rings (drawn cleanly over sky field) ---
    ocx, ocy = 16.0, 19.0
    # Outer elliptical ecliptic ring (rx=9.2, ry=6.2)
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        ox = round(ocx + 9.2 * math.cos(rad))
        oy = round(ocy + 6.1 * math.sin(rad))
        if 4 <= ox <= 27 and 12 <= oy <= 26:
            lit = math.cos(rad + 0.8) > 0.2
            cv.px(ox, oy, C("yellow", 3) if lit else C("yellow", 1))

    # Tilted inner armillary meridian ring
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        ux = 5.5 * math.cos(rad)
        uy = 3.2 * math.sin(rad)
        # Rotate by -28 degrees
        rx_f = ocx + ux * 0.88 - uy * 0.47
        ry_f = ocy + ux * 0.47 + uy * 0.88
        ox, oy = round(rx_f), round(ry_f)
        if 4 <= ox <= 27 and 12 <= oy <= 26:
            cv.px(ox, oy, C("yellow", 2) if (ox + oy) % 2 == 0 else C("tile", 2))

    # --- Delicate Golden Constellation Lines ---
    # Constellation A: Sky Crown / Fallen Star (upper-center to right)
    constellation_segments = [
        (16, 14, 20, 16),
        (20, 16, 24, 14),
        (20, 16, 22, 21),
        (22, 21, 17, 22),
        (17, 22, 13, 18),
        (13, 18, 16, 14),
        # Constellation B: Southern Lyre (lower-left)
        (6, 22, 10, 20),
        (10, 20, 11, 24),
        (11, 24, 7, 25),
    ]
    for x0, y0, x1, y1 in constellation_segments:
        cv.line(x0, y0, x1, y1, C("cream", 2))

    # --- Crisp Golden-Cream Crescent Moon (upper-left x=6..9, y=13..17) ---
    # Soft moon halo
    for hx, hy in ((5, 14), (5, 15), (6, 12), (6, 18)):
        cv.px(hx, hy, C("tile", 2))
    # Carve dark sky inside moon's concave shadow
    for mx, my in ((8, 14), (8, 15), (8, 16), (9, 15)):
        cv.px(mx, my, C("navy", 1))
    # Luminous crescent arc
    moon_px = [
        (7, 13, C("cream", 6)),
        (8, 13, C("yellow", 5)),
        (6, 14, C("white", 6)),
        (7, 14, C("cream", 5)),
        (6, 15, C("cream", 6)),
        (7, 15, C("yellow", 5)),
        (6, 16, C("cream", 6)),
        (7, 16, C("cream", 4)),
        (7, 17, C("cream", 5)),
        (8, 17, C("yellow", 4)),
    ]
    for mx, my, mcol in moon_px:
        cv.px(mx, my, mcol)

    # --- Bright Cream / White Constellation & Field Stars ---
    # Major North/Zenith Pole Star at (16, 14) with 4-point sparkle
    cv.px(16, 13, C("glass", 6))
    cv.px(16, 15, C("glass", 6))
    cv.px(15, 14, C("coolwhite", 5))
    cv.px(17, 14, C("coolwhite", 5))
    cv.px(16, 14, C("white", 6))

    # Secondary radiant cross star at (24, 14)
    cv.px(24, 13, C("yellow", 4))
    cv.px(23, 14, C("yellow", 4))
    cv.px(25, 14, C("yellow", 4))
    cv.px(24, 15, C("yellow", 4))
    cv.px(24, 14, C("white", 6))

    stars = [
        # Constellation vertices
        (20, 16, C("cream", 6)),
        (22, 21, C("white", 6)),
        (17, 22, C("cream", 6)),
        (13, 18, C("yellow", 5)),
        (6, 22, C("cream", 6)),
        (10, 20, C("white", 6)),
        (11, 24, C("cream", 5)),
        (7, 25, C("yellow", 5)),
        # Crisp background field stars
        (12, 13, C("coolwhite", 4)),
        (26, 18, C("cream", 5)),
        (26, 24, C("white", 6)),
        (5, 19, C("tile", 5)),
        (19, 25, C("coolwhite", 5)),
        (21, 12, C("tile", 6)),
        (15, 25, C("tile", 5)),
        (25, 21, C("glass", 5)),
    ]
    for sx, sy, scol in stars:
        cv.px(sx, sy, scol)

    return cv.im


# ==============================================================================
# Verification & Main Entry
# ==============================================================================
def verify_image(name: str, im: Image.Image, expected_size: tuple[int, int]) -> dict[str, int]:
    assert im.mode == "RGBA", f"{name}: mode {im.mode} != RGBA"
    assert im.size == expected_size, f"{name}: size {im.size} != {expected_size}"

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0
    used_colors: set[tuple[int, int, int]] = set()

    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                alpha_violations += 1
            if a > 0:
                opaque_pixels += 1
                used_colors.add((r, g, b))
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in ALLOWED_RGB:
                    palette_violations += 1

    assert palette_violations == 0, f"{name}: palette_violations={palette_violations}"
    assert alpha_violations == 0, f"{name}: alpha_violations={alpha_violations}"
    assert pure_black == 0, f"{name}: pure_black={pure_black}"

    return {
        "width": w,
        "height": h,
        "opaque": opaque_pixels,
        "colors": len(used_colors),
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("fs-p1-magitek-engine.png", (48, 48), build_magitek_engine),
        ("fs-p1-control-console.png", (32, 32), build_control_console),
        ("fs-p1-gauge-panel.png", (16, 32), build_gauge_panel),
        ("fs-p1-rune-stone.png", (16, 32), build_rune_stone),
        ("fs-p1-seal-stone.png", (16, 32), build_seal_stone),
        ("fs-p1-wizard-starmap.png", (32, 32), build_wizard_starmap),
    ]

    for filename, expected_size, builder in specs:
        im = builder()
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        reloaded = Image.open(out_path).convert("RGBA")
        stats = verify_image(filename, reloaded, expected_size)
        print(
            f"PASS {out_path} | {stats['width']}x{stats['height']} | "
            f"opaque={stats['opaque']} colors={stats['colors']} | "
            f"pv={stats['palette_violations']} av={stats['alpha_violations']} black={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
