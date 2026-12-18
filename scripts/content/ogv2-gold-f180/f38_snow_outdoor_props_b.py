#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F38) — Snow-North Outdoor Village, Expedition & Defense Props B.

Handcrafted strict 3/4 top-down RPG pixel-art generator locked 100% to
`harness/object-gen-v2/palettes/snow-north.json` (`pv=0, av=0, #000000=0`).
Enforces crisp pure icy snow (`white` + `coolwhite` ONLY — ZERO yellow cast!),
material-specific `ramp[0]` soft contours, generous 3/4 top planes, grounded
2-tone cool slate shadows, and zero text/letters anywhere.

Produces 6 sprites:
  1. sn-f18-prop-viking-shield-weapon-rack.png (4x2 = 64x32px, type: "prop")
  2. sn-f18-prop-fjord-harbor-winch-crane.png  (4x4 = 64x64px, type: "prop")
  3. sn-f18-prop-snow-street-lantern.png       (2x4 = 32x64px, type: "prop")
  4. sn-f18-prop-ski-snowshoe-rack.png         (3x3 = 48x48px, type: "prop")
  5. sn-f18-prop-ice-sculpted-wolf-statue.png  (3x4 = 48x64px, type: "prop")
  6. sn-f18-prop-expedition-canvas-tent.png    (4x3 = 64x48px, type: "prop")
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "meta_f38.json"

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


def draw_snow_cushion(
    cv: Canvas, x0: int, x1: int, y_top: int, thickness: int = 3, seed: int = 7
) -> None:
    """Crisp pure blue-white Nordic snow cap (strictly white/coolwhite — ZERO yellow!)."""
    for x in range(x0, x1 + 1):
        edge_fade = 1 if (x <= x0 + 1 or x >= x1 - 1) else 0
        wave = 1 if (hnoise(x // 3, y_top, seed) > 175 and x0 + 2 < x < x1 - 2) else 0
        th = max(2, thickness - edge_fade + wave)
        for dy in range(th):
            py = y_top + dy
            if dy == 0:
                if x in (x0, x1):
                    col = C("coolwhite", 2)
                else:
                    col = C("coolwhite", 4) if (x - x0) > (x1 - x0) * 0.65 else C("white", 6)
            elif dy == 1 and th >= 3:
                col = C("white", 6) if (x - x0) < (x1 - x0) * 0.6 else C("white", 5)
            elif dy < th - 1:
                col = C("white", 5) if hnoise(x, py, seed + 3) > 95 else C("coolwhite", 4)
            else:
                col = C("coolwhite", 2) if (x + py) % 3 == 0 else C("coolwhite", 3)
            cv.p(x, py, col)
    cv.p(x0, y_top + max(1, thickness - 1), C("coolwhite", 1))
    cv.p(x1, y_top + max(1, thickness - 1), C("coolwhite", 1))


def draw_snow_mound(cv: Canvas, cx: int, y_base: int, rx: int, ry: int, seed: int = 11) -> None:
    """Grounded pure white snowdrift mound with cool blue-slate base & crisp rim."""
    for dy in range(-ry, 2):
        py = y_base + dy
        t = abs(dy) / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - t * t * 0.88))))
        for dx in range(-span, span + 1):
            px = cx + dx
            if dy == 1:
                cv.p(px, py, C("coolwhite", 0) if abs(dx) < span else C("kuro", 2))
            elif dy == 0:
                cv.p(px, py, C("coolwhite", 2) if dx <= 0 else C("coolwhite", 1))
            elif dy == -ry or abs(dx) == span:
                # Subtle cool-ice rim so snowdrifts pop cleanly even against white sheets
                cv.p(px, py, C("coolwhite", 3) if dx <= 0 else C("coolwhite", 2))
            else:
                if dx < -span // 3:
                    cv.p(px, py, C("white", 6) if hnoise(px, py, seed) > 80 else C("white", 5))
                elif dx <= span // 3:
                    cv.p(px, py, C("white", 6) if dy == -ry + 1 else C("coolwhite", 4))
                else:
                    cv.p(px, py, C("coolwhite", 3) if dy < -1 else C("coolwhite", 2))


