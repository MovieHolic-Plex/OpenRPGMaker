#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F51) — Murim-Wuxia Outdoor Sect, Training & Canal Props B.

Handcrafted strict 3/4 top-down RPG pixel-art generator locked 100% to
`harness/object-gen-v2/palettes/murim-wuxia.json` (`pv=0, av=0, #000000=0`).
Enforces material-specific `ramp[0]` soft contours, generous 3/4 top planes,
authentic Jiangnan bluestone (`청석`), seasoned cedar & rosewood (`자단목`),
vermilion lacquer (`주칠`), celadon canal water (`청자빛 수면`), and cobalt
blue-and-white porcelain (`청화백자`) with ZERO Hanja/Hangul/English text anywhere.

Produces 6 sprites:
  1. mu-f18-prop-plum-blossom-poles.png   (4x3 = 64x48px, type: "prop")
  2. mu-f18-prop-archery-straw-targets.png (4x3 = 64x48px, type: "prop")
  3. mu-f18-prop-stone-lock-weights.png   (3x2 = 48x32px, type: "prop")
  4. mu-f18-prop-palace-lantern-post.png  (2x4 = 32x64px, type: "prop")
  5. mu-f18-prop-bamboo-waterwheel-mill.png (4x4 = 64x64px, type: "prop")
  6. mu-f18-prop-courtyard-lotus-vat.png  (3x3 = 48x48px, type: "prop")
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "murim-wuxia" / "ogv2-f180" / "meta_f51.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black detected in {name}: {h}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with binary alpha and material-ramp helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(math.floor(cy - r - 1)), int(math.ceil(cy + r + 1)) + 1):
            for x in range(int(math.floor(cx - r - 1)), int(math.ceil(cx + r + 1)) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.p(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.p(x, y, c)

    def ellipse_under(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                    self.p_under(x, y, c)

    def poly(self, pts: list[tuple[float, float]], c: Color) -> None:
        ys = [pt[1] for pt in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    xs.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[i] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[i + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.p(x, y, c)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([px for row in self.px for px in row])
        return img


# ===========================================================================
# 1. mu-f18-prop-plum-blossom-poles.png (4x3 = 64x48px)
# ===========================================================================
def build_plum_blossom_poles() -> Image.Image:
    cv = Canvas(64, 48)

    # 1) Grounded 2-tone cool slate shadow under octagonal-cornered bluestone pad
    cv.poly([(6, 22), (58, 22), (62, 26), (62, 44), (58, 47), (7, 47), (3, 44), (3, 26)], C("kuro", 2))
    cv.poly([(7, 23), (57, 23), (60, 26), (60, 43), (57, 46), (8, 46), (4, 43), (4, 26)], C("kuro", 1))

    # 2) Jiangnan Bluestone Training Pad (`청석 연무대`, 3/4 top deck y=20..40 + front curb y=41..45)
    for y in range(20, 41):
        inset = 0
        if y < 23:
            inset = 23 - y
        elif y > 38:
            inset = y - 38
        x0, x1 = 4 + inset, 59 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 20:
                cv.p(x, y, C("stone", 0))
                continue
            if y == 21 or x == x0 + 1:
                cv.p(x, y, C("stone", 5) if (x + y) % 5 != 0 else C("stone", 6))
                continue
            # Staggered ashlar bluestone courses (5px vertical course, 12px staggered horizontal joint)
            cy_mod = (y - 21) % 5
            row_idx = (y - 21) // 5
            jx_mod = (x + row_idx * 6) % 12
            if cy_mod == 0 or jx_mod == 0:
                col = C("flagstone", 2) if hnoise(x, y, 11) > 90 else C("stone", 2)
            else:
                n = hnoise(x // 2, y // 2, 17)
                if n > 195:
                    col = C("stone", 4)
                elif n > 85:
                    col = C("flagstone", 3)
                else:
                    col = C("stone", 3)
            cv.p(x, y, col)

    # Carved sacred plum-blossom inner ring inlay on the bluestone deck (cx=31.5, cy=31.5)
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        petal_r = 1.0 + 0.10 * math.cos(5.0 * rad)
        rx = 20.5 * petal_r
        ry = 7.4 * petal_r
        ix = int(round(31.5 + rx * math.cos(rad)))
        iy = int(round(31.5 + ry * math.sin(rad)))
        if 22 <= iy <= 39 and 7 <= ix <= 56:
            cv.p(ix, iy, C("kawara", 5) if iy < 31 else C("kawara", 2))

    # Subtle jade moss tufts along outer bluestone joints
    for mx, my in ((7, 25), (8, 25), (54, 24), (55, 25), (6, 36), (7, 37), (56, 37)):
        cv.p(mx, my, C("moss", 3))
        cv.p(mx + 1, my, C("moss", 2))

    # 3) Dressed 3/4 Front Bluestone Curb Wall (y=40..45) + Centered South Entry Step
    cv.hline(6, 57, 40, C("stone", 5))
    cv.hline(7, 40, 40, C("stone", 6))
    for y in range(41, 45):
        for x in range(6, 58):
            if x in (6, 57):
                cv.p(x, y, C("stone", 0))
            elif y == 44:
                cv.p(x, y, C("stone", 0))
            elif (x - 6) % 10 == 0:
                cv.p(x, y, C("stone", 1))
            elif y == 41:
                cv.p(x, y, C("stone", 4) if x < 38 else C("stone", 3))
            elif y == 42:
                cv.p(x, y, C("stone", 3) if hnoise(x, y, 23) > 80 else C("flagstone", 2))
            else:
                cv.p(x, y, C("stone", 1) if x > 36 else C("stone", 2))

    # Centered south warm-up stepping slab (`x=24..39, y=42..46`)
    cv.rect(24, 42, 39, 46, C("stone", 0))
    cv.hline(25, 38, 42, C("stone", 6))
    cv.hline(25, 38, 43, C("stone", 4))
    cv.hline(25, 38, 44, C("stone", 3))
    cv.hline(25, 38, 45, C("stone", 1))
    cv.vline(31, 43, 45, C("stone", 2))

    # 4) Cast diagonal pole shadows across the stone deck BEFORE drawing upright shafts
    # 9 poles ordered strictly back-to-front by y_base; staggered X ensures all 9 top caps read cleanly!
    # (cx, y_base, height, radius, has_hemp_wrap, has_crimson_band)
    poles = [
        (19, 25, 17, 3, True, False),   # 1. NW-Back pole (y_top=8)
        (43, 25, 19, 3, True, False),   # 2. NE-Back pole (y_top=6)
        (31, 28, 23, 4, True, True),    # 3. Grand Master Center-North Peak Pole (y_top=5)
        (10, 31, 13, 3, False, False),  # 4. Far-West flank pole (y_top=18)
        (53, 31, 16, 3, True, False),   # 5. Far-East flank pole (y_top=15)
        (23, 34, 15, 3, False, True),   # 6. Mid-West plum-petal pole (y_top=19)
        (39, 34, 17, 3, True, False),   # 7. Mid-East plum-petal pole (y_top=17)
        (15, 39, 10, 3, False, False),  # 8. South-West low entry pole (y_top=29)
        (47, 39, 11, 3, False, False),  # 9. South-East low entry pole (y_top=28)
    ]

    for cx, yb, ph, pr, _hemp, _band in poles:
        sh_len = min(7, max(3, ph // 3))
        for s in range(1, sh_len + 1):
            sx = cx + pr + s - 1
            sy = yb + (s // 2)
            for dy in (-1, 0, 1):
                if 21 <= sy + dy <= 39 and 6 <= sx <= 57:
                    cv.p(sx, sy + dy, C("stone", 1) if s <= sh_len - 2 else C("flagstone", 2))

    # 5) Render each of the 9 graduated-height upright cedar poles back-to-front
    for idx, (cx, yb, ph, pr, has_hemp, has_band) in enumerate(poles):
        yt = yb - ph

        # Forged-iron octagonal socket collar anchored into the bluestone pad
        cv.ellipse(cx, yb, pr + 1.2, 2.0, C("steel", 0))
        for dx in range(-pr, pr + 1):
            sc = C("steel", 5) if dx < 0 else (C("steel", 3) if dx <= 1 else C("steel", 1))
            cv.p(cx + dx, yb, sc)
            cv.p(cx + dx, yb + 1, C("steel", 2) if dx < 0 else C("steel", 0))
        # Iron anchor bolts on collar
        cv.p(cx - pr, yb, C("steel", 6))
        cv.p(cx + pr, yb, C("steel", 3))

        # Upright cylindrical seasoned cedar post body (`yt + 2 .. yb - 1`)
        for y in range(yt + 2, yb):
            for dx in range(-pr, pr + 1):
                px = cx + dx
                if abs(dx) == pr:
                    cv.p(px, y, C("darkwood", 0))
                    continue
                # Normalize horizontal cylinder coordinate [-1..1]
                nx = dx / max(1.0, float(pr - 0.5))
                grain = hnoise(px * 2, y // 3, 40 + idx)
                if nx < -0.35:
                    col = C("floorwood", 4) if grain > 80 else C("cedar", 4)
                elif nx <= 0.15:
                    col = C("floorwood", 3) if grain > 95 else C("wood", 4)
                elif nx <= 0.55:
                    col = C("wood", 3) if grain > 110 else C("wood", 2)
                else:
                    col = C("darkwood", 2)
                # Vertical bark growth fissure line
                if dx == 0 and (y + idx) % 6 in (0, 1):
                    col = C("wood", 2)
                cv.p(px, y, col)

        # Upper forged-iron anti-split hoop just below the stepping cap (`yt + 3..yt + 4`)
        hoop_y = yt + 3
        for dx in range(-pr, pr + 1):
            px = cx + dx
            if abs(dx) == pr:
                cv.p(px, hoop_y, C("steel", 0))
            elif dx < 0:
                cv.p(px, hoop_y, C("steel", 5) if dx == -pr + 1 else C("steel", 4))
            elif dx == 0:
                cv.p(px, hoop_y, C("steel", 3))
            else:
                cv.p(px, hoop_y, C("steel", 1))
        cv.p(cx - 1, hoop_y, C("white", 5))

        # Optional braided hemp rope shin/grip wrap around mid-shaft
        if has_hemp and ph >= 15:
            wy0 = yt + 6
            wy1 = min(yb - 3, yt + 10)
            for wy in range(wy0, wy1 + 1):
                for dx in range(-pr + 1, pr):
                    px = cx + dx
                    twist = (dx + wy) % 2
                    if dx < 0:
                        col = C("cha", 7) if twist == 0 else C("cha", 6)
                    elif dx == 0:
                        col = C("cha", 5) if twist == 0 else C("earth", 4)
                    else:
                        col = C("earth", 2) if twist == 0 else C("cha", 3)
                    cv.p(px, wy, col)

        # Optional crimson sect-rank lacquer stripe on master & mid poles
        if has_band:
            by = yb - 5
            for dx in range(-pr + 1, pr):
                cv.p(cx + dx, by, C("red", 4) if dx < 0 else (C("maple", 3) if dx == 0 else C("maple", 1)))
                cv.p(cx + dx, by + 1, C("maple", 3) if dx < 0 else C("maple", 1))

        # Crisp 3/4 elliptical cut-cedar end-grain stepping face at top (`yt - 1 .. yt + 2`)
        for dy in (-1, 0, 1, 2):
            py = yt + dy
            span = pr - 1 if dy in (-1, 2) else pr
            for dx in range(-span, span + 1):
                px = cx + dx
                if dy == -1:
                    cv.p(px, py, C("darkwood", 1) if abs(dx) == span else C("cedar", 4))
                elif dy == 2:
                    cv.p(px, py, C("darkwood", 0) if abs(dx) == span else C("floorwood", 5))
                else:
                    if abs(dx) == span:
                        cv.p(px, py, C("darkwood", 1))
                    elif dx == 0 and dy == 0:
                        # Heartwood pith dot + concentric growth ring
                        cv.p(px, py, C("floorwood", 3))
                    elif abs(dx) <= 1 and dy == 1:
                        cv.p(px, py, C("cedar", 5))
                    else:
                        cv.p(px, py, C("cedar", 6) if dx <= 0 else C("floorwood", 4))

    # 6) Fallen pink plum-blossom petals (`매화 꽃잎`) on stone pad & two pole tops
    for px, py in ((12, 36), (26, 38), (35, 39), (49, 27), (22, 19), (32, 5)):
        cv.p(px, py, C("pink", 5))
        cv.p(px + 1, py, C("pink", 3))

    return cv.to_image()


# ===========================================================================
# 2. mu-f18-prop-archery-straw-targets.png (4x3 = 64x48px)
# ===========================================================================
def build_archery_straw_targets() -> Image.Image:
    cv = Canvas(64, 48)

    # 1) Grounded 2-tone cool slate shadows under twin tripods & right bow/quiver stand
    cv.ellipse_under(15, 43, 12, 2.8, C("kuro", 2))
    cv.ellipse_under(15, 42, 9.5, 2.0, C("kuro", 1))
    cv.ellipse_under(35, 44, 12.5, 2.8, C("kuro", 2))
    cv.ellipse_under(35, 43, 10, 2.0, C("kuro", 1))
    cv.ellipse_under(55, 43, 7.5, 2.4, C("kuro", 2))
    cv.ellipse_under(55, 42, 5.5, 1.7, C("kuro", 1))

    # Helper for one crimson-lacquer tripod + thick 3/4 woven-straw bullseye target
    def draw_straw_target_unit(cx: int, cy: int, y_foot: int, has_ribbon: bool) -> None:
        # A) Rear crimson-lacquer tripod strut receding north-east (`y_foot - 14 .. y_foot - 3`)
        for i in range(16):
            ry = cy + 4 + i
            rx = cx + 2 + (i // 3)
            if ry <= y_foot - 3:
                cv.p(rx - 1, ry, C("maple", 0))
                cv.p(rx, ry, C("maple", 2))
                cv.p(rx + 1, ry, C("maple", 0))
        cv.rect(cx + 6, y_foot - 3, cx + 8, y_foot - 2, C("cha", 5))

        # B) Front splayed crimson-lacquer legs (passing behind & extending below target disc)
        for side in (-1, 1):
            for step in range(36):
                ly = (cy - 13) + step
                if ly > y_foot:
                    break
                spread = (step * 9) // 35
                lx = cx + side * (1 + spread)
                cv.p(lx - 1, ly, C("maple", 0))
                cv.p(lx, ly, C("brick", 5) if side < 0 else C("maple", 3))
                cv.p(lx + 1, ly, C("maple", 2) if side < 0 else C("maple", 1))
                cv.p(lx + 2, ly, C("maple", 0))
            # Brass foot ferrule at bottom of leg
            fx = cx + side * 10
            cv.rect(fx - 1, y_foot - 1, fx + 2, y_foot, C("maple", 0))
            cv.p(fx, y_foot - 1, C("cha", 7))
            cv.p(fx + 1, y_foot - 1, C("cha", 5))

        # Lower crimson cross-stretcher tie bar (`y = y_foot - 6`)
        ty = y_foot - 6
        cv.hline(cx - 8, cx + 9, ty - 1, C("maple", 0))
        cv.hline(cx - 8, cx + 9, ty, C("brick", 4))
        cv.hline(cx - 8, cx + 9, ty + 1, C("maple", 1))

        # Top crossed easel apex & gilded brass finial (`cy - 15 .. cy - 11`)
        cv.rect(cx - 2, cy - 14, cx + 2, cy - 11, C("maple", 0))
        cv.rect(cx - 1, cy - 13, cx + 1, cy - 11, C("brick", 4))
        cv.p(cx, cy - 15, C("cha", 7))
        cv.hline(cx - 1, cx + 1, cy - 14, C("cha", 6))

        if has_ribbon:
            # Fluttering crimson silk wind-streamer tied to top apex
            pts_r = [(cx - 2, cy - 13), (cx - 4, cy - 12), (cx - 6, cy - 13), (cx - 8, cy - 11), (cx - 9, cy - 10)]
            for idx_r, (rx, ry) in enumerate(pts_r):
                cv.p(rx, ry, C("red", 4) if idx_r % 2 == 0 else C("red", 3))
                cv.p(rx, ry + 1, C("maple", 2))

        # C) Thick 3/4 Woven-Straw Drum Rim (`짚단 측면 두께`, shifted -3px X, -2px Y)
        rx_t, ry_t = 9.8, 10.4
        # First pass: soft dark straw contour around the rear 3/4 drum silhouette
        for y in range(cy - 14, cy + 12):
            for x in range(cx - 14, cx + 12):
                d_rear = ((x - (cx - 2.2)) / rx_t) ** 2 + ((y - (cy - 1.8)) / ry_t) ** 2
                if d_rear <= 1.0:
                    cv.p(x, y, C("darkwood", 0))
        # Second pass: golden braided straw side thickness across intermediate slices
        for step_s in (3, 2, 1):
            sx_c = cx - 0.75 * step_s
            sy_c = cy - 0.60 * step_s
            for y in range(cy - 13, cy + 12):
                for x in range(cx - 13, cx + 12):
                    d_in = ((x - sx_c) / (rx_t - 0.9)) ** 2 + ((y - sy_c) / (ry_t - 0.9)) ** 2
                    if d_in <= 1.0:
                        braid = (x + y * 2) % 4
                        if (x - cx) + (y - cy) < -2:
                            cv.p(x, y, C("cha", 7) if braid == 0 else C("cha", 6))
                        elif y < cy + 3:
                            cv.p(x, y, C("cha", 5) if braid != 0 else C("earth", 4))
                        else:
                            cv.p(x, y, C("earth", 2) if braid == 0 else C("cha", 3))

        # D) Front Woven-Straw Bullseye Face (5 concentric martial rings, slightly foreshortened)
        fcx, fcy = cx + 0.5, cy + 0.5
        for y in range(cy - 11, cy + 12):
            for x in range(cx - 11, cx + 12):
                nx = (x - fcx) / 9.4
                ny = (y - fcy) / 10.0
                r = math.sqrt(nx * nx + ny * ny)
                if r > 1.03:
                    continue
                if r > 0.92:
                    # Soft dark straw/hemp outer binding contour
                    cv.p(x, y, C("darkwood", 1) if nx + ny < 0 else C("darkwood", 0))
                    continue
                lit = -0.55 * nx - 0.55 * ny
                weave = ((x * 3 + y) % 3 == 0)
                if r > 0.72:
                    # Outer braided golden-straw coil ring
                    if lit > 0.15:
                        col = C("cha", 7) if weave else C("cha", 6)
                    elif lit > -0.25:
                        col = C("cha", 6) if weave else C("earth", 4)
                    else:
                        col = C("earth", 3) if weave else C("cha", 4)
                elif r > 0.53:
                    # Outer indigo-ink target ring
                    col = C("blue", 3) if lit > 0.1 else (C("navy", 3) if lit > -0.2 else C("navy", 1))
                elif r > 0.35:
                    # Crisp Jiangnan whitewash silk ring
                    col = C("white", 6) if lit > 0.05 else (C("white", 5) if lit > -0.25 else C("coolwhite", 3))
                elif r > 0.18:
                    # Vermilion-crimson inner ring
                    col = C("red", 4) if lit > 0.05 else (C("red", 3) if lit > -0.25 else C("maple", 2))
                else:
                    # Imperial amber-gold bullseye core
                    col = C("orange", 5) if lit >= -0.1 else C("orange", 4)
                cv.p(x, y, col)

        # E) Crimson-lacquer horizontal support shelf & front retaining pegs under disc (`cy + 9..cy + 11`)
        sy = cy + 10
        cv.hline(cx - 9, cx + 9, sy - 1, C("maple", 0))
        cv.hline(cx - 9, cx + 9, sy, C("brick", 5))
        cv.hline(cx - 9, cx + 9, sy + 1, C("maple", 2))
        for px_peg in (cx - 6, cx + 6):
            cv.rect(px_peg - 1, sy - 2, px_peg, sy + 1, C("cha", 6))
            cv.p(px_peg - 1, sy - 2, C("white", 6))

    # Draw Left Target (`cx=14, cy=21`) and slightly closer Center-Right Target (`cx=35, cy=23`)
    draw_straw_target_unit(14, 21, 43, has_ribbon=True)
    draw_straw_target_unit(35, 23, 45, has_ribbon=False)

    # 2) Embedded Feathered Bamboo Arrows (`꽂힌 깃털 화살`)
    def draw_embedded_arrow(hx: int, hy: int, dx: int, dy: int, feather_ramp: str) -> None:
        # Entry puncture shadow + cast shadow on target face
        cv.p(hx, hy, C("darkwood", 0))
        cv.p(hx + 1, hy + 1, C("darkwood", 1))
        tx, ty = hx + dx, hy + dy
        # Bamboo arrow shaft
        cv.line(hx, hy, tx, ty, C("cha", 6))
        cv.p(hx + dx // 2, hy + dy // 2 + 1, C("darkwood", 1))
        # Split goose-feather fletching at tail (`tx, ty`)
        cv.p(tx, ty, C("white", 6))
        cv.p(tx + (1 if dx >= 0 else -1), ty - 1, C(feather_ramp, 4))
        cv.p(tx, ty - 1, C("white", 6))
        cv.p(tx + (1 if dx >= 0 else -1), ty + 1, C(feather_ramp, 3))
        cv.p(tx - (1 if dx >= 0 else -1), ty + 1, C("white", 5))

    # Left target: 2 arrows (one inner red ring, one outer white/blue edge)
    draw_embedded_arrow(15, 20, -6, 3, "teal")
    draw_embedded_arrow(18, 24, -6, 3, "teal")
    # Center-right target: tight 3-arrow master cluster right in the gold bullseye!
    draw_embedded_arrow(35, 23, -6, 3, "red")
    draw_embedded_arrow(37, 22, -6, 2, "red")
    draw_embedded_arrow(36, 25, -6, 3, "orange")

    # 3) Right-Side Carved Rosewood Recurve Bow Stand & Bamboo Arrow Quiver (`x=48..62, y=12..44`)
    # Slotted rosewood skid base (`x=48..61, y=40..44`)
    cv.rect(48, 40, 61, 43, C("darkwood", 0))
    cv.hline(49, 60, 40, C("wood", 5))
    cv.hline(49, 60, 41, C("darkwood", 3))
    cv.hline(49, 60, 42, C("darkwood", 2))
    # Upright carved rosewood post (`x=52..54, y=13..41`) with crimson collar & brass finial
    for y in range(14, 41):
        cv.p(52, y, C("darkwood", 0))
        cv.p(53, y, C("wood", 4) if y % 6 != 0 else C("cha", 6))
        cv.p(54, y, C("darkwood", 2))
    cv.rect(52, 12, 54, 13, C("cha", 6))
    cv.p(53, 12, C("orange", 5))
    # Twin horizontal notched bow-cradle arms at `y=18` and `y=27`
    for ay in (18, 27):
        cv.hline(48, 58, ay, C("darkwood", 0))
        cv.hline(49, 57, ay + 1, C("maple", 3))

    # Two recurve horn-and-bamboo composite bows (`각궁`) resting in the cradles
    for by_off, bow_ramp in ((16, "cha"), (25, "aka")):
        # Taut hemp bowstring (`y = by_off + 5`)
        cv.hline(47, 60, by_off + 5, C("coolwhite", 3))
        # Double-curved horn limbs + pale bone siyah tips (`고자`)
        limb_pts = [
            (47, by_off + 4), (48, by_off + 2), (50, by_off + 1), (52, by_off + 2),
            (54, by_off + 2), (56, by_off + 1), (58, by_off + 2), (59, by_off + 4),
        ]
        for bx, by in limb_pts:
            cv.p(bx, by, C(bow_ramp, 6))
            cv.p(bx, by + 1, C("darkwood", 1))
        # Bone siyah ears & crimson grip wrap
        cv.p(47, by_off + 4, C("white", 6))
        cv.p(60, by_off + 4, C("white", 6))
        cv.rect(52, by_off + 2, 54, by_off + 3, C("red", 3))

    # Lacquered green-bamboo cylinder quiver (`화살통`, `x=56..61, y=29..41`) + 5 feathered arrow tails
    for y in range(30, 41):
        cv.p(56, y, C("midori", 0))
        if y in (32, 37):
            cv.p(57, y, C("red", 4))
            cv.p(58, y, C("red", 3))
            cv.p(59, y, C("maple", 2))
            cv.p(60, y, C("maple", 1))
        else:
            cv.p(57, y, C("midori", 5))
            cv.p(58, y, C("midori", 4))
            cv.p(59, y, C("midori", 3))
            cv.p(60, y, C("midori", 1))
        cv.p(61, y, C("midori", 0))
    cv.hline(57, 60, 29, C("cha", 6))
    cv.hline(57, 60, 30, C("darkwood", 1))
    # Bristling separated arrow shafts & crimson/white fletchings emerging from quiver mouth (`y=21..29`)
    quiver_arrows = [
        (56, 57, 23, C("red", 4)),
        (58, 58, 21, C("orange", 5)),
        (60, 59, 23, C("red", 3)),
        (61, 60, 24, C("teal", 4)),
    ]
    for x_tip, x_base, ay_top, fcol in quiver_arrows:
        cv.line(x_tip, ay_top + 2, x_base, 29, C("cha", 7) if x_base % 2 == 0 else C("wood", 4))
        cv.p(x_tip, ay_top, fcol)
        cv.p(x_tip, ay_top + 1, C("white", 6))

    return cv.to_image()


# ===========================================================================
# 3. mu-f18-prop-stone-lock-weights.png (3x2 = 48x32px)
# ===========================================================================
def build_stone_lock_weights() -> Image.Image:
    cv = Canvas(48, 32)

    # 1) Grounded 2-tone cool slate shadow beneath woven courtyard training mat
    cv.poly([(3, 14), (44, 14), (46, 29), (45, 31), (3, 31), (1, 29)], C("kuro", 2))
    cv.poly([(4, 15), (43, 15), (45, 28), (44, 30), (4, 30), (2, 28)], C("kuro", 1))

    # 2) Woven Hemp & Straw Courtyard Mat (`연무장 멍석`, 3/4 trapezoid y=13..29)
    # Uses gentle low-contrast `earth` steps inside so bluestone & steel weights pop crisply!
    for y in range(13, 30):
        skew = (29 - y) // 7
        x0, x1 = 2 + skew, 45 - skew
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (13, 29):
                cv.p(x, y, C("soil", 0))
            elif y in (14, 28) or x in (x0 + 1, x1 - 1):
                # Brocade crimson-and-indigo woven mat binding border
                is_corner = (x <= x0 + 3 or x >= x1 - 3)
                if is_corner:
                    cv.p(x, y, C("cha", 6) if y == 14 else C("cha", 4))
                else:
                    cv.p(x, y, C("maple", 3) if (x + y) % 3 != 0 else C("navy", 2))
            else:
                # Subtle herringbone hemp weave (`earth[2..4]` low-contrast)
                wv = ((x // 2) + y) % 3
                if wv == 0:
                    cv.p(x, y, C("earth", 4))
                elif wv == 1:
                    cv.p(x, y, C("earth", 3))
                else:
                    cv.p(x, y, C("earth", 2))
    # Mat front edge thickness at y=29
    cv.hline(3, 44, 29, C("soil", 1))

    # 3) Back-Right Heavy Forged-Iron Martial Barbell (`석담/철봉 역기`) on Rosewood Rack (`x=14..46, y=2..21`)
    # Rosewood A-frame rack uprights (`x=21..23` and `x=37..39`, `y=7..20`)
    for rx in (21, 37):
        cv.ellipse_under(rx + 1, 20, 3, 1.2, C("soil", 1))
        for y in range(8, 20):
            cv.p(rx, y, C("darkwood", 0))
            cv.p(rx + 1, y, C("wood", 4) if y < 15 else C("wood", 3))
            cv.p(rx + 2, y, C("darkwood", 2))
        # Skid foot on mat
        cv.rect(rx - 1, 19, rx + 3, 20, C("darkwood", 1))
        cv.hline(rx, rx + 2, 19, C("wood", 4))
        # Brass U-cradle at top (`y=7..9`)
        cv.p(rx, 7, C("cha", 6))
        cv.p(rx + 2, 7, C("cha", 5))
    # Rack lower stretcher rail (`y=15..16`) + pair of iron grip rings resting below
    cv.hline(22, 38, 15, C("darkwood", 0))
    cv.hline(22, 38, 16, C("wood", 3))
    for kx in (27, 33):
        cv.rect(kx - 1, 15, kx + 1, 19, C("steel", 1))
        cv.p(kx, 15, C("steel", 5))
        cv.p(kx - 1, 17, C("steel", 4))
        cv.p(kx, 18, C("steel", 3))

    # Forged-iron barbell bar (`x=13..46, y=7..9`)
    cv.hline(13, 46, 7, C("steel", 0))
    for x in range(13, 47):
        cv.p(x, 8, C("white", 5) if x % 5 == 0 else C("steel", 5))
        cv.p(x, 9, C("steel", 2))
    # Crimson cord grip-wrap in middle of barbell shaft (`x=28..32`)
    for x in range(28, 33):
        cv.p(x, 8, C("red", 4) if x % 2 == 0 else C("red", 3))
        cv.p(x, 9, C("maple", 2))

    # Twin massive 3/4 octagonal iron/bluestone weight wheels (`x=15..19` left, `x=41..45` right, `y=2..14`)
    for wx in (15, 41):
        # 3/4 wheel rim thickness (4px wide cylinder) + octagonal height `y=2..14`
        for y in range(2, 15):
            trim = 1 if y in (2, 14) else 0
            for dx in range(trim, 5 - trim):
                px = wx + dx
                if y in (2, 14) or dx in (trim, 4 - trim):
                    cv.p(px, y, C("steel", 0))
                elif y == 3:
                    cv.p(px, y, C("steel", 6) if dx <= 2 else C("steel", 4))
                elif dx == 1:
                    # Sunlit 3/4 rim thickness
                    cv.p(px, y, C("steel", 5) if y < 9 else C("steel", 3))
                else:
                    # Wheel face with recessed inner hub
                    if 6 <= y <= 10 and dx in (2, 3):
                        cv.p(px, y, C("cha", 6) if y == 7 else C("steel", 4))
                    else:
                        cv.p(px, y, C("ibushi", 3) if y < 9 else C("ibushi", 1))
        # Outer locking iron linchpin collar
        pin_x = wx - 1 if wx < 30 else wx + 5
        cv.vline(pin_x, 6, 10, C("steel", 1))
        cv.p(pin_x, 7, C("steel", 6))

    # 4) Helper to sculpt a traditional 3/4 Carved Bluestone Padlock Weight (`청석 석쇄`)
    def draw_stone_lock(x0: int, y_body: int, w: int, h_body: int, wrap_crimson: bool, relief: bool) -> None:
        x1 = x0 + w - 1
        yb = y_body + h_body - 1
        # Contact shadow on mat
        for sx in range(x0 + 1, x1 + 3):
            if yb + 1 <= 28:
                cv.p(sx, yb + 1, C("soil", 1))

        # A) Arched carved bluestone handle (`y_body - 4 .. y_body - 1`) with hollow window slot!
        hx0, hx1 = (x0 + 1, x1 - 1) if w <= 8 else (x0 + 2, x1 - 2)
        hy_top = y_body - 4
        # Top grip bar (`hy_top .. hy_top + 1`)
        cv.hline(hx0, hx1, hy_top - 1, C("stone", 0))
        for x in range(hx0, hx1 + 1):
            if x in (hx0, hx1):
                cv.p(x, hy_top, C("stone", 2))
                cv.p(x, hy_top + 1, C("stone", 1))
            elif wrap_crimson and hx0 + 1 <= x <= hx1 - 1:
                cv.p(x, hy_top, C("red", 4) if x % 2 == 0 else C("red", 3))
                cv.p(x, hy_top + 1, C("maple", 2))
            else:
                cv.p(x, hy_top, C("stone", 6) if x < (hx0 + hx1) // 2 else C("stone", 5))
                cv.p(x, hy_top + 1, C("stone", 3))
        # Handle side pillars (`hy_top + 1 .. y_body - 1`), leaving clear hollow window in center!
        pillar_cols = (hx0, hx1) if w <= 8 else (hx0, hx0 + 1, hx1 - 1, hx1)
        for py in range(hy_top + 1, y_body):
            for px_p in pillar_cols:
                is_outer = px_p in (hx0, hx1)
                cv.p(px_p, py, C("stone", 0) if is_outer and w > 8 else C("stone", 4))
            if w <= 8:
                cv.p(hx0 - 1, py, C("stone", 0))
                cv.p(hx1 + 1, py, C("stone", 0))
        if hx1 - hx0 >= 4:
            cv.hline(hx0 + 2, hx1 - 2, hy_top + 2, C("stone", 0))

        # B) 3/4 Chamfered Top Plane of Bluestone Block (`y_body .. y_body + 2`)
        cv.hline(x0 + 1, x1 - 1, y_body, C("stone", 0))
        for x in range(x0 + 1, x1):
            cv.p(x, y_body + 1, C("stone", 6) if x < x0 + (w * 2) // 3 else C("stone", 5))
            cv.p(x, y_body + 2, C("stone", 5) if x < x0 + w // 2 else C("stone", 4))
        cv.p(x0, y_body + 1, C("stone", 0))
        cv.p(x1, y_body + 1, C("stone", 0))

        # C) Trapezoidal Front & Side Dressed Bluestone Body (`y_body + 3 .. yb`)
        for y in range(y_body + 2, yb + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y == yb:
                    cv.p(x, y, C("stone", 0))
                elif y == y_body + 2:
                    cv.p(x, y, C("stone", 5) if x < x0 + w // 2 else C("stone", 4))
                elif x >= x1 - 2:
                    # Shaded 3/4 right bevel face
                    cv.p(x, y, C("stone", 1) if x == x1 - 1 else C("stone", 2))
                elif x == x0 + 1:
                    # Sunlit left bevel highlight
                    cv.p(x, y, C("stone", 5) if y < yb - 2 else C("stone", 4))
                else:
                    # Front dressed bluestone panel
                    cv.p(x, y, C("stone", 3) if (x + y) % 4 != 0 else C("kawara", 4))

        # Recessed decorative geometric relief boss on front face (ZERO text!)
        if relief and w >= 11:
            mcx = x0 + (w - 2) // 2
            mcy = y_body + 2 + (h_body - 3) // 2
            cv.rect(x0 + 3, y_body + 4, x1 - 4, yb - 2, C("stone", 2))
            cv.p(mcx, mcy - 1, C("stone", 5))
            cv.hline(mcx - 1, mcx + 1, mcy, C("stone", 4))
            cv.p(mcx, mcy, C("cha", 6))
            cv.p(mcx, mcy + 1, C("stone", 1))
        elif w >= 9:
            mcx = x0 + (w - 2) // 2
            mcy = y_body + 2 + (h_body - 3) // 2
            cv.rect(mcx - 1, mcy - 1, mcx + 1, mcy + 1, C("stone", 2))
            cv.p(mcx, mcy, C("stone", 5))

    # Render Trio of Graduated Carved Bluestone Padlock Weights (`대·중·소 석쇄`)
    draw_stone_lock(4, 15, 13, 12, wrap_crimson=False, relief=True)   # Heavy Grand Master Stone Lock (`x=4..16`)
    draw_stone_lock(18, 18, 10, 10, wrap_crimson=True, relief=False)  # Medium Crimson-Wrapped Stone Lock (`x=18..27`)
    draw_stone_lock(29, 20, 8, 8, wrap_crimson=False, relief=False)   # Compact Warm-Up Stone Lock (`x=29..36`)

    # 5) Small Blue-and-White Porcelain Grip-Chalk Bowl & Folded Linen Hand-Towel (`x=37..44, y=21..28`)
    # Folded whitewash cotton hand-towel tucked beside chalk bowl
    cv.rect(37, 26, 40, 28, C("coolwhite", 2))
    cv.hline(37, 39, 26, C("white", 5))
    cv.p(38, 27, C("red", 3))
    # Porcelain bowl with cobalt band & mound of white rosin/chalk powder
    cv.ellipse(41.0, 25.5, 2.8, 2.0, C("blue", 1))
    cv.hline(39, 42, 25, C("white", 5))
    cv.hline(39, 42, 26, C("blue", 3))
    cv.p(40, 26, C("white", 5))
    cv.hline(39, 42, 23, C("white", 6))
    cv.hline(39, 43, 24, C("coolwhite", 4))
    cv.hline(39, 42, 24, C("white", 6))

    return cv.to_image()


# ===========================================================================
# 4. mu-f18-prop-palace-lantern-post.png (2x4 = 32x64px)
# ===========================================================================
def build_palace_lantern_post() -> Image.Image:
    cv = Canvas(32, 64)

    # 1) Grounded 2-tone cool slate shadow under octagonal carved stone pedestal
    cv.ellipse_under(16, 60.1, 10.2, 2.1, C("kuro", 2))
    cv.ellipse_under(16, 59.8, 8.0, 1.6, C("kuro", 1))

    # 2) Carved Jiangnan Bluestone Drum Pedestal (`석고 좌대`, `x=8..23, y=49..61`)
    # Lower octagonal stone plinth (`x=8..23, y=56..61`)
    cv.rect(8, 56, 23, 60, C("stone", 0))
    cv.hline(9, 22, 56, C("stone", 6))
    cv.hline(9, 22, 57, C("stone", 5))
    for x in range(9, 23):
        if x in (9, 22):
            col = C("stone", 2)
        elif x < 15:
            col = C("stone", 4)
        elif x < 19:
            col = C("stone", 3)
        else:
            col = C("stone", 2)
        cv.p(x, 58, col)
        cv.p(x, 59, C("stone", 2) if x < 16 else C("stone", 1))
    # Warm lantern light cast on top bevel of bluestone plinth
    cv.p(10, 56, C("aka", 6))
    cv.p(21, 56, C("aka", 6))

    # Upper carved lotus-petal stone drum collar (`x=10..21, y=50..55`)
    cv.rect(10, 50, 21, 55, C("stone", 0))
    cv.hline(11, 20, 50, C("stone", 6))
    for y in range(51, 55):
        for x in range(11, 21):
            if (x - 11) % 3 == 0 and y in (52, 53):
                cv.p(x, y, C("kawara", 2))
            elif x < 15:
                cv.p(x, y, C("stone", 5) if y == 51 else C("stone", 4))
            elif x < 18:
                cv.p(x, y, C("stone", 3))
            else:
                cv.p(x, y, C("stone", 2))

    # Vermilion-lacquer side clamp struts (`주칠 동자주 까치발`, `x=11..13` & `x=18..20`, `y=43..51`)
    for sx, lit_c, sh_c in ((11, C("brick", 5), C("maple", 3)), (19, C("maple", 3), C("maple", 1))):
        for y in range(44, 51):
            cv.p(sx, y, C("maple", 0))
            cv.p(sx + 1, y, lit_c if y < 48 else sh_c)
            cv.p(sx + 2, y, C("maple", 0))
        cv.p(sx + 1, 43, C("cha", 6))

    # 3) Tall Carved Rosewood & Vermilion Central Post (`x=14..17, y=7..51`)
    for y in range(7, 51):
        cv.p(14, y, C("darkwood", 0))
        cv.p(17, y, C("darkwood", 0))
        if y in (16, 17, 30, 31, 42):
            # Gilded brass post rings
            cv.p(15, y, C("orange", 5) if y % 2 == 0 else C("cha", 7))
            cv.p(16, y, C("cha", 5))
        elif 18 <= y <= 29 or 32 <= y <= 41:
            # Glossy vermilion lacquer column sections (`주칠 기둥`)
            cv.p(15, y, C("brick", 5) if y % 4 != 0 else C("red", 4))
            cv.p(16, y, C("maple", 2))
        else:
            # Deep carved rosewood sections (`자단목`)
            cv.p(15, y, C("wood", 4))
            cv.p(16, y, C("darkwood", 2))

    # 4) Celadon-Tiled Post Spire Roof & Gilded Lotus Finial (`y=1..8`)
    cv.p(15, 1, C("orange", 5))
    cv.hline(15, 16, 2, C("cha", 7))
    cv.hline(14, 17, 3, C("cha", 5))
    # Mini upturned celadon roof cap (`x=11..20, y=4..7`)
    cv.hline(12, 19, 4, C("kawara", 1))
    cv.hline(11, 20, 5, C("kawara", 5))
    cv.p(10, 4, C("kawara", 6))
    cv.p(21, 4, C("kawara", 4))
    cv.hline(10, 21, 6, C("kawara", 3))
    cv.hline(11, 20, 7, C("darkwood", 0))

    # 5) Ornate Carved Rosewood & Vermilion Cloud-Scroll Crossbeam (`x=1..30, y=9..18`)
    # Upturned dragon/cloud scroll tips at `x=1..4` and `x=27..30`
    cv.p(1, 9, C("cha", 7))
    cv.p(2, 9, C("brick", 5))
    cv.p(2, 10, C("maple", 3))
    cv.p(30, 9, C("cha", 6))
    cv.p(29, 9, C("brick", 4))
    cv.p(29, 10, C("maple", 2))

    # Main horizontal cross-arm (`x=2..29, y=10..13`)
    cv.hline(2, 29, 10, C("darkwood", 0))
    for x in range(2, 30):
        if x in (6, 25):
            cv.p(x, 11, C("orange", 5))
            cv.p(x, 12, C("cha", 6))
        elif 14 <= x <= 17:
            cv.p(x, 11, C("cha", 7) if x == 15 else C("cha", 5))
            cv.p(x, 12, C("maple", 3))
        else:
            cv.p(x, 11, C("brick", 5) if x < 16 else C("brick", 4))
            cv.p(x, 12, C("darkwood", 3) if x < 16 else C("darkwood", 2))
    cv.hline(2, 29, 13, C("darkwood", 0))

    # Openwork carved wooden cloud spandrels (`운공 까치발`) bracing crossbeam to post (`y=13..18`)
    for dy, span in ((14, 5), (15, 4), (16, 3), (17, 2), (18, 1)):
        lx = 14 - span
        rx = 17 + span
        cv.hline(lx, 13, dy, C("wood", 4) if dy % 2 == 0 else C("darkwood", 2))
        cv.p(lx, dy, C("darkwood", 0))
        if span >= 3:
            # Openwork cutout window inside spandrel
            cv.p(12, dy, TRANSPARENT)
        cv.hline(18, rx, dy, C("darkwood", 3) if dy % 2 == 0 else C("darkwood", 1))
        cv.p(rx, dy, C("darkwood", 0))
        if span >= 3:
            cv.p(19, dy, TRANSPARENT)

    # 6) Twin Suspended Hexagonal Silk Palace Lanterns (`쌍육각 비단 궁등`, `cx=6` & `cx=25`)
    def draw_palace_lantern(cx: int) -> None:
        # Gilded brass suspension chain (`y=13..17`)
        cv.p(cx, 14, C("cha", 7))
        cv.p(cx, 15, C("cha", 5))
        cv.p(cx, 16, C("orange", 5))
        cv.hline(cx - 1, cx + 1, 17, C("cha", 6))

        # Flared 3/4 hexagonal ebony-and-celadon canopy (`x=cx-5..cx+5, y=18..21`)
        cv.hline(cx - 3, cx + 3, 18, C("darkwood", 0))
        cv.hline(cx - 4, cx + 4, 19, C("kawara", 4))
        cv.p(cx - 2, 19, C("kawara", 6))
        # Upturned palace eave horns (`cx-5, cx+5`)
        cv.p(cx - 5, 19, C("cha", 7))
        cv.p(cx + 5, 19, C("cha", 6))
        cv.hline(cx - 5, cx + 5, 20, C("kawara", 2))
        cv.hline(cx - 4, cx + 4, 21, C("darkwood", 0))
        # Tiny corner bead tassels hanging from canopy horns (`y=21..23`)
        for hx in (cx - 5, cx + 5):
            cv.p(hx, 21, C("orange", 4))
            cv.p(hx, 22, C("red", 4))
            cv.p(hx, 23, C("maple", 2))

        # Luminous hexagonal silk lantern body (`x=cx-4..cx+4, y=22..30`)
        # Divided into 3 visible 3/4 silk facets by slender carved rosewood ribs (`cx-2, cx+2`)
        for y in range(22, 31):
            for dx in range(-4, 5):
                px = cx + dx
                if abs(dx) == 4:
                    cv.p(px, y, C("darkwood", 1))
                elif abs(dx) == 2:
                    # Slender vertical rosewood rib between hexagonal silk panels
                    cv.p(px, y, C("darkwood", 3) if y in (25, 26) else C("darkwood", 2))
                elif abs(dx) == 3:
                    # Angled outer silk facets (warm amber-gold silk)
                    cv.p(px, y, C("orange", 4) if 24 <= y <= 28 else C("cha", 6))
                else:
                    # Wide central silk facet (`dx in -1, 0, 1`) with radiant candle core!
                    dist = abs(dx) + abs(y - 26) * 0.55
                    if dist < 1.1:
                        col = C("white", 6)
                    elif dist < 2.2:
                        col = C("orange", 5)
                    else:
                        col = C("aka", 7) if y < 29 else C("orange", 4)
                    cv.p(px, y, col)
        # Delicate painted crimson plum-blossom dot inside central silk panel (ZERO text!)
        cv.p(cx, 24, C("red", 3))
        cv.p(cx - 1, 25, C("pink", 3))

        # Lower carved rosewood gallery rim & gilded bottom cap (`y=31..33`)
        cv.hline(cx - 4, cx + 4, 31, C("darkwood", 0))
        cv.hline(cx - 3, cx + 3, 32, C("cha", 6))
        cv.hline(cx - 2, cx + 2, 33, C("darkwood", 1))

        # Celadon jade knot bead (`y=34`) + lush swaying crimson silk tassel (`유소`, `y=35..42`)
        cv.p(cx, 34, C("foliage", 5))
        cv.hline(cx - 1, cx + 1, 35, C("cha", 7))
        for ty in range(36, 42):
            cv.p(cx - 1, ty, C("red", 4) if ty < 40 else C("red", 3))
            cv.p(cx, ty, C("red", 3) if ty < 41 else C("maple", 2))
            cv.p(cx + 1, ty, C("maple", 2) if ty < 40 else TRANSPARENT)
        cv.p(cx, 42, C("maple", 1))

    draw_palace_lantern(6)
    draw_palace_lantern(25)

    return cv.to_image()


# ===========================================================================
# 5. mu-f18-prop-bamboo-waterwheel-mill.png (4x4 = 64x64px)
# ===========================================================================
def build_bamboo_waterwheel_mill() -> Image.Image:
    cv = Canvas(64, 64)

    # 1) Grounded 2-tone cool slate shadow under canal basin & right stone mortar
    cv.ellipse_under(27, 59.6, 25, 2.6, C("kuro", 2))
    cv.ellipse_under(54, 59.2, 8.5, 2.2, C("kuro", 2))
    cv.ellipse_under(27, 59.0, 22, 2.0, C("kuro", 1))

    # 2) Lower Bluestone Canal Race Basin (`청석 수로`, `x=3..49, y=44..59`)
    # Rear stone lip (`y=44..46`) + celadon stream interior (`y=47..54`) + front curb (`y=55..59`)
    cv.rect(3, 44, 49, 59, C("stone", 0))
    cv.hline(4, 48, 44, C("stone", 5))
    cv.hline(4, 48, 45, C("stone", 3))
    cv.hline(4, 48, 46, C("stone", 1))
    for y in range(47, 55):
        for x in range(5, 48):
            wave = (x + y * 3) % 7
            if wave == 0 and y in (49, 52):
                cv.p(x, y, C("glass", 6))
            elif y < 50:
                cv.p(x, y, C("teal", 3) if wave < 4 else C("teal", 2))
            else:
                cv.p(x, y, C("teal", 4) if wave < 3 else C("glass", 4))
    # Side stone cheeks (`x=3..5` & `x=47..49`)
    for y in range(45, 56):
        cv.p(4, y, C("stone", 4))
        cv.p(48, y, C("stone", 2))

    # Rear timber axle post standing behind the wheel (`x=27..30, y=25..46`)
    for y in range(25, 47):
        cv.p(27, y, C("darkwood", 0))
        cv.p(28, y, C("wood", 3))
        cv.p(29, y, C("darkwood", 2))
        cv.p(30, y, C("darkwood", 0))

    # 3) Turning 3/4 Bamboo & Cedar Waterwheel (`수차`)
    # Rear wheel center `(rcx=27.5, rcy=26.5)`, Front wheel center `(fcx=21.5, fcy=28.5)`, `rx=17.5, ry=19.5`
    rcx, rcy = 27.5, 26.5
    fcx, fcy = 21.5, 28.5
    wrx, wry = 17.5, 19.5

    # A) Rear wheel spokes & rear cedar/bamboo rim (shaded in 3/4 depth)
    for k in range(8):
        ang = math.radians(k * 45 + 15)
        sx = int(round(rcx + (wrx - 1.5) * math.cos(ang)))
        sy = int(round(rcy + (wry - 1.5) * math.sin(ang)))
        cv.line(int(rcx), int(rcy), sx, sy, C("darkwood", 2))

    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        for dr in (-1.0, -0.3, 0.4):
            px = int(round(rcx + (wrx + dr) * math.cos(rad)))
            py = int(round(rcy + (wry + dr) * math.sin(rad)))
            if py <= 54:
                cv.p(px, py, C("darkwood", 1) if abs(dr) > 0.6 else C("wood", 2))

    # B) 12 Angled Cedar Paddles & Green-Bamboo Water Buckets bridging rear & front rims!
    for b in range(12):
        deg = b * 30 + 8
        rad = math.radians(deg)
        fx = int(round(fcx + wrx * math.cos(rad)))
        fy = int(round(fcy + wry * math.sin(rad)))
        bx = int(round(rcx + wrx * math.cos(rad)))
        by = int(round(rcy + wry * math.sin(rad)))
        if fy > 54 and by > 54:
            continue
        # Cedar paddle slat + diagonal green-bamboo water tube (`청죽 물통`)
        cv.line(fx, min(54, fy), bx, min(54, by), C("floorwood", 3))
        cv.line(fx, min(54, fy - 1), bx, min(54, by - 1), C("midori", 5) if fy < 32 else C("midori", 3))
        cv.line(fx, min(54, fy + 1), bx, min(54, by + 1), C("darkwood", 1))
        # Rattan lashing knots at ends
        if fy <= 53:
            cv.p(fx + 1, fy, C("cha", 6))
        # Brimming celadon water & spilling droplets on ascending/cresting buckets (`deg in 260..360 or 0..55`)
        if deg >= 275 or deg <= 55:
            mx, my = (fx + bx) // 2, (fy + by) // 2
            cv.p(mx, my - 1, C("teal", 4))
            cv.p(mx + 1, my - 1, C("white", 6))

    # C) Heavy Timber Axle Shaft (`x=21..28, y=26..30`)
    cv.poly([(21, 27), (28, 25), (28, 28), (21, 30)], C("wood", 4))
    cv.line(21, 27, 28, 25, C("darkwood", 0))
    cv.line(21, 30, 28, 28, C("darkwood", 1))

    # D) Front Cedar Wheel Spokes (8 radial arms) & Double-Lashed Cedar/Bamboo Front Rim
    for k in range(8):
        ang = math.radians(k * 45 + 15)
        sx = int(round(fcx + (wrx - 1.5) * math.cos(ang)))
        sy = int(round(fcy + (wry - 1.5) * math.sin(ang)))
        cv.line(int(fcx), int(fcy), sx, min(54, sy), C("floorwood", 4))
        cv.line(int(fcx) + 1, int(fcy), sx + 1, min(54, sy), C("wood", 1))

    for deg in range(0, 360, 1):
        rad = math.radians(deg)
        c_ang, s_ang = math.cos(rad), math.sin(rad)
        for dr in (-1.4, -0.7, 0.0, 0.7, 1.3):
            px = int(round(fcx + (wrx + dr) * c_ang))
            py = int(round(fcy + (wry + dr) * s_ang))
            if py > 54:
                continue
            if abs(dr) >= 1.2:
                cv.p(px, py, C("darkwood", 0))
            elif dr > 0.3:
                # Outer lashed green-bamboo hoop
                cv.p(px, py, C("midori", 5) if (c_ang + s_ang) < 0.2 else C("midori", 3))
            else:
                # Seasoned cedar structural rim (`윗쪽/왼쪽 밝음`)
                cv.p(px, py, C("floorwood", 5) if (c_ang + s_ang) < -0.2 else C("floorwood", 3))
        # Rattan cross-ties every 30 degrees on rim
        if deg % 30 == 8:
            tx = int(round(fcx + wrx * c_ang))
            ty = int(round(fcy + wry * s_ang))
            if ty <= 53:
                cv.rect(tx - 1, ty - 1, tx, ty, C("cha", 6))

    # Iron-banded front wheel hub (`cx=21.5, cy=28.5`)
    cv.disc(21.5, 28.5, 3.2, C("steel", 0))
    cv.disc(21.5, 28.5, 2.2, C("steel", 4))
    cv.p(21, 28, C("white", 6))
    cv.p(22, 29, C("cha", 6))

    # Whitewater churning foam where lower wheel rim dips into canal (`x=12..34, y=51..54`)
    for fx_w in range(13, 34):
        if hnoise(fx_w, 53, 61) > 95:
            cv.p(fx_w, 53, C("white", 6) if fx_w % 2 == 0 else C("glass", 6))
            cv.p(fx_w, 54, C("teal", 5))
    # Re-draw front stone canal curb wall (`y=55..59`) in front of submerged wheel bottom!
    cv.hline(4, 48, 55, C("stone", 6))
    for y in range(56, 59):
        for x in range(4, 49):
            if (x - 4) % 9 == 0:
                cv.p(x, y, C("stone", 1))
            elif y == 56:
                cv.p(x, y, C("stone", 4))
            else:
                cv.p(x, y, C("stone", 2) if x > 28 else C("stone", 3))
    # Wet emerald moss patches on canal curb
    for mx, my in ((9, 56), (10, 57), (26, 57), (27, 57), (41, 56)):
        cv.p(mx, my, C("moss", 3))
        cv.p(mx + 1, my, C("moss", 2))

    # 4) Foreground A-Frame Cedar Axle Trestle (`수차 전면 목가대`, straddling front curb `y=28..60`)
    for side, foot_x in ((-1, 13), (1, 28)):
        for step in range(31):
            ty = 29 + step
            tx = int(round(21.5 + (foot_x - 21.5) * (step / 30.0)))
            cv.p(tx - 1, ty, C("darkwood", 0))
            cv.p(tx, ty, C("floorwood", 4) if side < 0 else C("wood", 4))
            cv.p(tx + 1, ty, C("wood", 2))
            cv.p(tx + 2, ty, C("darkwood", 0))
        # Stone plinth block under front trestle foot
        cv.rect(foot_x - 2, 58, foot_x + 3, 60, C("stone", 0))
        cv.hline(foot_x - 1, foot_x + 2, 58, C("stone", 5))
        cv.hline(foot_x - 1, foot_x + 2, 59, C("stone", 3))
    # Trestle cross-brace & forged-iron axle journal block (`y=41..43` & `y=27..30`)
    cv.hline(16, 26, 41, C("darkwood", 0))
    cv.hline(16, 26, 42, C("floorwood", 3))
    cv.hline(16, 26, 43, C("darkwood", 0))
    cv.rect(19, 27, 24, 30, C("steel", 1))
    cv.hline(20, 23, 27, C("steel", 5))

    # 5) Elevated Green-Bamboo Flume Trough (`청죽 도수관 홈통`, `x=36..61, y=20..59`)
    # Bamboo trestle stilts supporting the flume (`x=42` & `x=54`, `y=28..56`)
    for bx_post, y_end in ((42, 45), (53, 49)):
        for y in range(27, y_end):
            cv.p(bx_post, y, C("midori", 1))
            cv.p(bx_post + 1, y, C("midori", 6) if y % 5 == 0 else C("midori", 4))
            cv.p(bx_post + 2, y, C("midori", 2))

    # Cedar & bamboo catch-hopper box (`x=36..46, y=20..27`) catching water from wheel top-right
    cv.rect(36, 20, 46, 27, C("darkwood", 0))
    cv.rect(37, 21, 45, 23, C("teal", 4))
    cv.hline(38, 44, 22, C("white", 6))
    for y in range(24, 27):
        for x in range(37, 46):
            cv.p(x, y, C("floorwood", 4) if y == 24 else C("wood", 3))
    cv.vline(40, 24, 26, C("cha", 6))

    # Cascading arcs of celadon stream water splashing from upper wheel buckets into hopper (`x=33..43, y=13..23`)
    splash_pts = [
        (34, 14), (35, 14), (36, 15), (37, 16), (38, 18), (39, 20), (40, 21),
        (37, 19), (38, 20), (39, 21), (41, 19), (42, 21),
    ]
    for sx, sy in splash_pts:
        cv.p(sx, sy, C("white", 6) if (sx + sy) % 2 == 0 else C("teal", 4))
        cv.p(sx, sy + 1, C("glass", 5))
    # Airborne water droplets sparkling around crest
    for dx_p, dy_p in ((33, 12), (38, 14), (42, 17), (35, 22), (44, 19)):
        cv.p(dx_p, dy_p, C("glass", 6))

    # Sloping split green-bamboo flume trough (`x=45..59, y=23..32`) brimming with celadon water
    for x in range(45, 60):
        fy = 23 + (x - 45) // 3
        is_node = (x - 45) % 5 == 0
        cv.p(x, fy, C("midori", 1))
        cv.p(x, fy + 1, C("white", 6) if x % 3 == 0 else C("teal", 4))
        cv.p(x, fy + 2, C("teal", 3))
        cv.p(x, fy + 3, C("midori", 6) if is_node else C("midori", 5))
        cv.p(x, fy + 4, C("midori", 4) if is_node else C("midori", 3))
        cv.p(x, fy + 5, C("midori", 0))

    # Carved bluestone catch-mortar basin at bottom-right (`x=49..61, y=48..59`) + vertical celadon waterfall!
    cv.ellipse(55, 57, 6.2, 2.5, C("stone", 0))
    cv.rect(49, 50, 61, 57, C("stone", 0))
    for y in range(51, 57):
        for x in range(50, 61):
            cv.p(x, y, C("stone", 4) if x < 55 else (C("stone", 3) if x < 58 else C("stone", 2)))
    cv.ellipse(55, 50, 6.0, 2.5, C("stone", 5))
    cv.ellipse(55, 50, 4.6, 1.6, C("teal", 3))
    # Vertical celadon stream waterfall pouring from flume spout (`x=56..59, y=31..50`) + splash foam!
    for wy in range(31, 51):
        cv.p(57, wy, C("white", 6) if wy % 3 != 0 else C("glass", 6))
        cv.p(58, wy, C("teal", 4) if wy % 2 == 0 else C("glass", 5))
        if wy % 4 == 0:
            cv.p(56, wy, C("glass", 5))
    cv.hline(54, 59, 50, C("white", 6))
    cv.p(53, 49, C("glass", 6))
    cv.p(60, 49, C("white", 6))

    return cv.to_image()


# ===========================================================================
# 6. mu-f18-prop-courtyard-lotus-vat.png (3x3 = 48x48px)
# ===========================================================================
def build_courtyard_lotus_vat() -> Image.Image:
    cv = Canvas(48, 48)

    # 1) Grounded 2-tone cool slate shadow under carved stone plinth & bulbous porcelain belly
    cv.ellipse_under(24, 43.5, 17.5, 3.2, C("kuro", 2))
    cv.ellipse_under(24, 43.0, 14.5, 2.3, C("kuro", 1))

    # 2) Carved Bluestone Cloud-Foot Plinth (`청석 구름발 좌대`, `cx=24, y=38..45`)
    cv.ellipse(24, 41.5, 13.5, 3.0, C("stone", 0))
    cv.ellipse(24, 40.8, 12.8, 2.3, C("stone", 3))
    cv.ellipse(24, 40.2, 12.2, 1.8, C("stone", 5))
    # Three carved scroll cloud-feet (`x=11..14`, `x=22..26`, `x=33..36`)
    for fx in (11, 22, 33):
        fw = 4 if fx == 22 else 3
        cv.rect(fx, 41, fx + fw, 44, C("stone", 0))
        cv.hline(fx + 1, fx + fw - 1, 41, C("stone", 5))
        cv.hline(fx + 1, fx + fw - 1, 42, C("stone", 3))
        cv.hline(fx + 1, fx + fw - 1, 43, C("stone", 1))

    # 3) Large Bulbous Glazed Blue-and-White Porcelain Belly (`청화백자 수조 몸통`, `y=18..41`)
    # Smooth Ming courtyard dragon-vat profile: wide shoulder `rx=18.5` at `y=25`, tapering to `rx=12.0` at `y=40`
    for y in range(18, 41):
        if y < 25:
            t = (y - 18) / 7.0
            rx = 17.5 + 1.2 * math.sin(t * math.pi * 0.65)
        else:
            t = (y - 25) / 15.0
            rx = 18.7 - 6.7 * (t ** 1.35)
        x_min = int(math.ceil(24.0 - rx))
        x_max = int(math.floor(24.0 + rx))
        for x in range(x_min, x_max + 1):
            nx = (x - 24.0) / max(1.0, rx)
            # Soft cobalt-indigo material contour (`blue[0]`/`navy[0]`, ZERO pure black!)
            if x in (x_min, x_max) or y == 40:
                cv.p(x, y, C("navy", 0) if nx >= 0 else C("blue", 1))
                continue

            # Determine base lustrous porcelain white glaze shade across 3D cylinder
            if -0.68 <= nx <= -0.36 and 23 <= y <= 35:
                porcelain_idx = 6  # High-gloss vertical glaze reflection!
            elif nx < -0.15:
                porcelain_idx = 6 if y < 29 else 5
            elif nx < 0.35:
                porcelain_idx = 5 if y < 32 else 4
            elif nx < 0.72:
                porcelain_idx = 3
            else:
                porcelain_idx = 2

            # Hand-painted Cobalt Underglaze Motifs (`청화 코발트 당초·연판·파도문`)
            # Foreshortened horizontal angle `theta` wraps motifs naturally around the curved belly!
            theta = math.asin(max(-0.98, min(0.98, nx)))
            u = int(round((theta + 1.57) * 11.5))
            is_cobalt = False
            is_deep_cobalt = False

            if y in (24, 25):
                # Upper shoulder ruyi lotus-lappet collar band (`연판문`)
                if y == 24 and u % 3 != 0:
                    is_cobalt = True
                elif y == 25 and u % 4 in (1, 2):
                    is_deep_cobalt = True
            elif 27 <= y <= 35:
                # Central scrolling peony-vine & auspicious cloud wave (`보상당초문`)
                vy = y - 27
                vine_wave = int(round(3.8 + 2.6 * math.sin(theta * 3.0)))
                if abs(vy - vine_wave) <= 0:
                    is_deep_cobalt = True
                elif abs(vy - vine_wave) == 1 and (u + vy) % 2 == 0:
                    is_cobalt = True
                # Cobalt peony medallions at 3 intervals around the belly
                for m_th in (-0.75, 0.08, 0.85):
                    md = math.hypot((theta - m_th) * 9.5, (vy - 4.0) * 0.95)
                    if md <= 1.5:
                        is_deep_cobalt = True
                    elif md <= 2.4 and (u + y) % 2 == 0:
                        is_cobalt = True
            elif y in (37, 38, 39):
                # Lower foot upright wave/key-fret border (`해수파도문`)
                if y == 37 or (y == 38 and u % 2 == 0) or (y == 39 and u % 3 != 1):
                    is_cobalt = True

            # Shade cobalt blue accurately alongside the white porcelain cylinder lighting!
            if is_deep_cobalt:
                col = C("blue", 3) if nx < -0.1 else (C("blue", 2) if nx < 0.45 else C("navy", 1))
            elif is_cobalt:
                col = C("blue", 5) if nx < -0.25 else (C("blue", 4) if nx < 0.35 else C("blue", 2))
            else:
                if porcelain_idx >= 4:
                    col = C("white", porcelain_idx)
                else:
                    col = C("coolwhite", porcelain_idx)
            cv.p(x, y, col)

    # Twin molded cobalt-porcelain beast-mask ring handles on left & right shoulders (`x=4..6` & `x=41..43, y=26..32`)
    for hx, is_left in ((5, True), (42, False)):
        cv.rect(hx - 1, 26, hx + 1, 29, C("blue", 2) if is_left else C("navy", 1))
        cv.p(hx, 27, C("white", 6) if is_left else C("coolwhite", 4))
        # Hanging brass/cobalt ring
        cv.vline(hx - (1 if is_left else -1), 29, 32, C("cha", 6) if is_left else C("cha", 4))
        cv.p(hx, 32, C("cha", 5))

    # 4) Generous 3/4 Glazed Porcelain Rolled Rim & Celadon Water Pool (`cx=24, cy=18.5, rx=18.2, ry=6.2`)
    for y in range(12, 26):
        for x in range(5, 44):
            d = math.hypot((x - 24.0) / 18.2, (y - 18.5) / 6.2)
            if d > 1.04:
                continue
            if d > 0.94:
                cv.p(x, y, C("blue", 1) if y >= 19 else C("blue", 2))
            elif d > 0.77:
                # Thick rolled white porcelain lip with delicate cobalt inner ticks
                if (x + y) % 5 == 0 and d < 0.87:
                    cv.p(x, y, C("blue", 4))
                else:
                    cv.p(x, y, C("white", 6) if (x < 28 and y < 21) else C("coolwhite", 4))
            else:
                # Limpid celadon-emerald water pool inside the vat!
                depth = d
                if y < 16:
                    # Inner shadow just beneath north porcelain lip
                    cv.p(x, y, C("teal", 1) if depth > 0.55 else C("teal", 2))
                elif (x + y * 2) % 9 == 0:
                    cv.p(x, y, C("glass", 5))
                else:
                    cv.p(x, y, C("teal", 3) if x < 26 else C("teal", 2))

    # 5) Two Golden & Red-White Koi Swimming in the Celadon Water (`황금·홍백 비단잉어`)
    # Primary golden-vermilion koi with plump head, pectoral fins & V-tail (`x=21..30, y=18..21`)
    koi1 = [
        (22, 19, C("orange", 5)), (23, 19, C("orange", 5)), (23, 20, C("orange", 4)),
        (24, 19, C("white", 6)),  (24, 20, C("red", 4)),    (24, 18, C("orange", 4)),
        (25, 19, C("red", 4)),    (25, 20, C("orange", 5)), (26, 20, C("orange", 5)),
        (27, 20, C("orange", 4)), (28, 19, C("white", 6)),  (29, 18, C("orange", 5)),
        (29, 20, C("red", 4)),
    ]
    for kx, ky, kc in koi1:
        cv.p(kx, ky, kc)
    # Concentric water ripple around koi nose (`x=20..21, y=18..20`)
    cv.p(20, 19, C("white", 6))
    cv.p(21, 18, C("glass", 6))
    cv.p(21, 20, C("glass", 6))
    # Secondary small golden koi on left-center (`x=15..19, y=19..20`)
    cv.p(15, 20, C("orange", 5))
    cv.p(16, 20, C("orange", 5))
    cv.p(17, 20, C("orange", 4))
    cv.p(18, 19, C("white", 6))

    # 6) Broad Emerald Lotus Pads (`비취 연잎`) & Blooming Pink Lotus Flowers (`만개한 연분홍 연꽃`)
    def draw_lotus_pad(cx: float, cy: float, rx: float, ry: float, notch_dx: int) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d = math.hypot(nx, ny)
                if d > 1.0:
                    continue
                # Classic V-notch cleft on one side of the lotus leaf
                if notch_dx < 0 and nx < -0.25 and abs(ny) < 0.28:
                    continue
                if notch_dx > 0 and nx > 0.25 and abs(ny) < 0.28:
                    continue
                if d > 0.84:
                    cv.p(x, y, C("foliage", 1) if ny > 0 else C("green", 2))
                elif abs(nx) < 0.16 and abs(ny) < 0.22:
                    # Silver dewdrop pearl resting in leaf center!
                    cv.p(x, y, C("white", 6))
                elif (int(round(math.atan2(ny, nx) * 4.0))) % 2 == 0 and d > 0.42:
                    cv.p(x, y, C("green", 4) if nx + ny < 0.2 else C("green", 3))
                else:
                    cv.p(x, y, C("foliage", 4) if nx + ny < 0 else C("foliage", 3))

    # Floating water-surface lotus pads (`left`, `right`, `rear-center`)
    draw_lotus_pad(13.0, 17.0, 5.2, 2.5, notch_dx=-1)
    draw_lotus_pad(34.5, 17.5, 5.0, 2.4, notch_dx=1)
    draw_lotus_pad(24.0, 15.0, 4.5, 2.0, notch_dx=0)

    # Aerial stems rising from the water (`x=18, 28, 36`)
    for sx, y_top, y_bot in ((18, 9, 16), (28, 8, 16), (36, 10, 17)):
        for sy in range(y_top, y_bot + 1):
            cv.p(sx, sy, C("foliage", 2))
            cv.p(sx - 1, sy, C("green", 3) if sy < y_bot - 1 else C("foliage", 1))

    # Raised umbrella aerial lotus leaf (`하엽`, `cx=18, cy=9`)
    draw_lotus_pad(18.0, 8.5, 5.8, 2.8, notch_dx=-1)

    # Helper to sculpt a multi-petal pink lotus blossom (`연분홍 연꽃`)
    def draw_pink_lotus(cx: int, cy: int, large: bool) -> None:
        if large:
            # Outer dark rose-crimson petal contour & lower sepal cup
            cv.ellipse(cx, cy + 1, 5.8, 3.2, C("pink", 1))
            cv.hline(cx - 3, cx + 3, cy + 4, C("green", 2))
            # Outer & mid spread petals (`pink[3..5]`)
            petal_offsets = [(-5, 1, 3), (5, 1, 3), (-4, -1, 4), (4, -1, 3), (-2, -2, 5), (2, -2, 4), (0, -3, 5)]
            for dx, dy, shade in petal_offsets:
                cv.disc(cx + dx, cy + dy, 1.6, C("pink", shade))
                cv.p(cx + dx, cy + dy - 1, C("white", 6) if shade >= 4 else C("pink", 5))
            # Front cupped petals (`cy + 1 .. cy + 3`)
            for dx in range(-4, 5):
                cv.p(cx + dx, cy + 2, C("pink", 4) if abs(dx) % 2 == 0 else C("pink", 3))
                if abs(dx) <= 2:
                    cv.p(cx + dx, cy + 1, C("pink", 5))
            # Golden lotus seed-pod & stamen crown in heart (`연밥/수술`)
            cv.hline(cx - 1, cx + 1, cy, C("orange", 5))
            cv.p(cx, cy - 1, C("cha", 7))
            cv.p(cx, cy, C("orange", 4))
        else:
            cv.ellipse(cx, cy + 0.5, 4.0, 2.3, C("pink", 1))
            for dx, dy, shade in ((-3, 0, 4), (3, 0, 3), (-1, -1, 5), (1, -1, 4), (0, 1, 5)):
                cv.disc(cx + dx, cy + dy, 1.2, C("pink", shade))
            cv.p(cx - 1, cy - 2, C("white", 6))
            cv.p(cx + 1, cy - 2, C("pink", 5))
            cv.hline(cx - 1, cx, cy, C("orange", 5))

    # Grand Open Pink Lotus at `(28, 7)` + Low Floating Pink Lotus at `(12, 13)`
    draw_pink_lotus(28, 6, large=True)
    draw_pink_lotus(12, 13, large=False)

    # Upright Pointed Pink Lotus Bud (`연꽃 봉오리`) at `(36, 8)`
    cv.p(36, 5, C("white", 6))
    cv.hline(35, 37, 6, C("pink", 5))
    cv.hline(35, 37, 7, C("pink", 4))
    cv.p(35, 7, C("pink", 5))
    cv.hline(35, 37, 8, C("pink", 3))
    cv.hline(35, 37, 9, C("pink", 2))
    cv.hline(35, 37, 10, C("green", 3))
    cv.p(36, 10, C("green", 4))

    return cv.to_image()


# ===========================================================================
# Metadata & Verification Runner
# ===========================================================================
METADATA_F51: list[dict] = [
    {
        "id": "mu-f18-prop-plum-blossom-poles",
        "name": "경공 수련 구궁 매화장 기둥진",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": [
            "murim-wuxia",
            "prop",
            "training",
            "plum-blossom-poles",
            "qinggong",
            "martial-arts",
            "courtyard",
        ],
        "description": "음각 매화 문양을 새긴 강남 청석 연무대 위로 무쇠 테와 삼줄을 감은 고저차 삼나무 기둥 아홉 본이 입체적으로 솟아오른 무림 경공 수련용 매화장",
    },
    {
        "id": "mu-f18-prop-archery-straw-targets",
        "name": "문파 궁술 수련 짚단 과녁과 각궁 거치대",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": [
            "murim-wuxia",
            "prop",
            "archery",
            "target",
            "bow-rack",
            "quiver",
            "training",
        ],
        "description": "주칠 삼각 거치대 위에 올린 두툼한 짚단 동심원 과녁 한 쌍에 깃털 죽시가 명중해 꽂혀 있고 옆에 자단목 각궁 거치대와 청죽 화살통을 갖춘 궁술 수련장 소품",
    },
    {
        "id": "mu-f18-prop-stone-lock-weights",
        "name": "외공 근력 단련 청석 석쇄와 무쇠 역기",
        "type": "prop",
        "w": 3,
        "h": 2,
        "tags": [
            "murim-wuxia",
            "prop",
            "stone-lock",
            "weights",
            "barbell",
            "strength",
            "training",
        ],
        "description": "비단 테두리 연무장 멍석 위에 대·중·소 3단 크기로 깎은 청석 석쇄와 송진가루 백자 사발, 자단 거치대에 얹힌 무쇠 원반 석담 역기를 함께 배치한 외공 단련 기구",
    },
    {
        "id": "mu-f18-prop-palace-lantern-post",
        "name": "자단 주칠 쌍육각 비단 궁등 가로등주",
        "type": "prop",
        "w": 2,
        "h": 4,
        "tags": [
            "murim-wuxia",
            "prop",
            "lantern",
            "palace-lantern",
            "streetlamp",
            "silk",
            "glow",
        ],
        "description": "연꽃 조각 청석 좌대와 청기와 소첨 지붕을 얹은 자단·주칠 기둥 양옆 운문 가로보에 진홍 비단 유소가 달린 쌍육각 비단 궁등을 매달아 은은한 등불을 밝히는 강호 가로등주",
    },
    {
        "id": "mu-f18-prop-bamboo-waterwheel-mill",
        "name": "강남 청죽 수차와 도수관 물확",
        "type": "prop",
        "w": 4,
        "h": 4,
        "tags": [
            "murim-wuxia",
            "prop",
            "waterwheel",
            "bamboo",
            "canal",
            "jiangnan",
            "water",
        ],
        "description": "청자빛 강남 수로 위에서 힘차게 돌며 청죽 물통으로 퍼 올린 맑은 시냇물을 고가 반원 대나무 홈통을 따라 청석 물확으로 쏟아내는 대형 삼나무·청죽 수차",
    },
    {
        "id": "mu-f18-prop-courtyard-lotus-vat",
        "name": "만개한 연꽃과 비단잉어 청화백자 대수조",
        "type": "prop",
        "w": 3,
        "h": 3,
        "tags": [
            "murim-wuxia",
            "prop",
            "porcelain",
            "lotus",
            "koi",
            "vat",
            "courtyard",
        ],
        "description": "구름발 청석 받침대 위에 코발트 보상당초문을 정교하게 그려 구운 대형 청화백자 수조 안으로 맑은 물속 황금 비단잉어가 노닐고 비취 연잎과 연분홍 연꽃이 피어난 중정 수조",
    },
]

BUILDERS: list[tuple[str, Callable[[], Image.Image], tuple[int, int]]] = [
    ("mu-f18-prop-plum-blossom-poles.png", build_plum_blossom_poles, (64, 48)),
    ("mu-f18-prop-archery-straw-targets.png", build_archery_straw_targets, (64, 48)),
    ("mu-f18-prop-stone-lock-weights.png", build_stone_lock_weights, (48, 32)),
    ("mu-f18-prop-palace-lantern-post.png", build_palace_lantern_post, (32, 64)),
    ("mu-f18-prop-bamboo-waterwheel-mill.png", build_bamboo_waterwheel_mill, (64, 64)),
    ("mu-f18-prop-courtyard-lotus-vat.png", build_courtyard_lotus_vat, (48, 48)),
]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_PIECES_DIR)
    ap.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    ap.add_argument("--preview-4x-dir", type=Path, default=None)
    args = ap.parse_args(argv)

    allowed = load_palette(PALETTE_PATH)
    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f51_mu_props_b_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            img = builder()
            if img.size != expected_size:
                raise AssertionError(f"{filename}: got {img.size}, expected {expected_size}")
            stage_path = stage_dir / filename
            img.save(stage_path, format="PNG")
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:44s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations != 0
                or rep.alpha_violations != 0
                or rep.pure_black_pixels != 0
            ):
                all_ok = False
            else:
                staged.append(stage_path)

        if not all_ok:
            return 1

        for sp in staged:
            dest = out_dir / sp.name
            shutil.copy2(sp, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                    im4.save(args.preview_4x_dir / sp.name, format="PNG")

    meta_out = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(json.dumps(METADATA_F51, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[META] Wrote {len(METADATA_F51)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
