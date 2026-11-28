#!/usr/bin/env python3
"""OGv2 Wave-2 Worker 07: Korean Wedding/Banquet Hall & Military Barracks/PX (Pure 1-Pass).

Generates 6 strict 3/4 top-down pixel-art sprites locked to `fable-city.json`
with binary alpha ({0, 255}) and zero #000000 pixels:
  1. kr2-wedding-arch-stage.png   (64x48, 4x3, wall)
  2. kr2-banquet-round-8.png      (48x48, 3x3, floor)
  3. kr2-gift-reception-desk.png  (48x32, 3x2, floor)
  4. kr2-barracks-bunk-locker.png (48x48, 3x3, wall)
  5. kr2-barracks-armory-rack.png (48x32, 3x2, wall)
  6. kr2-px-freezer-counter.png   (48x32, 3x2, floor)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = REPO_ROOT / "tiledata" / "modern-city" / "ogv2-wave2-venues" / "pieces"

sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Typed ramp accessor backed strictly by fable-city.json."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hexes in raw.items():
            cols: list[RGBA] = []
            for h in hexes:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
                assert rgb[:3] != (0, 0, 0), f"Pure black found in {name}"
                cols.append(rgb)
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        if idx < 0:
            idx = 0
        elif idx >= len(arr):
            idx = len(arr) - 1
        return arr[idx]


class Canvas:
    """Integer RGBA pixel buffer with zero anti-aliasing."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[RGBA] = [CLEAR] * (w * h)

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, outline: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


def draw_rose(cv: Canvas, P: PaletteBank, cx: int, cy: int, kind: str = "white", big: bool = False) -> None:
    """Sculpt a tiny 3x3 or 4x4 multi-shade rose blossom."""
    if kind == "white":
        c_shadow = P.c("white", 2)
        c_mid = P.c("white", 5)
        c_hi = P.c("white", 6)
        c_core = P.c("cream", 5)
    elif kind == "blush":
        c_shadow = P.c("pink", 2)
        c_mid = P.c("pink", 4)
        c_hi = P.c("pink", 5)
        c_core = P.c("white", 6)
    else:  # deep pink
        c_shadow = P.c("pink", 1)
        c_mid = P.c("pink", 3)
        c_hi = P.c("pink", 5)
        c_core = P.c("pink", 4)

    if big:
        for dy in range(-1, 3):
            for dx in range(-1, 3):
                if (dx in (-1, 2)) and (dy in (-1, 2)):
                    continue
                col = c_hi if (dx + dy <= 0) else (c_mid if dx + dy <= 2 else c_shadow)
                cv.px(cx + dx, cy + dy, col)
        cv.px(cx, cy, c_hi)
        cv.px(cx + 1, cy + 1, c_core)
    else:
        cv.px(cx, cy - 1, c_hi)
        cv.px(cx - 1, cy, c_hi)
        cv.px(cx, cy, c_core)
        cv.px(cx + 1, cy, c_mid)
        cv.px(cx, cy + 1, c_shadow)
        cv.px(cx + 1, cy + 1, c_shadow)