# ===========================================================================
# 1. sn-f18-prop-viking-shield-weapon-rack.png (4x2 = 64x32px)
# ===========================================================================
def build_viking_shield_weapon_rack() -> Image.Image:
    cv = Canvas(64, 32)

    # 1) Grounded 2-tone cool slate shadow & snow tufts under A-frame skids
    cv.ellipse_under(32, 29, 29, 2.4, C("kuro", 2))
    cv.ellipse_under(31, 28, 25, 1.8, C("kuro", 1))
    draw_snow_mound(cv, 8, 29, 5, 2, seed=21)
    draw_snow_mound(cv, 55, 29, 5, 2, seed=22)

    # 2) Rear receding A-frame legs & diagonal cross-braces (3/4 depth behind weapons)
    for lx in (9, 53):
        for y in range(9, 28):
            shift = (y - 9) // 6
            bx = lx - 2 + shift if lx < 32 else lx + 2 - shift
            cv.p(bx - 1, y, C("darkwood", 0))
            cv.p(bx, y, C("darkwood", 2))
            cv.p(bx + 1, y, C("darkwood", 1))
    # Rear stabilizer rail
    cv.hline(8, 55, 22, C("darkwood", 0))
    cv.hline(8, 55, 23, C("darkwood", 2))
    cv.hline(8, 55, 24, C("darkwood", 0))

    # 3) Upright Iron-Tipped Viking Spears (standing in slotted base behind shields)
    spear_specs = [
        (10, 1, "leaf", True),
        (25, 0, "winged", False),
        (39, 1, "leaf", True),
        (53, 2, "winged", False),
    ]
    for sx, tip_y, style, has_tassel in spear_specs:
        # Ash spear shaft (visible from socket down to lower foot trough)
        for y in range(tip_y + 7, 27):
            cv.p(sx - 1, y, C("wood", 0))
            cv.p(sx, y, C("floorwood", 4) if y % 5 != 0 else C("floorwood", 3))
            cv.p(sx + 1, y, C("wood", 2))
        # Iron socket ferrule
        cv.rect(sx - 1, tip_y + 5, sx + 1, tip_y + 7, C("steel", 2))
        cv.p(sx, tip_y + 6, C("steel", 5))
        # Forged steel spearhead
        cv.p(sx, tip_y, C("steel", 5))
        cv.hline(sx - 1, sx + 1, tip_y + 1, C("steel", 4))
        cv.p(sx, tip_y + 1, C("white", 6))
        for dy in (2, 3, 4):
            py = tip_y + dy
            cv.p(sx - 2, py, C("steel", 0))
            cv.p(sx - 1, py, C("steel", 5) if dy < 4 else C("steel", 4))
            cv.p(sx, py, C("white", 5) if dy == 2 else C("steel", 6))
            cv.p(sx + 1, py, C("steel", 2))
            cv.p(sx + 2, py, C("steel", 0))
        if style == "winged":
            # Boar-spear cross-lugs at socket base
            cv.hline(sx - 3, sx + 3, tip_y + 5, C("steel", 0))
            cv.p(sx - 2, tip_y + 5, C("steel", 5))
            cv.p(sx + 2, tip_y + 5, C("steel", 3))
        if has_tassel:
            # Crimson wool battle-tassel fluttering beside socket
            cv.p(sx + 2, tip_y + 6, C("red", 4))
            cv.p(sx + 3, tip_y + 7, C("red", 3))
            cv.p(sx + 2, tip_y + 7, C("red", 2))
            cv.p(sx + 3, tip_y + 8, C("red", 1))

    # 4) Main 3/4 Spruce Rack Frame: Lower Foot Trough, Middle Notched Rail & Snow-Capped Top Beam
    # Lower 3/4 slotted spruce trough (y=24..28)
    cv.hline(4, 59, 24, C("darkwood", 0))
    for x in range(5, 59):
        cv.p(x, 25, C("wood", 5) if hnoise(x, 25, 3) > 80 else C("wood", 4))
        cv.p(x, 26, C("darkwood", 1) if x % 6 in (2, 3) else C("wood", 3))
        cv.p(x, 27, C("wood", 2) if (x + 1) % 7 != 0 else C("wood", 1))
    cv.hline(4, 59, 28, C("darkwood", 0))
    cv.vline(4, 24, 28, C("darkwood", 0))
    cv.vline(59, 24, 28, C("darkwood", 0))
    # Trough snow patches on corners
    cv.hline(5, 11, 25, C("white", 5))
    cv.hline(52, 58, 25, C("coolwhite", 4))

    # Front A-frame timber uprights (x=6..8 and x=55..57) + iron corner gussets
    for ux in (6, 55):
        for y in range(8, 29):
            cv.p(ux, y, C("darkwood", 0))
            cv.p(ux + 1, y, C("wood", 4) if y < 22 else C("wood", 3))
            cv.p(ux + 2, y, C("wood", 2))
            cv.p(ux + 3, y, C("darkwood", 0))
        # Skid foot protruding forward at bottom (y=28..30)
        cv.rect(ux - 1, 28, ux + 4, 30, C("darkwood", 0))
        cv.hline(ux, ux + 3, 28, C("wood", 4))
        cv.hline(ux, ux + 3, 29, C("wood", 2))
        # Riveted forged-iron gusset brackets
        for gy in (11, 25):
            cv.rect(ux, gy, ux + 3, gy + 1, C("steel", 1))
            cv.p(ux + 1, gy, C("steel", 5))
            cv.p(ux + 2, gy + 1, C("steel", 3))

    # Middle weapon cross-rail (y=14..16)
    cv.hline(6, 57, 14, C("darkwood", 0))
    for x in range(7, 57):
        cv.p(x, 15, C("wood", 4) if x % 4 != 0 else C("wood", 5))
        cv.p(x, 16, C("wood", 2))
    cv.hline(6, 57, 17, C("darkwood", 0))

    # Broad 3/4 sloped spruce weather-hood beam (y=7..11) + pure snow cushion
    cv.hline(4, 59, 7, C("darkwood", 0))
    for x in range(5, 59):
        cv.p(x, 8, C("wood", 5))
        cv.p(x, 9, C("wood", 3) if hnoise(x, 9, 5) > 90 else C("wood", 4))
        cv.p(x, 10, C("darkwood", 2))
    cv.hline(4, 59, 11, C("darkwood", 0))
    cv.vline(4, 7, 11, C("darkwood", 0))
    cv.vline(59, 7, 11, C("darkwood", 0))
    # Crisp snow cushion on top of hood beam (interrupted cleanly around spear shafts)
    for seg_x0, seg_x1 in ((5, 8), (12, 23), (27, 37), (41, 51), (55, 58)):
        draw_snow_cushion(cv, seg_x0, seg_x1, 6, thickness=3, seed=31)
    # Tiny crystal icicles hanging under hood eaves
    for ix in (15, 31, 47):
        cv.p(ix, 11, C("glass", 6))
        cv.p(ix, 12, C("glass", 4))

    # 5) Two Bearded Viking Battle-Axes (flanking the 3 shields on left & right)
    # Left Skeggox bearded axe (x=11..16, y=10..26)
    for y in range(11, 27):
        cv.p(14, y, C("wood", 0))
        cv.p(15, y, C("floorwood", 4) if y % 3 != 0 else C("cha", 3))
    # Bearded blade curving left (x=9..14, y=11..18)
    for by in range(11, 19):
        w_left = 4 if 12 <= by <= 16 else 3
        cv.p(14 - w_left - 1, by, C("steel", 0))
        cv.p(14 - w_left, by, C("white", 6) if by <= 15 else C("steel", 6))
        for bx in range(14 - w_left + 1, 14):
            cv.p(bx, by, C("steel", 4) if by < 15 else C("steel", 2))
        if by >= 16:
            # Bearded notch cutout behind lower hook
            cv.p(13, by, C("darkwood", 1))
    cv.hline(13, 15, 12, C("cha", 4))

    # Right Dane Great-Axe (x=47..53, y=9..26)
    for y in range(10, 27):
        cv.p(48, y, C("floorwood", 4) if y % 4 != 0 else C("cha", 4))
        cv.p(49, y, C("wood", 0))
    for by in range(10, 19):
        flare = 4 if 11 <= by <= 16 else 3
        cv.p(49 + flare + 1, by, C("steel", 0))
        cv.p(49 + flare, by, C("white", 6) if by <= 14 else C("steel", 5))
        for bx in range(50, 49 + flare):
            cv.p(bx, by, C("steel", 4) if by < 15 else C("steel", 2))
        if by >= 16:
            cv.p(50, by, C("darkwood", 1))
    cv.hline(48, 50, 12, C("cha", 4))

    # 6) Three Painted Round Wooden Viking Shields resting on the rack
    def draw_viking_shield(cx: int, cy: int, radius: float, theme: str) -> None:
        r_out = radius + 0.5
        r_rim = radius - 0.7
        for y in range(cy - 8, cy + 9):
            for x in range(cx - 8, cx + 9):
                dx = x - cx
                dy = y - cy
                d = math.hypot(dx, dy)
                if d > r_out:
                    continue
                if d >= r_rim:
                    # Forged iron / rawhide shield rim with rivets
                    if d > r_out - 0.65:
                        col = C("steel", 0) if (dx > 0 or dy > 0) else C("steel", 1)
                    else:
                        is_rivet = (abs(dx) <= 1 and abs(abs(dy) - int(radius - 1)) <= 0) or (
                            abs(dy) <= 1 and abs(abs(dx) - int(radius - 1)) <= 0
                        )
                        if is_rivet:
                            col = C("orange", 4) if theme == "royal" else C("steel", 5)
                        else:
                            col = C("steel", 4) if (dx + dy) < 0 else C("steel", 2)
                    cv.p(x, y, col)
                else:
                    # Painted wooden plank face with radial swirl/quartered motif
                    lit = 1 if (dx + dy) < -1 else (-1 if (dx + dy) > 3 else 0)
                    plank_seam = (dx in (-3, 0, 3))
                    if theme == "crimson":
                        # Pinwheel crimson & cream swirl
                        ang = (math.atan2(dy, dx) + math.pi) / (math.pi / 2.0)
                        quad = int(ang + 0.18 * d) % 2
                        if plank_seam and abs(dy) > 2:
                            col = C("red", 1) if quad == 0 else C("cream", 2)
                        elif quad == 0:
                            col = C("red", max(1, min(5, 3 + lit)))
                        else:
                            col = C("cream", max(2, min(6, 4 + lit)))
                    elif theme == "royal":
                        # Quartered Nordic cobalt blue & frost-white with gold cross
                        if abs(dx) == 0 or abs(dy) == 0:
                            col = C("orange", max(2, min(5, 4 + lit)))
                        elif (dx < 0 and dy < 0) or (dx > 0 and dy > 0):
                            col = C("blue", max(1, min(5, 3 + lit)))
                        else:
                            col = C("coolwhite", max(1, min(5, 3 + lit)))
                    else:
                        # Fjord sea-serpent teal & dark spruce chevron
                        band = (abs(dx) + dy) % 5 < 3
                        if plank_seam and abs(dy) > 2:
                            col = C("teal", 0)
                        elif band:
                            col = C("teal", max(1, min(5, 3 + lit)))
                        else:
                            col = C("darkwood", max(1, min(4, 3 + lit)))
                    cv.p(x, y, col)

        # Forged hemispherical iron umbo boss at shield center
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    if dx * dx + dy * dy >= 4:
                        cv.p(cx + dx, cy + dy, C("steel", 0))
                    elif dx <= 0 and dy <= 0:
                        cv.p(cx + dx, cy + dy, C("white", 6) if (dx == -1 and dy == -1) else C("steel", 5))
                    else:
                        cv.p(cx + dx, cy + dy, C("steel", 3) if dx + dy <= 1 else C("steel", 1))
        # Crisp pure snow crescent dusted along upper rim of shield (continuous cool-ice bevel)
        r_i = int(math.floor(radius))
        for dx in range(-2, 3):
            cv.p(cx + dx, cy - r_i, C("coolwhite", 2) if abs(dx) == 2 else C("coolwhite", 4))
            if abs(dx) <= 1:
                cv.p(cx + dx, cy - r_i + 1, C("white", 6))

    draw_viking_shield(20, 19, 6.0, "crimson")
    draw_viking_shield(44, 19, 6.0, "teal")
    draw_viking_shield(32, 18, 6.6, "royal")

    return cv.to_image()


