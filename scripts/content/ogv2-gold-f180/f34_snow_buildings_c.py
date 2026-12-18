#!/usr/bin/env python3
"""OGv2 Gold Standard Floor-180 (F34) — Snow-North Signature Buildings C.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/snow-north.json`
(`pv=0, av=0, #000000=0` — crisp pure snow white & cold Nordic spruce, ZERO yellow cast)
with material-colored ramp[0] contours, rich 3/4 top-plane roof/dome architecture
(35-42% height), tactile notched spruce logs, glacial ice masonry, icicles, fjord
granite foundations, warm hearth/lantern accents, and zero-text Nordic Pictogram
Plaques (`방식 1` + `signSlot`).

Generates 3 Snow-North buildings (280-360 lines of dedicated pixel craft per sprite):
  1. sn-f18-bld-husky-sled-kennel.png     (6x5 = 96x80px) — Arctic Dog-Sled Post & Timber Kennel Barn
  2. sn-f18-bld-nordic-log-cabin-a.png    (5x5 = 80x80px) — Cozy Snow-Mantled Nordic Log Cottage
  3. sn-f18-bld-glacial-ice-igloo-dome.png(5x5 = 80x80px) — Expedition Block-Cut Glacial Ice Shelter & Timber Airlock
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
DEFAULT_OUT_DIR = ROOT / "tiledata" / "snow-north" / "ogv2-f180" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with ramp-aware shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            # Never auto-shift into yellow ramp so snow/spruce stays 100% crisp & cold
            if rname == "yellow":
                continue
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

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

    def darken(self, x: int, y: int, steps: int = 1, floor_idx: int = 0) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, max(floor_idx, idx - steps))

    def brighten(self, x: int, y: int, steps: int = 1) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, idx + steps)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        im.save(path, format="PNG")


def _draw_snow_mound(
    cv: Canvas,
    x0: int,
    x1: int,
    y_base: int,
    peak_h: int,
    seed: int = 1,
    under_only: bool = False,
) -> None:
    """Sculpt a crisp pure-white & frost-blue snowbank pillow with zero yellow cast."""
    span = max(1, x1 - x0)
    for x in range(x0, x1 + 1):
        u = (x - x0) / span
        arch = math.sin(u * math.pi)
        wobble = ((_hnoise(x // 3, y_base, seed) % 3) - 1) * 0.45
        h_col = max(1, int(round(peak_h * (arch ** 0.75) + wobble)))
        y_top = y_base - h_col + 1
        for y in range(y_top, y_base + 1):
            dy = y - y_top
            if dy == 0:
                col = C("white", 6) if u < 0.68 else C("white", 5)
            elif dy == 1:
                col = C("white", 5) if u < 0.58 else C("coolwhite", 4)
            elif y == y_base:
                col = C("coolwhite", 1) if u > 0.65 else C("coolwhite", 2)
            elif dy >= h_col - 2:
                col = C("coolwhite", 2) if u > 0.55 else C("white", 3)
            else:
                col = C("white", 4) if ((x + y) % 5 != 0) else C("coolwhite", 4)
            if under_only:
                cv.p_under(x, y, col)
            else:
                cv.p(x, y, col)


def _draw_eave_icicles(
    cv: Canvas, x0: int, x1: int, y_eave: int, seed: int = 7
) -> None:
    """Paint sparkling frost-blue & pure-white icicles along a snow eave."""
    x = x0
    while x <= x1:
        n = _hnoise(x, y_eave, seed)
        length = 2 + (n % 5)  # 2..6 px icicle points
        if n % 7 == 0:
            length = 1
        for dy in range(length):
            yy = y_eave + dy
            if dy == 0:
                col = C("white", 6) if (x % 2 == 0) else C("coolwhite", 4)
            elif dy == length - 1:
                col = C("glass", 6) if length >= 4 else C("coolwhite", 5)
            elif dy == 1:
                col = C("coolwhite", 5) if (x % 3 != 0) else C("glass", 5)
            else:
                col = C("glass", 5) if dy < length - 2 else C("glass", 6)
            cv.p(x, yy, col)
        # Subtle secondary shoulder pixel between longer icicles
        if length >= 4 and x + 1 <= x1:
            cv.p(x + 1, y_eave, C("coolwhite", 3))
            cv.p(x + 1, y_eave + 1, C("glass", 4))
            x += 2
        else:
            x += 2 if (n % 3 == 0) else 1


def _draw_hanging_brass_lantern(cv: Canvas, cx: int, ty: int) -> None:
    """Paint a warm forged-iron & brass eave lantern with golden light halo."""
    # Soft warm radial cast onto surrounding spruce wall
    for dy in range(-2, 8):
        for dx in range(-4, 5):
            dist = abs(dx) + abs(dy - 3)
            if 3 <= dist <= 5:
                cv.brighten(cx + dx, ty + dy, steps=1)
    # Iron bracket & chain
    cv.hline(cx - 1, cx + 1, ty, C("steel", 1))
    cv.p(cx, ty + 1, C("steel", 2))
    # Brass lantern cap
    cv.hline(cx - 2, cx + 2, ty + 2, C("orange", 2))
    cv.hline(cx - 1, cx + 1, ty + 1, C("orange", 3))
    # Glowing glass cage
    cv.rect(cx - 2, ty + 3, cx + 2, ty + 5, C("orange", 3))
    cv.rect(cx - 1, ty + 3, cx + 1, ty + 5, C("orange", 4))
    cv.p(cx, ty + 4, C("orange", 5))
    cv.p(cx - 1, ty + 3, C("white", 6))
    # Side iron ribs & bottom finial
    cv.vline(cx - 2, ty + 3, ty + 5, C("darkwood", 1))
    cv.vline(cx + 2, ty + 3, ty + 5, C("darkwood", 1))
    cv.hline(cx - 1, cx + 1, ty + 6, C("steel", 1))
    cv.p(cx, ty + 7, C("steel", 0))


# ==============================================================================
# 1. sn-f18-bld-husky-sled-kennel.png (6x5 tiles = 96x80px)
#    Arctic Dog-Sled Post & Timber Kennel Barn + Sled-Runner & Pawprint Pictogram
# ==============================================================================
def build_husky_sled_kennel() -> Canvas:
    cv = Canvas(96, 80)

    # 1. Ground contact shadow under kennel barn & parked right-hand sled
    for y in range(73, 80):
        for x in range(4, 94):
            if y == 79 and (x < 8 or x > 90):
                continue
            cv.p(x, y, C("pavement", 1) if y <= 76 else C("coolwhite", 1))

    # 2. Fjord granite foundation plinth (x=7..88, y=70..76)
    cv.rect(7, 70, 88, 76, C("stone", 1))
    course_splits = (15, 25, 33, 62, 71, 80)
    for y in range(70, 76):
        for x in range(8, 88):
            if y in (70, 73):
                col = C("stone", 0) if y == 73 else C("stone", 3)
            else:
                h = _hnoise(x // 4, y // 3, 19)
                col = C("stone", 2 + (h % 3))
            cv.p(x, y, col)
        for sx in course_splits:
            cv.p(sx + ((y // 3) % 2), y, C("stone", 0))
    cv.vline(7, 70, 76, C("stone", 0))
    cv.vline(88, 70, 76, C("stone", 0))

    # 3. Main Cold Nordic Dark-Spruce Barn Wall (x=7..88, y=31..70)
    #    Vertical weathered spruce board-and-batten siding
    for y in range(31, 71):
        eave_shade = 2 if y <= 34 else (1 if y <= 37 else 0)
        for x in range(7, 89):
            plank_id = (x - 7) // 4
            in_plank = (x - 7) % 4
            h = _hnoise(plank_id, y // 6, 31)
            if in_plank == 0:
                # Batten seam shadow
                idx = max(0, 1 - min(1, eave_shade))
                col = C("darkwood", idx)
            elif in_plank == 1:
                # Sunlit left edge of spruce board
                idx = max(1, 4 - eave_shade + (1 if (h % 5 == 0 and x < 55) else 0))
                col = C("wood", idx)
            elif in_plank == 2:
                idx = max(1, 3 - eave_shade + (h % 2))
                col = C("wood", idx)
            else:
                idx = max(1, 2 - min(1, eave_shade))
                col = C("darkwood", idx + 1)
            cv.p(x, y, col)

    # Heavy horizontal notched tie-beams & vertical corner/bay spruce posts
    for by in (32, 47, 69):
        cv.hline(7, 88, by, C("darkwood", 1))
        cv.hline(7, 88, by + 1, C("wood", 4 if by == 47 else 3))
        cv.hline(7, 88, by + 2, C("darkwood", 2))
    for px0 in (7, 30, 63, 85):
        for y in range(31, 71):
            cv.p(px0, y, C("darkwood", 0))
            cv.p(px0 + 1, y, C("wood", 4 if px0 < 65 else 3))
            cv.p(px0 + 2, y, C("wood", 3 if px0 < 65 else 2))
            cv.p(px0 + 3, y, C("darkwood", 1))
        # Iron bolt plates at beam intersections
        for by in (33, 48, 68):
            cv.p(px0 + 1, by, C("steel", 4))
            cv.p(px0 + 2, by, C("steel", 2))

    # Protruding notched log ends on left & right barn corners (x=5..7, x=88..90)
    for ly in (35, 41, 47, 53, 59, 65):
        # Left saddle-notched log butts
        cv.rect(5, ly, 7, ly + 3, C("darkwood", 1))
        cv.rect(5, ly + 1, 6, ly + 2, C("cedar", 4))
        cv.p(5, ly + 1, C("cedar", 5))
        # Right saddle-notched log butts
        cv.rect(88, ly, 90, ly + 3, C("darkwood", 0))
        cv.rect(89, ly + 1, 90, ly + 2, C("cedar", 3))
        cv.p(89, ly + 1, C("cedar", 4))

    # 4. Upper Side Windows (Left x=13..24, Right x=70..81, y=36..45) with Barn-Red Trim
    for wx0 in (13, 70):
        # Outer dark frame & crimson shutters
        cv.rect(wx0 - 3, 36, wx0 + 14, 45, C("darkwood", 0))
        # Left & right barn-red shutters (3px wide each)
        for sx in (wx0 - 2, wx0 + 11):
            cv.rect(sx, 37, sx + 2, 44, C("red", 2))
            cv.vline(sx, 37, 44, C("red", 3))
            cv.hline(sx, sx + 2, 39, C("red", 1))
            cv.hline(sx, sx + 2, 42, C("red", 1))
        # Warm lit 4-pane glass interior
        cv.rect(wx0 + 1, 37, wx0 + 10, 44, C("darkwood", 1))
        for gy in range(38, 44):
            for gx in range(wx0 + 2, wx0 + 10):
                dist = abs(gx - (wx0 + 5.5)) + abs(gy - 40.5)
                if dist < 2.5:
                    cv.p(gx, gy, C("orange", 5))
                elif dist < 4.2:
                    cv.p(gx, gy, C("orange", 4))
                else:
                    cv.p(gx, gy, C("orange", 3))
        # Mullion crossbars
        cv.vline(wx0 + 5, 37, 44, C("darkwood", 1))
        cv.vline(wx0 + 6, 37, 44, C("wood", 3))
        cv.hline(wx0 + 1, wx0 + 10, 40, C("darkwood", 1))
        # Snow-dusted wooden sill
        cv.hline(wx0 - 3, wx0 + 14, 45, C("white", 5))
        cv.hline(wx0 - 2, wx0 + 13, 46, C("coolwhite", 3))

    # 5. Central Double Kennel-Post Barn Doors (x=34..61, y=49..75, aligned to dx=2..3)
    cv.rect(33, 48, 62, 75, C("darkwood", 0))
    cv.hline(33, 62, 48, C("cedar", 4))
    cv.hline(34, 61, 49, C("darkwood", 1))
    # Two sturdy Nordic cedar & barn-red door leaves (left: 35..47, right: 48..60)
    for y in range(50, 74):
        for x in range(35, 61):
            if x in (47, 48):
                cv.p(x, y, C("darkwood", 0) if x == 47 else C("darkwood", 2))
                continue
            rel = (x - 35) % 3
            if 51 <= y <= 58 and ((37 <= x <= 44) or (51 <= x <= 58)):
                # Warm kennel interior visible behind iron grate bars
                if (x % 2) == 0:
                    cv.p(x, y, C("steel", 1))
                else:
                    cv.p(x, y, C("orange", 4 if y <= 55 else 3))
            else:
                # Lower crimson-trimmed seasoned cedar door planks
                if y in (50, 59, 60, 72, 73):
                    cv.p(x, y, C("red", 3 if y in (50, 60) else 2))
                elif rel == 0:
                    cv.p(x, y, C("cha", 2))
                elif rel == 1:
                    cv.p(x, y, C("cha", 4 if x < 50 else 3))
                else:
                    cv.p(x, y, C("cha", 3))
    # Forged iron strap hinges & brass ring handles
    for hy in (59, 69):
        cv.hline(35, 43, hy, C("steel", 2))
        cv.hline(35, 42, hy + 1, C("steel", 4))
        cv.hline(52, 60, hy, C("steel", 2))
        cv.hline(53, 60, hy + 1, C("steel", 3))
    cv.rect(45, 63, 46, 65, C("orange", 4))
    cv.rect(49, 63, 50, 65, C("orange", 4))
    # Small arched husky kennel flap hatch in lower right door leaf (x=52..58, y=65..73)
    cv.rect(52, 65, 58, 73, C("darkwood", 0))
    cv.rect(53, 66, 57, 73, C("soil", 2))
    cv.hline(53, 57, 66, C("soil", 4))
    cv.hline(53, 57, 69, C("soil", 1))
    # Cleared granite threshold steps at south doorway (x=32..63, y=74..78)
    cv.rect(32, 74, 63, 78, C("stone", 1))
    cv.hline(33, 62, 74, C("stone", 5))
    cv.hline(33, 62, 75, C("stone", 4))
    cv.hline(32, 63, 76, C("stone", 2))
    cv.hline(33, 62, 77, C("stone", 4))
    for sx in (40, 48, 56):
        cv.vline(sx, 74, 77, C("stone", 1))

    # 6. CRITICAL NORDIC PICTOGRAM PLAQUE (`signSlot`: dx=2, dy=2, w=2, h=1 -> x=32..63, y=32..47)
    #    ZERO text/letters! Crisp Sled-Runner (left) + Husky Pawprint (right)
    cv.rect(33, 35, 62, 47, C("darkwood", 0))
    cv.rect(34, 36, 61, 46, C("cedar", 4))
    cv.hline(34, 61, 36, C("cedar", 5))
    cv.hline(34, 61, 46, C("wood", 2))
    # Forged-iron corner brackets with bright rivets
    for bx, by in ((34, 36), (59, 36), (34, 44), (59, 44)):
        cv.rect(bx, by, bx + 2, by + 2, C("steel", 2))
        cv.p(bx + 1, by + 1, C("steel", 5))
    # Deep midnight-navy slate plaque field (x=36..59, y=37..45)
    cv.rect(36, 37, 59, 45, C("ink", 0))
    cv.rect(37, 38, 58, 44, C("ink", 1))
    # Subtle slate divider at x=48
    cv.vline(48, 38, 44, C("kuro", 2))
    # Left Pictogram (x=37..46, y=38..44): Crisp Arctic Sled Runner Profile
    # Upturned curved front bow on left (x=37..39, y=40..43)
    cv.p(38, 40, C("orange", 5))
    cv.p(37, 41, C("white", 6))
    cv.p(37, 42, C("white", 6))
    cv.p(38, 43, C("white", 6))
    # Bottom horizontal sled runner blade (x=38..46, y=43..44)
    cv.hline(38, 46, 43, C("white", 6))
    cv.hline(39, 46, 44, C("coolwhite", 3))
    # Two vertical stanchions + upper cargo slat rail + rear push-handle
    cv.vline(40, 41, 42, C("coolwhite", 4))
    cv.vline(44, 41, 42, C("coolwhite", 4))
    cv.hline(39, 45, 40, C("orange", 4))
    cv.vline(45, 38, 42, C("white", 6))
    cv.p(46, 38, C("orange", 5))
    # Right Pictogram (x=50..57, y=38..44): Crisp Husky Pawprint (4 toe beans + main pad)
    cv.rect(50, 40, 50, 41, C("white", 6))
    cv.rect(52, 38, 52, 40, C("white", 6))
    cv.p(53, 39, C("coolwhite", 4))
    cv.rect(55, 38, 55, 40, C("white", 6))
    cv.p(56, 39, C("coolwhite", 4))
    cv.rect(57, 40, 57, 41, C("white", 6))
    # Plump trilobed main metacarpal pad below (x=51..56, y=42..44)
    cv.hline(52, 55, 42, C("white", 6))
    cv.hline(51, 56, 43, C("white", 6))
    cv.hline(51, 52, 44, C("coolwhite", 4))
    cv.hline(55, 56, 44, C("coolwhite", 4))
    cv.hline(53, 54, 44, C("white", 5))

    # 7. Warm Hanging Brass Eave Lanterns Flanking the Plaque & Door
    _draw_hanging_brass_lantern(cv, 28, 35)
    _draw_hanging_brass_lantern(cv, 67, 35)

    # 8. Left Bay Props: Wall Harness Rack (x=10..27, y=50..62) & Outdoor Husky Doghouse Box
    # Horizontal timber peg rail
    cv.rect(10, 50, 27, 52, C("darkwood", 0))
    cv.hline(11, 26, 51, C("cedar", 4))
    # 3 hanging crimson-and-rawhide pulling harnesses with brass D-rings
    for hx in (13, 18, 23):
        cv.p(hx, 51, C("orange", 5))  # Brass peg ring
        # Padded leather collar loop
        cv.vline(hx - 1, 52, 57, C("red", 3))
        cv.vline(hx + 1, 52, 57, C("red", 2))
        cv.p(hx, 54, C("earth", 4))
        cv.p(hx, 58, C("orange", 4))  # Chest ring
        # Lower rawhide trace straps
        cv.vline(hx - 1, 58, 60, C("earth", 3))
        cv.vline(hx + 1, 58, 60, C("earth", 2))
    # Compact sheltered timber dog-kennel box & steel bowl at left base (x=9..24, y=62..76)
    cv.rect(9, 63, 22, 75, C("darkwood", 0))
    # Snow-topped mini shed roof on dog box
    cv.hline(8, 23, 61, C("white", 6))
    cv.hline(8, 23, 62, C("coolwhite", 4))
    cv.hline(8, 23, 63, C("wood", 4))
    cv.rect(10, 64, 21, 74, C("cha", 3))
    for ky in (66, 69, 72):
        cv.hline(10, 21, ky, C("darkwood", 1))
    # Arched dark cozy doghouse opening with clean straw bedding
    cv.rect(13, 67, 18, 74, C("darkwood", 0))
    cv.hline(14, 17, 66, C("darkwood", 0))
    cv.hline(13, 18, 73, C("straw", 4))
    cv.hline(14, 17, 74, C("straw", 3))
    # Steel water bowl beside doghouse (x=24..28, y=73..76)
    cv.rect(24, 73, 28, 76, C("steel", 1))
    cv.hline(25, 27, 73, C("glass", 5))
    cv.hline(24, 28, 74, C("steel", 4))
    cv.hline(25, 27, 75, C("steel", 2))

    # 9. Right Bay Prop: Parked 3/4 Arctic Wooden Dog-Sled (x=66..93, y=54..77)
    # Rear upright handlebar stanchions & push-bow (x=67..73, y=54..68)
    cv.rect(67, 54, 72, 55, C("cedar", 5))
    cv.vline(67, 55, 68, C("cha", 4))
    cv.vline(68, 55, 68, C("darkwood", 1))
    cv.vline(72, 55, 66, C("cha", 3))
    # Slatted 3/4 wooden sled cargo bed & strapped glacier-blue canvas pack (x=68..89, y=61..70)
    cv.rect(69, 63, 88, 69, C("darkwood", 1))
    cv.hline(69, 88, 63, C("cedar", 5))
    cv.hline(69, 87, 65, C("cedar", 4))
    cv.hline(70, 86, 67, C("cha", 3))
    # Lashed expedition cargo bundle on sled bed (x=72..84, y=58..65)
    cv.rect(72, 59, 84, 65, C("blue", 1))
    cv.rect(73, 59, 83, 64, C("blue", 3))
    cv.hline(74, 82, 59, C("blue", 5))
    cv.hline(73, 83, 60, C("blue", 4))
    # Leather lashing straps across cargo pack
    cv.vline(75, 59, 65, C("earth", 4))
    cv.vline(80, 59, 65, C("earth", 4))
    cv.p(75, 61, C("orange", 5))
    cv.p(80, 61, C("orange", 5))
    # Curved upturned front sled brush-bow & twin steel-shod runners (x=66..93, y=65..77)
    # Back/far runner (y=72) & front/near runner (y=75..76)
    cv.hline(67, 89, 72, C("cha", 3))
    cv.hline(66, 90, 75, C("cedar", 5))
    cv.hline(66, 90, 76, C("steel", 4))
    cv.hline(67, 89, 77, C("steel", 1))
    # Vertical runner stanchions
    for rx in (70, 76, 82, 87):
        cv.vline(rx, 69, 75, C("cha", 4))
        cv.vline(rx + 1, 69, 75, C("darkwood", 1))
    # Upturned curved front runner tips at right (x=89..93, y=65..75)
    cv.line(89, 75, 92, 71, C("cedar", 5))
    cv.line(90, 76, 93, 71, C("steel", 5))
    cv.line(92, 70, 91, 66, C("cedar", 5))
    cv.line(87, 64, 91, 66, C("cedar", 4))
    cv.p(92, 66, C("orange", 4))  # Brass front tow-ring

    # 10. Wide 3/4 Snow-Blanketed Dark-Spruce Barn Roof (x=4..91, y=5..31)
    #     Sloped roof plane occupies ~34% height with pillowy pure snow + exposed spruce shingles
    for y in range(6, 32):
        inset = (31 - y) // 7
        xl = 4 + inset
        xr = 91 - inset
        for x in range(xl, xr + 1):
            # Timber bargeboards on left & right gable edges
            if x <= xl + 2:
                col = C("darkwood", 0) if x == xl else C("wood", 4 if x == xl + 1 else 2)
                cv.p(x, y, col)
                continue
            if x >= xr - 2:
                col = C("darkwood", 0) if x == xr else C("wood", 3 if x == xr - 2 else 1)
                cv.p(x, y, col)
                continue

            # Small exposed dark-spruce shingle patches peeking out from the snow blanket
            in_patch_a = 18 <= x <= 26 and 23 <= y <= 27 and not (y == 23 and (x in (18, 26)))
            in_patch_b = 65 <= x <= 74 and 19 <= y <= 23 and not (y == 19 and (x in (65, 74)))
            in_patch_c = 38 <= x <= 44 and 26 <= y <= 28
            if in_patch_a or in_patch_b or in_patch_c:
                sh = _hnoise(x // 2, y, 53)
                if (y % 2) == 0:
                    cv.p(x, y, C("darkwood", 1 if (x % 4 == 0) else 2))
                else:
                    cv.p(x, y, C("wood", 2 if (x % 3 == 0) else (3 + (sh % 2))))
                continue

            # Pure snow blanket sculpted in soft wind-swept 3/4 pillows (ZERO yellow!)
            u = (x - xl) / max(1, xr - xl)
            v = (y - 6) / 25.0
            wave = math.sin(x * 0.21 + y * 0.33) + 0.5 * math.cos(x * 0.11 - y * 0.45)
            light = (1.0 - 0.38 * u) * 0.55 + (1.0 - v) * 0.35 + wave * 0.14
            if y <= 8:
                col = C("white", 6) if u < 0.72 else C("white", 5)
            elif y >= 30:
                col = C("coolwhite", 2) if (x % 4 == 0) else C("coolwhite", 3)
            elif y == 29:
                col = C("white", 4) if u < 0.6 else C("coolwhite", 3)
            elif light > 0.72:
                col = C("white", 6)
            elif light > 0.56:
                col = C("white", 5)
            elif light > 0.42:
                col = C("white", 4) if ((x + y) % 2 == 0) else C("coolwhite", 4)
            else:
                col = C("coolwhite", 3)
            cv.p(x, y, col)

    # Dark spruce ridge beam & carved Nordic wolf/sled gable horns at roof peaks
    cv.hline(7, 88, 5, C("darkwood", 1))
    cv.hline(8, 87, 6, C("wood", 4))
    cv.hline(10, 74, 6, C("white", 6))  # Fresh snow along ridge crest
    # Left & right crossed spruce gable finials (y=1..6)
    for side_x, flip in ((8, 1), (87, -1)):
        cv.line(side_x, 6, side_x - 2 * flip, 2, C("darkwood", 1))
        cv.line(side_x, 5, side_x - 2 * flip, 1, C("cedar", 4))
        cv.line(side_x, 6, side_x + 2 * flip, 2, C("darkwood", 1))
        cv.p(side_x + 2 * flip, 1, C("cedar", 5))
        cv.p(side_x - 2 * flip, 1, C("white", 6))
    # Dark roof eave fascia lip & glistening icicles along y=31..36
    # Keep icicles short (1..3px) right above the central pictogram plaque (x=33..62)
    cv.hline(4, 91, 31, C("darkwood", 0))
    _draw_eave_icicles(cv, 6, 31, 31, seed=41)
    _draw_eave_icicles(cv, 64, 89, 31, seed=47)
    for ix in range(33, 62, 2):
        ilen = 1 + (_hnoise(ix, 31, 43) % 3)  # 1..3px -> ends at y=31..33, clear of plaque at y=35!
        for dy in range(ilen):
            cv.p(ix, 31 + dy, C("white", 6) if dy == 0 else C("glass", 6 if dy == ilen - 1 else 5))

    # Central Rooftop Timber Ventilation Cupola (x=42..53, y=1..11)
    cv.rect(43, 4, 52, 10, C("darkwood", 0))
    cv.rect(44, 5, 51, 9, C("wood", 3))
    for ly in (6, 8):
        cv.hline(45, 50, ly, C("darkwood", 1))
    # Snow-capped mini cupola roof
    cv.hline(41, 54, 4, C("darkwood", 1))
    cv.hline(41, 54, 3, C("coolwhite", 4))
    cv.hline(42, 53, 2, C("white", 6))
    cv.hline(44, 51, 1, C("white", 5))

    # Ground snowdrifts cushioned against left & right plinth corners
    _draw_snow_mound(cv, 3, 18, 78, 4, seed=11)
    _draw_snow_mound(cv, 80, 94, 78, 3, seed=23, under_only=True)

    return cv


# ==============================================================================
# 2. sn-f18-bld-nordic-log-cabin-a.png (5x5 tiles = 80x80px)
#    Cozy Snow-Mantled Nordic Log Cottage + Chimney Smoke + Stacked Birch/Spruce Wood
# ==============================================================================
def build_nordic_log_cabin_a() -> Canvas:
    cv = Canvas(80, 80)

    # 1. Soft snow-shadow footprint beneath cottage & porch stoop
    for y in range(73, 80):
        for x in range(4, 76):
            if y == 79 and (x < 8 or x > 71):
                continue
            cv.p(x, y, C("pavement", 1) if y <= 76 else C("coolwhite", 1))

    # 2. Coursetted Fjord Granite Plinth Foundation (x=8..71, y=69..75)
    cv.rect(8, 69, 71, 75, C("stone", 1))
    for y in range(69, 75):
        for x in range(9, 71):
            if y in (69, 72):
                cv.p(x, y, C("stone", 3 if y == 69 else 0))
            else:
                h = _hnoise(x // 5, y // 3, 73)
                cv.p(x, y, C("stone", 2 + (h % 3)))
        for jx in (17, 27, 51, 61):
            cv.p(jx + ((y // 3) % 2), y, C("stone", 0))

    # 3. Thick Horizontal Notched Nordic Spruce Log Walls (x=8..71, y=33..69)
    #    9 distinct 4px round-log courses with sunlit top roll & frost/moss chinking
    for y in range(33, 69):
        course = (y - 33) // 4
        ry = (y - 33) % 4
        under_eave = 1 if y <= 36 else 0
        for x in range(8, 72):
            grain = _hnoise(x // 6 + course * 3, course, 91)
            right_shade = 1 if x >= 54 else 0
            if ry == 0:
                # Deep chinking seam between round logs (subtle pale frost/moss chink)
                if (x + course * 5) % 11 == 0 and 12 <= x <= 67 and y >= 38:
                    col = C("kinari", 2)
                else:
                    col = C("darkwood", 1 if x < 58 else 0)
            elif ry == 1:
                # Upper sunlit curvature of seasoned spruce log
                idx = max(2, 5 - under_eave - right_shade - (1 if grain % 4 == 0 else 0))
                col = C("cha", idx) if (course % 2 == 0) else C("floorwood", min(5, idx))
            elif ry == 2:
                # Rich mid-heartwood spruce grain
                idx = max(2, 4 - under_eave - right_shade + (1 if grain % 7 == 0 else 0))
                col = C("cha", idx) if (grain % 3 != 0) else C("wood", min(5, idx))
            else:
                # Underside shadow roll of round log
                idx = max(1, 2 - under_eave)
                col = C("wood", idx) if x < 56 else C("darkwood", idx)
            cv.p(x, y, col)

    # Vertical corner log saddle-notches & protruding circular log butts (x=5..10, x=69..74)
    for course in range(9):
        ly = 33 + course * 4
        even = (course % 2) == 0
        # Left corner saddle notch + round cut log end
        lx0 = 5 if even else 6
        cv.rect(lx0, ly, 10, ly + 3, C("darkwood", 0))
        cv.rect(lx0 + 1, ly + 1, lx0 + 3, ly + 2, C("cedar", 5 if even else 4))
        cv.p(lx0 + 1, ly + 1, C("cedar", 6 if even else 5))
        cv.p(lx0 + 2, ly + 2, C("cha", 4))
        cv.vline(10, ly, ly + 3, C("darkwood", 1))
        # Right corner saddle notch + round cut log end
        rx1 = 74 if even else 73
        cv.rect(69, ly, rx1, ly + 3, C("darkwood", 0))
        cv.rect(rx1 - 3, ly + 1, rx1 - 1, ly + 2, C("cedar", 4 if even else 3))
        cv.p(rx1 - 2, ly + 1, C("cedar", 5 if even else 4))
        cv.p(rx1 - 3, ly + 2, C("cha", 3))
        cv.vline(69, ly, ly + 3, C("darkwood", 1))

    # 4. Warm Lit Left Cottage Window with Carved Barn-Red Shutters (x=12..28, y=44..58)
    # Outer notched timber casing
    cv.rect(14, 44, 26, 57, C("darkwood", 0))
    cv.hline(14, 26, 44, C("cedar", 4))
    # Carved Nordic barn-red shutters on left (x=11..13) & right (x=27..29)
    for sx in (11, 27):
        cv.rect(sx, 45, sx + 2, 56, C("darkwood", 0))
        cv.rect(sx + (1 if sx == 11 else 0), 46, sx + (2 if sx == 11 else 1), 55, C("red", 3))
        cv.vline(sx + 1, 46, 55, C("red", 4 if sx == 11 else 2))
        # Tiny Nordic diamond cutout in shutter center
        cv.p(sx + 1, 50, C("darkwood", 0))
        cv.hline(sx, sx + 2, 48, C("red", 1))
        cv.hline(sx, sx + 2, 53, C("red", 1))
    # Cozy hearth-lit 4-pane window glass (x=15..25, y=45..56)
    for gy in range(45, 57):
        for gx in range(15, 26):
            d = math.hypot(gx - 20.0, gy - 50.5)
            if d <= 2.3:
                cv.p(gx, gy, C("orange", 5))
            elif d <= 4.5:
                cv.p(gx, gy, C("orange", 4))
            else:
                cv.p(gx, gy, C("orange", 3))
    # Specular frost glint + timber mullions
    cv.p(16, 46, C("white", 6))
    cv.p(17, 46, C("orange", 5))
    cv.vline(20, 45, 56, C("darkwood", 1))
    cv.hline(15, 25, 50, C("darkwood", 1))
    cv.hline(15, 25, 51, C("wood", 3))
    # Snow-heaped wooden window sill (y=57..59)
    cv.hline(11, 29, 57, C("white", 6))
    cv.hline(12, 28, 58, C("coolwhite", 4))
    cv.hline(13, 27, 59, C("darkwood", 1))

    # 5. Carved Nordic Timber Door & Granite Stoop (Centered on dx=2: x=31..48, y=45..77)
    # Heavy carved spruce lintel beam with geometric Nordic chevron pattern (ZERO text!)
    cv.rect(31, 44, 48, 48, C("darkwood", 0))
    cv.rect(32, 45, 47, 47, C("cedar", 4))
    for cx_k in range(33, 47, 4):
        cv.p(cx_k, 46, C("red", 3))
        cv.p(cx_k + 1, 45, C("cedar", 6))
        cv.p(cx_k + 2, 46, C("cha", 5))
    # Door jamb posts & arched recessed spruce-and-cedar door (x=32..47, y=48..73)
    cv.rect(32, 48, 47, 73, C("darkwood", 0))
    cv.vline(33, 48, 72, C("wood", 4))
    cv.vline(46, 48, 72, C("wood", 2))
    for y in range(49, 73):
        for x in range(34, 46):
            if (x - 34) % 3 == 0:
                cv.p(x, y, C("cha", 2))
            else:
                cv.p(x, y, C("cha", 4 if x <= 40 else 3))
    # Carved Nordic Nordic knotwork diamond relief panel on upper door (x=36..43, y=51..59)
    cv.rect(36, 51, 43, 59, C("darkwood", 1))
    cv.rect(37, 52, 42, 58, C("cedar", 3))
    # Evergreen spruce wreath with crimson berries hung on door panel!
    for deg in range(0, 360, 25):
        rad = math.radians(deg)
        wx = int(round(39.5 + 2.6 * math.cos(rad)))
        wy = int(round(55.0 + 2.6 * math.sin(rad)))
        cv.p(wx, wy, C("foliage", 4 if wy <= 55 else 2))
    cv.p(39, 52, C("red", 4))
    cv.p(40, 52, C("red", 3))
    cv.p(37, 55, C("red", 4))
    cv.p(42, 56, C("red", 4))
    # Lower carved panel & forged-iron strap hinges + brass latch ring
    cv.rect(36, 62, 43, 70, C("darkwood", 1))
    cv.rect(37, 63, 42, 69, C("cha", 3))
    cv.hline(34, 40, 60, C("steel", 3))
    cv.hline(34, 39, 70, C("steel", 3))
    cv.rect(43, 61, 44, 63, C("orange", 5))
    # Hanging brass porch lantern at left of door (x=29, y=46..53)
    _draw_hanging_brass_lantern(cv, 30, 46)
    # Two-step Fjord granite porch stoop (x=30..49, y=73..78)
    cv.rect(30, 73, 49, 78, C("stone", 1))
    cv.hline(31, 48, 73, C("stone", 5))
    cv.hline(31, 48, 74, C("stone", 4))
    cv.hline(30, 49, 75, C("stone", 1))
    cv.hline(31, 48, 76, C("stone", 4))
    cv.hline(31, 48, 77, C("stone", 3))
    # Tiny snow puffs on stoop corners
    cv.rect(30, 73, 32, 74, C("white", 5))
    cv.rect(47, 73, 49, 74, C("white", 4))

    # 6. Stacked Birch & Spruce Firewood Rack Under Right Eaves (x=51..71, y=50..75)
    # Slanted timber firewood lean-to hood with snow dusting (y=49..53)
    cv.hline(50, 71, 49, C("white", 6))
    cv.hline(50, 72, 50, C("coolwhite", 4))
    cv.hline(50, 72, 51, C("darkwood", 1))
    cv.hline(51, 71, 52, C("cedar", 4))
    # Side rack posts & dark recessed cavity behind stacked logs
    cv.rect(51, 53, 70, 74, C("darkwood", 0))
    cv.vline(51, 52, 74, C("wood", 3))
    cv.vline(70, 52, 74, C("wood", 2))
    # 6 rows of tightly packed honeycomb split silver-birch & seasoned spruce cordwood!
    for row_i, fy in enumerate(range(53, 71, 3)):
        stagger = 1 if (row_i % 2 == 1) else 0
        fx = 52 + stagger
        col_i = 0
        while fx + 2 <= 69:
            w_log = 3 if ((row_i + col_i) % 2 == 0 or fx + 3 > 69) else 4
            is_birch = (row_i * 2 + col_i) % 3 == 0
            # Bark collar around tightly packed log end
            cv.rect(fx, fy, fx + w_log - 1, fy + 2, C("kuro", 1) if is_birch else C("darkwood", 1))
            if is_birch:
                # Silver-birch white bark top + pale split heartwood
                cv.hline(fx, fx + w_log - 2, fy, C("kinari", 5))
                cv.hline(fx + 1, fx + w_log - 2, fy + 1, C("cedar", 6))
                cv.p(fx, fy + 1, C("kinari", 4))
            else:
                # Seasoned spruce/pine warm heartwood end-grain
                cv.hline(fx + 1, fx + w_log - 2, fy, C("cha", 6))
                cv.hline(fx + 1, fx + w_log - 2, fy + 1, C("cedar", 5))
                cv.p(fx + w_log - 2, fy + 1, C("cha", 4))
            fx += w_log
            col_i += 1
    # Chopping stump & planted steel wood-axe at far right corner (x=68..76, y=66..77)
    cv.rect(68, 70, 75, 76, C("darkwood", 0))
    cv.hline(69, 74, 70, C("cedar", 6))
    cv.hline(69, 74, 71, C("cha", 5))
    for sx in range(69, 75):
        cv.vline(sx, 72, 75, C("wood", 3 if sx % 2 == 0 else 2))
    # Angled hickory axe handle & gleaming steel blade stuck into stump top
    cv.rect(70, 68, 72, 70, C("steel", 3))
    cv.hline(70, 72, 68, C("steel", 5))
    cv.line(72, 68, 76, 63, C("cha", 5))
    cv.p(76, 63, C("cedar", 6))

    # 7. Coursetted Stone Chimney Stack + Puffing Hearth Smoke (Rear-Right Roof, x=55..72, y=0..22)
    cv.rect(55, 7, 64, 22, C("stone", 0))
    for y in range(8, 22):
        for x in range(56, 64):
            if (y % 3) == 0:
                cv.p(x, y, C("stone", 1))
            else:
                sh = _hnoise(x // 3, y // 3, 107)
                cv.p(x, y, C("stone", 4 if x <= 59 else (2 + sh % 2)))
        cv.p(59 + ((y // 3) % 2), y, C("stone", 1))
    # Snow-rimmed stone chimney cap (y=6..8)
    cv.hline(54, 65, 8, C("stone", 1))
    cv.hline(54, 65, 7, C("stone", 4))
    cv.hline(55, 64, 6, C("white", 6))
    cv.rect(57, 7, 62, 7, C("kuro", 0))  # Dark flue mouth
    cv.p(59, 7, C("orange", 3))  # Subtle warm ember hint inside flue
    # Three crisp billowing puffs of frost-pale woodsmoke drifting up-right (y=0..5, x=58..71)
    smoke_blobs = (
        (60, 4, 2.2, 1.4),
        (63, 2, 2.8, 1.6),
        (68, 1, 2.5, 1.3),
    )
    for scx, scy, srx, sry in smoke_blobs:
        for sy in range(max(0, int(scy - 2)), min(7, int(scy + 3))):
            for sx in range(max(56, int(scx - 4)), min(74, int(scx + 4))):
                d2 = ((sx - scx) / srx) ** 2 + ((sy - scy) / sry) ** 2
                if d2 <= 0.45:
                    cv.p(sx, sy, C("white", 6))
                elif d2 <= 1.0:
                    cv.p(sx, sy, C("coolwhite", 4 if sy <= scy else 3))

    # 8. Deep Pure-White 3/4 Roof Snowdrift + Exposed Spruce Shingle Patches + Icicles (y=7..33)
    for y in range(8, 34):
        inset = (33 - y) // 6
        xl = 4 + inset
        xr = 75 - inset
        for x in range(xl, xr + 1):
            # Keep chimney stack in front where it pierces the upper-right roof
            if 55 <= x <= 64 and y <= 19:
                continue
            # Dark spruce gable bargeboards
            if x <= xl + 2:
                cv.p(x, y, C("darkwood", 0) if x == xl else C("wood", 4 if x == xl + 1 else 2))
                continue
            if x >= xr - 2:
                cv.p(x, y, C("darkwood", 0) if x == xr else C("wood", 3 if x == xr - 2 else 1))
                continue

            # Small rustic patches of dark Nordic spruce shingles peeking through deep snow
            patch1 = 20 <= x <= 28 and 25 <= y <= 28 and not (y == 25 and (x in (20, 28)))
            patch2 = 46 <= x <= 53 and 21 <= y <= 24 and not (y == 21 and (x in (46, 53)))
            if patch1 or patch2:
                if (y % 2) == 0:
                    cv.p(x, y, C("darkwood", 1 if (x % 4 == 0) else 2))
                else:
                    cv.p(x, y, C("wood", 3 if (x % 3 != 0) else 2))
                continue

            # Deep sculpted snowdrift blanket (pure snow white + cool ice-blue shadows)
            u = (x - xl) / max(1, xr - xl)
            v = (y - 8) / 25.0
            swell = math.sin(x * 0.18 + y * 0.28) + 0.55 * math.cos(x * 0.13 - y * 0.36)
            # Soft shadow cast to the bottom-right of the chimney
            chim_shadow = 0.22 if (63 <= x <= 71 and 14 <= y <= 23) else 0.0
            lum = (1.0 - 0.36 * u) * 0.54 + (1.0 - v) * 0.36 + swell * 0.13 - chim_shadow
            if y <= 10:
                col = C("white", 6) if u < 0.7 else C("white", 5)
            elif y == 33:
                col = C("coolwhite", 2)
            elif y in (31, 32):
                # Rounded overhanging snow cornice roll
                col = C("white", 5) if y == 31 and u < 0.65 else C("coolwhite", 3)
            elif lum > 0.70:
                col = C("white", 6)
            elif lum > 0.55:
                col = C("white", 5)
            elif lum > 0.40:
                col = C("white", 4) if ((x + y) % 2 == 0) else C("coolwhite", 4)
            else:
                col = C("coolwhite", 3)
            cv.p(x, y, col)

    # Snow-collared base around stone chimney where it meets the roof snowdrift
    _draw_snow_mound(cv, 53, 66, 20, 3, seed=61)

    # Timber ridge beam & crossed Nordic spruce gable finials at left (x=8) & right (x=71)
    cv.hline(8, 54, 7, C("darkwood", 1))
    cv.hline(10, 53, 8, C("white", 6))
    cv.hline(65, 71, 7, C("darkwood", 1))
    for gx, flip in ((8, 1), (71, -1)):
        cv.line(gx, 8, gx - 2 * flip, 4, C("darkwood", 1))
        cv.line(gx, 7, gx - 2 * flip, 3, C("cedar", 5))
        cv.line(gx, 8, gx + 2 * flip, 4, C("darkwood", 1))
        cv.p(gx - 2 * flip, 3, C("white", 6))
        cv.p(gx + 2 * flip, 3, C("cedar", 4))

    # Overhanging dark eave lip + sparkling icicles across y=33..38
    cv.hline(5, 74, 33, C("darkwood", 0))
    _draw_eave_icicles(cv, 7, 72, 33, seed=83)

    # Fluffy ground snowbanks hugging left & right foundations
    _draw_snow_mound(cv, 4, 28, 78, 4, seed=29)
    _draw_snow_mound(cv, 51, 76, 78, 3, seed=37, under_only=True)

    return cv


# ==============================================================================
# 3. sn-f18-bld-glacial-ice-igloo-dome.png (5x5 tiles = 80x80px)
#    Expedition Block-Cut Glacial Ice Shelter & Seal-Hide Timber Airlock + Skis/Axes
# ==============================================================================
def build_glacial_ice_igloo_dome() -> Canvas:
    cv = Canvas(80, 80)

    # 1. Ground snow apron & crisp frost contact shadow beneath dome + south tunnel
    for y in range(70, 80):
        for x in range(5, 75):
            dx_d = (x - 39.5) / 34.5
            dy_d = (y - 72.5) / 6.2
            in_dome_base = (dx_d * dx_d + dy_d * dy_d) <= 1.0
            in_tunnel_base = 24 <= x <= 55 and 73 <= y <= 79
            if in_dome_base or in_tunnel_base:
                cv.p(x, y, C("coolwhite", 1) if y >= 76 else C("coolwhite", 2))

    # 2. Main 3/4 Hemispherical Block-Cut Glacial Ice Dome (x=7..72, y=7..67)
    #    7 concentric tiered courses of interlocking frost-blue & pure snow-white ice blocks!
    cx_dome = 39.5
    cy_base = 52.0
    rx_dome = 32.0
    ry_top = 44.0   # Reaches up to y=8 (broad 3/4 top spiral crown visible!)
    ry_bot = 15.0   # Grounded 3/4 oval footprint down to y=67

    # Course boundary heights (from apex y=8 down to base y=67)
    course_ys = (8, 14, 21, 29, 37, 46, 56, 68)

    for y in range(8, 68):
        if y <= cy_base:
            ny = (y - cy_base) / ry_top  # -1.0 at apex .. 0.0 at equator
        else:
            ny = (y - cy_base) / ry_bot * 0.36  # gentle grounded lower skirt

        ny_clamped = max(-1.0, min(0.98, ny))
        half_w = rx_dome * math.sqrt(max(0.0, 1.0 - (ny * (1.0 if y <= cy_base else 1.8)) ** 2))
        if y > cy_base:
            # Keep lower dome drum vertical-ish for crisp 3/4 grounding before curving in at bottom
            t_low = (y - cy_base) / ry_bot
            half_w = rx_dome * math.sqrt(max(0.0, 1.0 - 0.32 * (t_low ** 2)))

        xl = int(round(cx_dome - half_w))
        xr = int(round(cx_dome + half_w))
        if xr <= xl:
            continue

        # Identify which horizontal ice-block course this row belongs to
        c_idx = 0
        for ci in range(len(course_ys) - 1):
            if course_ys[ci] <= y < course_ys[ci + 1]:
                c_idx = ci
                break
        cy0, cy1 = course_ys[c_idx], course_ys[c_idx + 1]

        # Curved 3/4 course seam sag: front center bows slightly downward (+3px) for 3D volume!
        for x in range(xl, xr + 1):
            nx = (x - cx_dome) / max(1.0, half_w)
            sag = int(round(3.2 * (1.0 - nx * nx) * (0.35 + 0.65 * ((y - 8) / 59.0))))
            y_eff = y - sag

            # Recompute curved course index & vertical position inside the curved block course
            mc_idx = 0
            for ci in range(len(course_ys) - 1):
                if course_ys[ci] <= y_eff < course_ys[ci + 1]:
                    mc_idx = ci
                    break
            if y_eff < course_ys[0]:
                mc_idx = 0
            m_y0 = course_ys[mc_idx]
            in_course_y = y_eff - m_y0

            # Outer material-colored ice/slate contour around entire 3/4 dome silhouette (NEVER #000000!)
            y_arch_col = cy_base - ry_top * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - cx_dome) / rx_dome) ** 2)))
            is_top_rim = (y <= cy_base) and (y - y_arch_col < 1.15)
            is_outer = (x == xl) or (x == xr) or is_top_rim or (y == 67)
            if is_outer:
                if y <= 26 and nx < 0.35:
                    cv.p(x, y, C("coolwhite", 2) if is_top_rim else C("coolwhite", 1))
                elif nx < 0.0:
                    cv.p(x, y, C("glass", 2))
                else:
                    cv.p(x, y, C("glass", 1))
                continue

            # Staggered vertical ice-block joints along the curved perimeter
            block_w = 8 + (mc_idx % 2) * 2  # 8..10px wide blocks
            ang = math.acos(max(-1.0, min(1.0, -nx)))  # 0..pi left-to-right around dome
            arc_pos = ang * (10.0 + mc_idx * 3.6) + (mc_idx % 2) * 0.5 * block_w
            in_block_x = arc_pos % block_w
            block_id = int(arc_pos // block_w)
            is_h_seam = in_course_y == 0 and mc_idx > 0
            is_v_seam = in_block_x < 0.95 and mc_idx > 0

            # 3D directional lighting from top-left + packed-snow crown at top
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny_clamped * ny_clamped * 0.55)))
            light = (-0.52 * nx) + (-0.58 * ny_clamped) + 0.48 * nz
            brick_var = ((_hnoise(block_id, mc_idx, 131) % 3) - 1) * 0.06
            light += brick_var

            # Spiral snow-packed apex cap (mc_idx == 0..1) vs translucent glacial ice blocks (mc_idx >= 2)
            if is_h_seam or is_v_seam:
                if mc_idx <= 1:
                    col = C("coolwhite", 3 if nx < 0.2 else 2)
                elif light > 0.45:
                    col = C("coolwhite", 2)
                else:
                    col = C("glass", 2 if nx > 0.35 else 3)
            elif in_course_y == 1 and light > 0.22:
                # Crisp 1px top snow/frost bevel highlight on each block!
                col = C("white", 6) if (mc_idx <= 2 or light > 0.58) else C("glass", 6)
            elif mc_idx <= 1:
                # Packed pure-white snow & pale frost crown
                if light > 0.62:
                    col = C("white", 6)
                elif light > 0.38:
                    col = C("white", 5)
                elif light > 0.18:
                    col = C("coolwhite", 4)
                else:
                    col = C("coolwhite", 3)
            else:
                # Interlocking frost-blue & snow-white cut glacial blocks!
                snow_block = (_hnoise(block_id * 3, mc_idx, 149) % 4) == 0
                if snow_block:
                    if light > 0.52:
                        col = C("white", 5)
                    elif light > 0.25:
                        col = C("coolwhite", 4)
                    else:
                        col = C("coolwhite", 3 if nx < 0.45 else 2)
                else:
                    if light > 0.62:
                        col = C("glass", 6)
                    elif light > 0.36:
                        col = C("glass", 5) if ((x + y) % 4 != 0) else C("blue", 5)
                    elif light > 0.12:
                        col = C("glass", 4) if nx < 0.3 else C("blue", 4)
                    else:
                        col = C("glass", 3) if nx < 0.65 else C("glass", 2)
            cv.p(x, y, col)

    # 3. Insulated Iron Expedition Stove Pipe on Upper-Right Dome + Crisp Steam Wisp (x=50..57, y=2..16)
    cv.rect(50, 7, 53, 15, C("steel", 1))
    cv.vline(51, 7, 14, C("steel", 4))
    cv.vline(52, 7, 14, C("steel", 3))
    # Brass insulated flashing collar + snow ring at dome exit (y=14..16)
    cv.hline(49, 54, 14, C("orange", 3))
    cv.hline(49, 54, 15, C("white", 5))
    # Conical rain/wind cap on stove pipe (y=5..7)
    cv.hline(49, 54, 6, C("steel", 2))
    cv.hline(50, 53, 5, C("steel", 5))
    # Tiny crisp frost-steam puff above pipe (y=1..4)
    for sx, sy, c_i in ((52, 3, 6), (53, 3, 5), (54, 2, 6), (55, 2, 4), (56, 1, 5)):
        cv.p(sx, sy, C("white", c_i) if c_i >= 5 else C("coolwhite", 4))

    # 4. Translucent Glacial Ice-Lens Window on Left Dome (x=16..24, y=34..42)
    #    Warm expedition oil-stove glow refracting softly through thick clear ice!
    cv.rect(16, 34, 24, 42, C("glass", 2))
    cv.hline(17, 23, 34, C("white", 6))
    for wy in range(35, 42):
        for wx in range(17, 24):
            d = math.hypot(wx - 20.0, wy - 38.0)
            if d <= 1.8:
                cv.p(wx, wy, C("orange", 5))
            elif d <= 3.0:
                cv.p(wx, wy, C("orange", 4))
            else:
                cv.p(wx, wy, C("glass", 6 if wy <= 37 else 5))
    cv.p(18, 36, C("white", 6))  # Crisp ice refraction glint
    cv.hline(16, 24, 42, C("white", 5))

    # 5. Arched South Tunnel Entrance & Seal-Hide Timber Airlock (Centered on dx=2: x=22..57, y=40..77)
    # Cast shadow of projecting tunnel onto main dome behind it
    for y in range(42, 67):
        cv.darken(21, y, steps=1, floor_idx=1)
        cv.darken(58, y, steps=1, floor_idx=1)
        cv.darken(59, y, steps=1, floor_idx=1)

    # Vaulted 3/4 Ice-Block & Snow-Drifted Tunnel Barrel Roof (x=22..57, y=40..74)
    for y in range(40, 75):
        for x in range(22, 58):
            nx_t = (x - 39.5) / 18.0
            arch_top = 40.0 + 7.5 * (nx_t * nx_t)
            if y < arch_top:
                continue
            dy_arch = y - arch_top
            if x == 22 or x == 57 or dy_arch < 1.0:
                cv.p(x, y, C("glass", 1) if x >= 45 else C("coolwhite", 1))
            elif dy_arch < 6.5:
                # Snow-blanketed tunnel barrel top plane
                if dy_arch < 3.0 and nx_t < 0.45:
                    cv.p(x, y, C("white", 6))
                elif nx_t < 0.25:
                    cv.p(x, y, C("white", 5))
                else:
                    cv.p(x, y, C("coolwhite", 4 if dy_arch < 4.5 else 3))
            else:
                # Side glacial voussoir cheek blocks of tunnel
                course_t = (y - 46) // 5
                if (y - 46) % 5 == 0:
                    cv.p(x, y, C("glass", 2))
                elif nx_t < 0:
                    cv.p(x, y, C("glass", 5 if (course_t % 2 == 0) else 6))
                else:
                    cv.p(x, y, C("glass", 3 if x >= 53 else 4))

    # Sturdy Notched Dark-Spruce Timber Airlock Portal Frame (x=26..53, y=47..75)
    cv.rect(26, 48, 53, 75, C("darkwood", 0))
    # Left & right heavy spruce posts (x=27..30, x=49..52)
    for px0, shade in ((27, 0), (49, 1)):
        for y in range(48, 75):
            cv.p(px0, y, C("wood", 4 - shade))
            cv.p(px0 + 1, y, C("cha", 4 - shade))
            cv.p(px0 + 2, y, C("wood", 2))
            if y in (53, 63, 71):
                cv.hline(px0, px0 + 2, y, C("darkwood", 1))
    # Heavy notched spruce lintel beam (x=25..54, y=46..50) + geometric brass compass-star (ZERO text!)
    cv.rect(25, 46, 54, 50, C("darkwood", 0))
    cv.hline(26, 53, 47, C("cedar", 5))
    cv.hline(26, 53, 48, C("cha", 4))
    cv.hline(26, 53, 49, C("wood", 2))
    # Crisp 4-point brass expedition star medallion centered at x=39..40, y=47..49
    cv.rect(38, 47, 41, 49, C("darkwood", 0))
    cv.hline(38, 41, 48, C("orange", 4))
    cv.vline(39, 47, 49, C("orange", 5))
    cv.p(40, 48, C("white", 6))
    # Tiny icicles hanging along snow-drifted tunnel brow
    _draw_eave_icicles(cv, 26, 53, 45, seed=97)

    # Seal-Hide & Reindeer-Fur Insulated Airlock Curtain Door (x=31..48, y=51..75)
    cv.rect(31, 51, 48, 75, C("ink", 0))
    # Pale reindeer-fur weather-seal trim bordering the hide curtain
    cv.vline(31, 51, 74, C("kinari", 4))
    cv.vline(48, 51, 74, C("kinari", 3))
    cv.hline(31, 48, 51, C("kinari", 5))
    # Stitched seal-hide leather panels (x=32..47, y=52..74), parted slightly at lower-left to show warm interior!
    for y in range(52, 75):
        for x in range(32, 48):
            # Warm sliver of interior expedition lantern glow peeking at lower-left opening (x=32..35, y=62..74)
            if x <= 34 and y >= 63 and (x - 32) <= (y - 63) // 3:
                cv.p(x, y, C("orange", 5 if x == 32 else (4 if y <= 69 else 3)))
                continue
            # Diagonal fold edge of drawn-back hide flap
            if x == 33 + (y - 63) // 3 and y >= 62:
                cv.p(x, y, C("kinari", 4))
                continue
            # Stitched seal-hide hide patchwork with cross-laced rawhide seams
            if y in (58, 66):
                # Cross-laced rawhide seam
                cv.p(x, y, C("cedar", 5) if (x % 3 == 0) else C("soil", 1))
            elif x == 40:
                cv.p(x, y, C("cedar", 4) if (y % 3 == 0) else C("soil", 1))
            else:
                h = _hnoise(x // 3, y // 4, 163)
                tone = 4 if (x < 40 and y < 65) else (3 if x < 44 else 2)
                cv.p(x, y, C("soil", max(1, tone - (h % 2))) if (h % 3 != 0) else C("earth", min(4, tone)))

    # Trampled stone/packed-ice airlock threshold step (x=28..51, y=75..78)
    cv.rect(28, 75, 51, 78, C("stone", 1))
    cv.hline(29, 50, 75, C("coolwhite", 4))
    cv.hline(29, 50, 76, C("stone", 3))
    cv.hline(30, 49, 77, C("stone", 2))

    # 6. Mounted Brass Storm Lantern on Right Airlock Post (x=52..56, y=51..59)
    _draw_hanging_brass_lantern(cv, 54, 51)

    # 7. Outside Expedition Gear — Left: Planted Wooden Nordic Skis & Ski Poles (x=6..19, y=44..76)
    # Pair of tall hand-carved ash/cedar skis planted upright in left snowbank
    for sx, tip_y, tone in ((9, 44, 5), (13, 46, 4)):
        # Curved upturned ski tip
        cv.p(sx + 1, tip_y, C("cedar", 6))
        cv.hline(sx, sx + 1, tip_y + 1, C("cedar", tone))
        # Vertical wooden ski body with center groove
        for y in range(tip_y + 2, 74):
            cv.p(sx, y, C("cha", tone))
            cv.p(sx + 1, y, C("cedar", tone - 1))
            cv.p(sx + 2, y, C("darkwood", 1))
        # Crimson leather boot binding at mid-ski
        cv.rect(sx, tip_y + 14, sx + 2, tip_y + 16, C("red", 3))
        cv.p(sx + 1, tip_y + 15, C("orange", 5))
    # Crossed/planted spruce ski poles with snow-baskets (x=6, x=17, y=52..75)
    for px_pole in (6, 17):
        cv.p(px_pole, 52, C("red", 3))  # Leather grip strap
        cv.vline(px_pole, 53, 74, C("cha", 4))
        cv.hline(px_pole - 1, px_pole + 1, 71, C("darkwood", 1))  # Round snow-basket ring

    # 8. Outside Expedition Gear — Right: Planted Steel Ice-Axes & Lashed Ration Crate (x=58..75, y=56..77)
    # Small frost-dusted wooden expedition supply crate (x=58..66, y=67..76)
    cv.rect(58, 67, 66, 76, C("darkwood", 0))
    cv.hline(59, 65, 67, C("white", 6))  # Snow dusting on crate top
    cv.hline(59, 65, 68, C("cedar", 5))
    cv.rect(59, 69, 65, 75, C("wood", 3))
    cv.line(59, 69, 65, 75, C("cha", 4))  # Diagonal crate brace
    cv.hline(59, 65, 72, C("darkwood", 1))
    # Two mountaineering steel ice-axes planted into right snowbank (x=66..75, y=56..76)
    # Ice-axe 1 (taller, x=68..74, y=56..75)
    cv.line(70, 58, 68, 74, C("cha", 5))
    cv.line(71, 58, 69, 74, C("darkwood", 1))
    # Forged curved steel pick (left) + adze head (right) + gleaming tip
    cv.hline(66, 73, 57, C("steel", 4))
    cv.hline(67, 72, 56, C("steel", 6))
    cv.p(65, 58, C("white", 6))  # Razor pick point
    cv.p(74, 57, C("steel", 5))  # Adze blade
    cv.p(70, 61, C("red", 3))    # Crimson wrist sling
    # Ice-axe 2 (angled companion axe, x=71..76, y=62..76)
    cv.line(73, 63, 72, 75, C("cha", 4))
    cv.hline(70, 75, 62, C("steel", 5))
    cv.p(69, 63, C("steel", 6))

    # 9. Sculpted Ground Snowbank Apron Hugging Dome, Skis & Ice-Axes
    _draw_snow_mound(cv, 4, 24, 77, 5, seed=43)
    _draw_snow_mound(cv, 56, 76, 77, 4, seed=59)

    return cv


# ==============================================================================
# CLI Entrypoint — Tempfile Staging + Strict Palette/Alpha/Zero-Black Verification
# ==============================================================================
BUILDERS = [
    ("sn-f18-bld-husky-sled-kennel.png", build_husky_sled_kennel, (96, 80)),
    ("sn-f18-bld-nordic-log-cabin-a.png", build_nordic_log_cabin_a, (80, 80)),
    ("sn-f18-bld-glacial-ice-igloo-dome.png", build_glacial_ice_igloo_dome, (80, 80)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help="Destination directory for verified 1x PNGs",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to emit 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    with tempfile.TemporaryDirectory(prefix="ogv2_f34_snow_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_ok: list[tuple[Path, str]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: {(cv.w, cv.h)} != {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if (
                not rep.ok
                or rep.palette_violations > 0
                or rep.alpha_violations > 0
                or rep.pure_black_pixels > 0
            ):
                return 1
            staged_ok.append((stage_path, filename))

        for stage_path, filename in staged_ok:
            dst = out_dir / filename
            shutil.copy2(stage_path, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                im = Image.open(dst).convert("RGBA")
                im4 = im.resize(
                    (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                )
                im4.save(pdir / filename, format="PNG")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
