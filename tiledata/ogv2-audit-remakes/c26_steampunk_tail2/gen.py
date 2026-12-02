#!/usr/bin/env python3
"""1-pass Carbon Medium (`object-gen-v2`) generator for `c26_steampunk_tail2` (7 pieces).

Victorian brass-and-iron steampunk (`steampunk_city`) prop remakes:
1. sp-ogv2-gauge-wall.png  (16x16, 1x1)
2. sp-ogv2-sack.png        (16x16, 1x1)
3. sp-ogv2-stack-smoke.png (32x48, 2x3)
4. sp-ogv2-tool-rack.png   (32x16, 2x1)
5. sp-ogv2-valve-wheel.png (16x16, 1x1)
6. sp-ogv2-minecart.png    (16x16, 1x1)
7. sp-ogv2-rowboat.png     (32x16, 2x1)

Strict compliance:
- 100% locked palette from `harness/object-gen-v2/palettes/fable-city.json` (`pv == 0`)
- Binary alpha strictly 0 or 255 (`av == 0`)
- Zero pure black `#000000` (`0px`); material-tinted dark outlines only
- True 3/4 top-down RPG perspective with top-left lighting & grounded shadows
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for hx in hexes:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[Color]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.grid: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def px(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = self.c(ramp, idx)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, ramp, idx)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, ramp, idx)

    def rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, ramp, idx)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, ramp: str, idx: int) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                dx = (x - cx) / rx if rx > 0 else 0.0
                dy = (y - cy) / ry if ry > 0 else 0.0
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, ramp, idx)

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([col for row in self.grid for col in row])
        out = OUT_DIR / filename
        img.save(out, format="PNG")
        return out


# ==============================================================================
# 1. sp-ogv2-gauge-wall.png (16x16, 1x1)
# ==============================================================================
def build_gauge_wall(ramps: dict[str, list[Color]]) -> Path:
    cv = Canvas(16, 16, ramps)

    # Wall drop shadow (bottom-right of dark-iron mounting plate & pipe manifold)
    cv.vline(14, 3, 13, "ink", 0)
    cv.hline(3, 13, 14, "ink", 0)
    cv.px(13, 13, "kuro", 0)
    cv.px(9, 15, "ink", 0)

    # Riveted dark-iron wall mounting plate (x=1..13, y=2..13)
    cv.rect(2, 2, 13, 13, "kuro", 1)
    cv.hline(2, 12, 2, "steel", 3)
    cv.vline(1, 3, 12, "steel", 3)
    cv.vline(13, 3, 12, "kuro", 0)
    cv.hline(2, 12, 13, "kuro", 0)
    # 4 corner mounting rivets on iron backplate
    cv.px(2, 3, "steel", 5)
    cv.px(12, 3, "steel", 4)
    cv.px(2, 12, "steel", 4)
    cv.px(12, 12, "kuro", 3)

    # Top curved brass equalizer manifold pipe & pressure bleed finial (x=4..11, y=0..3)
    cv.px(7, 0, "yellow", 5)
    cv.px(8, 0, "orange", 3)
    cv.hline(5, 10, 1, "yellow", 4)
    cv.px(6, 1, "yellow", 5)
    cv.px(10, 1, "orange", 3)
    cv.px(4, 2, "yellow", 5)
    cv.px(5, 2, "orange", 3)
    cv.px(10, 2, "orange", 4)
    cv.px(11, 2, "orange", 2)
    cv.px(11, 3, "orange", 3)

    # Bottom brass & copper manifold pipes + central crimson shutoff valve (y=11..15)
    cv.px(4, 11, "yellow", 4)
    cv.px(5, 11, "orange", 2)
    cv.px(10, 11, "orange", 3)
    cv.px(11, 11, "orange", 1)
    cv.hline(4, 11, 12, "yellow", 3)
    cv.px(4, 12, "yellow", 4)
    cv.px(11, 12, "orange", 2)
    cv.hline(5, 10, 13, "orange", 1)
    # Vertical main wall steam riser (x=7..8, y=12..15) + mini crimson T-cock
    cv.vline(7, 12, 15, "yellow", 4)
    cv.vline(8, 12, 15, "orange", 2)
    cv.hline(6, 9, 14, "orange", 3)
    cv.px(6, 14, "yellow", 5)
    cv.px(9, 14, "orange", 1)
    # Tiny crimson shutoff handle at (6..9, 12)
    cv.px(6, 12, "red", 4)
    cv.px(7, 12, "yellow", 5)
    cv.px(8, 12, "red", 3)
    cv.px(9, 12, "maple", 1)

    # --- Left Larger Primary Brass Dial Gauge (x=1..8, y=3..10, 8x8 round bezel) ---
    # Bezel top & bottom arcs
    cv.px(3, 3, "yellow", 5)
    cv.px(4, 3, "yellow", 4)
    cv.px(5, 3, "yellow", 4)
    cv.px(6, 3, "orange", 3)

    cv.px(2, 4, "yellow", 5)
    cv.px(7, 4, "orange", 3)
    cv.px(2, 9, "orange", 3)
    cv.px(7, 9, "orange", 0)

    cv.px(3, 10, "orange", 2)
    cv.px(4, 10, "yellow", 2)
    cv.px(5, 10, "orange", 1)
    cv.px(6, 10, "orange", 0)

    # Bezel left & right arcs (y=5..8)
    cv.px(1, 5, "yellow", 5)
    cv.px(1, 6, "yellow", 4)
    cv.px(1, 7, "yellow", 3)
    cv.px(1, 8, "orange", 3)
    cv.px(8, 5, "orange", 2)
    cv.px(8, 6, "orange", 2)
    cv.px(8, 7, "orange", 1)
    cv.px(8, 8, "orange", 0)

    # Left gauge cream dial face + glass specular + red indicator needle
    cv.hline(3, 6, 4, "cream", 4)
    cv.px(3, 4, "cream", 3)  # inner top bezel shadow
    for y in range(5, 9):
        cv.hline(2, 7, y, "cream", 5 if y <= 7 else 4)
    cv.hline(3, 6, 9, "cream", 3)
    cv.px(6, 8, "cream", 3)
    cv.px(7, 8, "cream", 2)
    # Dial calibration ticks
    cv.px(2, 7, "kuro", 2)
    cv.px(7, 6, "kuro", 2)
    # Crisp glass specular highlight top-left of dial
    cv.px(2, 5, "white", 6)
    cv.px(3, 5, "glass", 6)
    cv.px(2, 6, "glass", 6)
    # Red pressure needle pointing upper-right + dark pivot pin
    cv.px(4, 7, "kuro", 1)
    cv.px(5, 6, "red", 3)
    cv.px(6, 5, "red", 4)

    # --- Right Secondary Copper/Brass Dial Gauge (x=8..14, y=4..10, 7x7 round bezel) ---
    cv.px(10, 4, "orange", 5)
    cv.px(11, 4, "orange", 4)
    cv.px(12, 4, "orange", 3)

    cv.px(9, 5, "orange", 5)
    cv.px(13, 5, "orange", 2)
    cv.px(9, 9, "orange", 2)
    cv.px(13, 9, "brick", 0)

    cv.px(10, 10, "orange", 1)
    cv.px(11, 10, "orange", 1)
    cv.px(12, 10, "brick", 0)

    cv.px(8, 6, "yellow", 4)
    cv.px(8, 7, "orange", 3)
    cv.px(8, 8, "orange", 2)
    cv.px(14, 6, "brick", 1)
    cv.px(14, 7, "brick", 0)
    cv.px(14, 8, "brick", 0)

    # Right gauge cream dial face + glass specular + red needle
    cv.hline(10, 12, 5, "cream", 5)
    for y in range(6, 9):
        cv.hline(9, 13, y, "cream", 5 if y <= 7 else 3)
    cv.hline(10, 12, 9, "cream", 3)
    cv.px(13, 7, "kuro", 2)  # calibration tick
    cv.px(13, 8, "cream", 2)
    # Specular dot
    cv.px(10, 5, "white", 6)
    cv.px(9, 6, "glass", 6)
    # Red needle pointing up-left/up-right + pivot
    cv.px(11, 7, "kuro", 1)
    cv.px(12, 6, "red", 4)
    cv.px(12, 5, "red", 3)

    return cv.save("sp-ogv2-gauge-wall.png")


# ==============================================================================
# 2. sp-ogv2-sack.png (16x16, 1x1)
# ==============================================================================
def build_sack(ramps: dict[str, list[Color]]) -> Path:
    cv = Canvas(16, 16, ramps)

    # Grounded bottom-right shadow
    cv.hline(3, 14, 14, "ink", 0)
    cv.hline(4, 13, 15, "ink", 0)
    cv.px(14, 13, "ink", 0)
    cv.rect(4, 13, 12, 14, "kuro", 0)

    # Plump 3/4 woven burlap sack belly (y=7..14, x=2..13)
    row_spans = {
        7: (3, 12),   # rope-cinched waist
        8: (2, 13),   # upper shoulder bulge
        9: (2, 13),
        10: (2, 13),
        11: (2, 13),
        12: (2, 13),
        13: (3, 12),
        14: (4, 11),
    }
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            if y == 14:
                cv.px(x, y, "darkwood", 0)
                continue
            if x == xl:
                cv.px(x, y, "wood", 1)
                continue
            if x == xr:
                cv.px(x, y, "darkwood", 0)
                continue
            if y == 13 and x in (xl + 1, xr - 1):
                cv.px(x, y, "darkwood", 1)
                continue

            # Woven burlap shading (top-left warm tan/ochre -> bottom-right umber)
            weave = (x + y) % 2
            if x <= 5:
                if y <= 10:
                    cv.px(x, y, "cedar", 5 if weave == 0 else 4)
                else:
                    cv.px(x, y, "cedar", 4 if weave == 0 else 3)
            elif x <= 8:
                if y <= 10:
                    cv.px(x, y, "cedar" if weave == 0 else "soil", 4)
                else:
                    cv.px(x, y, "wood", 4 if weave == 0 else 3)
            elif x <= 10:
                cv.px(x, y, "wood", 3 if weave == 0 else 2)
            else:
                cv.px(x, y, "wood" if y <= 10 else "darkwood", 2)

    # Diagonal fabric tension creases radiating down from waist tie
    cv.px(5, 8, "wood", 3)
    cv.px(4, 9, "wood", 3)
    cv.px(7, 8, "wood", 2)
    cv.px(7, 9, "wood", 2)
    cv.px(8, 10, "wood", 2)

    # Vertical stitched burlap side seam with pale hemp cross-stitches (x=5..6, y=9..13)
    for sy in range(9, 13):
        cv.px(6, sy, "wood", 2)
    cv.px(5, 10, "straw", 4)
    cv.px(6, 10, "straw", 3)
    cv.px(5, 12, "straw", 4)
    cv.px(6, 12, "straw", 2)

    # Twisted hemp rope tie around waist (y=6..7, x=3..12) + front knot & hanging tails
    for x in range(3, 13):
        if x == 3:
            cv.px(x, 7, "wood", 1)
        elif x == 12:
            cv.px(x, 7, "darkwood", 0)
        elif x <= 6:
            cv.px(x, 7, "straw", 5 if x % 2 == 0 else 4)
        elif x <= 9:
            cv.px(x, 7, "straw", 4 if x % 2 == 0 else 3)
        else:
            cv.px(x, 7, "straw", 2)
    # Tied knot at x=8..9, y=7..9 with shadow
    cv.px(8, 7, "straw", 5)
    cv.px(9, 8, "straw", 4)
    cv.px(10, 9, "straw", 3)
    cv.px(8, 8, "straw", 3)
    cv.px(8, 9, "straw", 2)
    cv.px(9, 9, "wood", 1)
    cv.px(10, 10, "wood", 1)

    # --- Folded-Open Ruffled Burlap Rim & Golden Grain Mound in 3/4 Top-Down (y=1..6) ---
    # Back ruffled burlap collar (y=1..2, x=3..12)
    for x in (4, 5, 7, 8, 10, 11):
        cv.px(x, 1, "cedar", 4 if x < 9 else 3)
    cv.px(3, 1, "wood", 2)
    cv.px(6, 1, "wood", 2)
    cv.px(9, 1, "wood", 2)
    cv.px(12, 1, "wood", 1)

    cv.hline(2, 13, 2, "cedar", 3)
    cv.px(2, 2, "wood", 1)
    cv.px(3, 2, "cedar", 5)
    cv.px(12, 2, "wood", 2)
    cv.px(13, 2, "darkwood", 1)

    # Left & right rolled burlap rim sides (y=3..5)
    for y in (3, 4, 5):
        cv.px(2, y, "wood", 1)
        cv.px(3, y, "cedar", 5 if y <= 4 else 6)
        cv.px(12, y, "cedar" if y == 3 else "wood", 3)
        cv.px(13, y, "darkwood", 1)

    # Rich Golden Wheat / Grain Mound heaped inside open 3/4 mouth (x=4..11, y=2..5)
    grain_rows = {
        2: [("yellow", 4), ("yellow", 5), ("yellow", 5), ("yellow", 4), ("orange", 4), ("yellow", 3)],  # x=5..10
        3: [("yellow", 4), ("yellow", 5), ("yellow", 5), ("orange", 4), ("yellow", 4), ("yellow", 3), ("orange", 3), ("yellow", 2)],  # x=4..11
        4: [("yellow", 5), ("orange", 4), ("yellow", 5), ("yellow", 4), ("orange", 3), ("yellow", 3), ("orange", 2), ("yellow", 1)],  # x=4..11
        5: [("orange", 3), ("yellow", 4), ("orange", 3), ("yellow", 3), ("orange", 2), ("yellow", 1)],  # x=5..10
    }
    for y, cols in grain_rows.items():
        x_start = 5 if len(cols) == 6 else 4
        for i, (r_name, r_idx) in enumerate(cols):
            cv.px(x_start + i, y, r_name, r_idx)

    # Front rolled-over ruffled burlap cuff framing the grain mound (y=5..6, x=2..13)
    front_ruffle_y5 = {3: ("cedar", 6), 4: ("cedar", 5), 7: ("cedar", 5), 11: ("cedar", 3)}
    for x, (rn, ri) in front_ruffle_y5.items():
        cv.px(x, 5, rn, ri)

    for x in range(2, 14):
        if x == 2:
            cv.px(x, 6, "wood", 1)
        elif x == 13:
            cv.px(x, 6, "darkwood", 0)
        elif x <= 6:
            cv.px(x, 6, "cedar", 5 if x in (4, 5) else 4)
        elif x <= 9:
            cv.px(x, 6, "cedar", 4 if x == 8 else 3)
        else:
            cv.px(x, 6, "wood", 3 if x == 10 else 2)

    return cv.save("sp-ogv2-sack.png")


# ==============================================================================
# 3. sp-ogv2-stack-smoke.png (32x48, 2x3)
# ==============================================================================
def build_stack_smoke(ramps: dict[str, list[Color]]) -> Path:
    cv = Canvas(32, 48, ramps)

    # --- 1) Bottom-Center Victorian Brick & Sooty Cast-Iron Smokestack Crown ---
    # Centered around cx = 13.5 (x=6..21, y=29..47) so smoke curls upward-right gracefully
    # Opaque base collar ground/rooftop shadow (x=7..24, y=45..47)
    cv.ellipse_fill(15.0, 45.8, 8.8, 1.8, "asphalt", 0)
    cv.ellipse_fill(14.2, 45.5, 7.2, 1.3, "kuro", 0)

    # Heavy riveted cast-iron rooftop collar flange (x=6..21, y=44..46)
    cv.hline(7, 20, 44, "steel", 4)
    cv.px(6, 44, "kuro", 1)
    cv.px(21, 44, "kuro", 0)
    cv.hline(6, 21, 45, "kuro", 2)
    cv.px(6, 45, "kuro", 1)
    cv.px(7, 45, "steel", 3)
    cv.px(8, 45, "steel", 3)
    cv.px(21, 45, "kuro", 0)
    cv.hline(7, 20, 46, "kuro", 0)
    # Brass & steel anchor bolts on base collar
    for bx in (8, 12, 16, 19):
        cv.px(bx, 44, "yellow" if bx in (8, 16) else "steel", 4 if bx < 16 else 3)

    # Cylindrical Soot-Stained Victorian Red-Brick Chimney Shaft (x=8..19, y=36..43)
    for y in range(36, 44):
        for x in range(8, 20):
            if x == 8:
                cv.px(x, y, "brick", 0)
                continue
            if x == 19:
                cv.px(x, y, "kuro", 0)
                continue

            # Cylindrical curvature: mortar courses dip +1px across center x=11..16
            cy_brick = y - (1 if 11 <= x <= 16 else 0)
            is_h_mortar = (cy_brick % 3 == 0)
            brick_row = cy_brick // 3
            is_v_mortar = ((x + (brick_row % 2) * 2) % 4 == 0)

            # Top courses (y=36..37) darkened by coal soot under iron crown
            soot = 1 if y <= 37 else 0
            if is_h_mortar or is_v_mortar:
                cv.px(x, y, "cha" if x < 14 else "brick", max(0, 1 - soot))
            else:
                if x <= 10:
                    tone = 5 - soot
                elif x <= 13:
                    tone = 4 - soot
                elif x <= 16:
                    tone = 3 - soot
                else:
                    tone = 2 - soot
                cv.px(x, y, "brick", max(1, tone))

    # Vertical forged-iron tension band on brick shaft (x=11, y=36..43)
    for y in range(36, 44):
        cv.px(11, y, "steel" if y % 3 == 1 else "kuro", 4 if y % 3 == 1 else 2)

    # Corbeled copper & brass necking band (x=7..20, y=34..35)
    for y in (34, 35):
        for x in range(7, 21):
            if x == 7:
                cv.px(x, y, "orange", 1)
            elif x == 20:
                cv.px(x, y, "kuro", 0)
            elif x <= 10:
                cv.px(x, y, "orange", 5 if y == 34 else 4)
            elif x <= 14:
                cv.px(x, y, "orange", 4 if y == 34 else 3)
            elif x <= 17:
                cv.px(x, y, "orange", 3 if y == 34 else 2)
            else:
                cv.px(x, y, "orange", 1)
    for rx in (9, 13, 17):
        cv.px(rx, 34, "yellow", 5 if rx == 9 else 4)

    # Sooty Cast-Iron Flared Crown Cap in True 3/4 Perspective (x=6..21, y=29..33)
    # Elliptical top rim & deep open sooty flue mouth (y=29..33)
    crown_spans = {
        29: (8, 19),
        30: (6, 21),
        31: (6, 21),
        32: (6, 21),
        33: (7, 20),
    }
    for y, (xl, xr) in crown_spans.items():
        for x in range(xl, xr + 1):
            if y == 29:
                cv.px(x, y, "steel" if x < 15 else "kuro", 4 if x < 12 else 2)
            elif y in (30, 31) and (xl + 2 <= x <= xr - 2):
                # Deep dark 3/4 open flue throat!
                cv.px(x, y, "kuro", 0 if y == 31 else 1)
            elif x == xl:
                cv.px(x, y, "kuro", 1)
            elif x == xr or y == 33:
                cv.px(x, y, "kuro", 0)
            elif y == 32:
                # Sunlit front iron crown lip curving in 3/4
                if x <= 10:
                    cv.px(x, y, "steel", 5 if x == 8 else 4)
                elif x <= 15:
                    cv.px(x, y, "steel", 3)
                else:
                    cv.px(x, y, "kuro", 2)
            else:
                # Left/right rim cheeks at y=30..31
                cv.px(x, y, "steel" if x < 13 else "kuro", 4 if x < 13 else 2)

    # Rivet glints along front iron crown rim
    for rx in (8, 12, 16, 19):
        cv.px(rx, 32, "steel" if rx < 18 else "kuro", 5 if rx == 8 else 3)

    # --- 2) Volumetric Billowing Charcoal / Slate / Warm-Grey Smoke Plumes (y=1..31) ---
    # Ordered back-to-front / bottom-to-top sculptural puff lobes:
    # (id, cx, cy, rx, ry, warmth_tier)  warmth_tier: 0=dense soot base, 1=mid charcoal-slate, 2=upper ash-grey
    lobes = [
        (1, 13.5, 29.0, 4.3, 2.8, 0),   # Dense soot eruption column exiting flue
        (2, 10.2, 25.2, 4.3, 3.4, 0),   # Lower-left rolling soot eddy
        (3, 16.8, 24.5, 4.8, 3.6, 1),   # Lower-right surging smoke curl
        (4, 13.6, 19.5, 5.6, 4.4, 1),   # Mid-left/center billowing lobe
        (5, 20.2, 18.0, 5.4, 4.3, 1),   # Mid-right curling lobe
        (6, 12.8, 12.8, 5.0, 4.0, 2),   # Upper-left sunlit shoulder puff
        (7, 20.2, 10.4, 6.6, 5.3, 2),   # Grand upper-right billowing smoke crown
        (8, 24.8, 5.4, 4.8, 3.8, 2),    # High curling crest drifting top-right
    ]

    # Build crisp pixel mask & front-most lobe ownership
    owner: dict[tuple[int, int], tuple[int, float, float, int]] = {}
    for lid, cx, cy, rx, ry, tier in lobes:
        for y in range(1, 32):
            for x in range(4, 31):
                # Keep smoke inside flue mouth at y=30..31
                if y >= 30 and not (9 <= x <= 18):
                    continue
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Subtle organic silhouette scallop (binary pixel boundary, zero AA!)
                ang = math.atan2(ny, nx)
                scallop = 0.06 * math.sin(3.0 * ang + lid * 1.1)
                if nx * nx + ny * ny <= (1.0 + scallop) ** 2:
                    owner[(x, y)] = (lid, nx, ny, tier)

    # Shade every smoke pixel with crisp dappled clusters, lobe-overlap creases & material outlines
    for (x, y), (lid, nx, ny, tier) in sorted(owner.items()):
        has_n = (x, y - 1) in owner
        has_s = (x, y + 1) in owner
        has_w = (x - 1, y) in owner
        has_e = (x + 1, y) in owner

        # Outer silhouette edge handling (material-tinted charcoal/slate, zero #000000)
        if y < 30 and (not has_s or not has_e) and (nx + ny > 0.15):
            # Shaded bottom-right puff contour
            cv.px(x, y, "kuro" if tier <= 1 else "ibushi", 0)
            continue
        if y < 30 and (not has_n or not has_w):
            # Sunlit top-left puff contour: medium-bright warm slate so silhouette pops cleanly
            if tier == 2:
                cv.px(x, y, "ibushi", 4 if (nx + ny) < -0.5 else 3)
            elif tier == 1:
                cv.px(x, y, "ibushi", 3 if (nx + ny) < -0.4 else 2)
            else:
                cv.px(x, y, "kuro", 3 if (nx + ny) < -0.3 else 2)
            continue

        # Check internal lobe-overlap crease (shadow cast by a foreground lobe onto an adjacent background lobe)
        adj_lids = [
            owner[(ax, ay)][0]
            for ax, ay in ((x, y - 1), (x - 1, y), (x, y + 1), (x + 1, y))
            if (ax, ay) in owner
        ]
        if any(al > lid for al in adj_lids):
            # Deep billow pocket crease between overlapping smoke puffs!
            cv.px(x, y, "kuro" if tier == 0 else "ibushi", 1)
            continue

        # Directional top-left lighting + 2px pixel-cluster dappling
        dapple = (((x // 2) * 5 + (y // 2) * 3 + lid) % 3 - 1) * 0.14
        illum = (-0.68 * nx - 0.73 * ny) + dapple  # ~[-1.1 .. +1.1]

        if tier == 0:
            # Dense dark coal soot emerging hot & thick from stack throat
            if illum > 0.48:
                cv.px(x, y, "ibushi", 3)
            elif illum > 0.12:
                cv.px(x, y, "kuro", 3)
            elif illum > -0.25:
                cv.px(x, y, "kuro", 2)
            elif illum > -0.58:
                cv.px(x, y, "kuro", 1)
            else:
                cv.px(x, y, "kuro", 0)
        elif tier == 1:
            # Mid billowing charcoal & warm slate smoke
            if illum > 0.56:
                cv.px(x, y, "concrete", 4)
            elif illum > 0.24:
                cv.px(x, y, "ibushi", 4)
            elif illum > -0.08:
                cv.px(x, y, "pavement", 2)
            elif illum > -0.42:
                cv.px(x, y, "ibushi", 2)
            elif illum > -0.72:
                cv.px(x, y, "kuro", 2)
            else:
                cv.px(x, y, "kuro", 1)
        else:
            # Upper expanding warm-grey / slate-ash cloud crowns with bright dappled highlights
            if illum > 0.62:
                cv.px(x, y, "concrete", 5)
            elif illum > 0.34:
                cv.px(x, y, "ibushi", 5)
            elif illum > 0.04:
                cv.px(x, y, "pavement", 4)
            elif illum > -0.26:
                cv.px(x, y, "ibushi", 3)
            elif illum > -0.56:
                cv.px(x, y, "ibushi", 2)
            else:
                cv.px(x, y, "ibushi", 1)

    # 3 crisp detached drifting smoke puffs for lively pixel-art silhouette
    # Top-right trailing puff (x=28..30, y=1..3)
    cv.px(29, 1, "ibushi", 5)
    cv.px(30, 1, "ibushi", 3)
    cv.px(28, 2, "concrete", 5)
    cv.px(29, 2, "ibushi", 4)
    cv.px(30, 2, "ibushi", 1)
    cv.px(29, 3, "ibushi", 1)

    # Mid-right eddy puff (x=27..29, y=14..16)
    cv.px(27, 14, "ibushi", 4)
    cv.px(28, 14, "ibushi", 3)
    cv.px(27, 15, "pavement", 3)
    cv.px(28, 15, "ibushi", 2)
    cv.px(29, 15, "kuro", 1)
    cv.px(28, 16, "kuro", 0)

    # Mid-left stray soot wisp (x=5..7, y=16..18)
    cv.px(6, 16, "ibushi", 4)
    cv.px(5, 17, "ibushi", 3)
    cv.px(6, 17, "ibushi", 2)
    cv.px(7, 17, "kuro", 1)
    cv.px(6, 18, "kuro", 0)

    return cv.save("sp-ogv2-stack-smoke.png")


# ==============================================================================
# 4. sp-ogv2-tool-rack.png (32x16, 2x1)
# ==============================================================================
def build_tool_rack(ramps: dict[str, list[Color]]) -> Path:
    cv = Canvas(32, 16, ramps)

    # Wall drop shadow under & right of beveled oak pegboard
    cv.hline(2, 30, 14, "ink", 0)
    cv.vline(30, 2, 13, "ink", 0)
    cv.hline(2, 29, 13, "kuro", 0)

    # Beveled Oak Backboard & Pegboard (x=1..29, y=1..12)
    cv.rect(1, 1, 29, 12, "wood", 4)
    cv.hline(1, 29, 1, "darkwood", 1)
    cv.hline(2, 28, 2, "cedar", 5)     # sunlit beveled top oak rail
    cv.hline(3, 18, 2, "cedar", 6)
    cv.hline(2, 28, 3, "wood", 2)      # overhang shadow under top ledge
    cv.hline(1, 29, 12, "darkwood", 0)

    # Warm grained oak backboard planks (x=3..27, y=4..11)
    for y in range(4, 12):
        for x in range(3, 28):
            if y == 7:
                cv.px(x, y, "wood", 3 if x < 18 else 2)  # horizontal plank groove
            else:
                grain = 4 if (x + y * 3) % 7 != 0 else 3
                if x < 14 and y <= 6:
                    cv.px(x, y, "cedar", grain)
                else:
                    cv.px(x, y, "wood", grain)

    # Wrought-iron vertical end brackets + brass corner bolts (x=1..2 & x=28..29)
    for bx in (1, 28):
        cv.vline(bx, 1, 12, "kuro", 1)
        cv.vline(bx + 1, 1, 12, "steel" if bx == 1 else "kuro", 3 if bx == 1 else 2)
        cv.px(bx, 1, "kuro", 0)
        cv.px(bx + 1, 12, "kuro", 0)
        # Gleaming brass mounting bolts
        cv.px(bx + 1, 2, "yellow", 5 if bx == 1 else 4)
        cv.px(bx + 1, 6, "steel", 5 if bx == 1 else 4)
        cv.px(bx + 1, 11, "yellow", 4 if bx == 1 else 3)

    # --- Tool 1: Hanging Brass Double-Ended Spanner / Wrench (x=4..7, y=3..12) ---
    # Subtle drop shadow on oak board
    cv.vline(6, 5, 11, "darkwood", 1)
    cv.px(7, 4, "darkwood", 1)
    cv.px(7, 11, "darkwood", 1)
    # Upper U-jaw + iron peg
    cv.px(4, 3, "yellow", 5)
    cv.px(6, 3, "yellow", 4)
    cv.px(5, 3, "steel", 5)   # peg
    cv.hline(4, 6, 4, "yellow", 4)
    cv.px(4, 4, "yellow", 5)
    # Vertical brass shaft
    for wy in range(5, 10):
        cv.px(5, wy, "yellow", 5 if wy <= 7 else 4)
    # Lower crescent jaw
    cv.hline(4, 6, 10, "yellow", 3)
    cv.px(4, 10, "yellow", 4)
    cv.px(4, 11, "yellow", 3)
    cv.px(6, 11, "orange", 2)

    # --- Tool 2: Forged Iron Claw Hammer (x=8..12, y=3..13) ---
    # Drop shadow on board
    cv.vline(11, 5, 12, "darkwood", 1)
    cv.px(12, 5, "darkwood", 1)
    # Steel head: flat poll (x=8..9), eye (x=10), curved split claw (x=11..12)
    cv.px(8, 3, "steel", 6)
    cv.px(9, 3, "steel", 5)
    cv.px(10, 3, "steel", 4)
    cv.px(11, 3, "steel", 5)
    cv.px(8, 4, "steel", 4)
    cv.px(9, 4, "steel", 3)
    cv.px(10, 4, "kuro", 2)
    cv.px(11, 4, "steel", 3)
    cv.px(12, 4, "steel", 4)
    cv.px(12, 5, "kuro", 2)   # downward curved claw tip!
    # Hickory handle + leather grip overhanging bottom edge slightly (y=5..13)
    for hy in range(5, 10):
        cv.px(10, hy, "cedar", 6 if hy <= 7 else 5)
    for hy in range(10, 13):
        cv.px(10, hy, "brick", 3 if hy < 12 else 2)
    cv.px(10, 13, "yellow", 4)  # brass lanyard pommel

    # --- Tool 3: Workshop Hand Saw (x=13..17, y=2..14) ---
    # Drop shadow
    cv.vline(17, 6, 11, "darkwood", 1)
    cv.vline(16, 11, 13, "darkwood", 1)
    # Carved mahogany D-handle (x=13..16, y=2..5) with finger cutout
    cv.rect(13, 2, 16, 5, "brick", 3)
    cv.hline(13, 15, 2, "brick", 4)
    cv.vline(13, 2, 5, "brick", 4)
    cv.px(14, 3, "wood", 2)     # clear finger hole showing board!
    cv.px(14, 4, "wood", 2)
    cv.px(14, 5, "yellow", 5)   # brass saw-blade rivets
    cv.px(15, 5, "yellow", 4)
    # Tapered polished steel blade + crisp serrated right teeth (y=6..14)
    for sy in range(6, 15):
        cv.px(14, sy, "steel", 6 if sy <= 10 else 5)
        if sy <= 13:
            cv.px(15, sy, "steel", 4 if sy <= 10 else 3)
        if sy in (6, 8, 10) and sy <= 10:
            cv.px(16, sy, "steel", 5)   # crisp saw teeth!
        elif sy in (7, 9):
            cv.px(16, sy, "steel", 2)
    cv.px(14, 14, "steel", 4)
    cv.px(15, 14, "kuro", 1)

    # --- Tool 4: Brass Bow Calipers (x=18..21, y=3..11) ---
    # Drop shadow
    cv.px(20, 4, "darkwood", 1)
    cv.vline(21, 9, 10, "darkwood", 1)
    # Pivot hinge ring at top (x=19..20, y=3..4)
    cv.px(19, 3, "yellow", 5)
    cv.px(20, 3, "yellow", 4)
    cv.px(19, 4, "orange", 3)
    # Bowed brass caliper legs curving out to x=18 & x=21, then meeting at y=10
    for cy in range(5, 9):
        cv.px(18, cy, "yellow", 5 if cy <= 7 else 4)
        cv.px(21, cy, "yellow" if cy <= 6 else "orange", 3)
    # Horizontal adjustment screw bar across y=6
    cv.hline(18, 21, 6, "steel", 5)
    cv.px(18, 6, "yellow", 5)
    cv.px(21, 6, "yellow", 4)
    # Inward-pointing measuring tips at y=9..10
    cv.px(18, 9, "yellow", 3)
    cv.px(19, 10, "yellow", 4)
    cv.px(20, 10, "orange", 2)

    # --- Tool 5: Coiled Copper Wire Loop (x=22..27, y=3..12) ---
    # Iron hanging hook at (24..25, 3..4)
    cv.px(24, 3, "steel", 5)
    cv.px(25, 3, "kuro", 1)
    # Drop shadow inside & around copper hank on wood
    cv.px(24, 6, "darkwood", 1)
    cv.vline(27, 6, 10, "darkwood", 1)
    cv.hline(24, 26, 11, "darkwood", 1)
    # Multi-strand oval hank of burnished copper wire (x=22..26, y=4..10) with hollow center!
    cv.hline(23, 25, 4, "orange", 5)
    cv.px(23, 4, "yellow", 5)  # specular glint + brass tie wrap
    cv.px(22, 5, "orange", 5)
    cv.px(23, 5, "orange", 4)
    cv.px(25, 5, "orange", 4)
    cv.px(26, 5, "orange", 3)

    for wy in range(6, 9):
        cv.px(22, wy, "orange", 4 if wy < 8 else 3)
        cv.px(23, wy, "orange", 3 if wy == 6 else 2)
        # x=24..25 left open showing oak board!
        cv.px(26, wy, "orange", 3 if wy == 6 else 2)

    cv.px(22, 9, "orange", 3)
    cv.px(23, 9, "orange", 2)
    cv.px(25, 9, "orange", 2)
    cv.px(26, 9, "brick", 2)
    cv.hline(23, 25, 10, "orange", 2)
    cv.px(25, 8, "yellow", 4)  # lower brass wire-tie clasp
    # Loose trailing copper wire tail curling down to (26, 12)
    cv.px(26, 10, "orange", 3)
    cv.px(26, 11, "orange", 4)
    cv.px(25, 12, "orange", 3)

    return cv.save("sp-ogv2-tool-rack.png")


# ==============================================================================
# 5. sp-ogv2-valve-wheel.png (16x16, 1x1)
# ==============================================================================
def build_valve_wheel(ramps: dict[str, list[Color]]) -> Path:
    cv = Canvas(16, 16, ramps)

    # Wall drop shadow cast by pipe flange & raised handwheel (bottom-right)
    cv.ellipse_fill(9.2, 9.4, 5.2, 5.2, "ink", 0)
    cv.ellipse_fill(8.8, 9.0, 4.4, 4.4, "kuro", 0)

    # Clear top-left spoke cutout areas before drawing brass wall flange so real wall shows through!
    for y in range(0, 16):
        for x in range(0, 16):
            if x + y < 12:
                cv.clear(x, y)

    # Riveted Brass & Dark-Iron Wall Pipe Flange Collar behind center (x=5..11, y=5..11)
    for y in range(5, 12):
        for x in range(5, 12):
            d2 = (x - 8) ** 2 + (y - 8) ** 2
            if d2 <= 10:
                if x + y <= 14:
                    cv.px(x, y, "orange", 3)
                elif x + y <= 17:
                    cv.px(x, y, "orange", 2)
                else:
                    cv.px(x, y, "kuro", 1)
    # Flange mounting bolts peeking in quadrants
    cv.px(6, 6, "yellow", 4)
    cv.px(10, 6, "yellow", 3)
    cv.px(6, 10, "orange", 3)
    cv.px(10, 10, "orange", 2)

    # --- Crisp 13x13 Crimson-Painted Cast-Iron Valve Wheel (center=(7,7), x=1..13, y=1..13) ---
    cx, cy = 7, 7
    # 1) 3/4 Bottom-Right Rim Thickness Bevel (shifted +1, +1 in dark crimson/maple[0])
    for y in range(2, 15):
        for x in range(2, 15):
            dx, dy = x - (cx + 1), y - (cy + 1)
            r2 = dx * dx + dy * dy
            if 20 <= r2 <= 37 and (dx + dy >= 0):
                cv.px(x, y, "maple", 0)

    # 2) 4 Forged Spokes (vertical x=7, horizontal y=7)
    for d in range(-5, 6):
        # Vertical spoke (x=7)
        cv.px(cx, cy + d, "red", 4 if d < 0 else 2)
        if abs(d) in (2, 3, 4):
            cv.px(cx + 1, cy + d, "maple", 1)  # 1px spoke side thickness
        # Horizontal spoke (y=7)
        cv.px(cx + d, cy, "red", 4 if d < 0 else 2)
        if abs(d) in (2, 3, 4):
            cv.px(cx + d, cy + 1, "maple", 1)

    # Ensure crisp open spoke windows in top-left, top-right, bottom-left quadrants!
    # Outer corner pixels of the 4 spoke windows show clean transparency / collar depth
    for wx, wy in ((4, 5), (5, 4), (9, 4), (10, 5), (4, 9), (5, 10)):
        cv.clear(wx, wy)

    # 3) Beveled Circular Crimson Rim (r^2 in 20..37 around (7,7))
    for y in range(1, 14):
        for x in range(1, 14):
            dx, dy = x - cx, y - cy
            r2 = dx * dx + dy * dy
            if 20 <= r2 <= 37:
                # Outer contour vs sunlit torus crown vs shaded rim
                illum = -dx - dy  # [-10 .. +10], positive = top-left
                if r2 >= 32 and illum < -1:
                    cv.px(x, y, "maple", 0)
                elif illum >= 6:
                    cv.px(x, y, "red", 5 if r2 <= 29 else 4)
                elif illum >= 2:
                    cv.px(x, y, "red", 4)
                elif illum >= -2:
                    cv.px(x, y, "red", 3)
                elif illum >= -6:
                    cv.px(x, y, "red", 2)
                else:
                    cv.px(x, y, "maple", 1)

    # Top-left metallic crimson specular glints + 4 cardinal grip bosses on rim
    cv.px(3, 3, "red", 5)
    cv.px(4, 2, "red", 5)
    cv.px(2, 4, "red", 5)
    cv.px(7, 1, "red", 4)    # North grip boss
    cv.px(1, 7, "red", 4)    # West grip boss
    cv.px(13, 7, "red", 2)   # East grip boss
    cv.px(7, 13, "maple", 1) # South grip boss

    # 4) Central Brass Hex Hub & Valve Stem Nut (x=6..8, y=6..8)
    cv.rect(6, 6, 8, 8, "yellow", 3)
    cv.px(6, 6, "yellow", 5)
    cv.px(7, 6, "yellow", 4)
    cv.px(6, 7, "yellow", 4)
    cv.px(7, 7, "orange", 4)  # center brass stem nut
    cv.px(8, 6, "orange", 3)
    cv.px(6, 8, "orange", 3)
    cv.px(8, 7, "orange", 2)
    cv.px(7, 8, "orange", 2)
    cv.px(8, 8, "maple", 0)

    return cv.save("sp-ogv2-valve-wheel.png")


# ==============================================================================
# 6. sp-ogv2-minecart.png (16x16, 1x1)
# ==============================================================================
def build_minecart(ramps: dict[str, list[Color]]) -> Path:
    cv = Canvas(16, 16, ramps)

    # Grounded floor shadow (y=13..15)
    cv.hline(2, 14, 14, "asphalt", 0)
    cv.hline(3, 13, 15, "ink", 0)
    cv.px(14, 13, "asphalt", 0)
    cv.rect(3, 13, 12, 14, "kuro", 0)

    # Tucked flanged cast-iron rail wheels & chassis solebar (y=12..14)
    cv.hline(3, 12, 12, "kuro", 2)
    cv.hline(5, 10, 13, "kuro", 1)
    # Front iron coupler pin at center chassis (x=7..8, y=13)
    cv.px(7, 13, "steel", 4)
    cv.px(8, 13, "kuro", 2)

    # Left wheel (x=3..5, y=12..14) & Right wheel (x=10..12, y=12..14)
    for wx in (3, 10):
        cv.px(wx, 12, "steel", 5 if wx == 3 else 4)
        cv.px(wx + 1, 12, "steel", 4 if wx == 3 else 3)
        cv.px(wx + 2, 12, "kuro", 1)
        cv.px(wx, 13, "steel", 4 if wx == 3 else 3)
        cv.px(wx + 1, 13, "yellow", 4 if wx == 3 else 3)  # brass axle bearing cap!
        cv.px(wx + 2, 13, "kuro", 0)
        cv.px(wx, 14, "kuro", 1)
        cv.px(wx + 1, 14, "steel", 2)
        cv.px(wx + 2, 14, "kuro", 0)

    # --- Open 3/4 Top Hopper Rim & Overflowing Faceted Coal Mound (y=1..6) ---
    # Back steel rim (y=3, x=2..13) & angled 3/4 side rims (y=4..5)
    cv.hline(2, 13, 3, "steel", 3)
    cv.px(2, 3, "orange", 4)   # back-left copper corner strap
    cv.px(13, 3, "orange", 3)  # back-right copper corner strap
    cv.px(1, 5, "steel", 5)
    cv.px(2, 4, "steel", 5)
    cv.px(13, 4, "steel", 3)
    cv.px(14, 5, "steel", 2)

    # Dark hopper interior recess before heaping coal
    cv.rect(3, 4, 12, 5, "kuro", 0)

    # Overflowing Faceted Charcoal & Glinting Anthracite Chunks (x=3..12, y=1..5)
    coal_pixels = [
        # y=1 peak chunks
        (6, 1, "tile", 4), (7, 1, "kuro", 3), (9, 1, "tile", 5), (10, 1, "kuro", 2),
        # y=2 faceted heap
        (4, 2, "kuro", 3), (5, 2, "tile", 5), (6, 2, "kuro", 4), (7, 2, "kuro", 1),
        (8, 2, "kuro", 3), (9, 2, "kuro", 4), (10, 2, "kuro", 1), (11, 2, "kuro", 2),
        # y=3 mid heap overflowing back rim
        (3, 3, "kuro", 2), (4, 3, "steel", 5), (5, 3, "kuro", 3), (6, 3, "kuro", 0),
        (7, 3, "tile", 4), (8, 3, "kuro", 3), (9, 3, "kuro", 1), (10, 3, "kuro", 3),
        (11, 3, "kuro", 2), (12, 3, "kuro", 0),
        # y=4 front coal chunks inside open hopper
        (3, 4, "kuro", 3), (4, 4, "kuro", 2), (5, 4, "kuro", 1), (6, 4, "tile", 5),
        (7, 4, "kuro", 4), (8, 4, "kuro", 2), (9, 4, "orange", 2), (10, 4, "tile", 4),
        (11, 4, "kuro", 2), (12, 4, "kuro", 1),
        # y=5 lower coal tucked behind front rim
        (2, 5, "kuro", 2), (3, 5, "tile", 4), (4, 5, "kuro", 3), (5, 5, "kuro", 0),
        (6, 5, "kuro", 2), (7, 5, "kuro", 1), (8, 5, "kuro", 3), (9, 5, "kuro", 2),
        (10, 5, "kuro", 1), (11, 5, "brick", 2), (12, 5, "kuro", 1), (13, 5, "kuro", 0),
    ]
    for cx_p, cy_p, rn, ri in coal_pixels:
        cv.px(cx_p, cy_p, rn, ri)

    # Gleaming Front Rolled Steel Rim (y=6, x=1..14) + Copper Corner Gussets!
    for x in range(1, 15):
        if x in (1, 2):
            cv.px(x, 6, "orange", 5 if x == 1 else 4)   # front-left copper corner strap!
        elif x in (13, 14):
            cv.px(x, 6, "orange", 3 if x == 13 else 2)  # front-right copper corner strap!
        elif x <= 8:
            cv.px(x, 6, "steel", 6 if x <= 5 else 5)
        else:
            cv.px(x, 6, "steel", 4 if x <= 11 else 3)

    # --- Riveted Dark-Steel Trapezoid Hopper Front (y=7..11, tapering x=1..14 -> x=3..12) ---
    hopper_spans = {
        7: (1, 14),
        8: (2, 13),
        9: (2, 13),
        10: (2, 13),
        11: (3, 12),
    }
    for y, (xl, xr) in hopper_spans.items():
        for x in range(xl, xr + 1):
            # Copper corner straps angling down left & right edges of trapezoid tub!
            if x == xl:
                cv.px(x, y, "orange", 4 if y <= 9 else 3)
            elif x == xr:
                cv.px(x, y, "orange" if y <= 9 else "brick", 2 if y <= 9 else 1)
            elif y == 7:
                cv.px(x, y, "kuro", 1)  # overhang shadow directly under rolled front rim
            elif y == 11:
                cv.px(x, y, "kuro", 1 if x < 9 else 0)
            else:
                # Top-left to bottom-right dark steel hopper plate shading
                if x <= 5:
                    cv.px(x, y, "steel", 4 if y == 8 else 3)
                elif x <= 9:
                    cv.px(x, y, "steel", 3 if y == 8 else 2)
                else:
                    cv.px(x, y, "kuro", 2 if y <= 9 else 1)

    # Central vertical riveted stiffening rib + brass/copper corner rivets
    for ry in (8, 9, 10):
        cv.px(7, ry, "steel", 5 if ry in (8, 10) else 3)
        cv.px(8, ry, "kuro", 1)
    cv.px(2, 8, "yellow", 5)
    cv.px(2, 10, "yellow", 4)
    cv.px(13, 8, "yellow", 3)

    return cv.save("sp-ogv2-minecart.png")


# ==============================================================================
# 7. sp-ogv2-rowboat.png (32x16, 2x1)
# ==============================================================================
def build_rowboat(ramps: dict[str, list[Color]]) -> Path:
    cv = Canvas(32, 16, ramps)

    # --- 1) Dark Waterline / Ground Shadow Underneath (x=2..30, y=11..15) ---
    cv.ellipse_fill(16.0, 12.8, 13.5, 2.5, "navy", 0)
    cv.ellipse_fill(15.5, 12.5, 11.2, 1.9, "kuro", 0)
    cv.px(2, 8, "navy", 0)
    cv.px(30, 8, "navy", 0)

    # Helper for double-ended pointed skiff planform across x=1..30
    def gunwale_bounds(x: int) -> tuple[int, int, int]:
        """Return (y_far_gunwale, y_near_gunwale, y_hull_bottom) for column x in 1..30."""
        u = abs(x - 15.5) / 14.5  # 0.0 midship -> 1.0 at bow/stern tips (x=1, x=30)
        # Wide open 3/4 elliptical deck loop: midship y=2..9 (8px open!), pointed tips at y=6..7
        arch = math.sqrt(max(0.0, 1.0 - (u ** 1.65)))
        y_far = int(round(6.0 - 4.0 * arch))
        y_near = int(round(6.5 + 2.6 * arch))
        # Exterior clinker hull depth below near gunwale (4px midship -> 1px at stems)
        hull_h = int(round(1.2 + 3.0 * arch))
        y_bot = min(13, y_near + hull_h)
        return y_far, y_near, y_bot

    # --- 2) Recessed Curved Interior Planking & Ribs (drawn inside gunwale loop) ---
    for x in range(2, 30):
        yf, yn, _ = gunwale_bounds(x)
        for y in range(yf + 1, yn):
            # Inner hull wall just below far gunwale (1..2px shaded strakes)
            if y == yf + 1:
                cv.px(x, y, "wood", 2 if x < 20 else 1)
            elif y == yf + 2 and yn - yf >= 6:
                cv.px(x, y, "wood", 3 if x < 18 else 2)
            else:
                # Curved interior cedar floorboards / duckboards
                if y == 6:
                    cv.px(x, y, "wood", 2)  # longitudinal floor plank seam
                else:
                    cv.px(x, y, "cedar", 4 if x < 18 else 3)

            # Curved interior boat ribs every 4px
            if x in (6, 14, 17, 25) and y < yn:
                cv.px(x, y, "wood", 2 if y <= yf + 2 else 3)

    # Triangular bow breasthook deck (x=26..29) & stern seat deck (x=2..5)
    for x in range(2, 6):
        yf, yn, _ = gunwale_bounds(x)
        for y in range(yf + 1, yn):
            cv.px(x, y, "cedar", 4 if y <= 6 else 3)
    for x in range(26, 30):
        yf, yn, _ = gunwale_bounds(x)
        for y in range(yf + 1, yn):
            cv.px(x, y, "cedar", 4 if y == yf + 1 else 3)

    # Coiled mooring rope on bow deck (x=26..28, y=5..6)
    cv.px(26, 5, "straw", 4)
    cv.px(27, 5, "straw", 5)
    cv.px(27, 6, "straw", 3)
    cv.px(28, 6, "straw", 2)

    # --- 3) Pair of Stowed Wooden Oars Resting Inside (drawn before/under thwarts & over floor) ---
    # Oar 1 (upper): handle on left (x=6..8, y=4), shaft (x=9..19, y=4), copper collar (x=20), blade (x=21..25, y=4..5)
    cv.px(6, 4, "cream", 5)
    cv.hline(7, 19, 4, "straw", 4)
    cv.px(20, 4, "orange", 4)   # copper oar leather/collar
    cv.hline(21, 23, 4, "cedar", 5)
    cv.hline(21, 23, 5, "cedar", 4)
    cv.px(24, 4, "cream", 5)    # painted oar blade tip!
    cv.px(25, 4, "cream", 4)
    cv.px(24, 5, "cream", 4)

    # Oar 2 (lower): blade on left (x=6..10, y=6..7), copper collar (x=11), shaft (x=12..24, y=7)
    cv.px(6, 6, "cream", 5)
    cv.px(7, 6, "cream", 5)
    cv.px(7, 7, "cream", 4)
    cv.hline(8, 10, 6, "cedar", 6)
    cv.hline(8, 10, 7, "cedar", 4)
    cv.px(11, 7, "orange", 4)   # copper collar
    cv.hline(12, 23, 7, "straw", 4)
    cv.px(24, 7, "cream", 5)    # grip knob

    # --- 4) Twin Wooden Thwarts / Cross-Benches (x=9..11 and x=19..21) ---
    for tx in (9, 19):
        yf, yn, _ = gunwale_bounds(tx + 1)
        for y in range(yf + 1, yn):
            cv.px(tx, y, "cedar", 6 if tx == 9 else 5)       # sunlit left edge of thwart
            cv.px(tx + 1, y, "cedar", 5 if tx == 9 else 4)   # bench plank top
            cv.px(tx + 2, y, "wood", 3)                      # right bevel of bench
            # 1px cast shadow of thwart onto interior floorboards/oars
            if y > yf + 1:
                cv.px(tx + 3, y, "darkwood", 1)

    # --- 5) Exterior Clinker Cedar Hull Planks (between y_near and y_bot) ---
    for x in range(1, 31):
        yf, yn, y_bot = gunwale_bounds(x)
        for y in range(yn + 1, y_bot + 1):
            dy = y - yn
            if y == y_bot or x in (1, 30):
                cv.px(x, y, "darkwood", 0)
            elif dy == 1:
                # Upper sheer strake under gunwale
                cv.px(x, y, "cedar" if x < 16 else "wood", 4 if x < 12 else 3)
            elif dy == 2:
                # Mid clinker strake with lapstrake shadow step
                cv.px(x, y, "wood", 4 if x < 14 else (3 if x < 23 else 2))
            elif dy == 3:
                # Lower garboard strake curving into keel shadow
                cv.px(x, y, "wood" if x < 14 else "darkwood", 2)
            else:
                cv.px(x, y, "darkwood", 1)

    # --- 6) Crisp Pointed Far & Near Wooden Gunwales + Brass Stem/Oarlock Fittings ---
    for x in range(1, 31):
        yf, yn, _ = gunwale_bounds(x)
        if x in (1, 30):
            # Forged iron/brass stem caps at pointed stern (x=1) & bow (x=30)
            cv.px(x, yf, "yellow" if x == 30 else "steel", 4)
            cv.px(x, yn, "darkwood", 0)
            continue

        # Far (North) gunwale rim
        if x < 18:
            cv.px(x, yf, "cedar", 4 if x > 4 else 3)
        else:
            cv.px(x, yf, "wood", 4 if x < 25 else 3)
        # Subtle dark outer contour on far top edge so boat reads crisply on pale ground/water too
        if yf >= 2 and 6 <= x <= 25:
            cv.px(x, yf - 1, "wood", 1)

        # Near (South) gunwale rim — catches bright top-left light to prove open 3/4 boat!
        if x <= 14:
            cv.px(x, yn, "cedar", 6)
        elif x <= 23:
            cv.px(x, yn, "cedar", 5)
        else:
            cv.px(x, yn, "cedar", 4)

    # Gleaming brass oarlocks (rowlocks) on far & near gunwales + bow mooring ring
    cv.px(14, 2, "yellow", 5)
    cv.px(15, 9, "yellow", 5)
    cv.px(30, 5, "yellow", 5)   # brass bow finial
    cv.px(31, 6, "yellow", 3)   # tiny bow mooring ring!

    return cv.save("sp-ogv2-rowboat.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    ramps = load_ramps()
    outputs = [
        build_gauge_wall(ramps),
        build_sack(ramps),
        build_stack_smoke(ramps),
        build_tool_rack(ramps),
        build_valve_wheel(ramps),
        build_minecart(ramps),
        build_rowboat(ramps),
    ]
    for p in outputs:
        with Image.open(p) as im:
            print(f"Wrote {p.relative_to(ROOT)} ({im.size[0]}x{im.size[1]} {im.mode})")


if __name__ == "__main__":
    main()
