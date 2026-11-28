#!/usr/bin/env python3
"""Worker P1-03: Korean apartment complex buildings (101동~203동) for object-gen-v2 Phase 1.

Generates 6 pure 1-pass 3/4 top-down pixel-art sprites locked to fable-city.json:
  - mc-bld-kr-apt-corridor-A.png (96x160, 6x10): 101동 slab corridor apt (light grey & mint-green)
  - mc-bld-kr-apt-corridor-B.png (96x160, 6x10): 102동 slab veranda apt (warm cream & terracotta)
  - mc-bld-kr-apt-corridor-C.png (96x160, 6x10): 103동 slab veranda apt (dove-grey & navy-slate, solar)
  - mc-bld-kr-apt-tower-A.png    (96x192, 6x12): 201동 brand tower apt (crown frame, curtain-wall, granite podium)
  - mc-bld-kr-apt-tower-B.png    (96x192, 6x12): 202동 tower apt (roof garden pergola, warm stone & teal glass fins)
  - mc-bld-kr-apt-tower-C.png    (96x192, 6x12): 203동 tower apt (sculpted crown, solar, ivory & brick-red, piloti)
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
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase1-kr-blds" / "pieces"

DIGITS_4X7: dict[str, tuple[str, ...]] = {
    "0": (
        ".##.",
        "#..#",
        "#..#",
        "#..#",
        "#..#",
        "#..#",
        ".##.",
    ),
    "1": (
        "..#.",
        ".##.",
        "..#.",
        "..#.",
        "..#.",
        "..#.",
        ".###",
    ),
    "2": (
        ".##.",
        "#..#",
        "...#",
        "..#.",
        ".#..",
        "#...",
        "####",
    ),
    "3": (
        "###.",
        "...#",
        "...#",
        ".##.",
        "...#",
        "...#",
        "###.",
    ),
}


def _hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)


def _h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[str]], allowed: set[tuple[int, int, int]]) -> None:
        self.w = w
        self.h = h
        self.ramps = ramps
        self.allowed = allowed
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        rgba = _hex_to_rgba(arr[clamped])
        rgb = rgba[:3]
        assert rgb != (0, 0, 0) and rgb in self.allowed, f"Invalid color {ramp}[{idx}]={rgb}"
        return rgba

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            self.pix[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.pix[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.pix[x, y] = col

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_col: tuple[int, int, int, int],
        bot_col: tuple[int, int, int, int],
        left_col: tuple[int, int, int, int] | None = None,
        right_col: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.hline(x0, x1, y0, top_col)
        self.hline(x0, x1, y1, bot_col)
        self.vline(x0, y0, y1, left_col or top_col)
        self.vline(x1, y0, y1, right_col or bot_col)

    def draw_digits(
        self,
        text: str,
        x: int,
        y: int,
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> None:
        cx = x
        for ch in text:
            bmp = DIGITS_4X7[ch]
            if shadow is not None:
                for dy, row in enumerate(bmp):
                    for dx, cell in enumerate(row):
                        if cell == "#":
                            self.px(cx + dx + 1, y + dy + 1, shadow)
            for dy, row in enumerate(bmp):
                for dx, cell in enumerate(row):
                    if cell == "#":
                        self.px(cx + dx, y + dy, fg)
            cx += 5

    def fill_plaster(self, x0: int, y0: int, x1: int, y1: int, ramp: str, base_idx: int, seed: int = 1) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                h = _h2(x, y, seed)
                delta = 0
                if h % 13 == 0:
                    delta = 1
                elif h % 11 == 0:
                    delta = -1
                if x <= x0 + 1:
                    delta = max(delta, 1)
                elif x >= x1 - 1:
                    delta = min(delta, -1)
                self.px(x, y, self.c(ramp, base_idx + delta))

    def fill_ashlar_stone(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        base_idx: int,
        course_h: int = 5,
        block_w: int = 9,
        seed: int = 7,
    ) -> None:
        for y in range(y0, y1 + 1):
            ry = y - y0
            course = ry // course_h
            cy = ry % course_h
            offset = (course % 2) * (block_w // 2)
            for x in range(x0, x1 + 1):
                rx = x - x0 + offset
                bx = rx // block_w
                cx = rx % block_w
                block_tone = (_h2(bx, course, seed) % 3) - 1
                if cy == course_h - 1 or cx == block_w - 1:
                    col = self.c(ramp, base_idx - 2)
                elif cy == 0 or cx == 0:
                    col = self.c(ramp, base_idx + 1 + max(0, block_tone))
                else:
                    dp = 1 if _h2(x, y, seed + 3) % 17 == 0 else (-1 if _h2(x, y, seed + 5) % 19 == 0 else 0)
                    col = self.c(ramp, base_idx + block_tone + dp)
                self.px(x, y, col)

    def fill_brick(self, x0: int, y0: int, x1: int, y1: int, ramp: str = "brick", base_idx: int = 3, seed: int = 11) -> None:
        for y in range(y0, y1 + 1):
            ry = y - y0
            course = ry // 3
            cy = ry % 3
            offset = (course % 2) * 3
            for x in range(x0, x1 + 1):
                rx = x - x0 + offset
                bx = rx // 6
                cx = rx % 6
                if cy == 2:
                    col = self.c(ramp, base_idx - 2)
                elif cx == 5:
                    col = self.c(ramp, base_idx - 1)
                else:
                    v = _h2(bx, course, seed) % 5
                    delta = 1 if v == 0 else (-1 if v == 1 else (2 if v == 2 and cy == 0 else 0))
                    col = self.c(ramp, base_idx + delta)
                self.px(x, y, col)

    def draw_ground_shadow_and_walk(self, x0: int, x1: int, y_bot: int, y_roof_side: int) -> None:
        # Right-side cast shadow from top-left sun (opaque dark tarmac/asphalt, binary alpha)
        for y in range(y_roof_side, y_bot + 1):
            self.px(x1 + 1, y, self.c("asphalt", 0))
            if y >= y_roof_side + 4 and x1 + 2 < self.w:
                self.px(x1 + 2, y, self.c("asphalt", 1))
        # Subtle front curb / threshold shadow line at very bottom
        self.hline(x0 + 1, min(self.w - 1, x1 + 2), y_bot, self.c("asphalt", 0))

    def draw_shrub_planter(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        box_ramp: str = "stone",
        box_idx: int = 3,
        flower_ramp: str | None = None,
        seed: int = 23,
    ) -> None:
        bush_bot = y1 - 4
        # Planter box (bottom 4px)
        self.fill_ashlar_stone(x0, bush_bot + 1, x1, y1, box_ramp, box_idx, course_h=4, block_w=7, seed=seed)
        self.hline(x0, x1, bush_bot + 1, self.c(box_ramp, box_idx + 2))
        self.hline(x0, x1, y1, self.c(box_ramp, max(0, box_idx - 2)))
        # Rounded hedge foliage above
        for y in range(y0, bush_bot + 1):
            ny = (y - y0) / max(1, (bush_bot - y0))
            for x in range(x0, x1 + 1):
                if y == y0 and (x in (x0, x1) or _h2(x, y, seed) % 4 == 0):
                    continue
                h = _h2(x, y, seed + 9)
                # Top-left bright, bottom-right deep foliage
                shade = 5 if ny < 0.28 else (4 if ny < 0.58 else (2 if ny < 0.82 else 1))
                if (x - x0) < (x1 - x0) // 3 and ny < 0.65:
                    shade = min(6, shade + 1)
                if h % 5 == 0:
                    shade = min(6, shade + 1)
                elif h % 4 == 0:
                    shade = max(1, shade - 1)
                self.px(x, y, self.c("foliage", shade))
                if flower_ramp and y0 + 1 <= y <= bush_bot - 1 and h % 19 == 0:
                    self.px(x, y, self.c(flower_ramp, 4))

    def draw_glass_pane(self, x0: int, y0: int, x1: int, y1: int, glass_ramp: str = "glass", base_idx: int = 2, seed: int = 3) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = (x - x0) + (y - y0)
                if d in (2, 3) or d in (7,):
                    idx = base_idx + 3
                elif d in (1, 4, 8):
                    idx = base_idx + 2
                elif y == y0:
                    idx = max(0, base_idx - 1)
                elif y >= y1 - 1:
                    idx = base_idx + 1
                else:
                    idx = base_idx + (1 if _h2(x, y, seed) % 11 == 0 else 0)
                self.px(x, y, self.c(glass_ramp, idx))

    def draw_penthouse(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        wall_ramp: str,
        wall_idx: int,
        cap_ramp: str,
        cap_idx: int,
        shadow_col: tuple[int, int, int, int],
    ) -> None:
        # Cast shadow to right & bottom-right on roof deck
        self.rect(x1 + 1, y0 + 5, x1 + 5, y1 + 2, shadow_col)
        self.rect(x0 + 4, y1 + 1, x1 + 4, y1 + 2, shadow_col)
        roof_h = max(6, (y1 - y0) // 3)
        # 3/4 Penthouse flat roof top
        self.rect(x0 - 1, y0, x1 + 1, y0 + roof_h, self.c(cap_ramp, cap_idx))
        self.hline(x0 - 1, x1 + 1, y0, self.c(cap_ramp, cap_idx + 2))
        self.hline(x0, x1, y0 + 1, self.c(cap_ramp, cap_idx + 1))
        self.hline(x0 - 1, x1 + 1, y0 + roof_h, self.c(cap_ramp, max(0, cap_idx - 2)))
        # Penthouse front wall
        wy0 = y0 + roof_h + 1
        self.fill_plaster(x0, wy0, x1, y1, wall_ramp, wall_idx, seed=41)
        self.vline(x0, wy0, y1, self.c(wall_ramp, max(0, wall_idx - 2)))
        self.vline(x1, wy0, y1, self.c(wall_ramp, max(0, wall_idx - 2)))
        self.hline(x0, x1, wy0, self.c(wall_ramp, max(0, wall_idx - 2)))
        self.hline(x0, x1, y1, self.c(wall_ramp, max(0, wall_idx - 2)))
        # Steel access door + louver vent
        dx0 = x0 + 4
        dx1 = min(x1 - 3, dx0 + 7)
        dy0 = wy0 + 3
        self.rect(dx0, dy0, dx1, y1 - 1, self.c("steel", 2))
        self.box_outline(dx0, dy0, dx1, y1 - 1, self.c("steel", 0), self.c("steel", 0))
        self.vline(dx0 + 1, dy0 + 1, y1 - 2, self.c("steel", 4))
        self.px(dx1 - 2, (dy0 + y1) // 2, self.c("white", 5))
        if x1 - dx1 >= 7:
            vx0, vx1 = dx1 + 3, x1 - 3
            vy0, vy1 = dy0 + 1, min(y1 - 3, dy0 + 6)
            self.rect(vx0, vy0, vx1, vy1, self.c("steel", 1))
            for ly in range(vy0 + 1, vy1, 2):
                self.hline(vx0 + 1, vx1 - 1, ly, self.c("steel", 4))

    def draw_roof_vent(self, x0: int, y0: int, w: int, h: int, shadow_col: tuple[int, int, int, int]) -> None:
        x1, y1 = x0 + w - 1, y0 + h - 1
        self.rect(x1 + 1, y0 + 2, x1 + 3, y1 + 1, shadow_col)
        self.hline(x0 + 1, x1 + 2, y1 + 1, shadow_col)
        # Top cap
        self.rect(x0, y0, x1, y0 + 2, self.c("steel", 5))
        self.hline(x0, x1, y0, self.c("white", 6))
        # Body with louver slats
        self.rect(x0, y0 + 3, x1, y1, self.c("steel", 2))
        for ly in range(y0 + 4, y1, 2):
            self.hline(x0 + 1, x1 - 1, ly, self.c("steel", 4))
        self.box_outline(x0, y0, x1, y1, self.c("steel", 1), self.c("steel", 0), self.c("steel", 4), self.c("steel", 0))

    def draw_solar_rack(self, x0: int, y0: int, x1: int, y1: int, shadow_col: tuple[int, int, int, int]) -> None:
        # Support shadow underneath + right
        self.rect(x0 + 1, y1 + 1, x1 + 2, y1 + 2, shadow_col)
        self.vline(x1 + 1, y0 + 2, y1 + 1, shadow_col)
        # Aluminum frame
        self.rect(x0, y0, x1, y1, self.c("steel", 5))
        self.hline(x0, x1, y1, self.c("steel", 2))
        # Photovoltaic cells inside
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                if (x - x0) % 6 == 0:
                    col = self.c("steel", 4)
                elif y == (y0 + y1) // 2:
                    col = self.c("blue", 4)
                else:
                    d = (x - x0 + y - y0) % 7
                    col = self.c("blue", 3 if d in (1, 2) else 2) if y < (y0 + y1) // 2 else self.c("navy", 2 if d == 0 else 1)
                self.px(x, y, col)


def build_corridor_a(ramps: dict[str, list[str]], allowed: set[tuple[int, int, int]]) -> Canvas:
    """101동: 96x160 Korean slab-type corridor apartment (light grey & mint-green trim)."""
    cv = Canvas(96, 160, ramps, allowed)
    x0, x1 = 2, 93

    # --- 3/4 Flat Green Urethane Roof (y=6..41) + Penthouse (y=1..25) ---
    # Outer parapet walls
    cv.rect(x0, 6, x1, 41, cv.c("concrete", 4))
    cv.box_outline(x0, 6, x1, 41, cv.c("concrete", 6), cv.c("concrete", 1), cv.c("concrete", 5), cv.c("concrete", 1))
    # North inner parapet face (y=8..11)
    cv.rect(x0 + 3, 8, x1 - 3, 11, cv.c("concrete", 2))
    cv.hline(x0 + 3, x1 - 3, 12, cv.c("green", 1))

    # Green urethane waterproof deck (y=13..37)
    for y in range(13, 38):
        for x in range(x0 + 3, x1 - 2):
            base = 3 if y < 26 else 2
            if (x - x0) % 14 == 0 or (y - 13) % 8 == 0:
                col = cv.c("green", 1)  # expansion joint grid
            elif _h2(x, y, 101) % 9 == 0:
                col = cv.c("teal", base + 1)
            else:
                col = cv.c("green", base + (1 if _h2(x, y, 102) % 13 == 0 else 0))
            cv.px(x, y, col)
    # Perimeter gutter + drain scuppers
    cv.hline(x0 + 3, x1 - 3, 37, cv.c("green", 0))
    cv.rect(x0 + 5, 35, x0 + 7, 37, cv.c("kuro", 0))
    cv.rect(x1 - 7, 35, x1 - 5, 37, cv.c("kuro", 0))

    # Front parapet coping + mint trim cornice (y=38..42)
    cv.hline(x0 - 1, x1 + 1, 38, cv.c("white", 6))
    cv.hline(x0 - 1, x1 + 1, 39, cv.c("coolwhite", 4))
    cv.hline(x0 - 1, x1 + 1, 40, cv.c("teal", 3))
    cv.hline(x0, x1, 41, cv.c("teal", 1))
    cv.hline(x0, x1, 42, cv.c("kuro", 1))

    # Elevator penthouse box + rooftop vents
    cv.draw_penthouse(30, 1, 58, 25, "coolwhite", 4, "teal", 3, cv.c("green", 0))
    cv.draw_roof_vent(11, 16, 10, 9, cv.c("green", 0))
    cv.draw_roof_vent(68, 17, 10, 9, cv.c("green", 0))

    # --- Main Facade Body (y=43..129): 4 Stacked Exterior Corridor Stories ---
    cv.fill_plaster(x0, 43, x1, 129, "coolwhite", 4, seed=103)
    cv.vline(x0, 43, 158, cv.c("coolwhite", 1))
    cv.vline(x0 + 1, 43, 129, cv.c("white", 6))
    cv.vline(x1, 43, 158, cv.c("kuro", 1))

    # Right vertical accent wall band (x=74..92) with crisp '101'
    cv.fill_plaster(74, 43, 92, 129, "white", 5, seed=104)
    cv.vline(74, 43, 129, cv.c("coolwhite", 1))
    cv.rect(75, 43, 76, 129, cv.c("teal", 3))
    cv.rect(90, 43, 91, 129, cv.c("teal", 3))
    cv.vline(92, 43, 129, cv.c("teal", 1))
    # Mint header & footer bars around '101' number panel
    cv.rect(77, 46, 89, 49, cv.c("teal", 3))
    cv.hline(77, 89, 46, cv.c("teal", 5))
    cv.rect(77, 50, 89, 63, cv.c("white", 6))
    cv.draw_digits("101", 76, 53, cv.c("teal", 1), shadow=cv.c("coolwhite", 2))
    cv.rect(77, 64, 89, 66, cv.c("teal", 2))
    # Stairwell slit windows below '101'
    for sy in (72, 93, 114):
        cv.rect(80, sy, 86, sy + 10, cv.c("coolwhite", 1))
        cv.draw_glass_pane(81, sy + 1, 85, sy + 9, "glass", 2, seed=sy)
        cv.hline(80, 86, sy + 5, cv.c("white", 5))
        cv.hline(79, 87, sy + 11, cv.c("teal", 3))

    # 4 Stacked Corridor Stories (y=43..130, 22px each: 43..64, 65..86, 87..108, 109..130)
    for fl in range(4):
        fy0 = 43 + fl * 22
        fy1 = fy0 + 21
        # Corridor recessed gallery opening (x=6..72, dy=2..12)
        gy0, gy1 = fy0 + 2, fy0 + 12
        cv.rect(6, gy0, 72, gy1, cv.c("concrete", 1))
        cv.hline(6, 72, gy0, cv.c("kuro", 1))
        cv.hline(6, 72, gy0 + 1, cv.c("concrete", 0))
        # Structural intermediate columns along corridor
        for cx in (28, 50):
            cv.rect(cx, gy0, cx + 1, gy1, cv.c("coolwhite", 3))
        # 3 Unit bays inside corridor (6..27, 29..49, 51..72): unit steel door + barred hallway window + ceiling lamp
        for bx0, bx1 in ((7, 27), (30, 49), (52, 71)):
            # Ceiling light dot
            lx = (bx0 + bx1) // 2
            cv.px(lx, gy0 + 1, cv.c("yellow", 5))
            cv.px(lx - 1, gy0 + 1, cv.c("cream", 5))
            # Unit front door (left side of bay)
            dx0, dx1 = bx0 + 2, bx0 + 7
            cv.rect(dx0, gy0 + 3, dx1, gy1, cv.c("navy", 2))
            cv.box_outline(dx0, gy0 + 3, dx1, gy1, cv.c("coolwhite", 4), cv.c("kuro", 1))
            cv.px(dx1 - 1, gy0 + 7, cv.c("steel", 6))
            # Barred corridor window (right side of bay)
            wx0, wx1 = bx0 + 10, bx1 - 2
            cv.rect(wx0, gy0 + 3, wx1, gy0 + 10, cv.c("white", 5))
            cv.draw_glass_pane(wx0 + 1, gy0 + 4, wx1 - 1, gy0 + 9, "glass", 2, seed=fy0 + bx0)
            # Warm room glow in a couple of units
            if (fl + bx0) % 3 == 0:
                cv.rect(wx0 + 1, gy0 + 5, wx0 + 3, gy0 + 9, cv.c("cream", 5))
            cv.vline((wx0 + wx1) // 2, gy0 + 3, gy0 + 10, cv.c("white", 5))
            cv.hline(wx0 + 1, wx1 - 1, gy0 + 6, cv.c("steel", 4))

        # Exterior corridor parapet / railing wall (x=5..73, dy=13..21)
        ry0 = fy0 + 13
        cv.hline(5, 73, ry0, cv.c("white", 6))  # crisp top safety rail
        cv.hline(5, 73, ry0 + 1, cv.c("teal", 4))  # mint-green top band
        cv.hline(5, 73, ry0 + 2, cv.c("teal", 3))
        cv.fill_plaster(5, ry0 + 3, 73, fy1 - 1, "coolwhite", 4, seed=200 + fl)
        # Vertical panel joints + drain holes on corridor parapet
        for jx in (17, 28, 39, 50, 61):
            cv.vline(jx, ry0 + 3, fy1 - 1, cv.c("coolwhite", 2))
        for hx in (12, 34, 56):
            cv.px(hx, fy1 - 2, cv.c("kuro", 1))
        cv.hline(4, 73, fy1, cv.c("coolwhite", 1))

    # --- 1F Ground Floor Base (y=131..159): Ramp + Central Entrance (dx=2..3) + Mailboxes/Shrub ---
    cv.fill_ashlar_stone(x0, 131, x1, 158, "stone", 3, course_h=5, block_w=8, seed=105)
    cv.hline(x0, x1, 131, cv.c("white", 5))
    cv.hline(x0, x1, 132, cv.c("teal", 3))

    # Central communal entrance at dx=2..3 (x=32..63)
    # Overhanging concrete + mint canopy (y=129..135)
    cv.rect(31, 129, 64, 134, cv.c("coolwhite", 5))
    cv.hline(31, 64, 129, cv.c("white", 6))
    cv.rect(31, 132, 64, 133, cv.c("teal", 3))
    cv.hline(31, 64, 134, cv.c("teal", 1))
    cv.hline(32, 63, 135, cv.c("kuro", 1))
    # Entrance portal & automatic double glass doors (x=34..61, y=136..155)
    cv.rect(34, 136, 61, 155, cv.c("steel", 2))
    cv.box_outline(34, 136, 61, 155, cv.c("steel", 5), cv.c("kuro", 1))
    # Warm ceiling light inside vestibule
    cv.rect(38, 137, 57, 139, cv.c("cream", 5))
    cv.hline(42, 53, 138, cv.c("yellow", 5))
    # Left & right sliding glass leaves
    cv.draw_glass_pane(38, 140, 46, 154, "glass", 2, seed=11)
    cv.draw_glass_pane(49, 140, 57, 154, "glass", 2, seed=12)
    cv.rect(47, 140, 48, 154, cv.c("steel", 4))
    # Door handles + security keypad on left pillar
    cv.vline(45, 146, 149, cv.c("white", 6))
    cv.vline(50, 146, 149, cv.c("white", 6))
    cv.rect(35, 144, 36, 147, cv.c("steel", 5))
    cv.px(35, 145, cv.c("teal", 4))
    # Entrance steps (x=32..63, y=155..158)
    cv.rect(32, 155, 63, 158, cv.c("pavement", 4))
    cv.hline(32, 63, 155, cv.c("pavement", 6))
    cv.hline(32, 63, 157, cv.c("pavement", 2))

    # Left 1F: Wheelchair / stroller ramp sloping up from left (x=6..31) to entrance platform
    for rx in range(6, 32):
        slope_y = 156 - (rx - 6) // 4
        cv.vline(rx, slope_y, 158, cv.c("concrete", 4 if (rx % 5) else 3))
        cv.px(rx, slope_y, cv.c("white", 5))
        # Steel safety handrail 6px above ramp surface
        ry_rail = slope_y - 6
        cv.px(rx, ry_rail, cv.c("steel", 6))
        cv.px(rx, ry_rail + 1, cv.c("teal", 3))
        if (rx - 6) % 6 == 0:
            cv.vline(rx, ry_rail + 2, slope_y - 1, cv.c("steel", 4))
    # Basement / utility louver window above ramp
    cv.rect(10, 136, 25, 143, cv.c("steel", 1))
    cv.box_outline(10, 136, 25, 143, cv.c("white", 5), cv.c("stone", 1))
    for lx in range(12, 24, 3):
        cv.vline(lx, 137, 142, cv.c("glass", 3))

    # Right 1F: Apartment stainless mailbox bank (x=66..76) + shrub planter (x=78..91)
    cv.rect(66, 136, 76, 147, cv.c("steel", 5))
    cv.box_outline(66, 136, 76, 147, cv.c("white", 6), cv.c("steel", 1))
    for my in range(138, 147, 3):
        for mx in range(68, 76, 3):
            cv.rect(mx, my, mx + 1, my + 1, cv.c("steel", 2))
    cv.draw_shrub_planter(78, 144, 91, 158, box_ramp="stone", box_idx=4, seed=109)

    cv.draw_ground_shadow_and_walk(x0, x1, 159, 40)
    return cv


def build_corridor_b(ramps: dict[str, list[str]], allowed: set[tuple[int, int, int]]) -> Canvas:
    """102동: 96x160 Korean slab-type veranda apartment (warm cream & terracotta-brown trim)."""
    cv = Canvas(96, 160, ramps, allowed)
    x0, x1 = 2, 93

    # --- 3/4 Flat Roof with Elevator Room & Vents (y=1..41) ---
    cv.rect(x0, 7, x1, 41, cv.c("cream", 3))
    cv.box_outline(x0, 7, x1, 41, cv.c("cream", 6), cv.c("cha", 2), cv.c("cream", 5), cv.c("cha", 1))
    cv.rect(x0 + 3, 9, x1 - 3, 12, cv.c("brick", 3))
    cv.hline(x0 + 3, x1 - 3, 13, cv.c("pavement", 1))

    # Warm concrete roof deck (y=14..37)
    for y in range(14, 38):
        for x in range(x0 + 3, x1 - 2):
            if (x - x0) % 15 == 0 or (y - 14) % 8 == 0:
                col = cv.c("pavement", 2)
            else:
                d = 1 if _h2(x, y, 201) % 11 == 0 else (-1 if _h2(x, y, 202) % 15 == 0 else 0)
                col = cv.c("stone", 4 + d)
            cv.px(x, y, col)
    cv.hline(x0 + 3, x1 - 3, 37, cv.c("pavement", 1))

    # Terracotta-trimmed front roof cornice (y=38..42)
    cv.hline(x0 - 1, x1 + 1, 38, cv.c("cream", 6))
    cv.hline(x0 - 1, x1 + 1, 39, cv.c("brick", 4))
    cv.hline(x0 - 1, x1 + 1, 40, cv.c("brick", 2))
    cv.hline(x0, x1, 41, cv.c("cha", 1))
    cv.hline(x0, x1, 42, cv.c("cha", 0))

    # Elevator room + twin spinning/louver rooftop vents
    cv.draw_penthouse(33, 1, 61, 25, "cream", 4, "brick", 3, cv.c("pavement", 1))
    cv.draw_roof_vent(12, 16, 9, 9, cv.c("pavement", 1))
    cv.draw_roof_vent(70, 16, 9, 9, cv.c("pavement", 1))

    # --- Main Facade (y=43..129): 4 Stacked Enclosed Veranda Sash Floors ---
    cv.fill_plaster(x0, 43, x1, 129, "cream", 5, seed=203)
    cv.vline(x0, 43, 158, cv.c("cha", 2))
    cv.vline(x0 + 1, 43, 129, cv.c("cream", 6))
    cv.vline(x1, 43, 158, cv.c("cha", 1))

    # Right terracotta-brown & cream vertical accent strip (x=74..92) with crisp '102'
    cv.fill_brick(74, 43, 92, 129, ramp="brick", base_idx=3, seed=204)
    cv.vline(74, 43, 129, cv.c("cha", 1))
    cv.vline(75, 43, 129, cv.c("cream", 5))
    cv.vline(91, 43, 129, cv.c("cream", 4))
    cv.vline(92, 43, 129, cv.c("cha", 0))
    # Clean terracotta-framed cream plaque for '102'
    cv.rect(76, 48, 90, 63, cv.c("brick", 1))
    cv.box_outline(76, 48, 90, 63, cv.c("cream", 5), cv.c("cha", 0))
    cv.draw_digits("102", 76, 52, cv.c("cream", 6), shadow=cv.c("cha", 0))
    # Decorative cream horizontal relief bands down the terracotta shaft
    for by in (71, 88, 105, 122):
        cv.rect(77, by, 89, by + 2, cv.c("cream", 5))
        cv.hline(77, 89, by + 3, cv.c("brick", 1))

    # Central stairwell pilaster between the 2 household veranda bays (x=38..40)
    cv.fill_plaster(38, 43, 40, 129, "cream", 3, seed=205)
    cv.vline(38, 43, 129, cv.c("cream", 6))
    cv.vline(40, 43, 129, cv.c("cha", 2))

    # 4 Floors of Enclosed Glass Veranda Sash Windows + Plants + AC Grilles
    for fl in range(4):
        fy0 = 43 + fl * 22
        fy1 = fy0 + 21
        for bi, (bx0, bx1) in enumerate(((6, 36), (42, 72))):
            # White PVC double-tier veranda sash frame (dy=2..14)
            wy0, wy1 = fy0 + 2, fy0 + 14
            cv.rect(bx0, wy0, bx1, wy1, cv.c("white", 6))
            cv.box_outline(bx0, wy0, bx1, wy1, cv.c("cha", 2), cv.c("cha", 2))
            # 4 sliding window panes inside each veranda bay
            pw = (bx1 - bx0 - 5) // 4
            for pi in range(4):
                px0 = bx0 + 2 + pi * (pw + 1)
                px1 = px0 + pw - 1 if pi < 3 else bx1 - 2
                cv.draw_glass_pane(px0, wy0 + 2, px1, wy1 - 2, "glass", 2, seed=fl * 17 + bi * 5 + pi)
                # Warm curtain or sunlit room edge on outer panes
                if pi == 0:
                    cv.rect(px0, wy0 + 2, px0 + 1, wy1 - 2, cv.c("cream", 4))
                # Potted green veranda plants visible behind lower glass on inner panes
                if pi in (1, 2) and (fl + bi + pi) % 2 == 0:
                    cv.rect(px0 + 1, wy1 - 5, px1 - 1, wy1 - 3, cv.c("foliage", 4))
                    cv.px(px0 + 2, wy1 - 6, cv.c("foliage", 5))
                    cv.hline(px0 + 1, px1 - 1, wy1 - 2, cv.c("rooftile", 3))
            # Horizontal transom bar across lower third of veranda sash
            cv.hline(bx0 + 1, bx1 - 1, wy1 - 4, cv.c("white", 5))

            # Spandrel band below sash (dy=15..20) + terracotta trim + subtle AC louver grille
            sy0 = fy0 + 15
            cv.fill_plaster(bx0, sy0, bx1, fy1 - 1, "cream", 4, seed=210 + fl)
            cv.hline(bx0, bx1, sy0, cv.c("brick", 3))
            cv.hline(bx0, bx1, sy0 + 1, cv.c("brick", 4))
            # Subtle exterior AC louver grille tucked at outer corner of spandrel
            ax0 = bx0 + 1 if bi == 0 else bx1 - 8
            ax1 = ax0 + 7
            cv.rect(ax0, sy0 + 1, ax1, fy1 - 1, cv.c("steel", 4))
            cv.box_outline(ax0, sy0 + 1, ax1, fy1 - 1, cv.c("cha", 2), cv.c("cha", 1))
            for aly in range(sy0 + 2, fy1 - 1, 2):
                cv.hline(ax0 + 1, ax1 - 1, aly, cv.c("steel", 1))

        # Floor divider band
        cv.hline(x0 + 1, 73, fy1, cv.c("brick", 2))

    # --- 1F Ground Floor Base (y=131..159): Arched Stone Entrance (dx=2..3) & Planters ---
    cv.fill_ashlar_stone(x0, 131, x1, 158, "stone", 4, course_h=5, block_w=9, seed=220)
    cv.hline(x0, x1, 131, cv.c("brick", 4))
    cv.hline(x0, x1, 132, cv.c("cream", 6))

    # 1F Arched Stone Entrance at dx=2..3 (x=32..63)
    cx_mid = 47.5
    # Outer rusticated stone arch voussoirs (rx=15, ry=10 around y=141)
    for y in range(131, 156):
        for x in range(32, 64):
            dx = (x - cx_mid) / 15.0
            dy = (y - 142) / 10.5
            r2 = dx * dx + dy * dy
            if y <= 142:
                if 0.62 <= r2 <= 1.05:
                    # Arch stone ring
                    ang = int((dx + 1.0) * 6)
                    cv.px(x, y, cv.c("brick" if ang % 2 == 0 else "cream", 4 if y < 136 else 5))
                elif r2 < 0.62:
                    cv.px(x, y, cv.c("cha", 1))
            else:
                if 32 <= x <= 36 or 59 <= x <= 63:
                    cv.px(x, y, cv.c("brick" if (y // 3) % 2 == 0 else "stone", 4))
                else:
                    cv.px(x, y, cv.c("cha", 1))
    # Arch keystone at top center
    cv.rect(46, 131, 49, 135, cv.c("cream", 6))
    cv.box_outline(46, 131, 49, 135, cv.c("cream", 6), cv.c("cha", 2))

    # Warm arched fanlight + double lobby glass doors (x=38..57, y=137..154)
    cv.rect(41, 136, 54, 139, cv.c("yellow", 4))
    cv.hline(43, 52, 137, cv.c("yellow", 5))
    cv.rect(38, 140, 57, 154, cv.c("cedar", 2))
    cv.draw_glass_pane(39, 141, 46, 153, "glass", 2, seed=21)
    cv.draw_glass_pane(49, 141, 56, 153, "glass", 2, seed=22)
    cv.vline(46, 146, 149, cv.c("yellow", 4))
    cv.vline(49, 146, 149, cv.c("yellow", 4))
    # Warm wall sconces flanking arch
    for sx in (34, 61):
        cv.rect(sx, 140, sx + 1, 143, cv.c("yellow", 5))
        cv.px(sx, 139, cv.c("cha", 1))
    # Stone entrance steps
    cv.rect(33, 155, 62, 158, cv.c("cream", 4))
    cv.hline(33, 62, 155, cv.c("cream", 6))
    cv.hline(33, 62, 157, cv.c("stone", 2))

    # Flanking brick planters with flowering shrubs
    cv.draw_shrub_planter(6, 143, 29, 158, box_ramp="brick", box_idx=3, flower_ramp="orange", seed=231)
    cv.draw_shrub_planter(66, 143, 89, 158, box_ramp="brick", box_idx=3, flower_ramp="pink", seed=232)

    cv.draw_ground_shadow_and_walk(x0, x1, 159, 40)
    return cv


def build_corridor_c(ramps: dict[str, list[str]], allowed: set[tuple[int, int, int]]) -> Canvas:
    """103동: 96x160 Korean slab-type apartment (cool dove-grey & navy-slate vertical accent, solar roof)."""
    cv = Canvas(96, 160, ramps, allowed)
    x0, x1 = 2, 93

    # --- 3/4 Flat Roof with Solar Panels & Stair Hatch (y=2..41) ---
    cv.rect(x0, 7, x1, 41, cv.c("ibushi", 5))
    cv.box_outline(x0, 7, x1, 41, cv.c("coolwhite", 5), cv.c("kawara", 1), cv.c("coolwhite", 4), cv.c("kawara", 1))
    cv.rect(x0 + 3, 9, x1 - 3, 11, cv.c("kawara", 2))
    cv.hline(x0 + 3, x1 - 3, 12, cv.c("ibushi", 1))

    # Dove-grey waterproof roof deck (y=13..37)
    for y in range(13, 38):
        for x in range(x0 + 3, x1 - 2):
            if (x - x0) % 16 == 0 or (y - 13) % 8 == 0:
                col = cv.c("ibushi", 3)
            else:
                col = cv.c("ibushi", 4 + (1 if _h2(x, y, 301) % 9 == 0 else 0))
            cv.px(x, y, col)

    # Two rows of angled rooftop solar panels + compact stair bulkhead
    cv.draw_solar_rack(9, 13, 55, 22, cv.c("ibushi", 1))
    cv.draw_solar_rack(9, 26, 55, 35, cv.c("ibushi", 1))
    cv.draw_penthouse(62, 2, 85, 25, "coolwhite", 4, "navy", 2, cv.c("ibushi", 1))

    # Navy-slate & dove-grey front cornice (y=38..42)
    cv.hline(x0 - 1, x1 + 1, 38, cv.c("coolwhite", 5))
    cv.hline(x0 - 1, x1 + 1, 39, cv.c("navy", 3))
    cv.hline(x0 - 1, x1 + 1, 40, cv.c("navy", 1))
    cv.hline(x0, x1, 41, cv.c("kawara", 1))
    cv.hline(x0, x1, 42, cv.c("kuro", 0))

    # --- Main Facade (y=43..129): Cool Dove-Grey Rhythmic Veranda Bays + Navy-Slate Vertical Band ---
    cv.fill_plaster(x0, 43, x1, 129, "coolwhite", 4, seed=302)
    cv.vline(x0, 43, 158, cv.c("kawara", 1))
    cv.vline(x0 + 1, 43, 129, cv.c("coolwhite", 5))
    cv.vline(x1, 43, 158, cv.c("kuro", 0))

    # Right Navy-Slate Vertical Accent Band (x=74..92) with crisp '103'
    for y in range(43, 130):
        for x in range(74, 93):
            base = 2 if (y - 43) % 11 != 0 else 1
            if x in (74, 92):
                col = cv.c("navy", 0)
            elif x == 75:
                col = cv.c("navy", 4)
            else:
                col = cv.c("navy", base + (1 if _h2(x, y, 303) % 15 == 0 else 0))
            cv.px(x, y, col)
    # Crisp architectural accent bars + '103' number
    cv.hline(76, 90, 48, cv.c("blue", 4))
    cv.draw_digits("103", 76, 52, cv.c("white", 6), shadow=cv.c("navy", 0))
    cv.hline(76, 90, 62, cv.c("blue", 4))
    # Frosted vertical stairwell slot windows down the navy-slate band
    for sy in (69, 89, 109):
        cv.rect(81, sy, 85, sy + 13, cv.c("navy", 0))
        cv.draw_glass_pane(82, sy + 1, 84, sy + 12, "glass", 3, seed=sy)

    # Rhythmic 3-bay veranda composition per floor: wide living (6..29), center room (32..48), right veranda (51..71)
    for fl in range(4):
        fy0 = 43 + fl * 22
        fy1 = fy0 + 21
        bays = ((6, 29, 3), (32, 48, 2), (51, 71, 3))
        for bx0, bx1, panes in bays:
            wy0, wy1 = fy0 + 2, fy0 + 14
            cv.rect(bx0, wy0, bx1, wy1, cv.c("kawara", 1))
            pw = (bx1 - bx0 - (panes + 1)) // panes
            for pi in range(panes):
                px0 = bx0 + 1 + pi * (pw + 1)
                px1 = px0 + pw - 1 if pi < panes - 1 else bx1 - 1
                cv.draw_glass_pane(px0, wy0 + 1, px1, wy1 - 1, "glass", 2, seed=310 + fl * 9 + bx0 + pi)
                if (fl + pi + bx0) % 4 == 0:
                    cv.rect(px0 + 1, wy0 + 2, min(px1 - 1, px0 + 3), wy1 - 2, cv.c("coolwhite", 4))
            # Sleek metal safety bar across lower sash
            cv.hline(bx0 + 1, bx1 - 1, wy1 - 3, cv.c("steel", 5))
            cv.hline(bx0 + 1, bx1 - 1, wy1 - 2, cv.c("kawara", 0))
            # Dove-grey recessed spandrel panel below window
            cv.rect(bx0, fy0 + 15, bx1, fy1 - 1, cv.c("coolwhite", 2))
            cv.hline(bx0, bx1, fy0 + 15, cv.c("coolwhite", 5))
            cv.hline(bx0, bx1, fy1 - 1, cv.c("coolwhite", 1))
        cv.hline(x0 + 1, 73, fy1, cv.c("kawara", 2))

    # --- 1F Ground Floor Base (y=131..159): Security Lobby Glass Entrance (dx=2..3) & Shrub Planters ---
    cv.fill_ashlar_stone(x0, 131, x1, 158, "kawara", 2, course_h=5, block_w=9, seed=320)
    cv.hline(x0, x1, 131, cv.c("coolwhite", 5))

    # Sleek cantilevered security lobby canopy (x=29..66, y=129..134)
    cv.rect(29, 129, 66, 133, cv.c("navy", 1))
    cv.hline(29, 66, 129, cv.c("steel", 5))
    cv.hline(32, 63, 133, cv.c("coolwhite", 5))  # linear LED soffit light
    cv.hline(30, 65, 134, cv.c("kuro", 0))

    # Wide security glass lobby at dx=2..3 (x=32..63, y=135..155)
    cv.rect(32, 135, 63, 155, cv.c("kuro", 1))
    cv.box_outline(32, 135, 63, 155, cv.c("steel", 4), cv.c("kuro", 0))
    # Side glass sidelights + central automatic double doors
    cv.draw_glass_pane(34, 137, 38, 153, "glass", 3, seed=31)
    cv.draw_glass_pane(40, 139, 47, 154, "glass", 2, seed=32)
    cv.draw_glass_pane(49, 139, 56, 154, "glass", 2, seed=33)
    cv.draw_glass_pane(58, 137, 61, 153, "glass", 3, seed=34)
    cv.rect(40, 136, 56, 138, cv.c("cream", 5))  # bright security lobby interior ceiling
    cv.vline(46, 145, 149, cv.c("white", 6))
    cv.vline(50, 145, 149, cv.c("white", 6))
    # Security card-reader bollard at left of doors
    cv.rect(30, 147, 31, 155, cv.c("steel", 4))
    cv.px(30, 148, cv.c("blue", 5))
    # Paved granite entry steps
    cv.rect(31, 155, 64, 158, cv.c("ibushi", 5))
    cv.hline(31, 64, 155, cv.c("coolwhite", 5))
    cv.hline(31, 64, 157, cv.c("kawara", 2))

    # Flanking structured granite shrub planters
    cv.draw_shrub_planter(5, 143, 28, 158, box_ramp="ibushi", box_idx=4, seed=331)
    cv.draw_shrub_planter(67, 143, 90, 158, box_ramp="ibushi", box_idx=4, seed=332)

    cv.draw_ground_shadow_and_walk(x0, x1, 159, 40)
    return cv


def build_tower_a(ramps: dict[str, list[str]], allowed: set[tuple[int, int, int]]) -> Canvas:
    """201동: 96x192 Modern Korean brand-style high-rise tower (crown frame, charcoal/silver-blue glass, granite podium)."""
    cv = Canvas(96, 192, ramps, allowed)

    # Articulated tower massing: side wings x=4..17 & x=78..91, proud central core x=18..77
    # --- 3/4 Roof + Architectural Crown Frame (y=1..47) ---
    # Side wing roofs (y=9..45)
    for wx0, wx1 in ((4, 17), (78, 91)):
        cv.rect(wx0, 9, wx1, 45, cv.c("kuro", 3))
        cv.box_outline(wx0, 9, wx1, 45, cv.c("steel", 5), cv.c("kuro", 0))
        cv.rect(wx0 + 2, 12, wx1 - 2, 42, cv.c("ibushi", 2))
        cv.hline(wx0, wx1, 44, cv.c("steel", 4))

    # Central 3/4 roof deck (x=17..78, y=6..45)
    cv.rect(17, 6, 78, 45, cv.c("ibushi", 2))
    for y in range(10, 42):
        for x in range(20, 76):
            if (x - 20) % 12 == 0 or (y - 10) % 8 == 0:
                cv.px(x, y, cv.c("kuro", 2))
            elif _h2(x, y, 401) % 11 == 0:
                cv.px(x, y, cv.c("ibushi", 3))

    # Elevator core penthouse + 2 silver HVAC vents inside crown
    cv.draw_penthouse(35, 9, 60, 31, "steel", 3, "kuro", 2, cv.c("kuro", 0))
    cv.draw_roof_vent(22, 20, 9, 10, cv.c("kuro", 0))
    cv.draw_roof_vent(64, 20, 9, 10, cv.c("kuro", 0))

    # Open Architectural Crown Portal Frame (x=16..79, y=1..47)
    # North portal beam (y=1..5) + side crown fins + front floating portal beam (y=36..47)
    cv.rect(16, 1, 79, 5, cv.c("steel", 4))
    cv.hline(16, 79, 1, cv.c("white", 6))
    cv.hline(16, 79, 5, cv.c("kuro", 1))
    # Side crown walls (3/4 perspective beams connecting north & south crown)
    cv.rect(16, 1, 20, 47, cv.c("steel", 4))
    cv.vline(16, 1, 47, cv.c("white", 6))
    cv.vline(20, 6, 42, cv.c("kuro", 1))
    cv.rect(75, 1, 79, 47, cv.c("steel", 3))
    cv.vline(75, 6, 42, cv.c("steel", 5))
    cv.vline(79, 1, 47, cv.c("kuro", 0))
    # Front architectural crown beam with open sky/deck slots + warm prestige LED line
    cv.rect(16, 38, 79, 46, cv.c("kuro", 2))
    cv.hline(16, 79, 38, cv.c("white", 6))
    cv.hline(16, 79, 39, cv.c("steel", 5))
    cv.hline(20, 75, 42, cv.c("yellow", 4))  # prestige warm crown light bar
    cv.hline(20, 75, 43, cv.c("cream", 5))
    for sx in (24, 38, 52, 66):
        cv.rect(sx, 40, sx + 6, 41, cv.c("kuro", 0))
    cv.hline(4, 91, 46, cv.c("steel", 4))
    cv.hline(4, 91, 47, cv.c("kuro", 0))

    # --- Sleek Charcoal & Silver-Blue Glass Curtain-Wall Upper Floors (y=48..151, 5 stories x 21px) ---
    cv.rect(4, 48, 91, 151, cv.c("kuro", 2))

    # Left recessed curtain-wall wing (x=4..16)
    for fl in range(5):
        fy0 = 48 + fl * 21
        fy1 = min(151, fy0 + 20)
        cv.draw_glass_pane(6, fy0 + 2, 15, fy1 - 4, "glass", 1, seed=410 + fl)
        cv.vline(10, fy0 + 2, fy1 - 4, cv.c("steel", 4))
        cv.rect(5, fy1 - 3, 16, fy1 - 1, cv.c("kuro", 3))
        cv.hline(5, 16, fy1, cv.c("kuro", 0))
    cv.vline(4, 48, 151, cv.c("kuro", 0))
    cv.vline(5, 48, 151, cv.c("steel", 4))

    # Right wing (x=77..91): Prestige '201' emblem at top + curtain-wall bays below
    cv.vline(77, 48, 151, cv.c("kuro", 0))  # cast step shadow from proud central core
    cv.fill_plaster(78, 48, 91, 74, "kuro", 2, seed=415)
    cv.vline(91, 48, 151, cv.c("kuro", 0))
    # Gold-trimmed prestige '201' emblem (x=76..90, y=52..68)
    cv.rect(75, 52, 90, 67, cv.c("kuro", 1))
    cv.hline(75, 90, 52, cv.c("yellow", 4))
    cv.hline(75, 90, 53, cv.c("kuro", 0))
    cv.draw_digits("201", 76, 56, cv.c("white", 6), shadow=cv.c("kuro", 0))
    cv.hline(75, 90, 66, cv.c("yellow", 4))
    for fl in range(1, 5):
        fy0 = 48 + fl * 21 + (4 if fl == 1 else 0)
        fy1 = min(151, 48 + (fl + 1) * 21 - 1)
        cv.draw_glass_pane(79, fy0 + 2, 89, fy1 - 4, "glass", 1, seed=420 + fl)
        cv.vline(84, fy0 + 2, fy1 - 4, cv.c("steel", 3))
        cv.rect(78, fy1 - 3, 90, fy1 - 1, cv.c("kuro", 3))
        cv.hline(78, 90, fy1, cv.c("kuro", 0))

    # Central proud silver-blue curtain-wall core (x=17..76)
    cv.vline(17, 48, 151, cv.c("white", 5))
    cv.vline(76, 48, 151, cv.c("steel", 2))
    for fl in range(5):
        fy0 = 48 + fl * 21
        fy1 = min(151, fy0 + 20)
        gy0, gy1 = fy0 + 1, fy1 - 4
        # 4 sleek curtain-wall glass bays across x=19..74
        for bi, (bx0, bx1) in enumerate(((19, 31), (33, 45), (48, 60), (62, 74))):
            for y in range(gy0, gy1 + 1):
                for x in range(bx0, bx1 + 1):
                    diag = (x + y - 55) % 19
                    if diag in (0, 1):
                        col = cv.c("glass", 5)
                    elif diag in (2, 3):
                        col = cv.c("blue", 4)
                    elif y < gy0 + 3:
                        col = cv.c("glass", 1)
                    else:
                        col = cv.c("blue" if (x + bi) % 3 == 0 else "glass", 2)
                    cv.px(x, y, col)
            # Subtle warm evening glow in select luxury suites
            if (fl + bi) % 4 == 1:
                cv.rect(bx0 + 2, gy1 - 4, bx1 - 2, gy1 - 1, cv.c("cream", 4))
            # Transom glass bar
            cv.hline(bx0, bx1, gy1 - 3, cv.c("steel", 4))
        # Vertical silver aluminum mullions between bays
        for mx in (18, 32, 46, 47, 61, 75):
            cv.vline(mx, fy0, fy1, cv.c("steel", 5 if mx in (18, 46) else 3))
        # Metallic charcoal-silver spandrel band
        cv.rect(18, gy1 + 1, 75, fy1 - 1, cv.c("steel", 2))
        cv.hline(18, 75, gy1 + 1, cv.c("steel", 5))
        cv.hline(18, 75, fy1, cv.c("kuro", 0))

    # --- Warm Granite Stone Podium Base (y=152..191) + 1F Hotel-Style Piloti Porch (dx=2..3) ---
    # Projecting granite podium cornice (y=151..155)
    cv.rect(3, 151, 92, 154, cv.c("stone", 5))
    cv.hline(3, 92, 151, cv.c("cream", 6))
    cv.hline(3, 92, 154, cv.c("stone", 2))
    cv.hline(3, 92, 155, cv.c("stone", 0))
    cv.fill_ashlar_stone(3, 156, 92, 190, "stone", 4, course_h=5, block_w=9, seed=430)
    cv.vline(3, 151, 190, cv.c("stone", 1))
    cv.vline(92, 151, 190, cv.c("stone", 0))

    # Hotel-style piloti drop-off porch canopy & columns at dx=2..3 (x=27..68, y=155..190)
    # Projecting granite + bronze canopy (y=155..161)
    cv.rect(26, 155, 69, 160, cv.c("cream", 4))
    cv.hline(26, 69, 155, cv.c("cream", 6))
    cv.rect(26, 158, 69, 159, cv.c("cha", 3))
    # Warm cedar/bronze soffit ceiling with recessed hotel downlights (y=161..164)
    cv.rect(28, 161, 67, 164, cv.c("cedar", 4))
    for lx in (36, 44, 51, 59):
        cv.rect(lx, 162, lx + 1, 163, cv.c("yellow", 5))
    # Thick granite piloti porch columns (x=28..32 and x=63..67)
    for cx0, cx1 in ((28, 32), (63, 67)):
        cv.fill_ashlar_stone(cx0, 161, cx1, 186, "cream", 4, course_h=5, block_w=6, seed=cx0)
        cv.vline(cx0, 161, 186, cv.c("cream", 6))
        cv.vline(cx1, 161, 186, cv.c("stone", 1))
        cv.rect(cx0 - 1, 184, cx1 + 1, 186, cv.c("stone", 3))

    # Grand recessed hotel-style glass lobby (x=33..62, y=165..186)
    cv.rect(33, 165, 62, 186, cv.c("kuro", 1))
    # Warm lobby chandelier glow at top of glass
    cv.rect(36, 166, 59, 170, cv.c("cream", 5))
    cv.rect(44, 167, 51, 169, cv.c("yellow", 5))
    # Flanking glass panels + central bronze-framed double doors
    cv.draw_glass_pane(35, 171, 40, 185, "glass", 3, seed=41)
    cv.draw_glass_pane(42, 171, 47, 185, "glass", 2, seed=42)
    cv.draw_glass_pane(49, 171, 54, 185, "glass", 2, seed=43)
    cv.draw_glass_pane(56, 171, 60, 185, "glass", 3, seed=44)
    cv.rect(41, 170, 55, 171, cv.c("yellow", 3))
    cv.vline(41, 170, 185, cv.c("cha", 4))
    cv.vline(48, 170, 185, cv.c("cha", 4))
    cv.vline(55, 170, 185, cv.c("cha", 4))
    cv.vline(46, 177, 180, cv.c("yellow", 5))
    cv.vline(50, 177, 180, cv.c("yellow", 5))

    # Wide granite porch steps (x=27..68, y=186..190)
    cv.rect(27, 186, 68, 190, cv.c("stone", 5))
    cv.hline(27, 68, 186, cv.c("cream", 6))
    cv.hline(27, 68, 188, cv.c("stone", 3))
    cv.hline(27, 68, 190, cv.c("stone", 1))

    # Podium windows + ornamental shrub beds on left & right
    for px0, px1 in ((8, 22), (73, 87)):
        cv.rect(px0, 160, px1, 172, cv.c("kuro", 1))
        cv.box_outline(px0, 160, px1, 172, cv.c("cream", 5), cv.c("stone", 1))
        cv.draw_glass_pane(px0 + 1, 161, px1 - 1, 171, "glass", 2, seed=px0)
        cv.vline((px0 + px1) // 2, 161, 171, cv.c("cha", 3))
    cv.draw_shrub_planter(5, 176, 25, 190, box_ramp="stone", box_idx=3, seed=441)
    cv.draw_shrub_planter(70, 176, 90, 190, box_ramp="stone", box_idx=3, seed=442)

    cv.draw_ground_shadow_and_walk(3, 92, 191, 44)
    return cv


def build_tower_b(ramps: dict[str, list[str]], allowed: set[tuple[int, int, int]]) -> Canvas:
    """202동: 96x192 Modern Korean tower (3/4 roof garden pergola & gravel deck, warm stone & teal glass fins, marble lobby)."""
    cv = Canvas(96, 192, ramps, allowed)
    x0, x1 = 3, 92

    # --- 3/4 Roof Garden Pergola & Gravel Deck (y=2..48) ---
    cv.rect(x0, 7, x1, 47, cv.c("cream", 4))
    cv.box_outline(x0, 7, x1, 47, cv.c("cream", 6), cv.c("stone", 1), cv.c("cream", 5), cv.c("stone", 1))
    cv.rect(x0 + 3, 9, x1 - 3, 11, cv.c("stone", 3))

    # Light pebble gravel deck (y=12..43) + stepping flagstones
    for y in range(12, 44):
        for x in range(x0 + 3, x1 - 2):
            h = _h2(x, y, 501)
            col = cv.c("concrete", 5 if h % 3 == 0 else (6 if h % 5 == 0 else 4))
            cv.px(x, y, col)
    # Stepping stones path across gravel deck
    for sx in range(14, 78, 8):
        cv.rect(sx, 36, sx + 4, 39, cv.c("stone", 3))
        cv.hline(sx, sx + 4, 36, cv.c("white", 6))

    # Rooftop greenery beds along north & left/front edges
    for y in range(12, 20):
        for x in range(7, 56):
            h = _h2(x, y, 502)
            cv.px(x, y, cv.c("foliage", 4 if y < 15 else (3 if h % 3 else 5)))
    for y in range(34, 43):
        for x in range(62, 87):
            h = _h2(x, y, 503)
            cv.px(x, y, cv.c("foliage", 5 if y < 38 else (3 if h % 2 else 2)))

    # Warm cedar-wood roof garden pergola (x=11..52, y=14..35)
    # Pergola slat shadow on gravel deck
    for sx in range(13, 53, 4):
        cv.vline(sx + 1, 20, 36, cv.c("stone", 2))
    # Overhead pergola beams & rafters
    for rx in range(12, 52, 4):
        cv.vline(rx, 14, 29, cv.c("cedar", 4))
        cv.px(rx, 14, cv.c("cedar", 6))
    cv.hline(10, 53, 16, cv.c("cedar", 5))
    cv.hline(10, 53, 17, cv.c("cedar", 2))
    cv.hline(10, 53, 28, cv.c("cedar", 5))
    cv.hline(10, 53, 29, cv.c("cedar", 2))
    # Front & back pergola posts
    for px in (12, 31, 50):
        cv.rect(px, 29, px + 1, 36, cv.c("cedar", 3))
        cv.vline(px, 29, 36, cv.c("cedar", 5))

    # Stone-clad rooftop stair pavilion (x=59..86, y=2..27)
    cv.draw_penthouse(59, 2, 86, 27, "cream", 4, "teal", 2, cv.c("stone", 2))

    # Front roof cornice (y=44..48)
    cv.hline(x0 - 1, x1 + 1, 44, cv.c("white", 6))
    cv.hline(x0 - 1, x1 + 1, 45, cv.c("cream", 5))
    cv.hline(x0 - 1, x1 + 1, 46, cv.c("teal", 2))
    cv.hline(x0, x1, 47, cv.c("stone", 1))
    cv.hline(x0, x1, 48, cv.c("kuro", 1))

    # --- Upper Floors (y=49..153, 5 stories x 21px): Warm Stone & Teal-Tinted Glass + Vertical Fin Mullions ---
    cv.fill_plaster(x0, 49, x1, 153, "cream", 4, seed=505)
    cv.vline(x0, 49, 153, cv.c("stone", 1))
    cv.vline(x0 + 1, 49, 153, cv.c("cream", 6))
    cv.vline(x1, 49, 153, cv.c("stone", 0))

    # Right warm-stone vertical accent pier (x=74..91) with crisp '202' wall number
    cv.fill_ashlar_stone(74, 49, 91, 153, "cream", 4, course_h=6, block_w=9, seed=506)
    cv.vline(74, 49, 153, cv.c("stone", 2))
    # Dark-teal architectural plaque for '202'
    cv.rect(75, 54, 90, 69, cv.c("teal", 0))
    cv.box_outline(75, 54, 90, 69, cv.c("teal", 4), cv.c("teal", 1))
    cv.draw_digits("202", 76, 58, cv.c("cream", 6), shadow=cv.c("kuro", 0))
    # Teal-tinted vertical stairwell windows below '202'
    for sy in (77, 102, 127):
        cv.rect(80, sy, 85, sy + 16, cv.c("teal", 0))
        cv.draw_glass_pane(81, sy + 1, 84, sy + 15, "teal", 2, seed=sy)
        cv.hline(79, 86, sy + 17, cv.c("cream", 6))

    # Teal-tinted glass bays across x=6..72 + continuous projecting vertical fin mullions!
    fin_xs = (6, 19, 32, 45, 58, 71)
    for fl in range(5):
        fy0 = 49 + fl * 21
        fy1 = min(153, fy0 + 20)
        wy0, wy1 = fy0 + 2, fy1 - 5
        for bi in range(5):
            bx0 = fin_xs[bi] + 3
            bx1 = fin_xs[bi + 1] - 1
            # Teal-tinted glass with bright sky diagonal sheen
            for y in range(wy0, wy1 + 1):
                for x in range(bx0, bx1 + 1):
                    d = (x + y - 40) % 15
                    if d in (0, 1):
                        col = cv.c("teal", 5)
                    elif d in (2, 3):
                        col = cv.c("glass", 4)
                    elif y == wy0:
                        col = cv.c("teal", 0)
                    else:
                        col = cv.c("teal", 2 if (x + y) % 5 else 3)
                    cv.px(x, y, col)
            # Horizontal mullion + interior warm glow in select rooms
            if (fl + bi) % 4 == 2:
                cv.rect(bx0 + 1, wy1 - 3, bx1 - 1, wy1 - 1, cv.c("cream", 5))
            cv.hline(bx0, bx1, wy1 - 4, cv.c("teal", 4))
            # Warm stone spandrel below each bay
            cv.fill_ashlar_stone(bx0, wy1 + 1, bx1, fy1 - 1, "cream", 4, course_h=4, block_w=7, seed=510 + fl + bi)
            cv.hline(bx0, bx1, wy1 + 1, cv.c("cream", 6))
        cv.hline(x0 + 2, 73, fy1, cv.c("stone", 2))

    # Continuous vertical fin mullions (2px warm stone fin + 1px dark cast shadow on right!)
    for fx in fin_xs:
        cv.vline(fx, 49, 153, cv.c("cream", 6))
        cv.vline(fx + 1, 49, 153, cv.c("cream", 4))
        cv.vline(fx + 2, 49, 153, cv.c("teal", 0))

    # --- 1F Marble Lobby Canopy Entrance (y=154..191, dx=2..3) ---
    # Polished light marble podium
    cv.fill_ashlar_stone(x0, 154, x1, 190, "white", 5, course_h=6, block_w=10, seed=520)
    cv.hline(x0, x1, 154, cv.c("white", 6))
    cv.hline(x0, x1, 155, cv.c("cream", 4))
    cv.vline(x0, 154, 190, cv.c("white", 2))
    cv.vline(x1, 154, 190, cv.c("white", 1))
    # Subtle marble veining accents
    for vy in (162, 174, 184):
        for vx in (10, 21, 72, 83):
            cv.hline(vx, vx + 3, vy, cv.c("white", 3))

    # Cantilevered white-marble & bronze canopy at dx=2..3 (x=28..67, y=153..160)
    cv.rect(28, 153, 67, 158, cv.c("white", 6))
    cv.hline(28, 67, 153, cv.c("white", 6))
    cv.rect(28, 156, 67, 157, cv.c("cha", 4))
    cv.hline(28, 67, 158, cv.c("cha", 2))
    cv.rect(30, 159, 65, 160, cv.c("cream", 5))  # bright illuminated canopy underside

    # Marble lobby portal + teal-glass automatic doors (x=31..64, y=161..186)
    cv.rect(31, 161, 64, 186, cv.c("teal", 0))
    cv.box_outline(31, 161, 64, 186, cv.c("cha", 4), cv.c("stone", 1))
    # Warm marble lobby interior ceiling & feature wall glow
    cv.rect(34, 162, 61, 166, cv.c("cream", 6))
    cv.hline(38, 57, 164, cv.c("yellow", 5))
    cv.draw_glass_pane(34, 167, 39, 185, "teal", 2, seed=51)
    cv.draw_glass_pane(41, 167, 47, 185, "teal", 3, seed=52)
    cv.draw_glass_pane(49, 167, 55, 185, "teal", 3, seed=53)
    cv.draw_glass_pane(57, 167, 61, 185, "teal", 2, seed=54)
    cv.vline(40, 167, 185, cv.c("cha", 5))
    cv.vline(48, 167, 185, cv.c("cha", 5))
    cv.vline(56, 167, 185, cv.c("cha", 5))
    cv.vline(46, 175, 179, cv.c("white", 6))
    cv.vline(50, 175, 179, cv.c("white", 6))

    # Polished marble steps (x=30..65, y=186..190)
    cv.rect(30, 186, 65, 190, cv.c("white", 5))
    cv.hline(30, 65, 186, cv.c("white", 6))
    cv.hline(30, 65, 188, cv.c("white", 3))
    cv.hline(30, 65, 190, cv.c("white", 1))

    # Flanking marble shrub planters
    cv.draw_shrub_planter(6, 174, 27, 190, box_ramp="white", box_idx=4, flower_ramp="yellow", seed=531)
    cv.draw_shrub_planter(68, 174, 89, 190, box_ramp="white", box_idx=4, flower_ramp="yellow", seed=532)

    cv.draw_ground_shadow_and_walk(x0, x1, 191, 44)
    return cv


def build_tower_c(ramps: dict[str, list[str]], allowed: set[tuple[int, int, int]]) -> Canvas:
    """203동: 96x192 Modern Korean high-rise (sculpted crown, rooftop solar, ivory & brick-red, glass railings, stone piloti)."""
    cv = Canvas(96, 192, ramps, allowed)
    x0, x1 = 3, 92

    # --- Sculpted Parapet Crown & Rooftop Solar Array (y=1..48) ---
    # Stepped north crown profile (x=3..92, stepped higher at x=22..73)
    cv.rect(x0, 7, x1, 47, cv.c("cream", 5))
    cv.rect(22, 2, 73, 8, cv.c("brick", 3))
    cv.hline(22, 73, 2, cv.c("cream", 6))
    cv.hline(22, 73, 3, cv.c("cream", 5))
    cv.box_outline(x0, 7, x1, 47, cv.c("cream", 6), cv.c("brick", 1), cv.c("cream", 5), cv.c("brick", 0))
    cv.rect(x0 + 3, 9, x1 - 3, 11, cv.c("brick", 2))

    # 3/4 Roof deck (y=12..41)
    for y in range(12, 42):
        for x in range(x0 + 3, x1 - 2):
            if (x - x0) % 15 == 0 or (y - 12) % 8 == 0:
                cv.px(x, y, cv.c("pavement", 2))
            else:
                cv.px(x, y, cv.c("pavement", 3 + (1 if _h2(x, y, 601) % 10 == 0 else 0)))

    # Rooftop solar array (2 wide racks) + ivory-and-brick elevator penthouse
    cv.draw_solar_rack(9, 13, 55, 23, cv.c("pavement", 1))
    cv.draw_solar_rack(9, 27, 55, 37, cv.c("pavement", 1))
    cv.draw_penthouse(60, 4, 85, 28, "cream", 5, "brick", 3, cv.c("pavement", 1))

    # Sculpted stepped front parapet crown (y=40..48)
    cv.rect(24, 39, 71, 43, cv.c("cream", 5))
    cv.hline(24, 71, 39, cv.c("cream", 6))
    cv.hline(26, 69, 41, cv.c("brick", 4))
    cv.hline(x0 - 1, x1 + 1, 43, cv.c("cream", 6))
    cv.rect(x0 - 1, 44, x1 + 1, 45, cv.c("brick", 3))
    cv.hline(x0, x1, 46, cv.c("cream", 5))
    cv.hline(x0, x1, 47, cv.c("brick", 1))
    cv.hline(x0, x1, 48, cv.c("kuro", 0))

    # --- Upper Floors (y=49..153, 5 stories x 21px): Ivory & Brick-Red Vertical Accent + Glass Balcony Railings ---
    cv.fill_plaster(x0, 49, x1, 153, "cream", 5, seed=605)
    cv.vline(x0, 49, 153, cv.c("brick", 1))
    cv.vline(x1, 49, 153, cv.c("brick", 0))

    # Brick-red vertical accent bands: left pier (4..12), center spine (41..47), right tower shaft (74..91)
    cv.fill_brick(4, 49, 12, 153, ramp="brick", base_idx=3, seed=606)
    cv.vline(4, 49, 153, cv.c("brick", 4))
    cv.vline(12, 49, 153, cv.c("brick", 1))

    cv.fill_brick(41, 49, 47, 153, ramp="brick", base_idx=3, seed=607)
    cv.vline(41, 49, 153, cv.c("cream", 6))
    cv.vline(47, 49, 153, cv.c("brick", 1))

    cv.fill_brick(74, 49, 91, 153, ramp="brick", base_idx=3, seed=608)
    cv.vline(74, 49, 153, cv.c("cream", 6))
    cv.vline(91, 49, 153, cv.c("brick", 0))

    # Crisp '203' wall number on right brick-red vertical accent band (inset ivory-bordered brick plaque)
    cv.rect(75, 53, 90, 68, cv.c("brick", 1))
    cv.box_outline(75, 53, 90, 68, cv.c("cream", 6), cv.c("brick", 0))
    cv.draw_digits("203", 76, 57, cv.c("cream", 6), shadow=cv.c("brick", 0))
    # Architectural vertical recessed brick channels + ivory tie stones down x=77..88
    for by in (75, 96, 117, 138):
        cv.hline(76, 89, by, cv.c("cream", 5))
        cv.rect(80, by + 3, 85, by + 13, cv.c("brick", 1))
        cv.draw_glass_pane(81, by + 4, 84, by + 12, "glass", 2, seed=by)

    # Ivory side pilasters framing the 2 wide balcony bays (x=13..40 and x=48..73)
    for ix in (13, 14, 39, 40, 48, 49, 72, 73):
        cv.vline(ix, 49, 153, cv.c("cream", 6 if ix in (13, 48) else 4))

    for fl in range(5):
        fy0 = 49 + fl * 21
        fy1 = min(153, fy0 + 20)
        for bi, (bx0, bx1) in enumerate(((15, 38), (50, 71))):
            # Recessed balcony ceiling + dark-framed sliding windows (dy=1..14)
            cv.rect(bx0, fy0 + 1, bx1, fy0 + 14, cv.c("kuro", 1))
            mid = (bx0 + bx1) // 2
            cv.draw_glass_pane(bx0 + 1, fy0 + 2, mid - 1, fy0 + 13, "glass", 1, seed=620 + fl * 5 + bi)
            cv.draw_glass_pane(mid + 1, fy0 + 2, bx1 - 1, fy0 + 13, "glass", 2, seed=621 + fl * 5 + bi)
            cv.vline(mid, fy0 + 2, fy0 + 13, cv.c("steel", 3))
            if (fl + bi) % 3 == 1:
                cv.rect(bx0 + 2, fy0 + 5, bx0 + 5, fy0 + 11, cv.c("cream", 5))

            # Translucent Glass Balcony Railing (dy=11..17) in front of lower window!
            ry0, ry1 = fy0 + 11, fy0 + 17
            cv.hline(bx0, bx1, ry0, cv.c("white", 6))  # sleek chrome/ivory handrail
            for y in range(ry0 + 1, ry1 + 1):
                for x in range(bx0, bx1 + 1):
                    if (x - bx0) in (0, (bx1 - bx0) // 2, bx1 - bx0):
                        col = cv.c("steel", 5)  # glass railing stanchion
                    elif (x + y) % 9 == 0:
                        col = cv.c("white", 6)
                    else:
                        col = cv.c("glass", 5 if y < ry0 + 3 else 4)
                    cv.px(x, y, col)
            # Ivory floor slab nose below glass balcony
            cv.rect(bx0 - 1, fy0 + 18, bx1 + 1, fy1 - 1, cv.c("cream", 5))
            cv.hline(bx0 - 1, bx1 + 1, fy0 + 18, cv.c("cream", 6))
            cv.hline(bx0 - 1, bx1 + 1, fy1, cv.c("brick", 2))

    # --- 1F Stone Piloti Central Entrance Base (y=154..191, dx=2..3) ---
    # Heavy stone piloti cornice & rusticated stone piers
    cv.rect(x0, 154, x1, 158, cv.c("stone", 5))
    cv.hline(x0, x1, 154, cv.c("cream", 6))
    cv.hline(x0, x1, 157, cv.c("brick", 3))
    cv.hline(x0, x1, 158, cv.c("stone", 1))
    cv.fill_ashlar_stone(x0, 159, x1, 190, "flagstone", 4, course_h=5, block_w=9, seed=630)
    cv.vline(x0, 154, 190, cv.c("flagstone", 1))
    cv.vline(x1, 154, 190, cv.c("flagstone", 0))

    # Open piloti colonnade bays on left (x=9..26) and right (x=69..86)
    for px0, px1 in ((9, 26), (69, 86)):
        # Deep shadowed piloti void
        cv.rect(px0, 160, px1, 186, cv.c("kuro", 1))
        cv.rect(px0, 160, px1, 163, cv.c("kuro", 0))  # piloti ceiling soffit shadow
        cv.px((px0 + px1) // 2, 162, cv.c("yellow", 4))  # piloti ceiling downlight
        # Rear courtyard wall & distant shrub glimpse through piloti
        cv.rect(px0 + 2, 165, px1 - 2, 178, cv.c("pavement", 2))
        cv.rect(px0 + 3, 173, px1 - 3, 179, cv.c("foliage", 2))
        cv.hline(px0 + 4, px1 - 4, 173, cv.c("foliage", 4))
        # Piloti paved floor + steel bollards / bike rack hint
        cv.rect(px0, 180, px1, 186, cv.c("pavement", 3))
        for bx in range(px0 + 3, px1 - 2, 5):
            cv.vline(bx, 178, 182, cv.c("steel", 4))
        # Carved stone lintel & column inner shadows
        cv.hline(px0, px1, 159, cv.c("flagstone", 2))
        cv.vline(px0, 160, 186, cv.c("flagstone", 1))
        cv.vline(px1, 160, 186, cv.c("flagstone", 5))
        # Low curb & tidy boxwood hedge at front of piloti bay
        cv.draw_shrub_planter(px0, 183, px1, 190, box_ramp="flagstone", box_idx=3, seed=640 + px0)

    # Monumental 1F Stone Piloti Central Entrance at dx=2..3 (x=30..65, y=158..190)
    cv.fill_ashlar_stone(29, 158, 66, 187, "stone", 5, course_h=5, block_w=8, seed=635)
    cv.box_outline(29, 158, 66, 187, cv.c("cream", 6), cv.c("stone", 1))
    cv.rect(31, 159, 64, 161, cv.c("brick", 3))  # brick-red portal accent lintel
    # Recessed glass vestibule (x=34..61, y=163..186)
    cv.rect(34, 163, 61, 186, cv.c("kuro", 1))
    cv.rect(37, 164, 58, 167, cv.c("cream", 5))
    cv.hline(42, 53, 165, cv.c("yellow", 5))
    cv.draw_glass_pane(36, 168, 40, 185, "glass", 3, seed=61)
    cv.draw_glass_pane(42, 168, 47, 185, "glass", 2, seed=62)
    cv.draw_glass_pane(49, 168, 54, 185, "glass", 2, seed=63)
    cv.draw_glass_pane(56, 168, 59, 185, "glass", 3, seed=64)
    cv.vline(41, 168, 185, cv.c("steel", 5))
    cv.vline(48, 168, 185, cv.c("steel", 5))
    cv.vline(55, 168, 185, cv.c("steel", 5))
    cv.vline(46, 176, 179, cv.c("white", 6))
    cv.vline(50, 176, 179, cv.c("white", 6))

    # Central stone steps (x=31..64, y=186..190)
    cv.rect(31, 186, 64, 190, cv.c("stone", 5))
    cv.hline(31, 64, 186, cv.c("cream", 6))
    cv.hline(31, 64, 188, cv.c("stone", 3))
    cv.hline(31, 64, 190, cv.c("stone", 1))

    cv.draw_ground_shadow_and_walk(x0, x1, 191, 44)
    return cv


def main() -> int:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]
    allowed = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("mc-bld-kr-apt-corridor-A.png", build_corridor_a),
        ("mc-bld-kr-apt-corridor-B.png", build_corridor_b),
        ("mc-bld-kr-apt-corridor-C.png", build_corridor_c),
        ("mc-bld-kr-apt-tower-A.png", build_tower_a),
        ("mc-bld-kr-apt-tower-B.png", build_tower_b),
        ("mc-bld-kr-apt-tower-C.png", build_tower_c),
    ]

    passed = 0
    for filename, fn in builders:
        cv = fn(ramps, allowed)
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"sha256={rep.pixel_sha256[:12]} -> {status}"
        )
        if rep.ok:
            passed += 1

    print(f"Summary: {passed}/{len(builders)} PASS")
    return 0 if passed == len(builders) else 1


if __name__ == "__main__":
    raise SystemExit(main())