# ===========================================================================
# 2. sn-f18-prop-fjord-harbor-winch-crane.png (4x4 = 64x64px)
# ===========================================================================
def build_fjord_harbor_winch_crane() -> Image.Image:
    cv = Canvas(64, 64)

    # 1) Grounded wharf contact shadows (under crane plinth, crate, and mid-air barrel!)
    cv.ellipse_under(18, 59, 14, 3.2, C("kuro", 2))
    cv.ellipse_under(18, 58, 11, 2.2, C("kuro", 1))
    cv.ellipse_under(37, 59, 11, 2.6, C("kuro", 2))
    # Distinct cast drop-shadow on ground directly below suspended barrel (x=45..58, y=56..60)
    cv.ellipse_under(51, 58, 6.5, 2.2, C("kuro", 2))
    cv.ellipse_under(51, 58, 4.2, 1.3, C("kuro", 1))

    # 2) Heavy 3/4 Fjord-Granite & Bolted Timber Wharf Plinth (x=4..30, y=47..60)
    # 3/4 Top beveled stone platform (y=47..52)
    cv.poly([(7, 47), (27, 47), (30, 52), (4, 52)], C("stone", 4))
    cv.hline(7, 27, 47, C("stone", 0))
    cv.line(4, 52, 7, 47, C("stone", 0))
    cv.line(27, 47, 30, 52, C("stone", 0))
    for y in range(48, 52):
        for x in range(6, 29):
            if cv.get(x, y)[3] != 0 and cv.get(x, y) != C("stone", 0):
                n = hnoise(x, y, 41)
                cv.p(x, y, C("stone", 5) if (x < 18 and n > 110) else C("stone", 4 if n > 70 else 3))
    # Front vertical ashlar granite masonry face (y=52..60)
    cv.rect(4, 52, 30, 60, C("stone", 0))
    for y in range(53, 60):
        for x in range(5, 30):
            joint = (y == 56) or (x in (12, 21) and y < 56) or (x in (9, 17, 25) and y > 56)
            if joint:
                cv.p(x, y, C("stone", 1))
            else:
                lit = 3 if x < 16 else 2
                if y == 53:
                    lit += 1
                cv.p(x, y, C("stone", lit))
    # Forged iron turntable ring & anchor bolts on plinth top (x=10..24, y=49..52)
    cv.hline(10, 24, 50, C("steel", 2))
    cv.hline(11, 23, 51, C("steel", 4))
    for bx in (7, 27):
        cv.rect(bx, 49, bx + 1, 50, C("steel", 5))
        cv.p(bx, 50, C("steel", 1))
    # Snowdrifts banked against crane stone plinth
    draw_snow_mound(cv, 8, 52, 4, 2, seed=42)
    draw_snow_mound(cv, 6, 59, 4, 2, seed=43)

    # 3) Rotating Heavy Spruce King-Post Mast & Knee-Struts (x=7..26, y=7..50)
    # Diagonal knee-struts bracing mast onto turntable
    for step in range(11):
        # Left knee-strut (x=8..13, y=49..39)
        lx = 8 + step // 2
        ly = 49 - step
        cv.p(lx - 1, ly, C("darkwood", 0))
        cv.p(lx, ly, C("wood", 4))
        cv.p(lx + 1, ly, C("wood", 2))
        cv.p(lx + 2, ly, C("darkwood", 0))
        # Right knee-strut (x=25..20, y=49..39)
        rx = 25 - step // 2
        cv.p(rx - 2, ly, C("darkwood", 0))
        cv.p(rx - 1, ly, C("wood", 3))
        cv.p(rx, ly, C("wood", 1))
        cv.p(rx + 1, ly, C("darkwood", 0))

    # Central heavy spruce king-post (x=13..20, y=7..50) with 3/4 left-lit bevel
    for y in range(7, 51):
        cv.p(13, y, C("darkwood", 0))
        cv.p(14, y, C("wood", 5) if hnoise(14, y, 44) > 85 else C("wood", 4))
        cv.p(15, y, C("wood", 4))
        cv.p(16, y, C("wood", 3) if y % 7 != 0 else C("darkwood", 2))
        cv.p(17, y, C("darkwood", 3))
        cv.p(18, y, C("darkwood", 2))
        cv.p(19, y, C("darkwood", 1))
        cv.p(20, y, C("darkwood", 0))
    # Forged iron mast collar bands
    for cy in (13, 25, 34, 47):
        cv.hline(13, 20, cy, C("steel", 0))
        cv.hline(14, 19, cy + 1, C("steel", 4))
        cv.p(15, cy + 1, C("steel", 6))
        cv.p(18, cy + 1, C("steel", 2))

    # 4) Angled 3/4 Spruce Jib Boom, Under-Strut & Tension Iron Tie-Rod (x=15..56, y=4..31)
    # Lower compression timber strut from mast (19, 31) up to boom mid-span (42, 13)
    for i in range(24):
        sx = 19 + i
        sy = int(round(31 - i * (18.0 / 23.0)))
        cv.p(sx, sy - 2, C("darkwood", 0))
        cv.p(sx, sy - 1, C("wood", 4))
        cv.p(sx, sy, C("wood", 2))
        cv.p(sx, sy + 1, C("darkwood", 0))

    # Upper forged-iron tension tie-chain from mast pinnacle (18, 6) to boom head (50, 7)
    for x in range(19, 51):
        ty = 6 + (1 if x > 34 else 0)
        cv.p(x, ty, C("steel", 5) if x % 2 == 0 else C("steel", 1))
        if x % 2 == 1:
            cv.p(x, ty + 1, C("steel", 0))

    # Main heavy sloped spruce jib boom from (15, 19) up-right to (55, 6)
    for x in range(15, 56):
        t = (x - 15) / 40.0
        by = int(round(19 - t * 13.0))
        cv.p(x, by - 2, C("darkwood", 0))
        cv.p(x, by - 1, C("wood", 5))
        cv.p(x, by, C("wood", 4) if hnoise(x, by, 45) > 80 else C("wood", 3))
        cv.p(x, by + 1, C("darkwood", 2))
        cv.p(x, by + 2, C("darkwood", 0))
        # Iron strap bindings along boom
        if x in (26, 39, 48):
            cv.vline(x, by - 1, by + 1, C("steel", 4))
            cv.vline(x + 1, by - 1, by + 1, C("steel", 1))

    # Crisp pure-white snow cushion along mast finial & sloped jib boom spine!
    draw_snow_cushion(cv, 12, 21, 4, thickness=3, seed=46)
    for x in range(22, 54):
        t = (x - 15) / 40.0
        by = int(round(19 - t * 13.0))
        cv.p(x, by - 3, C("white", 6) if x % 5 != 0 else C("white", 5))
        cv.p(x, by - 2, C("white", 5) if x < 42 else C("coolwhite", 4))
        if x in (29, 37, 46):
            # Delicate glacial icicles under boom
            cv.p(x, by + 3, C("glass", 6))
            cv.p(x, by + 4, C("glass", 4))

    # 5) Spoked Iron Gear, Wound Chain Winch Drum & Hand Crank (x=6..25, y=35..45)
    # Wound chain drum cylinder across mast (x=11..22, y=37..43)
    cv.rect(11, 37, 22, 43, C("steel", 0))
    for x in range(12, 22):
        stripe = x % 2 == 0
        cv.p(x, 38, C("steel", 5) if stripe else C("steel", 3))
        cv.p(x, 39, C("steel", 6) if stripe else C("steel", 2))
        cv.p(x, 40, C("steel", 4) if stripe else C("steel", 1))
        cv.p(x, 41, C("steel", 2) if stripe else C("kuro", 1))
        cv.p(x, 42, C("steel", 1))
    # Toothed iron ratchet cogwheel on left side of winch (cx=10, cy=40, r=4.3)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d = math.hypot(dx, dy)
            if d <= 4.6:
                if d >= 3.4:
                    tooth = (abs(dx) in (0, 4) or abs(dy) in (0, 4) or abs(dx) == abs(dy))
                    if tooth:
                        cv.p(10 + dx, 40 + dy, C("steel", 5) if dx + dy < 0 else C("steel", 1))
                elif d >= 2.0:
                    cv.p(10 + dx, 40 + dy, C("steel", 4) if dx <= 0 else C("steel", 2))
                elif dx == 0 or dy == 0:
                    cv.p(10 + dx, 40 + dy, C("steel", 3))
    cv.p(10, 40, C("steel", 6))
    # S-curved iron crank arm & wooden handle on left (x=4..9, y=40..45)
    cv.line(9, 40, 6, 43, C("steel", 4))
    cv.line(9, 41, 6, 44, C("steel", 1))
    cv.hline(3, 6, 43, C("cha", 5))
    cv.hline(3, 6, 44, C("cha", 2))
    # Diagonal taut chain running from winch drum up to jib boom tip
    for i in range(28):
        cx_l = 21 + int(round(i * 1.07))
        cy_l = 37 - int(round(i * 0.96))
        cv.p(cx_l, cy_l, C("steel", 5) if i % 2 == 0 else C("steel", 2))

    # 6) Boom-Head Iron Sheave Pulley, Vertical Chain & Hoisted Netted Barrel (x=42..59, y=7..41)
    # Iron pulley block housing (x=50..55, y=8..13)
    cv.rect(50, 8, 55, 13, C("steel", 0))
    cv.rect(51, 9, 54, 12, C("steel", 3))
    cv.p(52, 10, C("steel", 6))
    # Vertical heavy chain links + forged cargo hook (x=51..53, y=13..24)
    for y in range(13, 22):
        if y % 2 == 1:
            cv.p(51, y, C("steel", 1))
            cv.p(52, y, C("steel", 6))
            cv.p(53, y, C("steel", 1))
        else:
            cv.p(52, y, C("steel", 3))
    # Swivel ring & iron hook + 4 cargo sling ropes spreading to barrel
    cv.rect(51, 22, 53, 24, C("steel", 4))
    cv.p(52, 23, C("white", 5))
    cv.line(51, 24, 45, 27, C("straw", 4))
    cv.line(53, 24, 57, 27, C("straw", 3))

    # Hoisted 3/4 Oak Herring/Mead Barrel in Knotted Hemp Netting (x=43..59, y=25..41)
    for y in range(25, 42):
        bulge = 1 if 30 <= y <= 37 else 0
        x0 = 45 - bulge
        x1 = 57 + bulge
        if y in (25, 41):
            x0, x1 = 46, 56
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (25, 41):
                cv.p(x, y, C("darkwood", 0))
            elif y <= 28:
                # Visible 3/4 elliptical barrel top head + snow dusting
                is_rim = (y == 26 or x in (x0 + 1, x1 - 1))
                if is_rim:
                    cv.p(x, y, C("wood", 5) if x < 52 else C("wood", 3))
                else:
                    cv.p(x, y, C("cha", 5) if x < 51 else C("cha", 3))
            elif y in (30, 37):
                # Riveted iron barrel hoops
                cv.p(x, y, C("steel", 5) if x < 50 else (C("steel", 3) if x < 54 else C("steel", 1)))
            else:
                # Vertical oak staves + criss-cross hemp cargo net diamond mesh!
                stave_seam = (x in (47, 50, 53, 55))
                net_line = ((x + y) % 4 == 0) or ((x - y) % 4 == 0)
                if net_line:
                    knot = ((x + y) % 4 == 0) and ((x - y) % 4 == 0)
                    cv.p(x, y, C("yellow", 4) if knot else (C("straw", 4) if x < 52 else C("straw", 2)))
                elif stave_seam:
                    cv.p(x, y, C("wood", 1))
                else:
                    cv.p(x, y, C("cha", 5) if x < 49 else (C("cha", 4) if x < 54 else C("cha", 2)))
    # Touch of crisp snow on barrel lid rim
    cv.hline(46, 51, 26, C("white", 6))
    cv.hline(47, 50, 27, C("coolwhite", 4))

    # 7) Whalebone Harpoon Crate on Wharf Base (x=28..45, y=36..60)
    # Barbed pale whalebone harpoons jutting diagonally out of open crate (y=36..49)
    harpoon_tips = [(30, 37), (35, 36), (40, 38)]
    for hx, hy in harpoon_tips:
        # Ash shaft descending into crate interior
        cv.line(hx + 2, hy + 5, hx + 4, 50, C("darkwood", 0))
        cv.line(hx + 1, hy + 5, hx + 3, 50, C("wood", 4))
        # Carved ivory/whalebone barbed head with crisp dark-bone contour so it pops on snow!
        cv.p(hx, hy - 1, C("cedar", 1))
        cv.p(hx - 1, hy, C("cedar", 1))
        cv.p(hx, hy, C("white", 6))
        cv.p(hx + 1, hy, C("cedar", 1))
        cv.p(hx - 1, hy + 1, C("cedar", 2))
        cv.p(hx, hy + 1, C("cream", 6))
        cv.p(hx + 1, hy + 1, C("cedar", 5))
        cv.p(hx + 2, hy + 1, C("cedar", 1))
        cv.p(hx - 2, hy + 2, C("cedar", 1))  # Left barb contour
        cv.p(hx - 1, hy + 2, C("cream", 6))  # Left barb ivory!
        cv.p(hx, hy + 2, C("cedar", 4))
        cv.p(hx + 1, hy + 2, C("cream", 6))
        cv.p(hx + 2, hy + 3, C("cream", 5))  # Right barb ivory!
        cv.p(hx + 3, hy + 3, C("cedar", 1))  # Right barb contour
        cv.p(hx + 1, hy + 3, C("cedar", 4))
        cv.hline(hx, hx + 2, hy + 4, C("red", 2))  # Waxed red sinew socket lashing!

    # 3/4 Slatted Wooden Cargo Crate (x=28..45, y=46..60)
    # 3/4 Open top interior (y=46..51) holding harpoon shafts, coiled rope & snow
    cv.rect(28, 46, 45, 51, C("darkwood", 0))
    cv.rect(29, 47, 44, 50, C("darkwood", 2))
    cv.hline(29, 44, 46, C("floorwood", 4))
    cv.hline(29, 44, 51, C("floorwood", 5))
    # Coiled harpoon hemp line draped over right edge of crate (x=38..44, y=48..54)
    for ry in range(48, 54):
        for rx in range(39, 44):
            if (rx - 41) ** 2 + (ry - 51) ** 2 <= 6:
                cv.p(rx, ry, C("yellow", 4) if (rx + ry) % 2 == 0 else C("cha", 4))
    # Crate front slatted face + diagonal brace (y=52..60)
    cv.rect(28, 52, 45, 60, C("wood", 0))
    for y in range(52, 60):
        for x in range(29, 45):
            if y in (52, 59) or x in (29, 44):
                cv.p(x, y, C("floorwood", 4) if (x < 38 and y < 59) else C("floorwood", 2))
            elif abs((x - 29) - (y - 52) * 2) <= 1:
                cv.p(x, y, C("floorwood", 4) if x < 38 else C("floorwood", 3))
            elif y == 55:
                cv.p(x, y, C("darkwood", 1))
            else:
                cv.p(x, y, C("wood", 4) if x < 36 else C("wood", 2))
    # Iron corner plates + pure snow tuft on left crate rim
    for cx_p, cy_p in ((28, 52), (44, 52), (28, 59), (44, 59)):
        cv.rect(cx_p, cy_p, cx_p + 1, cy_p + 1, C("steel", 3))
    draw_snow_cushion(cv, 28, 34, 45, thickness=2, seed=49)

    return cv.to_image()


