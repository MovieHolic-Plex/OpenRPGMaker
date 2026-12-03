#!/usr/bin/env python3
"""Worker P2-08: Phase 2 Iconic Korean Parked Street Vehicles (Unified 3/4 Upgrade).

Generates 6 authentic 3/4 top-down Korean parked street vehicles into
`tiledata/modern-city/ogv2-phase2-kr-complete/pieces/` locked strictly to
`fable-city.json` (`pv=0`, binary alpha `av=0`, `pure_black=0`, `unique_colors >= 24`,
zero ASCII/English letters, every 16x16 cell non-empty):
  - truck-side (5x2, 80x32): porter-blue-r, hagwon-van-r, maeul-bus-r, parcel-truck-l
  - truck-nose (2x3, 32x48): porter-nose
  - car-nose   (2x3, 32x48): suv-white-nose
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)
ALLOWED_RGB = load_palette(PALETTE_PATH)


def h2(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer pixel hash for subtle material texture."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (w * h)

    def set(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if rgb not in ALLOWED_RGB or rgb == (0, 0, 0):
                raise ValueError(f"Illegal color {rgb} at ({x}, {y})")
            self.px[y * self.w + x] = (rgb[0], rgb[1], rgb[2], 255)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, rgb)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, rgb)

    def frame(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        self.hline(x0, x1, y0, rgb)
        self.hline(x0, x1, y1, rgb)
        self.vline(x0, y0, y1, rgb)
        self.vline(x1, y0, y1, rgb)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.px)
        return im

    def save(self, path: Path) -> Image.Image:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = self.to_image()
        im.save(path, format="PNG")
        return im


# ---------------------------------------------------------------------------
# Shared 3/4 Ground Shadows, Wheels & Window Reflections
# ---------------------------------------------------------------------------

def draw_ground_shadow_side(c: Canvas, x0: int, x1: int) -> None:
    """Canonical 2-step dark asphalt ground contact shadow at y=27..30 (+1px SE)."""
    c.hline(x0 + 2, x1 - 1, 26, R["asphalt"][1])
    c.rect(x0 + 1, 27, x1, 29, R["asphalt"][0])
    c.set(x0, 28, R["asphalt"][1])
    c.set(x1 + 1, 27, R["asphalt"][1])
    c.set(x1 + 1, 28, R["asphalt"][1])
    c.set(x1, 29, R["asphalt"][1])
    c.hline(x0 + 2, x1 - 1, 30, R["asphalt"][1])


def draw_small_tandem_wheel(c: Canvas, cx: int) -> None:
    """Small 7x7 heavy-duty Porter tandem rear dualie wheel (x=cx-3..cx+3, y=23..29)."""
    c.hline(cx - 2, cx + 2, 22, R["kuro"][0])
    for wy in range(23, 27):
        c.set(cx - 4, wy, R["kuro"][0])
        c.set(cx + 4, wy, R["kuro"][0])

    spans = {
        23: (cx - 2, cx + 2),
        24: (cx - 3, cx + 3),
        25: (cx - 3, cx + 3),
        26: (cx - 3, cx + 3),
        27: (cx - 3, cx + 3),
        28: (cx - 2, cx + 2),
        29: (cx - 1, cx + 1),
    }
    for wy, (lx, rx) in spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 24 and wx <= cx:
                c.set(wx, wy, R["kuro"][2])
            elif wy >= 28 or wx in (lx, rx):
                c.set(wx, wy, R["kuro"][0])
            else:
                c.set(wx, wy, R["kuro"][1])

    # Deep-dish steel 3x3 dualie hub with lug recess (x=cx-1..cx+1, y=25..27)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                c.set(cx, 26, R["white"][6])
            elif abs(dx) + abs(dy) == 1:
                c.set(cx + dx, 26 + dy, R["kuro"][1])
            else:
                c.set(cx + dx, 26 + dy, R["steel"][5 if dy <= 0 else 3])


def draw_wheel_8px(c: Canvas, cx: int, style: str = "steel", dualie: bool = False) -> None:
    """8x8 standard front/van/bus wheel (x=cx-3..cx+4, y=22..29) + 4x4 hub."""
    c.hline(cx - 3, cx + 4, 21, R["kuro"][0])
    for wy in range(22, 26):
        c.set(cx - 4, wy, R["kuro"][0])
        c.set(cx + 5, wy, R["kuro"][0])

    spans = {
        22: (cx - 1, cx + 2),
        23: (cx - 2, cx + 3),
        24: (cx - 3, cx + 4),
        25: (cx - 3, cx + 4),
        26: (cx - 3, cx + 4),
        27: (cx - 3, cx + 4),
        28: (cx - 2, cx + 3),
        29: (cx - 1, cx + 2),
    }
    for wy, (lx, rx) in spans.items():
        for wx in range(lx, rx + 1):
            if wy <= 23 and wx <= cx + 1:
                c.set(wx, wy, R["kuro"][2])
            elif wy >= 28 or wx in (lx, rx):
                c.set(wx, wy, R["kuro"][0])
            else:
                c.set(wx, wy, R["kuro"][1])

    if style == "alloy":
        rim = [
            (R["steel"][6], R["white"][6], R["steel"][5], R["steel"][4]),
            (R["white"][5], R["kuro"][2], R["steel"][6], R["steel"][3]),
            (R["steel"][5], R["steel"][6], R["kuro"][1], R["steel"][4]),
            (R["steel"][4], R["steel"][3], R["steel"][5], R["steel"][2]),
        ]
    elif dualie:
        rim = [
            (R["steel"][5], R["steel"][4], R["steel"][4], R["steel"][3]),
            (R["steel"][4], R["kuro"][1], R["white"][6], R["kuro"][1]),
            (R["steel"][4], R["white"][5], R["kuro"][1], R["steel"][3]),
            (R["steel"][3], R["steel"][3], R["steel"][2], R["steel"][2]),
        ]
    else:
        rim = [
            (R["steel"][6], R["steel"][5], R["steel"][5], R["steel"][4]),
            (R["steel"][5], R["white"][6], R["kuro"][2], R["steel"][3]),
            (R["steel"][5], R["kuro"][2], R["steel"][4], R["steel"][3]),
            (R["steel"][4], R["steel"][3], R["steel"][3], R["steel"][2]),
        ]
    for dy, row in enumerate(rim):
        for dx, col in enumerate(row):
            c.set(cx - 1 + dx, 24 + dy, col)


def paint_window_pane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    gleam_x: int,
    *,
    dark_tint: bool = False,
    headrest_x: int | None = None,
) -> None:
    """Paint automotive/transit window pane with interior headrest & sky gleam."""
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(x0, x1 + 1):
            if y == y0:
                col = R["glass"][2 if not dark_tint else 1]
            elif y == y1:
                col = R["navy"][0]
            else:
                col = R["glass"][0 if dark_tint else 1]

            if headrest_x is not None and headrest_x <= x <= headrest_x + 1:
                if y == y1 - 2:
                    col = R["coolwhite"][3]
                elif y == y1 - 1:
                    col = R["navy"][2]

            rel = (x - gleam_x) + dy
            if rel in (0, 1):
                col = R["glass"][6 if (rel == 0 and y <= y0 + 1) else 5]
            elif rel == 2:
                col = R["glass"][3]
            elif rel == 4 and y < y1:
                col = R["glass"][4 if y == y0 else 3]
            c.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mc-prop-kr-porter-blue-r.png (80x32, 5x2 truck-side, facing RIGHT)
# 8px 3/4 Porter blue cab roof (y=4..11) + 3/4 cargo bed showing top plane of
# strapped olive canvas tarp & cardboard boxes (y=3..11) above ribbed blue
# drop-side bed (y=15..23) + tandem small rear wheels!
# ---------------------------------------------------------------------------

def build_porter_blue_r() -> tuple[Path, Image.Image]:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 4, 77)

    # --- A. Left Cargo Load: 3/4 Cardboard Boxes + Strapped Olive Canvas Tarp ---
    # 1) Rear lower cardboard box (x=5..13): 3/4 top plane y=7..10, vertical side y=11..14
    c.hline(6, 13, 7, R["wood"][1])
    for y in range(8, 11):
        for x in range(6, 14):
            col = R["cream"][6] if y == 9 else R["cedar"][6 if x <= 10 else 5]
            c.set(x, y, col)
    for y in range(11, 15):
        for x in range(5, 14):
            if x == 5:
                c.set(x, y, R["wood"][1])
            elif y == 11:
                c.set(x, y, R["cedar"][4])
            else:
                c.set(x, y, R["cedar"][3 if (x + y) % 3 else 2])
        c.set(9, y, R["cream"][4])  # Vertical packing tape flap

    # 2) Upper stacked cardboard box (x=12..21): 3/4 top plane y=4..9, vertical side y=10..14
    c.hline(13, 20, 4, R["wood"][1])
    for y in range(5, 10):
        for x in range(13, 21):
            if y == 7:
                col = R["cream"][6]  # Packing tape across 3/4 box top plane!
            elif y == 9:
                col = R["cedar"][6]  # Crisp near top edge highlight
            else:
                col = R["floorwood"][5 if x <= 17 else 4]
            c.set(x, y, col)
    for y in range(10, 15):
        for x in range(12, 21):
            if x == 12:
                c.set(x, y, R["wood"][1])
            else:
                c.set(x, y, R["cedar"][3 if y <= 12 else 2])
    c.rect(15, 11, 17, 13, R["white"][6])  # Shipping label on box side
    c.set(16, 12, R["kuro"][2])

    # 3) Olive-Green Waterproof Canvas Tarp (갑바, x=20..48):
    #    - Broad 3/4 top plane (y=3..11) with sunlit folds & ridge highlight
    #    - Shaded vertical draped side (y=12..14) with steel grommets
    for y in range(3, 15):
        for x in range(20, 49):
            if y == 3 and (x < 22 or x > 46):
                continue
            n = h2(x, y, 101)
            if (y == 3 and 22 <= x <= 46) or (y >= 4 and x in (20, 48)):
                c.set(x, y, R["moss"][0])
            elif y <= 10:
                # 3/4 top plane of olive tarp!
                fold = (x - 21) % 7
                if y == 4:
                    c.set(x, y, R["moss"][5])
                elif fold in (0, 1):
                    c.set(x, y, R["moss"][5] if y <= 8 else R["midori"][6])
                elif fold == 4:
                    c.set(x, y, R["midori"][3])  # Canvas crease valley on top
                else:
                    c.set(x, y, R["moss"][4] if (n & 3) else R["midori"][5])
            elif y == 11:
                # Crisp 3/4 top-to-side tarp ridge highlight!
                c.set(x, y, R["moss"][5] if (x % 5 != 0) else R["moss"][4])
            elif y in (12, 13):
                # Darker vertical near side of tarp
                fold = (x - 20) % 6
                c.set(x, y, R["moss"][1] if fold == 0 else (R["moss"][2] if (n & 1) else R["midori"][2]))
            else:
                # Tarp hem + steel grommets at y=14
                c.set(x, y, R["steel"][5] if (x % 5 == 2) else R["moss"][1])

    # Crisscross orange/amber cargo tie-down straps over 3/4 top plane (y=4..11) & down side (y=12..21)
    for rx in (9, 25, 34, 43):
        top_y = 8 if rx < 20 else 4
        for y in range(top_y, 12):
            c.set(rx, y, R["yellow"][5] if y <= 7 else R["orange"][4])
        for y in range(12, 22):
            c.set(rx, y, R["orange"][4 if y <= 15 else 3])
    for i in range(9):
        c.set(25 + i, 4 + (i * 2) // 3, R["yellow"][4])
        c.set(34 + i, 10 - (i * 2) // 3, R["orange"][4])

    # --- B. Blue Steel Cab-Guard Headache Rack (프로텍터, x=49..50, y=3..15) ---
    c.vline(49, 4, 15, R["blue"][2])
    c.vline(50, 3, 15, R["blue"][4])
    for gy in (5, 8, 11, 13):
        c.set(49, gy, R["steel"][5])
        c.set(50, gy, R["blue"][5])

    # --- C. Ribbed Blue Drop-Side Cargo Bed (적재함, x=3..50, y=15..23) ---
    c.hline(3, 50, 15, R["blue"][5])       # Bright sunlit top rail of drop-side gate!
    c.hline(4, 48, 15, R["tile"][6])
    for y in range(16, 24):
        for x in range(3, 51):
            if x in (3, 50):
                c.set(x, y, R["navy"][0])
            elif y == 23:
                c.set(x, y, R["navy"][1])
            elif y in (17, 19, 21):
                c.set(x, y, R["blue"][4] if x <= 44 else R["blue"][3])  # Stamped horizontal steel ribs
            else:
                c.set(x, y, R["blue"][2] if y >= 20 else R["blue"][3])

    # Vertical gate posts, silver cam-lock latches & tie-down hooks
    for px in (4, 19, 34, 49):
        c.vline(px, 15, 22, R["blue"][4])
        c.set(px, 16, R["white"][6])
        c.set(px, 17, R["steel"][4])
    for hx in (9, 25, 34, 43):
        c.set(hx, 23, R["steel"][4])

    # Rear taillight, mudflap, stainless side toolbox (x=29..36) & fuel tank (x=38..46)
    c.rect(3, 21, 5, 23, R["red"][4])
    c.set(4, 21, R["orange"][4])
    c.set(3, 22, R["red"][5])
    c.rect(5, 24, 7, 27, R["kuro"][0])
    c.frame(29, 24, 36, 26, R["steel"][2])
    c.hline(30, 35, 24, R["white"][6])
    c.hline(30, 35, 25, R["steel"][4])
    c.set(33, 25, R["kuro"][1])
    c.rect(38, 24, 46, 26, R["kuro"][1])
    c.hline(38, 46, 24, R["kuro"][2])
    c.vline(40, 24, 26, R["steel"][3])
    c.vline(44, 24, 26, R["steel"][3])

    # --- D. Right Porter II Cabin with 8px 3/4 Blue Cab Roof (y=4..11, x=51..66) ---
    for y in range(4, 12):
        x_end = 64 + ((y - 4) // 3)
        for x in range(51, x_end + 1):
            if y == 4:
                c.set(x, y, R["navy"][0] if x in (51, x_end) else R["blue"][2])
            elif x == 51:
                c.set(x, y, R["navy"][0])
            elif y == 5:
                c.set(x, y, R["blue"][5] if x <= 61 else R["blue"][4])
            elif y == 11:
                c.set(x, y, R["blue"][5])  # Crisp near cab roof drip rail!
            elif y in (7, 9) and 53 <= x <= 62:
                c.set(x, y, R["blue"][3])  # Stamped cab roof ribs
            else:
                c.set(x, y, R["blue"][4] if (x + y) % 5 else R["tile"][5])

    # 3/4 Sloped COE Windshield (x=64..73, y=5..15) + Snub 3/4 Porter Hood Top (x=70..76, y=11..15)
    for y in range(5, 16):
        wx0 = 64 + max(0, (y - 5) // 2)
        wx1 = min(73, 66 + (y - 4))
        for x in range(wx0, wx1 + 1):
            if x == wx0:
                c.set(x, y, R["blue"][4 if y >= 9 else 3])  # Near A-pillar
            elif x == wx1 and y < 12:
                c.set(x, y, R["kuro"][0])
            elif y >= 14:
                c.set(x, y, R["kuro"][1])
            else:
                diag = (x - 64) + (y - 5)
                if diag in (3, 4):
                    c.set(x, y, R["glass"][6 if diag == 3 else 5])
                elif diag == 8:
                    c.set(x, y, R["glass"][4])
                else:
                    c.set(x, y, R["glass"][2 if y <= 9 else 1])

    # Snub 3/4 blue front cowl/hood top plane (x=70..76, y=11..15)
    for y in range(11, 16):
        hx0 = 69 + (y - 11) // 2
        hx1 = min(76, 73 + (y - 11) // 2)
        for x in range(hx0, hx1 + 1):
            if x == hx1:
                c.set(x, y, R["navy"][0])
            elif y in (11, 15):
                c.set(x, y, R["blue"][5])
            else:
                c.set(x, y, R["blue"][4])

    # Cab Side Door, Signature Dipped Porter Window & Vertical Headlamp (x=51..76, y=12..25)
    for y in range(12, 26):
        for x in range(51, 77):
            if x >= 65 and y <= 15:
                continue
            if x == 51:
                c.set(x, y, R["navy"][0])
            elif x == 76:
                c.set(x, y, R["navy"][0] if y <= 21 else R["kuro"][0])
            elif 12 <= y <= 17 and 53 <= x <= 66:
                if y == 17 and x < 60:
                    c.set(x, y, R["blue"][4])
                elif x in (53, 66) or y == 12:
                    c.set(x, y, R["kuro"][0])
                else:
                    diag = (x - 54) + (y - 13)
                    c.set(x, y, R["glass"][5 if diag in (3, 4) else (2 if y <= 14 else 1)])
            elif y == 18:
                c.set(x, y, R["blue"][5] if x <= 71 else R["blue"][4])
            elif y >= 24:
                c.set(x, y, R["navy"][1] if x <= 71 else R["kuro"][1])
            else:
                c.set(x, y, R["blue"][3 if y >= 21 else 4])

    c.vline(67, 16, 23, R["blue"][2])
    c.hline(54, 56, 19, R["kuro"][1])
    c.hline(68, 69, 20, R["orange"][4])
    # Gantried black commercial mirror (x=66..68, y=13..16)
    c.rect(66, 13, 68, 16, R["kuro"][0])
    c.vline(67, 14, 15, R["kuro"][2])

    # Vertical Porter headlamp cluster & white/commercial Korean plate peek (x=73..76, y=16..25)
    c.rect(73, 16, 75, 20, R["coolwhite"][5])
    c.hline(73, 75, 16, R["orange"][4])
    c.set(74, 18, R["white"][6])
    c.set(75, 19, R["glass"][6])
    c.rect(72, 22, 76, 25, R["kuro"][0])
    c.set(73, 23, R["yellow"][4])
    c.rect(75, 22, 76, 23, R["white"][6])
    c.set(75, 23, R["blue"][4])

    # --- E. Tandem Small Rear Dualie Wheels (cx=13, cx=22) + Front Cab Wheel (cx=62) ---
    draw_small_tandem_wheel(c, cx=13)
    draw_small_tandem_wheel(c, cx=22)
    draw_wheel_8px(c, cx=62, style="steel", dualie=False)

    out = OUT_DIR / "mc-prop-kr-porter-blue-r.png"
    return out, c.save(out)


# ---------------------------------------------------------------------------
# 2. mc-prop-kr-hagwon-van-r.png (80x32, 5x2 truck-side, facing RIGHT)
# 10px 3/4 yellow children's academy van roof top plane (y=2..11, ribbed yellow
# roof + front/rear amber safety beacons!) + tinted windows + dark safety stripe
# with clean safety chevrons (ZERO backwards '012H' or ASCII characters!).
# ---------------------------------------------------------------------------

def build_hagwon_van_r() -> tuple[Path, Image.Image]:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 5, 77)

    # --- A. 10px 3/4 Yellow Shuttle Van Roof Top Plane (y=2..11, x=6..62) ---
    for y in range(2, 12):
        x0 = 8 if y == 2 else (7 if y in (3, 11) else 6)
        x1 = 59 if y == 2 else (60 + ((y - 2) // 3))
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0:
                c.set(x, y, R["orange"][1] if y == 2 else R["yellow"][2])
            elif x == x1:
                c.set(x, y, R["yellow"][1])
            elif y in (3, 4):
                c.set(x, y, R["yellow"][5] if x <= 52 else R["yellow"][4])
            elif y == 11:
                c.set(x, y, R["yellow"][5])  # Crisp near roof cant-rail highlight!
            elif y in (5, 7, 9) and 14 <= x <= 53:
                # Longitudinal stamped minivan roof ribs
                c.set(x, y, R["orange"][4] if y == 9 else R["yellow"][3])
            else:
                c.set(x, y, R["yellow"][4] if (x + y) % 5 else R["yellow"][5])

    # Sculpted 3D White Rooftop Escape/Vent Hatch (x=30..37, y=4..8)
    c.rect(31, 5, 38, 9, R["orange"][3])
    c.frame(30, 4, 37, 8, R["steel"][3])
    c.hline(31, 36, 5, R["white"][6])
    c.rect(31, 6, 36, 7, R["coolwhite"][5])

    # Front & Rear Amber/Red Child-Safety Roof Beacons (어린이보호 경광등)
    # 1) Front twin beacon bar (x=53..60, y=1..4)
    c.hline(54, 59, 1, R["orange"][2])
    for x in range(53, 61):
        if x in (53, 60):
            c.set(x, 2, R["kuro"][1])
            c.set(x, 3, R["kuro"][0])
        elif x <= 56:
            c.set(x, 2, R["red"][5] if x == 55 else R["red"][4])
            c.set(x, 3, R["red"][3])
        else:
            c.set(x, 2, R["yellow"][5] if x == 58 else R["orange"][4])
            c.set(x, 3, R["orange"][3])
    c.hline(53, 60, 4, R["kuro"][0])
    c.hline(54, 61, 5, R["orange"][3])

    # 2) Rear twin safety beacons (x=8..14, y=1..4)
    c.hline(9, 13, 1, R["orange"][2])
    c.rect(8, 2, 10, 3, R["red"][4])
    c.set(9, 2, R["red"][5])
    c.rect(11, 2, 13, 3, R["orange"][4])
    c.set(12, 2, R["yellow"][5])
    c.hline(8, 13, 4, R["kuro"][0])

    # --- B. 3/4 Sloped Panoramic Windshield & Sculpted 3/4 Yellow Hood Top (x=60..76, y=4..15) ---
    for y in range(4, 16):
        wx0 = 60 + max(0, (y - 4) // 2)
        wx1 = min(71, 63 + (y - 3))
        for x in range(wx0, wx1 + 1):
            if x == wx0:
                c.set(x, y, R["yellow"][4 if y >= 8 else 3])
            elif x == wx1 and y < 11:
                c.set(x, y, R["kuro"][0])
            elif y >= 14:
                c.set(x, y, R["kuro"][1])
            else:
                diag = (x - 60) + (y - 4)
                if diag in (4, 5, 6):
                    c.set(x, y, R["glass"][6 if diag == 5 else 5])
                elif diag == 10:
                    c.set(x, y, R["glass"][4])
                else:
                    c.set(x, y, R["glass"][2 if y <= 9 else 1])

    # Sculpted 5px 3/4 Yellow Hood Top Plane (x=67..76, y=11..15)
    for y in range(11, 16):
        hx0 = 67 + (y - 11) // 2
        hx1 = min(76, 72 + (y - 10))
        for x in range(hx0, hx1 + 1):
            if x == hx1:
                c.set(x, y, R["orange"][0])
            elif y in (11, 15):
                c.set(x, y, R["yellow"][5])
            elif y == 13 and x < hx1 - 1:
                c.set(x, y, R["orange"][4])  # Sculpted hood crease
            else:
                c.set(x, y, R["yellow"][4])

    # --- C. Tinted Side Windows + Yellow Body + Dark Safety Chevron Stripe (y=12..25) ---
    for y in range(12, 26):
        x_right = 76 if y >= 16 else (68 + (y - 11))
        for x in range(5, x_right + 1):
            if x >= 61 and y <= 15:
                continue
            if x == 5:
                c.set(x, y, R["red"][4] if 13 <= y <= 19 else (R["orange"][4] if y in (20, 21) else R["orange"][0]))
            elif x == 6 and 13 <= y <= 21:
                c.set(x, y, R["red"][5] if y in (14, 15) else R["red"][3])
            elif x == x_right:
                c.set(x, y, R["orange"][0] if y <= 21 else R["kuro"][0])
            elif 12 <= y <= 17 and 8 <= x <= 65:
                if x in (8, 22, 40, 53, 65) or y == 12:
                    c.set(x, y, R["kuro"][0])
                else:
                    continue  # Painted via paint_window_pane below
            elif y == 18:
                c.set(x, y, R["yellow"][5])
            elif y >= 24:
                c.set(x, y, R["orange"][2] if x <= 71 else R["kuro"][1])
            else:
                c.set(x, y, R["yellow"][4 if y <= 21 else 3])

    paint_window_pane(c, 9, 13, 21, 17, gleam_x=12, dark_tint=True, headrest_x=16)
    paint_window_pane(c, 23, 13, 39, 17, gleam_x=27, dark_tint=True, headrest_x=31)
    paint_window_pane(c, 41, 13, 52, 17, gleam_x=44, dark_tint=True, headrest_x=47)
    paint_window_pane(c, 54, 13, 64, 17, gleam_x=57, dark_tint=True)

    # Small red/yellow child-protection sticker inside rear quarter glass (x=10..12, y=14..16)
    c.rect(10, 14, 12, 16, R["yellow"][5])
    c.set(11, 15, R["red"][4])

    # Sliding door track, shutlines & handles
    c.hline(9, 21, 19, R["kuro"][1])
    for sx in (22, 40, 53):
        c.vline(sx, 18, 23, R["orange"][2])
    c.hline(37, 38, 19, R["kuro"][1])
    c.hline(42, 43, 19, R["kuro"][1])

    # Crisp Dark Navy Safety Stripe + Clean School-Shuttle Chevrons & Shield Emblem (y=20..22, ZERO text!)
    c.rect(9, 20, 56, 22, R["navy"][0])
    c.hline(9, 56, 20, R["navy"][1])
    c.hline(9, 56, 22, R["orange"][4])
    # Two clean forward-pointing `>` safety chevrons on rear & front flanks
    for cx0 in (12, 16, 46, 50):
        c.set(cx0, 20, R["yellow"][5])
        c.set(cx0 + 1, 21, R["white"][6])
        c.set(cx0, 22, R["yellow"][5])
    # Clean central yellow/white academy safety shield emblem on sliding door (x=29..34, y=20..22)
    c.rect(29, 20, 34, 22, R["yellow"][5])
    c.rect(30, 20, 33, 21, R["white"][6])
    c.rect(31, 21, 32, 21, R["blue"][4])

    # Yellow side mirror with amber blinker (x=64..66, y=14..16)
    c.rect(64, 14, 66, 16, R["yellow"][5])
    c.set(65, 15, R["orange"][4])
    c.hline(64, 66, 16, R["kuro"][0])

    # Staria-style horizontal LED DRL strip, cube headlamp & commercial yellow plate (x=72..76)
    c.hline(72, 76, 17, R["white"][6])
    c.hline(72, 75, 18, R["glass"][5])
    c.rect(73, 19, 75, 21, R["glass"][6])
    c.set(74, 20, R["white"][6])
    c.rect(72, 22, 76, 25, R["kuro"][0])
    c.rect(74, 22, 76, 23, R["yellow"][5])
    c.set(74, 23, R["yellow"][4])
    c.rect(5, 23, 8, 25, R["kuro"][0])

    draw_wheel_8px(c, cx=17, style="alloy", dualie=False)
    draw_wheel_8px(c, cx=61, style="alloy", dualie=False)

    out = OUT_DIR / "mc-prop-kr-hagwon-van-r.png"
    return out, c.save(out)


# ---------------------------------------------------------------------------
# 3. mc-prop-kr-maeul-bus-r.png (80x32, 5x2 truck-side, facing RIGHT)
# 10px 3/4 green village bus roof top plane (y=2..11, cool-silver roof + green
# cant-rail borders + compact 3-louver HVAC pod + escape hatch!) + green/white
# village bus side livery!
# ---------------------------------------------------------------------------

def build_maeul_bus_r() -> tuple[Path, Image.Image]:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 4, 77)

    # --- A. 10px 3/4 Green Village Bus Roof Top Plane (y=2..11, x=4..71) ---
    for y in range(3, 12):
        lx = 6 if y in (3, 4) else (5 if y == 5 else 4)
        rx = 68 if y in (3, 4) else (70 if y == 5 else 71)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 3:
                c.set(x, y, R["green"][0] if y <= 5 else R["kuro"][0])
            elif y == 4:
                c.set(x, y, R["green"][4])        # Far green cant-rail border!
            elif y == 5:
                c.set(x, y, R["white"][6] if x <= 64 else R["coolwhite"][5])
            elif y in (6, 7):
                c.set(x, y, R["coolwhite"][5])
            elif y == 8:
                c.set(x, y, R["coolwhite"][4 if (x % 14 != 0) else 3])
            elif y == 9:
                c.set(x, y, R["coolwhite"][3])
            elif y == 10:
                c.set(x, y, R["green"][5 if x <= 62 else 4])  # Near green cant-rail border!
            else:
                c.set(x, y, R["white"][6])        # Crisp white window brow (y=11)

    # Escape Hatch (x=11..17, y=5..8) on 3/4 Roof
    c.rect(12, 6, 18, 9, R["coolwhite"][2])
    c.frame(11, 5, 17, 8, R["steel"][3])
    c.rect(12, 6, 16, 7, R["coolwhite"][5])
    c.hline(12, 16, 6, R["white"][6])
    c.hline(13, 15, 7, R["steel"][4])

    # Compact Sculpted 3-Louver Rooftop HVAC Pod (x=25..44, y=2..8)
    c.rect(26, 3, 45, 8, R["coolwhite"][2])
    c.frame(25, 2, 44, 7, R["steel"][2])
    c.hline(26, 43, 2, R["white"][6])
    c.rect(26, 3, 43, 5, R["coolwhite"][5])
    for fx in (27, 33, 39):
        c.rect(fx, 3, fx + 3, 5, R["navy"][1])
        c.hline(fx, fx + 2, 4, R["steel"][4])
        c.set(fx + 1, 5, R["kuro"][0])
    c.hline(26, 43, 6, R["green"][4])  # Green fleet bevel on HVAC pod south face

    # Front Destination LED Header (x=67..72, y=8..10) + Sloped 3/4 Windshield (x=68..75, y=11..18)
    c.rect(67, 8, 72, 10, R["kuro"][0])
    c.set(68, 9, R["orange"][4])
    c.set(70, 9, R["yellow"][5])
    c.set(71, 9, R["green"][5])

    for y in range(11, 19):
        rx = 74 if y <= 14 else 75
        for wx in range(68, rx + 1):
            c.set(wx, y, R["glass"][6 if (wx + y - 11 in (71, 72)) else 2])
        c.set(rx, y, R["kuro"][0])

    # Gantried transit mirror on right nose (x=74..77, y=11..15)
    c.hline(74, 76, 11, R["white"][6])
    c.rect(76, 12, 77, 15, R["kuro"][0])
    c.vline(76, 13, 14, R["green"][4])

    # --- B. Side Passenger Windows, Route Display, Bi-Fold Door & Green/White Livery ---
    c.rect(4, 12, 68, 17, R["kuro"][0])
    c.vline(4, 6, 17, R["green"][2])
    paint_window_pane(c, 6, 13, 16, 17, gleam_x=9, dark_tint=True, headrest_x=11)
    paint_window_pane(c, 18, 13, 28, 17, gleam_x=21, dark_tint=True, headrest_x=23)
    paint_window_pane(c, 30, 13, 39, 17, gleam_x=33, dark_tint=True, headrest_x=35)
    paint_window_pane(c, 61, 13, 67, 17, gleam_x=63, dark_tint=True)

    # Side Amber LED Route Board (x=41..48, y=13..16)
    c.rect(41, 13, 48, 16, R["kuro"][0])
    for lx, col in [(42, R["yellow"][5]), (44, R["orange"][4]), (45, R["yellow"][5]), (47, R["orange"][4])]:
        c.set(lx, 14, col)
        c.set(lx, 15, R["orange"][3])

    # Green & White Korean Village Bus Lower Body Livery (y=18..25, x=4..75)
    for y in range(18, 26):
        for x in range(4, 76):
            if x in (4, 75):
                c.set(x, y, R["green"][0] if y <= 23 else R["kuro"][0])
            elif y == 18:
                c.set(x, y, R["white"][6] if x <= 68 else R["coolwhite"][5])
            elif y == 19:
                c.set(x, y, R["green"][5])
            elif y == 20:
                c.set(x, y, R["white"][6] if 8 <= x <= 48 else R["green"][4])
            elif y in (21, 22):
                c.set(x, y, R["lawn"][4] if y == 21 else R["green"][3])
            elif y == 23:
                c.set(x, y, R["green"][2])
            else:
                c.set(x, y, R["green"][1] if x <= 70 else R["kuro"][1])

    # Bi-Fold Glass Passenger Boarding Door (x=50..59, y=12..25)
    c.rect(50, 12, 59, 25, R["kuro"][0])
    paint_window_pane(c, 51, 13, 54, 23, gleam_x=52)
    paint_window_pane(c, 56, 13, 58, 23, gleam_x=56)
    c.hline(51, 54, 19, R["yellow"][4])
    c.hline(56, 58, 19, R["yellow"][4])
    c.hline(51, 58, 24, R["steel"][4])

    # Rear engine louvers, tail-lamps & front headlamps + yellow bus plate
    for ly in (21, 23):
        c.hline(7, 12, ly, R["green"][0])
    c.vline(4, 19, 22, R["red"][5])
    c.set(5, 19, R["orange"][4])
    c.rect(71, 20, 74, 21, R["white"][6])
    c.set(74, 21, R["glass"][6])
    c.rect(73, 22, 75, 23, R["yellow"][5])
    c.set(72, 23, R["orange"][4])

    draw_wheel_8px(c, cx=20, style="steel", dualie=True)
    draw_wheel_8px(c, cx=63, style="steel", dualie=False)

    out = OUT_DIR / "mc-prop-kr-maeul-bus-r.png"
    return out, c.save(out)


# ---------------------------------------------------------------------------
# 4. mc-prop-kr-parcel-truck-l.png (80x32, 5x2 truck-side, facing LEFT)
# 10px 3/4 high-cube parcel box roof top plane (y=2..11, ribbed aluminum roof +
# sloped cab aero-deflector top!) + crisp diagonal cobalt/amber parcel stripe!
# ---------------------------------------------------------------------------

def build_parcel_truck_l() -> tuple[Path, Image.Image]:
    c = Canvas(80, 32)
    draw_ground_shadow_side(c, 4, 77)

    # --- A. 10px 3/4 High-Cube Parcel Box Roof Top Plane (y=2..11, x=28..76) ---
    for y in range(2, 12):
        for x in range(28, 77):
            if y == 2 and x in (28, 76):
                continue
            if y == 2:
                c.set(x, y, R["steel"][5 if x in (29, 30, 74, 75) else 3])
            elif x in (28, 76):
                c.set(x, y, R["steel"][5 if y in (3, 11) else 4])
            elif y == 11:
                c.set(x, y, R["steel"][5] if (x % 8 == 0) else R["white"][6])
            elif (x - 28) in (8, 16, 24, 32, 40):
                # Transverse structural aluminum roof ribs
                c.set(x, y, R["coolwhite"][2 if y >= 6 else 3])
            elif (x - 28) in (9, 17, 25, 33, 41):
                c.set(x, y, R["white"][6 if y <= 8 else 5])
            elif y in (3, 4):
                c.set(x, y, R["white"][6] if x <= 62 else R["coolwhite"][5])
            elif y in (5, 6, 7):
                c.set(x, y, R["coolwhite"][5])
            elif y in (8, 9):
                c.set(x, y, R["coolwhite"][4])
            else:
                c.set(x, y, R["coolwhite"][3])

    c.set(29, 11, R["orange"][4])
    c.set(75, 11, R["red"][5])

    # --- B. Sloped 3/4 Cab Aero-Deflector Top + Left-Facing Cab (x=3..27, y=3..25) ---
    # Molded aerodynamic wind deflector + cab roof (smooth leading curve x=22 -> 9 across y=3..11)
    deflector_spans = {
        3: 22,
        4: 19,
        5: 16,
        6: 13,
        7: 11,
        8: 10,
        9: 9,
        10: 9,
        11: 8,
    }
    for y, dx0 in deflector_spans.items():
        for x in range(dx0, 28):
            if x == dx0:
                c.set(x, y, R["coolwhite"][2])
            elif x == dx0 + 1 and y <= 8:
                c.set(x, y, R["white"][6])
            elif x == 27:
                c.set(x, y, R["kuro"][1])         # Deflector-to-box seam
            elif y == 11:
                c.set(x, y, R["white"][6])         # Near cab roof drip rail
            elif y <= 7 and (x - dx0) <= 6:
                # Sunlit 3/4 sloped top plane of aerodynamic wind deflector!
                c.set(x, y, R["white"][6] if x <= 22 else R["coolwhite"][5])
            elif y == 8 and x >= 16:
                c.set(x, y, R["coolwhite"][3])     # Sculpted deflector-to-cab crease
            else:
                c.set(x, y, R["coolwhite"][5 if y <= 6 else 4])

    # Left-facing 3/4 COE windshield (x=5..12, y=7..15) + snub 3/4 hood top (x=3..8, y=11..15)
    for y in range(7, 16):
        dy = y - 7
        fx0 = max(5, 10 - (dy * 2 // 3))
        fx1 = 12 - (dy // 3)
        c.set(fx0 - 1, y, R["coolwhite"][1] if y >= 11 else R["kuro"][1])
        for wx in range(fx0, fx1 + 1):
            c.set(wx, y, R["glass"][6 if (wx == fx0 + 1 and y <= 11) else 2])
        c.set(fx1 + 1, y, R["white"][6] if y <= 10 else R["coolwhite"][4])

    c.hline(5, 8, 11, R["coolwhite"][1])
    c.hline(4, 8, 12, R["white"][6])
    c.hline(4, 9, 13, R["coolwhite"][5])
    c.hline(3, 9, 14, R["coolwhite"][4])
    c.hline(3, 9, 15, R["white"][6])

    # Cab door, dipped driver window, mirror & headlight (x=3..27, y=12..25)
    for y in range(12, 26):
        for x in range(3, 28):
            if x <= 12 and y <= 15:
                continue
            if x == 3:
                c.set(x, y, R["coolwhite"][0] if y <= 21 else R["kuro"][0])
            elif x == 27:
                c.set(x, y, R["kuro"][0])
            elif 12 <= y <= 17 and 11 <= x <= 24:
                if y == 17 and x > 18:
                    c.set(x, y, R["coolwhite"][5])
                elif x in (11, 24) or y == 12:
                    c.set(x, y, R["kuro"][0])
                else:
                    diag = (x - 12) + (y - 13)
                    c.set(x, y, R["glass"][5 if diag in (3, 4) else (2 if y <= 14 else 1)])
            elif y == 18:
                c.set(x, y, R["white"][6])
            elif y >= 24:
                c.set(x, y, R["coolwhite"][2] if x >= 9 else R["kuro"][1])
            else:
                c.set(x, y, R["coolwhite"][4 if y <= 21 else 3])

    c.vline(10, 16, 23, R["coolwhite"][2])
    c.hline(21, 23, 19, R["kuro"][1])
    c.hline(9, 10, 20, R["orange"][4])
    c.rect(9, 13, 11, 16, R["kuro"][0])
    c.vline(10, 14, 15, R["kuro"][2])
    c.rect(3, 16, 5, 20, R["white"][6])
    c.hline(3, 5, 16, R["orange"][4])
    c.set(4, 19, R["glass"][5])
    c.rect(3, 21, 7, 25, R["kuro"][0])
    c.rect(3, 22, 4, 23, R["yellow"][5])  # Commercial yellow plate peek

    # --- C. High-Cube Box Side Wall + Curbside Door + Diagonal Cobalt/Amber Parcel Stripe ---
    c.hline(29, 75, 12, R["coolwhite"][2])  # 1px under-rail shadow separating 3/4 roof from side!
    for y in range(13, 25):
        for x in range(28, 74):
            if x == 28 or y == 24:
                c.set(x, y, R["steel"][4 if y < 24 else 3])
            else:
                diag = (x - 47) + (y - 13)
                if 1 <= diag <= 4:
                    c.set(x, y, R["blue"][4 if diag in (2, 3) else 3])
                elif 5 <= diag <= 7:
                    c.set(x, y, R["navy"][2])
                elif 9 <= diag <= 12:
                    c.set(x, y, R["orange"][4 if diag in (10, 11) else 3])
                elif 13 <= diag <= 15:
                    c.set(x, y, R["yellow"][5 if diag == 14 else 4])
                elif (x - 28) % 11 == 0:
                    c.set(x, y, R["coolwhite"][3])
                else:
                    c.set(x, y, R["coolwhite"][5 if y <= 19 else 4])

    # Curbside parcel access door (x=32..42, y=13..23) + stainless lock rod
    c.frame(32, 13, 42, 23, R["steel"][3])
    c.vline(40, 13, 23, R["steel"][5])
    c.hline(38, 40, 18, R["kuro"][1])

    # Rear door post, roll-up latch & aluminum side underrun guard
    c.vline(74, 3, 24, R["steel"][5])
    c.vline(75, 3, 24, R["coolwhite"][3])
    c.vline(76, 4, 24, R["coolwhite"][1])
    c.rect(74, 21, 76, 23, R["red"][4])
    c.set(75, 21, R["orange"][4])
    c.hline(31, 50, 25, R["steel"][5])
    c.hline(31, 50, 26, R["steel"][3])

    draw_wheel_8px(c, cx=16, style="steel", dualie=False)
    draw_wheel_8px(c, cx=59, style="steel", dualie=True)

    out = OUT_DIR / "mc-prop-kr-parcel-truck-l.png"
    return out, c.save(out)


# ---------------------------------------------------------------------------
# 5. mc-prop-kr-porter-nose.png (32x48, 2x3 truck-nose)
# Unified 3/4 Porter Nose matching porter-blue-r & wh_vqa_vehicles_nose.py!
# ---------------------------------------------------------------------------

def _draw_nose_shadow_2step(c: Canvas, x_left: int, x_right_body: int, y_top: int, y_bot: int) -> None:
    sx0 = x_right_body + 1
    sx1 = x_right_body + 2
    for y in range(y_top, y_bot + 1):
        c.set(sx0, y, R["asphalt"][0])
        if y >= y_top + 2:
            c.set(sx1, y, R["asphalt"][1])
    c.hline(x_left + 2, sx0, y_bot, R["asphalt"][0])
    c.hline(x_left + 3, sx1, y_bot + 1, R["asphalt"][1])


def build_porter_nose() -> tuple[Path, Image.Image]:
    c = Canvas(32, 48)
    _draw_nose_shadow_2step(c, x_left=4, x_right_body=27, y_top=8, y_bot=45)

    # 1) 3/4 Olive-Green Tarp Mound + Cardboard Box Corner + Tie-Down Ropes (y=2..12, x=5..26)
    for y in range(2, 13):
        x0 = 7 if y == 2 else (6 if y == 3 else 5)
        x1 = 24 if y == 2 else (25 if y == 3 else 26)
        for x in range(x0, x1 + 1):
            n = h2(x, y, 501)
            if y == 2 or x in (x0, x1):
                c.set(x, y, R["moss"][0])
            elif 6 <= x <= 11 and 8 <= y <= 11:
                # Cardboard box corner + cream packing tape peeking beneath tarp!
                c.set(x, y, R["cream"][6] if y == 9 else R["cedar"][5 if y == 8 else 4])
            elif y <= 4:
                c.set(x, y, R["moss"][5] if x <= 18 else R["moss"][4])
            else:
                fold = (x + y // 2) % 5
                if fold == 0:
                    c.set(x, y, R["midori"][3])
                elif x <= 17:
                    c.set(x, y, R["moss"][5 if (n & 1) else 4])
                else:
                    c.set(x, y, R["moss"][3] if (n & 1) else R["midori"][3])

    for rx in (10, 21):
        c.vline(rx, 3, 11, R["orange"][4])
        c.set(rx, 4, R["yellow"][5])
    for i in range(12):
        c.set(10 + i, 4 + (i * 2) // 3, R["yellow"][4] if i < 6 else R["orange"][4])
        c.set(21 - i, 4 + (i * 2) // 3, R["orange"][3])

    # Blue steel cab-guard headache rack peeking behind cab roof (y=12)
    c.hline(5, 26, 12, R["blue"][3])
    c.set(9, 12, R["steel"][5])
    c.set(22, 12, R["steel"][4])

    # 2) 3/4 Porter Blue Cab Roof Top Plane (y=13..20, x=4..27) + Pressed Ribs + Flank Slivers
    for y in range(13, 21):
        dy = y - 13
        c.set(4, y, R["blue"][2 if y > 13 else 1])
        c.set(5, y, R["glass"][2] if y >= 15 else R["blue"][4])  # 1px side-window flank sliver
        c.set(26, y, R["glass"][1] if y >= 15 else R["blue"][2])
        c.set(27, y, R["navy"][0])
        for x in range(6, 26):
            if y == 13:
                c.set(x, y, R["blue"][5 if x < 19 else 4])
            elif y == 20:
                c.set(x, y, R["tile"][6] if x < 16 else R["blue"][5 if x < 22 else 4])
            elif x in (10, 15, 20) and 15 <= y <= 18:
                c.set(x, y, R["blue"][3])  # Pressed longitudinal roof ribs
            else:
                shade = x + dy // 2
                if shade <= 16:
                    c.set(x, y, R["blue"][5])
                elif shade <= 22:
                    c.set(x, y, R["blue"][4])
                else:
                    c.set(x, y, R["blue"][3])

    # 3) Panoramic Sloped Windshield (y=21..29, x=4..27) + Gantried Commercial Mirrors
    for y in range(21, 30):
        dy = y - 21
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["blue"][4 if y >= 24 else 3])
            elif x == 27:
                c.set(x, y, R["navy"][0])
            elif x == 26:
                c.set(x, y, R["blue"][2])
            elif x == 5 or y == 21:
                c.set(x, y, R["kuro"][0])
            elif y == 29:
                c.set(x, y, R["kuro"][2 if x in (8, 9, 10, 18, 19, 20) else 0])
            else:
                diag = (x - 6) + dy
                if y == 22 and 14 <= x <= 17:
                    c.set(x, y, R["kuro"][2])
                elif y >= 26 and 18 <= x <= 23:
                    c.set(x, y, R["kuro"][2 if y == 26 else 0])  # LHD steering wheel
                elif diag in (3, 4, 5):
                    c.set(x, y, R["glass"][6 if diag == 4 else 5])
                elif diag in (10, 11):
                    c.set(x, y, R["glass"][5 if diag == 10 else 4])
                else:
                    c.set(x, y, R["glass"][2 if y <= 24 else 1])

    # Gantried black commercial truck mirrors (x=1..3 & x=28..30, y=23..27)
    c.hline(2, 4, 23, R["kuro"][0])
    c.rect(1, 24, 3, 27, R["kuro"][0])
    c.vline(2, 25, 26, R["kuro"][3])
    c.hline(27, 29, 23, R["kuro"][0])
    c.rect(28, 24, 30, 27, R["kuro"][0])
    c.vline(29, 25, 26, R["kuro"][2])

    # 4) Sculpted Snub 3/4 Blue Hood Top Plane (y=30..34, x=4..27)
    for y in range(30, 35):
        dy = y - 30
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["blue"][2])
            elif x == 27:
                c.set(x, y, R["navy"][0])
            elif y == 30:
                c.set(x, y, R["blue"][5 if x < 20 else 4])
            elif x == 9:
                c.set(x, y, R["tile"][5])  # Left V-crease highlight
            elif x == 22:
                c.set(x, y, R["blue"][2])  # Right V-crease shade
            else:
                shade = x + dy
                c.set(x, y, R["blue"][5 if shade <= 15 else (4 if shade <= 22 else 3)])
    c.hline(15, 16, 33, R["white"][6])

    # 5) Vertical Clear/Amber Headlamps, Radiator Grille & Korean Plate (y=35..43)
    for y in range(35, 40):
        for x in range(4, 28):
            if x in (4, 27):
                c.set(x, y, R["navy"][0])
            elif 5 <= x <= 8 or 23 <= x <= 26:
                if y == 35:
                    c.set(x, y, R["orange"][4] if x in (5, 26) else R["yellow"][5])
                elif y in (36, 37):
                    c.set(x, y, R["white"][6] if x in (6, 7, 24, 25) else R["glass"][6])
                else:
                    c.set(x, y, R["glass"][5 if x in (6, 24) else 4])
            elif 10 <= x <= 21 and y in (36, 38):
                c.set(x, y, R["kuro"][0])
            else:
                c.set(x, y, R["blue"][3 if x < 19 else 2])

    for y in range(40, 44):
        for x in range(4, 28):
            if x in (4, 27) or y == 43:
                c.set(x, y, R["kuro"][0])
            else:
                c.set(x, y, R["kuro"][2 if x < 16 else 1])

    c.rect(6, 41, 7, 42, R["yellow"][4])
    c.set(6, 41, R["white"][6])
    c.rect(24, 41, 25, 42, R["yellow"][4])
    c.set(24, 41, R["white"][6])

    # Crisp White Korean Rectangular License Plate with Blue Hologram Strip (x=11..20, y=40..41)
    c.rect(10, 40, 21, 42, R["kuro"][0])
    c.hline(11, 20, 40, R["white"][6])
    c.hline(11, 20, 41, R["coolwhite"][5])
    c.set(11, 40, R["blue"][4])
    c.set(11, 41, R["blue"][3])
    for px in (13, 15, 17, 19):
        c.set(px, 41, R["kuro"][2])

    # 6) Front Tires & Undercarriage (y=43..46)
    for tx0, tx1 in ((4, 8), (23, 27)):
        for y in range(43, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                c.set(x, y, R["kuro"][2 if (x == tx0 + 1 and y <= 45) else 0])
    c.hline(9, 22, 44, R["ink"][0])

    out = OUT_DIR / "mc-prop-kr-porter-nose.png"
    return out, c.save(out)


# ---------------------------------------------------------------------------
# 6. mc-prop-kr-suv-white-nose.png (32x48, 2x3 car-nose)
# Flagship Pearl-White Korean SUV Nose with glossy reflective panoramic sunroof
# (NO black checkerboard rectangle!), silver roof rails, diagonal clamshell hood,
# boomerang LED DRLs, parametric diamond grille, white Korean plate & skid plate!
# ---------------------------------------------------------------------------

def build_suv_white_nose() -> tuple[Path, Image.Image]:
    c = Canvas(32, 48)
    _draw_nose_shadow_2step(c, x_left=3, x_right_body=28, y_top=8, y_bot=45)

    # 1) 3/4 Pearl-White SUV Roof (y=3..18, x=4..27) + Silver Roof Rails + Glossy Panoramic Sunroof
    for y in range(3, 19):
        dy = y - 3
        x0 = 6 if y == 3 else (5 if y == 4 else 4)
        x1 = 25 if y == 3 else (26 if y == 4 else 27)
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, R["coolwhite"][2 if y > 4 else 1])
            elif x == x1:
                c.set(x, y, R["coolwhite"][0])
            elif y == 3:
                c.set(x, y, R["coolwhite"][5 if x < 18 else 3])
            elif y == 18:
                c.set(x, y, R["white"][6] if x < 19 else R["coolwhite"][5])
            elif 9 <= x <= 22 and 7 <= y <= 14:
                # Glossy reflective automotive panoramic sunroof (smooth glass + twin sky ribbons!)
                if x in (9, 22) or y in (7, 14):
                    c.set(x, y, R["kuro"][0])
                elif y == 11:
                    c.set(x, y, R["kuro"][1])  # Sliding panel crossbar
                else:
                    diag = (x - 10) + (y - 8)
                    if diag in (2, 3, 4):
                        c.set(x, y, R["glass"][6 if diag == 3 else 4])
                    elif diag in (8, 9):
                        c.set(x, y, R["glass"][5 if diag == 8 else 3])
                    elif y < 11:
                        c.set(x, y, R["glass"][2 if x < 17 else 1])
                    else:
                        c.set(x, y, R["glass"][1] if x < 16 else R["tile"][1])
            else:
                shade = x + dy // 3
                if shade <= 17:
                    c.set(x, y, R["white"][6])
                elif shade <= 23:
                    c.set(x, y, R["coolwhite"][5])
                else:
                    c.set(x, y, R["coolwhite"][4 if x < 26 else 3])

    # Pearl-white shark-fin roof antenna (x=15..16, y=2..4)
    c.vline(15, 2, 4, R["white"][6])
    c.vline(16, 2, 4, R["coolwhite"][3])

    # Raised Anodized Silver Roof Rails (x=6..7 & x=24..25, y=4..17)
    for y in range(4, 18):
        mount = y in (4, 10, 17)
        c.set(6, y, R["kuro"][1] if mount else R["white"][6])
        c.set(7, y, R["steel"][4] if mount else R["steel"][5])
        c.set(24, y, R["steel"][5] if not mount else R["steel"][3])
        c.set(25, y, R["kuro"][1] if mount else R["steel"][4])

    # 2) Wide Sloped SUV Windshield (y=19..27, x=4..27) + Pearl-White Side Mirrors
    for y in range(19, 28):
        dy = y - 19
        for x in range(4, 28):
            if x == 4:
                c.set(x, y, R["white"][6] if y >= 22 else R["coolwhite"][4])
            elif x == 27:
                c.set(x, y, R["coolwhite"][0])
            elif x == 26:
                c.set(x, y, R["coolwhite"][3])
            elif x == 5 or y == 19:
                c.set(x, y, R["kuro"][0])
            elif y == 27:
                c.set(x, y, R["kuro"][2 if x in (8, 9, 10, 18, 19, 20) else 0])
            else:
                diag = (x - 6) + dy
                if y in (20, 21) and 15 <= x <= 16:
                    c.set(x, y, R["kuro"][1])  # ADAS camera housing
                elif y >= 25 and 18 <= x <= 23:
                    c.set(x, y, R["kuro"][2 if y == 25 else 0])  # LHD steering wheel
                elif diag in (3, 4, 5):
                    c.set(x, y, R["glass"][6 if diag == 4 else 5])
                elif diag in (11, 12):
                    c.set(x, y, R["glass"][5 if diag == 11 else 4])
                else:
                    c.set(x, y, R["glass"][2 if y <= 23 else 1])

    # Pearl-white SUV side mirrors with amber LED turn strips (x=1..3 & x=28..30, y=23..25)
    c.rect(1, 23, 3, 25, R["coolwhite"][5])
    c.hline(1, 3, 23, R["white"][6])
    c.set(1, 24, R["orange"][4])
    c.hline(2, 4, 25, R["kuro"][0])
    c.rect(28, 23, 30, 25, R["coolwhite"][3])
    c.set(30, 24, R["orange"][4])
    c.hline(27, 29, 25, R["kuro"][0])

    # 3) Sculpted Pearl-White Clamshell Hood (y=28..34, x=3..28) with Smooth 3D Dome Falloff
    for y in range(28, 35):
        dy = y - 28
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, R["coolwhite"][2])
            elif x == 28:
                c.set(x, y, R["coolwhite"][0])
            elif y == 28 and 4 <= x <= 27:
                c.set(x, y, R["white"][6] if x < 20 else R["coolwhite"][5])
            elif x == 8:
                c.set(x, y, R["coolwhite"][3])     # Left power-dome character crease
            elif x == 9 and y <= 32:
                c.set(x, y, R["white"][6])
            elif x == 23:
                c.set(x, y, R["coolwhite"][2])     # Right power-dome crease
            else:
                shade = x + dy * 2
                if shade <= 19:
                    c.set(x, y, R["white"][6])
                elif shade <= 25:
                    c.set(x, y, R["coolwhite"][5])
                else:
                    c.set(x, y, R["coolwhite"][4 if x < 25 else 3])

    c.hline(14, 17, 33, R["steel"][4])

    # 4) Boomerang LED DRL Fangs, Parametric Dark-Chrome Grille, White Plate & Skid Plate (y=35..43)
    for y in range(35, 44):
        for x in range(3, 29):
            if x in (3, 28) or y == 43:
                c.set(x, y, R["kuro"][0])
            else:
                c.set(x, y, R["coolwhite"][4 if x < 16 else 2])

    # Wide Dark-Chrome Parametric Grille (x=7..24, y=35..39)
    for y in range(35, 40):
        for x in range(7, 25):
            if y in (35, 39) or x in (7, 24):
                c.set(x, y, R["ink"][0])
            elif (x + y) % 2 == 0:
                c.set(x, y, R["tile"][2] if x < 16 else R["steel"][2])
            else:
                c.set(x, y, R["kuro"][0])

    # Signature Boomerang / Horizon Daytime LED Fangs (outer wings)
    fang_left = [
        (4, 35, R["white"][6]), (5, 35, R["white"][6]), (6, 35, R["glass"][6]), (7, 35, R["coolwhite"][5]),
        (5, 36, R["white"][6]), (6, 36, R["glass"][6]), (7, 36, R["glass"][5]),
        (6, 37, R["white"][6]), (7, 37, R["glass"][5]),
    ]
    for fx, fy, fcol in fang_left:
        c.set(fx, fy, fcol)
        c.set(31 - fx, fy, fcol)

    # Lower recessed vertical LED projector headlamp pods (x=4..6 & x=25..27, y=38..40)
    for px0 in (4, 25):
        c.rect(px0, 38, px0 + 2, 40, R["ink"][0])
        lx = px0 + 1
        c.set(lx, 38, R["white"][6])
        c.set(lx, 39, R["glass"][5])

    # Crisp White Korean License Plate with Blue Hologram Strip (x=11..20, y=39..40)
    c.rect(10, 39, 21, 41, R["kuro"][0])
    c.hline(11, 20, 39, R["white"][6])
    c.hline(11, 20, 40, R["coolwhite"][5])
    c.set(11, 39, R["blue"][4])
    c.set(11, 40, R["blue"][3])
    for px in (13, 15, 17, 19):
        c.set(px, 40, R["kuro"][2])

    # Brushed Silver Lower SUV Skid Plate with 3 Diffuser Slots (x=8..23, y=41..43)
    c.rect(4, 41, 7, 42, R["kuro"][1])
    c.rect(24, 41, 27, 42, R["kuro"][1])
    c.hline(8, 23, 41, R["kuro"][0])
    for x in range(8, 24):
        if x in (11, 15, 16, 20):
            c.set(x, 42, R["kuro"][1])
            c.set(x, 43, R["ink"][0])
        else:
            c.set(x, 42, R["white"][6] if x < 17 else R["coolwhite"][5])
            c.set(x, 43, R["steel"][4 if x < 17 else 3])

    # 5) Chunky SUV Front Tires & Undercarriage (y=42..46)
    for tx0, tx1 in ((3, 7), (24, 28)):
        for y in range(42, 47):
            for x in range(tx0, tx1 + 1):
                if y == 46 and x in (tx0, tx1):
                    continue
                tread = (x in (tx0 + 1, tx1 - 1)) and y in (43, 45)
                c.set(x, y, R["kuro"][2 if tread else 0])
    c.hline(8, 23, 44, R["kuro"][0])

    out = OUT_DIR / "mc-prop-kr-suv-white-nose.png"
    return out, c.save(out)


def _assert_all_cells_nonempty(im: Image.Image, filename: str) -> None:
    w, h = im.size
    empty = []
    for ry in range(h // 16):
        for rx in range(w // 16):
            if im.crop((rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)).getbbox() is None:
                empty.append((rx, ry))
    if empty:
        raise AssertionError(f"{filename} has empty 16x16 cells: {empty}")


def main() -> int:
    builders = [
        (build_porter_blue_r, "truck-side"),
        (build_hagwon_van_r, "truck-side"),
        (build_maeul_bus_r, "truck-side"),
        (build_parcel_truck_l, "truck-side"),
        (build_porter_nose, "truck-nose"),
        (build_suv_white_nose, "car-nose"),
    ]
    all_ok = True
    for fn, ucls in builders:
        path, im = fn()
        _assert_all_cells_nonempty(im, path.name)
        rep = verify_sprite(path, ALLOWED_RGB, forbid_pure_black=True, urban_class=ucls)
        ok = rep.ok and rep.unique_colors >= 24
        status = "PASS" if ok else f"FAIL ({', '.join(rep.errors)} colors={rep.unique_colors})"
        print(
            f"{rep.path.name:32s} {rep.width:2d}x{rep.height:2d}  "
            f"opaque={rep.opaque_pixels:4d}  colors={rep.unique_colors:2d}  "
            f"pv={rep.palette_violations}  av={rep.alpha_violations}  "
            f"pure_black={rep.pure_black_pixels}  sha256={rep.pixel_sha256[:12]}...  [{status}]"
        )
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