# =============================================================================
# 1. kr2-wedding-arch-stage.png (64x48, 4x3 tiles, wall)
# =============================================================================
def build_wedding_arch_stage(P: PaletteBank) -> Canvas:
    cv = Canvas(64, 48)

    # --- Stepped Ivory Marble Dais (x=3..60, y=35..46) ---
    # Ground contact shadow
    cv.hline(4, 60, 46, P.c("kuro", 0))
    cv.px(3, 45, P.c("kuro", 0))
    cv.px(61, 45, P.c("kuro", 0))

    # Lower broad marble step (x=3..60, y=40..45)
    # Tread top (y=40..42)
    for y in range(40, 43):
        for x in range(4, 60):
            base = P.c("white", 6) if x < 28 else (P.c("white", 5) if x < 48 else P.c("white", 4))
            if (x + y * 3) % 13 == 0:
                base = P.c("cream", 5)
            cv.px(x, y, base)
    # Lower step side contours
    cv.vline(3, 41, 44, P.c("white", 0))
    cv.vline(60, 41, 44, P.c("white", 0))
    cv.px(4, 40, P.c("white", 1))
    cv.px(59, 40, P.c("white", 1))

    # Lower step front riser (y=43..45) with champagne-gold trim strip
    cv.hline(4, 59, 43, P.c("yellow", 4))
    for x in range(44, 60):
        cv.px(x, 43, P.c("yellow", 3))
    for x in range(4, 60):
        c1 = P.c("white", 3) if x < 32 else (P.c("white", 2) if x < 50 else P.c("white", 1))
        c2 = P.c("white", 1) if x < 45 else P.c("white", 0)
        cv.px(x, 44, c1)
        cv.px(x, 45, c2)

    # Upper dais stage (x=7..56, y=35..40)
    cv.hline(8, 55, 34, P.c("white", 1))
    for y in range(35, 39):
        for x in range(8, 56):
            col = P.c("white", 6) if (x + y < 68) else P.c("white", 5)
            if (x * 5 + y * 7) % 17 == 0:
                col = P.c("cream", 5)
            if x >= 48:
                col = P.c("white", 4)
            cv.px(x, y, col)
    cv.vline(7, 35, 39, P.c("white", 0))
    cv.vline(56, 35, 39, P.c("white", 0))

    # Upper step riser (y=39..40) + shadow on lower step (y=41)
    for x in range(8, 56):
        cv.px(x, 39, P.c("yellow", 4) if x < 40 else P.c("yellow", 3))
        cv.px(x, 40, P.c("white", 2) if x < 42 else P.c("white", 1))
        cv.px(x, 41, P.c("cream", 4) if 23 <= x <= 40 else P.c("white", 3))

    # Center champagne-ivory aisle carpet runner across both steps (x=23..40, y=35..45)
    for y in range(35, 46):
        if y in (39, 43):
            cv.px(23, y, P.c("yellow", 5))
            cv.px(40, y, P.c("yellow", 3))
            continue
        is_riser = y in (40, 44, 45)
        fill_c = P.c("cream", 3 if is_riser else 6)
        shade_c = P.c("cream", 2 if is_riser else 5)
        for x in range(24, 40):
            cv.px(x, y, fill_c if x < 34 else shade_c)
        cv.px(23, y, P.c("yellow", 4 if not is_riser else 2))
        cv.px(40, y, P.c("yellow", 3 if not is_riser else 1))

    # Scattered blush petals along aisle runner edges
    for px, py, idx in [(22, 37, 4), (25, 42, 5), (38, 41, 4), (41, 37, 5), (26, 36, 4), (37, 36, 5)]:
        cv.px(px, py, P.c("pink", idx))

    # --- Sheer Ivory Chiffon Curtain Swags & Fairy-Light Backdrop inside Arch ---
    acx, acy = 31.5, 24.0
    # Hanging crystal / warm fairy-light strands inside arch opening (x=19..44, y=10..33)
    for sx in (21, 25, 29, 34, 38, 42):
        top_y = int(acy - math.sqrt(max(0.0, 14.5 * 14.5 - (sx - acx) ** 2))) + 1
        bot_y = 33 if sx in (21, 42) else (23 if sx in (29, 34) else 31)
        for y in range(top_y, bot_y, 2):
            if (sx + y) % 4 == 0:
                cv.px(sx, y, P.c("yellow", 5))
            else:
                cv.px(sx, y, P.c("coolwhite", 4))

    # Left & Right Draped Chiffon Curtain Legs + Pedestals (x=12..19 & x=44..51, y=14..35)
    for side, x_base in ((-1, 13), (1, 46)):
        for y in range(14, 35):
            # Waist pinch at y=25 where gold tieback gathers the curtain
            waist = abs(y - 25) // 4
            w_curt = 3 + min(2, waist)
            x_start = x_base if side == -1 else (x_base + 4 - w_curt)
            for dx in range(w_curt):
                xx = x_start + dx
                pleat = (dx + (0 if side == -1 else 1)) % 2
                col = P.c("white", 6 if pleat == 0 else 4)
                if side == 1 and dx == w_curt - 1:
                    col = P.c("white", 2)
                if dx == 0 and side == -1:
                    col = P.c("white", 2)
                cv.px(xx, y, col)
        # Golden tieback sash at y=25
        tx0 = x_base if side == -1 else x_base + 1
        cv.hline(tx0, tx0 + 3, 25, P.c("yellow", 4))
        cv.px(tx0 + 1, 26, P.c("yellow", 3))

        # Sculpted Marble Arch Pedestal Base (y=32..36)
        px0 = 11 if side == -1 else 47
        cv.box(px0, 32, px0 + 5, 36, P.c("white", 1), P.c("white", 5))
        cv.hline(px0 + 1, px0 + 4, 32, P.c("yellow", 4))
        cv.hline(px0 + 1, px0 + 4, 36, P.c("white", 2))

    # --- Semicircular Gold Frame + Lush Floral Garland Arch (x=10..53, y=2..33) ---
    # First pass: gold inner structural ring & deep emerald ivy foliage bed
    for y in range(2, 34):
        for x in range(10, 54):
            dx = x - acx
            dy = (y - acy) * 1.04
            dist = math.hypot(dx, dy)
            # Lower arch legs extend straight down from y=24..32
            if y >= 24:
                leg_dist = min(abs(x - 14.0), abs(x - 49.0))
                in_band = leg_dist <= 3.6 and y <= 32
                in_gold = 2.5 <= leg_dist <= 3.3 and y <= 33
            else:
                # Organic scalloping using deterministic angle wave
                ang = math.atan2(dy, dx)
                scallop = 0.85 * math.sin(ang * 11.0) + 0.45 * math.cos(ang * 17.0)
                in_band = (14.2 + scallop * 0.4) <= dist <= (21.2 + scallop)
                in_gold = 13.3 <= dist <= 14.3

            if in_gold and cv.get(x, y) == CLEAR:
                cv.px(x, y, P.c("yellow", 4 if x < 34 else 3))
            if in_band:
                # Rich foliage shading (top-left bright, inner/bottom-right deep)
                shade = (1 if x < 30 else 0) + (1 if y < 14 else 0)
                hval = (x * 7 + y * 13) % 7
                if dist > 20.0 or (y >= 24 and leg_dist > 2.9):
                    cv.px(x, y, P.c("foliage", 0 if x > 38 else 1))
                elif hval == 0:
                    cv.px(x, y, P.c("foliage", 4 + (1 if shade >= 2 else 0)))
                elif hval in (1, 2):
                    cv.px(x, y, P.c("foliage", 3 + (1 if shade >= 1 else 0)))
                elif hval in (3, 4):
                    cv.px(x, y, P.c("foliage", 2))
                else:
                    cv.px(x, y, P.c("midori", 2 + shade))

    # Trailing emerald ivy tendrils hanging from upper inner arch & outer shoulders
    ivy_drops = [
        (11, 18, 4), (10, 23, 3), (20, 12, 3), (26, 9, 3),
        (31, 8, 2), (37, 9, 3), (43, 12, 3), (53, 19, 4), (52, 25, 3),
    ]
    for ix, iy, length in ivy_drops:
        for dy in range(length):
            cv.px(ix, iy + dy, P.c("foliage", 4 if dy == 0 else (3 if dy < length - 1 else 2)))

    # Cascading White & Blush Roses along the Floral Arch
    roses = [
        # Crown & upper left cascade (lush focal cluster)
        (30, 4, "white", True), (34, 5, "blush", False), (26, 5, "white", True),
        (22, 6, "blush", True), (18, 9, "white", True), (15, 12, "blush", False),
        (13, 16, "white", True), (13, 20, "blush", False), (14, 24, "white", False),
        (13, 28, "blush", False), (20, 8, "white", False), (24, 8, "blush", False),
        (28, 7, "white", False), (16, 15, "pink", False),
        # Right shoulder & pillar cascade
        (37, 6, "white", True), (41, 7, "blush", True), (45, 10, "white", True),
        (48, 13, "pink", False), (50, 17, "white", True), (49, 21, "blush", False),
        (50, 25, "white", False), (49, 29, "blush", False), (39, 9, "white", False),
        (44, 14, "blush", False),
    ]
    for rx, ry, rkind, rbig in roses:
        draw_rose(cv, P, rx, ry, rkind, rbig)

    # Warm glowing fairy lights nestled in the floral arch
    fairy_pts = [
        (12, 14), (15, 10), (19, 6), (24, 4), (29, 3), (33, 3),
        (39, 5), (43, 8), (47, 12), (51, 15), (15, 22), (48, 23),
        (17, 18), (46, 18), (27, 6), (36, 8),
    ]
    for fx, fy in fairy_pts:
        cv.px(fx, fy, P.c("yellow", 5))

    # --- Center Crystal & Marble Officiant Podium (x=27..36, y=20..38) ---
    # Twin slender gooseneck microphones rising at y=17..20
    cv.px(29, 19, P.c("steel", 2))
    cv.px(29, 18, P.c("steel", 3))
    cv.px(30, 17, P.c("kuro", 2))
    cv.px(34, 19, P.c("steel", 2))
    cv.px(34, 18, P.c("steel", 3))
    cv.px(33, 17, P.c("kuro", 2))

    # 3/4 Slanted Lectern Top (x=26..37, y=20..24)
    cv.box(26, 20, 37, 24, P.c("coolwhite", 1), P.c("white", 6))
    cv.hline(27, 36, 20, P.c("coolwhite", 4))
    # Open wedding vow book on lectern
    cv.rect(28, 21, 31, 23, P.c("cream", 6))
    cv.rect(32, 21, 35, 23, P.c("white", 6))
    cv.vline(31, 21, 23, P.c("cream", 3))
    cv.px(29, 22, P.c("navy", 3))
    cv.px(33, 22, P.c("navy", 3))
    cv.px(31, 23, P.c("yellow", 4))  # gold bookmark ribbon
    cv.px(31, 24, P.c("yellow", 4))

    # Mini floral arrangement across front of podium lip (x=27..36, y=24..27)
    for x in range(27, 37):
        cv.px(x, 25, P.c("foliage", 2 if x % 2 == 0 else 4))
        cv.px(x, 26, P.c("foliage", 1 if x > 32 else 3))
    draw_rose(cv, P, 29, 25, "white", False)
    draw_rose(cv, P, 32, 25, "blush", False)
    draw_rose(cv, P, 34, 25, "white", False)

    # Faceted Crystal & Marble Podium Column (x=28..35, y=27..36)
    for y in range(27, 36):
        cv.px(28, y, P.c("coolwhite", 1))
        cv.px(29, y, P.c("glass", 6))
        cv.px(30, y, P.c("coolwhite", 5))
        cv.px(31, y, P.c("white", 6))
        cv.px(32, y, P.c("coolwhite", 4))
        cv.px(33, y, P.c("glass", 5))
        cv.px(34, y, P.c("coolwhite", 3))
        cv.px(35, y, P.c("coolwhite", 0))
    # Golden ceremonial crest in middle of crystal column
    cv.rect(31, 30, 32, 32, P.c("yellow", 4))
    cv.px(31, 30, P.c("yellow", 5))
    cv.px(32, 32, P.c("yellow", 2))

    # Stepped Podium Plinth on Dais (x=27..36, y=36..38)
    cv.box(27, 36, 36, 38, P.c("white", 1), P.c("white", 5))
    cv.hline(28, 35, 36, P.c("yellow", 4))
    cv.hline(28, 35, 38, P.c("cream", 3))

    # --- Flanking Tall Golden Candelabras (left cx=8, right cx=55, y=18..37) ---
    for cx in (8, 55):
        # Gold base on dais (y=35..37)
        cv.hline(cx - 2, cx + 2, 37, P.c("yellow", 1))
        cv.hline(cx - 2, cx + 2, 36, P.c("yellow", 3))
        cv.px(cx - 1, 35, P.c("yellow", 5))
        cv.px(cx, 35, P.c("yellow", 4))
        cv.px(cx + 1, 35, P.c("yellow", 2))
        # Tall gold stem (y=23..34)
        for y in range(23, 35):
            cv.px(cx, y, P.c("yellow", 5 if y % 3 == 0 else 4))
            if y in (27, 31):
                cv.px(cx - 1, y, P.c("yellow", 3))
                cv.px(cx + 1, y, P.c("yellow", 2))
        # Small floral collar under candle arms (y=25..26)
        cv.px(cx - 1, 25, P.c("foliage", 3))
        cv.px(cx + 1, 25, P.c("foliage", 2))
        cv.px(cx, 25, P.c("pink", 4))
        # 3-branch curved candelabra arms (cx-2, cx, cx+2)
        cv.hline(cx - 2, cx + 2, 24, P.c("yellow", 3))
        for arm_x, top_y in ((cx - 2, 20), (cx, 19), (cx + 2, 20)):
            cv.px(arm_x, 23, P.c("yellow", 4))
            # White taper candle
            cv.vline(arm_x, top_y, 22, P.c("white", 6 if arm_x <= cx else 5))
            # Glowing flame
            cv.px(arm_x, top_y - 1, P.c("yellow", 5))
            cv.px(arm_x, top_y - 2, P.c("orange", 4))

    return cv