# ===========================================================================
# 3. sn-f18-prop-snow-street-lantern.png (2x4 = 32x64px)
# ===========================================================================
def build_snow_street_lantern() -> Image.Image:
    cv = Canvas(32, 64)

    # 1) Grounded plinth shadow + warm golden lantern reflection pool on snow
    cv.ellipse_under(13, 60, 9, 2.5, C("kuro", 2))
    cv.ellipse_under(12, 59, 6.5, 1.8, C("kuro", 1))
    # Subtle warm lantern light pool on snow to the right under hanging lantern (x=18..29, y=56..61)
    for y in range(56, 62):
        for x in range(18, 30):
            d = math.hypot((x - 23.5) / 5.5, (y - 58.8) / 2.6)
            if d <= 1.0:
                if d < 0.48:
                    cv.p(x, y, C("orange", 5) if (x + y) % 2 == 0 else C("cha", 6))
                elif d < 0.78:
                    cv.p(x, y, C("cha", 5) if y < 60 else C("stone", 5))
                else:
                    cv.p(x, y, C("coolwhite", 3))

    # 2) Stepped 3/4 Fjord-Granite Plinth Base (x=4..19, y=49..60)
    # 3/4 Top stone bevel (y=49..52)
    cv.poly([(6, 49), (17, 49), (19, 52), (4, 52)], C("stone", 4))
    cv.hline(6, 17, 49, C("stone", 0))
    # Front carved granite plinth die & foot (y=52..60)
    cv.rect(4, 52, 19, 60, C("stone", 0))
    for y in range(53, 60):
        for x in range(5, 19):
            if y == 57:
                cv.p(x, y, C("stone", 1))
            elif 54 <= y <= 56 and 8 <= x <= 15:
                # Chiseled Nordic geometric diamond relief on front face (zero text!)
                is_dia = abs(x - 11.5) + abs(y - 55) <= 2.2
                cv.p(x, y, C("stone", 5) if is_dia else C("stone", 2))
            else:
                cv.p(x, y, C("stone", 4) if x < 12 else C("stone", 2))
    # Snowdrifts cushioning the granite base
    draw_snow_cushion(cv, 5, 18, 48, thickness=3, seed=51)
    draw_snow_mound(cv, 6, 59, 4, 2, seed=52)

    # 3) Tall Carved Spruce Post with Wrought-Iron Boot & Collar (x=9..14, y=9..50)
    for y in range(9, 50):
        cv.p(9, y, C("darkwood", 0))
        cv.p(10, y, C("wood", 5) if y % 6 != 0 else C("wood", 4))
        # Carved vertical Nordic flute groove down center
        cv.p(11, y, C("darkwood", 2) if 16 <= y <= 44 and y % 2 == 0 else C("wood", 3))
        cv.p(12, y, C("wood", 2))
        # Warm golden rim-light on right side of post facing the lantern (y=20..36)!
        if 20 <= y <= 35:
            cv.p(13, y, C("cha", 6) if 24 <= y <= 31 else C("cha", 4))
        else:
            cv.p(13, y, C("darkwood", 1))
        cv.p(14, y, C("darkwood", 0))

    # Wrought-iron post boot (y=46..48), diagonal base gusset & mid-post collar (y=35..37)
    for iy in (35, 46):
        cv.rect(8, iy, 15, iy + 2, C("kuro", 0))
        cv.hline(9, 14, iy + 1, C("steel", 4))
        cv.p(10, iy + 1, C("steel", 6))
        cv.p(13, iy + 1, C("steel", 2))
    # Forged iron side buttress brackets anchoring post to granite plinth (y=44..49)
    cv.line(8, 45, 6, 49, C("steel", 4))
    cv.line(7, 46, 6, 49, C("kuro", 1))
    cv.line(15, 45, 17, 49, C("steel", 3))
    cv.line(16, 46, 17, 49, C("kuro", 0))
    # Carved Nordic knotwork boss medallion on upper post shaft (y=19..22)
    cv.rect(10, 19, 12, 22, C("cedar", 4))
    cv.p(11, 20, C("cedar", 6))
    cv.p(11, 21, C("darkwood", 2))

    # 4) Carved Nordic Dragon-Scroll Timber Cross-Arm & Wrought-Iron S-Scroll (x=3..30, y=4..23)
    # Left counter-tail scroll & curled wrought-iron volute jutting left of post (x=3..9, y=9..16)
    cv.rect(4, 10, 9, 13, C("darkwood", 0))
    cv.hline(5, 8, 11, C("wood", 5))
    cv.hline(5, 8, 12, C("wood", 3))
    cv.p(4, 9, C("cedar", 5))
    cv.p(5, 9, C("darkwood", 0))
    # Iron under-curl volute beneath left counter-arm
    cv.p(6, 14, C("steel", 4))
    cv.p(7, 14, C("kuro", 1))
    cv.p(5, 15, C("steel", 5))
    cv.p(6, 15, C("kuro", 1))
    cv.p(7, 16, C("steel", 3))

    # Main carved horizontal dragon-spine beam projecting right (x=14..25, y=10..14)
    for x in range(14, 26):
        cv.p(x, 10, C("darkwood", 0))
        cv.p(x, 11, C("wood", 5) if x % 3 != 0 else C("cedar", 4))
        cv.p(x, 12, C("wood", 3))
        cv.p(x, 13, C("darkwood", 2))
        cv.p(x, 14, C("darkwood", 0))

    # Carved Nordic Dragon-Head Prow curling upward at arm tip (x=23..30, y=4..13)
    dragon_pts = [
        (24, 9, C("wood", 4)), (25, 9, C("wood", 5)), (26, 9, C("wood", 3)),
        (25, 8, C("wood", 5)), (26, 8, C("cedar", 5)), (27, 8, C("wood", 4)), (28, 8, C("darkwood", 0)),
        (25, 7, C("cedar", 5)), (26, 7, C("orange", 4)), (27, 7, C("wood", 5)), (28, 7, C("wood", 3)), (29, 7, C("darkwood", 0)),
        (24, 6, C("wood", 5)), (25, 6, C("cedar", 6)), (26, 6, C("wood", 4)), (27, 6, C("darkwood", 0)),
        (22, 4, C("darkwood", 0)), (23, 5, C("cedar", 6)), (24, 5, C("darkwood", 0)),
        (27, 9, C("wood", 4)), (28, 9, C("cedar", 5)), (29, 9, C("wood", 2)), (30, 9, C("darkwood", 0)),
        (27, 10, C("darkwood", 1)), (28, 10, C("white", 6)), (29, 10, C("darkwood", 0)),
        (26, 11, C("wood", 3)), (27, 11, C("cedar", 4)), (28, 11, C("darkwood", 0)),
        (25, 12, C("darkwood", 0)), (26, 12, C("wood", 2)),
    ]
    for dx_p, dy_p, dcol in dragon_pts:
        cv.p(dx_p, dy_p, dcol)

    # Wrought-iron S-scroll under-bracket supporting arm (x=14..22, y=14..23)
    scroll_curve = [
        (15, 22), (15, 21), (16, 20), (16, 19), (17, 18),
        (18, 17), (19, 16), (20, 15), (21, 15),
    ]
    for sx, sy in scroll_curve:
        cv.p(sx, sy, C("steel", 4))
        cv.p(sx + 1, sy, C("kuro", 1))
    cv.p(17, 20, C("steel", 5))
    cv.p(18, 20, C("steel", 3))
    cv.p(18, 19, C("kuro", 1))
    cv.p(19, 17, C("steel", 5))

    # Plump pure-white snow cushion on post finial & dragon arm spine + crystal icicles
    draw_snow_cushion(cv, 8, 15, 6, thickness=3, seed=55)
    draw_snow_cushion(cv, 15, 23, 8, thickness=3, seed=56)
    cv.p(18, 15, C("glass", 6))
    cv.p(18, 16, C("glass", 4))

    # 5) Hanging Hexagonal Wrought-Iron & Brass Lantern with Warm Golden Glow (x=17..29, y=14..39)
    for y in range(13, 18):
        cv.p(23, y, C("steel", 5) if y % 2 == 1 else C("kuro", 1))
        if y % 2 == 1:
            cv.p(24, y, C("kuro", 0))

    # Tiered pagoda/conical wrought-iron & brass lantern roof + crisp snow cap (x=17..29, y=16..22)
    cv.poly([(22, 17), (25, 17), (29, 21), (17, 21)], C("kuro", 2))
    cv.hline(17, 29, 21, C("orange", 3))
    cv.hline(18, 28, 20, C("kuro", 3))
    # Crisp snow cap perched on lantern hood top-left slope with cool-ice rim bevel!
    cv.hline(20, 24, 16, C("coolwhite", 3))
    cv.hline(19, 24, 17, C("white", 6))
    cv.p(25, 17, C("coolwhite", 2))
    cv.hline(18, 23, 18, C("white", 5))
    cv.hline(18, 22, 19, C("coolwhite", 4))

    # Radiant Hexagonal Glass Cage with Multi-Layered Golden Flame Core (x=18..28, y=22..33)
    for y in range(22, 34):
        inset = 1 if y >= 31 else 0
        lx0 = 18 + inset
        lx1 = 28 - inset
        for x in range(lx0, lx1 + 1):
            if x in (lx0, lx1) or x == 23 and y in (22, 33):
                # Outer wrought-iron frame struts
                cv.p(x, y, C("kuro", 0) if x == lx1 else C("kuro", 1))
            elif x in (21, 25) and y % 2 == 0:
                # Hexagonal front mullion bars silhouetted against warm glow
                cv.p(x, y, C("orange", 1))
            else:
                # Radiant distance-graded flame & golden glass glow!
                d_flame = math.hypot((x - 23.0) / 3.2, (y - 27.5) / 4.2)
                if d_flame <= 0.36:
                    cv.p(x, y, C("white", 6))      # White-hot wick core
                elif d_flame <= 0.65:
                    cv.p(x, y, C("orange", 5))     # Bright golden yellow-amber (#f6cc7c)
                elif d_flame <= 0.95:
                    cv.p(x, y, C("orange", 4))     # Rich warm lantern gold (#e8a448)
                else:
                    cv.p(x, y, C("orange", 3) if y < 31 else C("orange", 2))

    # Tapered brass & iron bottom bowl + hanging finial & tiny icicle (x=19..27, y=34..39)
    cv.hline(19, 27, 34, C("orange", 3))
    cv.hline(20, 26, 35, C("kuro", 2))
    cv.hline(22, 24, 36, C("kuro", 1))
    cv.p(23, 37, C("steel", 4))
    cv.p(23, 38, C("glass", 6))

    return cv.to_image()


