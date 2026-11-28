#!/usr/bin/env python3
"""OGv2 Phase-2 Worker 03: Korean Subway Exit Number Totems & Street/River Railings (Pure 1-Pass).

Generates 6 1x pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-prop-kr-exit-1.png     (16x32) - Korean Seoul-Style Subway Exit 1 Totem Pole
  2. mc-prop-kr-exit-2.png     (16x32) - Korean Seoul-Style Subway Exit 2 Totem Pole
  3. mc-prop-kr-exit-3.png     (16x32) - Korean Seoul-Style Subway Exit 3 Totem Pole
  4. mc-prop-kr-exit-4.png     (16x32) - Korean Seoul-Style Subway Exit 4 Totem Pole
  5. mc-prop-kr-guardrail.png  (16x16) - Horizontally Tileable Korean Curb Safety Guardrail
  6. mc-prop-kr-river-rail.png (16x16) - Horizontally Tileable Korean Cheonbyeon Wood/Cable Railing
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


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa = max(0, x0)
        xb = min(self.w - 1, x1)
        ya = max(0, y0)
        yb = min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        accent: tuple[int, int, int, int] | None = None,
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.dot(x0 + dx, y0 + dy, fg)
                elif ch == "+" and accent is not None:
                    self.dot(x0 + dx, y0 + dy, accent)


# Crisp bold 7-row exit numerals (1..4) tuned for 9x9 yellow Seoul Metro exit plaques (x=3..11, y=12..20)
EXIT_NUMERALS: dict[int, tuple[int, list[str]]] = {
    1: (
        5,
        [
            "..##.",
            ".###.",
            "#.##.",
            "..##.",
            "..##.",
            "..##.",
            ".####",
        ],
    ),
    2: (
        5,
        [
            ".###.",
            "#..##",
            "...##",
            "..##.",
            ".##..",
            "##...",
            "#####",
        ],
    ),
    3: (
        5,
        [
            ".###.",
            "#..##",
            "...##",
            ".###.",
            "...##",
            "#..##",
            ".###.",
        ],
    ),
    4: (
        4,
        [
            "...##.",
            "..###.",
            ".#.##.",
            "#..##.",
            "######",
            "...##.",
            "...##.",
        ],
    ),
}

# Wayfinding directional arrow icons (3x3) for lower Hangul direction panel (no English)
EXIT_ARROWS: dict[int, list[str]] = {
    1: [
        ".#.",
        "###",
        ".#.",
    ],
    2: [
        ".#.",
        "..#",
        "###",
    ],
    3: [
        ".#.",
        "#..",
        "###",
    ],
    4: [
        "###",
        ".#.",
        ".#.",
    ],
}


# ==============================================================================
# 1..4. mc-prop-kr-exit-{1..4}.png (16x32)
# ==============================================================================
def gen_subway_exit_totem(num: int) -> Canvas:
    cv = Canvas(16, 32)

    # --- 3/4 Brushed-Steel & Solar Top Cap (y=1..4, visible horizontal top plane) ---
    cv.hline(3, 12, 1, P["steel"][2])
    cv.hline(4, 11, 1, P["steel"][4])

    # Top plane rows y=2..3 with recessed emerald/teal metro sensor module
    cv.hline(2, 12, 2, P["steel"][5])
    cv.dot(2, 2, P["steel"][2])
    cv.dot(12, 2, P["steel"][3])
    cv.dot(13, 2, P["kuro"][1])
    cv.hline(5, 9, 2, P["green"][2])
    cv.hline(6, 8, 2, P["teal"][4])

    cv.hline(2, 12, 3, P["steel"][4])
    cv.dot(2, 3, P["steel"][2])
    cv.dot(12, 3, P["steel"][2])
    cv.dot(13, 3, P["kuro"][0])
    cv.hline(5, 9, 3, P["green"][3])
    cv.dot(6, 3, P["teal"][5])

    # Front top-cap bevel lip (y=4)
    cv.hline(3, 10, 4, P["white"][5])
    cv.dot(2, 4, P["steel"][3])
    cv.dot(11, 4, P["steel"][5])
    cv.dot(12, 4, P["steel"][2])
    cv.dot(13, 4, P["kuro"][0])

    # --- Main Dark-Charcoal Vertical Monolith Body (x=2..13, y=5..26) ---
    # Left contour x=2, front face x=3..11 (9px wide, center=7), 3/4 right depth x=12, right contour x=13
    cv.rect(3, 5, 11, 26, P["kuro"][1])
    cv.vline(2, 5, 26, P["kuro"][2])
    cv.vline(3, 5, 26, P["kuro"][2])
    cv.vline(12, 5, 26, P["kuro"][0])
    cv.vline(13, 5, 26, P["kuro"][0])
    # Subtle metallic highlight along upper right depth edge
    cv.vline(12, 5, 10, P["steel"][1])

    # --- Upper Metro Emblem & Emerald Line-2 Header (y=5..11) ---
    # Subtle charcoal header recess (x=4..10, y=5..10)
    cv.rect(4, 5, 10, 10, P["kuro"][1])
    # Circular Korean Metro Emblem (5x5 octo-circle at x=5..9, y=6..10, centered at x=7, y=8)
    cv.hline(6, 8, 6, P["green"][4])
    cv.dot(6, 6, P["green"][5])
    cv.hline(5, 9, 7, P["white"][6])
    cv.dot(5, 7, P["green"][4])
    cv.dot(9, 7, P["green"][3])
    # Interlocking green/blue/white metro track motif inside circle
    cv.dot(5, 8, P["green"][4])
    cv.dot(6, 8, P["green"][5])
    cv.dot(7, 8, P["white"][6])
    cv.dot(8, 8, P["blue"][4])
    cv.dot(9, 8, P["blue"][3])
    cv.hline(5, 9, 9, P["coolwhite"][5])
    cv.dot(5, 9, P["blue"][4])
    cv.dot(9, 9, P["green"][3])
    cv.hline(6, 8, 10, P["blue"][4])
    cv.dot(8, 10, P["green"][3])

    # Illuminated Seoul Line-2 Emerald Band (y=11, wraps onto x=12 side face)
    cv.hline(3, 6, 11, P["green"][5])
    cv.hline(7, 9, 11, P["green"][4])
    cv.hline(10, 11, 11, P["green"][3])
    cv.dot(12, 11, P["green"][1])

    # --- Bright Yellow Exit Number Plaque (x=3..11, y=12..20, wraps onto x=12) ---
    cv.rect(3, 12, 11, 20, P["yellow"][4])
    cv.hline(3, 9, 12, P["yellow"][5])
    cv.vline(3, 12, 19, P["yellow"][5])
    cv.vline(11, 13, 20, P["yellow"][3])
    cv.hline(3, 10, 20, P["yellow"][3])
    cv.dot(11, 20, P["yellow"][2])
    # 3/4 right side wrap of yellow backlit acrylic block at x=12
    cv.vline(12, 13, 19, P["yellow"][2])
    cv.dot(12, 12, P["yellow"][1])
    cv.dot(12, 20, P["yellow"][1])

    # Crisp dark charcoal numeral 1..4 inside yellow plaque
    nx0, nrows = EXIT_NUMERALS[num]
    cv.bitmap(nx0, 13, nrows, P["kuro"][0])

    # --- Lower Hangul Station/Direction Bars Panel (y=21..26, zero English) ---
    cv.hline(3, 12, 21, P["kuro"][0])
    cv.rect(3, 22, 11, 25, P["kuro"][1])
    cv.vline(12, 22, 25, P["steel"][0])

    # Wayfinding arrow icon on left (x=4..6, y=22..24)
    arrow_rows = EXIT_ARROWS[num]
    if num == 1:
        # Upward arrow ↑
        cv.dot(5, 22, P["white"][6])
        cv.hline(4, 6, 23, P["white"][6])
        cv.dot(5, 24, P["coolwhite"][4])
    elif num == 2:
        # Rightward arrow →
        cv.dot(5, 22, P["coolwhite"][4])
        cv.hline(4, 6, 23, P["white"][6])
        cv.dot(5, 24, P["coolwhite"][4])
        cv.dot(4, 22, P["kuro"][1])
    elif num == 3:
        # Leftward arrow ←
        cv.dot(5, 22, P["coolwhite"][4])
        cv.hline(4, 6, 23, P["white"][6])
        cv.dot(5, 24, P["coolwhite"][4])
        cv.dot(6, 22, P["kuro"][1])
    else:
        # Up-left / forward arrow
        _ = arrow_rows
        cv.hline(4, 5, 22, P["white"][6])
        cv.dot(4, 23, P["white"][6])
        cv.dot(6, 24, P["coolwhite"][4])
        cv.dot(5, 23, P["coolwhite"][5])

    # Segmented Hangul syllable-cadence direction bars on right (x=7..10, y=22..25)
    cv.hline(8, 10, 22, P["white"][6])
    cv.dot(7, 23, P["coolwhite"][4])
    cv.hline(9, 10, 23, P["coolwhite"][5])
    # Line color pips + Hangul sub-direction bar at y=25
    cv.hline(4, 5, 25, P["green"][4])
    transfer_col = (
        P["blue"][4] if num in (1, 3) else P["orange"][4]
    )
    cv.dot(6, 25, transfer_col)
    cv.hline(8, 10, 25, P["coolwhite"][3])

    # Brushed stainless lower collar (y=26)
    cv.hline(2, 10, 26, P["steel"][4])
    cv.dot(3, 26, P["steel"][5])
    cv.dot(11, 26, P["steel"][3])
    cv.dot(12, 26, P["steel"][1])

    # --- Anchored 3/4 Steel & Granite Sidewalk Plinth Base (y=27..31) ---
    # 3/4 Plinth top ledge (y=27)
    cv.hline(2, 11, 27, P["steel"][5])
    cv.dot(1, 27, P["steel"][2])
    cv.hline(3, 8, 27, P["steel"][6])
    cv.dot(12, 27, P["steel"][3])
    cv.dot(13, 27, P["steel"][1])

    # Flared anchor flange with stainless bolt glints (y=28)
    cv.hline(1, 13, 28, P["steel"][3])
    cv.dot(1, 28, P["steel"][1])
    cv.dot(3, 28, P["white"][5])
    cv.dot(10, 28, P["white"][5])
    cv.hline(12, 13, 28, P["steel"][2])
    cv.dot(14, 28, P["kuro"][0])

    # Heavy dark plinth vertical riser + cast ground shadow (y=29..31)
    cv.hline(2, 11, 29, P["steel"][2])
    cv.hline(2, 5, 29, P["steel"][3])
    cv.dot(1, 29, P["kuro"][0])
    cv.hline(12, 13, 29, P["kuro"][1])
    cv.dot(14, 29, P["kuro"][0])
    cv.dot(15, 29, P["pavement"][0])

    cv.hline(1, 13, 30, P["kuro"][0])
    cv.hline(14, 15, 30, P["pavement"][0])
    cv.hline(3, 14, 31, P["pavement"][0])

    return cv


def gen_exit_1() -> Canvas:
    return gen_subway_exit_totem(1)


def gen_exit_2() -> Canvas:
    return gen_subway_exit_totem(2)


def gen_exit_3() -> Canvas:
    return gen_subway_exit_totem(3)


def gen_exit_4() -> Canvas:
    return gen_subway_exit_totem(4)


# ==============================================================================
# 5. mc-prop-kr-guardrail.png (16x16, horizontally seamless x=0..15)
# ==============================================================================
def gen_guardrail() -> Canvas:
    """Horizontally tileable Korean boulevard pedestrian curb safety fence.

    Periodic layout (repeats every 8px / 16px seamlessly across x=15 -> x=0):
      - Seam post: x=15 (left lit half) + x=0 (right shaded half) = 2px post
      - Open Bay A: x=1..6 (6px wide, diagonal '\\' lattice bar, transparent around)
      - Center post: x=7 (left lit half) + x=8 (right shaded half) = 2px post with yellow reflector tab
      - Open Bay B: x=9..14 (6px wide, diagonal '/' lattice bar, transparent around)
    """
    cv = Canvas(16, 16)

    # --- 3/4 Post Top Caps (y=2, protruding 1px above upper rail) ---
    cv.dot(15, 2, P["steel"][6])
    cv.dot(0, 2, P["steel"][4])
    cv.dot(7, 2, P["steel"][6])
    cv.dot(8, 2, P["steel"][4])

    # --- Upper Tubular Rail (y=3..5, seamless across x=0..15) ---
    # 3/4 silver specular top edge (y=3)
    cv.hline(1, 6, 3, P["steel"][6])
    cv.hline(2, 4, 3, P["white"][5])
    cv.hline(9, 14, 3, P["steel"][6])
    cv.hline(10, 12, 3, P["white"][5])
    # Post collars at y=3
    cv.dot(15, 3, P["kuro"][3])
    cv.dot(0, 3, P["kuro"][1])
    cv.dot(7, 3, P["kuro"][3])
    cv.dot(8, 3, P["kuro"][1])

    # Cylindrical rail face (y=4) & dark underside (y=5) across open bays
    cv.hline(1, 6, 4, P["steel"][4])
    cv.dot(1, 4, P["steel"][3])
    cv.dot(6, 4, P["steel"][3])
    cv.hline(9, 14, 4, P["steel"][4])
    cv.dot(9, 4, P["steel"][3])
    cv.dot(14, 4, P["steel"][3])

    cv.hline(1, 6, 5, P["kuro"][1])
    cv.hline(9, 14, 5, P["kuro"][1])

    # Seam post upper sleeve (x=15, 0 at y=4..5)
    cv.dot(15, 4, P["steel"][5])
    cv.dot(0, 4, P["kuro"][1])
    cv.dot(15, 5, P["kuro"][2])
    cv.dot(0, 5, P["kuro"][0])

    # Bright Yellow Korean Traffic Reflector Tab on center post (x=7..8, y=4..5)
    cv.dot(7, 4, P["yellow"][5])
    cv.dot(8, 4, P["yellow"][4])
    cv.dot(7, 5, P["orange"][4])
    cv.dot(8, 5, P["yellow"][3])

    # --- Vertical Dark-Charcoal Steel Posts (y=6..13) ---
    cv.vline(15, 6, 13, P["kuro"][2])
    cv.vline(0, 6, 13, P["kuro"][0])
    cv.vline(7, 6, 13, P["kuro"][2])
    cv.vline(8, 6, 13, P["kuro"][0])

    # --- Diagonal Truss Lattice Bars in Transparent Bays (y=6..10) ---
    # Bay A (x=1..6, y=6..10): '\' diagonal bar with top-left silver sheen
    for i in range(5):
        y = 6 + i
        x_lit = 1 + i
        x_shd = 2 + i
        cv.dot(x_lit, y, P["steel"][5] if i < 3 else P["steel"][4])
        cv.dot(x_shd, y, P["kuro"][2] if i < 3 else P["kuro"][1])

    # Bay B (x=9..14, y=6..10): '/' diagonal bar with top-left silver sheen
    for i in range(5):
        y = 6 + i
        x_lit = 13 - i
        x_shd = 14 - i
        cv.dot(x_lit, y, P["steel"][5] if i < 3 else P["steel"][4])
        cv.dot(x_shd, y, P["kuro"][2] if i < 3 else P["kuro"][1])

    # --- Lower Tubular Rail (y=11..12, seamless across x=0..15) ---
    cv.hline(1, 6, 11, P["steel"][5])
    cv.hline(2, 5, 11, P["steel"][6])
    cv.hline(9, 14, 11, P["steel"][5])
    cv.hline(10, 13, 11, P["steel"][6])
    # Post sleeves at y=11
    cv.dot(15, 11, P["steel"][3])
    cv.dot(0, 11, P["kuro"][1])
    cv.dot(7, 11, P["steel"][3])
    cv.dot(8, 11, P["kuro"][1])

    cv.hline(1, 6, 12, P["kuro"][1])
    cv.hline(9, 14, 12, P["kuro"][1])
    cv.dot(15, 12, P["kuro"][2])
    cv.dot(0, 12, P["kuro"][0])
    cv.dot(7, 12, P["kuro"][2])
    cv.dot(8, 12, P["kuro"][0])

    # --- Curb Anchor Baseplates & Contact Shadows (y=14..15, open gap beneath rail) ---
    # Center post 4px baseplate (x=6..9)
    cv.dot(6, 14, P["steel"][4])
    cv.dot(7, 14, P["steel"][5])
    cv.dot(8, 14, P["steel"][2])
    cv.dot(9, 14, P["kuro"][0])
    cv.hline(6, 7, 15, P["kuro"][0])
    cv.hline(8, 9, 15, P["pavement"][0])

    # Seam post 4px baseplate (x=14, 15, 0, 1 -> fuses seamlessly across tile edge!)
    cv.dot(14, 14, P["steel"][4])
    cv.dot(15, 14, P["steel"][5])
    cv.dot(0, 14, P["steel"][2])
    cv.dot(1, 14, P["kuro"][0])
    cv.hline(14, 15, 15, P["kuro"][0])
    cv.hline(0, 1, 15, P["pavement"][0])

    return cv


# ==============================================================================
# 6. mc-prop-kr-river-rail.png (16x16, horizontally seamless x=0..15)
# ==============================================================================
def gen_river_rail() -> Canvas:
    """Horizontally tileable Korean cheonbyeon stream-side boardwalk railing.

    Periodic layout (3px stanchion + 5px bay + 3px stanchion + 5px bay = 16px):
      - Continuous warm cedar/teak top handrail (y=1..5) with bright 2px 3/4 top plane (y=2..3)
      - Dark steel stanchions at x=2..4 and x=10..12
      - Twin stainless tension cables at y=8 and y=11 across open transparent bays
    """
    cv = Canvas(16, 16)

    # --- Warm Cedar/Teak Top Handrail (y=1..5, seamless x=0..15) ---
    # Rear upper contour edge (y=1)
    cv.hline(0, 15, 1, P["cedar"][2])
    cv.dot(7, 1, P["cedar"][1])   # timber scarf joint tick
    cv.dot(3, 1, P["steel"][3])   # recessed saddle pin
    cv.dot(11, 1, P["steel"][3])

    # 2px 3/4 Horizontal Top Plane of Planed Cedar Handrail (y=2..3)
    cv.hline(0, 15, 2, P["cedar"][6])
    for gx in (0, 6, 7, 13):
        cv.dot(gx, 2, P["cedar"][5])
    # Brass/steel countersunk fastener glints above stanchions
    cv.dot(3, 2, P["cedar"][4])
    cv.dot(11, 2, P["cedar"][4])

    cv.hline(0, 15, 3, P["cedar"][5])
    for hx in (1, 2, 5, 9, 10, 14, 15):
        cv.dot(hx, 3, P["cedar"][6])
    cv.dot(7, 3, P["cedar"][3])

    # Vertical Front Face of Cedar Handrail (y=4)
    cv.hline(0, 15, 4, P["cedar"][4])
    for sx in (2, 3, 4, 10, 11, 12):
        cv.dot(sx, 4, P["cedar"][3])
    cv.dot(7, 4, P["cedar"][2])

    # Shaded Timber Underside + Steel Stanchion Saddle Brackets (y=5)
    cv.hline(0, 15, 5, P["wood"][1])
    for sx in (2, 10):
        cv.dot(sx, 5, P["steel"][2])
        cv.dot(sx + 1, 5, P["steel"][4])
        cv.dot(sx + 2, 5, P["kuro"][0])

    # --- Twin Horizontal Stainless Tension Cables (y=8 and y=11, seamless x=0..15) ---
    # Open bays are x=0..1, x=5..9, x=13..15 (each 5px wide across tile seam!)
    # Upper tension cable (y=8)
    for bx in (0, 1, 5, 6, 7, 8, 9, 13, 14, 15):
        cv.dot(bx, 8, P["steel"][5])
    for gx in (0, 6, 7, 14):
        cv.dot(gx, 8, P["steel"][6])
    for tx in (1, 5, 9, 13):
        cv.dot(tx, 8, P["steel"][3])  # threaded cable turnbuckle ends

    # Lower tension cable (y=11)
    for bx in (0, 1, 5, 6, 7, 8, 9, 13, 14, 15):
        cv.dot(bx, 11, P["steel"][4])
    for gx in (0, 6, 7, 14):
        cv.dot(gx, 11, P["steel"][5])
    for tx in (1, 5, 9, 13):
        cv.dot(tx, 11, P["steel"][2])

    # --- Dark Powder-Coated Steel Stanchions (x=2..4 and x=10..12, y=6..13) ---
    for sx in (2, 10):
        cv.vline(sx, 6, 9, P["steel"][3])
        cv.vline(sx, 10, 13, P["steel"][2])
        cv.vline(sx + 1, 6, 13, P["kuro"][2])
        cv.vline(sx + 2, 6, 13, P["kuro"][0])
        # Stainless cable-pass-through eyelets on stanchion center
        cv.dot(sx + 1, 8, P["steel"][6])
        cv.dot(sx + 1, 11, P["steel"][5])

    # --- Bolted Boardwalk Deck Baseplates & Contact Shadows (y=14..15) ---
    # 5px baseplates at x=1..5 and x=9..13 (3px gap at x=6..8 and 3px gap at x=14,15,0)
    for sx in (2, 10):
        bx = sx - 1
        cv.dot(bx, 14, P["steel"][4])
        cv.dot(bx + 1, 14, P["steel"][3])
        cv.dot(bx + 2, 14, P["kuro"][2])
        cv.dot(bx + 3, 14, P["steel"][4])
        cv.dot(bx + 4, 14, P["kuro"][0])

        cv.dot(bx, 15, P["kuro"][1])
        cv.hline(bx + 1, bx + 3, 15, P["kuro"][0])
        cv.hline(bx + 4, bx + 5, 15, P["pavement"][0])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-prop-kr-exit-1.png", gen_exit_1),
        ("mc-prop-kr-exit-2.png", gen_exit_2),
        ("mc-prop-kr-exit-3.png", gen_exit_3),
        ("mc-prop-kr-exit-4.png", gen_exit_4),
        ("mc-prop-kr-guardrail.png", gen_guardrail),
        ("mc-prop-kr-river-rail.png", gen_river_rail),
    ]

    failed = False
    print(f"{'Sprite':<28} {'Size':<8} {'Opaque':>7} {'Colors':>7} {'PV':>4} {'AV':>4} {'Black':>6}  {'SHA256'}")
    print("-" * 136)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<28} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6}  {rep.pixel_sha256}  [{status}]"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
