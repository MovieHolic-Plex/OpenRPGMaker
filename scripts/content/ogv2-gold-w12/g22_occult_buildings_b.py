#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G22) — Occult-Zombie Quarantine & Shrine Structures B + KO Sign Overlays.

Generates 4 Gold Standard 3/4 pixel-art base structures (100% language-universal pictograms +
Geneva-compliant emerald medical crosses) plus 2 modular Korean `sign_overlay` plates,
strictly locked to `palettes/occult-zombie.json` (`pv=0, av=0, pure_black=0`):
  1. oz-bld-military-checkpoint.png     (112x80, 7x5) — Quarantine Checkpoint Gatehouse (Biohazard + Stop Shield; signSlot dx=2,dy=1,4x1)
  2. oz-bld-subway-shelter-entrance.png (80x80,  5x5) — Metro Civil-Defense Shelter (Shelter Shield + Metro Train + Arrow; signSlot dx=1,dy=2,4x1)
  3. oz-bld-decon-medical-tent.png      (96x80,  6x5) — Hazmat Decontamination Air-Tent (Emerald Cross + Decon Shower Droplets; zero text)
  4. oz-bld-sealed-ancestral-祠.png     (80x80,  5x5) — Cursed Mountain Ancestral Shrine (`봉인된 산속 폐사당`)
  5. oz-sign-ko-checkpoint.png          (64x16,  4x1) — Modular Korean Sign Overlay (`방역검문소`)
  6. oz-sign-ko-subway-shelter.png      (64x16,  4x1) — Modular Korean Sign Overlay (`지하대피소`)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-w12" / "_stage_g22"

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
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        self.rect(x, y0, x, y1, c)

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
        outer: Color,
        hi_tl: Color,
        sh_br: Color,
        fill: Color | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill)
        self.box(x0, y0, x1, y1, outer)
        if x1 - x0 >= 2 and y1 - y0 >= 2:
            self.hline(x0 + 1, x1 - 1, y0 + 1, hi_tl)
            self.vline(x0 + 1, y0 + 1, y1 - 1, hi_tl)
            self.hline(x0 + 1, x1 - 1, y1 - 1, sh_br)
            self.vline(x1 - 1, y0 + 2, y1 - 1, sh_br)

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

    def disc(self, cx: int, cy: int, r: float, c: Color) -> None:
        ri = int(math.ceil(r))
        r2 = r * r
        for dy in range(-ri, ri + 1):
            for dx in range(-ri, ri + 1):
                if dx * dx + dy * dy <= r2:
                    self.p(cx + dx, cy + dy, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path, format="PNG")


# ==============================================================================
# Crisp Hand-Tuned Pixel Hangul Glyph Bitmaps (9w x 12h & 9w x 11h)
# ==============================================================================
HANGUL_GLYPHS_12: dict[str, tuple[str, ...]] = {
    # 통 (ㅌ + ㅗ + ㅇ, zero touching strokes, hollow ㅇ counter)
    "통": (
        ".######..",
        ".#.......",
        ".#####...",
        ".#.......",
        ".######..",
        ".........",
        "....#....",
        "#########",
        ".........",
        "..#####..",
        ".#.....#.",
        "..#####..",
    ),
    # 제 (ㅈ + ㅔ, clean 1px gap between inner and outer vertical stems)
    "제": (
        "......#.#",
        "#####.#.#",
        "..#...#.#",
        "..#...#.#",
        "..#..##.#",
        ".#.#.##.#",
        ".#.#..#.#",
        "#...#.#.#",
        "#...#.#.#",
        "#...#.#.#",
        "......#.#",
        "......#.#",
    ),
    # 구 (ㄱ + ㅜ)
    "구": (
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
        "......#..",
        ".........",
        "#########",
        "....#....",
        "....#....",
        "....#....",
        "....#....",
        "....#....",
    ),
    # 역 (ㅇ + ㅕ + ㄱ, hollow ㅇ, separated double ticks, clean 받침 ㄱ)
    "역": (
        "........#",
        ".###....#",
        "#...#.###",
        "#...#...#",
        "#...#.###",
        ".###....#",
        "........#",
        ".........",
        ".########",
        "........#",
        "........#",
        "........#",
    ),
    # 방 (ㅂ + ㅏ + ㅇ, hollow ㅂ and hollow ㅇ)
    "방": (
        "#...#.#..",
        "#...#.#..",
        "#...#.#..",
        "#####.###",
        "#...#.#..",
        "#...#.#..",
        "#####.#..",
        ".........",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ),
    # 소 (ㅅ + ㅗ, aligned to 12h baseline)
    "소": (
        "....#....",
        "....#....",
        "...#.#...",
        "..#...#..",
        ".#.....#.",
        "#.......#",
        ".........",
        "....#....",
        "....#....",
        "....#....",
        "#########",
        ".........",
    ),
}

HANGUL_GLYPHS_11: dict[str, tuple[str, ...]] = {
    # 대 (ㄷ + ㅐ)
    "대": (
        ".....#..#",
        "####.#..#",
        "#....#..#",
        "#....#..#",
        "#....#..#",
        "#....####",
        "#....#..#",
        "#....#..#",
        "#....#..#",
        "####.#..#",
        ".....#..#",
    ),
    # 피 (ㅍ + ㅣ, hollow twin pillars)
    "피": (
        "........#",
        "######..#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        "######..#",
        "........#",
    ),
    # 소 (ㅅ + ㅗ, 11h baseline matching 대/피)
    "소": (
        "....#....",
        "...#.#...",
        "...#.#...",
        "..#...#..",
        ".#.....#.",
        "#.......#",
        ".........",
        "....#....",
        "....#....",
        "#########",
        ".........",
    ),
}


HANGUL_GLYPHS_10: dict[str, tuple[str, ...]] = {
    "방": (
        "#...#.#..",
        "#...#.#..",
        "#####.###",
        "#...#.#..",
        "#####.#..",
        ".........",
        "..#####..",
        ".#.....#.",
        ".#.....#.",
        "..#####..",
    ),
    "역": (
        ".###....#",
        "#...#.###",
        "#...#...#",
        "#...#.###",
        ".###....#",
        ".........",
        ".#######.",
        ".......#.",
        ".......#.",
        ".......#.",
    ),
    "검": (
        "#####...#",
        "....#...#",
        "....#.###",
        "...#....#",
        ".##.....#",
        ".........",
        ".#######.",
        ".#.....#.",
        ".#.....#.",
        ".#######.",
    ),
    "문": (
        ".#######.",
        ".#.....#.",
        ".#######.",
        ".........",
        "#########",
        "....#....",
        "....#....",
        ".#.......",
        ".#.......",
        ".#######.",
    ),
    "소": (
        "....#....",
        "...#.#...",
        "..#...#..",
        ".#.....#.",
        "#.......#",
        ".........",
        "....#....",
        "....#....",
        "#########",
        ".........",
    ),
    "지": (
        "........#",
        "######..#",
        "...#....#",
        "..#.#...#",
        "..#.#...#",
        ".#...#..#",
        ".#...#..#",
        "#.....#.#",
        "#.....#.#",
        "........#",
    ),
    "하": (
        "..##..#..",
        "#####.#..",
        "......#..",
        ".###..###",
        "#...#.#..",
        "#...#.#..",
        "#...#.#..",
        ".###..#..",
        "......#..",
        "......#..",
    ),
    "대": (
        ".....#..#",
        "####.#..#",
        "#....#..#",
        "#....#..#",
        "#....####",
        "#....#..#",
        "#....#..#",
        "#....#..#",
        "####.#..#",
        ".....#..#",
    ),
    "피": (
        "........#",
        "######..#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        ".#..#...#",
        "######..#",
        "........#",
    ),
}


def draw_hangul(
    cv: Canvas,
    text: str,
    x: int,
    y: int,
    fg: Color,
    shadow: Color | None = None,
    *,
    height: int = 12,
    spacing: int = 1,
) -> int:
    """Render crisp pixel Hangul syllables with optional 1px bottom-right shadow."""
    table = HANGUL_GLYPHS_10 if height == 10 else (HANGUL_GLYPHS_12 if height == 12 else HANGUL_GLYPHS_11)
    cx = x
    for idx, ch in enumerate(text):
        rows = table[ch]
        gw = len(rows[0])
        if shadow is not None:
            for ry, line in enumerate(rows):
                for rx, bit in enumerate(line):
                    if bit == "#":
                        cv.p(cx + rx + 1, y + ry + 1, shadow)
        for ry, line in enumerate(rows):
            for rx, bit in enumerate(line):
                if bit == "#":
                    cv.p(cx + rx, y + ry, fg)
        cx += gw + (spacing if idx + 1 < len(text) else 0)
    return cx - x


# ==============================================================================
# Shared Sculpted Micro-Detail Helpers (Sandbags, Hazard Stripes, Talismans, Shadow)
# ==============================================================================
def draw_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_core: int,
    *,
    outer_ramp: str = "asphalt",
    core_idx: int = 0,
    fringe_idx: int = 1,
) -> None:
    """2-tone ground contact shadow with tapered organic rounded ends (never a rectangular black bar)."""
    core = C(outer_ramp, core_idx)
    fringe = C(outer_ramp, fringe_idx)
    cv.hline(x0 + 2, x1 - 2, y_core - 1, fringe)
    cv.hline(x0 + 1, x1 - 1, y_core, core)
    cv.hline(x0, x0, y_core, fringe)
    cv.hline(x1, x1, y_core, fringe)
    cv.hline(x0 + 2, x1 - 2, y_core + 1, core)
    cv.p(x0 + 1, y_core + 1, fringe)
    cv.p(x1 - 1, y_core + 1, fringe)
    cv.hline(x0 + 4, x1 - 4, y_core + 2, fringe)


