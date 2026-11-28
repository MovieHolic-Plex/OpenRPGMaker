#!/usr/bin/env python3
"""OGv2 Phase 2 Worker P2-01 — Final 6 Korean Landmark & Scenery Buildings (Pure 1-Pass).

Generates 6 1x 3/4 top-down pixel-art PNGs strictly locked to `palettes/fable-city.json`:
  1. mc-bld-kr-clocktower.png  (48x112,  3x7)  — University/Plaza Brick & Granite Clocktower (시계탑)
  2. mc-bld-kr-palacegate.png  (112x112, 7x7)  — Historic Korean City Gate (숭례문 style 성문, dx=3)
  3. mc-bld-kr-bridgepylon.png (64x128,  4x8)  — Riverside Cable-Stayed Bridge A-Frame Pylon (대교 주탑)
  4. mc-bld-kr-ballpark.png    (128x128, 8x8)  — Korean Baseball Stadium Exterior (야구장, dx=3..4)
  5. mc-bld-kr-broadcast.png   (112x160, 7x10) — Korean Broadcasting Center (방송국, dx=3)
  6. mc-bld-kr-convention.png  (128x128, 8x8)  — Korean Convention & Exhibition Center (전시장, dx=3..4)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"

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
    return arr[max(0, min(len(arr) - 1, idx))]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        if x0 > x1 or y0 > y1:
            return
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: Color,
        fill: Color,
        hi: Color,
        sh: Color,
    ) -> None:
        self.box(x0, y0, x1, y1, outline, fill)
        if x1 - x0 >= 3 and y1 - y0 >= 3:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi)
            self.vline(x0 + 1, y0 + 1, y1 - 1, hi)
            self.hline(x0 + 1, x1 - 1, y1 - 1, sh)
            self.vline(x1 - 1, y0 + 1, y1 - 1, sh)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: Color,
        shadow: Color | None = None,
    ) -> None:
        if shadow is not None:
            for dy, line in enumerate(rows):
                for dx, ch in enumerate(line):
                    if ch == "#":
                        self.p(x0 + dx + 1, y0 + dy + 1, shadow)
        for dy, line in enumerate(rows):
            for dx, ch in enumerate(line):
                if ch == "#":
                    self.p(x0 + dx, y0 + dy, fg)

    def text_hangul(
        self,
        x0: int,
        y0: int,
        glyphs: list[list[str]],
        fg: Color,
        shadow: Color | None = None,
        gap: int = 2,
    ) -> int:
        cx = x0
        for g in glyphs:
            self.bitmap(cx, y0, g, fg, shadow)
            gw = max(len(r) for r in g)
            cx += gw + gap
        return cx - gap

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ============================================================================
# Crisp Pixel Hangul Syllable Library (Zero English / ASCII Characters)
# ============================================================================

# 야구장 (11 rows)
G_YA_11 = [
    "......##...",
    ".###..##...",
    "#...#.#####",
    "#...#.##...",
    "#...#.##...",
    "#...#.#####",
    "#...#.##...",
    ".###..##...",
    "......##...",
    "......##...",
    "...........",
]

G_GU_11 = [
    ".########.",
    ".......##.",
    ".......##.",
    ".......##.",
    "..........",
    "##########",
    "....##....",
    "....##....",
    "....##....",
    "....##....",
    "..........",
]

G_JANG_11 = [
    "######.##..",
    "..##...##..",
    "..##...####",
    ".#..#..##..",
    "#....#.##..",
    ".......##..",
    "..######...",
    ".##....##..",
    ".##....##..",
    ".##....##..",
    "..######...",
]

# 방송국 (11 rows)
G_BANG_11 = [
    "#...#.##..",
    "#...#.##..",
    "#####.####",
    "#...#.##..",
    "#####.##..",
    "......##..",
    "..######..",
    ".##....##.",
    ".##....##.",
    "..######..",
    "..........",
]

G_SONG_11 = [
    "....##....",
    "..##..##..",
    ".#......#.",
    "....##....",
    "##########",
    "..........",
    "..######..",
    ".##....##.",
    ".##....##.",
    "..######..",
    "..........",
]

G_GUK_11 = [
    ".########.",
    ".......##.",
    ".......##.",
    "..........",
    "##########",
    "....##....",
    "....##....",
    "..........",
    ".########.",
    ".......##.",
    ".......##.",
]

# 전시장 (11 rows)
G_JEON_11 = [
    "#####...##",
    "..#.....##",
    "..#...####",
    ".#.#....##",
    "#...#...##",
    "........##",
    "..........",
    ".##.......",
    ".##.......",
    ".##.......",
    ".########.",
]

G_SI_11 = [
    ".......##.",
    "..##...##.",
    "..##...##.",
    ".#..#..##.",
    ".#..#..##.",
    "#....#.##.",
    "#....#.##.",
    "#....#.##.",
    ".......##.",
    ".......##.",
    "..........",
]


# ============================================================================
# Shared Material & Architectural Detail Helpers
# ============================================================================

def draw_brick_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "brick",
    base_idx: int = 3,
    seed: int = 7,
) -> None:
    for y in range(y0, y1 + 1):
        row_in_c = (y - y0) % 3
        course = (y - y0) // 3
        stag = 2 if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if row_in_c == 2:
                c = C(ramp, max(1, base_idx - 1)) if (x + y) % 6 != 0 else C("stone", 3)
            elif (x - x0 + stag) % 5 == 0:
                c = C(ramp, max(1, base_idx - 1))
            else:
                n = _hnoise(x // 2, course, seed)
                if n > 210:
                    c = C(ramp, min(len(R[ramp]) - 1, base_idx + 2))
                elif n > 145:
                    c = C(ramp, min(len(R[ramp]) - 1, base_idx + 1))
                elif n < 40:
                    c = C(ramp, max(1, base_idx - 1))
                else:
                    c = C(ramp, base_idx)
                if x <= x0 + 1:
                    c = C(ramp, min(len(R[ramp]) - 1, base_idx + 1))
                elif x >= x1 - 1:
                    c = C(ramp, max(1, base_idx - 1))
            cv.p(x, y, c)


def draw_ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    base_idx: int = 4,
    course_h: int = 5,
    block_w: int = 9,
    seed: int = 1,
) -> None:
    max_idx = len(R[ramp]) - 1
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        is_mortar_h = ((y - y0) % course_h == 0) and y > y0
        stag = (block_w // 2) if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            is_mortar_v = ((x - x0 + stag) % block_w == 0) and x > x0
            if is_mortar_h or is_mortar_v:
                cv.p(x, y, C(ramp, max(1, base_idx - 2)))
            else:
                n = _hnoise(x // 2, cy, seed)
                delta = 1 if n > 195 else (-1 if n < 50 else 0)
                if x <= x0 + 2:
                    delta = max(delta, 1)
                elif x >= x1 - 2:
                    delta = min(delta, -1)
                cv.p(x, y, C(ramp, max(1, min(max_idx, base_idx + delta))))


def draw_glass_pane(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed: int = 0,
    warm_lit: bool = False,
) -> None:
    for y in range(y0, y1 + 1):
        rel_y = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x1 + 1):
            diag = (x - x0) + (y - y0)
            if diag % 11 in (2, 3):
                c = C("glass", 6)
            elif diag % 11 == 4:
                c = C("glass", 5)
            elif rel_y < 0.35:
                c = C("glass", 1)
            elif rel_y < 0.72:
                c = C("glass", 2)
            else:
                c = C("glass", 3)
            cv.p(x, y, c)
    if warm_lit and y1 - y0 >= 4 and x1 - x0 >= 3:
        ly = y0 + max(1, (y1 - y0) // 3)
        for lx in range(x0 + 1, x1, 3):
            if (_hnoise(lx, y0, seed) % 3) != 0:
                cv.p(lx, ly, C("yellow", 5))
                if lx + 1 <= x1 - 1:
                    cv.p(lx + 1, ly, C("cream", 5))


def draw_tactile_strip(cv: Canvas, x0: int, x1: int, y: int) -> None:
    cv.hline(x0, x1, y, C("yellow", 3))
    cv.hline(x0, x1, y + 1, C("yellow", 4))
    for x in range(x0 + 1, x1, 2):
        cv.p(x, y, C("yellow", 5))


def draw_shrub_planter(cv: Canvas, x0: int, y0: int, w: int = 8, pot_ramp: str = "stone") -> None:
    py0 = y0 + 4
    cv.box(x0, py0, x0 + w - 1, py0 + 3, C(pot_ramp, 0), C(pot_ramp, 3))
    cv.hline(x0 + 1, x0 + w - 2, py0 + 1, C(pot_ramp, 5))
    for dy in range(5):
        fy = y0 + dy
        for dx in range(w):
            fx = x0 + dx
            dist = abs(dx - (w - 1) / 2.0) / max(1.0, w / 2.0) + abs(dy - 2.3) / 3.2
            if dist <= 1.08:
                if dy <= 1 and dx <= w // 2:
                    c = C("foliage", 5)
                elif dy <= 2 and dx < w - 2:
                    c = C("foliage", 4)
                elif dy >= 4 or dx >= w - 1:
                    c = C("foliage", 1)
                else:
                    c = C("foliage", 3 if (fx + fy) % 2 == 0 else 2)
                cv.p(fx, fy, c)


# ============================================================================
# 1. mc-bld-kr-clocktower.png (48x112, 3x7 tiles)
#    Korean University/Plaza Brick & Granite Memorial Clocktower (시계탑)
# ============================================================================

def make_clocktower() -> Canvas:
    W, H = 48, 112
    cv = Canvas(W, H)

    # Bottom-right ground contact shadow
    cv.rect(5, 109, 46, 111, C("pavement", 0))
    cv.rect(43, 98, 45, 110, C("pavement", 0))

    # --- Brass Finial & Verdigris Copper Spire (y=1..11, centered x=22..23) ---
    cv.vline(22, 1, 5, C("yellow", 5))
    cv.vline(23, 2, 5, C("yellow", 3))
    # Gilded orb finial
    cv.rect(21, 5, 24, 7, C("yellow", 4))
    cv.p(21, 5, C("white", 6))
    cv.p(22, 5, C("yellow", 5))
    cv.p(24, 7, C("orange", 2))
    # Spire neck collar
    cv.rect(20, 8, 25, 11, C("teal", 2))
    cv.vline(21, 8, 11, C("teal", 5))
    cv.vline(20, 9, 11, C("teal", 0))
    cv.vline(25, 9, 11, C("teal", 0))

    # --- 3/4 Oxidized Copper Pyramidal Roof (y=11..35, 25px tall = ~25% of structure) ---
    # Front trapezoidal pyramid face (x widens from 19..26 at y=11 to 6..37 at y=34)
    # Right 3/4 receding pyramid slope (x extends to 41 at y=31)
    for y in range(11, 35):
        t = (y - 11) / 23.0
        lx = int(round(19 - t * 13))
        fx_r = int(round(25 + t * 12))
        sx_r = int(round(26 + t * 15))
        # Left rake outline + highlight
        cv.p(lx, y, C("teal", 0))
        cv.p(lx + 1, y, C("teal", 5))
        # Standing-seam copper front face
        for x in range(lx + 2, fx_r):
            seam = (x - 22) % 4 == 0
            if seam:
                c = C("teal", 2 if x < 23 else 1)
            elif (y - 11) % 6 == 0:
                c = C("midori", 5 if x < 23 else 3)
            else:
                if x < 18:
                    c = C("teal", 5 if (x + y) % 5 == 0 else 4)
                elif x < 26:
                    c = C("teal", 4 if y < 24 else 3)
                else:
                    c = C("teal", 3 if (x + y) % 4 != 0 else 2)
            cv.p(x, y, c)
        # Hip ridge between front face & right 3/4 face
        cv.p(fx_r, y, C("teal", 4))
        # Shaded 3/4 right copper roof plane (recedes upward at bottom right)
        right_eave_y = 31
        if y <= right_eave_y:
            for x in range(fx_r + 1, sx_r):
                cv.p(x, y, C("teal", 1 if (x + y) % 3 else 2))
            cv.p(sx_r, y, C("teal", 0))
        else:
            # Diagonal receding right eaves line from (41, 31) down-left to (37, 34)
            rem = 34 - y
            rx_lim = 37 + rem
            for x in range(fx_r + 1, rx_lim):
                cv.p(x, y, C("teal", 1))
            cv.p(rx_lim, y, C("teal", 0))

    # Small copper dormer louver on front roof slope (x=19..26, y=21..27)
    cv.box(19, 22, 26, 27, C("teal", 0), C("teal", 3))
    cv.hline(20, 25, 21, C("teal", 5))
    cv.rect(21, 24, 24, 26, C("kuro", 1))
    cv.hline(21, 24, 25, C("yellow", 4))

    # Molded Pale-Granite & Copper Dentil Eaves Cornice (y=35..38)
    cv.hline(6, 37, 35, C("white", 6))
    cv.hline(6, 37, 36, C("stone", 5))
    for dx in range(7, 37, 2):
        cv.p(dx, 37, C("stone", 2))
        cv.p(dx + 1, 37, C("stone", 5))
    cv.hline(7, 37, 38, C("stone", 1))
    # Right 3/4 cornice return
    cv.line(38, 35, 41, 32, C("stone", 3))
    cv.line(38, 36, 41, 33, C("stone", 2))
    cv.line(38, 37, 41, 34, C("stone", 0))

    # --- 4-Face Illuminated Round Analog Clock Housing (y=39..58) ---
    # Front pale-granite clock stage (x=8..36, y=39..58) + right 3/4 return (x=37..40, y=36..56)
    draw_ashlar_wall(cv, 9, 39, 35, 58, "stone", base_idx=5, course_h=5, block_w=7, seed=14)
    cv.vline(8, 39, 58, C("stone", 0))
    cv.vline(36, 39, 58, C("stone", 2))
    # Right 3/4 granite return wall
    cv.rect(37, 36, 39, 56, C("stone", 2))
    cv.vline(40, 35, 56, C("stone", 0))

    # Red-brick corner pilasters framing the front clock stage
    draw_brick_wall(cv, 9, 40, 11, 57, "brick", base_idx=4, seed=2)
    draw_brick_wall(cv, 33, 40, 35, 57, "brick", base_idx=3, seed=3)

    # Left-side protruding clock bezel profile (West clock face hint, x=6..7, y=44..53)
    cv.vline(6, 45, 52, C("stone", 0))
    cv.vline(7, 44, 53, C("yellow", 4))
    cv.vline(7, 46, 51, C("cream", 6))

    # Right 3/4 Foreshortened Side Clock Face (East clock face on x=37..40, y=42..52)
    cv.box(37, 42, 39, 52, C("yellow", 2), C("cream", 5))
    cv.vline(38, 43, 51, C("white", 6))
    cv.p(38, 47, C("ink", 0))
    cv.p(38, 45, C("ink", 0))
    cv.p(39, 47, C("ink", 0))

    # Main Front Illuminated Round Analog Clock (cx=22, cy=48, r=7)
    cx, cy = 22, 48
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            d2 = dx * dx + dy * dy
            if d2 <= 68:
                if d2 >= 52:
                    c = C("stone", 1 if dx + dy > 0 else 4)
                elif d2 >= 38:
                    c = C("yellow", 5 if dx + dy < 0 else 3)
                else:
                    # Warm illuminated ivory/white clock dial
                    if d2 <= 14:
                        c = C("white", 6)
                    else:
                        c = C("cream", 6 if dx + dy <= 2 else 5)
                cv.p(cx + dx, cy + dy, c)
    # 8 radial geometric hour ticks (no ASCII digits)
    for tx, ty in ((0, -5), (0, 5), (-5, 0), (5, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)):
        cv.p(cx + tx, cy + ty, C("stone", 2))
    # Crisp clock hands at 10:10 + brass center pin
    cv.line(cx, cy, cx - 3, cy - 2, C("ink", 0))
    cv.line(cx, cy, cx + 3, cy - 3, C("ink", 0))
    cv.p(cx, cy, C("red", 3))

    # Molded Granite Belt Course below clock stage (y=58..61)
    cv.hline(7, 37, 58, C("white", 6))
    cv.hline(7, 37, 59, C("stone", 5))
    cv.hline(8, 37, 60, C("stone", 2))
    cv.line(38, 58, 40, 56, C("stone", 3))
    cv.line(38, 59, 40, 57, C("stone", 1))

    # --- Carved Red-Brick & Pale-Granite Shaft with Lancet Slit Windows (y=61..94) ---
    draw_brick_wall(cv, 9, 61, 35, 93, "brick", base_idx=3, seed=21)
    cv.vline(8, 61, 94, C("brick", 0))
    cv.vline(36, 61, 94, C("brick", 1))
    # Right 3/4 shaded brick return shaft (x=37..40, y=58..92)
    draw_brick_wall(cv, 37, 58, 39, 92, "brick", base_idx=1, seed=22)
    cv.vline(40, 57, 92, C("brick", 0))

    # Alternating Pale-Granite Corner Quoins on front shaft edges (x=9..12 & x=32..35)
    for qy in range(62, 93, 4):
        long_block = ((qy - 62) // 4) % 2 == 0
        qw = 3 if long_block else 2
        cv.rect(9, qy, 9 + qw, min(93, qy + 2), C("stone", 5))
        cv.hline(9, 9 + qw, qy, C("stone", 6))
        cv.rect(35 - qw, qy, 35, min(93, qy + 2), C("stone", 4))
        cv.hline(35 - qw, 35, qy + 2, C("stone", 2))

    # Mid-shaft carved granite stringcourse (y=77..78)
    cv.hline(9, 36, 77, C("stone", 6))
    cv.hline(9, 36, 78, C("stone", 3))
    cv.hline(37, 39, 76, C("stone", 2))

    # Upper & Lower Pairs of Gothic Lancet Slit Windows
    def draw_lancet(wx: int, wy0: int, wy1: int) -> None:
        # Pointed stone arch head
        cv.hline(wx + 1, wx + 2, wy0, C("stone", 6))
        cv.hline(wx, wx + 3, wy0 + 1, C("stone", 5))
        cv.vline(wx, wy0 + 2, wy1, C("stone", 5))
        cv.vline(wx + 3, wy0 + 2, wy1, C("stone", 3))
        # Deep stained/leaded glass slit
        for ly in range(wy0 + 2, wy1 + 1):
            cv.p(wx + 1, ly, C("glass", 4 if (ly % 4 == 0) else 2))
            cv.p(wx + 2, ly, C("glass", 1 if (ly % 3) else 5))
        cv.p(wx + 1, wy0 + 4, C("yellow", 5))
        # Stone sill
        cv.hline(wx - 1, wx + 4, wy1 + 1, C("stone", 6))
        cv.hline(wx - 1, wx + 4, wy1 + 2, C("stone", 2))

    draw_lancet(16, 63, 73)
    draw_lancet(25, 63, 73)
    draw_lancet(16, 81, 90)
    draw_lancet(25, 81, 90)

    # Narrow slit window on right 3/4 return shaft
    cv.vline(38, 65, 72, C("kuro", 0))
    cv.vline(38, 82, 88, C("kuro", 0))

    # --- Stepped Granite Plinth Base & Memorial Crest (y=94..110) ---
    # Upper plinth tier (x=6..41, y=94..101)
    cv.box(6, 94, 38, 102, C("stone", 0), C("stone", 4))
    cv.hline(7, 37, 94, C("white", 6))
    cv.hline(7, 37, 95, C("stone", 6))
    draw_ashlar_wall(cv, 7, 96, 37, 101, "stone", base_idx=4, course_h=3, block_w=8, seed=31)
    # Right 3/4 upper plinth return
    cv.rect(38, 93, 41, 100, C("stone", 2))
    cv.vline(41, 93, 101, C("stone", 0))

    # Bronze Memorial Plaque & Torch Crest on Plinth (x=16..28, y=96..102)
    cv.box(16, 96, 28, 102, C("wood", 1), C("wood", 2))
    cv.hline(17, 27, 97, C("yellow", 4))
    # Sculpted golden torch & laurel pixels (zero ASCII)
    cv.p(22, 98, C("orange", 5))
    cv.vline(22, 99, 101, C("yellow", 5))
    cv.p(19, 99, C("yellow", 4))
    cv.p(20, 100, C("yellow", 4))
    cv.p(25, 99, C("yellow", 4))
    cv.p(24, 100, C("yellow", 4))

    # Middle & Lower Stepped Granite Plinth Tiers (y=102..110)
    cv.box(4, 102, 40, 106, C("stone", 0), C("stone", 5))
    cv.hline(5, 39, 102, C("white", 6))
    cv.rect(40, 101, 43, 105, C("stone", 2))
    cv.vline(43, 101, 106, C("stone", 0))

    cv.box(2, 106, 42, 110, C("stone", 0), C("stone", 4))
    cv.hline(3, 41, 106, C("stone", 6))
    cv.hline(3, 41, 109, C("stone", 2))
    cv.rect(42, 105, 45, 109, C("stone", 1))
    cv.vline(45, 105, 110, C("stone", 0))

    # Neat manicured plaza shrubs flanking plinth
    draw_shrub_planter(cv, 3, 101, w=7, pot_ramp="stone")
    draw_shrub_planter(cv, 34, 101, w=7, pot_ramp="stone")

    return cv


# ============================================================================
# 2. mc-bld-kr-palacegate.png (112x112, 7x7 tiles)
#    Historic Korean City Gate (숭례문 style 성문, central 홍예문 at dx=3 -> x=48..63)
# ============================================================================

def _draw_ujingak_roof(
    cv: Canvas,
    y_top: int,
    y_eave: int,
    ridge_x0: int,
    ridge_x1: int,
    eave_x0: int,
    eave_x1: int,
    with_chwidu: bool = True,
) -> None:
    """Draw a traditional Korean hipped giwa roof (우진각지붕) in 3/4 top-down view."""
    h = max(1, y_eave - y_top)
    cx = (eave_x0 + eave_x1) / 2.0
    half_span = max(1.0, (eave_x1 - eave_x0) / 2.0)

    for y in range(y_top + 2, y_eave + 1):
        t = (y - (y_top + 2)) / max(1.0, h - 2)
        # Curved Korean hip profile (flares out gently toward upturned eaves)
        curve_t = t ** 0.88
        lx = int(round(ridge_x0 - curve_t * (ridge_x0 - eave_x0)))
        rx = int(round(ridge_x1 + curve_t * (eave_x1 - ridge_x1)))
        # Hip ridge lines separating side hip triangles from central front trapezoid
        hip_lx = int(round(ridge_x0 - t * 6))
        hip_rx = int(round(ridge_x1 + t * 6))

        for x in range(lx, rx + 1):
            # Subtle upturned Korean eaves curve (버선코) near outer tips
            norm_x = abs(x - cx) / half_span
            upturn = int(round(2.4 * (max(0.0, norm_x - 0.68) / 0.32) ** 1.6))
            py = y - upturn

            if x in (lx, rx):
                cv.p(x, py, C("kawara", 0))
                continue

            # Hip ridge spines (추녀마루)
            if abs(x - lx) <= 1 or abs(x - rx) <= 1:
                cv.p(x, py, C("ibushi", 5 if x < cx else 4))
                continue
            if x == hip_lx or x == hip_rx:
                cv.p(x, py, C("ibushi", 5 if x < cx else 4))
                cv.p(x + (1 if x < cx else -1), py, C("kawara", 1))
                continue

            # Alternating 암키와 (pan tile) & 수키와 (roll tile) vertical ribs
            rib = (x % 3 == 0)
            course_line = ((y - y_top) % 4 == 0)
            if x < hip_lx:
                # Sun-lit left hip triangle
                base = 4 if rib else 3
                if course_line:
                    base -= 1
                c = C("kawara", base + (1 if t < 0.45 else 0))
            elif x > hip_rx:
                # Shaded right hip triangle (3/4 top-left light)
                base = 2 if rib else 1
                c = C("kawara", base + (1 if not course_line and t < 0.4 else 0))
            else:
                # Broad front 3/4 giwa slope
                if rib:
                    c = C("kawara", 5 if (x < cx and not course_line) else (4 if not course_line else 3))
                else:
                    c = C("kawara", 3 if not course_line else 1)
            cv.p(x, py, c)

    # Front eaves drip-tile lip (막새기와: 암막새/수막새) along bottom of roof
    for x in range(eave_x0 + 1, eave_x1):
        norm_x = abs(x - cx) / half_span
        upturn = int(round(2.4 * (max(0.0, norm_x - 0.68) / 0.32) ** 1.6))
        ey = y_eave - upturn
        cv.p(x, ey, C("ibushi", 5 if x % 3 == 0 else 3))
        cv.p(x, ey + 1, C("kawara", 0))

    # Main horizontal ridge (용마루) with white-lime 양성바름 band
    cv.hline(ridge_x0, ridge_x1, y_top, C("kawara", 0))
    cv.hline(ridge_x0, ridge_x1, y_top + 1, C("ibushi", 6))
    cv.hline(ridge_x0, ridge_x1, y_top + 2, C("kawara", 2))
    cv.hline(ridge_x0, ridge_x1, y_top + 3, C("ibushi", 4))

    # Dragon-head ridge finials (취두) at both ends of main ridge
    if with_chwidu:
        for rx_end, dir_s in ((ridge_x0, -1), (ridge_x1, 1)):
            cv.rect(rx_end - 1, y_top - 2, rx_end + 1, y_top + 2, C("kawara", 1))
            cv.p(rx_end, y_top - 2, C("ibushi", 6))
            cv.p(rx_end + dir_s, y_top - 1, C("ibushi", 5))
            cv.p(rx_end, y_top, C("kawara", 4))

    # Japsang (잡상) clay guardian figurines along outer hip slopes
    for frac in (0.28, 0.50, 0.72, 0.88):
        jy = int(round(y_top + 2 + frac * (h - 2)))
        curve_t = frac ** 0.88
        jlx = int(round(ridge_x0 - curve_t * (ridge_x0 - eave_x0)))
        jrx = int(round(ridge_x1 + curve_t * (eave_x1 - ridge_x1)))
        norm_l = abs(jlx - cx) / half_span
        up_l = int(round(2.4 * (max(0.0, norm_l - 0.68) / 0.32) ** 1.6))
        # Tiny 2px sculpted figurine + dark base dot
        cv.p(jlx + 1, jy - up_l - 2, C("stone", 6))
        cv.p(jlx + 1, jy - up_l - 1, C("ibushi", 4))
        cv.p(jrx - 1, jy - up_l - 2, C("stone", 5))
        cv.p(jrx - 1, jy - up_l - 1, C("kawara", 2))


def _draw_dancheong_eaves(cv: Canvas, x0: int, x1: int, y0: int) -> None:
    """Emerald, vermilion & gold Korean dancheong (단청) multi-bracket eaves."""
    # Deep soffit shadow directly beneath giwa eaves
    cv.hline(x0, x1, y0, C("kuro", 0))
    # Emerald rafter ends (연목/부연) & gold dots
    for x in range(x0 + 1, x1):
        m = x % 4
        if m == 0:
            cv.p(x, y0 + 1, C("teal", 5))
            cv.p(x, y0 + 2, C("red", 3))
        elif m == 1:
            cv.p(x, y0 + 1, C("yellow", 4))
            cv.p(x, y0 + 2, C("teal", 3))
        elif m == 2:
            cv.p(x, y0 + 1, C("green", 4))
            cv.p(x, y0 + 2, C("brick", 3))
        else:
            cv.p(x, y0 + 1, C("teal", 1))
            cv.p(x, y0 + 2, C("kuro", 1))
    # Vermilion & celadon architrave beam (창방/평방)
    for x in range(x0 + 2, x1 - 1):
        cv.p(x, y0 + 3, C("teal", 4) if (x // 5) % 2 == 0 else C("red", 4))


def make_palacegate() -> Canvas:
    W, H = 112, 112
    cv = Canvas(W, H)

    # Ground threshold & bottom-right fortress shadow
    cv.rect(4, 109, 110, 111, C("pavement", 0))
    cv.rect(107, 68, 110, 110, C("pavement", 0))

    # --- 1) Upper-Tier Traditional Giwa Hipped Roof (우진각지붕, y=4..26) ---
    _draw_ujingak_roof(cv, y_top=4, y_eave=25, ridge_x0=33, ridge_x1=78, eave_x0=15, eave_x1=96)

    # --- 2) Upper Pavilion Dancheong & Wooden Munru Story (y=26..38) ---
    _draw_dancheong_eaves(cv, 19, 92, 26)
    # Upper pavilion wall (x=22..89, y=30..38) with vermilion columns & celadon lattice windows
    cv.rect(22, 30, 89, 38, C("teal", 2))
    cv.vline(22, 30, 38, C("wood", 0))
    cv.vline(89, 30, 38, C("wood", 0))
    for col_x in (23, 35, 47, 64, 76, 87):
        cv.rect(col_x, 30, col_x + 1, 38, C("aka", 4 if col_x < 60 else 3))
    # Lattice 판장문/살창 bays between columns
    for bx0, bx1 in ((26, 33), (38, 45), (67, 74), (79, 85)):
        cv.box(bx0, 31, bx1, 37, C("aka", 2), C("midori", 3))
        for lx in range(bx0 + 2, bx1, 2):
            cv.vline(lx, 32, 36, C("teal", 1))
        cv.hline(bx0 + 1, bx1 - 1, 34, C("aka", 3))

    # Iconic Vertical Sungnyemun Plaque (숭례문 현판) centered at x=51..60, y=27..38
    cv.box(51, 27, 60, 38, C("darkwood", 0), C("darkwood", 1))
    cv.box(52, 28, 59, 37, C("yellow", 3))
    # Crisp vertical 3-syllable calligraphic Hangul strokes inside plaque (zero ASCII)
    # Top char (숭): ㅅ + ㅜ + ㅇ micro-strokes
    cv.hline(54, 57, 29, C("white", 6))
    cv.hline(53, 58, 30, C("yellow", 5))
    cv.p(55, 31, C("white", 6))
    # Mid char (례): ㄹ + ㅖ micro-strokes
    cv.hline(54, 57, 32, C("white", 6))
    cv.p(54, 33, C("yellow", 5))
    cv.p(57, 33, C("white", 6))
    # Bot char (문): ㅁ + ㅜ + ㄴ micro-strokes
    cv.hline(54, 57, 35, C("white", 6))
    cv.hline(54, 57, 36, C("yellow", 5))

    # --- 3) Lower-Tier Broad Giwa Hipped Roof (y=38..56 — combined giwa roofs = 41% height!) ---
    _draw_ujingak_roof(
        cv,
        y_top=38,
        y_eave=56,
        ridge_x0=22,
        ridge_x1=89,
        eave_x0=6,
        eave_x1=105,
        with_chwidu=False,
    )

    # --- 4) Lower Pavilion Dancheong, Columns & 3/4 Fortress Rampart Deck (y=57..68) ---
    _draw_dancheong_eaves(cv, 12, 99, 57)

    # 3/4 Top Walkway Deck of Stone Fortress Wings visible on left (x=3..18) & right (x=93..108)
    cv.rect(3, 59, 17, 63, C("flagstone", 4))
    cv.rect(94, 59, 108, 63, C("flagstone", 3))

    # Lower wooden pavilion colonnade & red-wood 누마루 balustrade (x=16..95, y=61..67)
    cv.rect(16, 61, 95, 67, C("darkwood", 2))
    for col_x in (17, 29, 41, 53, 58, 70, 82, 93):
        cv.rect(col_x, 61, col_x + 1, 67, C("aka", 4 if col_x < 58 else 3))
    # Ornate wooden railing (계자난간) along lower pavilion front
    cv.hline(16, 95, 65, C("aka", 5))
    for rx in range(18, 94, 3):
        cv.p(rx, 66, C("teal", 4))
        cv.p(rx + 1, 66, C("aka", 2))

    # Crenelated Fortress Battlements (여장 / 성가퀴) flanking & fronting the rampart (y=62..69)
    for seg_x0, seg_x1 in ((2, 22), (89, 107)):
        # Dark tile coping (옥개석/전돌)
        cv.hline(seg_x0, seg_x1, 62, C("kawara", 0))
        cv.hline(seg_x0, seg_x1, 63, C("kawara", 3))
        for mx in range(seg_x0, seg_x1 + 1):
            is_slot = ((mx - seg_x0) % 8 == 6)
            if is_slot:
                # Notch between merlons (타구)
                cv.p(mx, 63, C("stone", 2))
                cv.vline(mx, 64, 68, C("stone", 3))
            else:
                cv.vline(mx, 64, 68, C("stone", 5 if mx < 56 else 4))
                # Square arrow-loop embrasure (총안)
                if (mx - seg_x0) % 8 in (2, 3):
                    cv.p(mx, 66, C("kuro", 0))
                    cv.p(mx, 67, C("stone", 2))
    # Molded granite fortress cornice (눈썹돌) across full width (y=68..70)
    cv.hline(2, 106, 68, C("white", 6))
    cv.hline(2, 106, 69, C("stone", 5))
    cv.hline(3, 106, 70, C("stone", 2))

    # --- 5) Massive Battered Ashlar Granite Fortress Base (석축, y=71..109) ---
    for y in range(71, 110):
        t = (y - 71) / 38.0
        batter = int(round((1.0 - t) * 3))
        lx = 2 + batter
        rx = 105 - batter
        r_ret = rx + 4  # 3/4 right fortress return face
        cy = (y - 71) // 6
        is_mh = ((y - 71) % 6 == 0) and y > 71
        stag = 5 if (cy % 2 == 1) else 0

        cv.p(lx, y, C("stone", 0))
        for x in range(lx + 1, rx):
            is_mv = ((x - lx + stag) % 11 == 0)
            if is_mh or is_mv:
                c = C("stone", 2)
            else:
                n = _hnoise(x // 3, cy, 55)
                base = 5 if x < 42 else (4 if x < 78 else 3)
                if n > 205:
                    base = min(6, base + 1)
                elif n < 45:
                    base = max(2, base - 1)
                # Subtle weathered moss near lower stone courses
                if y >= 103 and (n % 17 == 0) and (x < 40 or x > 72):
                    c = C("moss", 3)
                else:
                    c = C("stone", base)
            cv.p(x, y, c)
        # Right corner chamfer + shaded 3/4 right fortress return face
        cv.p(rx, y, C("stone", 4))
        for x in range(rx + 1, r_ret):
            cv.p(x, y, C("stone", 1 if is_mh else 2))
        cv.p(r_ret, y, C("stone", 0))

    # --- 6) Central Arched Hongyemun Stone Passage (홍예문 at dx=3 -> x=48..63, outer arch x=42..69) ---
    acx, acy = 55.5, 89.0
    r_outer = 13.8
    r_inner = 9.2

    # Carve radial granite voussoir arch ring (홍예석) + vaulted passage
    for y in range(74, 110):
        for x in range(42, 70):
            dx = x - acx
            dy = y - acy
            if y <= int(acy):
                dist = math.hypot(dx, dy)
                if dist <= r_outer:
                    if dist >= r_inner:
                        # Radial granite arch voussoirs (홍예석)
                        ang = math.atan2(-dy, dx)
                        wedge = int(ang / (math.pi / 9.0))
                        on_joint = abs((ang / (math.pi / 9.0)) - round(ang / (math.pi / 9.0))) < 0.08
                        if dist >= r_outer - 1.0:
                            cv.p(x, y, C("stone", 1))
                        elif on_joint:
                            cv.p(x, y, C("stone", 2))
                        else:
                            cv.p(x, y, C("stone", 6 if (wedge % 2 == 0 and x <= 56) else 5))
                    else:
                        # Arched ceiling vault in deep shadow
                        cv.p(x, y, C("kuro", 0 if dy < -4 else 1))
            else:
                # Vertical stone jambs & central passage (x=47..64 -> squarely spans dx=3 x=48..63)
                if 43 <= x <= 46:
                    cv.p(x, y, C("stone", 6 if (y - 74) % 5 != 0 else 3))
                elif 65 <= x <= 68:
                    cv.p(x, y, C("stone", 4 if (y - 74) % 5 != 0 else 2))
                elif 47 <= x <= 64:
                    cv.p(x, y, C("kuro", 0))

    # Sculpted keystone (무사석 용두 종석) at crown of arch (x=54..57, y=74..78)
    cv.box(54, 74, 57, 78, C("stone", 2), C("stone", 6))
    cv.p(55, 75, C("white", 6))
    cv.p(56, 76, C("yellow", 4))

    # Heavy Iron-Studded Open Gate Leaves (문짝) swung back inside jambs (x=47..51 & x=60..64, y=85..108)
    for gx0, gx1 in ((47, 51), (60, 64)):
        cv.rect(gx0, 85, gx1, 108, C("aka", 2 if gx0 == 47 else 1))
        cv.vline(gx1 if gx0 == 47 else gx0, 85, 108, C("wood", 4))
        for sy in range(88, 107, 4):
            cv.p(gx0 + 1, sy, C("yellow", 4))
            cv.p(gx0 + 3, sy, C("yellow", 3))

    # Dancheong ceiling glimpse at top of vaulted passage + stone flagstone threshold road at bottom
    cv.hline(51, 60, 82, C("teal", 2))
    cv.hline(52, 59, 83, C("red", 2))
    for y in range(103, 110):
        for x in range(48, 64):
            if (x + y * 2) % 5 == 0:
                cv.p(x, y, C("flagstone", 1))
            else:
                cv.p(x, y, C("flagstone", 2 if y < 106 else 3))

    return cv


# ============================================================================
# 3. mc-bld-kr-bridgepylon.png (64x128, 4x8 tiles)
#    Riverside Cable-Stayed Bridge A-Frame Concrete/Steel Pylon (대교 주탑)
# ============================================================================

def make_bridgepylon() -> Canvas:
    W, H = 64, 128
    cv = Canvas(W, H)

    # --- 1) Diagonal Silver Stay-Cable Fans Left & Right (drawn behind concrete legs) ---
    # 7 tensioned stay cables per side fanning cleanly to x=0 and x=63
    left_cables = [
        (21, 27, 0, 56),
        (21, 30, 0, 66),
        (20, 33, 0, 76),
        (20, 36, 0, 86),
        (19, 39, 0, 95),
        (19, 42, 0, 103),
        (18, 45, 2, 109),
    ]
    right_cables = [
        (42, 27, 63, 56),
        (42, 30, 63, 66),
        (43, 33, 63, 76),
        (43, 36, 63, 86),
        (44, 39, 63, 95),
        (44, 42, 63, 103),
        (45, 45, 61, 109),
    ]
    for x0, y0, x1, y1 in left_cables:
        cv.line(x0, y0 + 1, x1, y1 + 1, C("steel", 1))
        cv.line(x0, y0, x1, y1, C("coolwhite", 5))
        # Yellow hydraulic cable damper collar near deck end
        dx_d = x1 + 3
        dy_d = y1 - 4
        cv.rect(dx_d, dy_d, dx_d + 1, dy_d + 1, C("yellow", 4))

    for x0, y0, x1, y1 in right_cables:
        cv.line(x0, y0 + 1, x1, y1 + 1, C("steel", 1))
        cv.line(x0, y0, x1, y1, C("coolwhite", 4))
        dx_d = x1 - 4
        dy_d = y1 - 4
        cv.rect(dx_d, dy_d, dx_d + 1, dy_d + 1, C("yellow", 4))

    # --- 2) Red Aviation Warning Beacon & Lightning Mast (y=1..11) ---
    cv.vline(30, 1, 10, C("steel", 2))
    cv.vline(31, 2, 10, C("coolwhite", 5))
    # Glowing crimson aviation beacon housing
    cv.box(28, 3, 33, 7, C("red", 1), C("red", 4))
    cv.rect(29, 4, 31, 5, C("orange", 5))
    cv.p(29, 4, C("white", 6))

    # --- 3) 3/4 Top Crosshead & Pylon Crown Platform (y=10..27) ---
    # 3/4 Top maintenance deck surface (y=10..17, x=20..41 + right return x=42..44)
    cv.box(20, 10, 41, 17, C("concrete", 0), C("concrete", 5))
    cv.hline(21, 40, 11, C("white", 6))
    cv.rect(22, 12, 39, 15, C("concrete", 6))
    # Rooftop maintenance hatch & safety guardrail posts
    cv.box(27, 12, 33, 15, C("steel", 1), C("steel", 3))
    for rx in range(21, 41, 4):
        cv.p(rx, 9, C("steel", 3))
    cv.hline(21, 40, 9, C("coolwhite", 4))

    # Crown vertical crosshead fascia (y=17..27) + 3/4 right return (x=42..45)
    draw_ashlar_wall(cv, 21, 18, 40, 27, "concrete", base_idx=5, course_h=4, block_w=7, seed=41)
    cv.vline(20, 17, 27, C("concrete", 0))
    cv.vline(41, 17, 27, C("concrete", 2))
    cv.rect(42, 12, 44, 26, C("concrete", 2))
    cv.vline(45, 13, 26, C("concrete", 0))

    # Steel cable-anchor saddle boxes flanking upper pylon (y=26..46)
    for sx0, sx1, hi_side in ((18, 21, True), (41, 45, False)):
        cv.box(sx0, 26, sx1, 46, C("steel", 0), C("steel", 3 if hi_side else 2))
        for ay in range(28, 46, 3):
            cv.p(sx0 + 1, ay, C("coolwhite", 5 if hi_side else 3))

    # --- 4) Tapering Pale-Concrete Twin A-Frame Legs (y=27..105) ---
    for y in range(27, 106):
        t = (y - 27) / 78.0
        # Left leg front face: tapers outward from x=21..29 at top to x=10..19 at base
        l_x0 = int(round(21 - t * 11))
        l_x1 = int(round(29 - t * 10))
        # Right leg front face: tapers outward from x=33..41 at top to x=42..51 at base
        r_x0 = int(round(33 + t * 9))
        r_x1 = int(round(41 + t * 10))

        is_joint = ((y - 27) % 6 == 0)

        # Left leg front + 3px 3/4 right inner return thickness
        cv.p(l_x0, y, C("concrete", 0))
        cv.p(l_x0 + 1, y, C("white", 6))
        for x in range(l_x0 + 2, l_x1):
            cv.p(x, y, C("concrete", 4 if is_joint else (6 if x < l_x0 + 4 else 5)))
        cv.p(l_x1, y, C("concrete", 3))
        # Inner 3/4 return face of left leg
        cv.p(l_x1 + 1, y, C("concrete", 2))
        cv.p(l_x1 + 2, y, C("concrete", 1))
        cv.p(l_x1 + 3, y, C("concrete", 0))

        # Right leg front + 3px 3/4 right exterior return thickness
        cv.p(r_x0, y, C("concrete", 0))
        cv.p(r_x0 + 1, y, C("concrete", 6 if not is_joint else 4))
        for x in range(r_x0 + 2, r_x1):
            cv.p(x, y, C("concrete", 3 if is_joint else (5 if x < r_x0 + 5 else 4)))
        cv.p(r_x1, y, C("concrete", 3))
        # Exterior 3/4 right return face of right leg
        cv.p(r_x1 + 1, y, C("concrete", 2))
        cv.p(r_x1 + 2, y, C("concrete", 1))
        cv.p(r_x1 + 3, y, C("concrete", 0))

    # Inverted-V arched apex soffit under crown where twin legs meet (y=27..35)
    cv.rect(28, 27, 35, 31, C("concrete", 4))
    cv.hline(28, 35, 31, C("concrete", 1))
    cv.hline(29, 34, 32, C("concrete", 0))

    # --- 5) Upper-Mid & Lower Horizontal Cross-Beams with 3/4 Top Ledges ---
    # Upper-mid concrete strut beam (y=56..64, x=17..45)
    cv.box(17, 56, 45, 59, C("concrete", 0), C("concrete", 6))
    cv.hline(18, 44, 57, C("white", 6))
    cv.box(17, 59, 45, 64, C("concrete", 0), C("concrete", 4))
    cv.hline(18, 44, 63, C("concrete", 1))
    cv.hline(24, 39, 65, C("concrete", 0))

    # Lower steel-concrete deck cross-beam (y=81..92, x=12..51)
    # 5px-deep 3/4 top deck surface (y=81..85)
    cv.box(12, 81, 51, 85, C("steel", 0), C("concrete", 5))
    cv.hline(13, 50, 82, C("white", 6))
    for rx in range(14, 50, 3):
        cv.p(rx, 80, C("steel", 3))
    cv.hline(14, 49, 80, C("coolwhite", 4))
    # Front girder face (y=85..92) with steel stiffener ribs & central Korean bridge emblem
    cv.box(12, 85, 51, 92, C("steel", 0), C("steel", 3))
    cv.hline(13, 50, 86, C("coolwhite", 4))
    cv.hline(13, 50, 91, C("steel", 1))
    for gx in (18, 24, 39, 45):
        cv.vline(gx, 86, 91, C("steel", 1))
    # Bridge route shield emblem at center (x=28..35, y=86..91 — pure icon, zero letters)
    cv.box(28, 86, 35, 91, C("navy", 0), C("blue", 3))
    cv.hline(29, 34, 87, C("white", 6))
    cv.hline(30, 33, 89, C("yellow", 4))

    # --- 6) Heavy Stepped Granite Pier Base (교각 기초, y=103..127) ---
    # Ground/waterline contact shadow
    cv.rect(6, 125, 61, 127, C("pavement", 0))

    # Broad 3/4 Octagonal Granite Pier Cap Ledge (y=103..111, x=5..56 + right facet x=57..59)
    cv.box(5, 103, 56, 111, C("stone", 0), C("stone", 5))
    cv.hline(6, 55, 104, C("white", 6))
    cv.rect(7, 105, 54, 109, C("stone", 6))
    cv.hline(6, 55, 110, C("stone", 4))
    # Elastomeric steel bearing pads under both A-frame legs
    cv.rect(9, 104, 21, 106, C("steel", 1))
    cv.hline(10, 20, 104, C("steel", 4))
    cv.rect(41, 104, 53, 106, C("steel", 1))
    cv.hline(42, 52, 104, C("steel", 4))
    # Right 3/4 chamfered pier cap return
    cv.rect(57, 105, 59, 111, C("stone", 2))
    cv.vline(60, 106, 124, C("stone", 0))

    # Massive Coursed Granite Pier Body (y=112..120, x=5..59)
    draw_ashlar_wall(cv, 6, 112, 55, 120, "stone", base_idx=4, course_h=4, block_w=9, seed=73)
    cv.vline(5, 111, 124, C("stone", 0))
    cv.vline(56, 111, 124, C("stone", 3))
    cv.rect(57, 112, 59, 124, C("stone", 2))

    # River Fender Collar & Hazard Warning Band at Pier Foot (y=121..125)
    cv.box(4, 121, 58, 125, C("asphalt", 0), C("asphalt", 2))
    for hx in range(6, 56, 6):
        cv.p(hx, 122, C("yellow", 4))
        cv.p(hx + 1, 122, C("yellow", 5))
        cv.p(hx + 1, 123, C("yellow", 4))
        cv.p(hx + 2, 123, C("yellow", 3))
    cv.hline(5, 57, 124, C("asphalt", 1))

    return cv


# ============================================================================
# 4. mc-bld-kr-ballpark.png (128x128, 8x8 tiles)
#    Korean Baseball Stadium Exterior (야구장, central gate at dx=3..4 -> x=48..79)
# ============================================================================

def make_ballpark() -> Canvas:
    W, H = 128, 128
    cv = Canvas(W, H)

    # Bottom-right plaza contact shadow
    cv.rect(8, 125, 125, 127, C("pavement", 0))
    cv.rect(121, 52, 124, 126, C("pavement", 0))

    # --- 1) Twin Stadium Floodlight Towers at Top Corners (y=2..30) ---
    def draw_floodlight_tower(mx: int, bank_x0: int, bank_x1: int) -> None:
        # Angled steel lattice mast
        for y in range(13, 30):
            cv.rect(mx - 2, y, mx + 2, y, C("steel", 2))
            cv.p(mx - 2, y, C("steel", 0))
            cv.p(mx - 1, y, C("coolwhite", 5))
            cv.p(mx + 2, y, C("steel", 0))
            if y % 3 == 0:
                cv.hline(mx - 3, mx + 3, y, C("steel", 3))
        # Catwalk platform under lamp bank
        cv.hline(bank_x0 - 1, bank_x1 + 1, 13, C("steel", 0))
        cv.hline(bank_x0 - 1, bank_x1 + 1, 12, C("coolwhite", 4))
        # Tilted floodlight bank frame (y=2..11)
        cv.bevel_box(bank_x0, 2, bank_x1, 11, C("steel", 0), C("steel", 2), C("coolwhite", 5), C("steel", 1))
        # 3x4 array of blazing stadium halide/LED lamps
        for ly in (4, 7, 9):
            for lx in range(bank_x0 + 2, bank_x1 - 1, 3):
                cv.p(lx, ly, C("white", 6))
                cv.p(lx + 1, ly, C("yellow", 5))
        # Red aviation tip light
        cv.p(mx, 1, C("red", 4))

    draw_floodlight_tower(mx=14, bank_x0=6, bank_x1=22)
    draw_floodlight_tower(mx=113, bank_x0=105, bank_x1=121)

    # --- 2) Sweeping 3/4 Curved Cantilevered Steel Roof Canopy (y=8..47, ~31% height) ---
    # Inner stadium bowl glimpse behind rear roof ring (y=8..19, x=26..101)
    for x in range(26, 102):
        norm = (x - 63.5) / 40.0
        yt = int(round(8 + 6.0 * (norm * norm)))
        for y in range(yt, 20):
            if y == yt:
                cv.p(x, y, C("steel", 0))
            elif y == yt + 1:
                cv.p(x, y, C("coolwhite", 4))
            elif y <= yt + 4:
                # Upper-deck colored stadium seating bowl glimpse
                cv.p(x, y, C("blue", 3 if (x + y) % 2 == 0 else 2))
            else:
                # Emerald outfield scoreboard/turf glow inside stadium bowl
                cv.p(x, y, C("lawn", 3 if x % 4 != 0 else 4))

    # Sweeping 3/4 Curved Cantilevered Steel & Membrane Roof Plane (x=4..122, y=13..47)
    rib_angles = [-0.90, -0.72, -0.54, -0.36, -0.18, 0.0, 0.18, 0.36, 0.54, 0.72, 0.90]
    for x in range(4, 123):
        norm = (x - 63.5) / 60.0
        y_back = int(round(13 + 12.0 * (norm * norm)))
        y_front = int(round(38 + 9.0 * (norm * norm)))
        cv.p(x, y_back, C("steel", 0))
        cv.p(x, y_back + 1, C("white", 6 if x < 75 else 4))
        for y in range(y_back + 2, y_front - 2):
            rel = (y - y_back) / max(1.0, y_front - y_back)
            # Radial cantilevered steel ribs fanning outward
            rx_norm = (x - 63.5) / (46.0 + rel * 16.0)
            on_rib = any(abs(rx_norm - a) < 0.022 for a in rib_angles)
            on_purlin = ((y - y_back) % 6 == 0)
            if x in (4, 122):
                c = C("steel", 0)
            elif on_rib:
                c = C("white", 6) if x < 64 else C("coolwhite", 4)
            elif on_purlin:
                c = C("steel", 3 if x < 70 else 2)
            else:
                # Sun-lit left-center silver-white tensile roof vs 3/4 right-shaded curve
                if x < 42:
                    c = C("white", 6 if rel < 0.55 else 5)
                elif x < 82:
                    c = C("coolwhite", 5 if rel < 0.5 else 4)
                elif x < 106:
                    c = C("coolwhite", 3 if rel < 0.55 else 2)
                else:
                    c = C("steel", 3 if rel < 0.45 else 2)
            cv.p(x, y, c)

        # Curved front stadium canopy fascia + royal-blue accent + soffit shadow
        cv.p(x, y_front - 2, C("white", 6 if x < 85 else 4))
        cv.p(x, y_front - 1, C("blue", 3 if x < 95 else 2))
        cv.p(x, y_front, C("red", 3 if x < 95 else 2))
        cv.p(x, y_front + 1, C("navy", 0))
        cv.p(x, y_front + 2, C("kuro", 0))

    # --- 3) Curved Red-Brick & Glass Concourse Rotunda (y=42..124, x=5..122) ---
    # Fill rotunda brick body with 3/4 cylindrical shading (brighter left, darker right curve)
    for y in range(44, 123):
        norm_top = 0.0
        for x in range(5, 123):
            norm = (x - 63.5) / 60.0
            y_roof_lip = int(round(40 + 9.0 * (norm * norm)))
            if y <= y_roof_lip:
                continue
            if x in (5, 122):
                cv.p(x, y, C("brick", 0))
                continue
            row_in_c = y % 3
            course = y // 3
            stag = 2 if (course % 2 == 1) else 0
            # Cylindrical 3/4 shade across curved stadium rotunda
            if x < 34:
                base = 4
            elif x < 92:
                base = 3
            elif x < 110:
                base = 2
            else:
                base = 1
            if row_in_c == 2 or (x + stag) % 5 == 0:
                c = C("brick", max(0 if base == 1 else 1, base - 1))
            else:
                n = _hnoise(x // 2, course, 61)
                c = C("brick", min(5, base + (1 if n > 190 else 0)))
            cv.p(x, y, c)

    # Granite belt courses around curved rotunda
    for by in (65, 86, 118):
        cv.hline(6, 110, by, C("stone", 5))
        cv.hline(111, 121, by, C("stone", 3))
        cv.hline(6, 121, by + 1, C("stone", 2))

    # Upper Concourse Arched Glass Bays (y=49..64) & Colorful Pennant Flags
    upper_bays = ((10, 22), (27, 40), (45, 61), (66, 82), (87, 100), (105, 117))
    pennant_ramps = ("red", "blue", "yellow", "green", "orange", "pink")
    for idx, (bx0, bx1) in enumerate(upper_bays):
        cv.box(bx0, 50, bx1, 64, C("stone", 4 if bx0 < 100 else 2))
        draw_glass_pane(cv, bx0 + 1, 51, bx1 - 1, 63, seed=30 + idx, warm_lit=True)
        cv.vline((bx0 + bx1) // 2, 51, 63, C("steel", 3))
        # Triangular pennant bunting strung across top of concourse bay
        cv.hline(bx0 + 1, bx1 - 1, 52, C("white", 5))
        for px_idx, px in enumerate(range(bx0 + 2, bx1 - 2, 4)):
            pr = pennant_ramps[(idx + px_idx) % len(pennant_ramps)]
            cv.hline(px, px + 2, 53, C(pr, 4))
            cv.hline(px, px + 1, 54, C(pr, 4))
            cv.p(px, 55, C(pr, 5))

    # Vertical team festival banners on brick piers flanking central fascia (y=68..84)
    for vx, vramp in ((10, "red"), (18, "blue"), (107, "blue"), (114, "red")):
        cv.box(vx, 68, vx + 4, 83, C(vramp, 1), C(vramp, 4))
        cv.hline(vx, vx + 4, 68, C("yellow", 4))
        cv.vline(vx + 2, 70, 79, C("white", 6))
        cv.p(vx + 2, 83, TRANSPARENT)  # Swallowtail notch over brick
        cv.p(vx + 2, 83, C("brick", 3 if vx < 50 else 2))

    # --- 4) Central Fascia: Baseball Seam Emblem + Hangul 야구장 (y=66..85, x=24..103) ---
    cv.bevel_box(24, 66, 103, 85, C("navy", 0), C("navy", 1), C("yellow", 4), C("blue", 2))
    cv.hline(26, 101, 68, C("blue", 3))
    cv.hline(26, 101, 83, C("red", 3))

    # Crisp 3D Baseball Seam Emblem (cx=36, cy=75, r=6)
    bcx, bcy = 36, 75
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            if d2 <= 38:
                if d2 >= 29:
                    c = C("coolwhite", 2 if dx + dy > 0 else 5)
                else:
                    c = C("white", 6 if dx + dy <= 2 else 5)
                cv.p(bcx + dx, bcy + dy, c)
    # Iconic curved red baseball seams )( inside the white ball
    for sy_off, sx_off in ((-4, -4), (-3, -3), (-1, -2), (0, -2), (1, -2), (3, -3), (4, -4)):
        cv.p(bcx + sx_off, bcy + sy_off, C("red", 3))
        cv.p(bcx - sx_off, bcy + sy_off, C("red", 3))

    # Hangul Sign: 야구장 (x=47..82, y=70..80)
    cv.text_hangul(
        47,
        70,
        [G_YA_11, G_GU_11, G_JANG_11],
        C("white", 6),
        C("navy", 0),
        gap=2,
    )

    # Golden Home-Plate & Diamond Emblem on right of fascia (x=88..98, y=70..80)
    for dy in range(-5, 6):
        w_row = 5 - abs(dy)
        cv.hline(93 - w_row, 93 + w_row, 75 + dy, C("yellow", 4 if dy <= 0 else 3))
    for dy in range(-2, 3):
        w_in = 2 - abs(dy)
        cv.hline(93 - w_in, 93 + w_in, 75 + dy, C("lawn", 3))
    cv.p(93, 78, C("white", 6))

    # --- 5) Flanking Ticket Booths & Wide Central Gate at dx=3..4 (x=48..79, y=87..124) ---
    # Left & Right Box-Office Ticket Windows & Game Lightboxes
    for side_x0, side_x1 in ((11, 41), (86, 115)):
        # Ticket booth window pair
        cv.bevel_box(side_x0, 91, side_x0 + 17, 108, C("steel", 0), C("glass", 2), C("stone", 5), C("steel", 2))
        draw_glass_pane(cv, side_x0 + 1, 92, side_x0 + 16, 105, seed=side_x0, warm_lit=True)
        cv.vline(side_x0 + 8, 92, 105, C("coolwhite", 4))
        # Stainless ticket counter shelf
        cv.hline(side_x0 - 1, side_x0 + 18, 106, C("white", 6))
        cv.hline(side_x0 - 1, side_x0 + 18, 107, C("steel", 3))

        # Illuminated digital game poster board (stylized batter/pitcher diamond graphic, zero letters)
        px0 = side_x0 + 20
        cv.box(px0, 91, px0 + 9, 108, C("steel", 0), C("blue", 2))
        cv.rect(px0 + 1, 92, px0 + 8, 96, C("blue", 4))
        cv.rect(px0 + 1, 102, px0 + 8, 107, C("lawn", 3))
        cv.p(px0 + 4, 95, C("white", 6))
        cv.vline(px0 + 4, 96, 101, C("white", 6))
        cv.line(px0 + 4, 97, px0 + 7, 94, C("yellow", 4))

    # Granite plinth wall & plaza planters on flanks
    draw_ashlar_wall(cv, 6, 119, 45, 124, "stone", base_idx=4, course_h=3, block_w=8, seed=91)
    draw_ashlar_wall(cv, 82, 119, 121, 124, "stone", base_idx=3, course_h=3, block_w=8, seed=92)
    draw_shrub_planter(cv, 8, 116, w=9, pot_ramp="stone")
    draw_shrub_planter(cv, 109, 116, w=9, pot_ramp="stone")

    # Wide Central Ballpark Concourse Gate (dx=3..4 -> x=48..79, portal frame x=45..82, y=87..124)
    cv.box(45, 87, 82, 121, C("steel", 0), C("kuro", 1))
    # Illuminated gate marquee header
    cv.rect(46, 88, 81, 93, C("navy", 1))
    cv.hline(46, 81, 88, C("white", 6))
    cv.hline(46, 81, 93, C("yellow", 4))
    for lx in (50, 58, 66, 74):
        cv.hline(lx, lx + 2, 90, C("yellow", 5))

    # 4 Open Concourse Entry Lanes with Stainless Stadium Turnstiles (x=48..79)
    lane_xs = ((48, 54), (56, 62), (65, 71), (73, 79))
    for idx, (lx0, lx1) in enumerate(lane_xs):
        # Overhead concourse lighting & green outfield glimpse deep inside
        cv.rect(lx0, 94, lx1, 102, C("navy", 2))
        cv.hline(lx0 + 1, lx1 - 1, 95, C("yellow", 5))
        cv.rect(lx0, 103, lx1, 112, C("lawn", 2))
        # Stainless turnstile pods at threshold (y=110..120)
        cv.box(lx0, 111, lx0 + 2, 120, C("steel", 0), C("coolwhite", 4))
        cv.p(lx0 + 1, 112, C("green", 4))
        # Tripod turnstile bar
        cv.hline(lx0 + 3, lx1 - 1, 115, C("coolwhite", 5))
        cv.hline(lx0 + 3, lx1 - 1, 116, C("steel", 2))
    # Central structural pier between lanes 2 and 3
    cv.rect(63, 94, 64, 120, C("coolwhite", 4))

    # Broad granite stadium entrance steps & yellow tactile paving (x=45..82, y=121..125)
    cv.rect(45, 121, 82, 124, C("stone", 5))
    cv.hline(45, 82, 121, C("white", 6))
    draw_tactile_strip(cv, 48, 79, 124)

    return cv


# ============================================================================
# 5. mc-bld-kr-broadcast.png (112x160, 7x10 tiles)
#    Korean Broadcasting Center (방송국, Sangam/Yeouido style, entrance dx=3 -> x=48..63)
# ============================================================================

def _draw_satellite_dish(cv: Canvas, cx: int, cy: int, rx: int, ry: int, face_left: bool = True) -> None:
    """White parabolic rooftop satellite dish tilted skyward in 3/4 view."""
    # Steel tripod mount base on roof deck
    cv.rect(cx - 3, cy + ry - 1, cx + 3, cy + ry + 4, C("steel", 1))
    cv.vline(cx, cy + ry - 1, cy + ry + 4, C("steel", 4))
    cv.hline(cx - 4, cx + 4, cy + ry + 4, C("steel", 0))

    # Concave tilted parabolic bowl
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            dist = (dx * dx) / max(1.0, rx * rx) + (dy * dy) / max(1.0, ry * ry)
            if dist <= 1.08:
                if dist >= 0.86:
                    c = C("steel", 1 if dy > 0 else 4)
                else:
                    # Concave parabolic shading (inner rim shadow + bright specular bowl)
                    shade = dx * (-1 if face_left else 1) + dy
                    if shade < -2:
                        c = C("coolwhite", 3)
                    elif shade < 2:
                        c = C("white", 5)
                    else:
                        c = C("white", 6)
                cv.p(cx + dx, cy + dy, c)
    # Concentric dish rib subtle ring
    cv.p(cx, cy, C("coolwhite", 4))
    # Feed-horn struts & LNB receiver tip angled skyward
    fx = cx + (-3 if face_left else 3)
    fy = cy - 3
    cv.line(cx - 3, cy + 2, fx, fy, C("steel", 3))
    cv.line(cx + 3, cy + 1, fx, fy, C("coolwhite", 5))
    cv.rect(fx - 1, fy - 1, fx + 1, fy, C("white", 6))
    cv.p(fx, fy - 1, C("red", 4))


def make_broadcast() -> Canvas:
    W, H = 112, 160
    cv = Canvas(W, H)

    # Bottom-right plaza contact shadow
    cv.rect(8, 157, 109, 159, C("pavement", 0))
    cv.rect(105, 42, 108, 158, C("pavement", 0))

    # --- 1) 3/4 Roof Deck (y=35..71, 37px deep = ~30% of building mass!) ---
    # Right 3/4 return wall extending full building height (x=101..106, y=38..156)
    cv.rect(101, 38, 105, 156, C("navy", 1))
    cv.vline(106, 39, 156, C("navy", 0))
    for fy in range(46, 154, 11):
        cv.hline(101, 105, fy, C("steel", 2))
        cv.hline(101, 105, fy + 1, C("navy", 0))

    # Roof deck outer aluminum parapet & technical grey membrane surface (x=6..101, y=35..70)
    cv.box(6, 35, 101, 70, C("steel", 0), C("pavement", 3))
    cv.hline(7, 100, 36, C("white", 6))
    cv.hline(7, 100, 37, C("coolwhite", 4))
    cv.vline(7, 36, 69, C("white", 6))
    cv.vline(8, 37, 69, C("coolwhite", 4))
    # Roof technical grid joints & cable trays
    for ry in range(42, 68, 6):
        cv.hline(9, 99, ry, C("pavement", 2))
    for rx in range(16, 98, 14):
        cv.vline(rx, 38, 67, C("pavement", 2))
    # Yellow rooftop safety walkway leading from penthouse to dishes & tower
    cv.rect(14, 59, 92, 61, C("pavement", 4))
    cv.hline(14, 92, 59, C("yellow", 3))

    # Rooftop HVAC chiller & elevator penthouse pod on rear-left (x=11..28, y=39..47)
    cv.bevel_box(11, 39, 28, 47, C("steel", 0), C("coolwhite", 3), C("white", 6), C("steel", 2))
    for cx_fan in (15, 23):
        cv.box(cx_fan - 2, 41, cx_fan + 2, 45, C("steel", 1), C("steel", 0))
        cv.p(cx_fan, 43, C("coolwhite", 4))

    # Front roof parapet coping separating 3/4 roof deck from studio facade (y=68..72)
    cv.hline(6, 101, 68, C("white", 6))
    cv.hline(6, 101, 69, C("coolwhite", 5))
    cv.hline(6, 101, 70, C("steel", 3))
    cv.hline(6, 101, 71, C("navy", 0))

    # --- 2) Red/White Steel Lattice Transmission Tower (송신탑, y=1..54, centered x=54..55) ---
    # Tower shadow on right roof deck
    for sy in range(44, 56):
        cv.hline(62, 74, sy, C("pavement", 1))

    # Concrete anchor pad on roof deck (x=45..64, y=49..56)
    cv.bevel_box(45, 49, 64, 56, C("steel", 0), C("concrete", 4), C("white", 6), C("concrete", 2))

    # Tapering red-and-white aviation-painted steel lattice tower (y=6..51)
    for y in range(6, 52):
        t = (y - 6) / 45.0
        half_w = 1 + int(round(t * 7.5))
        lx = 54 - half_w
        rx = 55 + half_w
        # Alternating red & white 6px aviation safety bands
        is_red_band = ((y - 6) // 6) % 2 == 0
        c_hi = C("red", 4) if is_red_band else C("white", 6)
        c_mid = C("red", 3) if is_red_band else C("coolwhite", 4)
        c_dark = C("red", 1) if is_red_band else C("steel", 1)

        cv.p(lx, y, c_dark)
        cv.p(lx + 1, y, c_hi)
        cv.p(rx - 1, y, c_mid)
        cv.p(rx, y, c_dark)

        # Horizontal ring girders & X-bracing
        if (y - 6) % 6 == 0:
            cv.hline(lx + 1, rx - 1, y, c_hi)
        else:
            span = max(1, rx - lx - 2)
            pos = (y - 6) % 6
            d1 = lx + 1 + (pos * span) // 6
            d2 = rx - 1 - (pos * span) // 6
            cv.p(d1, y, c_hi)
            cv.p(d2, y, c_mid)
            # Central coaxial waveguide spine
            if y >= 14:
                cv.p(54, y, c_mid)
                cv.p(55, y, c_dark)

    # Microwave relay drums mounted on upper tower (y=19..24)
    for mx0, mx1 in ((46, 49), (60, 63)):
        cv.box(mx0, 19, mx1, 24, C("steel", 0), C("white", 6))
        cv.p((mx0 + mx1) // 2, 21, C("red", 4))

    # Lightning spire & glowing crimson aviation beacon at top (y=1..6)
    cv.vline(54, 1, 5, C("white", 6))
    cv.vline(55, 2, 5, C("steel", 3))
    cv.rect(53, 3, 56, 5, C("red", 4))
    cv.p(54, 3, C("orange", 5))
    cv.p(54, 4, C("white", 6))

    # --- 3) Two White Parabolic Satellite Dishes on 3/4 Roof Deck ---
    _draw_satellite_dish(cv, cx=24, cy=54, rx=8, ry=6, face_left=True)
    _draw_satellite_dish(cv, cx=83, cy=51, rx=8, ry=6, face_left=False)

    # --- 4) Sleek Aluminum & Blue-Glass Studio Facade (y=72..156, x=6..101) ---
    cv.rect(6, 72, 101, 155, C("coolwhite", 4))
    cv.vline(6, 70, 156, C("navy", 0))
    cv.vline(101, 70, 156, C("navy", 0))
    # Brushed aluminum vertical structural fins
    for fx in (7, 8, 63, 64, 99, 100):
        cv.vline(fx, 72, 154, C("white", 6) if fx % 2 == 1 else C("coolwhite", 3))

    # Right Wing Multi-Story Blue-Glass Newsroom Curtain Wall (x=66..98, y=74..112)
    cv.box(66, 74, 98, 112, C("navy", 0))
    for y in range(75, 112):
        local_y = (y - 75) % 9
        for x in range(67, 98):
            if (x - 67) % 8 == 0:
                cv.p(x, y, C("coolwhite", 4))
            elif local_y == 0:
                cv.p(x, y, C("navy", 0))
            elif local_y == 1:
                cv.p(x, y, C("coolwhite", 3))
            else:
                diag = (x + y * 2) % 19
                if diag in (2, 3):
                    c = C("glass", 6)
                elif diag in (4, 5):
                    c = C("glass", 5)
                elif local_y == 4 and ((x // 8 + y // 9) % 3 == 0):
                    c = C("yellow", 5)
                else:
                    c = C("glass", 3 if local_y < 5 else 2)
                cv.p(x, y, c)
    # Diagonal architectural steel brace across atrium glass
    cv.line(68, 110, 96, 76, C("coolwhite", 5))

    # --- 5) Giant Colorful Media LED Wall Screen (x=10..61, y=74..112 — zero English!) ---
    cv.bevel_box(10, 74, 61, 112, C("kuro", 0), C("kuro", 1), C("coolwhite", 5), C("steel", 2))
    # Inner glowing HD LED screen (x=12..59, y=76..110)
    for y in range(76, 111):
        for x in range(12, 60):
            if y >= 107:
                # Classic broadcast color-bar test ribbon at bottom of LED wall
                seg = (x - 12) // 7
                bar_colors = [
                    C("white", 6),
                    C("yellow", 5),
                    C("glass", 6),
                    C("green", 4),
                    C("pink", 4),
                    C("red", 4),
                    C("blue", 4),
                ]
                cv.p(x, y, bar_colors[min(len(bar_colors) - 1, seg)])
            else:
                # Dynamic Korean media broadcast graphic: radiant stage sun + skyline + color wave
                dx_s = x - 28
                dy_s = y - 87
                d_sun = math.hypot(dx_s, dy_s)
                wave1 = 96 + int(round(4.0 * math.sin((x - 12) * 0.22)))
                wave2 = 101 + int(round(3.5 * math.cos((x - 12) * 0.18)))
                if d_sun <= 5.5:
                    c = C("white", 6) if d_sun <= 2.5 else C("yellow", 5)
                elif d_sun <= 8.5 and ((dx_s + dy_s) % 2 == 0):
                    c = C("orange", 4)
                elif y >= wave2:
                    c = C("pink", 4 if (x + y) % 2 == 0 else 3)
                elif y >= wave1:
                    c = C("teal", 4 if y == wave1 else 5)
                elif y >= 91 and ((x - 12) % 9 in (2, 3, 4, 5)) and y >= 91 + ((x * 7) % 4):
                    # Stylized city skyline silhouette
                    c = C("navy", 2)
                else:
                    c = C("blue", 5 if y < 83 else (4 if y < 92 else 3))
                cv.p(x, y, c)

    # --- 6) Hangul 방송국 Signband (y=114..130, x=9..98) ---
    cv.bevel_box(9, 114, 98, 130, C("navy", 0), C("navy", 1), C("coolwhite", 5), C("blue", 3))
    cv.hline(11, 96, 128, C("blue", 4))

    # RGB Broadcast Camera-Lens / Tri-Color Wave Emblem (x=15..29, y=117..127 — zero ASCII)
    cv.rect(15, 118, 18, 126, C("red", 4))
    cv.vline(15, 118, 126, C("red", 5))
    cv.rect(20, 117, 23, 126, C("green", 4))
    cv.vline(20, 117, 126, C("green", 5))
    cv.rect(25, 119, 28, 126, C("blue", 4))
    cv.vline(25, 119, 126, C("blue", 5))
    cv.p(21, 121, C("white", 6))

    # Crisp Illuminated Hangul: 방송국 (x=37..70, y=117..127)
    cv.text_hangul(
        37,
        117,
        [G_BANG_11, G_SONG_11, G_GUK_11],
        C("white", 6),
        C("navy", 0),
        gap=2,
    )

    # Broadcast signal equalizer bars on right (x=78..92, y=118..126)
    for bx, bh, bramp in ((78, 5, "glass"), (82, 8, "teal"), (86, 6, "blue"), (90, 9, "glass")):
        cv.rect(bx, 127 - bh, bx + 2, 126, C(bramp, 5))

    # --- 7) Ground-Floor Open-Studio Windows & Central Glass Entrance at dx=3 (x=48..63) ---
    draw_ashlar_wall(cv, 9, 131, 98, 155, "coolwhite", base_idx=3, course_h=6, block_w=10, seed=82)

    # Flanking street-level open radio/TV studio windows (left x=11..40, right x=71..96)
    for wx0, wx1 in ((11, 40), (71, 96)):
        cv.box(wx0, 135, wx1, 151, C("steel", 0))
        draw_glass_pane(cv, wx0 + 1, 136, wx1 - 1, 150, seed=wx0, warm_lit=True)
        # Studio desk & warm ON-STAGE lighting strip inside window
        cv.hline(wx0 + 3, wx1 - 3, 138, C("yellow", 5))
        cv.rect(wx0 + 5, 146, wx1 - 5, 149, C("red", 3) if wx0 == 11 else C("blue", 3))
        cv.vline((wx0 + wx1) // 2, 136, 150, C("coolwhite", 4))

    draw_shrub_planter(cv, 8, 148, w=7, pot_ramp="concrete")
    draw_shrub_planter(cv, 93, 148, w=7, pot_ramp="concrete")

    # Central Glass Entrance Portal squarely spanning dx=3 (x=48..63, canopy x=42..69, y=132..157)
    cv.bevel_box(42, 132, 69, 136, C("navy", 0), C("coolwhite", 4), C("white", 6), C("glass", 5))
    cv.hline(43, 68, 137, C("navy", 0))
    for lx in (46, 52, 59, 65):
        cv.hline(lx, lx + 1, 136, C("yellow", 5))

    # Glass lobby portal frame (x=45..66, y=138..154; central doors x=48..63)
    cv.box(45, 138, 66, 154, C("steel", 0), C("steel", 2))
    for dx0, dx1 in ((47, 55), (56, 64)):
        cv.box(dx0, 139, dx1, 153, C("coolwhite", 4))
        draw_glass_pane(cv, dx0 + 1, 140, dx1 - 1, 152, seed=dx0, warm_lit=True)
        cv.hline(dx0 + 1, dx1 - 1, 147, C("coolwhite", 5))
    cv.vline(55, 139, 153, C("white", 6))

    # Granite forecourt steps & yellow tactile strip (x=44..67, y=154..157)
    cv.rect(44, 154, 67, 156, C("concrete", 5))
    cv.hline(44, 67, 154, C("white", 6))
    draw_tactile_strip(cv, 47, 64, 156)

    return cv


# ============================================================================
# 6. mc-bld-kr-convention.png (128x128, 8x8 tiles)
#    Korean Convention & Exhibition Center (전시컨벤션, COEX/BEXCO wave-glass, dx=3..4)
# ============================================================================

def make_convention() -> Canvas:
    W, H = 128, 128
    cv = Canvas(W, H)

    # Bottom-right plaza contact shadow
    cv.rect(7, 125, 126, 127, C("pavement", 0))
    cv.rect(121, 46, 125, 126, C("pavement", 0))

    # --- 1) Sweeping 3/4 Silver Space-Frame Skylight Wave Roof (y=5..47, ~34% height!) ---
    def wave_back(x: int) -> int:
        # BEXCO/COEX twin seagull-wave roof crest
        w = math.cos((x - 63.5) * math.pi / 34.0)
        arch = ((x - 63.5) / 60.0) ** 2
        return int(round(8 - 3.0 * w + 5.0 * arch))

    def wave_front(x: int) -> int:
        w = math.cos((x - 63.5) * math.pi / 34.0)
        arch = ((x - 63.5) / 60.0) ** 2
        return int(round(42 - 3.0 * w + 4.0 * arch))

    for x in range(4, 120):
        yt = wave_back(x)
        yb = wave_front(x)
        cv.p(x, yt, C("steel", 0))
        cv.p(x, yt + 1, C("white", 6))
        cv.p(x, yt + 2, C("coolwhite", 4))

        for y in range(yt + 3, yb - 2):
            rel = (y - yt) / max(1.0, yb - yt)
            # Space-frame diagrid truss ribs across curved 3/4 roof
            d_plus = (x + y) % 10 == 0
            d_minus = (x - y) % 10 == 0
            in_skylight = (18 <= x <= 106) and (0.20 <= rel <= 0.78)

            if x in (4, 119):
                c = C("steel", 0)
            elif d_plus or d_minus:
                c = C("white", 6) if (x < 75 and d_plus) else C("coolwhite", 4 if x < 95 else 3)
            elif in_skylight:
                # Curved glass skylight bays reflecting sky
                spec = (x + y * 2) % 17
                if spec in (2, 3, 4):
                    c = C("glass", 6)
                elif spec in (5, 6):
                    c = C("glass", 5)
                elif x < 64:
                    c = C("glass", 4 if rel < 0.5 else 3)
                else:
                    c = C("tile", 4 if rel < 0.5 else 3)
            else:
                # Brushed titanium-silver solid wing deck
                if x < 55:
                    c = C("coolwhite", 5 if (y % 4 != 0) else 4)
                elif x < 95:
                    c = C("coolwhite", 4 if (y % 4 != 0) else 3)
                else:
                    c = C("steel", 4 if (y % 4 != 0) else 3)
            cv.p(x, y, c)

        # Sweeping silver wave eaves bullnose + blue LED cove + deep soffit shadow
        cv.p(x, yb - 2, C("white", 6))
        cv.p(x, yb - 1, C("coolwhite", 4))
        cv.p(x, yb, C("glass", 5 if x < 95 else 4))
        cv.p(x, yb + 1, C("steel", 1))
        cv.p(x, yb + 2, C("navy", 0))

    # 3/4 Right Roof Gable Return & Space-Frame Edge (x=119..124, y=13..46)
    for y in range(13, 46):
        rx_max = min(124, 119 + (y - 11) // 5)
        for x in range(119, rx_max):
            cv.p(x, y, C("steel", 2 if (x + y) % 3 else 1))
        cv.p(rx_max, y, C("steel", 0))

    # Central Raised Skylight Ventilation Spine along Roof Ridge (x=42..85, y=7..14)
    for x in range(42, 86):
        ry = wave_back(x) + 2
        cv.p(x, ry, C("white", 6))
        cv.p(x, ry + 1, C("glass", 5 if x % 3 != 0 else 3))
        cv.p(x, ry + 2, C("steel", 2))

    # --- 2) Diagonal Faceted Glass Curtain Wall (COEX/BEXCO style, y=42..101) ---
    # Right 3/4 faceted curtain-wall return (x=118..123, y=45..123)
    for y in range(45, 124):
        for x in range(118, 123):
            if x == 122:
                cv.p(x, y, C("navy", 0))
            elif (y - 45) % 9 == 0:
                cv.p(x, y, C("steel", 2))
            else:
                cv.p(x, y, C("navy", 1 if (x + y) % 4 else 2))

    # Main front diagonal diamond-grid curtain wall (x=6..117, y=42..100)
    for y in range(42, 101):
        for x in range(6, 118):
            yb_roof = wave_front(x) + 2
            if y <= yb_roof:
                continue
            if x in (6, 117):
                cv.p(x, y, C("navy", 0))
                continue

            # Diagonal faceted aluminum diagrid mullions (diamond pitch = 12px)
            u = (x + y) % 12
            v = (x - y) % 12
            if u == 0 or v == 0:
                cv.p(x, y, C("white", 6) if (u == 0 and x < 80) else C("coolwhite", 4))
            elif y % 12 == 0:
                cv.p(x, y, C("steel", 2))
            else:
                # 3D-shaded triangular glass facets + warm interior exhibition hall glow
                in_upper_tri = (u + v) < 12
                if y >= 86 and ((x // 12 + y // 6) % 3 == 0):
                    c = C("yellow", 4 if in_upper_tri else 5)
                elif in_upper_tri:
                    if (x + y * 2) % 23 < 5:
                        c = C("glass", 6)
                    else:
                        c = C("glass", 5 if x < 72 else 4)
                else:
                    c = C("blue", 4 if x < 64 else 3) if (x // 12) % 2 == 0 else C("glass", 2)
                cv.p(x, y, c)

    # Exposed V-shaped tubular steel roof-support struts along upper concourse (y=42..54)
    for sx in (16, 40, 64, 88, 110):
        yb = wave_front(sx) + 1
        cv.line(sx - 5, yb, sx, yb + 9, C("white", 6))
        cv.line(sx + 5, yb, sx, yb + 9, C("coolwhite", 3))
        cv.p(sx, yb + 9, C("steel", 1))

    # --- 3) Colorful Vertical Festival Banners (박람회 현수막, y=56..86) ---
    banner_specs = [
        (11, "red", "yellow"),
        (20, "blue", "white"),
        (100, "teal", "white"),
        (109, "orange", "yellow"),
    ]
    for bx, bramp, aramp in banner_specs:
        # Steel outrigger bars top & bottom
        cv.hline(bx - 1, bx + 6, 56, C("coolwhite", 5))
        cv.box(bx, 57, bx + 5, 84, C(bramp, 1), C(bramp, 4))
        cv.vline(bx + 1, 58, 82, C(bramp, 5))
        # Crisp geometric exhibition emblem inside vertical banner (zero ASCII)
        cv.rect(bx + 2, 62, bx + 3, 65, C(aramp, 5))
        cv.hline(bx + 1, bx + 4, 63, C(aramp, 5))
        cv.vline(bx + 2, 69, 77, C("white", 6))
        cv.p(bx + 3, 73, C(aramp, 5))
        # Swallowtail bottom cutout
        cv.p(bx + 2, 84, C("glass", 3))
        cv.p(bx + 3, 84, C("glass", 3))

    # --- 4) Hangul 전시장 Fascia (x=34..93, y=82..98) ---
    cv.bevel_box(34, 82, 93, 98, C("navy", 0), C("navy", 1), C("white", 6), C("blue", 3))
    cv.hline(36, 91, 96, C("glass", 5))

    # Faceted Crystal-Prism Convention Emblem on left (x=39..47, y=85..94 — zero ASCII)
    for dy in range(-4, 5):
        hw = 4 - abs(dy)
        for dx in range(-hw, hw + 1):
            if dx < 0 and dy <= 0:
                c = C("white", 6)
            elif dx <= 0:
                c = C("glass", 5)
            elif dy < 0:
                c = C("teal", 4)
            else:
                c = C("blue", 4)
            cv.p(43 + dx, 89 + dy, c)

    # Crisp Illuminated Hangul: 전시장 (x=52..86, y=84..94)
    cv.text_hangul(
        52,
        84,
        [G_JEON_11, G_SI_11, G_JANG_11],
        C("white", 6),
        C("navy", 0),
        gap=2,
    )

    # --- 5) Ground-Floor Concourse Foyer & Wide Central Doors at dx=3..4 (x=48..79) ---
    draw_ashlar_wall(cv, 6, 100, 117, 123, "coolwhite", base_idx=4, course_h=5, block_w=10, seed=105)
    cv.vline(6, 100, 124, C("steel", 0))
    cv.vline(117, 100, 124, C("steel", 0))

    # Flanking glazed exhibition hall lobby windows & digital info kiosks
    for wx0, wx1, kx in ((10, 32, 35), (95, 114, 87)):
        cv.box(wx0, 103, wx1, 119, C("steel", 0))
        draw_glass_pane(cv, wx0 + 1, 104, wx1 - 1, 118, seed=wx0, warm_lit=True)
        cv.vline((wx0 + wx1) // 2, 104, 118, C("coolwhite", 5))
        # Sleek exhibition digital directory kiosk
        cv.bevel_box(kx, 106, kx + 5, 120, C("navy", 0), C("steel", 3), C("white", 6), C("steel", 1))
        cv.rect(kx + 1, 108, kx + 4, 114, C("glass", 5))
        cv.hline(kx + 1, kx + 4, 109, C("yellow", 4))

    draw_shrub_planter(cv, 8, 116, w=8, pot_ramp="concrete")
    draw_shrub_planter(cv, 109, 116, w=8, pot_ramp="concrete")

    # Wide Cantilevered Glass & Titanium Concourse Canopy (x=41..86, y=99..103)
    cv.bevel_box(41, 99, 86, 103, C("steel", 0), C("coolwhite", 5), C("white", 6), C("glass", 5))
    cv.hline(42, 85, 104, C("navy", 0))
    for lx in (45, 53, 61, 69, 77, 82):
        cv.hline(lx, lx + 1, 103, C("yellow", 5))

    # Grand 4-Bay Concourse Doors squarely spanning dx=3..4 (x=48..79, frame x=45..82, y=105..121)
    cv.box(45, 105, 82, 121, C("steel", 0), C("steel", 2))
    door_bays = ((47, 54), (55, 63), (64, 72), (73, 80))
    for idx, (dx0, dx1) in enumerate(door_bays):
        cv.box(dx0, 106, dx1, 120, C("coolwhite", 4))
        draw_glass_pane(cv, dx0 + 1, 107, dx1 - 1, 119, seed=70 + idx, warm_lit=True)
        # Brass/stainless horizontal push-bar
        cv.hline(dx0 + 1, dx1 - 1, 114, C("yellow", 4))
    cv.vline(63, 106, 120, C("white", 6))

    # Broad granite concourse steps + central crimson VIP welcome runner (x=44..83, y=121..125)
    cv.rect(44, 121, 83, 124, C("concrete", 5))
    cv.hline(44, 83, 121, C("white", 6))
    # Red exhibition carpet runner centered at x=58..69
    cv.rect(58, 121, 69, 124, C("red", 3))
    cv.vline(58, 121, 124, C("yellow", 4))
    cv.vline(69, 121, 124, C("yellow", 4))
    draw_tactile_strip(cv, 46, 56, 124)
    draw_tactile_strip(cv, 71, 81, 124)

    return cv


# ============================================================================
# Batch Generation & Strict Palette / Binary-Alpha / Pure-Black Verification
# ============================================================================

BUILDERS = [
    ("mc-bld-kr-clocktower.png", make_clocktower),
    ("mc-bld-kr-palacegate.png", make_palacegate),
    ("mc-bld-kr-bridgepylon.png", make_bridgepylon),
    ("mc-bld-kr-ballpark.png", make_ballpark),
    ("mc-bld-kr-broadcast.png", make_broadcast),
    ("mc-bld-kr-convention.png", make_convention),
]


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    passed = 0
    for filename, fn in BUILDERS:
        out_path = OUT_DIR / filename
        cv = fn()
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        if rep.ok:
            passed += 1
        print(
            f"[{status}] {filename:26s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} sha={rep.pixel_sha256}"
        )
    print(f"Summary: {passed}/{len(BUILDERS)} PASS")
    return 0 if passed == len(BUILDERS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
