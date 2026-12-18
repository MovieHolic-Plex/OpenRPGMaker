#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V33) — Occult-Zombie Hero Buildings B.

Handcrafted 3/4 K-occult shamanic & urban emergency pixel-art building generator
strictly locked to `harness/object-gen-v2/palettes/occult-zombie.json`
(`pv=0, av=0, #000000=0`), featuring material-specific `ramp[0]` contours,
authentic 3/4 rooftop top planes (37-38% of building height), top-left directional
lighting, 2-tone ground contact shadows, and strict Mode-1 (`방식 1`) text-free
pictogram signboards (ZERO Hangul, Hanja, English, or numbers!).

Generates 4 Hero Buildings:
  1. oz-f18-bld-mountain-bell-pavilion.png (6x6 =  96x96px,  signSlot: dx=1, dy=2, w=4, h=1)
  2. oz-f18-bld-occult-bookshop.png        (6x6 =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
  3. oz-f18-bld-funeral-memorial-hall.png  (8x7 = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  4. oz-f18-bld-fire-rescue-station.png    (8x7 = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v33.json"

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
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path)


# ==============================================================================
# Shared Architectural Helpers
# ==============================================================================
def draw_ground_shadow(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    wall_right_cast: tuple[int, int, int] | None = None,
) -> None:
    """2-tone opaque contact + cast ground shadow (outer pavement[0], inner kuro[0])."""
    cx = (x0 + x1) * 0.5
    cy = (y0 + y1) * 0.5
    rx = max(1.0, (x1 - x0) * 0.5)
    ry = max(1.0, (y1 - y0) * 0.5)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            dist = max(abs(dx) ** 1.6 + abs(dy) ** 1.6, 0.0)
            if dist <= 1.05:
                cv.p_under(x, y, C("kuro", 0) if dist <= 0.72 else C("pavement", 0))
    if wall_right_cast is not None:
        wx, ry0, ry1 = wall_right_cast
        for y in range(ry0, ry1 + 1):
            cv.p_under(wx, y, C("kuro", 0))
            cv.p_under(wx + 1, y, C("pavement", 0))


def draw_tarmac_roof_deck(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 33
) -> None:
    """Textured 3/4 rooftop waterproof membrane deck with expansion-joint grid."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            n = _hnoise(x, y, seed)
            gx = (x - x0) % 10 == 0
            gy = (y - y0) % 7 == 0
            if y <= y0 + 1:
                cv.p(x, y, C("asphalt", 0 if y == y0 else 1))
            elif x <= x0 + 1:
                cv.p(x, y, C("asphalt", 1))
            elif gx or gy:
                cv.p(x, y, C("tarmac", 1 if (gx and gy) else 2))
            else:
                tone = 3 if (n % 5 == 0) else (2 if (n % 3 != 0) else 4)
                cv.p(x, y, C("tarmac", min(5, tone)))


def draw_ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    course_h: int = 5,
    block_w: int = 10,
    seed: int = 7,
) -> None:
    """Coursed stone/granite wall with subtle mortar joints and top-left lighting."""
    cv.rect(x0, y0, x1, y1, C(ramp, 0))
    for y in range(y0 + 1, y1):
        ry = y - y0
        course = ry // course_h
        in_row = ry % course_h
        offset = (course % 2) * (block_w // 2)
        for x in range(x0 + 1, x1):
            rx = x - x0 + offset
            is_hjoint = in_row == 0
            is_vjoint = rx % block_w == 0
            n = _hnoise(x // 2, course, seed)
            if is_hjoint:
                cv.p(x, y, C(ramp, 1))
            elif is_vjoint:
                cv.p(x, y, C(ramp, 2 if in_row == 1 else 1))
            else:
                base = 4 if (n % 4 != 0) else 3
                if in_row == 1:
                    base = min(6, base + 1)
                if x <= x0 + 2:
                    base = min(6, base + 1)
                elif x >= x1 - 2:
                    base = max(2, base - 1)
                cv.p(x, y, C(ramp, base))


def draw_brick_wall(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 21
) -> None:
    """Weathered dark Korean alley brick wall with aged mortar & soot variation."""
    cv.rect(x0, y0, x1, y1, C("brick", 0))
    for y in range(y0 + 1, y1):
        ry = y - y0
        course = ry // 3
        in_row = ry % 3
        offset = (course % 2) * 3
        for x in range(x0 + 1, x1):
            rx = x - x0 + offset
            n = _hnoise(x // 3, course, seed)
            if in_row == 0:
                cv.p(x, y, C("soil", 1 if (x + course) % 3 else 2))
            elif rx % 6 == 0:
                cv.p(x, y, C("brick", 1))
            else:
                tone = 3 if (n % 3 == 0) else (2 if (n % 5 == 0) else 4)
                if in_row == 1 and n % 4 == 0:
                    tone = min(5, tone + 1)
                if x >= x1 - 2:
                    tone = max(1, tone - 1)
                cv.p(x, y, C("brick", tone))


def draw_paper_talisman(cv: Canvas, x: int, y: int, h: int = 6) -> None:
    """Tiny yellow shamanic paper talisman (`부적`) with geometric cinnabar dots (zero text)."""
    cv.rect(x, y, x + 2, y + h - 1, C("yellow", 4))
    cv.vline(x, y, y + h - 1, C("yellow", 5))
    cv.vline(x + 2, y + 1, y + h - 1, C("yellow", 3))
    # Pure pixel cinnabar seal dots (strictly non-textual!)
    for ty in range(y + 1, y + h - 1, 2):
        cv.p(x + 1, ty, C("red", 3))


def draw_sandbag_cluster(cv: Canvas, x0: int, y0: int, cols: int, rows: int) -> None:
    """Stacked woven burlap sandbags (`모래주머니`) for emergency doorway barricade."""
    bag_w = 7
    bag_h = 3
    for r in range(rows):
        by = y0 + r * (bag_h - 1)
        stagger = (r % 2) * 3
        for c in range(cols):
            bx = x0 + c * (bag_w - 1) + stagger
            if r == rows - 1 and c == cols - 1 and stagger > 0:
                continue
            cv.rect(bx - 1, by - 1, bx + bag_w, by + bag_h, C("soil", 0))
            cv.hline(bx, bx + bag_w - 1, by, C("straw", 4 if (c + r) % 2 == 0 else 5))
            cv.hline(bx, bx + bag_w - 1, by + 1, C("straw", 3))
            cv.hline(bx, bx + bag_w - 1, by + 2, C("soil", 2))
            # Tied sack neck knot on one side
            cv.p(bx + bag_w - 1, by + 1, C("yellow", 3))
            cv.p(bx + 3, by + 1, C("straw", 2))


# ==============================================================================
# 1. Geumjul-Sealed Mountain Temple Bell Pavilion (`oz-f18-bld-mountain-bell-pavilion.png`)
#    Size: 6x6 (96x96px), signSlot: {"dx":1, "dy":2, "w":4, "h":1} -> x=16..79, y=32..47
# ==============================================================================
def build_mountain_bell_pavilion() -> Canvas:
    """96x96px: Traditional Korean mountain temple bronze-bell pavilion (범종각)
    in 3/4 top-down view:
      - Curved dark kawara/rooftile hip-and-gable (팔작지붕) giwa roof (y=2..36 = 38.0% height)
        with carved ridge finials (취두/망와) and moss tufts.
      - Dancheong timber eaves with Mode-1 Bronze-Bell Pictogram wooden plaque at
        `signSlot` (x=16..79, y=32..47, ZERO text/Hanja!).
      - Open crimson-brown timber pillars wrapped in sacred straw 금줄 (geumjul)
        rope & yellow paper talismans surrounding a massive tarnished bronze temple
        bell + suspended wooden striking beam (당목) over a dressed granite foundation.
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Dressed Mountain Granite Foundation (y=81..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 5, 89, 91, 95, wall_right_cast=(89, 82, 92))
    draw_ground_shadow(cv, 30, 91, 65, 95)

    # Granite base stylobate (`화강석 기단`, x=7..88, y=81..92)
    cv.rect(7, 81, 88, 92, C("stone", 0))
    # Top 3/4 stone deck lip (y=82..84)
    cv.hline(8, 87, 82, C("stone", 6))
    cv.hline(8, 87, 83, C("flagstone", 4))
    cv.hline(8, 87, 84, C("stone", 2))
    # Dressed granite front blocks (`면석` & `갑석`, y=85..91)
    for x in range(8, 88):
        is_pilaster = x in (8, 9, 24, 25, 70, 71, 86, 87)
        for y in range(85, 92):
            if y == 91:
                cv.p(x, y, C("stone", 1))
            elif is_pilaster:
                cv.p(x, y, C("stone", 4 if x % 2 == 0 else 3))
            else:
                n = _hnoise(x // 4, y, 5)
                cv.p(x, y, C("flagstone", 3 if (y == 85 or n % 3 == 0) else 2))
    # Moss patches in stone joints
    for mx, my in ((12, 90), (13, 91), (21, 91), (75, 90), (76, 91), (83, 91)):
        cv.p(mx, my, C("moss", 3 if mx % 2 == 0 else 2))

    # Central granite stair steps (`돌계단`, x=33..62, y=83..93)
    cv.rect(32, 83, 63, 93, C("stone", 0))
    # Side stair cheek-stones (`소매돌`)
    for sx0, sx1 in ((32, 35), (60, 63)):
        cv.rect(sx0, 83, sx1, 93, C("stone", 0))
        cv.rect(sx0 + 1, 84, sx1 - 1, 92, C("stone", 5 if sx0 < 50 else 4))
    for step_i, sy in enumerate((84, 87, 90)):
        cv.hline(36, 59, sy, C("stone", 6 - step_i))
        cv.hline(36, 59, sy + 1, C("flagstone", 3 - min(2, step_i)))
        cv.hline(36, 59, sy + 2, C("stone", 1))

    # ------------------------------------------------------------------
    # B. Open Pavilion Interior, Floor, Balustrade & Massive Bronze Bell (y=48..82)
    # ------------------------------------------------------------------
    # Deep shadowed shrine interior (`x=12..83, y=47..81`)
    cv.rect(12, 47, 83, 81, C("kuro", 0))
    for y in range(49, 77):
        for x in range(18, 78):
            if (x + y) % 5 == 0 and y < 60:
                cv.p(x, y, C("ink", 1))
            else:
                cv.p(x, y, C("ink", 0 if y < 68 else 1))

    # Interior darkwood plank floor (`마루/전돌 바닥`, x=16..79, y=75..81)
    for y in range(75, 82):
        for x in range(16, 80):
            plank = (x - 16) % 6 == 0
            cv.p(x, y, C("darkwood", 1 if plank else (3 if y < 78 else 2)))

    # Rear & side low wooden balustrade (`평난간`, y=70..75) behind bell
    cv.hline(17, 34, 71, C("aka", 4))
    cv.hline(61, 78, 71, C("aka", 3))
    cv.hline(17, 34, 74, C("wood", 2))
    cv.hline(61, 78, 74, C("wood", 2))
    for bx in (20, 25, 30, 65, 70, 75):
        cv.vline(bx, 71, 75, C("aka", 3))

    # Massive Tarnished Bronze Temple Bell (`범종`, x=34..61, y=48..77)
    # Iron chain & carved dragon-head suspension loop (`용뉴` & `음통`, y=48..53)
    cv.vline(47, 48, 52, C("steel", 3))
    cv.vline(48, 48, 52, C("steel", 1))
    # Dragon arch (`용뉴`) + sound tube (`음통`)
    cv.rect(43, 50, 52, 53, C("darkwood", 0))
    cv.rect(44, 51, 49, 53, C("yellow", 3))
    cv.p(45, 50, C("yellow", 4))
    cv.vline(51, 49, 53, C("moss", 3))  # Verdigris sound pipe (`음통`)
    cv.p(51, 49, C("yellow", 4))

    # Bell dome shoulder (`어깨띠/상대`, y=53..57) -> flared bronze skirt (`하대`, y=73..77)
    for y in range(53, 78):
        ry = y - 53  # 0..24
        if ry <= 3:
            half = 8 + ry * 1.2
        elif ry <= 18:
            half = 11.5 + (ry - 3) * 0.14
        else:
            half = 13.6 + (ry - 18) * 0.45
        bx0 = int(round(47.5 - half))
        bx1 = int(round(47.5 + half))
        cv.p(bx0 - 1, y, C("darkwood", 0))
        cv.p(bx1 + 1, y, C("darkwood", 0))
        for x in range(bx0, bx1 + 1):
            rel = (x - 47.5) / max(1.0, half)  # -1.0 (lit left) .. +1.0 (shaded right)
            n = _hnoise(x, y, 41)
            # Ornate upper shoulder band (`상대`) & lower lotus rim (`하대`)
            if ry in (2, 3, 21, 22):
                if (x + ry) % 2 == 0:
                    c = C("yellow", 4 if rel < 0.1 else 2)
                else:
                    c = C("moss", 3 if rel < 0.2 else 2)
            # Vertical relief nipple-box panels (`유곽`, y=58..63)
            elif 5 <= ry <= 9 and (abs(x - 41) <= 3 or abs(x - 54) <= 3):
                if abs(x - 41) == 3 or abs(x - 54) == 3 or ry in (5, 9):
                    c = C("yellow", 3 if rel < 0 else 2)
                elif (x + y) % 2 == 0:
                    c = C("yellow", 5 if rel < 0 else 3)
                else:
                    c = C("cha", 3)
            else:
                # Tarnished bronze body with verdigris patina streaks
                if rel < -0.55:
                    c = C("yellow", 2)
                elif rel < -0.18:
                    c = C("yellow", 4 if n % 4 != 0 else 5)
                elif rel < 0.25:
                    c = C("moss", 3) if (n % 5 == 0) else C("yellow", 3)
                elif rel < 0.65:
                    c = C("moss", 2) if (n % 4 == 0) else C("yellow", 1)
                else:
                    c = C("soil", 1)
            cv.p(x, y, c)
    # Hollow dark underside rim of bell (y=77..78)
    cv.hline(34, 61, 77, C("darkwood", 0))
    cv.hline(36, 59, 78, C("kuro", 0))

    # Circular lotus striking boss (`당좌`, cx=48, cy=69, r=3.5)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 <= 11:
                if d2 >= 7:
                    cv.p(48 + dx, 69 + dy, C("yellow", 4 if dx <= 0 else 2))
                elif d2 <= 2:
                    cv.p(48 + dx, 69 + dy, C("orange", 5))
                else:
                    cv.p(48 + dx, 69 + dy, C("moss", 4 if dx <= 0 else 2))

    # Suspended horizontal wooden striking log (`당목`, x=58..78, y=67..70) on chains
    cv.line(63, 49, 63, 67, C("straw", 3))
    cv.line(74, 49, 74, 67, C("straw", 3))
    cv.rect(57, 67, 78, 70, C("darkwood", 0))
    cv.hline(58, 77, 68, C("cedar", 4))
    cv.hline(58, 77, 69, C("wood", 3))
    # Brass-capped striking tip facing the bell boss
    cv.rect(57, 67, 59, 70, C("yellow", 4))
    cv.p(57, 68, C("yellow", 5))

    # Stone incense burner (`향로`) centered on inner threshold (x=44..51, y=77..82)
    cv.rect(44, 78, 51, 82, C("stone", 0))
    cv.rect(45, 79, 50, 81, C("stone", 4))
    cv.hline(45, 50, 78, C("stone", 5))
    # Pale incense wisps rising
    cv.p(47, 76, C("coolwhite", 4))
    cv.p(48, 74, C("coolwhite", 3))

    # 4 Heavy Round Crimson-Lacquer Timber Pillars (`배흘림 기둥`)
    # Inner rear-frame pillars (x=24..27 & x=68..71)
    for px0 in (24, 68):
        cv.rect(px0, 48, px0 + 3, 80, C("darkwood", 0))
        cv.vline(px0 + 1, 48, 79, C("aka", 3))
        cv.vline(px0 + 2, 48, 79, C("cha", 2))
        cv.rect(px0 - 1, 79, px0 + 4, 81, C("stone", 4))  # Stone pillar base (`주춧돌`)

    # Front outer corner pillars (x=11..16 & x=79..84, y=47..82)
    for px0 in (11, 79):
        cv.rect(px0, 47, px0 + 5, 81, C("darkwood", 0))
        cv.vline(px0 + 1, 48, 80, C("aka", 5))
        cv.vline(px0 + 2, 48, 80, C("aka", 4))
        cv.vline(px0 + 3, 48, 80, C("cha", 3))
        cv.vline(px0 + 4, 48, 80, C("cha", 1))
        # Carved granite lotus plinth (`주춧돌`)
        cv.rect(px0 - 1, 80, px0 + 6, 83, C("stone", 0))
        cv.hline(px0, px0 + 5, 81, C("stone", 5))
        cv.hline(px0, px0 + 5, 82, C("stone", 3))

    # Sacred Straw Geumjul (`금줄`) Coils Wrapped Around Pillars & Stretched Across Pavilion!
    # Pillar rope wraps (3 braided straw turns on each front pillar)
    for px0 in (11, 79):
        for wy in (54, 57, 72):
            cv.hline(px0, px0 + 5, wy, C("straw", 5))
            cv.hline(px0, px0 + 5, wy + 1, C("yellow", 3))
        # Yellow protective talisman pasted directly onto each front pillar
        draw_paper_talisman(cv, px0 + 2, 62, h=6)

    # Upper & lower Catenary Sacred Geumjul Rope (`금줄 봉인`) across front span (x=15..80)
    for x in range(15, 81):
        t = (x - 47.5) / 32.5
        sag_top = int(round(54 + 3.2 * (1.0 - t * t)))
        cv.p(x, sag_top, C("straw", 5 if x % 2 == 0 else 4))
        cv.p(x, sag_top + 1, C("yellow", 2 if x % 2 == 0 else 3))

    # Lower seal geumjul rope barring entry across central pillars (x=15..80, y=73..76)
    for x in range(15, 81):
        t = (x - 47.5) / 32.5
        sag_bot = int(round(72 + 2.2 * (1.0 - t * t)))
        cv.p(x, sag_bot, C("straw", 5 if (x % 2) else 4))
        cv.p(x, sag_bot + 1, C("soil", 2))

    # Hanging Yellow Paper Talismans (`황색 부적`), White Hanji Streamers (`백지`), Red Chili & Charcoal
    for tx in (21, 31, 41, 54, 64, 74):
        t = (tx - 47.5) / 32.5
        ry = int(round(54 + 3.2 * (1.0 - t * t))) + 2
        draw_paper_talisman(cv, tx, ry, h=6)
    for wx in (26, 36, 47, 59, 69):
        t = (wx - 47.5) / 32.5
        ry = int(round(54 + 3.2 * (1.0 - t * t))) + 2
        # Folded white paper ceremonial streamer (`한지 고깔`)
        cv.vline(wx, ry, ry + 4, C("white", 6))
        cv.vline(wx + 1, ry + 1, ry + 5, C("coolwhite", 4))
        # Tiny red chili / charcoal knot alternating on lower rope
        ry2 = int(round(72 + 2.2 * (1.0 - t * t))) + 2
        if wx % 2 == 0:
            cv.vline(wx, ry2, ry2 + 2, C("red", 4))
            cv.p(wx, ry2, C("foliage", 4))
        else:
            cv.vline(wx, ry2, ry2 + 3, C("yellow", 4))
            cv.p(wx, ry2 + 1, C("red", 3))

    # Hanging bronze corner wind-bells (`풍경` with fish clapper) at left/right eaves (x=6, x=89)
    for fx in (6, 89):
        cv.vline(fx, 36, 39, C("steel", 2))
        cv.rect(fx - 1, 39, fx + 1, 41, C("yellow", 4))
        cv.hline(fx - 1, fx + 1, 43, C("coolwhite", 5))  # Tiny metal fish silhouette

    # ------------------------------------------------------------------
    # C. Dancheong Timber Eaves & Mode-1 Bronze-Bell Plaque (`signSlot`: x=16..79, y=32..47)
    # ------------------------------------------------------------------
    # Multi-bracket Dancheong architrave & rafters (`단청 공포·창방`, x=8..87, y=33..47)
    cv.rect(8, 34, 87, 47, C("darkwood", 0))
    # Upper green/vermilion dancheong beams flanking signSlot (`x=9..15` & `x=80..86`)
    for side_x0, side_x1 in ((9, 15), (80, 86)):
        cv.rect(side_x0, 35, side_x1, 46, C("midori", 2))
        cv.hline(side_x0, side_x1, 36, C("midori", 5))
        cv.hline(side_x0, side_x1, 39, C("aka", 4))
        cv.hline(side_x0, side_x1, 42, C("midori", 4))
        cv.hline(side_x0, side_x1, 45, C("cha", 3))
        # Bracket cluster (`공포`) over corner pillar
        pmx = (side_x0 + side_x1) // 2
        cv.rect(pmx - 2, 37, pmx + 2, 41, C("aka", 5))
        cv.hline(pmx - 1, pmx + 1, 38, C("yellow", 4))

    # Strict `signSlot` Box (`dx=1, dy=2, w=4, h=1` -> x=16..79, y=32..47):
    # Traditional Korean Temple Wooden Plaque (`현판`) — Mode-1 Bronze-Bell Pictogram, ZERO text!
    cv.rect(16, 32, 79, 47, C("darkwood", 0))
    # Dancheong lotus-petal outer border & brass-studded cedar frame
    cv.frame(17, 33, 78, 46, C("cha", 5))
    cv.hline(17, 78, 33, C("yellow", 4))
    cv.frame(18, 34, 77, 45, C("midori", 4))
    # Brass corner fittings
    for cx_f, cy_f in ((17, 33), (78, 33), (17, 46), (78, 46)):
        cv.rect(cx_f, cy_f, cx_f + (1 if cx_f < 48 else -1), cy_f, C("yellow", 5))
    # Deep indigo-black lacquer inner tablet (`x=19..76, y=35..44`)
    for y in range(35, 45):
        for x in range(19, 77):
            cv.p(x, y, C("ink", 1 if (y <= 37 and (x + y) % 3 == 0) else 0))

    # Central Pictogram: Golden-Bronze Temple Bell (`x=42..53, y=35..44`)
    cv.hline(47, 48, 35, C("yellow", 5))  # Bell dragon loop
    for by_i, (hw, col_l, col_r) in enumerate(
        (
            (3, 5, 3),
            (4, 5, 4),
            (4, 4, 3),
            (4, 5, 3),
            (5, 4, 2),
            (5, 4, 3),
            (6, 5, 3),
            (6, 3, 2),
        )
    ):
        py = 36 + by_i
        for x in range(48 - hw, 48 + hw):
            cv.p(x, py, C("yellow", col_l if x < 48 else col_r))
    # Tiny striking boss on bell emblem
    cv.rect(47, 40, 48, 41, C("orange", 5))
    cv.hline(42, 53, 44, C("cha", 4))

    # Concentric Sound-Wave Resonance Arcs flanking the Bell Emblem (`x=33..39` & `x=56..62`)
    for dist, col_idx in ((8, 5), (12, 4), (16, 3)):
        for dy in range(-3, 4):
            curve = 1 if abs(dy) >= 2 else 0
            cv.p(47 - dist + curve, 40 + dy, C("teal", col_idx))
            cv.p(48 + dist - curve, 40 + dy, C("teal", col_idx))

    # Flanking Sacred Lotus Rosettes on left (`cx=25, cy=40`) and right (`cx=70, cy=40`)
    for rx_c in (25, 70):
        cv.rect(rx_c - 2, 39, rx_c + 2, 41, C("aka", 5))
        cv.vline(rx_c, 37, 42, C("aka", 5))
        cv.hline(rx_c - 3, rx_c + 3, 40, C("orange", 5))
        cv.rect(rx_c - 1, 39, rx_c + 1, 40, C("yellow", 5))

    # ------------------------------------------------------------------
    # D. Curved Dark Giwa Hip-and-Gable Roof (`팔작지붕`, y=2..35, 38% height)
    # ------------------------------------------------------------------
    # Sweeping curved paljak roof silhouette (`y=5..34`, flaring from top `x=22..73` to eaves `x=2..93`)
    for y in range(6, 35):
        t = (y - 6) / 28.0  # 0.0 at ridge -> 1.0 at eaves
        flare = 21.0 + 23.5 * (t ** 1.25)
        lx = int(round(47.5 - flare))
        rx = int(round(47.5 + flare))
        # Upward corner lift (`처마 귀솟음`) at outer wings on bottom rows
        eave_drop = 0
        cv.p(lx - 1, y, C("kawara", 0))
        cv.p(rx + 1, y, C("kawara", 0))
        for x in range(lx, rx + 1):
            dx_edge = min(x - lx, rx - x)
            # Hip ridge diagonals (`추녀마루` / `내림마루`) running from ridge ends (24,7)&(71,7) to corners (3,33)&(92,33)
            hip_l = int(round(24 - 21 * t))
            hip_r = int(round(71 + 21 * t))
            if abs(x - hip_l) <= 1 or abs(x - hip_r) <= 1:
                cv.p(x, y, C("ibushi", 5 if x < 48 else 4))
                continue
            # Triangular side gable recesses (`합각`, y=9..19 outside hip lines)
            if 9 <= y <= 18 and (x < hip_l - 1 or x > hip_r + 1):
                cv.p(x, y, C("midori", 2 if (x + y) % 2 == 0 else 1))
                continue

            # Authentic Korean giwa tile flutes (`수키와` ribs every 4px + horizontal overlap every 5px)
            rib = (x - 48) % 4
            row_band = (y - 6) % 5
            n = _hnoise(x // 4, y // 5, 91)
            is_left_lit = x < 52
            if row_band == 4:
                # Shadowed horizontal tile lip
                col = C("rooftile", 1 if is_left_lit else 0)
            elif rib == 0:
                # Convex round ridge tile (`수키와` highlight)
                col = C("kawara", 5 if (is_left_lit and y < 24) else 4)
            elif rib == 1:
                col = C("kawara", 3 if is_left_lit else 2)
            else:
                # Concave pan tile (`암키와` valley)
                col = C("rooftile", 2 if is_left_lit else 1)
            # Weathered mountain moss tufts on dark giwa tiles
            if n % 23 == 0 and 12 <= y <= 30 and rib != 0:
                col = C("moss", 3 if is_left_lit else 2)
            cv.p(x, y, col)

    # Flared upturned eave cornice & round eave-end tiles (`수막새` & `암막새`, y=33..36)
    for x in range(2, 94):
        wing_lift = 2 if (x <= 8 or x >= 87) else (1 if (x <= 15 or x >= 80) else 0)
        ey = 35 - wing_lift
        cv.p(x, ey - 2, C("kawara", 0))
        if x % 4 == 0:
            # Round lotus eave-end cap (`수막새`)
            cv.p(x, ey - 1, C("ibushi", 6))
            cv.p(x + 1, ey - 1, C("kawara", 4))
        else:
            cv.p(x, ey - 1, C("rooftile", 2))
        # Exposed crimson/green rafter tips (`서까래 마구리`) right under the eaves!
        cv.p(x, ey, C("aka", 4) if (x % 3 == 0) else C("darkwood", 0))

    # Main Top Horizontal Giwa Ridge (`용마루`, x=21..74, y=4..7) + Ridge Finials (`취두/망와`)
    cv.rect(22, 4, 73, 7, C("kawara", 0))
    cv.hline(23, 72, 5, C("ibushi", 6))
    for x in range(23, 73):
        cv.p(x, 6, C("kawara", 5 if x % 3 != 0 else 3))
    cv.hline(23, 72, 7, C("rooftile", 1))
    # Ornate upturned ridge-end finials (`취두`, x=20..24 & x=71..75, y=2..6)
    for fx0, fx1, dir_s in ((20, 24, -1), (71, 75, 1)):
        cv.rect(fx0, 2, fx1, 6, C("kawara", 0))
        cv.rect(fx0 + 1, 3, fx1 - 1, 5, C("ibushi", 6 if dir_s < 0 else 5))
        cv.p(fx0 + (1 if dir_s < 0 else 3), 2, C("ibushi", 7))

    return cv


# ==============================================================================
# 2. Alley Antiquarian Occult Bookshop (`oz-f18-bld-occult-bookshop.png`)
#    Size: 6x6 (96x96px), signSlot: {"dx":1, "dy":3, "w":4, "h":1} -> x=16..79, y=48..63
# ==============================================================================
def build_occult_bookshop() -> Canvas:
    """96x96px: Atmospheric old Korean alley antiquarian/occult bookstore in 3/4 view:
      - Weathered slate-and-tin roof (y=3..36 = 37.4% height) with red-brick chimney
        & warm-glowing iron attic skylight.
      - Dark cedar & aged brick storefront with Mode-1 Open-Tome + Candle-Eye
        pictogram wooden signboard at `signSlot` (x=16..79, y=48..63, ZERO text!).
      - Dusty warm-lit display windows packed with stacked old books & brass talisman
        mirror (`명두경`), wooden lattice door, and sidewalk bargain-book crate.
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Contact Shadow & Worn Alley Flagstone Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 89, 92, 95, wall_right_cast=(89, 37, 91))
    draw_ground_shadow(cv, 36, 91, 60, 95)

    # Flagstone threshold plinth (x=6..89, y=88..92)
    cv.rect(6, 88, 89, 92, C("flagstone", 0))
    cv.hline(7, 88, 89, C("flagstone", 4))
    cv.hline(7, 88, 90, C("flagstone", 2))
    cv.hline(7, 88, 91, C("stone", 1))

    # ------------------------------------------------------------------
    # B. Attic Mezzanine Brick/Cedar Wall (y=37..47) & 1F Storefront (y=64..89)
    # ------------------------------------------------------------------
    # Main building envelope (x=7..88, y=36..89)
    draw_brick_wall(cv, 7, 36, 88, 89, seed=37)

    # Heavy dark cedar corner timber posts & horizontal lintels
    for px0 in (7, 85):
        cv.rect(px0, 36, px0 + 3, 89, C("darkwood", 0))
        cv.vline(px0 + 1, 37, 88, C("cedar", 3 if px0 < 48 else 2))
        cv.vline(px0 + 2, 37, 88, C("wood", 2 if px0 < 48 else 1))

    # Mezzanine arched dusty windows (`x=15..38` & `x=57..80`, y=38..46)
    for wx0, wx1 in ((15, 38), (57, 80)):
        cv.rect(wx0, 38, wx1, 46, C("darkwood", 0))
        cv.frame(wx0 + 1, 39, wx1 - 1, 45, C("cedar", 3))
        cv.rect(wx0 + 2, 40, wx1 - 2, 44, C("ink", 0))
        # Silhouettes of crammed attic bookshelves & warm amber reading lamp
        for bx in range(wx0 + 3, wx1 - 2, 2):
            col = C("cha", 4) if bx % 4 == 0 else (C("brick", 3) if bx % 3 == 0 else C("navy", 2))
            cv.vline(bx, 41 + (bx % 2), 44, col)
        # Warm glowing attic bulb + vertical wooden mullion
        wmx = (wx0 + wx1) // 2
        cv.rect(wmx - 2, 40, wmx + 2, 41, C("orange", 5))
        cv.vline(wmx, 39, 45, C("darkwood", 1))
        cv.line(wx0 + 2, 42, wx0 + 4, 40, C("glass", 5))

    # Central mezzanine octagonal shamanic wood-carving medallion (`x=44..51, y=38..45`)
    cv.rect(44, 38, 51, 45, C("darkwood", 0))
    cv.frame(45, 39, 50, 44, C("cha", 5))
    cv.rect(46, 40, 49, 43, C("yellow", 4))
    cv.rect(47, 41, 48, 42, C("teal", 4))

    # 1F Dark Cedar Wainscot & Storefront Framing (`x=10..85, y=64..88`)
    cv.rect(10, 64, 85, 88, C("darkwood", 0))
    for y in range(83, 88):
        for x in range(11, 85):
            cv.p(x, y, C("darkwood", 2 if (x - 11) % 4 == 0 else 3))
    cv.hline(11, 84, 82, C("cedar", 3))

    # Left Display Window: Towering Old Books + Octagonal Brass Talisman Mirror (`명두경`) (x=12..37, y=65..81)
    cv.rect(12, 65, 37, 81, C("darkwood", 0))
    cv.frame(13, 66, 36, 80, C("cedar", 4))
    cv.rect(14, 67, 35, 79, C("wood", 1))
    # Warm dusty tungsten ceiling glow inside window
    cv.hline(14, 35, 67, C("orange", 4))
    cv.hline(15, 34, 68, C("yellow", 3))
    # Uneven vertical & horizontal stacks of antique occult tomes (`y=72..79`)
    book_stacks_l = [
        (15, 17, 71, "brick", 3),
        (18, 20, 73, "navy", 3),
        (21, 23, 70, "cha", 5),
        (29, 31, 72, "moss", 3),
        (32, 34, 71, "red", 2),
    ]
    for sx0, sx1, top_y, bramp, bidx in book_stacks_l:
        cv.rect(sx0, top_y, sx1, 79, C(bramp, bidx))
        cv.hline(sx0, sx1, top_y + 1, C("yellow", 4))  # Gold-leaf spine band
    # Hanging Brass Octagonal Talisman Mirror (`명두경`, cx=26, cy=73)
    cv.vline(26, 68, 70, C("red", 3))  # Red silk cord
    cv.rect(24, 70, 28, 75, C("cha", 5))
    cv.rect(25, 71, 27, 74, C("yellow", 5))
    cv.p(26, 72, C("white", 6))  # Mirror glint
    # Dusty corner glass reflection
    cv.line(14, 71, 18, 67, C("glass", 5))

    # Right Display Window: Stacked Grimoires + Lit Brass Candlestick + Curio Jar (x=58..83, y=65..81)
    cv.rect(58, 65, 83, 81, C("darkwood", 0))
    cv.frame(59, 66, 82, 80, C("cedar", 4))
    cv.rect(60, 67, 81, 79, C("wood", 1))
    cv.hline(60, 81, 67, C("orange", 4))
    # Horizontal & vertical book piles
    cv.rect(61, 74, 67, 79, C("cha", 4))
    cv.hline(61, 67, 75, C("cream", 5))
    cv.hline(61, 67, 77, C("cream", 4))
    cv.rect(75, 70, 80, 79, C("navy", 2))
    cv.vline(76, 71, 78, C("brick", 4))
    cv.vline(78, 72, 78, C("moss", 3))
    cv.hline(75, 80, 73, C("yellow", 4))
    # Lit brass candlestick in window (`x=70..72, y=71..79`)
    cv.vline(71, 75, 79, C("yellow", 4))
    cv.hline(70, 72, 79, C("yellow", 4))
    cv.vline(71, 73, 74, C("cream", 6))
    cv.p(71, 71, C("yellow", 5))
    cv.p(71, 72, C("orange", 5))
    cv.line(60, 71, 64, 67, C("glass", 5))

    # Centered Vintage Wooden Lattice Door (`세살 격자문`, x=40..55, y=64..89)
    cv.rect(39, 64, 56, 89, C("darkwood", 0))
    cv.frame(40, 65, 55, 88, C("cedar", 4))
    # Protective yellow paper talisman pasted over lintel (`x=46..49, y=65..68`)
    cv.rect(47, 65, 48, 68, C("yellow", 5))
    cv.p(47, 66, C("red", 3))
    # Warm backlit frosted/hanji lattice panes (`x=42..53, y=69..80`)
    cv.rect(42, 69, 53, 80, C("orange", 4))
    for lx in (45, 47, 48, 50):
        cv.vline(lx, 69, 80, C("darkwood", 2))
    for ly in (72, 75, 78):
        cv.hline(42, 53, ly, C("darkwood", 2))
    # Lower carved cedar kickplate (`y=81..88`) + brass shopkeeper's bell & handle
    cv.rect(41, 81, 54, 88, C("wood", 3))
    cv.vline(47, 65, 88, C("darkwood", 0))
    cv.p(45, 79, C("yellow", 5))
    cv.p(50, 79, C("yellow", 5))
    # Small hanging brass entry bell at upper-left of door (`x=41, y=68`)
    cv.rect(41, 67, 42, 68, C("yellow", 5))

    # Worn stone front step (`x=38..57, y=89..92`) + Outdoor Wooden Bargain-Book Crate (`x=13..26, y=84..91`)
    cv.rect(38, 89, 57, 92, C("stone", 0))
    cv.hline(39, 56, 90, C("stone", 5))
    cv.hline(39, 56, 91, C("stone", 3))

    cv.rect(13, 84, 26, 91, C("darkwood", 0))
    cv.rect(14, 86, 25, 90, C("wood", 4))
    cv.hline(14, 25, 88, C("wood", 2))
    # Colorful old paperbacks poking out top of crate (`y=83..85`)
    for bx, col in ((15, C("brick", 4)), (17, C("yellow", 4)), (19, C("blue", 3)), (21, C("moss", 4)), (23, C("orange", 4))):
        cv.rect(bx, 84, bx + 1, 85, col)

    # Copper downspout pipe along right wall (`x=86..87, y=36..89`)
    cv.vline(86, 36, 89, C("moss", 3))
    cv.vline(87, 36, 89, C("cha", 2))
    for py in (44, 62, 78):
        cv.hline(85, 88, py, C("steel", 3))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Wooden Signboard (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63)
    #    Open Ancient Tome + All-Seeing Candle-Eye + Crescent Phases — ZERO text!
    # ------------------------------------------------------------------
    # Full storefront timber beam behind fascia (`x=7..88, y=48..63`)
    cv.rect(7, 48, 88, 63, C("darkwood", 0))
    for sx0, sx1 in ((8, 15), (80, 87)):
        cv.rect(sx0, 49, sx1, 62, C("wood", 2))
        cv.frame(sx0, 49, sx1, 62, C("cedar", 3))
        # Antique wrought-iron lantern hanging on left/right side piers
        lmx = (sx0 + sx1) // 2
        cv.rect(lmx - 1, 53, lmx + 1, 58, C("orange", 5))
        cv.frame(lmx - 2, 52, lmx + 2, 59, C("kuro", 1))
        cv.p(lmx, 55, C("yellow", 5))

    # Strict `signSlot` Box (`x=16..79, y=48..63`): Antique Walnut & Oxidized-Brass Signboard
    cv.rect(16, 48, 79, 63, C("darkwood", 0))
    cv.frame(17, 49, 78, 62, C("cha", 5))
    cv.hline(17, 78, 49, C("yellow", 4))
    cv.frame(18, 50, 77, 61, C("wood", 3))
    # Deep indigo-ebony signboard background (`x=19..76, y=51..60`)
    for y in range(51, 61):
        for x in range(19, 77):
            cv.p(x, y, C("navy", 0) if (x + y) % 3 else C("ink", 0))
    # Brass corner rivets
    for rx_r in (20, 75):
        for ry_r in (52, 59):
            cv.p(rx_r, ry_r, C("yellow", 5))

    # Central Open Ancient Tome Pictogram (`x=36..59, y=53..60`)
    # Crimson leather cover edges under pages
    cv.rect(35, 54, 60, 60, C("red", 2))
    # Left & Right curved parchment pages (`x=36..47` & `x=48..59`)
    for x in range(36, 60):
        dist_spine = abs(x - 47.5)
        arch = 0 if (2.0 <= dist_spine <= 8.0) else 1
        for y in range(53 + arch, 60):
            if dist_spine < 1.0:
                cv.p(x, y, C("cha", 3))  # Center spine crease
            elif y == 59:
                cv.p(x, y, C("yellow", 3))  # Page thickness stack
            else:
                cv.p(x, y, C("cream", 6 if x < 48 else 5))
    # Crimson bookmark ribbon tail at spine bottom
    cv.vline(47, 59, 61, C("red", 4))

    # Mystic Candle-Eye Emblem rising at the center of the Open Tome (`cx=47.5, y=51..58`)
    # Almond eye contour (`x=42..53, y=54..57`)
    cv.hline(44, 51, 54, C("cha", 5))
    cv.hline(44, 51, 57, C("cha", 5))
    cv.p(43, 55, C("cha", 5))
    cv.p(43, 56, C("cha", 5))
    cv.p(52, 55, C("cha", 5))
    cv.p(52, 56, C("cha", 5))
    # Sclera + glowing teal occult iris
    cv.rect(44, 55, 51, 56, C("white", 6))
    cv.rect(46, 55, 49, 56, C("teal", 4))
    cv.rect(47, 55, 48, 56, C("ink", 0))
    cv.p(46, 55, C("teal", 5))
    # Golden candle flame crowning the eye (`y=51..53`)
    cv.rect(47, 51, 48, 53, C("orange", 5))
    cv.p(47, 51, C("yellow", 5))
    cv.p(47, 52, C("white", 6))

    # Flanking Waxing & Waning Brass Crescent Moons (`cx=27` & `cx=68`, `cy=55.5`)
    for cx_m, side_m in ((27, -1), (68, 1)):
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d_outer = dx * dx + dy * dy
                d_cut = (dx - side_m * 2) ** 2 + dy * dy
                if d_outer <= 10 and d_cut >= 7:
                    cv.p(cx_m + dx, 55 + dy, C("yellow", 5 if dy <= 0 else 4))
        # Tiny star dot beside moon
        cv.p(cx_m + side_m * 2, 55, C("teal", 5))

    # ------------------------------------------------------------------
    # D. Weathered Slate-and-Tin 3/4 Roof with Brick Chimney & Skylight (y=2..36, 37.4% height)
    # ------------------------------------------------------------------
    cv.darken_rect(8, 37, 87, 38, steps=1)

    # Upper pitched weathered slate roof (`x=6..89, y=5..28`)
    for y in range(5, 29):
        t = (y - 5) / 23.0
        lx = int(round(10 - 5 * t))
        rx = int(round(85 + 5 * t))
        cv.p(lx - 1, y, C("ibushi", 0))
        cv.p(rx + 1, y, C("ibushi", 0))
        course = (y - 5) // 4
        in_c = (y - 5) % 4
        stagger = (course % 2) * 3
        for x in range(lx, rx + 1):
            n = _hnoise((x + stagger) // 6, course, 63)
            is_seam = ((x + stagger) % 6 == 0) or (in_c == 3)
            if y <= 6:
                # Lead/zinc ridge flashing (`마루 함석`)
                col = C("ibushi", 6 if y == 5 else 4)
            elif is_seam:
                col = C("rooftile", 0 if x > 54 else 1)
            else:
                base = 4 if (x < 48 and n % 3 != 0) else (3 if n % 2 == 0 else 2)
                col = C("ibushi", base)
                if n % 17 == 0 and y > 10:
                    col = C("moss", 2 if x > 48 else 3)
            cv.p(x, y, col)

    # Lower corrugated oxidized-tin awning apron (`함석 차양 지붕`, x=3..92, y=29..36)
    cv.rect(3, 29, 92, 36, C("steel", 0))
    for y in range(30, 36):
        for x in range(4, 92):
            rib = (x - 4) % 3
            n = _hnoise(x // 3, y, 79)
            if y == 35:
                # Scalloped tin drip edge + rust
                cv.p(x, y, C("cha", 3) if n % 5 == 0 else C("steel", 2))
            elif rib == 0:
                cv.p(x, y, C("steel", 5 if x < 50 else 4))
            elif n % 9 == 0:
                # Oxidized rust streak on weathered tin roof
                cv.p(x, y, C("cha", 4 if rib == 1 else 3))
            else:
                cv.p(x, y, C("rooftile", 3 if rib == 1 else 2))

    # Old Red-Brick Chimney on Left-Rear Slope (`x=14..23, y=2..19`)
    cv.rect(15, 18, 25, 20, C("rooftile", 0))  # Roof shadow & lead flashing
    cv.rect(14, 3, 23, 18, C("brick", 0))
    draw_brick_wall(cv, 14, 4, 23, 18, seed=88)
    # Sooty corbelled chimney crown & clay flue pot (`y=2..5`)
    cv.rect(13, 3, 24, 5, C("kuro", 1))
    cv.hline(14, 23, 3, C("stone", 4))
    cv.rect(16, 2, 21, 3, C("cha", 3))
    cv.hline(17, 20, 2, C("kuro", 0))

    # Dusty Iron-Framed Attic Skylight (`천창`, x=50..74, y=12..25)
    cv.rect(51, 24, 76, 26, C("rooftile", 0))  # Cast shadow on slate
    cv.rect(50, 12, 74, 24, C("steel", 0))
    cv.frame(51, 13, 73, 23, C("steel", 4))
    # 3 glass skylight panes with warm candlelit attic glow & diagonal sky reflection
    for px0, px1 in ((52, 58), (59, 65), (66, 72)):
        cv.rect(px0, 14, px1, 22, C("glass", 2))
        cv.rect(px0 + 1, 17, px1 - 1, 21, C("orange", 4))
        cv.hline(px0 + 1, px1 - 1, 19, C("yellow", 4))
        cv.line(px0, 17, px0 + 3, 14, C("glass", 6))

    return cv


# ==============================================================================
# 3. Barricaded Memorial Funeral Hall (`oz-f18-bld-funeral-memorial-hall.png`)
#    Size: 8x7 (128x112px), signSlot: {"dx":2, "dy":4, "w":4, "h":1} -> x=32..95, y=64..79
# ==============================================================================
def build_funeral_memorial_hall() -> Canvas:
    """128x112px: Somber Korean hospital annex / memorial funeral hall (장례식장) in 3/4 view:
      - Grey granite & dark slate roof (y=3..42 = 37.7% height) with elevator housing
        & negative-pressure ventilation units.
      - Solemn stone-clad facade with Mode-1 White-Chrysanthemum + Lotus-Lantern
        pictogram fascia sign at `signSlot` (x=32..95, y=64..79, ZERO text!).
      - White condolence flower wreath stands (근조 화환 silhouettes without letters)
        flanking the wooden-plank & hazard-tape barricaded glass entrance doors.
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. 2-Tone Contact Shadow & Solemn Granite Steps Plinth (y=102..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 105, 124, 111, wall_right_cast=(122, 42, 106))
    draw_ground_shadow(cv, 34, 107, 93, 111)

    # Full-width dark granite foundation plinth (`x=5..122, y=102..107`)
    cv.rect(5, 102, 122, 107, C("stone", 0))
    cv.hline(6, 121, 103, C("stone", 5))
    cv.hline(6, 121, 104, C("stone", 3))
    cv.hline(6, 121, 105, C("pavement", 2))
    cv.hline(6, 121, 106, C("pavement", 1))

    # ------------------------------------------------------------------
    # B. Solemn Stone-Clad Upper Facade (y=42..63) & 1F Facade Wall (y=80..103)
    # ------------------------------------------------------------------
    draw_ashlar_wall(cv, 6, 42, 121, 103, ramp="stone", course_h=6, block_w=12, seed=53)

    # Polished cool-granite structural pilasters (`x=6..11`, `x=40..44`, `x=83..87`, `x=116..121`)
    for px0, px1 in ((6, 11), (40, 44), (83, 87), (116, 121)):
        cv.rect(px0, 42, px1, 102, C("stone", 0))
        for y in range(43, 102):
            band = (y - 42) % 8 == 0
            for x in range(px0 + 1, px1):
                if band:
                    cv.p(x, y, C("stone", 2))
                elif x == px0 + 1:
                    cv.p(x, y, C("coolwhite", 4))
                elif x == px1 - 1:
                    cv.p(x, y, C("stone", 2))
                else:
                    cv.p(x, y, C("stone", 4))

    # 2F Memorial Chapel Windows (`분향실 창문`: Left x=14..37, Center x=47..80, Right x=90..113, y=45..61)
    for idx_w, (wx0, wx1) in enumerate(((14, 37), (47, 80), (90, 113))):
        cv.rect(wx0, 45, wx1, 61, C("ink", 0))
        cv.frame(wx0 + 1, 46, wx1 - 1, 60, C("coolwhite", 3))
        cv.rect(wx0 + 2, 47, wx1 - 2, 59, C("glass", 0))
        # Subtle vertical louvers / mourning blinds & dim altar candle glow inside
        for x in range(wx0 + 3, wx1 - 2):
            if (x - wx0) % 4 == 0:
                cv.vline(x, 47, 54, C("coolwhite", 2))
            elif (x - wx0) % 2 == 0:
                cv.vline(x, 47, 52, C("glass", 2))
        # Faint memorial altar glow in center & left chapels
        wmx = (wx0 + wx1) // 2
        if idx_w in (0, 1):
            cv.rect(wmx - 4, 55, wmx + 4, 58, C("white", 4))
            cv.p(wmx - 2, 54, C("yellow", 5))
            cv.p(wmx + 2, 54, C("yellow", 5))
        # Steel vertical mullions
        if idx_w == 1:
            cv.vline(58, 46, 60, C("steel", 3))
            cv.vline(69, 46, 60, C("steel", 3))
        else:
            cv.vline(wmx, 46, 60, C("steel", 3))
        # Lockdown quarantine diagonal shutter bar on right window
        if idx_w == 2:
            cv.line(wx0 + 3, 58, wx1 - 3, 48, C("yellow", 4))
            cv.line(wx0 + 3, 59, wx1 - 3, 49, C("kuro", 1))
        cv.line(wx0 + 2, 51, wx0 + 6, 47, C("glass", 5))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    White Chrysanthemum (`흰 국화`) + Lotus Memorial Lanterns — ZERO text!
    # ------------------------------------------------------------------
    # Full-width dark granite & brushed steel fascia (`x=5..122, y=64..79`)
    cv.rect(5, 64, 122, 79, C("ink", 0))
    cv.frame(6, 65, 121, 78, C("stone", 4))
    cv.hline(6, 121, 65, C("coolwhite", 4))
    cv.hline(6, 121, 78, C("stone", 2))

    # Flanking somber stone relief panels outside signSlot (`x=8..30` & `x=97..119`)
    for sx0, sx1 in ((8, 30), (97, 119)):
        cv.rect(sx0, 67, sx1, 76, C("kuro", 1))
        cv.frame(sx0, 67, sx1, 76, C("stone", 3))
        smx = (sx0 + sx1) // 2
        # Subtle silver-white mourning lotus bud icon
        cv.vline(smx, 69, 74, C("coolwhite", 4))
        cv.rect(smx - 1, 70, smx + 1, 72, C("white", 5))
        cv.hline(sx0 + 3, sx1 - 3, 73, C("stone", 4))

    # Strict `signSlot` Box (`x=32..95, y=64..79`): Solemn Silver-Granite & Slate Fascia
    cv.rect(32, 64, 95, 79, C("ink", 0))
    cv.frame(32, 65, 95, 78, C("coolwhite", 4))
    cv.hline(32, 95, 65, C("white", 5))
    cv.frame(33, 66, 94, 77, C("stone", 3))
    # Deep charcoal-slate inner plate (`x=34..93, y=67..76`)
    for y in range(67, 77):
        for x in range(34, 94):
            cv.p(x, y, C("kuro", 1 if (y <= 70 and (x + y) % 3 == 0) else 0))

    # Central White Chrysanthemum Pictogram (`흰 국화`, cx=63.5, cy=71.5, r=6)
    for dy in range(-5, 6):
        for dx in range(-7, 8):
            dist = math.hypot(dx * 0.85, dy)
            px, py = 64 + dx, 71 + dy
            if dist <= 1.4:
                cv.p(px, py, C("yellow", 4))  # Pale stamen center
            elif dist <= 3.2:
                # Inner dense white petals
                cv.p(px, py, C("white", 6 if (dx + dy) % 2 == 0 else 5))
            elif dist <= 5.1:
                # Radiating chrysanthemum outer petals (8-fold petal modulation)
                ang = math.atan2(dy, dx)
                petal = math.cos(ang * 8.0)
                if dist <= 4.3 + 0.8 * petal:
                    cv.p(px, py, C("white", 5) if dy <= 0 else C("coolwhite", 4))
    # Two subtle dark-green calyx leaves under blossom
    cv.hline(59, 61, 75, C("moss", 4))
    cv.hline(66, 68, 75, C("moss", 3))

    # Flanking Pair of Glowing White Lotus Memorial Lanterns (`연등`, cx=44 & cx=83, cy=71)
    for lcx in (44, 83):
        # Dark bronze lotus base
        cv.hline(lcx - 3, lcx + 3, 75, C("stone", 4))
        cv.hline(lcx - 2, lcx + 2, 74, C("moss", 3))
        # Glowing white-cream lotus petals (`y=69..73`)
        cv.rect(lcx - 3, 70, lcx + 3, 73, C("coolwhite", 4))
        cv.rect(lcx - 2, 69, lcx + 2, 73, C("white", 6))
        cv.vline(lcx, 68, 72, C("yellow", 5))  # Inner warm candle core
        cv.p(lcx - 3, 71, C("white", 5))
        cv.p(lcx + 3, 71, C("white", 5))

    # ------------------------------------------------------------------
    # D. 1F Barricaded Glass Entrance & White Condolence Wreath Stands (y=80..108)
    # ------------------------------------------------------------------
    # Cantilevered funeral canopy (`x=36..91, y=80..84`) with black/white mourning bunting (`조문 휘장`)
    cv.rect(36, 80, 91, 83, C("ink", 0))
    cv.hline(37, 90, 81, C("coolwhite", 4))
    cv.hline(37, 90, 82, C("stone", 3))
    # Pleated black-and-white mourning cloth swag under canopy (`y=83..85`, pure cloth folds, zero text!)
    for x in range(38, 90):
        seg = ((x - 38) // 6) % 2
        swag = 1 if ((x - 38) % 6 in (2, 3)) else 0
        col = C("white", 5) if seg == 0 else C("kuro", 1)
        cv.p(x, 83, col)
        if swag:
            cv.p(x, 84, col)

    # Barricaded Double Tinted-Glass Entrance Doors (`x=46..81, y=85..103`)
    cv.rect(46, 85, 81, 103, C("steel", 0))
    cv.frame(47, 86, 80, 102, C("steel", 4))
    for dx0, dx1 in ((48, 62), (65, 79)):
        cv.rect(dx0, 87, dx1, 102, C("glass", 1))
        cv.rect(dx0 + 1, 88, dx1 - 1, 96, C("glass", 0))
        cv.line(dx0 + 1, 92, dx0 + 5, 88, C("glass", 4))
    cv.vline(63, 86, 102, C("ink", 0))
    cv.vline(64, 86, 102, C("steel", 4))

    # Nailed Wooden Quarantine Barricade Planks + Diagonal Hazard Tape over Doors!
    # Upper & lower horizontal/angled timber planks (`x=45..82`)
    for x in range(45, 83):
        py1 = 90 + (x - 45) // 19
        py2 = 98 - (x - 45) // 19
        cv.p(x, py1 - 1, C("darkwood", 0))
        cv.p(x, py1, C("cedar", 4))
        cv.p(x, py1 + 1, C("wood", 3))
        cv.p(x, py1 + 2, C("darkwood", 0))

        cv.p(x, py2 - 1, C("darkwood", 0))
        cv.p(x, py2, C("cedar", 4))
        cv.p(x, py2 + 1, C("wood", 2))
        cv.p(x, py2 + 2, C("darkwood", 0))
    # Nail heads & central steel chain + red quarantine seal tag (`x=62..65, y=93..96`)
    for nx in (48, 79):
        cv.p(nx, 90, C("steel", 5))
        cv.p(nx, 98, C("steel", 5))
    cv.rect(62, 93, 65, 96, C("steel", 4))
    cv.rect(63, 95, 64, 97, C("red", 4))  # Red bio/occult quarantine seal tag (solid pixels)
    # Yellow-and-dark diagonal quarantine tape strip (`x=46..81, y=93..94`)
    for x in range(46, 82):
        if x < 62 or x > 65:
            cv.p(x, 94, C("yellow", 4) if (x // 2) % 2 == 0 else C("kuro", 1))

    # Flanking 4 White Condolence Flower Wreath Stands (`근조 화환` — pure floral silhouettes, ZERO text!)
    # Two stands on Left (`cx=16`, `cx=30`) and Two stands on Right (`cx=97`, `cx=111`)
    for wcx in (16, 30, 97, 111):
        # Wooden A-frame tripod legs (`y=95..105`)
        cv.line(wcx - 2, 94, wcx - 5, 105, C("darkwood", 1))
        cv.line(wcx + 2, 94, wcx + 5, 105, C("darkwood", 1))
        cv.vline(wcx, 94, 104, C("wood", 2))
        # Lower secondary floral tier (`y=94..97`)
        cv.rect(wcx - 4, 95, wcx + 4, 97, C("foliage", 2))
        for fx in range(wcx - 3, wcx + 4, 2):
            cv.rect(fx, 95, fx + 1, 96, C("white", 5))
        # Main Circular White Chrysanthemum Wreath Ring (`cy=88`, outer r=6, inner hole r=2)
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                d = math.hypot(dx, dy)
                px, py = wcx + dx, 88 + dy
                if 2.1 <= d <= 6.0:
                    if d >= 5.2:
                        cv.p(px, py, C("foliage", 2 if dy > 0 else 3))
                    elif (dx + dy) % 3 == 0:
                        cv.p(px, py, C("coolwhite", 4))
                    else:
                        cv.p(px, py, C("white", 6 if dy <= 0 else 5))
                elif d < 2.1:
                    cv.p(px, py, C("foliage", 1))
        # Top floral crown cluster (`y=81..83`)
        cv.rect(wcx - 2, 81, wcx + 2, 83, C("white", 6))
        cv.p(wcx - 3, 82, C("foliage", 4))
        cv.p(wcx + 3, 82, C("foliage", 3))
        # Blank plain white silk ribbons draping cleanly down (solid 2px wide, ZERO marks/letters!)
        cv.vline(wcx - 2, 91, 102, C("white", 6))
        cv.vline(wcx - 1, 91, 101, C("coolwhite", 4))
        cv.vline(wcx + 1, 91, 101, C("white", 5))
        cv.vline(wcx + 2, 91, 102, C("coolwhite", 3))

    # Wide 3-step granite entrance stairs (`x=38..89, y=104..108`) + scattered white petals
    for s_idx, (sx0, sx1, sy) in enumerate(((42, 85, 104), (40, 87, 106), (38, 89, 108))):
        cv.rect(sx0, sy, sx1, sy + 1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("stone", 5 - s_idx))
    for px_p, py_p in ((44, 106), (51, 108), (74, 106), (81, 108)):
        cv.p(px_p, py_p, C("white", 5))

    # ------------------------------------------------------------------
    # E. 3/4 Grey Granite & Dark Slate Roof with Ventilation Housings (y=3..42, 37.7% height)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 42, 120, 43, steps=1)

    # Overhanging granite cornice (`x=3..124, y=38..41`)
    cv.rect(3, 38, 124, 41, C("stone", 0))
    cv.hline(4, 123, 39, C("coolwhite", 5))
    cv.hline(4, 123, 40, C("stone", 4))

    # Sloped dark-slate mansard skirt + stepped granite parapet (`x=5..122, y=7..38`)
    cv.rect(5, 7, 122, 38, C("ibushi", 0))
    # North & side granite parapet coping walls (`y=7..11`, `x=6..9`, `x=118..121`)
    cv.rect(6, 8, 121, 11, C("stone", 5))
    cv.hline(6, 121, 8, C("coolwhite", 5))
    cv.hline(6, 121, 11, C("stone", 2))
    cv.rect(6, 8, 9, 37, C("stone", 5))
    cv.vline(6, 8, 37, C("coolwhite", 5))
    cv.rect(118, 8, 121, 37, C("stone", 3))

    # Dark slate border apron (`y=32..37`) + recessed rooftop tarmac deck (`x=10..117, y=12..31`)
    draw_tarmac_roof_deck(cv, 10, 12, 117, 31, seed=67)
    for y in range(32, 38):
        for x in range(10, 118):
            cv.p(x, y, C("ibushi", 2 if (x - 10) % 5 == 0 else (3 if y < 35 else 1)))

    # Left-Rear Granite Elevator/Morgue Penthouse (`x=13..35, y=3..25`)
    cv.rect(14, 24, 37, 27, C("kuro", 0))
    cv.rect(13, 3, 35, 24, C("stone", 0))
    cv.rect(14, 4, 34, 8, C("stone", 5))  # 3/4 Penthouse flat roof plane
    cv.hline(14, 34, 4, C("coolwhite", 5))
    cv.rect(14, 9, 34, 23, C("stone", 3))
    # Louvered exhaust grille + steel service door
    cv.rect(16, 12, 23, 19, C("steel", 0))
    for ly in (13, 15, 17):
        cv.hline(17, 22, ly, C("steel", 4))
    cv.rect(26, 13, 31, 23, C("steel", 0))
    cv.rect(27, 14, 30, 22, C("steel", 2))
    cv.p(29, 18, C("white", 5))

    # Twin Negative-Pressure Quarantine Ventilation Housings & Stainless Ducts (`x=44..113, y=9..30`)
    for hx0, hx1 in ((45, 73), (84, 112)):
        cv.rect(hx0 + 1, 26, hx1 + 2, 29, C("kuro", 0))  # Shadow on roof deck
        cv.rect(hx0, 11, hx1, 26, C("steel", 0))
        # 3/4 Top steel hood plane (`y=12..15`)
        cv.rect(hx0 + 1, 12, hx1 - 1, 15, C("steel", 5))
        cv.hline(hx0 + 1, hx1 - 1, 12, C("coolwhite", 5))
        # Front housing body (`y=16..25`)
        cv.rect(hx0 + 1, 16, hx1 - 1, 25, C("concrete", 3))
        # Twin dark exhaust fan grilles + pale UV-sterilizer glow slit
        for fx in (hx0 + 4, hx0 + 13):
            cv.rect(fx, 18, fx + 6, 23, C("kuro", 0))
            cv.frame(fx, 18, fx + 6, 23, C("steel", 4))
            cv.p(fx + 3, 20, C("steel", 5))
        # HEPA / UV bio-filter chamber on right side of unit
        cv.rect(hx1 - 7, 17, hx1 - 3, 23, C("glass", 2))
        cv.vline(hx1 - 5, 18, 22, C("glass", 5))
    # Connecting stainless exhaust duct bridge (`x=73..84, y=18..22`)
    cv.rect(73, 18, 84, 22, C("steel", 0))
    cv.hline(74, 83, 19, C("steel", 6))
    cv.hline(74, 83, 20, C("steel", 4))
    cv.hline(74, 83, 21, C("steel", 2))

    return cv


# ==============================================================================
# 4. Quarantine Zone Fire & Rescue Station (`oz-f18-bld-fire-rescue-station.png`)
#    Size: 8x7 (128x112px), signSlot: {"dx":2, "dy":4, "w":4, "h":1} -> x=32..95, y=64..79
# ==============================================================================
def build_fire_rescue_station() -> Canvas:
    """128x112px: Korean neighborhood fire & disaster rescue station in 3/4 view:
      - Concrete roof (y=2..41 = 37.4% height) with left hose-drying tower + civil-defense
        siren mast & right lattice radio comms antenna + emergency generator.
      - Crimson-accented concrete facade with Mode-1 Maltese/Flame-Shield + Crossed-Axes
        rescue crest pictogram signboard at `signSlot` (x=32..95, y=64..79, ZERO text/numbers
        — strictly NO "119"!).
      - Twin wide red/steel apparatus bay roller shutters (Bay 2 partially raised showing
        hose reels & fire engine bumper/headlights) and sandbagged personnel door.
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. Contact Shadow & Concrete Driveway Apron with Safety Curb (y=103..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 105, 124, 111, wall_right_cast=(122, 41, 106))

    # Concrete apparatus apron (`x=5..122, y=103..108`)
    cv.rect(5, 103, 122, 108, C("pavement", 0))
    for y in range(104, 108):
        for x in range(6, 122):
            if y == 107:
                # Yellow-and-dark emergency clearance curb stripe along front edge
                cv.p(x, y, C("yellow", 4) if ((x // 3) % 2 == 0) else C("asphalt", 1))
            else:
                cv.p(x, y, C("concrete", 4 if y == 104 else 3))
    # Subtle rubber tire tracks emerging from Bay 1 (`x=17, 39`) & Bay 2 (`x=60, 82`)
    for tx in (17, 39, 60, 82):
        cv.rect(tx, 104, tx + 2, 106, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Crimson-Accented Concrete Facade (y=42..63 & y=80..103)
    # ------------------------------------------------------------------
    draw_ashlar_wall(cv, 6, 42, 121, 103, ramp="concrete", course_h=7, block_w=14, seed=99)

    # Vertical Crimson Structural Accent Fins (`진홍 구조 핀`: x=6..10, x=49..52, x=91..94, x=117..121)
    for fx0, fx1 in ((6, 10), (49, 52), (91, 94), (117, 121)):
        cv.rect(fx0, 42, fx1, 103, C("red", 0))
        cv.vline(fx0 + 1, 42, 102, C("red", 4))
        for x in range(fx0 + 2, fx1):
            cv.vline(x, 42, 102, C("red", 3 if x < fx1 - 1 else 2))

    # 2F Ready-Room & Dispatch Operations Windows (`x=13..46` & `x=55..88`, `x=97..114`, y=45..60)
    # Window 1: Dispatch Comms Room (`x=13..46`)
    cv.rect(13, 45, 46, 60, C("steel", 0))
    cv.frame(14, 46, 45, 59, C("steel", 5))
    cv.rect(15, 47, 44, 58, C("glass", 1))
    cv.hline(15, 44, 48, C("coolwhite", 5))  # Fluorescent ceiling tube
    # Glowing tactical city-quarantine map screen inside (`x=18..31, y=50..56`)
    cv.rect(18, 50, 31, 56, C("kuro", 0))
    cv.frame(18, 50, 31, 56, C("steel", 4))
    cv.hline(20, 29, 52, C("teal", 4))
    cv.vline(24, 51, 55, C("teal", 5))
    cv.p(26, 53, C("red", 5))  # Red outbreak hotspot dot
    cv.p(22, 54, C("orange", 5))
    cv.vline(34, 46, 59, C("steel", 3))
    cv.line(15, 51, 19, 47, C("glass", 6))

    # Window 2: Turnout Bunker-Gear Ready Room (`x=55..88`)
    cv.rect(55, 45, 88, 60, C("steel", 0))
    cv.frame(56, 46, 87, 59, C("steel", 5))
    cv.rect(57, 47, 86, 58, C("glass", 1))
    cv.hline(57, 86, 48, C("orange", 4))
    # Hanging yellow/orange firefighter turnout coats with reflective stripes (`x=60..83`)
    for gx in (60, 66, 74, 80):
        cv.rect(gx, 51, gx + 3, 57, C("orange", 4))
        cv.hline(gx, gx + 3, 54, C("yellow", 5))
    cv.vline(71, 46, 59, C("steel", 3))
    cv.line(57, 51, 61, 47, C("glass", 6))

    # Window 3: Right Stairwell / Watch Window (`x=97..114, y=45..60`)
    cv.rect(97, 45, 114, 60, C("steel", 0))
    cv.frame(98, 46, 113, 59, C("steel", 5))
    cv.rect(99, 47, 112, 58, C("glass", 2))
    cv.vline(105, 46, 59, C("steel", 3))
    cv.hline(99, 112, 52, C("steel", 3))
    cv.line(99, 50, 102, 47, C("glass", 6))

    # Exterior crimson strobe klaxons on piers (`x=50, y=61` & `x=92, y=61`)
    for kx in (50, 92):
        cv.rect(kx, 60, kx + 1, 62, C("red", 5))
        cv.p(kx, 60, C("white", 6))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Maltese / Flame-Shield + Crossed Rescue Axes Crest — ZERO text/numbers ("119" FORBIDDEN)!
    # ------------------------------------------------------------------
    # Full-width crimson & steel emergency fascia (`x=5..122, y=64..79`)
    cv.rect(5, 64, 122, 79, C("ink", 0))
    cv.frame(6, 65, 121, 78, C("red", 3))
    cv.hline(6, 121, 65, C("red", 4))
    cv.hline(6, 121, 78, C("maple", 2))

    # Flanking emergency red-and-white strobe lightbar pods outside signSlot (`x=8..30` & `x=97..119`)
    for lx0, lx1 in ((8, 30), (97, 119)):
        cv.rect(lx0, 67, lx1, 76, C("kuro", 1))
        cv.frame(lx0, 67, lx1, 76, C("steel", 4))
        # Red-White-Amber emergency warning lightbar blocks (pure light lenses, zero digits!)
        cv.rect(lx0 + 3, 70, lx0 + 8, 73, C("red", 4))
        cv.hline(lx0 + 4, lx0 + 7, 71, C("red", 5))
        cv.rect(lx0 + 9, 70, lx0 + 13, 73, C("white", 6))
        cv.rect(lx0 + 14, 70, lx1 - 3, 73, C("orange", 5))

    # Strict `signSlot` Box (`x=32..95, y=64..79`): Brushed-Steel & Crimson Rescue Crest Fascia
    cv.rect(32, 64, 95, 79, C("ink", 0))
    cv.frame(32, 65, 95, 78, C("steel", 6))
    cv.frame(33, 66, 94, 77, C("red", 4))
    # Deep midnight charcoal-navy enamel background (`x=34..93, y=67..76`)
    for y in range(67, 77):
        for x in range(34, 94):
            cv.p(x, y, C("navy", 0) if (x + y) % 2 == 0 else C("kuro", 0))

    # Decorative crimson-and-silver safety chevron wings on left (`x=37..45`) & right (`x=82..90`)
    for side_s, base_cx in ((-1, 41), (1, 86)):
        for dy in range(-3, 4):
            off = abs(dy) * (-side_s)
            cv.p(base_cx + off, 71 + dy, C("white", 6))
            cv.p(base_cx + off + side_s, 71 + dy, C("red", 4))
            cv.p(base_cx + off + side_s * 3, 71 + dy, C("orange", 5))

    # Crossed Rescue Fire Axes (`교차 소방 도끼`, x=49..78, y=67..76) behind central shield
    for step in range(-5, 6):
        # Diagonal wooden/fiberglass axe shafts
        cv.p(63 + step * 2, 71 + step, C("orange", 4))
        cv.p(64 + step * 2, 71 + step, C("cha", 5))
        cv.p(64 - step * 2, 71 + step, C("orange", 4))
        cv.p(63 - step * 2, 71 + step, C("cha", 5))
    # Upper-left & upper-right gleaming steel fire-axe blades (`x=50..54` & `x=73..77`, `y=67..70`)
    for ax0, dir_a in ((50, -1), (74, 1)):
        cv.rect(ax0, 67, ax0 + 3, 70, C("steel", 5))
        cv.vline(ax0 + (0 if dir_a < 0 else 3), 67, 70, C("white", 6))  # Honed cutting edge
        cv.p(ax0 + (3 if dir_a < 0 else 0), 68, C("red", 4))  # Red axe collar

    # Central Maltese Cross / Rescue Flame-Shield Pictogram (`x=57..70, y=67..76`)
    for y in range(67, 77):
        ry = y - 67
        half = 6 if ry <= 5 else max(2, int(round(6 - (ry - 5) * 1.1)))
        sx0, sx1 = 64 - half, 63 + half
        # Maltese notched corners on mid-sides & top
        for x in range(sx0, sx1 + 1):
            is_border = x in (sx0, sx1) or y in (67, 76)
            if is_border:
                cv.p(x, y, C("white", 6 if (x < 64 and y < 73) else 4))
            else:
                cv.p(x, y, C("red", 3 if x < 64 else 2))
    # Stylized 3-Tongue Golden Rescue Flame inside Shield (`x=61..66, y=69..74`)
    cv.rect(61, 71, 66, 74, C("orange", 5))
    cv.vline(63, 69, 74, C("yellow", 5))
    cv.vline(64, 69, 74, C("yellow", 5))
    cv.p(61, 70, C("orange", 5))
    cv.p(66, 70, C("orange", 4))
    cv.rect(63, 72, 64, 74, C("white", 6))  # Hot white-gold flame heart

    # ------------------------------------------------------------------
    # D. Twin Wide Red/Steel Apparatus Bays & Sandbagged Personnel Door (y=80..104)
    # ------------------------------------------------------------------
    # Steel lintel beam across bays (`x=9..91, y=80..82`) + Overhead floodlights
    cv.rect(9, 80, 91, 82, C("steel", 0))
    cv.hline(10, 90, 81, C("steel", 5))
    for flx in (28, 72):
        cv.rect(flx - 2, 80, flx + 2, 81, C("white", 6))

    # BAY 1 (`x=11..47, y=82..103`): Closed Crimson & Brushed-Steel Apparatus Roller Shutter
    cv.rect(11, 82, 47, 103, C("red", 0))
    cv.frame(12, 83, 46, 102, C("steel", 4))
    for y in range(84, 101):
        slat = (y - 84) % 3
        for x in range(13, 46):
            if 90 <= y <= 92 and ((16 <= x <= 22) or (26 <= x <= 32) or (36 <= x <= 42)):
                # Rectangular safety vision lites (pure glass panes, zero numbers!)
                cv.p(x, y, C("glass", 5 if y == 90 else 3))
            elif slat == 2:
                cv.p(x, y, C("maple", 1))
            elif slat == 0:
                cv.p(x, y, C("red", 4 if x < 34 else 3))
            else:
                cv.p(x, y, C("maple", 4 if x < 34 else 3))
    # Bottom high-visibility red/white chevron bumper strip (`y=101..102`)
    for x in range(13, 46):
        cv.p(x, 101, C("white", 6) if ((x // 2) % 2 == 0) else C("red", 4))
        cv.p(x, 102, C("steel", 2))

    # BAY 2 (`x=53..89, y=82..103`): Partially Raised Roller Shutter Showing Hose Reels & Fire Truck!
    cv.rect(53, 82, 89, 103, C("steel", 0))
    cv.frame(54, 83, 88, 103, C("steel", 4))
    # Upper partially rolled-up crimson shutter (`y=84..91`)
    for y in range(84, 91):
        slat = (y - 84) % 3
        for x in range(55, 88):
            if slat == 2:
                cv.p(x, y, C("maple", 1))
            else:
                cv.p(x, y, C("red", 4 if slat == 0 else 3))
    cv.hline(55, 87, 91, C("white", 5))  # Bottom steel bar of raised shutter

    # Shadowed apparatus bay interior (`x=55..87, y=92..103`)
    cv.rect(55, 92, 87, 103, C("kuro", 0))
    cv.hline(56, 86, 92, C("orange", 4))  # Interior bay ceiling worklight glow
    # Left wall-mounted Yellow & Red Fire Hose Reels (`x=56..62, y=94..101`)
    cv.rect(56, 94, 61, 101, C("steel", 2))
    cv.rect(57, 95, 60, 97, C("yellow", 4))  # Coiled yellow attack hose
    cv.rect(57, 98, 60, 100, C("red", 4))    # Coiled red booster hose
    # Parked Fire Engine Nose / Chrome Bumper & Glowing Headlights inside Bay 2 (`x=64..85, y=93..103`)
    cv.rect(65, 93, 84, 99, C("red", 3))
    cv.hline(66, 83, 94, C("glass", 4))      # Lower windshield edge
    # Chrome grille + glowing dual headlights
    cv.rect(70, 96, 79, 99, C("steel", 5))
    cv.hline(71, 78, 97, C("steel", 2))
    cv.rect(66, 97, 68, 98, C("white", 6))   # Left headlight
    cv.p(69, 97, C("orange", 5))             # Amber turn lamp
    cv.rect(81, 97, 83, 98, C("white", 6))   # Right headlight
    cv.p(80, 97, C("orange", 5))
    # Heavy steel bumper + dark tires (`y=100..103`)
    cv.hline(65, 84, 100, C("white", 5))
    cv.hline(65, 84, 101, C("steel", 3))
    cv.rect(66, 101, 69, 103, C("asphalt", 1))
    cv.rect(80, 101, 83, 103, C("asphalt", 1))

    # Yellow steel crash bollards protecting bay pillars (`x=10, 48, 52, 90`, `y=98..104`)
    for bx in (10, 48, 52, 90):
        cv.rect(bx, 98, bx + 1, 104, C("kuro", 0))
        cv.vline(bx, 99, 103, C("yellow", 5))
        cv.p(bx, 101, C("kuro", 1))

    # Right Reinforced Personnel Door + Stacked Sandbag Barricade (`x=96..116, y=83..105`)
    # Red overhang hood + alarm gong
    cv.rect(95, 81, 117, 83, C("red", 3))
    cv.hline(96, 116, 81, C("red", 5))
    cv.rect(105, 79, 107, 80, C("red", 5))  # Fire alarm bell
    # Steel personnel door (`x=97..115, y=83..102`)
    cv.rect(97, 83, 115, 102, C("steel", 0))
    cv.frame(98, 84, 114, 101, C("steel", 4))
    cv.rect(99, 85, 113, 100, C("steel", 2))
    # Wired safety glass upper window
    cv.rect(101, 87, 111, 93, C("glass", 3))
    cv.line(101, 91, 105, 87, C("glass", 6))
    cv.vline(106, 85, 100, C("steel", 0))
    # Stacked Burlap Sandbag Barricade fortifying personnel door (`x=94..119, y=97..105`)
    draw_sandbag_cluster(cv, 95, 97, cols=4, rows=3)

    # ------------------------------------------------------------------
    # E. 3/4 Concrete Roof with Hose-Drying Tower/Siren & Comms Antenna (y=2..41, 37.4% height)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 42, 120, 43, steps=1)

    # Crimson-coped overhanging concrete cornice (`x=3..124, y=38..41`)
    cv.rect(3, 38, 124, 41, C("red", 0))
    cv.hline(4, 123, 39, C("red", 5))
    cv.hline(4, 123, 40, C("red", 3))

    # Concrete rooftop parapet walls (`x=5..122, y=9..38`)
    cv.rect(5, 9, 122, 38, C("concrete", 0))
    cv.rect(6, 10, 121, 13, C("concrete", 5))
    cv.hline(6, 121, 10, C("white", 6))
    cv.hline(6, 121, 13, C("concrete", 2))
    cv.rect(6, 10, 9, 37, C("concrete", 5))
    cv.vline(6, 10, 37, C("white", 6))
    cv.rect(118, 10, 121, 37, C("concrete", 3))

    # Recessed rooftop equipment tarmac deck (`x=10..117, y=14..37`)
    draw_tarmac_roof_deck(cv, 10, 14, 117, 37, seed=119)

    # Safety guardrail along front inside parapet (`x=36..115, y=35..37`)
    cv.hline(36, 115, 35, C("yellow", 4))
    for rx in range(38, 115, 9):
        cv.vline(rx, 35, 37, C("steel", 3))

    # Left-Rear Hose-Drying Tower (`호스건조탑`) + Civil-Defense Siren Mast (`x=12..32, y=2..31`)
    cv.rect(13, 29, 34, 32, C("kuro", 0))  # Shadow on roof deck
    cv.rect(12, 7, 32, 30, C("concrete", 0))
    # 3/4 Tower top cap with crimson trim (`y=8..12`)
    cv.rect(13, 8, 31, 11, C("concrete", 5))
    cv.hline(13, 31, 8, C("white", 6))
    cv.hline(13, 31, 12, C("red", 4))
    # Tower body (`y=13..29`) with vertical open louver shaft showing drying canvas fire hoses!
    cv.rect(13, 13, 31, 29, C("concrete", 4))
    cv.vline(13, 13, 29, C("concrete", 6))
    cv.rect(16, 15, 24, 28, C("kuro", 0))
    # Hanging cream/straw canvas fire hoses drying vertically inside tower shaft
    cv.vline(18, 16, 27, C("straw", 5))
    cv.vline(20, 16, 27, C("yellow", 4))
    cv.vline(22, 16, 26, C("straw", 4))
    for ly in range(17, 28, 3):
        cv.hline(16, 24, ly, C("steel", 3))  # Horizontal safety bars across shaft
    # Steel service hatch on right side of tower
    cv.rect(26, 20, 29, 28, C("red", 3))
    cv.frame(26, 20, 29, 28, C("steel", 1))

    # Omnidirectional Dual-Horn Civil-Defense Siren Mast atop Tower (`x=17..27, y=2..7`)
    cv.vline(22, 3, 7, C("steel", 5))
    cv.vline(23, 3, 7, C("steel", 2))
    # Left & right flared acoustic siren horns (`y=3..5`)
    cv.rect(17, 3, 20, 5, C("steel", 5))
    cv.vline(17, 2, 6, C("coolwhite", 5))
    cv.rect(25, 3, 28, 5, C("steel", 4))
    cv.vline(28, 2, 6, C("steel", 6))
    # Red rotating beacon crowning the siren (`x=22..23, y=2`)
    cv.rect(22, 2, 23, 3, C("red", 5))

    # Center Emergency Diesel Generator & HVAC Unit (`x=48..80, y=17..28`)
    cv.rect(49, 27, 82, 29, C("kuro", 0))
    cv.rect(48, 17, 80, 27, C("steel", 0))
    cv.rect(49, 18, 79, 20, C("red", 4))      # Crimson weatherproof generator canopy
    cv.hline(49, 79, 18, C("red", 5))
    cv.rect(49, 21, 79, 26, C("steel", 3))
    for vx in (52, 60, 68):
        cv.rect(vx, 22, vx + 5, 25, C("kuro", 0))
        cv.hline(vx + 1, vx + 4, 23, C("steel", 5))
    # Vertical exhaust muffler stack (`x=76..77, y=13..18`)
    cv.rect(76, 13, 77, 18, C("steel", 4))
    cv.p(76, 13, C("kuro", 1))

    # Right-Rear Lattice Radio Comms Antenna Mast (`통신 철탑`, x=94..108, y=2..30)
    cv.rect(96, 26, 106, 30, C("steel", 0))
    cv.rect(97, 27, 105, 29, C("concrete", 4))
    # Tapered steel cross-braced lattice tower (`y=5..26`)
    for y in range(5, 27):
        hw = 1 + (y - 5) // 6
        lx, rx = 101 - hw, 101 + hw
        cv.p(lx, y, C("steel", 6))
        cv.p(rx, y, C("steel", 3))
        if (y - 5) % 4 == 0:
            cv.hline(lx, rx, y, C("steel", 5))
        elif (y - 5) % 2 == 0:
            cv.p(101, y, C("steel", 4))
    # Crossbars, whip dipole aerials & red aviation warning light (`y=2..9`)
    cv.hline(95, 107, 8, C("steel", 5))
    cv.vline(95, 5, 10, C("white", 6))
    cv.vline(107, 5, 10, C("steel", 5))
    cv.vline(101, 2, 5, C("white", 6))
    cv.p(101, 2, C("red", 5))

    return cv


# ==============================================================================
# Metadata (`meta_v33.json`) & Atomic CLI Runner
# ==============================================================================
METADATA_V33 = [
    {
        "id": "oz-f18-bld-mountain-bell-pavilion",
        "name": "금줄 봉인 산사 범종각",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 2, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "temple",
            "bell-pavilion",
            "shamanic",
            "geumjul",
            "talisman",
        ],
        "description": "이끼 낀 팔작 기와지붕과 단청 처마의 동종 픽토그램 현판, 금줄과 황색 부적으로 봉인된 기둥 사이로 거대한 청동 범종과 당목이 매달린 산사 범종각",
    },
    {
        "id": "oz-f18-bld-occult-bookshop",
        "name": "골목 기담 고서점",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "bookshop",
            "antiquarian",
            "occult",
            "alley",
            "talisman-mirror",
        ],
        "description": "낡은 슬레이트·함석 지붕과 벽돌 굴뚝·천창, 펼쳐진 고서와 촛불 눈 픽토그램 목재 간판, 고서 더미와 명두경이 진열된 쇼윈도 및 세살 격자문을 갖춘 골목 기담 고서점",
    },
    {
        "id": "oz-f18-bld-funeral-memorial-hall",
        "name": "봉쇄된 평안 장례식장",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "funeral-hall",
            "memorial",
            "quarantine",
            "barricaded",
            "wreath",
        ],
        "description": "음압 환기 설비가 올라간 회색 화강석·슬레이트 지붕과 흰 국화·연등 픽토그램 파시아 간판, 판자와 통제선으로 봉쇄된 유리 출입구 양옆에 흰 근조 화환이 늘어선 장례식장",
    },
    {
        "id": "oz-f18-bld-fire-rescue-station",
        "name": "격리구역 소방안전센터",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "fire-station",
            "rescue",
            "emergency",
            "quarantine",
            "sandbag",
        ],
        "description": "호스건조탑·사이렌과 통신 안테나가 선 콘크리트 옥상, 불꽃 방패·교차 소방도끼 픽토그램 간판, 반쯤 열려 호스릴과 소방차 전면이 보이는 차고 셔터 및 모래주머니 출입구의 소방안전센터",
    },
]

BUILDERS = [
    ("oz-f18-bld-mountain-bell-pavilion.png", build_mountain_bell_pavilion, (96, 96)),
    ("oz-f18-bld-occult-bookshop.png", build_occult_bookshop, (96, 96)),
    ("oz-f18-bld-funeral-memorial-hall.png", build_funeral_memorial_hall, (128, 112)),
    ("oz-f18-bld-fire-rescue-station.png", build_fire_rescue_station, (128, 112)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v33.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    # Stage on the same filesystem (`meta_out.parent`) so `os.replace` is strictly atomic
    with tempfile.TemporaryDirectory(
        prefix=".stage_v33_occult_bld_b_", dir=str(meta_out.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[tuple[Path, Path]] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pb={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append((stage_path, out_dir / filename))

        if not all_ok:
            return 1

        stage_meta = stage_dir / "meta_v33.json"
        stage_meta.write_text(
            json.dumps(METADATA_V33, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        for stage_path, dest_path in staged_files:
            os.replace(stage_path, dest_path)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                pdest = pdir / dest_path.name
                with Image.open(dest_path) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(pdest)

        os.replace(stage_meta, meta_out)
        print(f"[META] Atomically replaced {len(METADATA_V33)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