# =============================================================================
# 2. kr2-banquet-round-8.png (48x48, 3x3 tiles, floor)
# =============================================================================
def build_banquet_round_8(P: PaletteBank) -> Canvas:
    cv = Canvas(48, 48)

    # --- 1) Rear Pair of Gold-Frame Banquet Chairs (top-left x=10..17, top-right x=30..37, y=3..13) ---
    for x0 in (10, 30):
        # Arched golden chair crown peeking above northern rim
        cv.hline(x0 + 2, x0 + 5, 3, P.c("yellow", 2))
        cv.hline(x0 + 2, x0 + 5, 4, P.c("yellow", 5))
        cv.px(x0 + 1, 4, P.c("yellow", 2))
        cv.px(x0 + 6, 4, P.c("yellow", 1))
        for y in range(5, 13):
            cv.px(x0, y, P.c("yellow", 2))
            cv.px(x0 + 1, y, P.c("yellow", 4))
            cv.px(x0 + 6, y, P.c("yellow", 3))
            cv.px(x0 + 7, y, P.c("yellow", 1))
            for x in range(x0 + 2, x0 + 6):
                cv.px(x, y, P.c("cream", 5 if x < x0 + 4 else 4))
        cv.hline(x0 + 2, x0 + 5, 5, P.c("cream", 6))

    # --- 2) Side Pair of 3/4 Banquet Chairs (left x=2..9, right x=38..45, y=16..34) ---
    for side, x0 in ((-1, 2), (1, 38)):
        # Contact shadow under side chair legs
        cv.hline(x0, x0 + 7, 34, P.c("kuro", 0))
        bx = x0 if side == -1 else x0 + 5
        # Chair backrest (outer edge)
        cv.hline(bx, bx + 2, 16, P.c("yellow", 4))
        for y in range(17, 27):
            cv.px(bx, y, P.c("yellow", 2 if side == 1 else 4))
            cv.px(bx + 1, y, P.c("cream", 5 if side == -1 else 4))
            cv.px(bx + 2, y, P.c("yellow", 3 if side == -1 else 1))
        # Plush seat cushion (y=24..27) extending toward table
        sx0 = x0 + 1 if side == -1 else x0
        sx1 = x0 + 7 if side == -1 else x0 + 6
        cv.box(sx0, 24, sx1, 27, P.c("yellow", 2), P.c("cream", 5))
        cv.hline(sx0 + 1, sx1 - 1, 25, P.c("cream", 6 if side == -1 else 4))
        # Gold chair legs (y=28..33)
        l1 = x0 + 1 if side == -1 else x0 + 1
        l2 = x0 + 6 if side == -1 else x0 + 6
        for y in range(28, 34):
            cv.px(l1, y, P.c("yellow", 3))
            cv.px(l2, y, P.c("yellow", 2))
        cv.hline(l1, l2, 30, P.c("yellow", 1))

    # --- 3) Circular 3/4 Banquet Table Skirt & Tabletop (cx=23.5) ---
    # Ground contact shadow under full-length pleated skirt
    cv.ellipse_fill(23.5, 40.5, 15.5, 3.2, P.c("kuro", 0))

    # Full-length pleated ivory-and-champagne linen skirt (x=9..38, y=22..41)
    for x in range(9, 39):
        dx = (x - 23.5) / 15.0
        skirt_bot = int(round(39.2 + 2.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        # Scalloped pleat wave at hem
        pleat_phase = (x - 9) % 3
        hem_y = skirt_bot + (1 if pleat_phase == 1 else 0)
        for y in range(21, hem_y + 1):
            if x in (9, 38) or y == hem_y:
                cv.px(x, y, P.c("white", 0) if x > 28 else P.c("cream", 1))
                continue
            # Left sunlit ivory pleats, center warm ivory, right shaded champagne-gray pleats
            if x < 18:
                col = P.c("white", 6 if pleat_phase == 0 else (5 if pleat_phase == 1 else 3))
            elif x < 29:
                col = P.c("white", 5 if pleat_phase == 0 else 4) if pleat_phase != 2 else P.c("cream", 3)
            else:
                col = P.c("white", 3 if pleat_phase == 0 else 2) if pleat_phase != 2 else P.c("white", 1)
            cv.px(x, y, col)

    # Champagne draped upper valance / satin overlay border below tabletop rim
    for x in range(8, 40):
        dx = (x - 23.5) / 16.0
        if abs(dx) > 1.0:
            continue
        rim_y = int(round(18.5 + 8.5 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        swag = 1 if ((x - 8) % 5 in (2, 3)) else 0
        for dy in range(0, 3 + swag):
            yy = rim_y + dy
            if dy == 2 + swag:
                cv.px(x, yy, P.c("yellow", 4 if x < 26 else 3))
            else:
                cv.px(x, yy, P.c("cream", 5 if x < 25 else 4))

    # 3/4 Elliptical Ivory Tabletop (cx=23.5, cy=18.5, rx=15.8, ry=8.5)
    for y in range(9, 28):
        for x in range(7, 41):
            dx = (x - 23.5) / 15.8
            dy = (y - 18.5) / 8.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.86:
                    cv.px(x, y, P.c("cream", 2) if y > 18 else P.c("white", 2))
                else:
                    light = -dx * 0.6 - dy * 0.4
                    if light > 0.15:
                        cv.px(x, y, P.c("white", 6))
                    elif light > -0.25:
                        cv.px(x, y, P.c("white", 5))
                    else:
                        cv.px(x, y, P.c("cream", 5) if (x + y) % 2 == 0 else P.c("white", 4))

    # --- 4) 6 Porcelain Place Settings, Folded Napkins & Crystal Wine Goblets ---
    settings = [
        (16, 13, 19, 12),  # top-left
        (31, 13, 28, 12),  # top-right
        (12, 18, 15, 16),  # mid-left
        (35, 18, 32, 16),  # mid-right
        (17, 23, 20, 22),  # front-left
        (30, 23, 27, 22),  # front-right
    ]
    for px, py, gx, gy in settings:
        # Oval 4x3 porcelain charger plate
        cv.hline(px - 1, px + 2, py - 1, P.c("coolwhite", 3))
        cv.hline(px - 1, px + 2, py + 1, P.c("coolwhite", 2))
        cv.px(px - 2, py, P.c("coolwhite", 3))
        cv.px(px + 3, py, P.c("coolwhite", 2))
        cv.hline(px - 1, px + 2, py, P.c("white", 6))
        # Blush folded napkin accent on plate
        cv.px(px, py, P.c("pink", 4))
        cv.px(px + 1, py, P.c("cream", 5))
        # Silverware pixel beside plate
        cv.px(px - 2, py + 1, P.c("steel", 4))
        # Crystal wine goblet (2px tall bowl + ruby/gold wine glint)
        cv.px(gx, gy, P.c("coolwhite", 4))
        cv.px(gx, gy - 1, P.c("glass", 5))
        cv.px(gx, gy - 2, P.c("red", 3) if gx % 2 == 0 else P.c("yellow", 4))

    # --- 5) Tall Floral-and-Candle Centerpiece (x=19..28, y=6..20) ---
    # Pedestal gold compote base + soft table shadow
    cv.hline(21, 26, 20, P.c("cream", 3))
    cv.hline(21, 26, 19, P.c("yellow", 3))
    cv.hline(22, 25, 18, P.c("yellow", 4))
    # Lush floral dome (x=19..28, y=12..18)
    cv.ellipse_fill(23.5, 15.2, 4.6, 3.0, P.c("foliage", 2))
    for fx, fy, fk in [
        (20, 15, 4), (27, 15, 3), (21, 13, 4), (26, 13, 3),
        (22, 17, 3), (25, 17, 2), (19, 16, 4), (28, 16, 2),
    ]:
        cv.px(fx, fy, P.c("foliage", fk))
    draw_rose(cv, P, 21, 15, "blush", False)
    draw_rose(cv, P, 25, 15, "white", False)
    draw_rose(cv, P, 23, 13, "pink", False)
    draw_rose(cv, P, 23, 16, "white", False)
    # Central ivory taper candle + warm flame rising above bouquet (x=23..24, y=6..12)
    cv.vline(23, 8, 12, P.c("white", 6))
    cv.vline(24, 8, 12, P.c("white", 4))
    cv.px(23, 7, P.c("yellow", 5))
    cv.px(24, 7, P.c("orange", 4))
    cv.px(23, 6, P.c("orange", 5))

    # --- 6) Front Pair of Gold-Frame Banquet Chairs Overlapping Table Skirt (x=7..16 & x=31..40, y=28..45) ---
    for x0 in (7, 31):
        # Floor contact shadow
        cv.hline(x0, x0 + 9, 45, P.c("kuro", 0))
        # Plush seat cushion peeking forward/left/right behind backrest (y=33..36)
        cv.box(x0, 33, x0 + 9, 36, P.c("yellow", 1), P.c("cream", 4))
        cv.hline(x0 + 1, x0 + 8, 34, P.c("cream", 5))
        # Ornate arched gold chair back (x=x0+1..x0+8, y=27..38)
        cv.hline(x0 + 3, x0 + 6, 27, P.c("yellow", 2))
        cv.hline(x0 + 2, x0 + 7, 28, P.c("yellow", 5))
        cv.px(x0 + 1, 28, P.c("yellow", 2))
        cv.px(x0 + 8, 28, P.c("yellow", 1))
        for y in range(29, 38):
            cv.px(x0 + 1, y, P.c("yellow", 2))
            cv.px(x0 + 2, y, P.c("yellow", 4))
            cv.px(x0 + 7, y, P.c("yellow", 3))
            cv.px(x0 + 8, y, P.c("yellow", 1))
            for x in range(x0 + 3, x0 + 7):
                # Upholstered medallion back pad
                if 30 <= y <= 36:
                    cv.px(x, y, P.c("cream", 5 if x < x0 + 5 else 4))
                else:
                    cv.px(x, y, P.c("yellow", 4 if y == 29 else 2))
        cv.hline(x0 + 1, x0 + 8, 38, P.c("yellow", 2))
        # Four gold chair legs (y=39..44)
        for y in range(39, 45):
            cv.px(x0 + 1, y, P.c("yellow", 4))
            cv.px(x0 + 8, y, P.c("yellow", 2))
            if y <= 42:
                cv.px(x0 + 3, y, P.c("yellow", 1))
                cv.px(x0 + 6, y, P.c("yellow", 1))
        cv.hline(x0 + 2, x0 + 7, 41, P.c("yellow", 2))

    return cv


# =============================================================================
# 3. kr2-gift-reception-desk.png (48x32, 3x2 tiles, floor)
# =============================================================================
def build_gift_reception_desk(P: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)

    # --- Floor Contact Shadow (x=3..45, y=30) ---
    cv.hline(4, 45, 30, P.c("kuro", 0))
    cv.px(3, 29, P.c("kuro", 0))
    cv.px(45, 29, P.c("kuro", 0))

    # --- Navy Pleated Reception Table Skirt (x=3..44, y=18..29) ---
    for y in range(18, 30):
        for x in range(3, 45):
            if x in (3, 44) or y == 29:
                cv.px(x, y, P.c("navy", 0))
                continue
            pleat = (x - 4) % 3
            if x < 18:
                idx = 4 if pleat == 0 else (3 if pleat == 1 else 1)
            elif x < 34:
                idx = 3 if pleat == 0 else (2 if pleat == 1 else 1)
            else:
                idx = 2 if pleat == 0 else (1 if pleat == 1 else 0)
            if y == 28 and idx > 0:
                idx -= 1
            cv.px(x, y, P.c("navy", idx))

    # --- Crisp White Top Runner & Front Valance Overhang (x=3..44, y=8..20) ---
    # 3/4 Top Table Surface (x=3..44, y=8..17)
    cv.hline(4, 43, 8, P.c("white", 1))
    for y in range(9, 18):
        cv.px(3, y, P.c("white", 1))
        cv.px(44, y, P.c("white", 0))
        for x in range(4, 44):
            col = P.c("white", 6) if (x < 26 and y < 15) else (P.c("white", 5) if x < 38 else P.c("white", 4))
            cv.px(x, y, col)

    # Draped white front runner overhang (y=18..20) with gold trim cord
    for x in range(4, 44):
        pleat = (x - 4) % 4
        cv.px(x, 18, P.c("white", 5 if x < 32 else 4))
        cv.px(x, 19, P.c("white", 4 if pleat != 3 else 3))
        cv.px(x, 20, P.c("yellow", 4 if x < 30 else 3))
    cv.vline(3, 18, 20, P.c("white", 0))
    cv.vline(44, 18, 20, P.c("white", 0))

    # Center ceremonial Korean reception placard (`축의` sign) on front skirt (x=20..27, y=21..27)
    cv.box(20, 21, 27, 27, P.c("yellow", 3), P.c("white", 6))
    cv.hline(22, 25, 23, P.c("navy", 1))
    cv.hline(22, 25, 25, P.c("navy", 2))
    cv.px(23, 22, P.c("red", 3))  # red ceremonial rosette dot

    # --- Prop 1: Traditional Wooden Envelope Collection Box `축의함` (x=6..15, y=4..15) ---
    # Table contact shadow
    cv.hline(7, 16, 15, P.c("white", 2))
    # 3/4 Top Lid (x=6..15, y=4..9)
    cv.box(6, 4, 15, 9, P.c("cedar", 0), P.c("cedar", 5))
    cv.hline(7, 14, 5, P.c("cedar", 6))
    # Envelope slot on top lid + half-inserted white gift envelope!
    cv.hline(8, 13, 6, P.c("darkwood", 0))
    cv.rect(9, 3, 12, 5, P.c("white", 6))
    cv.hline(9, 12, 3, P.c("white", 2))
    cv.px(10, 4, P.c("ink", 2))
    # Front wooden chest face (x=6..15, y=9..14) with brass corner fittings & lock
    cv.box(6, 9, 15, 14, P.c("cedar", 0), P.c("cedar", 3))
    for x in range(7, 15):
        cv.px(x, 10, P.c("cedar", 4 if x < 12 else 2))
        cv.px(x, 13, P.c("cedar", 2 if x < 12 else 1))
    # Brass corner clasps & central padlock plate
    for bx, by in [(7, 10), (14, 10), (7, 13), (14, 13)]:
        cv.px(bx, by, P.c("yellow", 4))
    cv.rect(10, 10, 11, 12, P.c("yellow", 4))
    cv.px(10, 10, P.c("yellow", 5))
    cv.px(11, 12, P.c("yellow", 2))

    # --- Prop 2: Stacks of Crisp White Gift Envelopes `축의금 봉투` (x=17..23, y=10..15) ---
    # Back stack
    cv.box(17, 9, 21, 13, P.c("white", 1), P.c("white", 6))
    cv.hline(18, 20, 12, P.c("white", 3))
    cv.px(19, 10, P.c("ink", 2))
    # Front slightly angled stack
    cv.box(19, 11, 23, 15, P.c("white", 1), P.c("white", 6))
    cv.hline(20, 22, 14, P.c("white", 3))
    cv.px(21, 12, P.c("ink", 2))

    # --- Prop 3: Open Guestbook `방명록` & Calligrapher Pen Stand (x=25..35, y=7..16) ---
    # Dark navy/leather cover border (x=25..34, y=9..15)
    cv.box(25, 9, 34, 15, P.c("navy", 0), P.c("cream", 6))
    # Left & right open ivory pages + center spine
    cv.rect(26, 10, 29, 14, P.c("white", 6))
    cv.rect(30, 10, 33, 14, P.c("cream", 6))
    cv.vline(29, 10, 14, P.c("white", 2))
    # Tiny guest signature ink lines on pages
    for ly in (11, 13):
        cv.hline(27, 28, ly, P.c("stone", 2))
        cv.hline(31, 32, ly, P.c("stone", 3))
    # Red ribbon page marker
    cv.px(30, 15, P.c("red", 4))
    cv.px(30, 16, P.c("red", 3))
    # Upright calligrapher signing pen in gold holder (x=35, y=7..13)
    cv.rect(34, 12, 35, 13, P.c("yellow", 4))
    cv.px(35, 11, P.c("kuro", 1))
    cv.px(35, 10, P.c("kuro", 2))
    cv.px(36, 9, P.c("yellow", 4))
    cv.px(36, 8, P.c("kuro", 1))

    # --- Prop 4: Purple & White Orchid Pot `축하 호접란 화분` (x=37..43, y=1..15) ---
    # Celadon/blue-and-white porcelain pot (x=38..42, y=10..15)
    cv.hline(38, 42, 15, P.c("tile", 1))
    cv.box(38, 10, 42, 14, P.c("tile", 1), P.c("white", 5))
    cv.hline(39, 41, 10, P.c("soil", 1))
    cv.px(39, 12, P.c("tile", 4))
    cv.px(41, 12, P.c("tile", 3))
    cv.px(40, 13, P.c("tile", 4))
    # Broad deep-green orchid basal leaves (y=8..11)
    for lx, ly, li in [(37, 9, 3), (38, 9, 4), (42, 9, 2), (43, 10, 1), (37, 10, 2)]:
        cv.px(lx, ly, P.c("foliage", li))
    # Pink celebratory bow on stem
    cv.px(39, 8, P.c("pink", 4))
    cv.px(41, 8, P.c("pink", 3))
    cv.px(40, 8, P.c("red", 4))
    # Graceful arching flower stem (y=2..8)
    for sx, sy in [(40, 7), (40, 6), (40, 5), (39, 4), (38, 3), (37, 2)]:
        cv.px(sx, sy, P.c("foliage", 2))
    # Cascading purple-pink & white orchid blossoms along the arch!
    orchids = [(36, 2, True), (39, 3, False), (41, 5, True), (38, 6, False)]
    for ox, oy, white_petals in orchids:
        p_main = P.c("white", 6) if white_petals else P.c("pink", 5)
        p_mid = P.c("pink", 4) if white_petals else P.c("pink", 3)
        cv.px(ox, oy - 1, p_main)
        cv.px(ox - 1, oy, p_main)
        cv.px(ox + 1, oy, p_mid)
        cv.px(ox, oy, P.c("aka", 2))  # deep magenta-crimson orchid lip
        cv.px(ox, oy + 1, P.c("pink", 4))

    return cv


# =============================================================================
# 4. kr2-barracks-bunk-locker.png (48x48, 3x3 tiles, wall)
# =============================================================================
def build_barracks_bunk_locker(P: PaletteBank) -> Canvas:
    cv = Canvas(48, 48)

    # =========================================================================
    # LEFT TILE (x=2..17, y=3..44): ROKA Steel Gwanmuldae Personal Locker
    # =========================================================================
    cv.hline(3, 18, 45, P.c("kuro", 0))

    # 3/4 Locker Top Plane (x=2..17, y=4..8)
    cv.box(2, 4, 17, 8, P.c("midori", 0), P.c("midori", 3))
    cv.hline(3, 16, 5, P.c("steel", 5))
    for x in range(3, 17):
        cv.px(x, 6, P.c("midori", 4 if x < 12 else 3))
        cv.px(x, 7, P.c("steel", 4 if x < 12 else 3))

    # ROKA Digital-Camo Patrol Cap (`전투모`) resting neatly on top of locker (x=5..11, y=2..6)
    cv.hline(6, 10, 2, P.c("foliage", 1))
    cv.hline(5, 10, 3, P.c("foliage", 3))
    cv.px(7, 3, P.c("moss", 4))
    cv.px(9, 3, P.c("soil", 2))
    cv.hline(5, 10, 4, P.c("moss", 2))
    cv.px(6, 4, P.c("foliage", 4))
    # Cap visor pointing front-right
    cv.hline(6, 11, 5, P.c("kuro", 1))
    cv.px(8, 3, P.c("kuro", 2))  # tiny black ROKA insignia

    # Main Locker Body Frame (x=2..17, y=8..44)
    cv.box(2, 8, 17, 44, P.c("midori", 0), P.c("midori", 2))
    # Left & right vertical steel stiles
    cv.vline(3, 9, 43, P.c("steel", 4))
    cv.vline(16, 9, 43, P.c("midori", 1))

    # --- Upper Open Shelf (x=4..15, y=9..18): Knife-Creased ROKA Uniforms & Towels ---
    cv.rect(4, 9, 15, 17, P.c("kuro", 0))
    cv.hline(4, 15, 9, P.c("midori", 1))

    # Left stack (x=5..9, y=10..17): Knife-creased ROKA digital-camo uniforms (`각 잡힌 전투복`)
    for row_idx, ry in enumerate((11, 13, 15, 17)):
        # Top sliver of top folded uniform
        if row_idx == 0:
            cv.hline(5, 9, 10, P.c("moss", 4))
        for x in range(5, 10):
            camo = ((x * 3 + row_idx * 5) % 4)
            col = (
                P.c("foliage", 3) if camo == 0 else
                P.c("moss", 3) if camo == 1 else
                P.c("soil", 2) if camo == 2 else
                P.c("foliage", 1)
            )
            cv.px(x, ry, col)
        # Razor-sharp shadow crease between folded layers
        if ry < 17:
            cv.hline(5, 9, ry + 1, P.c("foliage", 0))

    # Right stack (x=11..14, y=11..17): Folded white towels + orange ROKA gym shirt (`활동복`)
    cv.hline(11, 14, 11, P.c("white", 6))
    cv.hline(11, 14, 12, P.c("coolwhite", 3))
    cv.hline(11, 14, 13, P.c("white", 5))
    cv.hline(11, 14, 14, P.c("orange", 4))  # iconic ROKA orange gym suit!
    cv.hline(11, 14, 15, P.c("orange", 3))
    cv.hline(11, 14, 16, P.c("navy", 2))
    cv.hline(11, 14, 17, P.c("navy", 1))

    # Shelf divider bar (y=18) with white soldier nameplate (`이름표`)
    cv.hline(3, 16, 18, P.c("steel", 4))
    cv.hline(8, 11, 18, P.c("white", 6))
    cv.px(8, 18, P.c("yellow", 4))

    # --- Middle Open Shelf (x=4..15, y=19..26): Toiletry Caddy & Folded Blanket ---
    cv.rect(4, 19, 15, 26, P.c("kuro", 0))
    # Sky-blue ROKA plastic wash caddy (`세면바구니`) on left (x=5..8, y=21..26)
    cv.box(5, 22, 8, 26, P.c("blue", 2), P.c("blue", 4))
    cv.px(6, 20, P.c("white", 6))  # lotion bottle cap
    cv.px(6, 21, P.c("white", 5))
    cv.px(7, 21, P.c("green", 4))  # toothbrush/paste
    # Folded olive-green blanket (`모포`) on right (x=10..14, y=20..26)
    cv.rect(10, 20, 14, 21, P.c("midori", 5))
    cv.rect(10, 22, 14, 23, P.c("midori", 3))
    cv.hline(10, 14, 24, P.c("midori", 1))
    cv.rect(10, 25, 14, 26, P.c("midori", 4))

    # Middle steel shelf bar (y=27)
    cv.hline(3, 16, 27, P.c("steel", 4))

    # --- Lower Locked Personal Drawer/Door (x=4..15, y=28..35) ---
    cv.rect(4, 28, 15, 35, P.c("midori", 2))
    cv.hline(4, 15, 28, P.c("midori", 3))
    cv.vline(9, 28, 35, P.c("midori", 0))  # double-door center seam
    # Chrome handles & air louver slots
    cv.vline(8, 31, 32, P.c("steel", 5))
    cv.vline(10, 31, 32, P.c("steel", 5))
    cv.hline(5, 7, 29, P.c("midori", 0))
    cv.hline(11, 13, 29, P.c("midori", 0))
    cv.hline(3, 16, 36, P.c("steel", 3))

    # --- Bottom Boot Cubby (x=4..15, y=37..43): Polished Black Combat Boots (`전투화`) ---
    cv.rect(4, 37, 15, 43, P.c("kuro", 0))
    for bx in (6, 11):
        # Boot shaft
        cv.rect(bx, 38, bx + 1, 41, P.c("kuro", 2))
        cv.px(bx, 39, P.c("kuro", 4))  # lace/leather highlight
        # Polished toe cap pointing forward
        cv.rect(bx, 41, bx + 2, 43, P.c("kuro", 1))
        cv.px(bx + 1, 41, P.c("steel", 5))  # mirror-shined toe glint!
        cv.hline(bx, bx + 2, 43, P.c("kuro", 3))
    cv.hline(2, 17, 44, P.c("midori", 0))

    # =========================================================================
    # RIGHT 2 TILES (x=19..45, y=13..45): Crisp Military Single Bed
    # =========================================================================
    # Under-bed ground shadow (x=20..45, y=42..45)
    cv.rect(20, 42, 44, 45, P.c("kuro", 0))
    cv.px(45, 45, P.c("kuro", 0))
    # Subtle ROKA green duffel/storage box tucked under bed in deep shadow
    cv.rect(25, 42, 34, 44, P.c("midori", 1))
    cv.hline(26, 33, 42, P.c("midori", 2))

    # --- Heavy Steel & Cedar-Trim Military Headboard (x=19..45, y=13..21) ---
    # Rounded tubular steel top rail (x=20..44, y=13..14)
    cv.hline(21, 43, 13, P.c("steel", 1))
    cv.hline(20, 44, 14, P.c("steel", 5))
    cv.vline(19, 14, 22, P.c("steel", 0))
    cv.vline(45, 14, 22, P.c("steel", 0))
    cv.vline(20, 15, 21, P.c("steel", 4))
    cv.vline(44, 15, 21, P.c("steel", 2))

    # Headboard panel interior (x=21..43, y=15..20): olive-steel/wood panel with vertical ribs
    for y in range(15, 21):
        for x in range(21, 44):
            col = P.c("steel", 3) if (x - 21) % 4 != 0 else P.c("steel", 2)
            if y == 15:
                col = P.c("steel", 4)
            cv.px(x, y, col)
    # Small white bed-assignment nameplate on top-right of headboard
    cv.rect(39, 15, 42, 16, P.c("white", 6))
    cv.px(39, 15, P.c("navy", 3))

    # --- Crisp White Mattress Sheet & Squared Military Pillow (x=20..44, y=18..25) ---
    cv.box(20, 18, 44, 25, P.c("coolwhite", 1), P.c("white", 5))
    cv.hline(21, 43, 19, P.c("white", 6))

    # Razor-squared white military pillow (`베개`, x=25..39, y=16..22)
    cv.box(25, 16, 39, 22, P.c("coolwhite", 1), P.c("white", 6))
    cv.hline(26, 38, 21, P.c("coolwhite", 3))
    cv.vline(38, 17, 21, P.c("coolwhite", 3))
    # Subtle crisp center pillow crease
    cv.px(28, 19, P.c("coolwhite", 4))
    cv.px(35, 19, P.c("coolwhite", 4))

    # Crisp folded white top-sheet collar across blanket top (x=19..45, y=23..25)
    cv.box(19, 23, 45, 25, P.c("coolwhite", 0), P.c("white", 6))
    cv.hline(20, 44, 25, P.c("coolwhite", 3))

    # --- Taut Olive-Green Military Blanket (`국방색 모포`, x=19..45, y=26..39) ---
    for y in range(26, 40):
        for x in range(19, 46):
            if x in (19, 45) or y == 39:
                cv.px(x, y, P.c("foliage", 0))
                continue
            if y <= 34:
                # 3/4 Top plane of taut olive blanket
                if x < 30 and y < 31:
                    col = P.c("foliage", 4) if (x + y) % 5 != 0 else P.c("moss", 4)
                elif x < 39:
                    col = P.c("foliage", 3) if (x + y) % 4 != 0 else P.c("moss", 3)
                else:
                    col = P.c("foliage", 2)
                cv.px(x, y, col)
            elif y == 35:
                # Sharp hospital-corner edge highlight
                cv.px(x, y, P.c("moss", 3 if x < 36 else 2))
            else:
                # Vertical front overhang tucked tightly into steel frame
                cv.px(x, y, P.c("foliage", 2 if (y == 36 and x < 34) else 1))

    # Razor-folded spare blanket block (`각 잡힌 모포`) centered near foot of bed (x=24..40, y=29..33)
    cv.box(24, 29, 40, 33, P.c("foliage", 1), P.c("moss", 4))
    cv.hline(25, 39, 30, P.c("moss", 5))
    cv.hline(25, 39, 32, P.c("foliage", 2))

    # --- Steel Bed Frame Rail & Corner Legs (x=19..45, y=40..45) ---
    cv.hline(19, 45, 40, P.c("steel", 4))
    cv.hline(19, 45, 41, P.c("steel", 2))
    cv.px(19, 40, P.c("steel", 0))
    cv.px(45, 40, P.c("steel", 0))
    # Sturdy left & right tubular steel legs (y=41..45)
    for lx in (20, 42):
        cv.vline(lx, 41, 45, P.c("steel", 0))
        cv.vline(lx + 1, 41, 45, P.c("steel", 4))
        cv.vline(lx + 2, 41, 45, P.c("steel", 2))
        cv.vline(lx + 3, 41, 45, P.c("steel", 0))

    return cv


# =============================================================================
# 5. kr2-barracks-armory-rack.png (48x32, 3x2 tiles, wall)
# =============================================================================
def build_barracks_armory_rack(P: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)

    # =========================================================================
    # LEFT 2 TILES (x=2..30, y=2..30): Heavy Dark-Steel Mesh Locked Rifle Rack
    # =========================================================================
    cv.hline(3, 31, 30, P.c("kuro", 0))

    # 3/4 Gunmetal Steel Cabinet Top Plane (x=2..30, y=2..6)
    cv.box(2, 2, 30, 6, P.c("kuro", 0), P.c("steel", 3))
    cv.hline(3, 29, 3, P.c("steel", 5))
    for x in range(3, 30):
        cv.px(x, 4, P.c("steel", 4 if x < 20 else 3))
        cv.px(x, 5, P.c("kuro", 4 if x < 20 else 3))

    # Small red armory security alarm beacon on top-left (x=5..7, y=1..3)
    cv.hline(5, 7, 3, P.c("kuro", 2))
    cv.rect(5, 1, 7, 2, P.c("red", 4))
    cv.px(6, 1, P.c("red", 5))

    # Heavy Steel Armory Outer Body (x=2..30, y=6..29)
    cv.box(2, 6, 30, 29, P.c("kuro", 0), P.c("kuro", 2))
    # Outer vertical steel stiles & center door stile (x=16)
    cv.vline(3, 7, 28, P.c("steel", 3))
    cv.vline(29, 7, 28, P.c("kuro", 1))
    cv.vline(15, 7, 25, P.c("kuro", 3))
    cv.vline(16, 7, 25, P.c("kuro", 0))
    cv.vline(17, 7, 25, P.c("steel", 2))
    # Top door header with corner rivets
    cv.hline(3, 29, 7, P.c("steel", 3))
    for rx in (4, 14, 18, 28):
        cv.px(rx, 7, P.c("steel", 5))
        cv.px(rx, 25, P.c("steel", 4))

    # --- Left & Right Mesh Window Bays (x=5..14 & x=18..27, y=8..24) ---
    for bx0, bx1 in ((5, 14), (18, 27)):
        cv.box(bx0 - 1, 8, bx1 + 1, 24, P.c("kuro", 1), P.c("kuro", 0))
        # Interior notched wooden barrel rack bar (y=11) & buttstock floor pad (y=23)
        cv.hline(bx0, bx1, 11, P.c("cedar", 2))
        cv.hline(bx0, bx1, 23, P.c("cedar", 1))

    # 6 Vertical K2C1 / Carbine Silhouettes (3 per bay)
    rifle_xs = [6, 9, 12, 19, 22, 25]
    for rx in rifle_xs:
        # Flash hider & slender upper barrel (y=8..12)
        cv.px(rx, 8, P.c("steel", 4))
        cv.vline(rx, 9, 12, P.c("steel", 3))
        cv.px(rx + 1, 10, P.c("kuro", 3))  # front sight / gas block
        # Handguard & upper/lower receiver (y=13..18)
        cv.vline(rx, 13, 18, P.c("kuro", 4))
        cv.vline(rx + 1, 13, 18, P.c("kuro", 2))
        # Curved 30-rd magazine protruding right at y=15..16
        cv.px(rx + 1, 15, P.c("steel", 4))
        cv.px(rx + 1, 16, P.c("steel", 3))
        # Buttstock widening at bottom (y=19..22)
        cv.rect(rx, 19, rx + 1, 22, P.c("kuro", 3))
        cv.px(rx, 21, P.c("kuro", 4))
        # Tiny white rifle number tag below buttstock (y=23)
        cv.px(rx, 23, P.c("white", 5))

    # Diamond Wire-Mesh Glints over both bays (sparse checker so rifles stay crisp!)
    for bx0, bx1 in ((5, 14), (18, 27)):
        for y in range(9, 23, 2):
            for x in range(bx0, bx1 + 1, 2):
                if (x + y) % 4 == 0:
                    cv.px(x, y, P.c("steel", 2))

    # --- Heavy Horizontal Steel Security Bar + Bright Yellow Padlock (y=16..20) ---
    cv.hline(3, 29, 16, P.c("steel", 5))
    cv.hline(3, 29, 17, P.c("steel", 2))
    cv.hline(4, 28, 18, P.c("kuro", 0))
    # Central steel hasp plate (x=15..17, y=15..18)
    cv.rect(15, 15, 17, 18, P.c("steel", 4))
    # Iconic Yellow Security Padlock (`노란 자물쇠`, x=15..17, y=17..20)
    cv.px(16, 17, P.c("steel", 6))  # shackle
    cv.rect(15, 18, 17, 20, P.c("yellow", 4))
    cv.px(15, 18, P.c("yellow", 5))
    cv.px(16, 19, P.c("kuro", 1))  # keyhole
    cv.px(17, 20, P.c("yellow", 2))

    # --- Lower Reinforced Kickplate / Ammo Drawer Base (x=3..29, y=25..28) ---
    cv.hline(3, 29, 25, P.c("steel", 3))
    cv.rect(4, 26, 28, 28, P.c("kuro", 2))
    # Yellow/dark safety stripe accent on left + louver vents on right
    for sx in range(5, 12):
        cv.px(sx, 27, P.c("yellow", 4) if sx % 2 == 1 else P.c("kuro", 0))
    for vx in (20, 22, 24, 26):
        cv.hline(vx, vx + 1, 27, P.c("kuro", 0))

    # =========================================================================
    # RIGHT TILE (x=32..46, y=4..28): Magnetic Duty Roster Board & Red Armband
    # =========================================================================
    # Soft drop shadow on wall behind board
    cv.vline(46, 5, 24, P.c("concrete", 1))
    cv.hline(33, 46, 24, P.c("concrete", 1))

    # Silver Aluminum Frame with 3/4 Top Edge (x=32..45, y=4..23)
    cv.hline(32, 45, 4, P.c("steel", 6))
    cv.box(32, 5, 45, 23, P.c("steel", 2), P.c("white", 6))
    # Dark plastic corner protectors
    for cx, cy in [(32, 5), (45, 5), (32, 22), (45, 22)]:
        cv.px(cx, cy, P.c("kuro", 2))

    # Whiteboard Header `당직근무표` (x=33..44, y=6..8)
    cv.rect(33, 6, 44, 8, P.c("navy", 2))
    for tx in (35, 37, 39, 41, 42):
        cv.px(tx, 7, P.c("white", 6))

    # Duty Schedule Grid Lines (x=33..44, y=9..21)
    for gy in (11, 14, 17, 20):
        cv.hline(33, 44, gy, P.c("coolwhite", 3))
    for gx in (36, 40):
        cv.vline(gx, 9, 21, P.c("coolwhite", 3))

    # Colorful Duty Magnets & Handwritten Entries
    magnets = [
        (34, 10, "red", 4), (38, 10, "blue", 4), (42, 10, "green", 4),
        (34, 13, "yellow", 4), (38, 13, "red", 4), (42, 13, "blue", 4),
        (34, 16, "blue", 4), (38, 16, "green", 4), (42, 16, "yellow", 4),
        (34, 19, "green", 4), (38, 19, "navy", 3),
    ]
    for mx, my, mramp, midx in magnets:
        cv.px(mx, my, P.c(mramp, midx))
        cv.px(mx + 1, my, P.c("stone", 3))

    # Bottom Marker Tray (x=33..44, y=22..23) with Black & Red Markers
    cv.hline(33, 44, 22, P.c("steel", 5))
    cv.hline(33, 44, 23, P.c("steel", 3))
    cv.hline(38, 40, 22, P.c("kuro", 1))
    cv.hline(42, 43, 22, P.c("red", 4))

    # Hanging Red Duty Officer Armband (`당직사관 완장`) on Hook (x=34..38, y=23..29)
    cv.px(36, 23, P.c("steel", 5))
    cv.px(36, 24, P.c("kuro", 2))  # cord loop
    cv.px(35, 25, P.c("kuro", 2))
    cv.px(37, 25, P.c("kuro", 2))
    # Bright red armband badge (`완장`) with yellow/white stripe
    cv.box(34, 26, 38, 29, P.c("red", 1), P.c("red", 4))
    cv.hline(35, 37, 26, P.c("red", 5))
    cv.hline(35, 37, 27, P.c("yellow", 5))
    cv.px(36, 28, P.c("white", 6))

    return cv


# =============================================================================
# 6. kr2-px-freezer-counter.png (48x32, 3x2 tiles, floor)
# =============================================================================
def build_px_freezer_counter(P: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)

    # Floor contact shadow across full unit
    cv.hline(3, 46, 30, P.c("kuro", 0))
    cv.px(2, 29, P.c("kuro", 0))

    # =========================================================================
    # LEFT 2 TILES (x=2..30, y=9..29): Sliding-Glass Commercial PX Chest Freezer
    # =========================================================================
    # 3/4 Top PVC Freezer Collar & Blue Bumper Trim (x=2..30, y=9..19)
    cv.box(2, 9, 30, 19, P.c("coolwhite", 0), P.c("coolwhite", 5))
    cv.hline(3, 29, 9, P.c("coolwhite", 2))
    cv.hline(3, 29, 10, P.c("coolwhite", 5))
    # Signature commercial blue bumper strip along front rim (y=19)
    for x in range(3, 30):
        cv.px(x, 19, P.c("blue", 4 if x < 20 else 3))

    # Twin Sliding Glass Panes (left x=4..15, right x=17..28, y=11..18)
    for gx0, gx1 in ((4, 15), (17, 28)):
        cv.rect(gx0, 11, gx1, 18, P.c("glass", 2))
        cv.hline(gx0, gx1, 11, P.c("glass", 1))
    # Center silver mullion & sliding door handles
    cv.vline(16, 10, 18, P.c("steel", 5))
    cv.vline(5, 13, 16, P.c("steel", 5))
    cv.vline(27, 13, 16, P.c("steel", 4))

    # Packed Famous PX Frozen Goods Inside Freezer!
    # Left pane: Green/Yellow `고향만두/비비고` frozen mandoo bags & red `슈넬치킨` bags
    # Mandoo bag 1 (x=6..9, y=12..15)
    cv.rect(6, 12, 9, 15, P.c("foliage", 4))
    cv.hline(6, 9, 12, P.c("foliage", 5))
    cv.hline(7, 8, 13, P.c("yellow", 5))
    # Crispy chicken bag `슈넬치킨` (x=10..14, y=12..15)
    cv.rect(10, 12, 14, 15, P.c("red", 4))
    cv.hline(11, 13, 13, P.c("orange", 5))
    cv.px(12, 14, P.c("yellow", 5))
    # Lower row left pane: yellow/blue mandoo & pork-cutlet packs (y=16..17)
    cv.rect(6, 16, 10, 17, P.c("orange", 4))
    cv.rect(11, 16, 14, 17, P.c("blue", 4))

    # Right pane: Ice cream tubs, cones & frozen snacks (x=18..26, y=12..17)
    cv.rect(18, 12, 21, 14, P.c("pink", 4))    # strawberry ice cream tub
    cv.px(19, 13, P.c("white", 6))
    cv.rect(22, 12, 26, 14, P.c("blue", 4))    # cool soda/milk bar pack
    cv.px(24, 13, P.c("yellow", 5))
    cv.rect(18, 15, 22, 17, P.c("yellow", 4))  # melon/corn ice-cream cones
    cv.px(19, 16, P.c("green", 4))
    cv.rect(23, 15, 26, 17, P.c("red", 3))     # red-bean ice bar pack
    cv.px(24, 16, P.c("white", 6))

    # Crisp diagonal icy glass specular streaks across both panes!
    for sx, sy in [
        (7, 12), (8, 13), (9, 14), (10, 15), (12, 12), (13, 13),
        (19, 12), (20, 13), (21, 14), (22, 15), (24, 12), (25, 13),
    ]:
        cv.px(sx, sy, P.c("glass", 6))

    # Front Enamel Chest Freezer Body (x=2..30, y=20..29)
    for y in range(20, 30):
        for x in range(2, 31):
            if x in (2, 30) or y == 29:
                cv.px(x, y, P.c("coolwhite", 0))
            else:
                cv.px(x, y, P.c("coolwhite", 4 if x < 21 else 3))
    cv.hline(3, 29, 20, P.c("coolwhite", 2))

    # Bold PX Promotional Freezer Sticker Banner (x=5..19, y=22..27)
    cv.box(5, 22, 19, 27, P.c("blue", 2), P.c("blue", 3))
    cv.hline(6, 18, 23, P.c("blue", 4))
    # Yellow `PX 특가` badge & red seal inside banner
    cv.rect(6, 24, 11, 26, P.c("yellow", 5))
    cv.px(7, 25, P.c("red", 4))
    cv.px(9, 25, P.c("red", 4))
    cv.hline(13, 17, 25, P.c("white", 6))

    # Bottom-right Compressor Vent Louvers & Green Digital Temp Display (x=21..28, y=22..28)
    cv.rect(22, 22, 27, 23, P.c("kuro", 1))
    cv.px(23, 22, P.c("green", 4))
    cv.px(24, 22, P.c("green", 5))  # `-18C` glowing green LED
    for vy in (25, 27):
        cv.hline(22, 28, vy, P.c("coolwhite", 1))
        cv.hline(22, 28, vy + 1 if vy == 25 else vy, P.c("kuro", 2))

    # =========================================================================
    # RIGHT TILE (x=31..46, y=5..29): Golden Snail-Cream Pyramid + PX Register
    # =========================================================================
    # 3/4 Counter Top (x=31..46, y=15..19)
    cv.box(31, 15, 46, 19, P.c("cream", 1), P.c("cream", 5))
    cv.hline(32, 45, 16, P.c("cream", 6))

    # Counter Front Cabinet Body (x=31..46, y=20..29) in WA/PX Navy & Cream
    cv.box(31, 20, 46, 29, P.c("navy", 0), P.c("navy", 2))
    cv.hline(32, 45, 20, P.c("yellow", 4))  # warm gold trim stripe under counter lip
    # Front white/gold PX emblem plaque on counter skirt (x=34..43, y=22..26)
    cv.box(34, 22, 43, 26, P.c("navy", 1), P.c("coolwhite", 5))
    cv.hline(36, 38, 24, P.c("blue", 3))
    cv.hline(40, 41, 24, P.c("red", 4))
    cv.hline(32, 45, 28, P.c("kuro", 1))  # recessed toe-kick

    # --- Golden Gift-Box Snail-Cream Pyramid (`달팽이크림 세트`, x=31..39, y=5..17) ---
    def draw_gold_box(bx: int, by: int) -> None:
        # 3x4 luxury metallic gold cosmetic gift box
        cv.rect(bx, by, bx + 2, by + 3, P.c("yellow", 4))
        cv.px(bx, by, P.c("cream", 6))         # bright gold top-left highlight
        cv.px(bx + 1, by, P.c("yellow", 5))
        cv.vline(bx + 2, by, by + 3, P.c("yellow", 2))
        cv.hline(bx, bx + 2, by + 3, P.c("yellow", 1))
        cv.px(bx + 1, by + 2, P.c("red", 4))   # luxury red-gold seal dot

    # Tier 1 bottom row (3 gold boxes: x=31..33, 34..36, 37..39 at y=13..16)
    draw_gold_box(31, 13)
    draw_gold_box(34, 13)
    draw_gold_box(37, 13)
    # Tier 2 middle row (2 gold boxes: x=32..34, 35..37 at y=9..12)
    draw_gold_box(32, 9)
    draw_gold_box(35, 9)
    # Tier 3 apex (1 gold box: x=34..36 at y=5..8)
    draw_gold_box(34, 5)
    # Tiny red/yellow `1+1 / BEST` POP tag beside pyramid (x=31..32, y=10..11)
    cv.rect(31, 10, 31, 11, P.c("red", 4))
    cv.px(31, 10, P.c("yellow", 5))

    # --- Compact PX POS Register (x=40..46, y=8..17) ---
    # Cash drawer base on counter (x=40..45, y=14..17)
    cv.box(40, 14, 45, 17, P.c("steel", 1), P.c("steel", 4))
    cv.hline(41, 44, 16, P.c("kuro", 2))
    # White thermal receipt paper curl sticking up behind screen (x=41, y=7..9)
    cv.vline(41, 7, 9, P.c("white", 6))
    cv.px(40, 7, P.c("coolwhite", 4))
    # Sleek dark POS touch monitor (x=40..45, y=9..13)
    cv.box(40, 9, 45, 13, P.c("kuro", 1), P.c("glass", 5))
    cv.px(41, 10, P.c("glass", 6))
    cv.px(43, 11, P.c("yellow", 4))
    cv.px(44, 11, P.c("blue", 4))
    # Handheld barcode scanner resting at x=45, y=13..15
    cv.px(45, 13, P.c("kuro", 2))
    cv.px(45, 12, P.c("red", 4))

    return cv


def main() -> int:
    P = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    targets = [
        ("kr2-wedding-arch-stage.png", (64, 48), "wall", build_wedding_arch_stage),
        ("kr2-banquet-round-8.png", (48, 48), "floor", build_banquet_round_8),
        ("kr2-gift-reception-desk.png", (48, 32), "floor", build_gift_reception_desk),
        ("kr2-barracks-bunk-locker.png", (48, 48), "wall", build_barracks_bunk_locker),
        ("kr2-barracks-armory-rack.png", (48, 32), "wall", build_barracks_armory_rack),
        ("kr2-px-freezer-counter.png", (48, 32), "floor", build_px_freezer_counter),
    ]

    failed = 0
    for fname, expected_dim, kind, builder in targets:
        cv = builder(P)
        assert (cv.w, cv.h) == expected_dim, f"{fname}: expected {expected_dim}, got {(cv.w, cv.h)}"
        out_path = OUT_DIR / fname
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        print(
            f"[{status}] {fname:30s} {rep.width:2d}x{rep.height:2d} ({kind:5s}) "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha={rep.pixel_sha256[:12]}"
        )
        if rep.errors:
            print(f"  ERRORS: {rep.errors}", file=sys.stderr)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
