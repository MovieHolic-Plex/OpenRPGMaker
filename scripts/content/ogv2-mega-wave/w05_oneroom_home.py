#!/usr/bin/env python3
"""Agent 5 of 10 — Korean Oneroom / Apartment Home Furniture (6 sprites).

Pure 1-pass Pillow pixel-art generator locked strictly to `fable-city.json`
with binary alpha `{0, 255}` and zero `#000000` pixels.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-wave-all" / "pieces"

if str(ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]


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
    r = RAMPS[ramp]
    return r[max(0, min(len(r) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [(0, 0, 0, 0)] * (w * h)

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, col)

    def box(self, x1: int, y1: int, x2: int, y2: int, col: RGBA) -> None:
        self.hline(x1, x2, y1, col)
        self.hline(x1, x2, y2, col)
        self.vline(x1, y1, y2, col)
        self.vline(x2, y1, y2, col)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ============================================================================
# 1. mc-ogv2-bed-single.png (32x48, 2x3 tiles, floor)
#    Cozy Korean Oneroom Wood-Frame Bed (자취방 원목 슈퍼싱글 침대)
# ============================================================================
def build_bed_single() -> Canvas:
    cv = Canvas(32, 48)

    # Soft dark floor contact shadow under bed (ink[0..1])
    cv.rect(5, 42, 26, 45, C("ink", 0))
    cv.hline(6, 25, 46, C("ink", 0))
    cv.hline(4, 27, 44, C("ink", 0))
    cv.hline(8, 23, 42, C("ink", 1))

    # 2 Rear/inset wooden legs (3/4 perspective depth like VIP sofa reference)
    for lx in (7, 23):
        cv.rect(lx, 41, lx + 1, 44, C("wood", 0))
        cv.px(lx, 42, C("cedar", 3))
        cv.px(lx, 43, C("cedar", 2))
        cv.px(lx + 1, 42, C("cedar", 1))

    # 2 Front corner wooden legs (x=3..5 and x=26..28, y=41..46)
    for lx in (3, 26):
        cv.rect(lx, 41, lx + 2, 46, C("wood", 0))
        cv.vline(lx + 1, 41, 45, C("cedar", 4))
        cv.px(lx + 1, 41, C("cedar", 5))
        cv.px(lx + 1, 45, C("cedar", 2))
        # Subtle brass/oak foot tip
        cv.px(lx + 1, 44, C("cedar", 3))

    # Rounded warm oak headboard (y=3..14, x=3..28)
    for y in range(3, 15):
        if y == 3:
            x1, x2 = 6, 25
        elif y == 4:
            x1, x2 = 4, 27
        else:
            x1, x2 = 3, 28
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 3:
                col = C("cedar", 0) if (x < 16 and y <= 6) else C("wood", 0)
            elif y == 4:
                col = C("cedar", 6) if x < 19 else C("cedar", 5)
            elif y == 5:
                col = C("cedar", 5) if x < 21 else C("cedar", 4)
            elif x in (x1 + 1, x2 - 1):
                col = C("cedar", 5) if x == x1 + 1 else C("cedar", 3)
            else:
                # Warm vertical oak slat & grain detail
                slat = (x - 5) % 4
                if y >= 10:
                    col = C("cedar", 2) if slat != 0 else C("cedar", 1)
                elif slat == 0:
                    col = C("cedar", 2)
                elif slat == 1:
                    col = C("cedar", 5) if y <= 7 else C("cedar", 4)
                else:
                    col = C("cedar", 4) if (x + y) % 5 != 0 else C("cedar", 3)
            cv.px(x, y, col)

    # Tiny clip reading lamp on top-right of headboard (x=20..26, y=1..6)
    cv.rect(20, 2, 22, 4, C("steel", 1))
    cv.px(21, 3, C("steel", 4))
    # Gooseneck arm
    cv.px(21, 1, C("steel", 2))
    cv.px(22, 1, C("steel", 5))
    cv.px(23, 1, C("steel", 4))
    cv.px(24, 2, C("steel", 2))
    # Lamp bell shade + warm bulb glow
    cv.hline(23, 25, 2, C("steel", 1))
    cv.px(24, 2, C("steel", 5))
    cv.hline(23, 26, 3, C("steel", 3))
    cv.px(23, 3, C("steel", 5))
    cv.px(26, 3, C("steel", 1))
    cv.hline(23, 25, 4, C("yellow", 5))
    cv.px(24, 4, C("cream", 6))
    cv.px(24, 5, C("yellow", 4))

    # Side wooden bed rails (visible between headboard & comforter drape, x=3..28, y=12..21)
    for y in range(12, 22):
        cv.px(3, y, C("wood", 0))
        cv.px(4, y, C("cedar", 5) if y < 18 else C("cedar", 4))
        cv.px(27, y, C("cedar", 3))
        cv.px(28, y, C("wood", 0))

    # Crisp white fitted sheet top area (x=5..26, y=11..20)
    for y in range(11, 21):
        for x in range(5, 27):
            col = C("white", 5) if x < 18 else C("white", 4)
            if y == 11:
                col = C("white", 3)
            if x >= 22 and y <= 13:
                col = C("cream", 6)  # warm lamp glow on sheet
            cv.px(x, y, col)

    # Plump white main pillow (x=5..18, y=8..16) with pinched organic corners
    for y in range(8, 17):
        for x in range(5, 19):
            in_pillow = True
            if y in (8, 16) and x in (5, 18):
                in_pillow = False
            if y == 8 and x in (6, 17):
                in_pillow = False
            if not in_pillow:
                continue
            # Border vs plump shading
            if y == 8 or (y == 9 and x in (5, 6, 17, 18)) or x == 5:
                col = C("white", 1)
            elif y == 16 or x == 18:
                col = C("coolwhite", 1)
            elif 7 <= x <= 14 and 10 <= y <= 12:
                col = C("white", 6)
            elif 6 <= x <= 16 and 9 <= y <= 13:
                col = C("white", 5)
            elif y == 14:
                col = C("white", 4)
            else:
                col = C("white", 3)
            cv.px(x, y, col)
    # Soft pillow crease dimples
    cv.px(8, 13, C("white", 3))
    cv.px(11, 14, C("white", 2))
    cv.px(15, 12, C("white", 4))

    # Cozy tilted teal accent cushion (x=17..26, y=9..17) overlapping pillow
    # Cast shadow on white pillow/sheet to its left & bottom
    cv.vline(16, 11, 15, C("coolwhite", 2))
    cv.hline(18, 25, 17, C("coolwhite", 2))
    for y in range(9, 17):
        for x in range(17, 27):
            dx = x - 21.5
            dy = y - 13.0
            dist = abs(dx) * 0.85 + abs(dy) * 0.95
            if dist > 4.6:
                continue
            if dist > 3.65:
                col = C("teal", 0)
            elif dx < -0.5 and dy < -0.3:
                col = C("teal", 5)
            elif dx + dy < 0.8:
                col = C("teal", 4)
            elif dx + dy < 2.2:
                col = C("teal", 3)
            elif dx + dy < 3.1:
                col = C("teal", 2)
            else:
                col = C("teal", 1)
            cv.px(x, y, col)
    # Tufted cream button in center of accent cushion
    cv.px(21, 13, C("cream", 6))
    cv.px(22, 13, C("teal", 1))
    cv.px(21, 14, C("teal", 1))

    # Exposed wooden footboard & corner posts (drawn before comforter skirt so wavy hem overlaps naturally!)
    for y in range(36, 42):
        for x in range(3, 29):
            if x in (3, 28) or y == 41:
                col = C("wood", 0)
            elif x in (4, 5):
                col = C("cedar", 6) if y == 37 else (C("cedar", 5) if x == 4 else C("cedar", 4))
            elif x in (26, 27):
                col = C("cedar", 5) if y == 37 else (C("cedar", 4) if x == 26 else C("cedar", 2))
            elif y == 38:
                col = C("cedar", 5) if x < 18 else C("cedar", 4)
            elif y == 39:
                col = C("cedar", 4) if (x % 5 != 0) else C("cedar", 3)
            else:
                col = C("cedar", 2) if x > 14 else C("cedar", 3)
            cv.px(x, y, col)

    # Softly draped folded comforter (y=16..38, x=2..29 — overhangs side rails for non-boxy organic silhouette!)
    # Wavy fold-back top edge & wavy bottom hem per column x
    for x in range(2, 30):
        # Top fold-back edge curves organically (higher on left, gentle dip center, curves around cushion)
        top_y = 17 + int(round(math.sin((x - 3) * 0.28) * 0.9))
        if x >= 18:
            top_y = max(top_y, 17)
        if x in (2, 29):
            top_y += 2

        fold_bot = top_y + 3
        # Bottom hem drapes softly in two natural fabric waves
        hem_y = 37 + (1 if (6 <= x <= 13 or 19 <= x <= 25) else 0)
        if x in (2, 29):
            hem_y = 35
        elif x in (3, 28):
            hem_y = 36

        for y in range(top_y, hem_y + 1):
            # Outer contour of comforter
            if x in (2, 29) or y == top_y or y == hem_y:
                if y <= fold_bot and y != hem_y:
                    col = C("coolwhite", 1) if x < 28 else C("coolwhite", 0)
                else:
                    col = C("navy", 0) if (y == hem_y or x == 29) else C("blue", 0)
                cv.px(x, y, col)
                continue

            # Folded white/coolwhite collar (top_y+1 .. fold_bot)
            if y <= fold_bot:
                if y == top_y + 1:
                    col = C("white", 6) if x < 20 else C("coolwhite", 5)
                elif y == fold_bot:
                    col = C("coolwhite", 3) if x < 18 else C("coolwhite", 2)
                else:
                    col = C("coolwhite", 5) if x < 16 else C("coolwhite", 4)
                cv.px(x, y, col)
                continue

            # Crisp cast shadow right under the turned-back collar
            if y == fold_bot + 1:
                col = C("navy", 1) if x > 14 else C("blue", 1)
                cv.px(x, y, col)
                continue

            # Main blue comforter with natural 3/4 diagonal fabric folds & front rollover
            # Diagonal wave coordinate for organic plump wrinkles
            wave = math.sin((x * 0.36) - (y * 0.28)) + 0.45 * math.cos((x * 0.22) + (y * 0.35))
            if y <= 32:
                # Top plane of comforter (bright top-left daylight, rich 5-shade folds)
                light_bias = (20 - x) * 0.035 + (28 - y) * 0.04
                val = wave * 0.55 + light_bias
                if val > 0.62:
                    col = C("blue", 5)
                elif val > 0.15:
                    col = C("blue", 4)
                elif val > -0.32:
                    col = C("blue", 3)
                elif val > -0.72:
                    col = C("blue", 2)
                else:
                    col = C("blue", 1)
                # Subtle quilted stitch dots
                if (x + y) % 7 == 0 and y % 4 == 0 and col == C("blue", 4):
                    col = C("blue", 3)
            elif y == 33:
                # Rounded front rollover highlight ridge
                col = C("blue", 4) if x < 20 else C("blue", 3)
            else:
                # Vertical front overhang skirt (y=34..hem_y-1)
                skirt_wave = math.sin(x * 0.55)
                if y == 34:
                    col = C("blue", 3) if skirt_wave > -0.2 else C("blue", 2)
                elif y == 35:
                    col = C("blue", 2) if skirt_wave > 0.0 else C("blue", 1)
                else:
                    col = C("blue", 1) if skirt_wave > 0.2 else C("navy", 1)
            cv.px(x, y, col)

    # Extra crisp fold crease lines for unmistakable fabric drape at 1x
    for dx in range(6):
        cv.px(7 + dx, 24 + dx // 2, C("blue", 5))
        cv.px(7 + dx, 25 + dx // 2, C("blue", 2))
    for dx in range(7):
        cv.px(16 + dx, 26 + dx // 2, C("blue", 4))
        cv.px(16 + dx, 27 + dx // 2, C("blue", 1))

    return cv


# ============================================================================
# 2. mc-ogv2-kitchen-compact.png (48x32, 3x2 tiles, wall)
#    Korean Officetel Compact Kitchenette (오피스텔 일체형 싱크대·인덕션)
# ============================================================================
def build_kitchen_compact() -> Canvas:
    cv = Canvas(48, 32)

    # --- Tiled backsplash background (x=2..45, y=7..12) ---
    for y in range(7, 13):
        for x in range(2, 46):
            if x in (2, 45):
                cv.px(x, y, C("coolwhite", 0))
                continue
            # Subway tile grid
            is_mortar = (y % 2 == 0) or ((x + (y // 2) * 2) % 4 == 0)
            under_hood = 30 <= x <= 43 and y >= 8
            if under_hood:
                col = C("cream", 4) if is_mortar else (C("cream", 6) if y <= 9 else C("cream", 5))
            else:
                col = C("coolwhite", 2) if is_mortar else (C("coolwhite", 5) if x < 24 else C("coolwhite", 4))
            cv.px(x, y, col)

    # --- Upper-left Open Spice Shelf (x=3..25, y=1..8) ---
    # Wooden shelf plank (y=6..7) + support brackets
    cv.hline(3, 25, 6, C("cedar", 6))
    cv.px(3, 6, C("wood", 0))
    cv.px(25, 6, C("wood", 0))
    cv.hline(3, 25, 7, C("cedar", 3))
    cv.px(3, 7, C("wood", 0))
    cv.px(25, 7, C("wood", 0))
    cv.px(6, 8, C("wood", 1))
    cv.px(22, 8, C("wood", 1))

    # Spice jars & oil bottle on shelf (y=1..5 — organic silhouette!)
    # 1) Olive oil glass bottle (x=5..7, y=1..5)
    cv.px(6, 1, C("cedar", 4))  # cork
    cv.rect(5, 2, 7, 5, C("glass", 2))
    cv.px(6, 2, C("glass", 6))
    cv.rect(5, 3, 6, 5, C("yellow", 4))
    cv.px(5, 3, C("yellow", 5))
    cv.px(7, 4, C("yellow", 2))
    # 2) Red chili jar (x=9..11, y=2..5)
    cv.hline(9, 11, 2, C("steel", 4))
    cv.px(9, 2, C("steel", 6))
    cv.rect(9, 3, 11, 5, C("red", 2))
    cv.vline(9, 3, 5, C("red", 4))
    cv.px(10, 4, C("white", 6))  # label
    # 3) Green herb jar (x=13..15, y=2..5)
    cv.hline(13, 15, 2, C("steel", 4))
    cv.rect(13, 3, 15, 5, C("green", 2))
    cv.vline(13, 3, 5, C("green", 4))
    cv.px(14, 4, C("cream", 6))  # label
    # 4) Yellow spice jar (x=17..19, y=3..5)
    cv.hline(17, 19, 3, C("wood", 3))
    cv.rect(17, 4, 19, 5, C("yellow", 3))
    cv.px(17, 4, C("yellow", 5))
    # 5) Stacked ceramic bowls (x=21..24, y=3..5)
    cv.hline(21, 24, 3, C("white", 6))
    cv.hline(21, 24, 4, C("blue", 4))
    cv.hline(22, 23, 5, C("white", 4))

    # Hanging utensil rail & tiny ladle/spatula (x=14..23, y=8..11)
    cv.hline(14, 23, 8, C("steel", 2))
    cv.vline(16, 9, 11, C("steel", 4))
    cv.px(16, 11, C("steel", 5))
    cv.vline(20, 9, 11, C("kuro", 2))

    # --- Upper-right Stainless Steel Range Hood (x=28..45, y=1..8) ---
    # Chimney duct (x=34..39, y=1..3)
    cv.rect(34, 1, 39, 3, C("steel", 0))
    cv.vline(35, 1, 3, C("steel", 5))
    cv.vline(36, 1, 3, C("steel", 6))
    cv.vline(37, 1, 3, C("steel", 4))
    cv.vline(38, 1, 3, C("steel", 2))
    # Flared 3/4 hood canopy (y=4..7)
    for y, (x1, x2) in enumerate([(31, 42), (29, 44), (28, 45), (28, 45)], start=4):
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or (y == 4 and x in (31, 42)):
                col = C("steel", 0)
            elif y == 7:
                col = C("steel", 3) if x < 38 else C("steel", 2)
            elif x < 35:
                col = C("steel", 6) if y == 5 else C("steel", 5)
            elif x < 40:
                col = C("steel", 4)
            else:
                col = C("steel", 3) if y == 5 else C("steel", 2)
            cv.px(x, y, col)
    # Hood control buttons & warm under-hood LED bar
    cv.px(35, 7, C("teal", 5))
    cv.px(37, 7, C("yellow", 5))
    cv.hline(30, 43, 8, C("yellow", 5))
    cv.hline(33, 40, 8, C("cream", 6))

    # --- 3/4 White-Stone Countertop (x=1..46, y=12..19) ---
    for y in range(12, 20):
        for x in range(1, 47):
            if y == 12 and x in (1, 46):
                continue
            if x in (1, 46) or y == 12:
                col = C("coolwhite", 0)
            elif y == 18:
                col = C("white", 6) if x < 30 else C("coolwhite", 5)  # front top bevel highlight
            elif y == 19:
                col = C("coolwhite", 3) if x < 28 else C("coolwhite", 2)  # bullnose thickness
            else:
                # Subtle quartz stone speckle
                col = C("coolwhite", 5) if (x + y * 3) % 7 != 0 else C("white", 6)
                if x > 34 and (x + y) % 5 == 0:
                    col = C("coolwhite", 4)
            cv.px(x, y, col)

    # --- Left: Dish Drying Rack with Upright Plates & Mug (x=3..12, y=9..17) ---
    # Drain mat & stainless wire frame
    cv.rect(3, 14, 12, 17, C("coolwhite", 2))
    cv.box(3, 14, 12, 17, C("steel", 2))
    cv.hline(4, 11, 17, C("steel", 4))
    # Two upright white/blue ceramic plates protruding above counter (y=9..15)
    for px_off in (4, 7):
        cv.rect(px_off, 10, px_off + 2, 15, C("blue", 3))
        cv.hline(px_off, px_off + 1, 9, C("coolwhite", 1))
        cv.px(px_off + 1, 9, C("white", 6))
        cv.vline(px_off, 10, 14, C("blue", 4))
        cv.vline(px_off + 1, 10, 14, C("white", 6))
        cv.vline(px_off + 2, 11, 15, C("coolwhite", 3))
    # Coral ceramic mug (x=10..12, y=12..15)
    cv.rect(10, 12, 11, 15, C("orange", 4))
    cv.px(10, 12, C("white", 6))
    cv.px(11, 12, C("orange", 5))
    cv.px(11, 15, C("orange", 2))
    cv.px(12, 13, C("orange", 3))  # mug handle

    # --- Center-Left: Stainless Sink Basin & Gooseneck Faucet (x=14..26, y=8..17) ---
    # Sink outer rim
    cv.box(14, 13, 26, 17, C("steel", 4))
    cv.hline(14, 25, 13, C("steel", 2))
    # Inner recessed basin walls (top-left inner shadow -> bottom-right steel sheen)
    cv.hline(15, 25, 14, C("steel", 1))
    cv.vline(15, 14, 16, C("steel", 2))
    cv.rect(16, 15, 25, 16, C("steel", 3))
    cv.hline(21, 25, 16, C("steel", 4))
    cv.px(20, 15, C("kuro", 1))  # drain
    cv.px(17, 15, C("glass", 5))  # water glint
    cv.px(18, 16, C("glass", 6))

    # Tall curved gooseneck chrome faucet (x=19..22, y=8..13)
    cv.px(21, 12, C("steel", 1))
    cv.vline(21, 9, 11, C("steel", 5))
    cv.vline(22, 9, 12, C("steel", 1))
    cv.px(20, 8, C("white", 6))
    cv.px(21, 8, C("steel", 5))
    cv.px(19, 9, C("steel", 6))
    cv.px(19, 10, C("steel", 2))
    cv.px(19, 11, C("glass", 5))  # tiny water drop
    # Green sponge & teal dish soap pump
    cv.rect(14, 12, 15, 12, C("green", 4))
    cv.px(14, 12, C("green", 5))
    cv.px(25, 10, C("white", 5))
    cv.vline(25, 11, 12, C("teal", 4))
    cv.vline(26, 11, 12, C("teal", 2))

    # --- Right: 2-Burner Induction Cooktop + Red Enamel Pot (x=29..44, y=9..17) ---
    cv.rect(29, 13, 44, 17, C("kuro", 1))
    cv.box(29, 13, 44, 17, C("kuro", 2))
    cv.hline(30, 43, 13, C("kuro", 0))
    cv.hline(30, 43, 17, C("kuro", 3))
    # Rear-right burner ring markings (x=39..42, y=14..15)
    cv.box(39, 14, 42, 15, C("kuro", 4))
    cv.px(41, 17, C("red", 4))  # touch sensor LED
    cv.px(42, 17, C("teal", 4))
    # Glowing active burner ring under pot (x=31..37, y=15..16)
    cv.hline(31, 37, 16, C("orange", 4))
    cv.px(31, 15, C("red", 4))
    cv.px(37, 15, C("red", 4))

    # Red Enameled Pot / Dutch Oven on left burner (x=30..38, y=9..15)
    # Loop handles
    cv.px(30, 12, C("kuro", 1))
    cv.px(38, 12, C("kuro", 1))
    # Cylindrical pot body (x=31..37, y=11..15)
    for y in range(11, 16):
        for x in range(31, 38):
            if x in (31, 37) or y == 15:
                col = C("red", 0)
            elif x == 32:
                col = C("aka", 6) if y <= 13 else C("red", 4)
            elif x in (33, 34):
                col = C("red", 4) if y < 14 else C("red", 3)
            elif x == 35:
                col = C("red", 3)
            else:
                col = C("red", 2)
            cv.px(x, y, col)
    # Domed red lid (x=31..37, y=10..11) + brass knob at (34, 9)
    cv.hline(32, 36, 10, C("red", 4))
    cv.px(32, 10, C("red", 5))
    cv.px(36, 10, C("red", 1))
    cv.hline(31, 37, 11, C("red", 1))
    cv.hline(32, 35, 11, C("red", 5))
    cv.px(34, 9, C("yellow", 5))
    cv.px(35, 9, C("yellow", 2))

    # --- Lower Warm Wood/White Cabinets & Built-in Mini Microwave (x=2..45, y=20..31) ---
    # Shadow line right below countertop bullnose
    cv.hline(2, 45, 20, C("wood", 0))
    # Warm cedar cabinet carcass & vertical stiles
    cv.rect(2, 21, 45, 29, C("cedar", 3))
    cv.vline(2, 21, 30, C("wood", 0))
    cv.vline(45, 21, 30, C("wood", 0))
    cv.vline(3, 21, 29, C("cedar", 5))
    cv.vline(15, 21, 29, C("cedar", 2))
    cv.vline(28, 21, 29, C("cedar", 2))
    cv.vline(44, 21, 29, C("cedar", 2))

    # Helper for crisp white/cream lower cabinet doors
    def draw_door(x1: int, x2: int, h_x1: int, h_x2: int) -> None:
        for y in range(21, 30):
            for x in range(x1, x2 + 1):
                if y == 29:
                    col = C("cream", 2)
                elif x == x1 or y == 21:
                    col = C("white", 6)
                elif x == x2:
                    col = C("cream", 3)
                else:
                    col = C("cream", 5) if (x + y) < (x1 + 27) else C("cream", 4)
                cv.px(x, y, col)
        cv.hline(h_x1, h_x2, 22, C("steel", 4))
        cv.px(h_x1, 22, C("steel", 6))
        cv.hline(h_x1, h_x2, 23, C("cream", 3))

    # Left cabinet door (x=4..14) + Under-sink double doors (x=16..21, x=22..27)
    draw_door(4, 14, 10, 13)
    draw_door(16, 21, 19, 20)
    cv.vline(21, 21, 29, C("stone", 2))  # center seam between sink doors
    draw_door(22, 27, 23, 24)

    # Right bay: Built-in Mini Microwave (x=29..43, y=21..26) + Bottom Wood Drawer (y=27..29)
    cv.rect(29, 21, 43, 26, C("steel", 3))
    cv.hline(29, 43, 21, C("steel", 5))
    cv.hline(29, 43, 26, C("steel", 1))
    # Dark microwave window with warm glowing interior
    cv.rect(30, 22, 39, 25, C("kuro", 0))
    cv.rect(31, 23, 37, 24, C("orange", 3))
    cv.hline(32, 36, 23, C("yellow", 4))
    cv.px(33, 24, C("cream", 6))
    # Silver vertical microwave handle & right digital panel
    cv.vline(39, 22, 25, C("steel", 5))
    cv.rect(41, 22, 42, 25, C("kuro", 1))
    cv.hline(41, 42, 22, C("teal", 4))  # digital clock
    cv.px(41, 24, C("steel", 5))  # start button
    cv.px(42, 24, C("orange", 4))

    # Warm oak pot drawer beneath microwave (x=29..43, y=27..29)
    cv.hline(29, 43, 27, C("cedar", 5))
    cv.hline(29, 43, 28, C("cedar", 4))
    cv.hline(29, 43, 29, C("wood", 2))
    cv.hline(34, 38, 28, C("steel", 5))

    # Recessed dark toe-kick plinth & floor shadow (y=30..31)
    cv.hline(3, 44, 30, C("kuro", 0))
    cv.hline(2, 45, 31, C("ink", 0))
    cv.px(2, 31, (0, 0, 0, 0))
    cv.px(45, 31, (0, 0, 0, 0))

    return cv


# ============================================================================
# 3. mc-ogv2-fridge-home.png (32x48, 2x3 tiles, wall)
#    Modern Bespoke Fridge & Drum Washer Duo (자취방 냉장고 & 드럼세탁기)
# ============================================================================
def build_fridge_home() -> Canvas:
    cv = Canvas(32, 48)

    # Floor contact shadow under both appliances
    cv.rect(2, 45, 29, 46, C("ink", 0))
    cv.px(2, 46, (0, 0, 0, 0))
    cv.px(29, 46, (0, 0, 0, 0))

    # ========================================================================
    # LEFT HALF (x=1..15, y=2..46): Tall Two-Tone Bespoke Refrigerator
    # ========================================================================
    # 3/4 Top plane of fridge (y=2..6, x=1..15)
    for y in range(2, 7):
        x1 = 2 if y == 2 else 1
        x2 = 14 if y == 2 else 15
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 2:
                col = C("stone", 0)
            elif y == 6:
                col = C("cream", 6) if x < 11 else C("cream", 5)  # top-front bezel gleam
            else:
                col = C("coolwhite", 4) if x < 10 else C("coolwhite", 3)
            cv.px(x, y, col)

    # Small wooden cereal/tissue tray on top of fridge (x=4..11, y=1..4 — organic silhouette!)
    cv.rect(5, 1, 8, 3, C("red", 3))  # cereal box
    cv.px(5, 1, C("red", 5))
    cv.hline(6, 7, 2, C("yellow", 4))
    cv.rect(9, 2, 10, 3, C("white", 6))  # tissue puff
    cv.hline(4, 11, 4, C("cedar", 4))
    cv.px(4, 4, C("wood", 1))
    cv.px(11, 4, C("wood", 1))
    cv.hline(5, 10, 5, C("stone", 2))  # tray shadow on fridge top

    # Upper Bespoke Satin Cream Door (x=1..15, y=7..26)
    for y in range(7, 27):
        for x in range(1, 16):
            if x == 1:
                col = C("stone", 1)
            elif x == 15:
                col = C("stone", 0)
            elif x == 2:
                col = C("cream", 6) if y < 22 else C("cream", 5)
            elif x == 14:
                # Subtle vertical recessed pocket edge on lower half
                col = C("stone", 2) if y >= 17 else C("cream", 3)
            elif y == 7:
                col = C("cream", 6) if x < 11 else C("cream", 5)
            else:
                # Smooth diagonal satin sheen across Bespoke cream glass panel
                diag = x + (y - 7) * 0.55
                if diag < 9.5:
                    col = C("cream", 6)
                elif diag < 15.5:
                    col = C("cream", 5)
                elif diag < 20.5:
                    col = C("cream", 4)
                else:
                    col = C("cream", 3)
            cv.px(x, y, col)

    # Minimal Bespoke badge
    cv.hline(7, 8, 9, C("stone", 3))

    # Colorful magnet notes & mini polaroid on upper cream door!
    # 1) Pink sticky note (x=4..6, y=11..13) + red magnet
    cv.rect(4, 11, 6, 13, C("pink", 4))
    cv.px(4, 11, C("pink", 5))
    cv.px(5, 11, C("red", 3))
    # 2) Mini polaroid photo (x=8..11, y=10..14) + yellow star magnet
    cv.rect(8, 10, 11, 14, C("white", 6))
    cv.rect(9, 11, 10, 12, C("blue", 4))
    cv.px(9, 12, C("foliage", 4))
    cv.px(9, 10, C("yellow", 4))
    # 3) Teal shopping memo (x=6..9, y=16..19) + orange magnet
    cv.rect(6, 16, 9, 19, C("teal", 5))
    cv.hline(7, 8, 17, C("teal", 2))
    cv.px(7, 18, C("teal", 2))
    cv.px(7, 16, C("orange", 4))

    # Recessed Horizontal Handle Pocket Groove (x=1..15, y=27..28)
    cv.px(1, 27, C("stone", 0))
    cv.px(15, 27, C("navy", 0))
    cv.hline(2, 14, 27, C("navy", 0))
    cv.hline(3, 13, 27, C("kuro", 1))
    cv.px(1, 28, C("navy", 0))
    cv.px(15, 28, C("navy", 0))
    cv.hline(2, 14, 28, C("navy", 1))
    # Vertical recessed handle channel accent (x=13..14, y=18..26)
    cv.vline(13, 18, 26, C("cream", 2))
    cv.vline(14, 18, 26, C("stone", 1))

    # Lower Bespoke Matte Glam Navy Freezer Door (x=1..15, y=29..44)
    for y in range(29, 45):
        for x in range(1, 16):
            if x in (1, 15) or y == 44:
                col = C("navy", 0)
            elif y == 29:
                col = C("navy", 5) if x < 10 else C("navy", 4)  # top bevel catchlight
            elif x == 2:
                col = C("navy", 4) if y < 39 else C("navy", 3)
            elif x == 14:
                col = C("navy", 1)
            else:
                diag = x + (y - 29) * 0.65
                if diag < 9.0:
                    col = C("navy", 4)
                elif diag < 14.5:
                    col = C("navy", 3)
                elif diag < 19.5:
                    col = C("navy", 2)
                else:
                    col = C("navy", 1)
            cv.px(x, y, col)

    # Fridge leveling feet (y=45)
    cv.rect(2, 45, 4, 45, C("kuro", 1))
    cv.rect(12, 45, 14, 45, C("kuro", 1))

    # ========================================================================
    # RIGHT HALF (x=16..30, y=14..46 + basket y=10..15): Stepped Drum Washer!
    # ========================================================================
    # Washer 3/4 Top Plane (x=16..30, y=14..18)
    for y in range(14, 19):
        x2 = 29 if y == 14 else 30
        for x in range(16, x2 + 1):
            if x == x2 or y == 14:
                col = C("coolwhite", 0)
            elif x == 16:
                col = C("coolwhite", 1)  # shadow cast by taller adjacent fridge!
            elif x == 17:
                col = C("coolwhite", 3)
            elif y == 18:
                col = C("white", 6) if x < 26 else C("coolwhite", 5)
            else:
                col = C("coolwhite", 5) if x < 25 else C("coolwhite", 4)
            cv.px(x, y, col)

    # Detergent Basket on top of washer (x=18..28, y=10..16 — stepped organic top!)
    # Teal liquid detergent jug (x=19..22, y=10..14)
    cv.hline(20, 21, 10, C("white", 6))  # measuring cap
    cv.rect(19, 11, 22, 14, C("teal", 3))
    cv.vline(19, 11, 14, C("teal", 5))
    cv.px(22, 12, C("teal", 1))  # jug handle
    cv.px(20, 13, C("white", 6))  # label
    # Pink fabric softener bottle (x=23..25, y=11..14)
    cv.px(24, 11, C("cream", 6))
    cv.rect(23, 12, 25, 14, C("pink", 4))
    cv.px(23, 12, C("pink", 5))
    cv.px(25, 13, C("pink", 2))
    # Folded white hand towel (x=26..27, y=13..14)
    cv.rect(26, 13, 27, 14, C("white", 6))
    # Woven cedar basket rim (x=18..28, y=14..16)
    cv.box(18, 14, 28, 16, C("wood", 0))
    cv.hline(19, 27, 14, C("cedar", 5))
    for x in range(19, 28):
        cv.px(x, 15, C("cedar", 4) if x % 2 == 0 else C("cedar", 3))
    cv.hline(19, 27, 17, C("coolwhite", 2))  # basket shadow on washer top

    # Washer Control Panel Strip (x=16..30, y=19..23)
    for y in range(19, 24):
        for x in range(16, 31):
            if x == 30:
                col = C("coolwhite", 0)
            elif y == 23:
                col = C("coolwhite", 2)
            elif x == 16:
                col = C("coolwhite", 1)
            elif x == 17:
                col = C("coolwhite", 3)
            else:
                col = C("coolwhite", 5) if y <= 20 else C("coolwhite", 4)
            cv.px(x, y, col)
    # Detergent pull-out drawer (x=17..20, y=20..22)
    cv.vline(20, 20, 22, C("coolwhite", 2))
    cv.hline(18, 19, 21, C("coolwhite", 2))
    # Center silver rotary dial (x=22..24, y=20..22)
    cv.rect(22, 20, 24, 22, C("steel", 4))
    cv.px(22, 20, C("white", 6))
    cv.px(24, 22, C("steel", 1))
    cv.px(23, 21, C("kuro", 1))
    # Right dark LED display (x=26..29, y=20..22)
    cv.rect(26, 20, 29, 22, C("kuro", 0))
    cv.px(27, 21, C("teal", 5))
    cv.px(28, 21, C("green", 4))

    # Washer Front Body (x=16..30, y=24..44)
    for y in range(24, 45):
        for x in range(16, 31):
            if x == 30 or y == 44:
                col = C("coolwhite", 0)
            elif x == 16:
                col = C("coolwhite", 1)  # fridge cast shadow
            elif x == 17:
                col = C("coolwhite", 2) if y > 34 else C("coolwhite", 3)
            elif x == 29:
                col = C("coolwhite", 2)
            elif y == 24:
                col = C("white", 6) if x < 25 else C("coolwhite", 5)
            elif y >= 42:
                col = C("coolwhite", 2) if x > 22 else C("coolwhite", 3)
            else:
                col = C("coolwhite", 5) if (x + y * 0.4) < 34 else C("coolwhite", 4)
            cv.px(x, y, col)

    # Circular Dark-Glass Porthole Door centered at (23.0, 33.0)
    cx, cy = 23.0, 33.0
    for y in range(27, 40):
        for x in range(17, 30):
            dist = math.hypot(x - cx, y - cy)
            if dist > 5.75:
                continue
            if dist > 4.65:
                # Outer bezel shadow / metallic rim contour
                col = C("kuro", 0) if (x > cx or y > cy) else C("steel", 2)
            elif dist > 3.55:
                # Thick sleek dark-chrome porthole bezel
                if x < cx and y < cy:
                    col = C("steel", 5)
                elif x < cx or y < cy:
                    col = C("kuro", 3)
                else:
                    col = C("kuro", 1)
            else:
                # Convex dark tinted glass interior (glass[0..6])
                # Diagonal top-left specular crescent + colorful laundry hint at bottom
                if -2.4 <= (x - cx) <= -0.3 and -2.6 <= (y - cy) <= -0.6:
                    col = C("glass", 6) if (x - cx + y - cy) < -2.3 else C("glass", 5)
                elif y - cy >= 1.5:
                    # Subtle tumbling laundry & water inside drum
                    if x < 23:
                        col = C("pink", 3) if y == 35 else C("glass", 2)
                    else:
                        col = C("blue", 3) if y == 35 else C("glass", 1)
                elif x + y < cx + cy:
                    col = C("glass", 3)
                elif x + y < cx + cy + 2.2:
                    col = C("glass", 2)
                else:
                    col = C("glass", 1) if dist < 2.6 else C("glass", 0)
            cv.px(x, y, col)

    # Porthole right-side latch grip (x=27..28, y=32..34)
    cv.vline(28, 32, 34, C("kuro", 2))
    cv.px(27, 33, C("steel", 4))

    # Bottom-right drain filter service hatch (x=26..28, y=41..43)
    cv.box(26, 41, 28, 43, C("coolwhite", 1))
    cv.px(27, 42, C("coolwhite", 3))

    # Washer rubber feet (y=45)
    cv.rect(17, 45, 19, 45, C("kuro", 1))
    cv.rect(27, 45, 28, 45, C("kuro", 1))

    return cv


# ============================================================================
# 4. mc-ogv2-wardrobe-mirror.png (32x48, 2x3 tiles, wall)
#    Sliding Mirror-Door Wardrobe (전신거울 슬라이딩 옷장)
# ============================================================================
def build_wardrobe_mirror() -> Canvas:
    cv = Canvas(32, 48)

    # Floor contact shadow & bracket feet base (y=44..46)
    cv.rect(4, 45, 27, 46, C("ink", 0))
    cv.hline(3, 28, 45, C("ink", 0))
    # Carved wooden corner bracket feet (x=2..6 and x=25..29, y=44..46)
    cv.hline(2, 29, 44, C("wood", 0))
    cv.hline(3, 28, 44, C("cedar", 2))
    for lx, is_left in ((2, True), (25, False)):
        cv.rect(lx, 44, lx + 4, 46, C("wood", 0))
        cv.rect(lx + 1, 44, lx + 3, 45, C("cedar", 4 if is_left else 3))
        cv.px(lx + 1, 44, C("cedar", 5 if is_left else 4))
    # Arched cutout under apron
    cv.rect(7, 45, 24, 46, C("ink", 0))

    # --- 3/4 Top Plane & Overhanging Walnut/Cedar Cornice (y=4..10, x=1..30) ---
    # Top plane (x=2..29, y=4..7)
    for y in range(4, 8):
        x1 = 3 if y == 4 else 2
        x2 = 28 if y == 4 else 29
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 4:
                col = C("wood", 0)
            else:
                col = C("cedar", 5) if x < 17 else C("cedar", 4)
            cv.px(x, y, col)

    # Overhanging crown cornice molding (x=1..30, y=8..10 — juts 1px wider on each side!)
    cv.hline(1, 30, 8, C("wood", 0))
    cv.hline(2, 29, 8, C("cedar", 6))
    cv.hline(20, 29, 8, C("cedar", 5))
    cv.hline(1, 30, 9, C("cedar", 4))
    cv.px(1, 9, C("wood", 0))
    cv.px(30, 9, C("wood", 0))
    cv.hline(2, 16, 9, C("cedar", 5))
    cv.hline(1, 30, 10, C("wood", 0))
    cv.hline(2, 29, 10, C("wood", 2))

    # --- Organic Storage Hatbox & Folded Knit Throw on Top (y=1..6) ---
    # 1) Round Cream Hatbox with Ribbon (x=5..14, y=1..6)
    cv.hline(6, 13, 1, C("stone", 1))
    cv.hline(5, 14, 2, C("cream", 6))
    cv.px(5, 2, C("stone", 1))
    cv.px(14, 2, C("stone", 1))
    cv.hline(5, 14, 3, C("maple", 4))  # ribbon band under lid
    cv.px(5, 3, C("maple", 1))
    cv.px(14, 3, C("maple", 1))
    cv.px(9, 3, C("red", 5))  # ribbon bow highlight
    for y in range(4, 7):
        for x in range(6, 14):
            if x in (6, 13) and y == 6:
                col = C("cedar", 3)  # rounded bottom shadow on cornice
            elif x == 6:
                col = C("stone", 1)
            elif x == 13:
                col = C("stone", 0)
            elif x <= 8:
                col = C("cream", 6)
            elif x <= 10:
                col = C("cream", 5)
            else:
                col = C("cream", 4) if x == 11 else C("cream", 3)
            cv.px(x, y, col)
    cv.hline(7, 13, 6, C("cedar", 2))  # soft contact shadow on top plane

    # 2) Folded Teal & Kinari Knit Blankets on right top (x=17..25, y=2..6)
    cv.hline(18, 24, 2, C("kinari", 0))
    cv.hline(17, 25, 3, C("kinari", 5))
    cv.px(17, 3, C("kinari", 0))
    cv.px(25, 3, C("kinari", 0))
    cv.hline(18, 24, 4, C("kinari", 3))
    cv.hline(17, 25, 4, C("teal", 0))
    cv.hline(18, 24, 4, C("kinari", 4))
    cv.hline(17, 25, 5, C("teal", 4))
    cv.px(17, 5, C("teal", 0))
    cv.px(25, 5, C("teal", 0))
    cv.px(18, 5, C("teal", 5))
    cv.hline(18, 25, 6, C("cedar", 2))

    # --- Main Wardrobe Body & Sliding Doors (x=2..29, y=11..35) ---
    # Outer vertical carcass stiles
    for y in range(11, 44):
        cv.px(2, y, C("wood", 0))
        cv.px(3, y, C("cedar", 5) if y < 35 else C("cedar", 4))
        cv.px(28, y, C("cedar", 3) if y < 35 else C("cedar", 2))
        cv.px(29, y, C("wood", 0))

    # Left Sliding Door: Warm Paneled Wood Grain (x=4..16, y=11..34)
    for y in range(11, 35):
        for x in range(4, 17):
            if y == 11:
                col = C("wood", 1)  # shadow under cornice
            elif x == 16:
                col = C("wood", 1)  # front door overlap edge
            elif x in (4, 5) or x == 15 or y in (12, 23, 33, 34):
                # Door rails & stiles
                if x == 4:
                    col = C("cedar", 5)
                elif y == 12 or y == 23:
                    col = C("cedar", 4)
                else:
                    col = C("cedar", 3)
            else:
                # Two recessed wood-grain Shaker panels (x=6..14, y=13..22 & y=24..32)
                if x == 6 or y in (13, 24):
                    col = C("cedar", 2)  # recessed inner top/left bevel shadow
                elif x == 14 or y in (22, 32):
                    col = C("cedar", 5)  # inner bottom/right catchlight
                else:
                    # Rich organic wood-grain wave
                    grain = (x * 2 + y) % 7
                    if grain == 0:
                        col = C("cedar", 5)
                    elif grain in (1, 2, 4):
                        col = C("cedar", 4)
                    elif grain in (3, 5):
                        col = C("cedar", 3)
                    else:
                        col = C("cedar", 2)
            cv.px(x, y, col)

    # Recessed vertical finger pull on left sliding door (x=14..15, y=20..25)
    cv.vline(14, 20, 25, C("wood", 1))
    cv.vline(15, 20, 25, C("yellow", 4))
    cv.px(15, 20, C("yellow", 5))

    # Right Sliding Door: Full-Length Bevel-Framed Mirror (x=17..27, y=11..34)
    for y in range(11, 35):
        for x in range(17, 28):
            if y == 11 or x == 17:
                # Cast shadow from overlapping left sliding door & top cornice!
                col = C("wood", 1) if (y == 11 or y > 32) else C("glass", 1)
            elif x == 27 or y in (12, 34):
                col = C("cedar", 3) if y < 34 else C("cedar", 2)
            elif x == 18 or y == 13:
                col = C("glass", 2)  # inner mirror bevel shadow
            elif x == 26 or y == 33:
                col = C("glass", 5)  # beveled mirror edge glint
            else:
                # Mirror glass surface (x=19..25, y=14..32)
                # Base vertical sky/room reflection + crisp 45-deg sheen bands
                d = x + y
                if d in (36, 37):
                    col = C("white", 6) if d == 36 else C("coolwhite", 5)
                elif d in (35, 38):
                    col = C("glass", 6)
                elif d == 43:
                    col = C("coolwhite", 5)
                elif d == 44:
                    col = C("glass", 6)
                elif y >= 30:
                    # Subtle warm wooden floor reflection in lower mirror
                    col = C("cream", 4) if y == 31 else C("glass", 4)
                elif y < 19:
                    col = C("glass", 3)
                elif y < 25:
                    col = C("glass", 4)
                else:
                    col = C("glass", 5)
            cv.px(x, y, col)

    # Sliding track divider at y=35
    cv.hline(3, 28, 35, C("wood", 1))
    cv.hline(4, 27, 35, C("steel", 3))

    # --- Two Bottom Pull Drawers (x=4..27, y=36..39 & y=40..43) ---
    for dy_top in (36, 40):
        for y in range(dy_top, dy_top + 4):
            for x in range(4, 28):
                if y == dy_top:
                    col = C("cedar", 5) if x < 19 else C("cedar", 4)
                elif y == dy_top + 3:
                    col = C("wood", 1)
                elif x == 4:
                    col = C("cedar", 5)
                elif x == 27:
                    col = C("cedar", 2)
                else:
                    col = C("cedar", 4) if (x + y) % 5 != 0 else C("cedar", 3)
                cv.px(x, y, col)
        # Twin brushed brass drawer pulls
        for hx in (8, 20):
            cv.hline(hx, hx + 2, dy_top + 1, C("yellow", 5))
            cv.px(hx + 2, dy_top + 1, C("yellow", 4))
            cv.hline(hx, hx + 2, dy_top + 2, C("wood", 2))

    return cv


# ============================================================================
# 5. mc-ogv2-desk-home.png (32x32, 2x2 tiles, wall)
#    Student/Freelancer Home Study & PC Desk (원룸 노트북·모니터 책상)
# ============================================================================
def build_desk_home() -> Canvas:
    cv = Canvas(32, 32)

    # Under-desk floor & kneehole shadow (ink[0..1])
    cv.rect(3, 21, 28, 30, C("ink", 0))
    cv.rect(5, 21, 20, 28, C("ink", 1))
    cv.hline(5, 27, 30, C("ink", 0))

    # --- Upper Hutch Shelf (x=3..28, y=2..11) ---
    # Hutch side uprights & recessed warm wood back
    for y in range(2, 12):
        for x in range(3, 29):
            if x in (3, 28) or y == 2:
                col = C("wood", 0)
            elif x == 4:
                col = C("cedar", 5)
            elif x == 27:
                col = C("cedar", 3)
            elif y == 3:
                col = C("cedar", 5) if x < 18 else C("cedar", 4)
            elif y == 7:
                col = C("cedar", 6) if x < 20 else C("cedar", 5)  # shelf top plank
            elif y == 8:
                col = C("cedar", 3)  # shelf front thickness
            elif y == 9:
                col = C("wood", 1)  # under-shelf shadow
            else:
                col = C("cedar", 2) if y < 7 else C("cedar", 3)
            cv.px(x, y, col)

    # Books on hutch shelf left (x=5..14, y=1..6 — stepped heights protruding to y=1!)
    # Red book (x=5..6, y=2..6)
    cv.rect(5, 2, 6, 6, C("red", 3))
    cv.vline(5, 2, 6, C("red", 5))
    cv.hline(5, 6, 4, C("cream", 5))
    # Tall navy book protruding above top rail (x=7..8, y=1..6)
    cv.rect(7, 1, 8, 6, C("navy", 2))
    cv.vline(7, 1, 6, C("navy", 4))
    cv.px(7, 2, C("white", 6))
    # Teal reference binder (x=9..11, y=2..6)
    cv.rect(9, 2, 11, 6, C("teal", 3))
    cv.vline(9, 2, 6, C("teal", 5))
    cv.px(10, 3, C("white", 6))
    cv.px(11, 6, C("teal", 1))
    # Leaning orange/yellow notebook (x=12..14, y=3..6)
    cv.rect(12, 3, 13, 6, C("orange", 4))
    cv.px(12, 3, C("yellow", 5))
    cv.px(14, 5, C("orange", 3))
    cv.px(14, 6, C("orange", 2))

    # Mini memo card on hutch back (x=16..19, y=4..6)
    cv.rect(16, 4, 19, 6, C("cream", 5))
    cv.hline(16, 19, 4, C("red", 4))

    # Tiny Potted Succulent on hutch right (x=22..26, y=1..6 — organic leaf rosette!)
    cv.px(24, 1, C("foliage", 6))
    cv.hline(23, 25, 2, C("foliage", 5))
    cv.px(24, 2, C("foliage", 6))
    cv.hline(22, 26, 3, C("foliage", 4))
    cv.px(22, 3, C("foliage", 5))
    cv.px(26, 3, C("foliage", 2))
    cv.px(24, 3, C("foliage", 3))
    # Terracotta mini pot (x=23..25, y=4..6)
    cv.hline(23, 25, 4, C("brick", 5))
    cv.rect(23, 5, 25, 6, C("brick", 4))
    cv.px(25, 5, C("brick", 2))
    cv.px(25, 6, C("brick", 1))

    # --- Broad 3/4 Warm Wood Desktop (x=1..30, y=12..20 — wider than hutch!) ---
    for y in range(12, 21):
        x1 = 2 if y == 12 else 1
        x2 = 29 if y == 12 else 30
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (12, 20):
                col = C("wood", 0)
            elif y == 18:
                col = C("cedar", 6) if x < 23 else C("cream", 5)  # top-front bevel
            elif y == 19:
                col = C("cedar", 4) if x < 20 else C("cedar", 3)  # desktop front thickness
            else:
                # Warm oak desktop with soft pool of lamp light on right (x=22..28)
                if 22 <= x <= 28 and 14 <= y <= 17:
                    col = C("cream", 5) if (x + y) % 2 == 0 else C("cedar", 6)
                elif x < 16:
                    col = C("cedar", 5) if (x + y) % 6 != 0 else C("cedar", 6)
                else:
                    col = C("cedar", 4) if (x + y) % 4 == 0 else C("cedar", 5)
            cv.px(x, y, col)

    # --- Wide Monitor (x=10..21, y=7..15) ---
    cv.rect(10, 7, 21, 13, C("kuro", 0))
    cv.hline(11, 20, 7, C("kuro", 3))  # top bezel gleam
    # Glowing IDE + browser dual-pane screen (x=11..20, y=8..12)
    cv.rect(11, 8, 15, 12, C("navy", 1))
    cv.hline(12, 14, 9, C("teal", 4))
    cv.hline(12, 15, 10, C("pink", 4))
    cv.hline(12, 13, 11, C("yellow", 4))
    cv.rect(16, 8, 20, 12, C("glass", 5))
    cv.hline(16, 20, 8, C("blue", 4))
    cv.hline(17, 19, 10, C("coolwhite", 5))
    # Monitor neck & stand
    cv.rect(15, 14, 16, 14, C("steel", 3))
    cv.hline(13, 18, 15, C("steel", 4))
    cv.px(13, 15, C("steel", 6))

    # --- Open Laptop on Left (x=3..9, y=10..17) ---
    # Tilted aluminum screen
    cv.rect(3, 10, 8, 14, C("steel", 1))
    cv.hline(4, 7, 10, C("steel", 5))
    cv.rect(4, 11, 7, 13, C("glass", 5))
    cv.px(4, 11, C("white", 6))
    cv.hline(5, 7, 12, C("glass", 4))
    # Keyboard base on desk
    cv.rect(4, 15, 9, 17, C("steel", 5))
    cv.rect(5, 15, 8, 16, C("kuro", 1))
    cv.px(9, 17, C("steel", 2))

    # --- Warm Brass Desk Lamp on Right (x=24..29, y=8..16) ---
    # Weighted brass base (x=26..28, y=15..16)
    cv.hline(26, 28, 15, C("yellow", 4))
    cv.px(26, 15, C("yellow", 5))
    cv.hline(26, 28, 16, C("yellow", 2))
    # Slender angled brass arm
    cv.px(28, 14, C("yellow", 3))
    cv.px(29, 13, C("yellow", 4))
    cv.px(29, 12, C("yellow", 4))
    cv.px(28, 11, C("yellow", 5))
    cv.px(27, 10, C("yellow", 5))
    # Brass dome shade & warm glowing bulb
    cv.hline(24, 27, 9, C("orange", 4))
    cv.hline(25, 26, 8, C("yellow", 5))
    cv.hline(24, 27, 10, C("yellow", 3))
    cv.hline(24, 26, 11, C("cream", 6))

    # --- Coffee Mug (x=21..23, y=15..17) ---
    cv.rect(21, 15, 22, 17, C("white", 6))
    cv.px(21, 15, C("wood", 1))  # dark coffee
    cv.px(22, 17, C("coolwhite", 3))
    cv.px(23, 16, C("white", 4))  # mug handle

    # --- Lower Left Wooden Leg & Right 2-Drawer Pedestal (y=21..30) ---
    # Left leg (x=2..4, y=21..30)
    cv.rect(2, 21, 4, 30, C("wood", 0))
    cv.vline(3, 21, 29, C("cedar", 4))
    cv.px(3, 21, C("cedar", 5))

    # Right 2-drawer pedestal (x=21..29, y=21..30)
    for y in range(21, 31):
        for x in range(21, 30):
            if x in (21, 29) or y == 30:
                col = C("wood", 0)
            elif y in (21, 26):
                col = C("cedar", 5)
            elif y == 25:
                col = C("wood", 1)
            elif x == 22:
                col = C("cedar", 5)
            elif x == 28:
                col = C("cedar", 2)
            else:
                col = C("cedar", 4) if y < 25 else C("cedar", 3)
            cv.px(x, y, col)
    cv.hline(24, 26, 23, C("steel", 5))
    cv.hline(24, 26, 28, C("steel", 5))

    # --- Cozy Rounded Swivel Chair Tucked in Front (x=8..19, y=17..31) ---
    # Seat cushion peeking at sides (x=8..19, y=24..26)
    cv.rect(8, 24, 19, 26, C("teal", 0))
    cv.hline(9, 18, 25, C("teal", 2))
    # Rounded plush backrest overlapping front edge of desk (x=8..19, y=17..25)
    for y in range(17, 26):
        if y == 17:
            x1, x2 = 10, 17
        elif y in (18, 25):
            x1, x2 = 9, 18
        else:
            x1, x2 = 8, 19
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y in (17, 25):
                col = C("teal", 0)
            elif y == 18:
                col = C("coolwhite", 5) if x < 15 else C("teal", 5)  # top cushion piping highlight
            elif y == 19:
                col = C("teal", 5) if x < 16 else C("teal", 4)
            elif x < 14 and y < 23:
                col = C("teal", 4)
            elif y < 24:
                col = C("teal", 3) if x < 17 else C("teal", 2)
            else:
                col = C("teal", 2)
            cv.px(x, y, col)

    # Central gas-lift post & 3-caster star base (y=26..31)
    cv.rect(13, 26, 14, 28, C("kuro", 1))
    cv.px(13, 27, C("kuro", 4))
    cv.hline(9, 18, 29, C("kuro", 2))
    cv.hline(11, 16, 28, C("kuro", 3))
    # 3 visible caster wheels (left x=9..10, center x=13..14, right x=17..18)
    for wx in (9, 13, 17):
        cv.rect(wx, 30, wx + 1, 31, C("kuro", 0))
        cv.px(wx, 30, C("steel", 3))

    return cv


# ============================================================================
# 6. mc-ogv2-tv-console.png (48x32, 3x2 tiles, wall)
#    Wide Smart TV, Soundbar & Game Console Media Stand (와이드 스마트TV 거실장)
# ============================================================================
def build_tv_console() -> Canvas:
    cv = Canvas(48, 32)

    # Floor contact shadow under low mid-century console (ink[0])
    cv.rect(5, 29, 42, 31, C("ink", 0))
    cv.hline(4, 43, 30, C("ink", 0))
    cv.px(5, 31, (0, 0, 0, 0))
    cv.px(42, 31, (0, 0, 0, 0))

    # --- Tapered Mid-Century Walnut Legs + Inset Rear Legs (y=28..31) ---
    # Rear inset legs & center support foot
    for rx in (10, 23, 36):
        cv.rect(rx, 28, rx + 1, 29, C("darkwood", 0))
        cv.px(rx, 28, C("cedar", 2))
    # Splayed tapered front walnut legs with brass ferrule tips!
    # Left front leg (splaying slightly outward from x=4..6 at y=28 to x=3..5 at y=31)
    cv.rect(4, 28, 6, 29, C("darkwood", 0))
    cv.px(5, 28, C("cedar", 4))
    cv.px(5, 29, C("cedar", 3))
    cv.rect(3, 30, 5, 31, C("darkwood", 0))
    cv.px(4, 30, C("yellow", 5))  # brass tip
    cv.px(4, 31, C("yellow", 3))
    # Right front leg (x=41..43 at y=28 to x=42..44 at y=31)
    cv.rect(41, 28, 43, 29, C("darkwood", 0))
    cv.px(42, 28, C("cedar", 3))
    cv.px(42, 29, C("cedar", 2))
    cv.rect(42, 30, 44, 31, C("darkwood", 0))
    cv.px(43, 30, C("yellow", 4))  # brass tip
    cv.px(43, 31, C("yellow", 2))

    # --- Low Walnut Mid-Century Media Console (x=1..46, y=16..27) ---
    # 3/4 Top Plane (x=1..46, y=16..20)
    for y in range(16, 21):
        x1 = 2 if y == 16 else 1
        x2 = 45 if y == 16 else 46
        for x in range(x1, x2 + 1):
            if x in (x1, x2) or y == 16:
                col = C("darkwood", 0)
            elif y == 20:
                col = C("cedar", 4) if x < 28 else C("cedar", 3)  # warm top-front lip bevel
            else:
                # Rich walnut top sheen
                if x < 18:
                    col = C("cedar", 3) if (x + y) % 5 == 0 else C("darkwood", 5)
                elif x < 34:
                    col = C("darkwood", 5) if (x + y) % 3 != 0 else C("darkwood", 4)
                else:
                    col = C("darkwood", 4)
            cv.px(x, y, col)

    # Console Front Face: Slatted Walnut Doors + Open Center Shelf (x=1..46, y=21..27)
    cv.hline(1, 46, 27, C("darkwood", 0))
    cv.hline(2, 45, 27, C("darkwood", 1))
    cv.px(1, 27, C("darkwood", 0))
    cv.px(46, 27, C("darkwood", 0))
    for y in range(21, 27):
        cv.px(1, y, C("darkwood", 0))
        cv.px(46, y, C("darkwood", 0))

    # Left slatted walnut door (x=2..13, y=21..26) & Right slatted door (x=34..45, y=21..26)
    for x1, x2, knob_x in ((2, 13, 12), (34, 45, 35)):
        for y in range(21, 27):
            for x in range(x1, x2 + 1):
                if y == 21:
                    col = C("darkwood", 2)
                elif y == 26:
                    col = C("darkwood", 1)
                else:
                    slat = (x - x1) % 2
                    if slat == 0:
                        col = C("cedar", 3) if x < 20 else C("darkwood", 5)
                    else:
                        col = C("darkwood", 2)
                cv.px(x, y, col)
        cv.px(knob_x, 23, C("yellow", 5))
        cv.px(knob_x, 24, C("darkwood", 1))

    # Open Center Media Shelf (x=14..33, y=21..26) with PS5 Slim, Switch Dock & Game Cases!
    cv.rect(14, 21, 33, 26, C("darkwood", 0))
    cv.hline(14, 33, 26, C("darkwood", 2))  # inner bottom shelf floor
    # 1) White PS5 Slim horizontal console (x=15..21, y=23..25)
    cv.hline(15, 21, 23, C("white", 6))
    cv.hline(15, 21, 24, C("kuro", 1))
    cv.px(16, 24, C("blue", 5))  # iconic blue LED accent!
    cv.px(17, 24, C("blue", 4))
    cv.hline(15, 21, 25, C("coolwhite", 4))
    # 2) Nintendo Switch Dock with Red/Teal Joy-Cons (x=23..27, y=21..25)
    cv.rect(23, 22, 27, 25, C("kuro", 2))
    cv.vline(23, 22, 25, C("kuro", 3))
    cv.px(23, 21, C("red", 5))   # left Neon Red Joy-Con
    cv.px(24, 21, C("red", 4))
    cv.px(25, 21, C("kuro", 3))  # tablet top edge
    cv.px(26, 21, C("teal", 5))  # right Neon Blue/Teal Joy-Con
    cv.px(27, 21, C("teal", 4))
    cv.px(24, 24, C("green", 5))  # dock TV-mode LED
    # 3) Colorful Game Cases on right of shelf (x=29..32, y=22..25)
    cv.vline(29, 22, 25, C("blue", 4))
    cv.px(29, 22, C("white", 6))
    cv.vline(30, 22, 25, C("red", 4))
    cv.px(30, 22, C("white", 6))
    cv.vline(31, 22, 25, C("teal", 4))
    cv.vline(32, 23, 25, C("yellow", 4))

    # --- Flanking Console Props for Non-Boxy Organic Silhouette! ---
    # Left: Lush Potted Houseplant (x=2..7, y=9..18)
    # Ceramic pot (x=3..6, y=15..18)
    cv.rect(3, 15, 6, 18, C("cream", 4))
    cv.vline(3, 15, 18, C("stone", 1))
    cv.vline(6, 15, 18, C("stone", 0))
    cv.vline(4, 15, 17, C("cream", 6))
    cv.hline(4, 5, 18, C("cream", 3))
    # Arching monstera/fiddle foliage (x=2..7, y=9..14)
    leaves = [
        (4, 9, 6), (5, 9, 5),
        (3, 10, 5), (4, 10, 4), (5, 10, 6), (6, 10, 4),
        (2, 11, 5), (3, 11, 4), (5, 11, 3), (6, 11, 5), (7, 11, 3),
        (2, 12, 3), (3, 12, 6), (4, 12, 3), (5, 12, 4), (7, 12, 2),
        (3, 13, 2), (4, 13, 5), (5, 13, 3), (6, 13, 2),
        (4, 14, 2), (5, 14, 1),
    ]
    for lx, ly, li in leaves:
        cv.px(lx, ly, C("foliage", li))

    # Right: Cylindrical Smart Speaker + Reed Diffuser (x=40..45, y=11..18)
    # Smart speaker (x=40..43, y=12..18)
    cv.hline(41, 42, 12, C("cedar", 5))
    cv.hline(40, 43, 13, C("teal", 5))  # glowing smart ring
    cv.px(40, 13, C("kuro", 1))
    cv.px(43, 13, C("kuro", 0))
    for y in range(14, 19):
        cv.px(40, y, C("kuro", 3))
        cv.px(41, y, C("kuro", 2))
        cv.px(42, y, C("kuro", 1))
        cv.px(43, y, C("kuro", 0))
    # Reed diffuser (x=44..45, y=11..18)
    cv.px(44, 11, C("cream", 5))
    cv.px(45, 12, C("cream", 6))
    cv.px(44, 13, C("cream", 4))
    cv.px(45, 13, C("cream", 5))
    cv.px(44, 14, C("yellow", 5))  # brass neck
    cv.rect(44, 15, 45, 18, C("glass", 4))
    cv.px(44, 16, C("glass", 6))
    cv.px(45, 18, C("glass", 2))

    # --- Ultra-Slim 55" Smart TV (x=8..39, y=2..17) ---
    # Minimalist V-stands on console top (x=12..14 & x=33..35, y=16..17)
    for sx in (12, 33):
        cv.px(sx + 1, 16, C("steel", 3))
        cv.px(sx, 17, C("steel", 5))
        cv.px(sx + 2, 17, C("steel", 2))

    # TV Outer Ultra-Thin Bezel (x=8..39, y=2..15)
    cv.rect(8, 2, 39, 15, C("kuro", 0))
    cv.hline(9, 38, 2, C("kuro", 3))   # top titanium bezel catchlight
    cv.hline(9, 22, 2, C("kuro", 4))
    cv.hline(9, 38, 15, C("kuro", 1))  # bottom chin bezel
    cv.px(24, 15, C("coolwhite", 5))   # center logo / standby pinpoint

    # Scenic Sunset Horizon + Smart UI Screen (x=9..38, y=3..14 — 30x12 pixels!)
    sun_cx, sun_cy = 27.5, 7.5
    # Mountain/city skyline height per column x (9..38)
    skyline = [
        10, 10, 9, 9, 10, 11, 10, 9, 8, 9,
        10, 11, 11, 10, 10, 11, 11, 11, 11, 11,
        10, 9, 9, 10, 8, 8, 9, 10, 10, 11,
    ]
    for y in range(3, 15):
        for x in range(9, 39):
            dist_sun = math.hypot(x - sun_cx, y - sun_cy)
            ridge_y = skyline[x - 9]
            if y >= 12:
                # Shimmering sunset ocean/bay reflection
                if abs(x - sun_cx) <= 2.2 and (x + y) % 2 == 0:
                    col = C("yellow", 5) if y == 12 else C("orange", 4)
                elif abs(x - sun_cx) <= 4.5 and y == 12:
                    col = C("pink", 3)
                else:
                    col = C("glass", 3) if (x + y) % 3 != 0 else C("navy", 2)
                    if y == 14:
                        col = C("navy", 1)
            elif y >= ridge_y:
                # Silhouetted distant mountains & city towers against dusk
                col = C("navy", 0) if y > ridge_y else C("navy", 1)
            elif dist_sun <= 1.7:
                col = C("cream", 6)
            elif dist_sun <= 2.9:
                col = C("yellow", 5)
            elif y == 3:
                col = C("navy", 2)
            elif y == 4:
                col = C("navy", 3)
            elif y == 5:
                col = C("pink", 2) if abs(x - sun_cx) > 7 else C("pink", 3)
            elif y == 6:
                col = C("pink", 3) if abs(x - sun_cx) > 6 else C("pink", 4)
            elif y == 7:
                col = C("orange", 3) if abs(x - sun_cx) > 6 else C("orange", 4)
            elif y == 8:
                col = C("orange", 4) if abs(x - sun_cx) > 5 else C("orange", 5)
            else:
                col = C("yellow", 4) if abs(x - sun_cx) < 6 else C("orange", 4)

            # Diagonal glossy screen reflection at top-left
            if (x - 9) + (y - 3) in (2, 3) and y <= 7 and x <= 15:
                col = C("glass", 5) if (x + y) % 2 == 0 else C("navy", 4)
            cv.px(x, y, col)

    # Tiny twinkling twilight stars & floating Smart TV media tiles (bottom-left)
    cv.px(13, 3, C("coolwhite", 5))
    cv.px(34, 4, C("coolwhite", 4))
    # Smart UI app cards at bottom-left of screen (x=10..19, y=13)
    cv.hline(10, 12, 13, C("red", 4))        # streaming app 1
    cv.hline(14, 16, 13, C("teal", 4))       # game hub app 2
    cv.hline(18, 20, 13, C("coolwhite", 5))  # active selected tile

    # --- Sleek Soundbar in front of TV on Console Top (x=15..32, y=17..19) ---
    cv.rect(15, 17, 32, 19, C("kuro", 0))
    cv.hline(16, 31, 17, C("kuro", 3))
    cv.hline(16, 23, 17, C("kuro", 4))
    cv.hline(16, 31, 18, C("kuro", 1))
    cv.px(24, 18, C("teal", 5))  # soundbar status LED

    return cv


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        ("mc-ogv2-bed-single.png", build_bed_single),
        ("mc-ogv2-kitchen-compact.png", build_kitchen_compact),
        ("mc-ogv2-fridge-home.png", build_fridge_home),
        ("mc-ogv2-wardrobe-mirror.png", build_wardrobe_mirror),
        ("mc-ogv2-desk-home.png", build_desk_home),
        ("mc-ogv2-tv-console.png", build_tv_console),
    ]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    reports = []
    for filename, fn in builders:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        reports.append(rep)

    print("| Sprite | Size | Opaque | Colors | pv | av | pure_black | Status |")
    print("|---|---:|---:|---:|---:|---:|---:|---|")
    all_ok = True
    for r in reports:
        status = "PASS" if r.ok else f"FAIL ({', '.join(r.errors)})"
        if not r.ok:
            all_ok = False
        print(
            f"| `{r.path.name}` | `{r.width}x{r.height}` | {r.opaque_pixels} | "
            f"{r.unique_colors} | {r.palette_violations} | {r.alpha_violations} | "
            f"{r.pure_black_pixels} | **{status}** |"
        )

    if not all_ok:
        sys.exit(1)
    print(f"\nSummary: {len(reports)}/{len(reports)} PASS (pv=0, av=0, pure_black=0)")


if __name__ == "__main__":
    main()