# ===========================================================================
# 4. sn-f18-prop-ski-snowshoe-rack.png (3x3 = 48x48px)
# ===========================================================================
def build_ski_snowshoe_rack() -> Image.Image:
    cv = Canvas(48, 48)

    # 1) Grounded cool shadow & pure snowdrifts banked around porch trough
    cv.ellipse_under(24, 44, 21, 2.8, C("kuro", 2))
    cv.ellipse_under(23, 43, 17, 1.9, C("kuro", 1))
    draw_snow_mound(cv, 7, 44, 5, 2, seed=61)
    draw_snow_mound(cv, 41, 44, 5, 2, seed=62)

    # 2) Rear A-frame uprights & 3/4 Slatted Snow-Drainage Trough Backboard
    for ux in (5, 40):
        for y in range(15, 42):
            cv.p(ux, y, C("darkwood", 0))
            cv.p(ux + 1, y, C("wood", 4))
            cv.p(ux + 2, y, C("wood", 2))
            cv.p(ux + 3, y, C("darkwood", 0))
        # Crisp pure snow cap on upright post top with cool-ice bevel rim
        cv.hline(ux, ux + 3, 13, C("coolwhite", 3))
        cv.hline(ux, ux + 3, 14, C("white", 6))
        cv.hline(ux, ux + 3, 15, C("coolwhite", 4))

    # Notched horizontal crossbar rail (x=4..43, y=20..23)
    cv.hline(4, 43, 20, C("darkwood", 0))
    for x in range(5, 43):
        cv.p(x, 21, C("wood", 5) if x % 5 != 0 else C("wood", 4))
        cv.p(x, 22, C("wood", 2))
    cv.hline(4, 43, 23, C("darkwood", 0))
    draw_snow_cushion(cv, 5, 8, 19, thickness=2, seed=63)
    draw_snow_cushion(cv, 37, 42, 19, thickness=2, seed=64)

    # Recessed 3/4 bottom trough interior (x=5..42, y=35..39) filled with drained snow
    cv.rect(4, 35, 43, 39, C("darkwood", 0))
    for y in range(36, 40):
        for x in range(5, 43):
            cv.p(x, y, C("coolwhite", 4) if (x + y) % 3 != 0 else C("white", 5))

    # 3) Two Pairs of Upright Curved Nordic Skis (standing inside left half of rack)
    # Pair 1: Pale Ash Skis with Crimson Tip Chevrons & Leather Bindings (x=8..15, y=3..39)
    for si, sx in enumerate((9, 13)):
        tip_y = 3 + si
        # 3/4 Recurved pointed ski tip curling slightly forward-left (y=tip_y..tip_y+4)
        cv.p(sx - 1, tip_y, C("cedar", 6))
        cv.p(sx, tip_y, C("wood", 0))
        cv.hline(sx - 1, sx + 1, tip_y + 1, C("cedar", 5))
        cv.p(sx - 2, tip_y + 1, C("wood", 0))
        cv.p(sx + 2, tip_y + 2, C("wood", 0))
        cv.hline(sx - 1, sx + 1, tip_y + 2, C("cedar", 6))
        # Main vertical ski blade (y=tip_y+3..39)
        for y in range(tip_y + 3, 40):
            cv.p(sx - 1, y, C("wood", 0))
            if tip_y + 4 <= y <= tip_y + 7:
                # Painted crimson Nordic chevron stripe near tip
                cv.p(sx, y, C("red", 4))
                cv.p(sx + 1, y, C("red", 2))
            elif 24 <= y <= 27:
                # Tanned leather toe-binding strap + brass buckle
                cv.p(sx, y, C("orange", 4) if y == 25 else C("cha", 4))
                cv.p(sx + 1, y, C("cha", 2))
            else:
                # Pale ash wood face with center blood-groove
                cv.p(sx, y, C("cedar", 6) if y < 22 else C("cedar", 5))
                cv.p(sx + 1, y, C("cedar", 3) if y % 4 != 0 else C("wood", 3))
            cv.p(sx + 2, y, C("wood", 0))

    # Pair 2: Oiled Birch/Spruce Touring Skis with Cobalt Stripe (x=17..24, y=2..39)
    for si, sx in enumerate((18, 22)):
        tip_y = 2 + si
        cv.p(sx - 1, tip_y, C("cha", 7))
        cv.p(sx, tip_y, C("darkwood", 0))
        cv.hline(sx - 1, sx + 1, tip_y + 1, C("cha", 6))
        cv.p(sx - 2, tip_y + 1, C("darkwood", 0))
        for y in range(tip_y + 2, 40):
            cv.p(sx - 1, y, C("darkwood", 0))
            if tip_y + 4 <= y <= tip_y + 6:
                cv.p(sx, y, C("blue", 4))
                cv.p(sx + 1, y, C("blue", 2))
            elif 24 <= y <= 27:
                cv.p(sx, y, C("cha", 6) if y == 26 else C("darkwood", 3))
                cv.p(sx + 1, y, C("darkwood", 1))
            else:
                cv.p(sx, y, C("cha", 6) if y < 20 else C("cha", 5))
                cv.p(sx + 1, y, C("cha", 3))
            cv.p(sx + 2, y, C("darkwood", 0))

    # 4) Pair of Ash Ski Poles with Leather Wrist Loops & Round Snow Baskets (x=25..29, y=6..39)
    for pi, px_pole in enumerate((26, 28)):
        py0 = 6 + pi
        # Leather grip & wrist loop at top
        cv.p(px_pole, py0, C("cha", 3))
        cv.p(px_pole, py0 + 1, C("cha", 5))
        cv.p(px_pole - 1, py0 + 2, C("cha", 2))
        cv.p(px_pole, py0 + 2, C("cha", 4))
        # Slender shaft
        for y in range(py0 + 3, 39):
            cv.p(px_pole, y, C("floorwood", 5) if pi == 0 else C("floorwood", 3))
        # Forged steel ferrule snow-spike tip
        cv.p(px_pole, 39, C("steel", 5))
    # Unmistakable round spoked leather-ring snow baskets near bottom (cy=34)
    for bx_c, by_c in ((26, 33), (28, 35)):
        for dy in range(-1, 2):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 2:
                    if abs(dx) == 2 or abs(dy) == 1:
                        cv.p(bx_c + dx, by_c + dy, C("darkwood", 1))
                    else:
                        cv.p(bx_c + dx, by_c + dy, C("cha", 5))

    # 5) Pair of Woven Rawhide Teardrop Snowshoes (hanging/leaning at x=29..41, y=13..39)
    def draw_snowshoe(cx: int, top_y: int) -> None:
        # Classic bent-ash oval bow (h=15) tapering to a lashed teardrop tail (h=5)
        for dy in range(20):
            py = top_y + dy
            if dy < 14:
                t = (dy - 6.5) / 7.0
                hw = int(round(4.2 * math.sqrt(max(0.0, 1.0 - t * t))))
            else:
                hw = max(1, 3 - (dy - 14) // 2)
            for dx in range(-hw, hw + 1):
                px = cx + dx
                is_frame = (abs(dx) == hw) or (dy in (0, 19)) or (dy >= 15 and abs(dx) >= hw - 1)
                if is_frame:
                    if abs(dx) == hw and dx > 0:
                        cv.p(px, py, C("darkwood", 0))
                    else:
                        cv.p(px, py, C("wood", 5) if dx <= 0 and dy < 12 else C("wood", 2))
                elif dy in (4, 11):
                    # Wooden cross-struts
                    cv.p(px, py, C("cha", 5) if dx <= 0 else C("cha", 3))
                elif 6 <= dy <= 8 and abs(dx) <= 1:
                    # Tanned leather boot toe-harness
                    cv.p(px, py, C("red", 3) if (dx == 0 and dy == 7) else C("cha", 2))
                else:
                    # Fine criss-cross woven rawhide lattice webbing!
                    lattice = ((px + py) % 2 == 0)
                    cv.p(px, py, C("straw", 5) if lattice else C("cha", 3))

    draw_snowshoe(33, 14)
    draw_snowshoe(37, 18)

    # 6) Coiled Hemp Alpine Climbing Rope & Steel Ice-Axe/Carabiner on Right Post Peg (x=38..46, y=15..28)
    # Peg jutting right from upright
    cv.hline(42, 45, 17, C("wood", 4))
    cv.hline(42, 45, 18, C("darkwood", 0))
    # Multi-strand braided climbing rope oval coil (cx=42, cy=22, rx=3.5, ry=5)
    for y in range(17, 28):
        for x in range(38, 47):
            d = math.hypot((x - 42.0) / 3.8, (y - 22.2) / 5.2)
            if 0.42 <= d <= 1.05:
                if d > 0.88:
                    cv.p(x, y, C("yellow", 0) if x > 42 else C("cha", 2))
                else:
                    strand = (x + y) % 2 == 0
                    cv.p(x, y, C("yellow", 4) if (strand and x <= 43) else C("yellow", 2))
    # Crimson whip-binding at top of rope coil + gleaming steel carabiner/ice-piton
    cv.hline(41, 43, 18, C("red", 3))
    cv.line(43, 22, 45, 26, C("steel", 5))
    cv.p(44, 26, C("steel", 1))
    cv.p(45, 25, C("white", 6))

    # 7) Front Spruce Trough Fascia Board & Riveted Iron Corner Brackets (Overlapping ski tails! y=39..43)
    cv.hline(4, 43, 39, C("darkwood", 0))
    for x in range(5, 43):
        cv.p(x, 40, C("wood", 5) if hnoise(x, 40, 67) > 85 else C("wood", 4))
        cv.p(x, 41, C("wood", 3))
        cv.p(x, 42, C("darkwood", 2))
    cv.hline(4, 43, 43, C("darkwood", 0))
    cv.vline(4, 39, 43, C("darkwood", 0))
    cv.vline(43, 39, 43, C("darkwood", 0))
    for bx in (5, 40):
        cv.rect(bx, 40, bx + 2, 42, C("steel", 2))
        cv.p(bx + 1, 40, C("steel", 5))
    # Crisp snow lip resting on front trough rim
    draw_snow_cushion(cv, 6, 16, 39, thickness=2, seed=68)
    draw_snow_cushion(cv, 29, 41, 39, thickness=2, seed=69)

    return cv.to_image()


# ===========================================================================
# 5. sn-f18-prop-ice-sculpted-wolf-statue.png (3x4 = 48x64px)
# ===========================================================================
def build_ice_sculpted_wolf_statue() -> Image.Image:
    cv = Canvas(48, 64)

    # 1) Grounded plinth shadow & surrounding pure snowdrifts
    cv.ellipse_under(24, 60, 20, 2.3, C("kuro", 2))
    cv.ellipse_under(23, 59, 16, 1.8, C("kuro", 1))
    draw_snow_mound(cv, 9, 59, 6, 2, seed=71)
    draw_snow_mound(cv, 39, 59, 6, 2, seed=72)

    # 2) Snow-Dusted Fjord Granite Pedestal (x=6..41, y=42..60)
    # 3/4 Top beveled granite cornice slab (y=42..47)
    cv.poly([(9, 42), (38, 42), (41, 47), (6, 47)], C("stone", 4))
    cv.hline(9, 38, 42, C("stone", 0))
    cv.line(6, 47, 9, 42, C("stone", 0))
    cv.line(38, 42, 41, 47, C("stone", 0))
    for y in range(43, 47):
        for x in range(8, 40):
            if cv.get(x, y)[3] != 0 and cv.get(x, y) != C("stone", 0):
                cv.p(x, y, C("stone", 5) if x < 25 else C("stone", 4))
    # Pedestal front cornice lip (y=47..48)
    cv.hline(6, 41, 47, C("stone", 5))
    cv.hline(6, 41, 48, C("stone", 1))
    # Recessed carved granite die block (x=8..39, y=49..56) with Frost-Diamond Knot Relief (ZERO text!)
    cv.rect(8, 49, 39, 56, C("stone", 0))
    for y in range(49, 56):
        for x in range(9, 39):
            if 50 <= y <= 55 and 13 <= x <= 34:
                # Recessed panel with symmetrical frost-crystal diamond relief in center
                d_center = abs(x - 23.5) + abs(y - 52.5) * 1.4
                d_flank = min(abs(x - 16) + abs(y - 52.5), abs(x - 31) + abs(y - 52.5))
                if d_center <= 2.3:
                    cv.p(x, y, C("glass", 5) if d_center <= 1.2 else C("stone", 5))
                elif d_flank <= 1.5:
                    cv.p(x, y, C("stone", 5))
                else:
                    cv.p(x, y, C("stone", 2) if y > 50 else C("stone", 1))
            else:
                cv.p(x, y, C("stone", 4) if x < 22 else C("stone", 2))
    # Stepped wider granite plinth base (x=6..41, y=56..60)
    cv.rect(6, 56, 41, 60, C("stone", 0))
    cv.hline(7, 40, 57, C("stone", 4))
    for x in range(7, 41):
        joint = x in (15, 24, 33)
        cv.p(x, 58, C("stone", 1) if joint else (C("stone", 3) if x < 24 else C("stone", 2)))
        cv.p(x, 59, C("stone", 1) if joint else C("stone", 2))
    # Crisp pure snow cushions on pedestal corners + small crystal icicles
    draw_snow_cushion(cv, 7, 14, 45, thickness=3, seed=73)
    draw_snow_cushion(cv, 33, 40, 45, thickness=3, seed=74)
    for ix in (11, 36):
        cv.p(ix, 48, C("glass", 6))
        cv.p(ix, 49, C("glass", 4))

    # 3) Translucent Carved Glacial-Ice Fenrir Wolf Guardian Statue (x=8..41, y=2..45)
    # Helper to shade planar glacial ice with deep refraction core, cyan mid-facets & white specular rims
    def fill_ice_poly(
        pts: list[tuple[float, float]],
        cx_ref: float,
        cy_ref: float,
        rx_ref: float,
        ry_ref: float,
        bias: int = 0,
    ) -> None:
        cv.poly(pts, C("glass", 3))
        xs_all = [p[0] for p in pts]
        ys_all = [p[1] for p in pts]
        x0, x1 = max(0, int(min(xs_all)) - 1), min(cv.w - 1, int(max(xs_all)) + 1)
        y0, y1 = max(0, int(min(ys_all)) - 1), min(cv.h - 1, int(max(ys_all)) + 1)
        # Snapshot mask for clean planar bevel + inner refraction core
        mask = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if cv.get(x, y) == C("glass", 3)}
        for x, y in mask:
            n_up = (x, y - 1) in mask
            n_dn = (x, y + 1) in mask
            n_lt = (x - 1, y) in mask
            n_rt = (x + 1, y) in mask
            if not (n_up and n_dn and n_lt and n_rt):
                # Outer faceted contour: bright white/ice-cyan on top-left lit edge, deep sapphire on bottom-right!
                if not n_up or not n_lt:
                    cv.p(x, y, C("white", 6) if (not n_up and x < cx_ref + 2) else C("glass", 6))
                else:
                    cv.p(x, y, C("glass", 0) if not n_dn else C("glass", 1))
            else:
                # Interior translucent glacier refraction: deeper sapphire core + diagonal crystal cleavage planes!
                dx_n = (x - cx_ref) / max(1.0, rx_ref)
                dy_n = (y - cy_ref) / max(1.0, ry_ref)
                r_norm = math.hypot(dx_n, dy_n)
                facet = ((x * 2 + y) // 4) % 3
                if r_norm < 0.48:
                    # Deep abyssal sapphire refraction core inside thick ice mass
                    lvl = max(1, min(5, 2 + bias + (1 if facet == 0 else 0)))
                    cv.p(x, y, C("glass", lvl))
                elif dx_n + dy_n < -0.25:
                    cv.p(x, y, C("glass", 6) if facet == 0 else C("glass", 5))
                elif dx_n + dy_n < 0.45:
                    cv.p(x, y, C("glass", max(2, min(6, 4 + bias))))
                else:
                    cv.p(x, y, C("glass", max(1, min(5, 2 + bias))))

    # A) Jagged Glacial Ice Crag Base on Pedestal Top (x=11..37, y=38..45)
    fill_ice_poly([(11, 45), (14, 39), (24, 38), (34, 40), (37, 45)], 24, 42, 11, 4, bias=0)

    # B) Sweeping Crystalline Plumed Wolf Tail curling up on right (x=29..41, y=22..43)
    fill_ice_poly(
        [(28, 39), (33, 35), (35, 28), (39, 22), (41, 27), (40, 35), (36, 42), (30, 43)],
        35, 33, 5, 9, bias=1,
    )
    # Secondary spiky ice-fur plumes on tail outer curve
    cv.poly([(38, 25), (41, 23), (40, 28)], C("white", 6))
    cv.poly([(39, 30), (42, 29), (40, 34)], C("glass", 6))

    # C) Seated Muscular Haunches & Arched Back (x=19..34, y=22..43)
    fill_ice_poly(
        [(19, 24), (27, 21), (33, 28), (34, 38), (31, 43), (23, 43), (20, 35)],
        27, 33, 7, 9, bias=0,
    )

    # D) Broad Proud Fenrir Chest & Jagged Frost-Mane Ruff (x=11..28, y=15..34)
    fill_ice_poly(
        [(13, 16), (25, 15), (29, 22), (26, 32), (16, 34), (11, 26)],
        19, 24, 8, 8, bias=1,
    )
    # Jagged crystalline mane spikes flaring right/back from neck & shoulder (x=24..34, y=10..24)
    mane_spikes = [
        [(23, 12), (31, 9), (27, 16)],
        [(25, 16), (34, 14), (28, 21)],
        [(25, 20), (33, 20), (27, 25)],
        [(12, 23), (8, 25), (13, 28)],   # Left chest ruff spike
        [(13, 28), (9, 31), (15, 32)],   # Lower chest ruff spike
    ]
    for sp in mane_spikes:
        fill_ice_poly(sp, 25, 18, 5, 4, bias=1)

    # E) Two Planted Sculpted Forelegs & Claws gripping ice crag (x=13..24, y=30..45)
    # Left (sunlit forward) foreleg
    fill_ice_poly([(13, 30), (17, 30), (17, 43), (12, 44), (12, 41)], 15, 37, 3, 6, bias=1)
    # Right foreleg
    fill_ice_poly([(19, 31), (23, 31), (23, 44), (18, 44), (18, 41)], 21, 37, 3, 6, bias=0)
    # Razor-sharp icy paw claws on pedestal crag
    for claw_x in (12, 14, 16, 18, 20, 22):
        cv.p(claw_x, 44, C("white", 6))
        cv.p(claw_x, 45, C("glass", 1))

    # F) Noble Fierce 3/4 Fenrir Wolf Head, Pointed Ears & Fanged Snout (x=8..26, y=2..18)
    # Back/right pointed wolf ear (x=20..25, y=2..9)
    fill_ice_poly([(20, 8), (23, 2), (25, 9)], 22, 6, 2.5, 3.5, bias=0)
    # Cranium & cheek-ruff (x=12..25, y=6..17)
    fill_ice_poly([(13, 7), (23, 6), (26, 12), (23, 17), (13, 17)], 19, 12, 6, 5, bias=1)
    # Front/left sunlit pointed wolf ear (x=13..18, y=2..8)
    fill_ice_poly([(13, 8), (15, 2), (18, 8)], 15, 6, 2.5, 3.5, bias=1)
    cv.p(15, 4, C("glass", 2))
    cv.p(15, 5, C("glass", 3))
    # Sculpted wolf snout/muzzle projecting 3/4 front-left (x=8..16, y=10..17)
    fill_ice_poly([(8, 12), (15, 9), (16, 14), (9, 15)], 12, 12, 4, 2.5, bias=1)
    # Lower fanged jaw slightly parted in guardian snarl (x=9..16, y=15..18)
    cv.hline(9, 15, 16, C("glass", 5))
    cv.hline(10, 15, 17, C("glass", 1))
    cv.p(9, 15, C("white", 6))   # Gleaming upper canine fang!
    cv.p(11, 15, C("white", 6))  # Second fang!
    cv.p(8, 12, C("glass", 0))   # Crisp sculpted wolf nose tip
    cv.p(9, 12, C("glass", 1))

    # Piercing glowing glacial-white eyes set in deep sapphire sockets
    cv.rect(14, 10, 16, 11, C("glass", 0))
    cv.p(15, 10, C("white", 6))
    cv.p(14, 11, C("glass", 6))
    cv.p(11, 10, C("white", 6))

    # G) Seamless Monolithic Glacier-Facet Blending across Throat & Chest-Shoulder Joints
    # Dissolve polygon seam between head/jaw and upper neck ruff (x=13..23, y=16..19)
    for y in range(16, 20):
        for x in range(13, 24):
            if cv.get(x, y)[3] != 0:
                if x <= 15:
                    cv.p(x, y, C("glass", 6) if x == 13 else C("glass", 5))
                elif x <= 20:
                    cv.p(x, y, C("glass", 4) if (x + y) % 3 != 0 else C("glass", 3))
                else:
                    cv.p(x, y, C("glass", 2))
    # Dissolve horizontal shoulder seam at top of forelegs (x=13..23, y=29..32) into vertical facets
    for y in range(29, 33):
        for x in range(13, 17):
            cv.p(x, y, C("white", 6) if x == 13 else (C("glass", 5) if x == 14 else C("glass", 4)))
        for x in range(19, 23):
            cv.p(x, y, C("glass", 5) if x == 19 else (C("glass", 4) if x == 20 else C("glass", 2)))
    # Deep sapphire recess between left & right forelegs (x=17..18, y=31..43)
    for y in range(31, 44):
        cv.p(17, y, C("glass", 1) if y < 38 else C("glass", 0))
        cv.p(18, y, C("glass", 2) if y < 36 else C("glass", 1))

    # Internal crystalline refraction veins (diagonal specular glints across chest & haunch)
    cv.line(15, 20, 20, 25, C("coolwhite", 5))
    cv.line(17, 24, 22, 29, C("white", 6))
    cv.line(24, 27, 29, 33, C("glass", 6))
    cv.line(33, 30, 37, 26, C("white", 6))

    return cv.to_image()


# ===========================================================================
# 6. sn-f18-prop-expedition-canvas-tent.png (4x3 = 64x48px)
# ===========================================================================
def build_expedition_canvas_tent() -> Image.Image:
    cv = Canvas(64, 48)

    # 1) Grounded cool slate shadows & shoveled snow threshold path
    cv.ellipse_under(32, 43, 27, 3.6, C("kuro", 2))
    cv.ellipse_under(32, 42, 22, 2.5, C("kuro", 1))
    # Shoveled frost-stone entrance threshold in center (x=24..39, y=40..44)
    for y in range(40, 45):
        for x in range(24 + (y - 40), 40 - (y - 40)):
            cv.p(x, y, C("stone", 3) if (x + y) % 3 != 0 else C("coolwhite", 2))

    # 2) Broad 3/4 Sloped Waxed-Canvas Ridge Roof & Side Skirt Walls (x=10..53, y=10..40)
    # Ridge runs x=13..50 at y=10; eaves spread to x=9..54 at y=26 (generous 17px 3/4 roof plane!)
    for y in range(10, 27):
        t = (y - 10) / 16.0
        x0 = int(round(13 - t * 4.0))
        x1 = int(round(50 + t * 4.0))
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 10:
                cv.p(x, y, C("straw", 0))
            elif y == 11:
                # Reinforced stitched canvas ridge cap band
                cv.p(x, y, C("straw", 5) if x < 38 else C("straw", 4))
            else:
                # Oiled expedition canvas with stitched panel seams & top-left sunlight gradient
                seam = x in (20, 31, 43)
                lit = 4 if (x < 28 and y < 20) else (3 if x < 42 else 2)
                if hnoise(x, y, 81) > 205 and lit < 5:
                    lit += 1
                cv.p(x, y, C("straw", max(1, lit - 1)) if seam else C("straw", lit))

    # Crimson & navy expedition identification trim stripe along lower roof eaves (y=24..25)
    for x in range(10, 54):
        if x not in (9, 54):
            cv.p(x, 24, C("red", 3) if x < 34 else C("red", 2))
            cv.p(x, 25, C("navy", 2))

    # Vertical lower canvas side-walls below eaves (x=10..53, y=26..39)
    cv.hline(9, 54, 26, C("straw", 0))
    for y in range(27, 40):
        for x in range(10, 54):
            if x in (10, 53):
                cv.p(x, y, C("straw", 0))
            elif x in (20, 43):
                cv.p(x, y, C("straw", 1))
            else:
                cv.p(x, y, C("straw", 2) if x < 32 else C("straw", 1))

    # Crossed Nordic spruce scissor ridge-poles jutting cleanly above both ridge ends!
    for rx_end in (13, 50):
        cv.line(rx_end - 2, 7, rx_end + 1, 10, C("wood", 4))
        cv.line(rx_end + 2, 7, rx_end - 1, 10, C("wood", 3))
        cv.p(rx_end - 2, 6, C("darkwood", 0))
        cv.p(rx_end + 2, 6, C("darkwood", 0))
        cv.rect(rx_end - 1, 9, rx_end + 1, 10, C("cha", 4))  # Hemp rope lashing at ridge apex!

    # Stitched tanned-leather grommet patches along lower eaves where guy-wires anchor
    for gx_patch in (11, 20, 43, 51):
        cv.rect(gx_patch, 23, gx_patch + 1, 25, C("cha", 3))
        cv.p(gx_patch, 24, C("orange", 4))  # Brass grommet eyelet

    # Crisp windblown pure snow patches resting on ridge & roof corners (ZERO yellow!)
    draw_snow_cushion(cv, 15, 26, 10, thickness=3, seed=82)
    draw_snow_cushion(cv, 10, 18, 22, thickness=3, seed=83)
    draw_snow_cushion(cv, 46, 53, 22, thickness=3, seed=84)

    # 3) Parted Peaked A-Frame Entrance Vestibule & Cozy Interior (x=21..42, y=15..40)
    # Peaked dormer gable rises at (31.5, 15) down to (21, 27) & (42, 27), opening to y=40
    for y in range(15, 41):
        if y <= 27:
            hw = int(round((y - 15) * (10.5 / 12.0)))
        else:
            hw = 10
        lx = 32 - hw
        rx = 31 + hw
        for x in range(lx, rx + 1):
            dist_edge = min(x - lx, rx - x)
            if dist_edge == 0 or y == 15:
                cv.p(x, y, C("darkwood", 0))
            elif dist_edge <= 3:
                # Rolled-back storm flaps tied with crimson cord on left & right!
                flap_lit = 4 if x < 32 else 3
                if y in (26, 33) and dist_edge in (1, 2):
                    cv.p(x, y, C("red", 4) if x < 32 else C("red", 3))  # Crimson tie-back toggle!
                else:
                    cv.p(x, y, C("cream", flap_lit) if dist_edge == 2 else C("straw", flap_lit - 1))
            else:
                # Warm sheltered expedition interior: upright ridge pole, red wool bedroll & supply crate
                if x == 32 and y < 38:
                    cv.p(x, y, C("wood", 4))  # Central spruce tent pole
                elif x == 33 and y < 38:
                    cv.p(x, y, C("darkwood", 1))
                elif y >= 33 and x < 31:
                    # Rolled crimson wool sleeping bag inside left
                    cv.p(x, y, C("red", 3) if y < 36 else C("red", 2))
                elif y >= 32 and x > 33:
                    # Wooden expedition ration crate inside right, lit by lantern
                    cv.p(x, y, C("cha", 5) if y == 32 else C("cha", 3))
                else:
                    # Deep cozy tent shadow warmed slightly near left lantern
                    cv.p(x, y, C("darkwood", 2) if (x < 29 and 26 <= y <= 34) else C("darkwood", 0))

    # 4) Iron Stovepipe Chimney with Flashing Jack, Spark Cap & Steam Puffs (x=40..49, y=1..19)
    # Riveted square steel roof-flashing heat shield on right slope (x=41..48, y=14..18)
    cv.rect(41, 14, 48, 18, C("steel", 1))
    cv.rect(42, 15, 47, 17, C("steel", 3))
    cv.p(42, 15, C("steel", 5))
    cv.p(47, 15, C("steel", 5))
    # Vertical dark iron stovepipe rising through flashing (x=43..46, y=5..16)
    for y in range(5, 17):
        cv.p(43, y, C("kuro", 0))
        cv.p(44, y, C("steel", 4) if y != 10 else C("orange", 3))  # Warm glowing stove seam at y=10!
        cv.p(45, y, C("kuro", 2) if y != 10 else C("orange", 4))
        cv.p(46, y, C("kuro", 0))
    # Conical iron rain/spark-arrestor cap (x=41..48, y=3..5)
    cv.hline(43, 46, 3, C("steel", 5))
    cv.hline(41, 48, 4, C("kuro", 2))
    cv.p(42, 4, C("steel", 5))
    # Delicate crisp puffs of white stove steam drifting up-right (y=0..3)
    cv.disc(46, 1, 1.2, C("coolwhite", 4))
    cv.p(46, 1, C("white", 6))
    cv.p(49, 0, C("coolwhite", 5))
    cv.p(50, 1, C("coolwhite", 3))

    # 5) Taut Diagonal Guy-Wires, Pennant Knots & Driven Spruce Tent Stakes (both flanks!)
    guy_lines = [
        # (eave_x, eave_y, stake_x, stake_y)
        (11, 21, 2, 36),
        (10, 26, 4, 41),
        (52, 21, 61, 36),
        (53, 26, 59, 41),
    ]
    for gx0, gy0, gx1, gy1 in guy_lines:
        cv.line(gx0, gy0, gx1, gy1, C("straw", 4))
        # Red visibility knot/ribbon mid-wire so guy lines read sharply against snow!
        mx, my = (gx0 + gx1) // 2, (gy0 + gy1) // 2
        cv.p(mx, my, C("red", 4))
        cv.p(mx, my + 1, C("red", 2))
        # Angled iron-banded spruce tent stake driven into small snow mound
        draw_snow_mound(cv, gx1, gy1 + 2, 3, 2, seed=gx1 + gy1)
        cv.vline(gx1, gy1 - 2, gy1 + 1, C("wood", 4))
        cv.vline(gx1 + (1 if gx1 < 32 else -1), gy1 - 2, gy1 + 1, C("darkwood", 0))
        cv.p(gx1, gy1 - 2, C("steel", 5))

    # 6) Heavy Snow-Banked Flaps & Sod-Cloth Skirts along Tent Base (left & right of entrance)
    draw_snow_mound(cv, 13, 41, 6, 4, seed=86)
    draw_snow_mound(cv, 20, 42, 5, 3, seed=87)
    draw_snow_mound(cv, 43, 42, 5, 3, seed=88)
    draw_snow_mound(cv, 50, 41, 6, 4, seed=89)

    # 7) Warm Glowing Brass Expedition Lantern Hung at Entrance Post (x=17..23, y=25..36)
    # Short angled spruce bracket arm jutting from entrance frame (x=19..23, y=25)
    cv.hline(19, 23, 25, C("wood", 4))
    cv.p(20, 26, C("steel", 4))
    # Brass lantern hood (x=18..22, y=27..28)
    cv.hline(19, 21, 27, C("orange", 4))
    cv.hline(18, 22, 28, C("orange", 2))
    # Radiant golden flame glass globe (x=18..22, y=29..33)
    for y in range(29, 34):
        for x in range(18, 23):
            if x in (18, 22):
                cv.p(x, y, C("cha", 2))
            elif x == 20 and y in (30, 31):
                cv.p(x, y, C("white", 6))
            elif abs(x - 20) <= 1 and 29 <= y <= 32:
                cv.p(x, y, C("orange", 5))
            else:
                cv.p(x, y, C("orange", 4))
    # Brass base pan (x=18..22, y=34) + warm amber light cast on adjacent snow mound!
    cv.hline(18, 22, 34, C("orange", 3))
    cv.hline(19, 21, 35, C("cha", 1))
    cv.p(19, 38, C("orange", 5))
    cv.p(20, 38, C("orange", 4))
    cv.p(21, 39, C("cha", 6))

    # 8) Strapped Leather Expedition Rucksack resting against right entrance flap (x=41..46, y=31..39)
    cv.rect(41, 32, 46, 38, C("darkwood", 0))
    for y in range(33, 38):
        for x in range(42, 46):
            cv.p(x, y, C("cha", 4) if (x <= 43 and y <= 35) else C("cha", 2))
    # Rolled grey wool blanket strapped atop rucksack + brass buckle
    cv.hline(41, 46, 31, C("stone", 4))
    cv.hline(42, 45, 32, C("stone", 2))
    cv.p(43, 35, C("orange", 4))
    cv.p(45, 35, C("orange", 3))

    return cv.to_image()


# ===========================================================================
# Metadata, Staging Verification & CLI Entrypoint
# ===========================================================================
METADATA_F38 = [
    {
        "id": "sn-f18-prop-viking-shield-weapon-rack",
        "name": "눈덮인 노르드 원형방패·수염도끼·창 무기 거치대",
        "type": "prop",
        "w": 4,
        "h": 2,
        "tags": [
            "snow-north",
            "prop",
            "viking",
            "shield",
            "weapon-rack",
            "axe",
            "spear",
            "defense",
        ],
        "description": "순백 눈더미와 고드름이 얹힌 가문비나무 A자형 거치대에 채색된 노르드 원형 나무방패 3점과 수염 전투도끼, 강철 창이 정갈하게 꽂힌 바이킹 마을 방어 무기대",
    },
    {
        "id": "sn-f18-prop-fjord-harbor-winch-crane",
        "name": "피오르 부두 눈쌓인 통나무·쇠사슬 윈치 기중기와 작살 상자",
        "type": "prop",
        "w": 4,
        "h": 4,
        "tags": [
            "snow-north",
            "prop",
            "harbor",
            "fjord",
            "crane",
            "winch",
            "barrel",
            "harpoon",
        ],
        "description": "화강암 회전 초석 위 톱니 윈치와 쇠사슬 도르래로 그물 씌운 오크통을 들어 올리고, 발치에 고래뼈 미늘 작살과 밧줄 상자가 놓인 눈 덮인 피오르 항구 목조 기중기",
    },
    {
        "sn_note": None,
        "id": "sn-f18-prop-snow-street-lantern",
        "name": "용머리 조각 가문비나무·연철 설원 가로등",
        "type": "prop",
        "w": 2,
        "h": 4,
        "tags": [
            "snow-north",
            "prop",
            "lantern",
            "streetlamp",
            "dragon",
            "wrought-iron",
            "glow",
        ],
        "description": "눈 쌓인 화강암 기단과 노르드 용머리 조각 팔목에 연철 S자 브래킷으로 매달려 따스한 황금빛 불빛을 밝히는 설원 마을 가로등",
    },
    {
        "id": "sn-f18-prop-ski-snowshoe-rack",
        "name": "산장 처마 물푸레나무 스키·가죽 설피·등반 밧줄 거치대",
        "type": "prop",
        "w": 3,
        "h": 3,
        "tags": [
            "snow-north",
            "prop",
            "ski",
            "snowshoe",
            "rack",
            "rope",
            "expedition",
            "cabin",
        ],
        "description": "눈 배수 구유가 달린 가문비나무 거치대에 휘어진 물푸레나무 스키 두 쌍과 스키폴, 생가죽 그물 설피 한 쌍, 사리 감은 등반 밧줄이 걸린 북방 산장 소품",
    },
    {
        "id": "sn-f18-prop-ice-sculpted-wolf-statue",
        "name": "반투명 청빙 조각 펜리르 수호 늑대 얼음상",
        "type": "prop",
        "w": 3,
        "h": 4,
        "tags": [
            "snow-north",
            "prop",
            "statue",
            "wolf",
            "fenrir",
            "ice-sculpture",
            "glacial",
            "pedestal",
        ],
        "description": "서리 결정 부조가 새겨진 눈 덮인 화강암 좌대 위에 사파이어 빙하 굴절광과 예리한 얼음 갈기를 빛내며 앉아 있는 반투명 청빙 펜리르 수호 늑대상",
    },
    {
        "id": "sn-f18-prop-expedition-canvas-tent",
        "name": "북극 탐험대 눈둑 캔버스 천막과 연통·황동 등불",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": [
            "snow-north",
            "prop",
            "tent",
            "expedition",
            "arctic",
            "stovepipe",
            "lantern",
            "camp",
        ],
        "description": "팽팽한 버팀줄 말뚝과 두툼한 순백 눈둑으로 치마자락을 고정하고 무쇠 난로 연통에서 하얀 김이 피어오르며 입구에 따스한 황동 등불이 걸린 북극 탐험대 박공 천막",
    },
]
# Strip any None helper keys cleanly
METADATA_F38 = [{k: v for k, v in item.items() if v is not None} for item in METADATA_F38]

BUILDERS: list[tuple[str, Callable[[], Image.Image], tuple[int, int]]] = [
    ("sn-f18-prop-viking-shield-weapon-rack.png", build_viking_shield_weapon_rack, (64, 32)),
    ("sn-f18-prop-fjord-harbor-winch-crane.png", build_fjord_harbor_winch_crane, (64, 64)),
    ("sn-f18-prop-snow-street-lantern.png", build_snow_street_lantern, (32, 64)),
    ("sn-f18-prop-ski-snowshoe-rack.png", build_ski_snowshoe_rack, (48, 48)),
    ("sn-f18-prop-ice-sculpted-wolf-statue.png", build_ice_sculpted_wolf_statue, (48, 64)),
    ("sn-f18-prop-expedition-canvas-tent.png", build_expedition_canvas_tent, (64, 48)),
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

    with tempfile.TemporaryDirectory(prefix="ogv2_f38_sn_props_b_") as tmp_str:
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
            if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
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
    meta_out.write_text(json.dumps(METADATA_F38, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[META] Wrote {len(METADATA_F38)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