def draw_sandbag_sack(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    top_exposed: bool = False,
    seed: int = 0,
) -> None:
    """Sculpt a single plump rounded burlap sandbag with tied neck, crease shadow, and 3/4 top surface."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    outline = C("straw", 0)
    sh_deep = C("earth", 0)
    sh_mid = C("straw", 1)
    body = C("straw", 2)
    lit = C("straw", 3)
    hi = C("straw", 4)
    crest = C("straw", 5)

    # Rounded pillow silhouette (clip 4 corners to avoid brick-box look)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            is_corner = (x in (x0, x1)) and (y in (y0, y1))
            if is_corner:
                continue
            on_edge = x in (x0, x1) or y in (y0, y1)
            if on_edge:
                cv.p(x, y, outline if y < y1 else sh_deep)
            else:
                rel_y = y - y0
                if top_exposed and rel_y == 1:
                    cv.p(x, y, crest if (x - x0) < (w - 3) else hi)
                elif rel_y == 1:
                    cv.p(x, y, hi)
                elif rel_y == h - 2:
                    cv.p(x, y, sh_mid)
                else:
                    n = _hnoise(x, y, seed)
                    cv.p(x, y, lit if (n & 3) == 0 else (C("earth", 2) if (n & 7) == 1 else body))

    # Burlap center pinch / seam fold + tied sack ear on one side
    mid_x = x0 + w // 2 + ((seed & 1) - 1)
    if y1 - y0 >= 3 and x1 - x0 >= 6:
        cv.p(mid_x, y0 + 2, sh_mid)
        if h >= 5:
            cv.p(mid_x + 1, y0 + 2, lit)
        # Tied twine neck on right or left
        tie_x = x1 - 1 if (seed & 2) == 0 else x0 + 1
        cv.p(tie_x, y0 + h // 2, C("earth", 1))


def draw_sandbag_wall(
    cv: Canvas,
    x0: int,
    x1: int,
    y_bottom: int,
    courses: int = 3,
    *,
    bag_w: int = 9,
    bag_h: int = 5,
    seed: int = 11,
) -> None:
    """Build an organic staggered multi-course 3/4 burlap sandbag barricade."""
    step_y = bag_h - 1
    # Draw from top-back course down to front-bottom course, or bottom-up?
    # In 3/4 top-down, upper courses sit slightly recessed (stepped back 1px) while their 3/4 top plane is visible!
    for c_idx in range(courses):
        # c_idx=0 is bottom course, c_idx=courses-1 is top course
        cy0 = y_bottom - bag_h + 1 - c_idx * step_y
        is_top = c_idx == courses - 1
        stagger = (bag_w // 2) if (c_idx % 2 == 1) else 0
        inset = 1 if is_top else 0
        sx = x0 + inset - stagger
        b_i = 0
        while sx < x1 - inset:
            bx0 = max(x0 + inset, sx)
            bx1 = min(x1 - inset, sx + bag_w - 1)
            cur_w = bx1 - bx0 + 1
            if cur_w >= 5:
                draw_sandbag_sack(
                    cv,
                    bx0,
                    cy0,
                    cur_w,
                    bag_h,
                    top_exposed=is_top,
                    seed=seed + c_idx * 31 + b_i * 7,
                )
            sx += bag_w - 1
            b_i += 1


def draw_hazard_stripes(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    period: int = 6,
    yellow_idx: int = 4,
    dark_ramp: str = "kuro",
    dark_idx: int = 1,
) -> None:
    """Fill a horizontal or rectangular band with crisp 45-degree yellow/black hazard chevrons."""
    yel = C("yellow", yellow_idx)
    yel_hi = C("yellow", min(5, yellow_idx + 1))
    drk = C(dark_ramp, dark_idx)
    half = period // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            phase = (x + y) % period
            if phase < half:
                cv.p(x, y, yel_hi if y == y0 else yel)
            else:
                cv.p(x, y, drk)


def draw_paper_talisman(
    cv: Canvas,
    x: int,
    y: int,
    w: int = 3,
    h: int = 5,
    *,
    tilted: int = 0,
    torn: bool = False,
    seed: int = 0,
) -> None:
    """Draw a Korean yellow/ochre occult talisman (`부적`) with cinnabar-red sigil pixels."""
    paper_main = C("yellow", 4)
    paper_hi = C("yellow", 5)
    paper_age = C("yellow", 3) if (seed & 1) == 0 else C("orange", 4)
    paper_edge = C("yellow", 1)
    ink_red = C("red", 3)
    ink_dark = C("red", 2)

    for ry in range(h):
        dx_shift = 0
        if tilted > 0 and ry >= h // 2:
            dx_shift = 1
        elif tilted < 0 and ry >= h // 2:
            dx_shift = -1
        for rx in range(w):
            if torn and ry == h - 1 and rx == (seed % w):
                continue
            px = x + rx + dx_shift
            py = y + ry
            if ry == 0 and rx == 0:
                col = paper_hi
            elif ry == h - 1:
                col = paper_age
            else:
                col = paper_main
            cv.p(px, py, col)
        # Subtle dark-ochre shadow right/bottom 1px where over dark wood
        sh_x = x + w + dx_shift
        if ry > 0 and cv.get(sh_x, y + ry) != TRANSPARENT:
            pass
    # Cinnabar red vertical occult sigil pattern down center of talisman
    mid = w // 2
    for ry in range(1, h - 1):
        dx_shift = (1 if tilted > 0 else (-1 if tilted < 0 else 0)) if ry >= h // 2 else 0
        px = x + mid + dx_shift
        py = y + ry
        if ry == 1:
            cv.p(px, py, ink_dark)
        elif (ry + seed) % 2 == 0:
            cv.p(px, py, ink_red)
            if w >= 4 and ry == 2:
                cv.p(px - 1, py, ink_red)
        else:
            cv.p(px, py, ink_dark if ry == h - 2 else paper_age)
    # Tiny top tack / blood-paste dot
    cv.p(x + mid, y, paper_edge if (seed & 3) == 0 else ink_dark)


# ==============================================================================
# 1. oz-bld-military-checkpoint.png (112x80, 7x5)
#    Korean Military Quarantine Checkpoint Gatehouse (`통제구역`, lane dx=3..4)
# ==============================================================================
def build_military_checkpoint() -> Canvas:
    cv = Canvas(112, 80)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Contact Shadows & Central 2-Tile Roadway (dx=3..4 -> x=48..79)
    # ------------------------------------------------------------------
    draw_contact_shadow(cv, 2, 47, 76, outer_ramp="asphalt", core_idx=0, fringe_idx=1)
    draw_contact_shadow(cv, 79, 109, 76, outer_ramp="asphalt", core_idx=0, fringe_idx=1)

    # Passable 2-tile central inspection lane (dx=3..4 -> x=48..79):
    # Keep upper/mid lane transparent so map road tiles show cleanly underneath the boom gate,
    # while grounding the lane threshold with side curb bolsters & a 3/4 yellow/black speed-bump sensor!
    cv.box(47, 58, 49, 75, C("concrete", 0), C("concrete", 3))
    cv.vline(48, 59, 74, C("yellow", 4))
    cv.box(78, 58, 80, 75, C("concrete", 0), C("concrete", 2))
    cv.vline(79, 59, 74, C("yellow", 3))

    # 3/4 Beveled Rubber & Steel Quarantine Speed-Bump / Vehicle Sensor Strip (x=49..78, y=71..75)
    cv.hline(49, 78, 71, C("kuro", 0))
    for x in range(49, 79):
        stripe_yel = ((x - 49) // 3) % 2 == 0
        cv.p(x, 72, C("yellow", 5) if stripe_yel else C("kuro", 2))
        cv.p(x, 73, C("yellow", 4) if stripe_yel else C("kuro", 1))
        cv.p(x, 74, C("yellow", 2) if stripe_yel else C("kuro", 0))
    cv.hline(49, 78, 75, C("asphalt", 0))
    cv.hline(51, 76, 76, C("asphalt", 1))
    # Embedded reflective cat-eye road studs along top edge of sensor strip
    for sx in (52, 58, 64, 70, 75):
        cv.p(sx, 71, C("coolwhite", 5))

    # Armored power/sensor cable conduit running from booth into boom pedestal along gantry
    cv.hline(45, 80, 20, C("kuro", 1))
    for cx in range(48, 80, 8):
        cv.p(cx, 20, C("steel", 4))

    # ------------------------------------------------------------------
    # B. Left Wing (dx=0..2, x=3..46): Olive-Drab Armored Guard Booth
    # ------------------------------------------------------------------
    # 1) 3/4 Sloped Corrugated Steel & Olive-Drab Roof Plane (y=12..30, 19px deep!)
    for y in range(12, 29):
        t = (y - 12) / 16.0
        lx = int(round(6 - 3 * t))
        rx = int(round(45 + 2 * t))
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                cv.p(x, y, C("midori", 0))
            elif y == 12:
                cv.p(x, y, C("midori", 0))
            elif y == 13:
                cv.p(x, y, C("steel", 5) if (x % 3 != 0) else C("steel", 3))
            else:
                rib = (x - 4) % 4
                if rib == 0:
                    col = C("midori", 2) if y > 20 else C("midori", 3)
                elif rib == 1:
                    col = C("midori", 5) if y < 19 else C("midori", 4)
                elif rib == 2:
                    col = C("moss", 3) if y < 22 else C("midori", 3)
                else:
                    col = C("midori", 1)
                cv.p(x, y, col)

    # Armored roof front fascia / drip eave overhang (y=28..31, x=3..47)
    cv.hline(3, 47, 28, C("moss", 4))
    cv.hline(3, 47, 29, C("midori", 3))
    cv.hline(3, 47, 30, C("midori", 1))
    cv.hline(4, 46, 31, C("midori", 0))
    cv.vline(3, 28, 30, C("midori", 0))
    cv.vline(47, 28, 30, C("midori", 0))
    # Fascia bolts along armored roof brow
    for bx in range(6, 46, 5):
        cv.p(bx, 29, C("steel", 5))

    # Organic Olive/Woodland Camouflage Netting draped over upper-left roof (x=5..24, y=14..27)
    camo_blobs = [
        (8, 16, 3.2, "foliage", 2),
        (13, 17, 3.6, "moss", 2),
        (18, 16, 2.8, "earth", 1),
        (10, 20, 3.5, "midori", 2),
        (16, 21, 3.2, "foliage", 3),
        (7, 23, 2.8, "moss", 3),
        (13, 24, 3.0, "foliage", 1),
        (20, 20, 2.5, "moss", 1),
    ]
    for cx, cy, rad, ramp, idx in camo_blobs:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= rad * rad:
                    px, py = cx + dx, cy + dy
                    if 5 <= px <= 25 and 14 <= py <= 29:
                        n = _hnoise(px, py, 99)
                        if (n & 3) != 0:
                            tone = idx + 1 if (dx + dy < 0 and (n & 1)) else idx
                            cv.p(px, py, C(ramp, tone))
    # Netting cord highlights & fringe hanging 2px over roof lip
    for nx in (7, 9, 12, 14, 17):
        cv.p(nx, 30, C("foliage", 1))
        if nx in (9, 14):
            cv.p(nx, 31, C("moss", 2))

    # Rooftop Whip Radio Antenna (x=9..12, y=1..14)
    cv.rect(9, 12, 12, 14, C("steel", 1))
    cv.p(10, 12, C("steel", 4))
    cv.vline(10, 3, 11, C("steel", 4))
    cv.p(10, 6, C("steel", 2))
    cv.p(10, 9, C("steel", 5))
    cv.p(10, 1, C("red", 5))
    cv.p(10, 2, C("red", 3))

    # Rooftop Tactical Comms / HVAC Unit (x=16..27, y=7..15)
    cv.bevel_box(16, 7, 27, 15, C("steel", 0), C("steel", 5), C("steel", 2), C("steel", 3))
    cv.hline(17, 26, 8, C("steel", 5))  # 3/4 top lid
    cv.hline(17, 26, 9, C("steel", 4))
    cv.hline(17, 26, 10, C("steel", 1))  # lid seam
    for gx in range(18, 25, 2):
        cv.vline(gx, 11, 13, C("steel", 1))
    cv.p(25, 12, C("green", 4))  # active comms status LED

    # Rooftop Red Rotating Quarantine Beacon (x=29..32, y=9..14)
    cv.rect(29, 13, 32, 14, C("steel", 1))
    cv.rect(29, 10, 32, 12, C("red", 3))
    cv.p(30, 9, C("red", 4))
    cv.p(31, 9, C("red", 2))
    cv.p(30, 10, C("orange", 5))  # bright beacon glint

    # Rooftop Swivel High-Powered Searchlight aimed right toward lane (x=34..44, y=4..15)
    # Mounting yoke & pedestal
    cv.vline(37, 12, 15, C("steel", 1))
    cv.vline(38, 12, 15, C("steel", 3))
    cv.hline(36, 40, 15, C("steel", 0))
    # Cylindrical barrel (x=34..41, y=5..11) + bright lens face on right (x=41..44, y=5..11)
    cv.box(34, 5, 43, 11, C("steel", 0), C("steel", 2))
    cv.hline(35, 41, 6, C("steel", 5))
    cv.hline(35, 41, 7, C("steel", 4))
    cv.hline(35, 41, 10, C("steel", 1))
    # Glowing parabolic searchlight lens facing right-front
    cv.rect(40, 6, 42, 10, C("yellow", 5))
    cv.vline(40, 6, 10, C("steel", 1))
    cv.rect(41, 7, 42, 9, C("white", 6))
    cv.p(42, 6, C("coolwhite", 5))
    cv.p(42, 10, C("yellow", 4))

    # 2) Armored Booth Walls, Bullet-Resistant Window & Riveted Door (y=32..62, x=4..46)
    cv.box(4, 32, 46, 62, C("midori", 0), C("midori", 2))
    for y in range(33, 62):
        for x in range(5, 46):
            seam = (x - 5) % 6 == 0
            if y == 33:
                cv.p(x, y, C("midori", 1))
            elif seam:
                cv.p(x, y, C("midori", 1))
            elif (x - 5) % 6 == 1:
                cv.p(x, y, C("midori", 3) if y < 50 else C("midori", 2))
            else:
                cv.p(x, y, C("moss", 2) if ((x + y) & 7) == 0 else C("midori", 2))

    # Heavy steel corner armor gusset plates (left x=4..6, right x=44..46)
    for gx in (5, 45):
        cv.vline(gx, 33, 60, C("steel", 2))
        for ry in range(35, 59, 6):
            cv.p(gx, ry, C("steel", 4))

    # Bullet-Resistant Tinted Observation Window (x=8..30, y=35..50)
    cv.bevel_box(8, 35, 30, 50, C("steel", 0), C("steel", 4), C("steel", 1), C("glass", 0))
    # Interior scene: glowing green thermal bio-scanner + guard helmet silhouette + warm desk lamp
    cv.rect(9, 36, 29, 49, C("glass", 0))
    cv.rect(10, 37, 28, 43, C("glass", 1))
    # Thermal radar monitor on left desk (x=10..16, y=42..47)
    cv.box(10, 42, 16, 47, C("steel", 1), C("teal", 2))
    cv.hline(11, 15, 43, C("green", 4))
    cv.p(12, 45, C("green", 5))
    cv.p(14, 44, C("teal", 5))
    # Helmeted soldier silhouette on watch (x=18..23, y=38..48)
    cv.rect(19, 39, 22, 42, C("midori", 2))
    cv.hline(18, 23, 41, C("midori", 1))  # Kevlar helmet brim
    cv.rect(18, 43, 23, 48, C("kuro", 1))
    cv.p(20, 42, C("kinari", 2))
    # Warm amber desk lamp & logbook on right (x=24..28, y=43..48)
    cv.p(26, 43, C("orange", 4))
    cv.hline(25, 27, 44, C("yellow", 5))
    cv.vline(27, 45, 47, C("steel", 3))
    cv.hline(24, 28, 48, C("wood", 3))
    # Vertical steel center mullion + diagonal bulletproof glass specular glints
    cv.vline(19, 36, 49, C("steel", 1))
    cv.line(11, 40, 14, 37, C("glass", 4))
    cv.p(12, 39, C("glass", 5))
    cv.line(22, 41, 26, 37, C("glass", 4))
    # Projecting steel window sill / gun-port shelf (y=50..51)
    cv.hline(7, 31, 50, C("steel", 4))
    cv.hline(7, 31, 51, C("steel", 1))

    # Wall-mounted red fire extinguisher & quarantine notice under window (x=8..29, y=53..59)
    cv.rect(9, 53, 11, 58, C("red", 3))
    cv.p(10, 52, C("steel", 4))
    cv.p(10, 55, C("white", 5))
    # Yellow quarantine warning placard on booth wall (x=15..22, y=53..57)
    cv.box(15, 53, 22, 57, C("yellow", 0), C("yellow", 4))
    cv.hline(17, 20, 55, C("kuro", 1))
    # Armored air louver vent (x=25..30, y=53..57)
    cv.box(25, 53, 30, 57, C("steel", 0), C("steel", 2))
    cv.hline(26, 29, 54, C("steel", 1))
    cv.hline(26, 29, 56, C("steel", 1))

    # Heavy Riveted Steel Security Door (x=33..43, y=35..60)
    cv.box(33, 35, 43, 60, C("steel", 0), C("midori", 3))
    cv.hline(34, 42, 36, C("moss", 4))
    cv.vline(34, 36, 59, C("midori", 4))
    cv.vline(42, 36, 59, C("midori", 1))
    # Wired-glass viewport window in door (x=36..40, y=38..44)
    cv.box(36, 38, 40, 44, C("steel", 0), C("glass", 2))
    cv.p(37, 39, C("glass", 5))
    cv.p(38, 41, C("glass", 4))
    # Door lever handle + lower armored kickplate
    cv.hline(35, 36, 48, C("steel", 5))
    cv.p(35, 49, C("steel", 1))
    cv.rect(34, 54, 42, 59, C("steel", 2))
    cv.hline(34, 42, 54, C("steel", 4))

    # ------------------------------------------------------------------
    # C. Central Portal (`signSlot` dx=2, dy=1, 4x1 -> x=32..95, y=16..31):
    #    3/4 Overhead Steel Gantry + Biohazard (`☣`) & Octagonal Stop/Shield + Boom Gate
    # ------------------------------------------------------------------
    # Right steel gantry column & diagonal gusset bracket anchoring x=80..95 portal
    cv.box(80, 31, 84, 66, C("steel", 0), C("steel", 2))
    cv.vline(81, 32, 65, C("steel", 4))
    cv.vline(83, 32, 65, C("steel", 1))
    cv.line(84, 35, 93, 31, C("steel", 3))
    cv.line(84, 36, 94, 31, C("steel", 0))
    # Armored sensor conduit running under gantry fascia from booth to right column
    cv.hline(47, 80, 32, C("kuro", 1))
    for cx_c in range(50, 79, 7):
        cv.p(cx_c, 32, C("steel", 4))

    # 3/4 Overhead Steel Gantry Truss Crown (`x=45..94, y=11..15`, sits cleanly right of searchlight x=34..43)
    cv.box(45, 11, 94, 15, C("steel", 0), C("steel", 3))
    cv.hline(46, 93, 12, C("steel", 5))
    cv.hline(46, 93, 13, C("steel", 4))
    for tx in range(48, 92, 6):
        cv.vline(tx, 13, 14, C("steel", 1))
        cv.p(tx + 1, 12, C("steel", 6))
    # Twin overhead down-lights above gantry signboard (`y=9..15`)
    for lx in (53, 77):
        cv.rect(lx, 9, lx + 3, 11, C("steel", 1))
        cv.hline(lx + 1, lx + 2, 11, C("yellow", 5))

    # 64x16 Modular Gantry Fascia Signboard (`x=32..95, y=16..31` = exact `signSlot` dx=2, dy=1, 4x1!)
    cv.box(32, 16, 95, 31, C("kuro", 0), C("kuro", 1))
    cv.hline(33, 94, 17, C("steel", 4))
    cv.hline(33, 94, 30, C("steel", 2))
    # Left (`x=33..37`) & Right (`x=90..94`) 45-degree yellow/black hazard chevron end-bars
    draw_hazard_stripes(cv, 33, 17, 37, 30, period=6, yellow_idx=4, dark_ramp="kuro", dark_idx=0)
    draw_hazard_stripes(cv, 90, 17, 94, 30, period=6, yellow_idx=4, dark_ramp="kuro", dark_idx=0)
    cv.vline(38, 17, 30, C("steel", 0))
    cv.vline(89, 17, 30, C("steel", 0))

    # (1) Left-Center Pictogram: Vivid Yellow Biohazard Trefoil (`☣`) Plaque (`x=40..52, y=18..29`)
    cv.bevel_box(40, 18, 52, 29, C("yellow", 0), C("yellow", 5), C("orange", 3), C("yellow", 4))
    b_ink = C("kuro", 0)
    # Crisp 3-ring Biohazard Trefoil centered at (46, 23..24)
    cv.hline(45, 47, 20, b_ink)
    cv.p(44, 21, b_ink)
    cv.p(48, 21, b_ink)
    cv.p(45, 22, b_ink)
    cv.p(47, 22, b_ink)
    cv.p(43, 24, b_ink)
    cv.p(45, 24, b_ink)
    cv.p(42, 25, b_ink)
    cv.hline(43, 44, 26, b_ink)
    cv.p(47, 24, b_ink)
    cv.p(49, 24, b_ink)
    cv.p(50, 25, b_ink)
    cv.hline(48, 49, 26, b_ink)
    cv.p(46, 23, C("orange", 3))

    # (2) Center Pictogram: Octagonal Crimson STOP / Quarantine Barrier Icon (`x=56..71, y=18..29`, zero text!)
    # Sculpted 12x12 beveled crimson octagon at x=58..69, y=18..29
    oct_spans = [
        (18, 61, 66),
        (19, 60, 67),
        (20, 59, 68),
        (21, 58, 69),
        (22, 58, 69),
        (23, 58, 69),
        (24, 58, 69),
        (25, 58, 69),
        (26, 58, 69),
        (27, 59, 68),
        (28, 60, 67),
        (29, 61, 66),
    ]
    for oy, ox0, ox1 in oct_spans:
        for ox in range(ox0, ox1 + 1):
            is_rim = oy in (18, 29) or ox in (ox0, ox1)
            is_inner_ring = (oy in (19, 28) and ox0 + 1 <= ox <= ox1 - 1) or (
                20 <= oy <= 27 and ox in (ox0 + 1, ox1 - 1)
            )
            if is_rim:
                cv.p(ox, oy, C("red", 1))
            elif is_inner_ring:
                cv.p(ox, oy, C("white", 6))
            else:
                cv.p(ox, oy, C("red", 4 if oy <= 22 else 3))
    # Crisp white horizontal STOP / NO-ENTRY barrier bar inside octagon (zero cross stem, zero text!)
    cv.rect(60, 23, 67, 24, C("white", 6))
    cv.hline(61, 66, 25, C("red", 1))

    # (3) Right-Center Pictogram: Tactical Emerald Quarantine Shield & Scanner Waves (`x=75..87, y=18..29`)
    cv.box(75, 18, 87, 29, C("steel", 2), C("navy", 1))
    # Emerald/teal quarantine crest shield centered at x=81, y=19..28
    shield_rows = [
        (20, 78, 84),
        (21, 78, 84),
        (22, 78, 84),
        (23, 78, 84),
        (24, 79, 83),
        (25, 79, 83),
        (26, 80, 82),
        (27, 81, 81),
    ]
    for sy_s, sx0_s, sx1_s in shield_rows:
        for sx_s in range(sx0_s, sx1_s + 1):
            edge = sx_s in (sx0_s, sx1_s) or sy_s == 20
            cv.p(sx_s, sy_s, C("teal", 5) if edge else C("green", 3))
    # Crisp white check/cross-star glint inside shield
    cv.vline(81, 22, 25, C("white", 6))
    cv.hline(79, 83, 23, C("white", 6))

    # Motorized Yellow-and-Black Boom Gate Pedestal Housing (x=78..86, y=44..69)
    cv.box(78, 44, 86, 69, C("yellow", 0), C("yellow", 3))
    # 3/4 top cap of motorized pedestal
    cv.hline(79, 85, 45, C("yellow", 5))
    cv.hline(79, 85, 46, C("yellow", 4))
    cv.hline(79, 85, 47, C("yellow", 1))
    cv.vline(79, 48, 68, C("yellow", 4))
    cv.vline(85, 48, 68, C("yellow", 2))
    # Hazard chevron band across lower pedestal + pivot hub bolt
    draw_hazard_stripes(cv, 79, 59, 85, 63, period=6, yellow_idx=4, dark_ramp="kuro", dark_idx=1)
    cv.disc(82, 50, 2.2, C("steel", 1))
    cv.p(82, 50, C("steel", 5))
    # Red status strobe atop boom pedestal (x=81..83, y=41..43)
    cv.rect(81, 41, 83, 43, C("red", 3))
    cv.p(82, 41, C("red", 5))

    # Yellow-and-Black Striped Boom Gate Arm extending across central lane (x=49..80, y=49..52)
    cv.hline(49, 80, 48, C("yellow", 0))
    draw_hazard_stripes(cv, 49, 49, 80, 51, period=6, yellow_idx=4, dark_ramp="kuro", dark_idx=1)
    cv.hline(49, 80, 52, C("kuro", 0))
    cv.vline(48, 49, 51, C("yellow", 0))
    # Red LED warning lights spaced along boom arm + circular red/white stop disc at center (x=61..66)
    for rx in (52, 57, 70, 75):
        cv.p(rx, 48, C("red", 4))
    cv.disc(63, 50, 3.2, C("red", 1))
    cv.disc(63, 50, 2.4, C("red", 3))
    cv.hline(62, 65, 50, C("white", 6))  # crisp white horizontal NO-ENTRY bar!

    # Left boom-rest catch post at edge of left bunker (x=47..49, y=48..62)
    cv.vline(47, 48, 62, C("yellow", 3))
    cv.vline(48, 48, 62, C("yellow", 1))
    cv.p(47, 48, C("yellow", 5))

    # ------------------------------------------------------------------
    # D. Right Wing (dx=5..6, x=85..109): Field Generator, Tripod Floodlight & Bio-Drum
    # ------------------------------------------------------------------
    # Telescoping Steel Tripod Halogen Floodlight Mast (x=96..106, y=20..45)
    cv.vline(101, 25, 45, C("steel", 4))
    cv.vline(102, 25, 45, C("steel", 2))
    cv.hline(98, 105, 25, C("steel", 3))
    # Twin halogen floodlamp heads facing left toward checkpoint lane
    for lx in (96, 102):
        cv.box(lx, 20, lx + 4, 24, C("steel", 0), C("steel", 3))
        cv.rect(lx + 1, 21, lx + 2, 23, C("yellow", 5))
        cv.p(lx + 1, 22, C("white", 6))

    # Olive-Drab Field Diesel Generator & Disinfectant Pump Unit (x=87..106, y=41..61)
    cv.bevel_box(87, 41, 106, 61, C("midori", 0), C("moss", 4), C("midori", 1), C("midori", 2))
    # 3/4 top lid of generator (y=42..46)
    cv.rect(88, 42, 105, 45, C("midori", 4))
    cv.hline(88, 105, 42, C("moss", 4))
    cv.hline(88, 105, 46, C("midori", 1))
    # Exhaust muffler stack on generator roof (x=90..92, y=36..41)
    cv.rect(90, 37, 92, 41, C("steel", 2))
    cv.p(91, 36, C("steel", 4))
    cv.vline(90, 37, 41, C("steel", 4))
    # Control dials & louver grille on generator front
    cv.box(89, 48, 96, 54, C("steel", 0), C("steel", 1))
    cv.p(91, 50, C("white", 5))
    cv.p(94, 50, C("white", 5))
    cv.p(91, 52, C("green", 4))
    cv.p(94, 52, C("red", 4))
    # Louvered engine bay on right (x=98..104, y=48..57)
    cv.box(98, 48, 104, 57, C("steel", 0), C("steel", 2))
    for ly in range(50, 57, 2):
        cv.hline(99, 103, ly, C("steel", 0))

    # Teal Bio-Disinfectant Drum tucked beside right sandbags (x=101..108, y=53..65)
    cv.box(101, 53, 108, 65, C("teal", 0), C("teal", 3))
    cv.hline(102, 107, 54, C("teal", 5))
    cv.vline(102, 55, 64, C("teal", 4))
    cv.vline(107, 55, 64, C("teal", 1))
    cv.hline(101, 108, 58, C("teal", 1))

    # Military Olive Ammo / Medical Test-Kit Supply Crate stacked on generator deck (x=94..100, y=36..41)
    cv.box(94, 36, 100, 41, C("midori", 0), C("moss", 2))
    cv.hline(95, 99, 37, C("moss", 4))
    cv.hline(95, 99, 38, C("midori", 3))
    cv.p(96, 39, C("yellow", 4))
    cv.p(98, 39, C("yellow", 4))

    # Handheld Disinfectant Wand & Coiled Hose mounted on right gantry pier (x=84..87, y=32..42)
    cv.vline(85, 33, 41, C("steel", 3))
    cv.p(85, 32, C("yellow", 4))
    cv.vline(86, 35, 42, C("teal", 3))
    cv.p(86, 38, C("teal", 5))

    # ------------------------------------------------------------------
    # E. Sculpted Organic Stacked Sandbag Walls & Reflective Traffic Cones
    # ------------------------------------------------------------------
    # Left sandbag breastwork (4 staggered courses, x=2..46, y=59..75)
    draw_sandbag_wall(cv, 2, 46, 75, courses=4, bag_w=9, bag_h=5, seed=21)
    # Right sandbag breastwork (4 staggered courses, x=83..109, y=59..75)
    draw_sandbag_wall(cv, 83, 109, 75, courses=4, bag_w=9, bag_h=5, seed=77)

    # Coiled Steel Concertina Razor-Wire Loops atop outer sandbag walls
    for wx0, wx1 in ((4, 24), (88, 106)):
        for cx in range(wx0, wx1, 4):
            cv.p(cx, 57, C("steel", 4))
            cv.p(cx + 1, 56, C("steel", 5))
            cv.p(cx + 2, 57, C("steel", 2))
            cv.p(cx + 3, 58, C("steel", 1))

    # Reflective Orange-and-White Quarantine Traffic Cones flanking central lane
    for cx, cy in ((45, 76), (79, 76)):
        # Base square
        cv.hline(cx - 2, cx + 3, cy, C("kuro", 0))
        cv.hline(cx - 2, cx + 3, cy - 1, C("orange", 2))
        # Tapered cone body
        cv.hline(cx - 1, cx + 2, cy - 2, C("orange", 4))
        cv.hline(cx - 1, cx + 2, cy - 3, C("white", 6))  # reflective collar
        cv.hline(cx, cx + 1, cy - 4, C("orange", 4))
        cv.hline(cx, cx + 1, cy - 5, C("white", 5))
        cv.p(cx, cy - 6, C("orange", 5))

    return cv


# ==============================================================================
# 2. oz-bld-subway-shelter-entrance.png (80x80, 5x5)
#    Korean Metro Civil-Defense Shelter Entrance (`대피소`)
# ==============================================================================
def build_subway_shelter_entrance() -> Canvas:
    cv = Canvas(80, 80)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Contact Shadow & Street Tactile Threshold Apron
    # ------------------------------------------------------------------
    draw_contact_shadow(cv, 3, 77, 76, outer_ramp="asphalt", core_idx=0, fringe_idx=1)

    # Concrete curb apron & tactile yellow braille warning blocks (`점자블록`) at stair mouth
    cv.rect(14, 71, 65, 75, C("concrete", 3))
    cv.hline(14, 65, 71, C("concrete", 5))
    cv.hline(14, 65, 75, C("concrete", 1))
    # Yellow tactile warning pavers across central threshold (x=20..59, y=72..73)
    for x in range(20, 60):
        sep = (x - 20) % 4 == 3
        cv.p(x, 72, C("yellow", 2) if sep else C("yellow", 4))
        cv.p(x, 73, C("yellow", 1) if sep else C("yellow", 3))
        if not sep and (x % 2 == 0):
            cv.p(x, 72, C("yellow", 5))

    # ------------------------------------------------------------------
    # B. 3/4 Sloped Dark-Frame Glass Canopy Hood (y=5..28, 24px deep roof plane!)
    #    Anchored to `references/mc-c-campus-bus-shelter.png` with 5 sloped glass bays & steel ribs
    # ------------------------------------------------------------------
    # Rear safety curb & flashing along top of sloped hood (y=4..5, x=9..70)
    cv.hline(10, 69, 4, C("steel", 0))
    cv.hline(9, 70, 5, C("steel", 4))

    # Civil-defense air-raid siren speaker + amber strobe beacon on upper-left roof (x=11..18, y=1..5)
    cv.rect(12, 2, 15, 4, C("steel", 2))
    cv.vline(11, 1, 4, C("steel", 0))
    cv.vline(12, 1, 4, C("steel", 5))  # flared siren horn mouth
    cv.p(13, 2, C("steel", 4))
    cv.rect(16, 2, 18, 4, C("orange", 4))
    cv.p(17, 2, C("yellow", 5))
    cv.p(16, 1, C("orange", 2))

    # Sloped canopy trapezoid: rear x=9..70 at y=6 -> front x=5..74 at y=31 (26px deep 3/4 glass roof!)
    rib_fracs = [0.0, 0.20, 0.40, 0.60, 0.80, 1.0]
    for y in range(6, 32):
        t = (y - 6) / 25.0
        lx = int(round(9 - 4 * t))
        rx = int(round(70 + 4 * t))
        # Outer left & right steel canopy rafters
        cv.p(lx, y, C("steel", 0))
        cv.p(lx + 1, y, C("steel", 3) if y < 22 else C("steel", 2))
        cv.p(rx, y, C("steel", 0))
        cv.p(rx - 1, y, C("steel", 2) if y < 22 else C("steel", 1))

        # Fill 5 laminated skylight glass bays between ribs
        inner_l = lx + 2
        inner_r = rx - 2
        span = inner_r - inner_l
        rib_xs = [int(round(inner_l + span * f)) for f in rib_fracs]

        for b_idx in range(5):
            bx0 = rib_xs[b_idx] + (1 if b_idx > 0 else 0)
            bx1 = rib_xs[b_idx + 1] - (1 if b_idx < 4 else 0)
            for x in range(bx0, bx1 + 1):
                if y == 6:
                    col = C("steel", 1)
                elif y == 18:  # horizontal mid purlin bar across glass canopy
                    col = C("steel", 2)
                elif y == 19:
                    col = C("glass", 1)
                elif y == 31:
                    col = C("steel", 1)
                else:
                    if y < 12:
                        col = C("glass", 3)
                    elif y < 18:
                        col = C("glass", 4)
                    elif y < 25:
                        col = C("glass", 3)
                    else:
                        col = C("glass", 2)

                    local_x = x - bx0
                    local_y = y - 7
                    diag = local_x + local_y
                    if diag in (7, 8):
                        col = C("glass", 6) if diag == 7 else C("coolwhite", 5)
                    elif diag in (6, 9):
                        col = C("glass", 5)
                    elif diag == 15:
                        col = C("glass", 5)
                    elif x == bx0 or y == 7:
                        col = C("glass", 1)
                cv.p(x, y, col)

        # Draw the 4 interior sloped steel structural ribs over the glass
        for r_i in range(1, 5):
            rx_pos = rib_xs[r_i]
            cv.p(rx_pos - 1, y, C("steel", 1))
            cv.p(rx_pos, y, C("steel", 4) if y < 20 else C("steel", 3))
            if y in (8, 18, 29):
                cv.p(rx_pos - 1, y, C("steel", 5))
                cv.p(rx_pos + 1, y, C("steel", 2))

    # Rooftop rainwater collector gutter & solar emergency battery panel on right canopy top (x=54..66, y=2..5)
    cv.box(55, 2, 65, 5, C("steel", 0), C("navy", 2))
    cv.hline(56, 64, 3, C("blue", 4))
    cv.p(58, 3, C("glass", 5))
    cv.p(62, 3, C("glass", 5))

    # ------------------------------------------------------------------
    # C. Metro + Civil-Defense Shelter Pictogram Fascia (`y=32..47` = exact dy=2! `signSlot` dx=1,dy=2,4x1 -> x=16..79)
    # ------------------------------------------------------------------
    # Brushed chrome drip molding at top of fascia (`y=32`) + deep navy fascia (`y=33..46`) + soffit (`y=47`)
    cv.hline(5, 74, 32, C("steel", 5))
    cv.box(5, 33, 74, 46, C("navy", 0), C("navy", 1))
    cv.hline(6, 73, 34, C("navy", 2))
    # Metro green/yellow horizontal line accent along bottom of fascia (`y=45`)
    cv.hline(6, 73, 45, C("green", 3))
    cv.hline(6, 16, 45, C("yellow", 4))
    # Subtle modular seam at x=16 separating left Civil-Defense shield (x=5..15) from 4-tile signSlot (x=16..74)
    cv.vline(16, 33, 45, C("navy", 2))

    # Left Fixed Badge (`x=7..15, y=35..43`): Civil-Defense Yellow Circle + Blue Shelter Triangle
    cv.disc(11, 39, 4.2, C("orange", 3))
    cv.disc(11, 39, 3.4, C("yellow", 4))
    cv.p(10, 36, C("yellow", 5))
    cv.p(11, 37, C("blue", 3))
    cv.hline(10, 12, 38, C("blue", 2))
    cv.hline(9, 13, 39, C("blue", 2))
    cv.hline(8, 14, 40, C("navy", 1))
    cv.hline(9, 13, 41, C("yellow", 5))

    # Inside `signSlot` (`x=16..74, y=32..46`, zero Hangul/English text on base building!):
    # (1) Metro Train Front Car Pictogram (`x=20..35, y=34..44`)
    # Overhead pantograph diamond (`x=26..29, y=34..35`)
    cv.hline(26, 29, 34, C("steel", 5))
    cv.p(25, 35, C("steel", 4))
    cv.p(30, 35, C("steel", 4))
    # Rounded silver-and-emerald metro cab body (`x=21..34, y=36..42`)
    cv.box(21, 36, 34, 42, C("steel", 0), C("coolwhite", 5))
    cv.hline(22, 33, 36, C("white", 6))
    # Split panoramic cab windshield (`x=23..26` & `x=29..32, y=37..39`)
    cv.rect(23, 37, 26, 39, C("glass", 1))
    cv.rect(29, 37, 32, 39, C("glass", 1))
    cv.p(24, 37, C("glass", 5))
    cv.p(30, 37, C("glass", 5))
    # Emerald metro line stripe (`y=40`) + glowing twin headlights (`y=41`)
    cv.hline(22, 33, 40, C("green", 4))
    cv.rect(23, 41, 24, 41, C("yellow", 5))
    cv.rect(31, 41, 32, 41, C("yellow", 5))
    # Twin steel rails & sleepers underneath (`y=43..44`)
    cv.p(23, 43, C("steel", 5))
    cv.p(32, 43, C("steel", 5))
    cv.hline(20, 35, 44, C("steel", 3))

    # (2) Underground Shelter Bunker Roof Chevron + Running-Person Emblem (`x=39..55, y=34..44`)
    cv.box(39, 34, 55, 44, C("green", 1), C("green", 3))
    cv.rect(40, 35, 54, 43, C("green", 4))
    # Protective bunker roof chevron (`^`) at top of green plaque (`x=42..52, y=35..38`)
    cv.hline(46, 48, 35, C("white", 6))
    cv.hline(44, 46, 36, C("white", 6))
    cv.hline(48, 50, 36, C("white", 6))
    cv.hline(42, 44, 37, C("white", 6))
    cv.hline(50, 52, 37, C("white", 6))
    # Crisp white running-person evacuation figure underneath chevron (`x=45..50, y=38..43`)
    cv.p(48, 38, C("white", 6))                  # head
    cv.hline(46, 49, 39, C("white", 6))          # arms & shoulders
    cv.hline(47, 48, 40, C("white", 6))          # torso
    cv.p(46, 41, C("white", 6))                  # front knee
    cv.p(49, 41, C("white", 6))                  # back leg
    cv.p(45, 42, C("white", 6))
    cv.p(50, 42, C("white", 6))

    # (3) Metro Ring + Crisp White Downward Stairwell Arrow (`x=59..72, y=34..44`)
    cv.disc(62, 39, 3.2, C("teal", 4))
    cv.disc(62, 39, 1.8, C("navy", 1))
    cv.p(61, 37, C("teal", 5))
    # Bold downward stairwell arrow at x=67..71, y=35..42
    cv.vline(69, 35, 41, C("white", 6))
    cv.vline(70, 35, 40, C("coolwhite", 4))
    cv.hline(67, 71, 39, C("white", 6))
    cv.hline(68, 70, 40, C("white", 6))
    cv.p(69, 41, C("white", 6))

    # ------------------------------------------------------------------
    # D. Side Columns, Parapet Walls & Eerie Emergency-Lit Underground Stairwell (y=47..71)
    # ------------------------------------------------------------------
    for px0, px1 in ((6, 13), (66, 73)):
        cv.box(px0, 47, px1, 71, C("steel", 0), C("concrete", 2))
        cv.box(px0 + 1, 48, px1 - 1, 57, C("steel", 1), C("glass", 2))
        cv.line(px0 + 2, 54, px1 - 2, 49, C("glass", 4))
        cv.rect(px0 + 1, 58, px1 - 1, 70, C("concrete", 3))
        cv.hline(px0 + 1, px1 - 1, 58, C("concrete", 5))
        cv.vline(px0 + 1, 59, 70, C("concrete", 4))
        cv.vline(px1 - 1, 59, 70, C("concrete", 1))

    # Left column detail: Illuminated Metro Evacuation Route Map (`x=7..12, y=48..56`)
    cv.box(7, 48, 12, 56, C("steel", 1), C("white", 5))
    cv.hline(8, 11, 49, C("orange", 4))
    cv.p(8, 51, C("blue", 3))
    cv.p(9, 52, C("blue", 3))
    cv.p(10, 53, C("green", 4))
    cv.p(11, 54, C("green", 4))
    cv.p(9, 54, C("teal", 4))
    cv.hline(8, 11, 55, C("coolwhite", 2))

    # Right column detail: Teal/White Emergency Gas-Mask Locker (`x=67..72, y=48..56`, zero red cross!)
    cv.box(67, 48, 72, 56, C("teal", 1), C("white", 5))
    cv.hline(68, 71, 49, C("green", 3))
    cv.rect(68, 51, 71, 53, C("glass", 3))
    cv.p(69, 52, C("kuro", 1))
    cv.p(70, 52, C("kuro", 2))
    cv.hline(68, 71, 55, C("teal", 3))

    # Vertical rainwater downspout pipes hugging outer steel columns (x=5 and x=74, y=47..70)
    for dx_pipe, hi_c in ((5, C("steel", 3)), (74, C("steel", 2))):
        cv.vline(dx_pipe, 47, 70, hi_c)
        for py_clamp in (50, 57, 64):
            cv.p(dx_pipe, py_clamp, C("steel", 4))

    # Torn white quarantine evacuation flyer & fallen dry leaves on threshold concrete apron
    cv.rect(23, 74, 25, 75, C("white", 4))
    cv.p(24, 74, C("teal", 3))
    cv.p(35, 74, C("orange", 3))
    cv.p(44, 75, C("straw", 3))

    # Deep Stairwell Cavern Throat & Converging Tiled Subway Side Walls (x=14..65, y=47..70)
    cv.rect(14, 47, 65, 70, C("ink", 0))
    # Under-canopy soffit shadow (`y=47` closes dy=2 cleanly!) + broken fluorescent fixture (`y=48..49`)
    cv.hline(5, 74, 47, C("kuro", 0))
    cv.hline(49, 59, 48, C("steel", 2))
    cv.hline(50, 56, 49, C("coolwhite", 4))
    cv.p(58, 50, C("coolwhite", 2))

    # Converging tiled subway side walls all the way from throat down to street curb
    for y in range(48, 71):
        for lx in range(14, 24):
            mortar = ((lx + y) % 3 == 0) or (y % 4 == 0)
            tone = 2 if y > 59 else 1
            cv.p(lx, y, C("tile", tone) if not mortar else C("tile", 0))
        for rx in range(56, 66):
            mortar = ((rx + y) % 3 == 0) or (y % 4 == 0)
            tone = 2 if y > 59 else 1
            cv.p(rx, y, C("tile", tone) if not mortar else C("tile", 0))

    # Glowing Green Exit Pictogram Sign deep inside stairwell (`x=35..44, y=48..52`)
    cv.rect(34, 48, 45, 53, C("teal", 1))
    cv.box(35, 48, 44, 52, C("green", 1), C("green", 4))
    cv.rect(36, 49, 43, 51, C("green", 5))
    cv.p(39, 49, C("white", 6))
    cv.hline(38, 41, 50, C("white", 6))
    cv.p(38, 51, C("white", 6))
    cv.p(41, 51, C("white", 6))

    # Eerie Amber Emergency Caged Bulkhead Lamp on left stairwell wall (`x=18..21, y=49..52`)
    cv.rect(17, 49, 22, 53, C("orange", 0))
    cv.rect(18, 50, 20, 52, C("orange", 4))
    cv.p(19, 51, C("yellow", 5))
    cv.p(21, 51, C("red", 3))

    # 7 Descending Concrete Steps (`y=54..70`)
    step_specs = [
        (54, 55, 7, C("pavement", 1), C("ink", 0), C("teal", 1)),
        (56, 57, 6, C("pavement", 2), C("pavement", 0), C("teal", 2)),
        (58, 59, 5, C("pavement", 2), C("pavement", 0), None),
        (60, 61, 4, C("pavement", 3), C("pavement", 1), None),
        (62, 64, 3, C("concrete", 2), C("pavement", 1), None),
        (65, 67, 2, C("concrete", 3), C("concrete", 0), None),
        (68, 70, 1, C("concrete", 4), C("concrete", 1), None),
    ]
    for y_tr, y_ri, ins, tr_c, ri_c, eerie in step_specs:
        sx0 = 14 + ins
        sx1 = 65 - ins
        cv.hline(sx0, sx1, y_tr, tr_c)
        if eerie is not None:
            cv.hline(35, 44, y_tr, eerie)
        for ry in range(y_tr + 1, y_ri + 1):
            cv.hline(sx0, sx1, ry, ri_c)
        if y_tr >= 62:
            cv.p(sx0 + 3, y_tr, C("concrete", 5))
            cv.p(sx1 - 4, y_tr, C("concrete", 5))

    # Dried dark rust/blood trail smear on mid-right step (x=47..51, y=62..66)
    cv.hline(48, 50, 62, C("brick", 2))
    cv.p(49, 63, C("brick", 1))
    cv.hline(49, 51, 65, C("brick", 2))

    # Converging Left, Right & Central Stainless Steel Handrails
    cv.line(15, 69, 22, 53, C("steel", 5))
    cv.line(16, 69, 23, 53, C("steel", 2))
    cv.line(64, 69, 57, 53, C("steel", 5))
    cv.line(63, 69, 56, 53, C("steel", 2))
    cv.vline(39, 53, 70, C("steel", 5))
    cv.vline(40, 53, 70, C("steel", 2))
    cv.hline(39, 40, 53, C("steel", 6))

    # ------------------------------------------------------------------
    # E. Threshold Quarantine Sandbags, Yellow/Black Hazard Tape & Generator
    # ------------------------------------------------------------------
    # Crisscrossing / Draped Yellow-and-Black Quarantine Hazard Tape (`출입통제`) at side flanks
    # Left tape from column (12, 56) to sandbag post (27, 63) + fluttering torn tail
    for i in range(16):
        tx = 12 + i
        ty = 56 + (i * 7) // 15
        is_yel = (i // 2) % 2 == 0
        cv.p(tx, ty, C("yellow", 4) if is_yel else C("kuro", 1))
        cv.p(tx, ty + 1, C("yellow", 2) if is_yel else C("kuro", 0))
    # Torn fluttering tape tail hanging at x=27, y=64..67
    cv.p(27, 64, C("yellow", 4))
    cv.p(28, 65, C("kuro", 1))
    cv.p(28, 66, C("yellow", 4))

    # Right tape from column (67, 56) to handrail/sandbag (52, 63)
    for i in range(16):
        tx = 67 - i
        ty = 56 + (i * 7) // 15
        is_yel = (i // 2) % 2 == 0
        cv.p(tx, ty, C("yellow", 4) if is_yel else C("kuro", 1))
        cv.p(tx, ty + 1, C("yellow", 2) if is_yel else C("kuro", 0))

    # Stacked Burlap Sandbag Barricades on Left (x=2..21) & Right (x=57..68)
    draw_sandbag_wall(cv, 2, 21, 75, courses=3, bag_w=9, bag_h=5, seed=33)
    draw_sandbag_wall(cv, 57, 68, 75, courses=3, bag_w=8, bag_h=5, seed=88)

    # Portable Red Civil-Defense Emergency Generator at bottom-right (x=67..78, y=58..74)
    cv.bevel_box(67, 60, 78, 74, C("red", 0), C("orange", 4), C("red", 1), C("red", 3))
    # 3/4 top fuel tank lid + exhaust stack
    cv.hline(68, 77, 61, C("red", 4))
    cv.hline(68, 77, 62, C("red", 3))
    cv.rect(69, 58, 71, 60, C("kuro", 1))  # fuel cap
    cv.rect(75, 57, 76, 60, C("steel", 3))  # exhaust pipe
    cv.p(75, 57, C("steel", 5))
    # Dark engine bay & status LEDs
    cv.box(69, 64, 74, 70, C("steel", 0), C("steel", 2))
    cv.p(71, 67, C("steel", 5))
    cv.p(76, 65, C("green", 4))
    cv.p(76, 67, C("yellow", 4))
    # Yellow emergency power cable snaking from generator into underground stairwell
    cv.hline(53, 67, 71, C("yellow", 4))
    cv.vline(53, 64, 71, C("yellow", 4))
    cv.hline(48, 53, 64, C("yellow", 3))
    cv.vline(48, 55, 64, C("yellow", 2))

    return cv


# ==============================================================================
# 3. oz-bld-decon-medical-tent.png (96x80, 6x5)
#    Inflatable Yellow Hazmat Decontamination Air-Tent (`방역소`, airlock dx=2..3)
# ==============================================================================
def build_decon_medical_tent() -> Canvas:
    cv = Canvas(96, 80)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Contact Shadow & Hazmat Decon Containment Berm
    # ------------------------------------------------------------------
    draw_contact_shadow(cv, 2, 94, 76, outer_ramp="asphalt", core_idx=0, fringe_idx=1)

    # Heavy dark-grey PVC decon containment mat + yellow water-catch berm (x=10..80, y=71..75)
    cv.rect(10, 71, 80, 75, C("asphalt", 2))
    cv.hline(10, 80, 74, C("yellow", 3))
    cv.hline(11, 79, 75, C("yellow", 1))

    # ------------------------------------------------------------------
    # B. Inflatable Barrel-Vault Air-Tent Body (x=11..79, y=8..73)
    #    Strong 3/4 cylindrical shading + 5 ribbed pneumatic arch tubes + 4 skylights
    # ------------------------------------------------------------------
    def _arch_inset(y: int) -> int:
        """Smooth barrel-vault curve for upper 3/4 roof plane (y=8..27)."""
        if y >= 27:
            return 0
        dy = 27 - y  # 1..19
        return int(round((dy * dy) / 52.0))

    # Rooftop Negative-Pressure HEPA Exhaust Cowl at crown (x=42..48, y=4..9)
    cv.box(42, 5, 48, 9, C("steel", 0), C("steel", 3))
    cv.hline(41, 49, 4, C("steel", 1))
    cv.hline(42, 48, 5, C("steel", 5))
    cv.p(45, 7, C("teal", 4))

    # Paint taut clinical white PVC tarpaulin across 3/4 barrel-vault roof (y=8..36) & front wall (y=37..72)
    rib_bases = [11, 27, 44, 61, 76]  # 5 thick pneumatic arch ribs (width 4px each)
    for y in range(8, 73):
        ins = _arch_inset(y)
        lx = 11 + ins
        rx = 79 - ins
        for x in range(lx, rx + 1):
            if y == 8:
                cv.p(x, y, C("steel", 1))
                continue
            if x == lx or x == rx:
                cv.p(x, y, C("steel", 1))
                continue

            # Cylindrical 3/4 top-to-front shading across clinical white barrel vault
            if y <= 13:
                col = C("white", 6)  # sunlit top crown
            elif y <= 20:
                col = C("coolwhite", 5) if ((x + y) & 7) != 0 else C("white", 6)
            elif y == 26:
                col = C("coolwhite", 3)  # horizontal heat-welded roof-to-eave seam
            elif y <= 33:
                col = C("coolwhite", 4)
            elif y == 34:
                col = C("tile", 3)  # eave tension welt
            elif y >= 69:
                # Heavy steel-grey PVC ballast skirt along ground
                col = C("steel", 2) if y < 71 else C("steel", 1)
            else:
                # Vertical front wall with subtle vertical tension pleat shading near ribs
                col = C("coolwhite", 4) if y < 54 else C("coolwhite", 3)
                if y >= 64:
                    col = C("coolwhite", 2) if (x & 3) else C("coolwhite", 3)
            cv.p(x, y, col)

    # Steel ballast skirt grommets along tent bottom (y=70)
    for gx in range(16, 76, 6):
        cv.p(gx, 70, C("steel", 5))

    # 4 Translucent-Look `coolwhite`/`glass` Skylights on the 3/4 Sloped Roof Plane (y=13..24)
    skylight_bays = [(17, 25), (32, 42), (49, 59), (66, 74)]
    for sx0, sx1 in skylight_bays:
        for y in range(13, 25):
            ins = _arch_inset(y)
            # Curve each skylight gently inward near the crown so it hugs the 3D cylinder!
            shift = int(round(ins * (0.6 if sx0 < 45 else -0.6))) if sx0 in (17, 66) else 0
            bx0 = sx0 + (ins // 2 if sx0 < 45 else 0) + (shift // 3)
            bx1 = sx1 - (ins // 2 if sx0 > 45 else 0) + (shift // 3)
            if bx1 - bx0 < 5:
                continue
            for x in range(bx0, bx1 + 1):
                on_frame = x in (bx0, bx1) or y in (13, 24)
                if on_frame:
                    cv.p(x, y, C("tile", 2) if y == 24 else C("steel", 2))
                else:
                    diag = (x - bx0) + (y - 14)
                    if diag in (4, 5):
                        cv.p(x, y, C("white", 6))
                    elif diag in (3, 6, 9):
                        cv.p(x, y, C("glass", 6))
                    elif y < 18:
                        cv.p(x, y, C("glass", 5))
                    else:
                        cv.p(x, y, C("glass", 3) if ((x + y) & 1) == 0 else C("glass", 4))

    # Sculpt 5 Thick Cylindrical Medical-Blue Ribbed Pneumatic Arch Tubes (`tile`/`blue` + `steel`)
    for r_idx, rb in enumerate(rib_bases):
        center_bias = (rb - 44) / 33.0  # -1.0 on left, 0.0 center, +1.0 on right
        for y in range(9, 74):
            ins = _arch_inset(y)
            rx0 = int(round(rb - center_bias * ins))
            # 4px thick cylindrical pneumatic tube: [outline/sh, highlight, mid-lit, shadow]
            seg_seam = (y % 6) == 0
            if seg_seam:
                cv.p(rx0, y, C("tile", 0))
                cv.p(rx0 + 1, y, C("tile", 3))
                cv.p(rx0 + 2, y, C("tile", 2))
                cv.p(rx0 + 3, y, C("tile", 0))
            elif y < 26:
                cv.p(rx0, y, C("tile", 1))
                cv.p(rx0 + 1, y, C("blue", 5) if y < 17 else C("blue", 4))
                cv.p(rx0 + 2, y, C("blue", 3))
                cv.p(rx0 + 3, y, C("tile", 2))
            else:
                cv.p(rx0, y, C("tile", 0))
                cv.p(rx0 + 1, y, C("blue", 4))
                cv.p(rx0 + 2, y, C("blue", 3))
                cv.p(rx0 + 3, y, C("tile", 1))
        # Steel ground anchor foot + tension strap peg + overpressure relief valve on each rib
        cv.rect(rb, 71, rb + 3, 73, C("steel", 1))
        cv.hline(rb, rb + 3, 71, C("steel", 4))
        cv.p(rb + 1, 74, C("steel", 5))
        # Pneumatic over-pressure relief cap at mid-height (y=44..45) on outer & flanking ribs
        if r_idx in (0, 1, 3, 4):
            cv.rect(rb + 1, 44, rb + 2, 45, C("steel", 3))
            cv.p(rb + 1, 44, C("steel", 5))

    # Diagonal Steel/Blue Guy Ropes & Ground Stakes stabilizing left & right tent flanks
    cv.line(11, 34, 4, 46, C("steel", 4))
    cv.line(79, 34, 86, 43, C("steel", 4))
    cv.p(4, 46, C("steel", 5))
    cv.p(86, 43, C("steel", 5))

    # ------------------------------------------------------------------
    # C. Left & Right Front Panels: Biohazard Trefoil (`☣`) & Medical Red Cross (`+`)
    # ------------------------------------------------------------------
    # Left front panel (x=16..26): Biohazard Trefoil Warning Plaque (y=38..48) + Inspection Window (y=52..62)
    cv.box(16, 38, 26, 48, C("orange", 0), C("yellow", 4))
    cv.hline(17, 25, 39, C("yellow", 5))
    # Crisp pixel Biohazard Trefoil (`☣`) at center (21, 43)
    b_dark = C("kuro", 0)
    # Top ring (20..22, 40..42)
    cv.hline(20, 22, 40, b_dark)
    cv.p(19, 41, b_dark)
    cv.p(23, 41, b_dark)
    cv.p(20, 42, b_dark)
    cv.p(22, 42, b_dark)
    # Bottom-left ring (17..20, 44..46) & bottom-right ring (22..25, 44..46)
    cv.p(18, 44, b_dark)
    cv.p(20, 44, b_dark)
    cv.p(17, 45, b_dark)
    cv.p(18, 46, b_dark)
    cv.p(19, 46, b_dark)
    cv.p(22, 44, b_dark)
    cv.p(24, 44, b_dark)
    cv.p(25, 45, b_dark)
    cv.p(23, 46, b_dark)
    cv.p(24, 46, b_dark)
    # Center biohazard core gap
    cv.p(21, 43, C("orange", 3))

    # Left clear PVC observation window (x=16..26, y=52..61) + pressure gauge (y=63..67)
    cv.box(16, 52, 26, 61, C("steel", 1), C("glass", 2))
    cv.line(18, 59, 23, 54, C("glass", 5))
    cv.p(19, 58, C("coolwhite", 5))
    cv.box(18, 63, 24, 67, C("steel", 0), C("steel", 2))
    cv.p(20, 65, C("green", 4))
    cv.p(22, 65, C("yellow", 4))

    # Right front panel (x=65..75): Geneva-Compliant Emerald Medical Cross (`+`) Plaque (y=38..48) + Decon Hose Manifold
    cv.box(65, 38, 75, 48, C("steel", 1), C("white", 6))
    cv.hline(66, 74, 47, C("coolwhite", 3))
    # Bold Emerald Medical Cross (`green[3..4]`) centered at (70, 43)
    cv.rect(69, 40, 71, 46, C("green", 3))
    cv.rect(67, 42, 73, 44, C("green", 3))
    cv.hline(69, 71, 40, C("green", 4))
    cv.hline(67, 68, 42, C("green", 4))
    cv.hline(72, 73, 42, C("green", 4))
    cv.p(69, 40, C("green", 5))

    # Stainless steel decon water/gas intake manifold port (x=66..74, y=53..64)
    cv.bevel_box(66, 53, 74, 64, C("steel", 0), C("steel", 5), C("steel", 1), C("steel", 3))
    cv.disc(70, 58, 2.1, C("teal", 2))
    cv.p(70, 58, C("teal", 5))
    cv.p(68, 62, C("yellow", 4))
    cv.p(72, 62, C("green", 4))

    # ------------------------------------------------------------------
    # D. Protruding Central Airlock Vestibule + Decon Shower/Droplet & Emerald Cross Pictogram (zero text!)
    # ------------------------------------------------------------------
    # Cast shadow on main tent behind protruding airlock collar
    cv.vline(63, 31, 71, C("coolwhite", 1))
    cv.vline(64, 33, 71, C("coolwhite", 2))

    # 3/4 Top Hood of Protruding Inflatable Airlock (x=29..62, y=28..34)
    cv.box(29, 28, 62, 34, C("tile", 0), C("blue", 3))
    cv.hline(30, 61, 29, C("blue", 5))
    cv.hline(30, 61, 30, C("blue", 4))
    cv.hline(30, 61, 31, C("tile", 4))
    cv.hline(30, 61, 33, C("tile", 2))

    # Universal Decon Shower-Droplet & Bio-Shield Pictogram Fascia (`x=29..62, y=34..50`, zero Hangul/English text!)
    cv.box(29, 34, 62, 50, C("kuro", 0), C("navy", 1))
    cv.rect(30, 35, 61, 49, C("kuro", 1))
    cv.hline(30, 61, 35, C("yellow", 4))  # hazmat amber top accent bar
    cv.hline(30, 61, 49, C("teal", 4))    # clinical cyan bottom accent bar

    # Left (`x=32..46, y=37..47`): Overhead Decon Shower Nozzle + Falling Aqua Spray Droplets!
    cv.hline(35, 39, 37, C("steel", 4))         # overhead water pipe
    cv.vline(39, 37, 38, C("steel", 5))         # down elbow
    cv.hline(37, 41, 39, C("coolwhite", 5))     # flared showerhead disc
    # Sparkling cyan/mint decontamination spray droplets fanning downward (y=41..47)
    for dx_d, dy_d, col_d in (
        (36, 41, C("glass", 6)), (39, 41, C("teal", 5)), (42, 41, C("glass", 6)),
        (35, 43, C("teal", 4)),  (38, 43, C("glass", 5)), (40, 43, C("glass", 5)), (43, 43, C("teal", 4)),
        (34, 45, C("glass", 6)), (37, 45, C("teal", 5)),  (41, 45, C("teal", 5)),  (44, 45, C("glass", 6)),
        (36, 47, C("teal", 3)),  (39, 47, C("glass", 5)), (42, 47, C("teal", 3)),
    ):
        cv.p(dx_d, dy_d, col_d)

    # Subtle vertical divider (`x=47, y=37..47`)
    cv.vline(47, 37, 47, C("navy", 2))

    # Right (`x=50..59, y=37..47`): Crisp Emerald Medical Shield + Large Water Droplet Badge
    cv.bevel_box(50, 37, 59, 47, C("teal", 1), C("white", 6), C("coolwhite", 3), C("white", 5))
    cv.rect(54, 39, 55, 45, C("green", 3))
    cv.rect(52, 41, 57, 43, C("green", 3))
    cv.hline(54, 55, 39, C("green", 4))
    cv.hline(52, 57, 41, C("green", 4))

    # Zippered Airlock Entrance Frame & Translucent PVC Double Flaps (x=31..60, y=51..74)
    # Outer medical-blue inflatable door tube pillars (x=31..33 and x=58..60)
    for px in (31, 58):
        cv.box(px, 51, px + 2, 73, C("tile", 0), C("blue", 3))
        cv.vline(px + 1, 52, 72, C("blue", 4))

    # Dark heavy-duty PVC airlock flaps (x=34..57, y=51..72)
    cv.box(34, 51, 57, 72, C("steel", 0), C("glass", 1))
    # Interior decon chamber glow & mist visible through twin clear PVC airlock windows!
    for wx0, wx1 in ((36, 43), (48, 55)):
        cv.box(wx0, 55, wx1, 65, C("steel", 1), C("glass", 2))
        cv.rect(wx0 + 1, 56, wx1 - 1, 59, C("teal", 3))  # decon mist & UV sanitizer glow
        cv.hline(wx0 + 2, wx1 - 2, 57, C("teal", 5))
        cv.line(wx0 + 1, 62, wx0 + 4, 59, C("glass", 5))
    # White hazmat worker silhouette glimpsed inside right window
    cv.rect(50, 59, 53, 64, C("coolwhite", 4))
    cv.hline(51, 52, 58, C("yellow", 4))  # hazmat hood visor

    # Heavy-Duty Toothed Zipper Track (horizontal arch y=52 + vertical center seam x=45..46)
    for zx in range(36, 56):
        cv.p(zx, 52, C("yellow", 4) if (zx % 2 == 0) else C("steel", 2))
    for zy in range(52, 72):
        odd = (zy % 2) == 1
        cv.p(45, zy, C("steel", 5) if odd else C("kuro", 1))
        cv.p(46, zy, C("kuro", 1) if odd else C("steel", 4))
    # Bright yellow zipper pull-ring at y=58..59
    cv.rect(45, 58, 46, 59, C("yellow", 5))

    # Yellow-and-black hazard step threshold + stainless decon drainage grate across airlock base
    draw_hazard_stripes(cv, 31, 72, 60, 74, period=6, yellow_idx=4, dark_ramp="kuro", dark_idx=1)
    cv.box(36, 74, 55, 75, C("steel", 0), C("steel", 2))
    for gx in range(38, 54, 2):
        cv.p(gx, 74, C("steel", 4))

    # Color-Coded Emergency Triage Status Board (`중증도 분류표: 적·황·녹·흑`) beside right airlock pillar
    cv.box(61, 52, 64, 63, C("steel", 0), C("white", 5))
    cv.hline(62, 63, 54, C("red", 3))
    cv.hline(62, 63, 56, C("yellow", 4))
    cv.hline(62, 63, 58, C("green", 4))
    cv.hline(62, 63, 60, C("kuro", 1))

    # ------------------------------------------------------------------
    # E. External High-Pressure Oxygen/Decon Tanks & Hoses (Right) + Blower (Left)
    # ------------------------------------------------------------------
    # Right Steel Cylinder Rack & Twin High-Pressure Tanks (x=80..94, y=38..74)
    cv.box(80, 70, 94, 74, C("steel", 0), C("steel", 2))
    cv.hline(81, 93, 71, C("steel", 4))

    # Tank 1 (x=81..86): Teal Medical Oxygen / Decon Gas Cylinder
    cv.box(81, 44, 86, 70, C("teal", 0), C("teal", 3))
    cv.hline(82, 85, 43, C("teal", 4))  # rounded dome shoulder
    cv.vline(82, 45, 69, C("teal", 5))  # cylindrical specular highlight
    cv.vline(83, 45, 69, C("teal", 4))
    cv.vline(85, 45, 69, C("teal", 1))
    # Brass valve & framed round pressure dial (y=36..42)
    cv.rect(83, 40, 84, 42, C("yellow", 4))
    cv.box(81, 36, 85, 40, C("steel", 0), C("white", 6))
    cv.p(83, 38, C("red", 3))

    # Tank 2 (x=88..93): Brushed Steel / Chemical Neutralizer Cylinder
    cv.box(88, 44, 93, 70, C("steel", 0), C("steel", 3))
    cv.hline(89, 92, 43, C("steel", 5))
    cv.vline(89, 45, 69, C("steel", 6))
    cv.vline(90, 45, 69, C("steel", 4))
    cv.vline(92, 45, 69, C("steel", 1))
    cv.hline(89, 92, 51, C("yellow", 4))  # chemical hazard neck band
    # Brass valve & framed round pressure dial
    cv.rect(90, 40, 91, 42, C("yellow", 4))
    cv.box(89, 36, 93, 40, C("steel", 0), C("white", 6))
    cv.p(91, 38, C("teal", 4))

    # Steel safety retaining bracket across both cylinders (y=57..58)
    cv.hline(80, 94, 57, C("steel", 4))
    cv.hline(80, 94, 58, C("steel", 1))

    # Coiled Flexible High-Pressure Teal & Yellow Hoses feeding Tent Manifold (x=73..89)
    # Upper teal oxygen hose from Tank 1 valve (82, 41) curving down to manifold (73, 57)
    hose_pts_teal = [
        (82, 41), (80, 42), (79, 44), (79, 48), (79, 52), (78, 55), (76, 57), (74, 57)
    ]
    for i in range(len(hose_pts_teal) - 1):
        x0, y0 = hose_pts_teal[i]
        x1, y1 = hose_pts_teal[i + 1]
        cv.line(x0, y0, x1, y1, C("teal", 4))
        cv.line(x0, y0 + 1, x1, y1 + 1, C("teal", 1))
    # Lower yellow chemical hose from Tank 2 (89, 42) looping down to manifold (74, 61)
    cv.vline(87, 42, 62, C("yellow", 4))
    cv.hline(74, 87, 62, C("yellow", 4))
    cv.hline(74, 87, 63, C("yellow", 1))

    # Left External Centrifugal Inflation Air-Blower + Red Biohazard Drum (x=2..11, y=47..74)
    # Red biohazard medical waste drum behind blower (x=3..9, y=47..59)
    cv.box(3, 47, 9, 59, C("red", 0), C("red", 3))
    cv.hline(3, 9, 47, C("yellow", 4))  # yellow snap-seal biohazard lid
    cv.hline(4, 8, 48, C("yellow", 2))
    cv.vline(4, 49, 58, C("red", 4))
    cv.rect(5, 52, 7, 54, C("yellow", 4))  # biohazard label sticker
    cv.p(6, 53, C("kuro", 0))

    # Orange/steel electric air-blower pump (x=2..10, y=59..73) + corrugated inflation duct
    cv.bevel_box(2, 59, 10, 73, C("orange", 0), C("orange", 5), C("orange", 1), C("orange", 3))
    cv.disc(6, 66, 2.5, C("steel", 1))
    cv.disc(6, 66, 1.5, C("steel", 4))
    # Corrugated black/yellow air hose feeding left pneumatic arch base (x=9..12, y=67..70)
    for hx in range(9, 13):
        cv.vline(hx, 67, 70, C("kuro", 2) if (hx % 2 == 0) else C("kuro", 0))
        cv.p(hx, 67, C("steel", 4) if (hx % 2 == 0) else C("kuro", 1))

    return cv


# ==============================================================================
# 4. oz-bld-sealed-ancestral-祠.png (80x80, 5x5)
#    Cursed Mountain Ancestral Shrine (`봉인된 산속 폐사당`, door dx=2)
# ==============================================================================
def build_sealed_ancestral_shrine() -> Canvas:
    cv = Canvas(80, 80)

    # ------------------------------------------------------------------
    # A. 2-Tone Ground Contact Shadow, Mossy Granite `기단` & Stone Steps (dx=2)
    # ------------------------------------------------------------------
    draw_contact_shadow(cv, 6, 73, 76, outer_ramp="soil", core_idx=0, fringe_idx=1)

    # Cut Granite Foundation Platform (`화강암 장대석 기단`, x=8..71, y=64..74)
    cv.box(8, 64, 71, 74, C("stone", 0), C("stone", 3))
    # 3/4 top stone veranda ledge (`댓돌/기단 상면`, y=64..66)
    cv.hline(9, 70, 64, C("stone", 5))
    cv.hline(9, 70, 65, C("stone", 4))
    cv.hline(9, 70, 66, C("stone", 2))
    # Ashlar granite block courses & vertical mortar joints (y=67..73)
    cv.hline(9, 70, 70, C("stone", 1))
    for jx in (17, 26, 53, 62):
        cv.vline(jx, 67, 70, C("stone", 1))
    for jx in (13, 22, 57, 66):
        cv.vline(jx, 71, 73, C("stone", 1))
    for y in range(67, 74):
        for x in range(9, 71):
            if cv.get(x, y) == C("stone", 3):
                n = _hnoise(x, y, 505)
                if (n & 7) == 0:
                    cv.p(x, y, C("stone", 4))
                elif (n & 7) == 1:
                    cv.p(x, y, C("flagstone", 2))

    # Creeping damp mountain moss tufts along stone `기단` joints (left & right)
    stone_moss = [
        (11, 72, 2.2), (14, 73, 1.8), (15, 66, 1.6),
        (56, 72, 2.0), (65, 71, 2.4), (68, 73, 1.8),
    ]
    for mx, my, mr in stone_moss:
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= mr * mr:
                    px, py = mx + dx, my + dy
                    if 9 <= px <= 70 and 65 <= py <= 74:
                        cv.p(px, py, C("moss", 3) if dy <= 0 else C("moss", 1))

    # Central 3-Step Granite Stair (`돌계단`, dx=2 -> x=27..52, y=65..75)
    cv.box(27, 65, 52, 75, C("stone", 0), C("stone", 3))
    # Side cheekstones (`소맷돌`, x=27..29 and x=50..52)
    for sx in (28, 51):
        cv.vline(sx, 66, 74, C("stone", 4))
    # 3 crisp stone treads & risers
    for s_idx, sy in enumerate((66, 69, 72)):
        cv.hline(30, 49, sy, C("stone", 5) if s_idx == 0 else C("stone", 4))
        cv.hline(30, 49, sy + 1, C("stone", 3))
        cv.hline(30, 49, sy + 2, C("stone", 1))

    # Eerie Ritual Remnants on the Stone Plinth:
    # Left (x=18..25, y=67..74): Overturned brass/stone incense burner + melted red ritual candles
    cv.rect(19, 70, 23, 73, C("straw", 2))
    cv.hline(19, 23, 70, C("straw", 4))
    cv.hline(16, 18, 73, C("pavement", 4))  # spilled grey incense ash
    # Two half-melted red/white candles with dying orange ember
    cv.vline(24, 69, 73, C("red", 3))
    cv.p(24, 68, C("orange", 5))
    cv.vline(25, 71, 73, C("cream", 5))
    # Right (x=55..61, y=66..73): Cracked dark earthenware ritual jar sealed with a tiny talisman
    cv.disc(58, 70, 2.8, C("cha", 1))
    cv.disc(58, 70, 2.0, C("cha", 3))
    cv.hline(57, 59, 67, C("cha", 4))
    cv.p(57, 69, C("cha", 5))
    cv.rect(58, 69, 59, 71, C("yellow", 4))
    cv.p(58, 70, C("red", 3))

    # ------------------------------------------------------------------
    # B. Timber Frame, Cracked Mud-Plaster Side Bays & Faded Dancheong Beams (y=36..64)
    # ------------------------------------------------------------------
    # Shrine main wall box under deep eaves (x=11..68, y=36..64)
    cv.box(11, 36, 68, 64, C("darkwood", 0), C("darkwood", 1))

    # Deep eave shadow + exposed round `서까래` rafter ends (y=35..37, x=8..71)
    cv.hline(7, 72, 35, C("darkwood", 0))
    cv.hline(8, 71, 36, C("ink", 0))
    for rx in range(10, 71, 4):
        # Faded dancheong painted rafter tips (celadon midori & cinnabar red)
        is_red = ((rx // 4) % 2) == 0
        cv.rect(rx, 35, rx + 1, 36, C("red", 3) if is_red else C("midori", 4))
        cv.p(rx, 35, C("orange", 4) if is_red else C("midori", 5))

    # Faded Dancheong Lintel Beam & `공포` Bracket Band (`창방·평방`, y=37..43, x=12..67)
    cv.rect(12, 37, 67, 43, C("midori", 2))
    cv.hline(12, 67, 37, C("midori", 1))
    cv.hline(12, 67, 38, C("midori", 4))  # celadon jade dancheong band
    cv.hline(12, 67, 40, C("red", 2))     # faded cinnabar band
    cv.hline(12, 67, 42, C("wood", 2))
    cv.hline(12, 67, 43, C("darkwood", 0))
    # Ornamental dancheong lotus medallions & bracket blocks above pillars
    for bx in (13, 26, 52, 65):
        cv.rect(bx - 1, 38, bx + 2, 41, C("red", 3))
        cv.hline(bx, bx + 1, 39, C("yellow", 4))
        cv.hline(bx, bx + 1, 40, C("midori", 5))

    # Central Carved Wooden Taegeuk/Demon-Warding Medallion Plaque (`현판`, x=32..47, y=37..44)
    # (Zero fake squiggle text! Authentic geometric Taegeuk + carved wooden lotus frame + diagonal sealing talisman)
    cv.bevel_box(32, 37, 47, 44, C("darkwood", 0), C("wood", 4), C("darkwood", 2), C("darkwood", 1))
    # Faded red/blue/yellow 삼태극 (Sam-Taegeuk) medallion at center (39..40, 40..41)
    cv.rect(38, 39, 41, 42, C("blue", 2))
    cv.hline(38, 40, 39, C("red", 3))
    cv.p(38, 40, C("red", 4))
    cv.hline(39, 41, 42, C("yellow", 3))
    # Flanking carved lotus dots on plaque
    cv.p(35, 40, C("midori", 4))
    cv.p(44, 40, C("midori", 4))

    # Four Heavy Aged Cylindrical Timber Pillars (`원기둥`, x=12..15, 25..28, 51..54, 64..67, y=43..64)
    for px in (12, 25, 51, 64):
        for y in range(43, 64):
            cv.p(px, y, C("darkwood", 1))
            cv.p(px + 1, y, C("wood", 3) if (y % 5 != 0) else C("wood", 2))
            cv.p(px + 2, y, C("wood", 2))
            cv.p(px + 3, y, C("darkwood", 0))
        # Stone pillar base (`주춧돌`, y=63..64)
        cv.rect(px, 63, px + 3, 64, C("stone", 3))
        cv.p(px + 1, 63, C("stone", 5))

    # Left (x=16..24) & Right (x=55..63) Side Bays: Torn Hanji Lattice Windows + Cracked Mud Plaster
    for bx0, bx1 in ((16, 24), (55, 63)):
        # Upper `창호` lattice window (y=45..56): pitch-dark interior + wooden lattice + torn yellowed hanji
        cv.box(bx0, 45, bx1, 56, C("darkwood", 0), C("ink", 0))
        # Torn yellowed hanji paper remnants in upper/side panes
        for y in range(46, 56):
            for x in range(bx0 + 1, bx1):
                if (x - bx0) % 3 == 0 or (y - 45) % 4 == 0:
                    cv.p(x, y, C("darkwood", 3))  # wooden lattice bar
                else:
                    # Torn dark holes in the middle of the paper window!
                    hole = (bx0 + 2 <= x <= bx1 - 2) and (49 <= y <= 53)
                    if not hole:
                        cv.p(x, y, C("cream", 3) if ((x + y) & 1) == 0 else C("cream", 2))
        # Tiny eerie red spirit glint deep inside left torn window!
        if bx0 == 16:
            cv.p(19, 51, C("red", 3))
            cv.p(21, 51, C("red", 2))

        # Lower mud-plaster & timber wainscot (`화방벽`, y=57..63)
        cv.rect(bx0, 57, bx1, 63, C("soil", 3))
        cv.hline(bx0, bx1, 57, C("wood", 2))
        cv.p(bx0 + 3, 60, C("soil", 1))  # plaster crack
        cv.p(bx0 + 4, 61, C("soil", 1))
        cv.p(bx0 + 6, 59, C("soil", 4))

    # ------------------------------------------------------------------
    # C. Central Wooden Double Doors (dx=2 -> x=29..50, y=44..64) + Chains + `금줄` + `부적`
    # ------------------------------------------------------------------
    cv.box(29, 44, 50, 64, C("darkwood", 0), C("darkwood", 2))
    # Left door leaf (x=30..39) & Right door leaf (x=40..49) with traditional `살문` vertical lattice
    for y in range(45, 64):
        for x in range(30, 50):
            if x in (39, 40):  # dark center seam between double doors
                cv.p(x, y, C("ink", 0))
            elif y in (45, 57, 63):
                cv.p(x, y, C("wood", 2))
            elif y > 57:  # lower solid carved wood kick panels
                cv.p(x, y, C("darkwood", 3) if ((x + y) & 3) == 0 else C("darkwood", 2))
            elif (x - 30) % 2 == 0:
                cv.p(x, y, C("wood", 3))
            else:
                cv.p(x, y, C("darkwood", 1))

    # Heavy Rusted Iron Chains Criss-Crossing Double Doors (`X` + horizontal lock chain)
    chain_lines = [
        (28, 49, 51, 62),
        (51, 49, 28, 62),
    ]
    for x0, y0, x1, y1 in chain_lines:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(steps + 1):
            cx = int(round(x0 + (x1 - x0) * s / steps))
            cy = int(round(y0 + (y1 - y0) * s / steps))
            link_hi = (s % 2) == 0
            cv.p(cx, cy, C("steel", 4) if link_hi else C("brick", 2))
            cv.p(cx, cy + 1, C("steel", 0) if link_hi else C("steel", 2))
    # Horizontal binding chain across waist of doors (y=55..56)
    for cx in range(27, 53):
        odd = (cx % 2) == 0
        cv.p(cx, 55, C("steel", 4) if odd else C("steel", 2))
        cv.p(cx, 56, C("steel", 0) if odd else C("brick", 2))

    # Heavy Rusted Iron Padlock sealing the chain intersection (x=38..41, y=53..59)
    cv.hline(39, 40, 53, C("steel", 4))  # padlock shackle
    cv.vline(38, 54, 55, C("steel", 3))
    cv.vline(41, 54, 55, C("steel", 2))
    cv.box(38, 55, 41, 59, C("steel", 0), C("yellow", 2))  # tarnished brass/iron body
    cv.p(39, 56, C("yellow", 4))
    cv.p(39, 57, C("kuro", 0))  # keyhole

    # Sacred Braided Straw `금줄` (Taboo Rope) strung from outer pillar (x=12) to outer pillar (x=67)
    for x in range(12, 68):
        norm = (x - 39.5) / 27.5
        sag = int(round(3.2 * (1.0 - norm * norm)))
        ry = 45 + sag
        twist = (x % 3) == 0
        cv.p(x, ry, C("straw", 5) if twist else C("straw", 3))
        cv.p(x, ry + 1, C("straw", 1) if twist else C("straw", 2))
        # Hanging folded white `한지` ritual paper strips, pine charcoal (`숯`), & red chilies (`고추`)
        if x in (19, 28, 36, 44, 52, 60):
            cv.vline(x, ry + 2, ry + 5, C("white", 5))
            cv.vline(x + 1, ry + 2, ry + 4, C("coolwhite", 3))
        elif x in (23, 48):
            cv.vline(x, ry + 2, ry + 4, C("red", 3))  # dried red chili ward
            cv.p(x, ry + 2, C("red", 4))
        elif x in (32, 56):
            cv.vline(x, ry + 2, ry + 4, C("kuro", 1))  # ritual charcoal piece

    # Dozens (~26) of Yellow-Red Paper Talismans (`부적`) sealing doors, chains, pillars & windows!
    talismans = [
        # Tilted talisman right across the lintel medallion
        (41, 38, 3, 5, 1, False, 1),
        # Dense cluster sealing the central double door seam & chains
        (38, 45, 4, 6, 0, False, 2),
        (33, 48, 3, 5, -1, False, 3),
        (43, 48, 3, 5, 1, False, 4),
        (30, 51, 3, 5, 0, False, 5),
        (35, 52, 3, 5, 1, False, 6),
        (42, 52, 3, 5, -1, False, 7),
        (46, 51, 3, 5, 0, True, 8),
        (33, 57, 3, 5, 0, False, 9),
        (37, 59, 3, 5, -1, True, 10),
        (41, 58, 3, 5, 1, False, 11),
        (45, 57, 3, 5, 0, False, 12),
        (30, 58, 3, 5, 1, True, 13),
        # Talismans plastered onto the 4 timber pillars
        (12, 49, 3, 5, 0, False, 14),
        (13, 56, 3, 5, -1, True, 15),
        (25, 48, 3, 5, 0, False, 16),
        (26, 55, 3, 5, 1, False, 17),
        (51, 48, 3, 5, 0, False, 18),
        (52, 55, 3, 5, -1, False, 19),
        (65, 50, 3, 5, 0, False, 20),
        (64, 57, 3, 5, 1, True, 21),
        # Talismans sealing left & right torn lattice windows
        (17, 46, 3, 5, -1, False, 22),
        (21, 52, 3, 5, 1, True, 23),
        (56, 47, 3, 5, 1, False, 24),
        (60, 52, 3, 5, -1, False, 25),
        # Fallen / peeling talisman stuck to stone threshold step
        (31, 65, 3, 4, 1, True, 26),
    ]
    for tx, ty, tw, th, tilt, trn, sd in talismans:
        draw_paper_talisman(cv, tx, ty, tw, th, tilted=tilt, torn=trn, seed=sd)

    # ------------------------------------------------------------------
    # D. 3/4 Mossy Korean `kawara` Hipped-Gable Roof (`팔작지붕`, y=3..35, x=3..76)
    #    Anchored to `references/jp-bldg-c-teishoku.png` tile texture + authentic Korean upturned eaves!
    # ------------------------------------------------------------------
    def _eave_y(x: int) -> int:
        """Sweeping upturned Korean `버선코 처마` curve: y=34 at center, lifting to y=30 at wingtips."""
        dist = abs(x - 39.5)
        if dist <= 18:
            return 34
        lift = int(round(((dist - 18) / 18.5) ** 1.6 * 4.0))
        return max(30, 34 - lift)

    # Sculpt roof slope from ridge (y=8, x=17..62) flaring out to wide upturned eaves (x=3..76)
    for y in range(8, 35):
        t = (y - 8) / 26.0
        # Flared concave Korean hipped-gable skirt profile
        flare = t ** 1.18
        lx = int(round(17 - 14 * flare))
        rx = int(round(62 + 14 * flare))
        course_row = (y - 8) % 4
        for x in range(lx, rx + 1):
            ey = _eave_y(x)
            if y > ey:
                continue
            if x == lx or x == rx:
                cv.p(x, y, C("kawara", 0))
                continue
            if y == ey:
                # Round `수막새` eave-end lotus tiles alternating along curved drip line!
                is_rib = (x % 4) in (1, 2)
                cv.p(x, y, C("kawara", 5) if is_rib else C("kawara", 1))
                continue
            if y == ey - 1:
                is_rib = (x % 4) == 1
                cv.p(x, y, C("kawara", 6) if is_rib else C("kawara", 2))
                continue

            # Concave `암키와` & convex `수키와` tile ribs every 4px + horizontal tile overlaps
            rib_phase = x % 4
            n = _hnoise(x, y, 707)
            if rib_phase == 1:  # convex `수키와` sunlit left crest
                col = C("kawara", 5) if course_row != 3 else C("kawara", 6)
                if (n & 15) == 0:
                    col = C("ibushi", 5)
            elif rib_phase == 2:  # convex `수키와` right side
                col = C("kawara", 3) if course_row != 3 else C("kawara", 4)
            elif rib_phase == 0:  # deep channel shadow
                col = C("kawara", 1) if course_row != 0 else C("kawara", 0)
            else:  # wide concave `암키와` pan
                if course_row == 3:
                    col = C("kawara", 4)
                elif course_row == 0:
                    col = C("kawara", 1)
                else:
                    col = C("ibushi", 2) if (n & 7) == 0 else C("kawara", 2)
            cv.p(x, y, col)

    # Triangular Hipped-Gable Side Vents (`팔작지붕 합각`, x=15..20 & x=59..64, y=9..17)
    for side in (-1, 1):
        gx_apex = 18 if side < 0 else 61
        for dy in range(0, 8):
            gy = 9 + dy
            w_half = dy // 2
            x_a = gx_apex - (w_half if side < 0 else w_half)
            x_b = gx_apex + (w_half if side > 0 else w_half)
            for gx in range(x_a, x_b + 1):
                if gx in (x_a, x_b) or dy == 7:
                    cv.p(gx, gy, C("darkwood", 1))
                else:
                    cv.p(gx, gy, C("kinari", 1) if ((gx + gy) & 1) == 0 else C("darkwood", 2))

    # Diagonal Raised Hip Ridges (`추녀마루` & `내림마루`) sweeping from gable apexes out to wingtips!
    for s in range(24):
        # Left hip spine (18, 12) -> (4, 30)
        lx = int(round(18 - 14 * s / 23.0))
        ly = int(round(12 + 18 * s / 23.0))
        cv.p(lx, ly, C("kawara", 0))
        cv.p(lx + 1, ly, C("kawara", 6) if (s % 2 == 0) else C("kawara", 4))
        cv.p(lx + 2, ly, C("kawara", 2))
        # Right hip spine (61, 12) -> (75, 30)
        rx = int(round(61 + 14 * s / 23.0))
        ry = int(round(12 + 18 * s / 23.0))
        cv.p(rx, ry, C("kawara", 0))
        cv.p(rx - 1, ry, C("kawara", 5) if (s % 2 == 0) else C("kawara", 3))
        cv.p(rx - 2, ry, C("kawara", 1))

    # Main Horizontal Roof Ridge (`용마루`, x=16..63, y=5..9) + Upturned `망와/취두` Finials
    cv.box(17, 5, 62, 9, C("kawara", 0), C("kawara", 3))
    cv.hline(18, 61, 6, C("kawara", 6))  # sunlit top ridge line
    cv.hline(18, 61, 7, C("ibushi", 4))
    for rx in range(20, 60, 3):
        cv.p(rx, 7, C("kawara", 2))
    # Chipped / missing ridge tile gap at x=45..47 for cursed mountain ruin feel
    cv.hline(45, 47, 5, TRANSPARENT)
    cv.hline(45, 47, 6, C("kawara", 1))
    # Upturned Korean `취두/망와` ridge-end horn finials (left x=15..18, right x=61..64, y=3..8)
    for fx0, fx1, hi_x in ((15, 18, 16), (61, 64, 62)):
        cv.box(fx0, 3, fx1, 8, C("kawara", 0), C("kawara", 3))
        cv.vline(hi_x, 4, 7, C("kawara", 6))
        cv.p(hi_x, 3, C("kawara", 5))

    # Organic Multi-Clustered Mountain Moss Cushions & Lichen Tufts on `kawara` Roof
    # (Sculpted irregular multi-lobed clusters — ZERO flat green bars!)
    roof_moss_clusters = [
        # (cx, cy, r_x, r_y, seed)
        (25, 16, 4.2, 2.2, 11),
        (28, 18, 3.0, 1.8, 12),
        (49, 13, 4.8, 2.3, 21),
        (53, 15, 3.2, 1.9, 22),
        (21, 27, 4.5, 2.4, 31),
        (18, 29, 2.8, 1.8, 32),
        (56, 25, 5.0, 2.5, 41),
        (60, 27, 3.5, 2.0, 42),
        (37, 8, 3.2, 1.6, 51),
    ]
    for mcx, mcy, mrx, mry, mseed in roof_moss_clusters:
        for dy in range(-3, 4):
            for dx in range(-6, 7):
                dist2 = (dx / mrx) ** 2 + (dy / mry) ** 2
                n = _hnoise(mcx + dx, mcy + dy, mseed)
                jitter = ((n & 7) - 3) * 0.09
                if dist2 + jitter <= 1.0:
                    px, py = mcx + dx, mcy + dy
                    if cv.get(px, py) == TRANSPARENT:
                        continue
                    if dy < 0 or (dy == 0 and dx < 0):
                        col = C("moss", 4) if (n & 3) == 0 else C("moss", 3)
                    elif dy == 0:
                        col = C("foliage", 3) if (n & 3) == 1 else C("moss", 2)
                    else:
                        col = C("moss", 1) if (n & 1) else C("foliage", 1)
                    cv.p(px, py, col)

    return cv


# ==============================================================================
# 5–6. Modular Korean `sign_overlay` Plates (`oz-sign-ko-checkpoint.png` & `oz-sign-ko-subway-shelter.png`)
# ==============================================================================
def build_sign_ko_checkpoint() -> Canvas:
    """64x16 (`4x1` tiles) Korean quarantine checkpoint gantry overlay (`방역검문소`)."""
    cv = Canvas(64, 16)
    cv.box(0, 0, 63, 15, C("kuro", 0), C("kuro", 1))
    cv.hline(1, 62, 1, C("steel", 4))
    cv.hline(1, 62, 14, C("steel", 2))
    # Left (`x=1..5`) & Right (`x=58..62`) 45-degree yellow/black hazard chevron end-bars
    draw_hazard_stripes(cv, 1, 1, 5, 14, period=6, yellow_idx=4, dark_ramp="kuro", dark_idx=0)
    draw_hazard_stripes(cv, 58, 1, 62, 14, period=6, yellow_idx=4, dark_ramp="kuro", dark_idx=0)
    cv.vline(6, 1, 14, C("steel", 0))
    cv.vline(57, 1, 14, C("steel", 0))

    # Crisp 9x10 Hangul `방역검문소` (`5*9 + 4*1 = 49px` -> `x=7..55, y=3..12`)
    draw_hangul(
        cv,
        "방역검문소",
        7,
        3,
        fg=C("yellow", 5),
        shadow=C("kuro", 0),
        height=10,
        spacing=1,
    )
    return cv


def build_sign_ko_subway_shelter() -> Canvas:
    """64x16 (`4x1` tiles) Korean underground metro shelter fascia overlay (`지하대피소`, x=0..58 opaque)."""
    cv = Canvas(64, 16)
    # Matches `oz-bld-subway-shelter-entrance.png` `signSlot` dx=1, dy=2 (`x=16..74` canopy, `x=75..79` air)
    cv.hline(0, 58, 0, C("steel", 5))
    cv.box(0, 1, 58, 14, C("navy", 0), C("navy", 1))
    cv.vline(0, 1, 13, C("navy", 2))
    cv.hline(1, 57, 2, C("navy", 2))
    cv.hline(1, 57, 13, C("green", 3))
    cv.hline(0, 58, 15, C("kuro", 0))

    # Crisp 9x10 Hangul `지하대피소` (`5*9 + 4*1 = 49px` -> `x=3..51, y=2..11`)
    draw_hangul(
        cv,
        "지하대피소",
        3,
        2,
        fg=C("white", 6),
        shadow=C("navy", 0),
        height=10,
        spacing=1,
    )

    # Right White Downward Stairwell Arrow (`x=53..57, y=4..11`)
    cv.vline(55, 4, 10, C("white", 6))
    cv.hline(53, 57, 8, C("white", 6))
    cv.hline(54, 56, 9, C("white", 6))
    cv.p(55, 10, C("white", 6))
    return cv


# ==============================================================================
# Batch Entry Point & Strict Palette/Alpha Verification
# ==============================================================================
BUILDERS = [
    ("oz-bld-military-checkpoint.png", build_military_checkpoint),
    ("oz-bld-subway-shelter-entrance.png", build_subway_shelter_entrance),
    ("oz-bld-decon-medical-tent.png", build_decon_medical_tent),
    ("oz-bld-sealed-ancestral-祠.png", build_sealed_ancestral_shrine),
    ("oz-sign-ko-checkpoint.png", build_sign_ko_checkpoint),
    ("oz-sign-ko-subway-shelter.png", build_sign_ko_subway_shelter),
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate G22 Gold Standard Occult-Zombie Structures B (4 PNGs)"
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Destination folder for 1x PNGs (default: _stage_g22)",
    )
    args = parser.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    failed = 0
    for filename, fn in BUILDERS:
        cv = fn()
        out_path = out_dir / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        print(
            f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f} pv={rep.palette_violations} av={rep.alpha_violations}"
        )
        if rep.errors:
            for err in rep.errors:
                print(f"   ERROR: {err}", file=sys.stderr)

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
