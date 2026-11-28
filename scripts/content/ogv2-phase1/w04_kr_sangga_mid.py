#!/usr/bin/env python3
"""Worker P1-04: Generate 6 authentic 3/4 top-down Korean multi-story sangga & cafe buildings.

Pure 1-pass generator locked to `fable-city.json` with binary alpha and zero `#000000`.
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

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def bevel_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: Color,
        tl: Color,
        br: Color,
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1 - 1, y0, tl)
        self.vline(x0, y0, y1 - 1, tl)
        self.hline(x0 + 1, x1, y1, br)
        self.vline(x1, y0 + 1, y1, br)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.px[y][x] = c

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = [c for row in self.px for c in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ---------------------------------------------------------------------------
# Crisp Pixel Hangul Glyph Sets (ZERO English letters anywhere)
# ---------------------------------------------------------------------------

GLYPHS_9: dict[str, list[str]] = {
    "·": [
        "...",
        "...",
        "...",
        ".X.",
        "XXX",
        ".X.",
        "...",
        "...",
        "...",
    ],
    "태": [
        "XXXX.X.X",
        "X....X.X",
        "X....X.X",
        "XXX..XXX",
        "X....X.X",
        "X....X.X",
        "X....X.X",
        "XXXX.X.X",
        "........",
    ],
    "권": [
        "XXXXX..X",
        "....X..X",
        "....X..X",
        "XXXXXX.X",
        "...X.XXX",
        "...X...X",
        ".X.....X",
        ".XXXXXX.",
        "........",
    ],
    "도": [
        ".XXXXX.",
        ".X.....",
        ".X.....",
        ".XXXXX.",
        ".......",
        "...X...",
        "...X...",
        "XXXXXXX",
        ".......",
    ],
    "한": [
        "..XX..X.",
        "XXXXX.X.",
        ".XXX..XX",
        "X...X.X.",
        ".XXX..X.",
        "......X.",
        ".X......",
        ".XXXXXX.",
        "........",
    ],
    "의": [
        "..XX...X",
        ".X..X..X",
        ".X..X..X",
        "..XX...X",
        ".......X",
        ".......X",
        "XXXXXX.X",
        ".......X",
        "........",
    ],
    "원": [
        ".XXXX..X",
        "X....X.X",
        ".XXXX..X",
        "XXXXXX.X",
        "...X.XXX",
        "...X...X",
        ".X.....X",
        ".XXXXXX.",
        "........",
    ],
    "백": [
        "X..X.X.X",
        "XXXX.X.X",
        "X..X.XXX",
        "XXXX.X.X",
        ".....X.X",
        ".XXXXXX.",
        "......X.",
        "......X.",
        "........",
    ],
    "반": [
        "X..X..X.",
        "XXXX..X.",
        "X..X..XX",
        "XXXX..X.",
        "......X.",
        ".X......",
        ".X......",
        ".XXXXXX.",
        "........",
    ],
    "식": [
        "..X...X",
        ".X.X..X",
        "X...X.X",
        "X...X.X",
        "......X",
        ".XXXXXX",
        "......X",
        "......X",
        ".......",
    ],
    "당": [
        "XXXX..X.",
        "X.....XX",
        "X.....X.",
        "XXXX..X.",
        "........",
        "..XXXX..",
        ".X....X.",
        "..XXXX..",
        "........",
    ],
    "피": [
        "XXXXX.X",
        ".X..X.X",
        ".X..X.X",
        ".X..X.X",
        ".X..X.X",
        ".X..X.X",
        "XXXXX.X",
        "......X",
        ".......",
    ],
    "아": [
        "..XX..X.",
        ".X..X.X.",
        ".X..X.X.",
        ".X..X.XX",
        ".X..X.X.",
        ".X..X.X.",
        "..XX..X.",
        "......X.",
        "........",
    ],
    "노": [
        ".X.....",
        ".X.....",
        ".X.....",
        ".XXXXX.",
        ".......",
        "...X...",
        "...X...",
        "XXXXXXX",
        ".......",
    ],
    "찬": [
        "..X...X.",
        "XXXXX.X.",
        "..X...XX",
        ".X.X..X.",
        "X...X.X.",
        "........",
        ".X......",
        ".XXXXXX.",
        "........",
    ],
    "국": [
        ".XXXXX.",
        ".....X.",
        ".......",
        "XXXXXXX",
        "...X...",
        ".......",
        ".XXXXX.",
        ".....X.",
        ".....X.",
    ],
    "수": [
        "...X...",
        "..X.X..",
        ".X...X.",
        ".......",
        "XXXXXXX",
        "...X...",
        "...X...",
        "...X...",
        ".......",
    ],
    "구": [
        ".XXXXX.",
        ".....X.",
        ".....X.",
        ".......",
        "XXXXXXX",
        "...X...",
        "...X...",
        "...X...",
        ".......",
    ],
    "장": [
        "XXXXX.X.",
        "..X...XX",
        ".X.X..X.",
        "X...X.X.",
        "........",
        "..XXXX..",
        ".X....X.",
        "..XXXX..",
        "........",
    ],
    "치": [
        "..XX..X",
        "XXXXX.X",
        "..X...X",
        ".X.X..X",
        ".X..X.X",
        "X...X.X",
        "X.....X",
        "......X",
        ".......",
    ],
    "과": [
        "XXXXX.X.",
        "....X.X.",
        "....X.XX",
        "..X...X.",
        "..X...X.",
        "XXXXXX..",
        "......X.",
        "......X.",
        "........",
    ],
    "독": [
        ".XXXXX.",
        ".X.....",
        ".XXXXX.",
        ".......",
        "...X...",
        "XXXXXXX",
        ".......",
        ".XXXXX.",
        ".....X.",
    ],
    "서": [
        "..X....X",
        ".X.X...X",
        ".X.X.XXX",
        "X...X..X",
        "X...X..X",
        ".......X",
        ".......X",
        ".......X",
        "........",
    ],
    "실": [
        "..X...X",
        ".X.X..X",
        "X...X.X",
        ".......",
        ".XXXXX.",
        ".....X.",
        ".XXXXX.",
        ".X.....",
        ".XXXXX.",
    ],
    "내": [
        "X...X.X",
        "X...X.X",
        "X...X.X",
        "X...XXX",
        "X...X.X",
        "X...X.X",
        "XXX.X.X",
        "....X.X",
        ".......",
    ],
    "손": [
        "...X...",
        ".XX.XX.",
        "X.....X",
        ".......",
        "...X...",
        "XXXXXXX",
        ".......",
        ".X.....",
        ".XXXXX.",
    ],
    "칼": [
        "XXXX.X.",
        "..XX.XX",
        "...X.X.",
        ".......",
        ".XXXXX.",
        ".....X.",
        ".XXXXX.",
        ".X.....",
        ".XXXXX.",
    ],
    "약": [
        "..XX..X.",
        ".X..X.XX",
        ".X..X.X.",
        "..XX..XX",
        "......X.",
        ".XXXXXX.",
        "......X.",
        "......X.",
        "........",
    ],
    "처": [
        "..X....X",
        "XXXXX..X",
        "..X..XXX",
        ".X.X...X",
        ".X..X..X",
        "X...X..X",
        ".......X",
        ".......X",
        "........",
    ],
    "방": [
        "X..X..X.",
        "XXXX..XX",
        "X..X..X.",
        "XXXX..X.",
        "........",
        "..XXXX..",
        ".X....X.",
        "..XXXX..",
        "........",
    ],
    "코": [
        ".XXXXX.",
        ".....X.",
        ".XXXXX.",
        ".....X.",
        ".......",
        "...X...",
        "XXXXXXX",
        ".......",
        ".......",
    ],
    "인": [
        "..XXX..X",
        ".X...X.X",
        ".X...X.X",
        "..XXX..X",
        ".......X",
        ".X......",
        ".X......",
        ".XXXXXX.",
        "........",
    ],
    "래": [
        "XXXX.X.X",
        "...X.X.X",
        "XXXX.XXX",
        "X....X.X",
        "X....X.X",
        "XXXX.X.X",
        ".....X.X",
        ".....X.X",
        "........",
    ],
    "학": [
        "..X...X.",
        "XXXXX.X.",
        ".XXX..XX",
        "X...X.X.",
        ".XXX..X.",
        "........",
        ".XXXXXX.",
        "......X.",
        "........",
    ],
    "부": [
        ".X...X.",
        ".XXXXX.",
        ".X...X.",
        ".XXXXX.",
        ".......",
        "XXXXXXX",
        "...X...",
        "...X...",
        ".......",
    ],
    "우": [
        "..XXX..",
        ".X...X.",
        ".X...X.",
        "..XXX..",
        ".......",
        "XXXXXXX",
        "...X...",
        "...X...",
        ".......",
    ],
    "갈": [
        "XXXX.X.",
        "...X.XX",
        "...X.X.",
        ".......",
        ".XXXXX.",
        ".....X.",
        ".XXXXX.",
        ".X.....",
        ".XXXXX.",
    ],
    "비": [
        "X...X.X",
        "X...X.X",
        "XXXXX.X",
        "X...X.X",
        "X...X.X",
        "X...X.X",
        "XXXXX.X",
        "......X",
        ".......",
    ],
    "제": [
        "XXXX.X.X",
        "..X..X.X",
        ".X.X.XXX",
        ".X.X.X.X",
        "X..X.X.X",
        "X..X.X.X",
        ".....X.X",
        ".....X.X",
        "........",
    ],
    "점": [
        "XXXX..X",
        "..X...X",
        ".X.X.XX",
        "X...X.X",
        ".......",
        ".XXXXX.",
        ".X...X.",
        ".XXXXX.",
        ".......",
    ],
}

# 10-row uniform sets for words containing 4-tier Hangul syllables (`헬스장`, `봄날커피`)
GLYPHS_10: dict[str, list[str]] = {
    "헬": [
        "..X..X.X",
        "XXXX.X.X",
        ".XX.XXXX",
        ".XX..X.X",
        "........",
        ".XXXXXX.",
        "......X.",
        ".XXXXXX.",
        ".X......",
        ".XXXXXX.",
    ],
    "스": [
        "...XX...",
        "..X..X..",
        ".X....X.",
        ".X....X.",
        "X......X",
        "........",
        "........",
        "XXXXXXXX",
        "........",
        "........",
    ],
    "장": [
        "XXXXX.X.",
        "..X...XX",
        ".X.X..X.",
        "X...X.X.",
        "......X.",
        "........",
        "..XXXX..",
        ".X....X.",
        "..XXXX..",
        "........",
    ],
    "봄": [
        ".X...X.",
        ".XXXXX.",
        ".X...X.",
        ".XXXXX.",
        "...X...",
        "XXXXXXX",
        ".......",
        ".XXXXX.",
        ".X...X.",
        ".XXXXX.",
    ],
    "날": [
        "X....X.",
        "X....XX",
        "XXXX.X.",
        ".....X.",
        ".......",
        ".XXXXX.",
        ".....X.",
        ".XXXXX.",
        ".X.....",
        ".XXXXX.",
    ],
    "커": [
        "XXXXX..X",
        "....X..X",
        ".XXXX..X",
        "....XXXX",
        "....X..X",
        "....X..X",
        "....X..X",
        ".......X",
        ".......X",
        "........",
    ],
    "피": [
        "XXXXX.X",
        ".X..X.X",
        ".X..X.X",
        ".X..X.X",
        ".X..X.X",
        ".X..X.X",
        ".X..X.X",
        "XXXXX.X",
        "......X",
        ".......",
    ],
}

# 12-row bold flagship 1F K-BBQ set (`숯불갈비`)
GLYPHS_12_BBQ: dict[str, list[str]] = {
    "숯": [
        "..XX...",
        ".X..X..",
        "X....X.",
        ".......",
        "XXXXXXX",
        "...X...",
        ".......",
        "...X...",
        ".XXXXX.",
        "..X.X..",
        ".X...X.",
        ".......",
    ],
    "불": [
        ".X...X.",
        ".XXXXX.",
        ".X...X.",
        ".XXXXX.",
        ".......",
        "XXXXXXX",
        "...X...",
        ".XXXXX.",
        ".....X.",
        ".XXXXX.",
        ".X.....",
        ".XXXXX.",
    ],
    "갈": [
        "XXXXX.X.",
        "....X.X.",
        "....X.XX",
        "....X.X.",
        "....X.X.",
        "........",
        ".XXXXXX.",
        "......X.",
        ".XXXXXX.",
        ".X......",
        ".XXXXXX.",
        "........",
    ],
    "비": [
        "X...X.X",
        "X...X.X",
        "X...X.X",
        "XXXXX.X",
        "X...X.X",
        "X...X.X",
        "X...X.X",
        "X...X.X",
        "XXXXX.X",
        "......X",
        "......X",
        ".......",
    ],
}

# 5x6 compact glyphs for vertical projecting side signs (`돌출간판`)
GLYPHS_5: dict[str, list[str]] = {
    "태": ["XX.XX", "X..XX", "XX.XX", "X..XX", "XX.XX", "...XX"],
    "권": ["XXX.X", "..X.X", "XXXXX", ".X..X", ".X...", ".XXXX"],
    "한": [".X.X.", "XX.XX", "XX.X.", "XX.X.", ".X...", ".XXXX"],
    "의": [".XX.X", "X.X.X", ".XX.X", "....X", "XXX.X", "....X"],
    "식": [".X..X", "X.X.X", "....X", ".XXXX", "....X", "....X"],
    "당": ["XX.X.", "X..XX", "XX.X.", ".XXX.", ".X.X.", ".XXX."],
    "헬": [".X.XX", "XX.XX", "XXXX.", ".....", ".XXXX", ".XXXX"],
    "스": ["..X..", ".X.X.", "X...X", ".....", "XXXXX", "....."],
    "독": [".XXX.", ".X...", ".XXX.", "..X..", "XXXXX", ".XXXX"],
    "서": [".X..X", "X.XXX", "X.X.X", "....X", "....X", "....X"],
    "내": ["X.X.X", "X.X.X", "X.XXX", "X.X.X", "XXX.X", "..X.X"],
    "과": ["XXX.X", "..X.X", ".X.XX", "XXXX.", "....X", "....X"],
    "국": [".XXX.", "...X.", "XXXXX", "..X..", ".XXX.", "...X."],
    "수": ["..X..", ".X.X.", "X...X", "XXXXX", "..X..", "..X.."],
    "약": [".X.X.", "XX.XX", ".X.XX", ".....", ".XXXX", "....X"],
    "노": [".X...", ".X...", ".XXX.", "..X..", "XXXXX", "....."],
    "래": ["XX.XX", ".X.XX", "XX.XX", "X..XX", "XX.XX", "...XX"],
    "학": [".X.X.", "XX.XX", "XX.X.", ".....", ".XXXX", "....X"],
    "원": [".XX.X", ".XX.X", "XXX.X", ".X.XX", ".X..X", ".XXX."],
    "피": ["XXX.X", "X.X.X", "X.X.X", "X.X.X", "XXX.X", "....X"],
    "부": ["X.X..", "XXX..", "XXX..", "XXXXX", "..X..", "..X.."],
    "갈": ["XX.X.", ".X.XX", ".....", ".XXXX", "...X.", ".XXXX"],
    "비": ["X.X.X", "XXX.X", "X.X.X", "X.X.X", "XXX.X", "....X"],
    "제": ["XX.XX", ".X.XX", "X..XX", "X..XX", "...XX", "...XX"],
}


def measure_text(text: str, glyph_map: dict[str, list[str]], gap: int = 1) -> int:
    total = 0
    for i, ch in enumerate(text):
        g = glyph_map[ch]
        total += len(g[0])
        if i < len(text) - 1:
            total += gap
    return total


def draw_text(
    cv: Canvas,
    x: int,
    y: int,
    text: str,
    fg: Color,
    shadow: Color | None,
    glyph_map: dict[str, list[str]],
    gap: int = 1,
    clip_y1: int | None = None,
) -> int:
    cx = x
    for ch in text:
        g = glyph_map[ch]
        gw = len(g[0])
        if shadow is not None:
            for ry, row in enumerate(g):
                for rx, cell in enumerate(row):
                    if cell == "X":
                        cv.set(cx + rx + 1, y + ry, shadow)
                        sy = y + ry + 1
                        if clip_y1 is None or sy <= clip_y1:
                            cv.set(cx + rx + 1, sy, shadow)
        for ry, row in enumerate(g):
            for rx, cell in enumerate(row):
                if cell == "X":
                    cv.set(cx + rx, y + ry, fg)
        cx += gw + gap
    return cx


# ---------------------------------------------------------------------------
# Reusable Architectural Components (3/4 Roofs, Rooftop Props, Doors, Signs)
# ---------------------------------------------------------------------------

def draw_urethane_roof(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    green_coat: bool = True,
    parapet_ramp: list[Color] | None = None,
) -> None:
    pr = parapet_ramp or R["concrete"]
    # Outer parapet shell
    cv.rect(x0, y0, x1, y1, pr[3])
    cv.hline(x0, x1, y0, pr[1])
    cv.hline(x0 + 1, x1 - 1, y0 + 1, pr[5])
    cv.vline(x0, y0, y1, pr[1])
    cv.vline(x0 + 1, y0 + 1, y1 - 2, pr[5])
    cv.vline(x0 + 2, y0 + 2, y1 - 2, pr[3])
    cv.vline(x1, y0, y1, pr[0])
    cv.vline(x1 - 1, y0 + 1, y1 - 2, pr[4])
    cv.vline(x1 - 2, y0 + 2, y1 - 2, pr[2])

    # Recessed 3/4 roof deck
    dx0, dy0, dx1, dy1 = x0 + 3, y0 + 3, x1 - 3, y1 - 3
    if green_coat:
        base_hi = R["lawn"][3]
        base_mid = R["lawn"][2]
        base_lo = R["lawn"][1]
        seam = R["foliage"][1]
        shadow = R["foliage"][0]
    else:
        base_hi = R["concrete"][3]
        base_mid = R["pavement"][3]
        base_lo = R["pavement"][2]
        seam = R["pavement"][1]
        shadow = R["pavement"][0]

    for y in range(dy0, dy1 + 1):
        t = (y - dy0) / max(1, dy1 - dy0)
        c = base_hi if t < 0.35 else (base_mid if t < 0.78 else base_lo)
        cv.hline(dx0, dx1, y, c)

    # Subtle waterproof seam grid
    for gy in range(dy0 + 5, dy1, 6):
        cv.hline(dx0, dx1, gy, seam)
    for gx in range(dx0 + 10, dx1, 12):
        cv.vline(gx, dy0, dy1, seam)

    # Top-left sun cast shadow inside rear & left parapet
    cv.hline(dx0, dx1, dy0, shadow)
    cv.hline(dx0, dx1, dy0 + 1, seam)
    cv.vline(dx0, dy0, dy1, shadow)

    # Rainwater drain scuppers at front corners
    cv.rect(dx0 + 1, dy1 - 1, dx0 + 2, dy1, R["kuro"][0])
    cv.rect(dx1 - 2, dy1 - 1, dx1 - 1, dy1, R["kuro"][0])

    # Front cornice ledge stepping out 1px
    cx0, cx1 = max(0, x0 - 1), min(cv.w - 1, x1 + 1)
    cv.hline(cx0, cx1, y1 - 2, pr[-1])
    cv.hline(cx0, cx1, y1 - 1, pr[4])
    cv.hline(cx0, cx1, y1, pr[1])
    for jx in range(cx0 + 14, cx1 - 4, 16):
        cv.set(jx, y1 - 2, pr[3])
        cv.set(jx, y1 - 1, pr[2])


def draw_penthouse(
    cv: Canvas,
    x: int,
    y: int,
    w: int,
    h: int,
    wall_ramp: list[Color],
    cap_ramp: list[Color],
    *,
    has_window: bool = False,
) -> None:
    # Cast shadow to right & bottom on roof deck
    cv.rect(x + w, y + 4, x + w + 3, y + h, R["foliage"][0])
    # Main box
    cv.rect(x, y + 3, x + w - 1, y + h - 1, wall_ramp[4])
    cv.vline(x, y + 3, y + h - 1, wall_ramp[1])
    cv.vline(x + 1, y + 3, y + h - 1, wall_ramp[-2])
    cv.vline(x + w - 1, y + 3, y + h - 1, wall_ramp[1])
    cv.vline(x + w - 2, y + 3, y + h - 1, wall_ramp[2])
    cv.hline(x, x + w - 1, y + h - 1, wall_ramp[1])
    # Roof cap overhang
    cv.rect(x - 1, y, x + w, y + 2, cap_ramp[-2])
    cv.hline(x - 1, x + w, y, cap_ramp[1])
    cv.hline(x, x + w - 1, y + 1, cap_ramp[-1])
    cv.hline(x - 1, x + w, y + 2, cap_ramp[2])
    cv.hline(x, x + w - 1, y + 3, wall_ramp[2])
    # Steel security door
    dx = x + 4 if not has_window else x + 3
    dy = y + h - 10
    cv.rect(dx, dy, dx + 5, y + h - 2, R["steel"][2])
    cv.frame(dx, dy, dx + 5, y + h - 2, R["steel"][0])
    cv.vline(dx + 1, dy + 1, y + h - 3, R["steel"][3])
    cv.set(dx + 4, dy + 4, R["white"][6])
    # Tiny safety lamp above door
    cv.set(dx + 2, dy - 2, R["yellow"][4])
    cv.set(dx + 3, dy - 2, R["orange"][4])
    if has_window and w >= 18:
        wx0 = dx + 8
        cv.rect(wx0, dy + 1, wx0 + 5, dy + 5, R["glass"][2])
        cv.frame(wx0, dy + 1, wx0 + 5, dy + 5, R["white"][5])
        cv.set(wx0 + 1, dy + 2, R["yellow"][4])
        cv.set(wx0 + 2, dy + 2, R["cream"][5])


def draw_water_tank(cv: Canvas, x: int, y: int, blue: bool = True) -> None:
    tr = R["blue"] if blue else R["yellow"]
    # Steel stand legs
    cv.rect(x + 1, y + 12, x + 11, y + 15, R["foliage"][0])
    for lx in (x + 1, x + 4, x + 7, x + 9):
        cv.vline(lx, y + 11, y + 14, R["steel"][1])
    cv.hline(x + 1, x + 9, y + 12, R["steel"][2])
    # Cylindrical ribbed body (11px wide x 11px tall)
    cv.hline(x + 3, x + 7, y, tr[2])
    cv.hline(x + 2, x + 8, y + 1, tr[5])
    for ry in range(y + 2, y + 11):
        cv.set(x, ry, tr[0])
        cv.set(x + 1, ry, tr[3])
        cv.set(x + 2, ry, tr[5])
        cv.set(x + 3, ry, tr[4])
        cv.set(x + 4, ry, tr[3])
        cv.set(x + 5, ry, tr[3])
        cv.set(x + 6, ry, tr[2])
        cv.set(x + 7, ry, tr[2])
        cv.set(x + 8, ry, tr[1])
        cv.set(x + 9, ry, tr[1])
        cv.set(x + 10, ry, tr[0])
        if (ry - y) in (4, 7):
            cv.hline(x + 1, x + 9, ry, tr[1])
            cv.set(x + 2, ry, tr[4])
    cv.hline(x + 1, x + 9, y + 11, tr[0])
    # Vertical level gauge pipe
    cv.vline(x + 7, y + 3, y + 9, R["white"][5])


def draw_ac_unit(cv: Canvas, x: int, y: int, shadow_c: Color) -> None:
    # 11x9 outdoor condenser unit
    cv.rect(x + 2, y + 2, x + 12, y + 9, shadow_c)
    cv.rect(x, y, x + 10, y + 8, R["coolwhite"][4])
    cv.frame(x, y, x + 10, y + 8, R["steel"][1])
    cv.hline(x + 1, x + 9, y + 1, R["white"][6])
    # Dark circular fan grille on left
    cv.rect(x + 1, y + 2, x + 6, y + 7, R["kuro"][1])
    cv.set(x + 1, y + 2, R["steel"][3])
    cv.set(x + 6, y + 2, R["steel"][3])
    cv.set(x + 1, y + 7, R["steel"][3])
    cv.set(x + 6, y + 7, R["steel"][3])
    # Fan crossbars
    cv.set(x + 2, y + 3, R["steel"][4])
    cv.set(x + 5, y + 3, R["steel"][4])
    cv.set(x + 3, y + 4, R["steel"][5])
    cv.set(x + 4, y + 5, R["steel"][4])
    cv.set(x + 2, y + 6, R["steel"][4])
    cv.set(x + 5, y + 6, R["steel"][4])
    # Louvers & red/blue badge on right
    cv.set(x + 8, y + 2, R["red"][3])
    cv.set(x + 9, y + 2, R["blue"][3])
    cv.hline(x + 8, x + 9, y + 4, R["steel"][2])
    cv.hline(x + 8, x + 9, y + 6, R["steel"][2])


def draw_signband(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    bg: Color,
    border_hi: Color,
    border_lo: Color,
    outer: Color,
) -> None:
    cv.rect(x0, y0, x1, y1, bg)
    cv.frame(x0, y0, x1, y1, outer)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, border_hi)
    cv.vline(x0 + 1, y0 + 1, y1 - 1, border_hi)
    cv.hline(x0 + 1, x1 - 1, y1 - 1, border_lo)
    cv.vline(x1 - 1, y0 + 1, y1 - 1, border_lo)


def draw_projecting_sign(
    cv: Canvas,
    x0: int,
    y0: int,
    y1: int,
    char_top: str,
    char_bot: str,
    bg: Color,
    border: Color,
    fg: Color,
    accent: Color,
    pipe_x: int,
) -> None:
    # Steel mounting brackets connecting to facade drainpipe
    cv.hline(pipe_x, x0, y0 + 3, R["steel"][2])
    cv.hline(pipe_x, x0, y1 - 3, R["steel"][2])
    x1 = x0 + 6
    cv.rect(x0, y0, x1, y1, bg)
    cv.frame(x0, y0, x1, y1, border)
    # 2 stacked 5x6 Hangul characters
    for idx, ch in enumerate((char_top, char_bot)):
        gy = y0 + 2 + idx * 7
        g = GLYPHS_5[ch]
        for ry, row in enumerate(g):
            for rx, cell in enumerate(row):
                if cell == "X":
                    cv.set(x0 + 1 + rx, gy + ry, fg)
    if y1 - y0 >= 18:
        cv.hline(x0 + 1, x1 - 1, y1 - 2, accent)


def draw_double_glass_door(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    frame_ramp: list[Color],
    *,
    transom_c: Color | None = None,
) -> None:
    # Outer metallic portal frame (exact dx alignment inside x0..x1)
    cv.rect(x0, y0, x1, y1, frame_ramp[2])
    cv.frame(x0, y0, x1, y1, frame_ramp[0])
    cv.hline(x0 + 1, x1 - 1, y0 + 1, frame_ramp[5])
    cv.vline(x0 + 1, y0 + 1, y1 - 1, frame_ramp[4])
    cv.vline(x1 - 1, y0 + 1, y1 - 1, frame_ramp[3])

    gy0 = y0 + 2
    if transom_c is not None and (y1 - y0) >= 17:
        cv.rect(x0 + 2, y0 + 2, x1 - 2, y0 + 4, transom_c)
        cv.hline(x0 + 2, x1 - 2, y0 + 5, frame_ramp[4])
        gy0 = y0 + 6

    mid = (x0 + x1) // 2
    # Left & right glass leaves
    for lx0, lx1 in ((x0 + 2, mid - 1), (mid + 1, x1 - 2)):
        cv.rect(lx0, gy0, lx1, y1 - 2, R["glass"][1])
        cv.frame(lx0, gy0, lx1, y1 - 2, frame_ramp[3])
        # Interior top glow
        if lx1 - lx0 >= 4:
            cv.hline(lx0 + 1, lx1 - 1, gy0 + 1, R["cream"][4])
        # Diagonal sky reflection streaks
        for d in range(min(5, lx1 - lx0 - 1)):
            cv.set(lx0 + 1 + d, gy0 + 3 + d, R["glass"][5])
            cv.set(lx0 + 1 + d, gy0 + 4 + d, R["glass"][3])

    # Center meeting stile + stainless vertical pull handles
    cv.vline(mid, gy0, y1 - 2, frame_ramp[1])
    hy0 = (gy0 + y1) // 2 - 2
    cv.vline(mid - 2, hy0, hy0 + 3, R["white"][6])
    cv.vline(mid + 2, hy0, hy0 + 3, R["white"][6])

    # Threshold mat
    cv.hline(x0 + 1, x1 - 1, y1 - 1, frame_ramp[4])
    cv.hline(x0 + 3, x1 - 3, y1, R["teal"][2])


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-sangga3-A.png (80x128, 5x8 tiles)
#    3-story neighborhood sangga A: green urethane roof + blue water tank,
#    3F blue `태권도`, 2F white/green `한의원`, 1F orange `백반식당` + glass doors (dx=2)
#    + stacked vertical side projecting signs.
# ---------------------------------------------------------------------------

def build_sangga3_a() -> Canvas:
    cv = Canvas(80, 128)
    bx0, bx1 = 2, 70  # Main building width, right side signs at 72..78

    # 3/4 green urethane roof (y=6..34) + protruding penthouse & blue water tank (y=1..22)
    draw_urethane_roof(cv, bx0, 6, bx1, 34, green_coat=True, parapet_ramp=R["concrete"])
    draw_penthouse(cv, 7, 2, 18, 19, R["concrete"], R["coolwhite"])
    draw_water_tank(cv, 52, 1, blue=True)
    # Copper pipe from water tank + 2 AC units
    cv.hline(26, 52, 14, R["orange"][3])
    draw_ac_unit(cv, 28, 12, R["foliage"][0])
    draw_ac_unit(cv, 40, 15, R["foliage"][0])

    # Main concrete/tile facade body (y=35..125)
    for y in range(35, 126):
        c = R["concrete"][4] if (y % 8 != 0) else R["concrete"][3]
        cv.hline(bx0, bx1, y, c)
    cv.vline(bx0, 35, 125, R["concrete"][1])
    cv.vline(bx0 + 1, 35, 125, R["concrete"][5])
    cv.vline(bx1, 35, 125, R["concrete"][0])
    cv.vline(bx1 - 1, 35, 125, R["concrete"][2])
    cv.hline(bx0 + 1, bx1 - 1, 35, R["concrete"][1])

    # Vertical rainwater downpipe on right pier
    px = 67
    cv.vline(px, 35, 124, R["steel"][4])
    cv.vline(px + 1, 35, 124, R["steel"][2])
    for clamp_y in range(42, 122, 14):
        cv.hline(px - 1, px + 2, clamp_y, R["steel"][5])

    # --- 3F: Taekwondo Dojang (y=37..63) ---
    for wx in (6, 26, 46):
        cv.rect(wx, 37, wx + 17, 49, R["steel"][1])
        cv.frame(wx + 1, 38, wx + 16, 48, R["coolwhite"][5])
        # Bright dojang interior: cream wall, blue/red mats, Taegeukgi on middle bay
        cv.rect(wx + 2, 39, wx + 15, 45, R["cream"][6])
        cv.rect(wx + 2, 46, wx + 8, 47, R["blue"][3])
        cv.rect(wx + 9, 46, wx + 15, 47, R["red"][3])
        cv.vline(wx + 8, 39, 47, R["coolwhite"][4])
        if wx == 26:
            # Tiny Korean flag on wall
            cv.rect(wx + 4, 40, wx + 7, 42, R["white"][6])
            cv.set(wx + 5, 41, R["red"][3])
            cv.set(wx + 6, 41, R["blue"][3])
            # Punching bag on right pane
            cv.rect(wx + 11, 40, wx + 13, 45, R["red"][2])
        else:
            # Kicking target pads / warm ceiling tubes
            cv.hline(wx + 3, wx + 6, 40, R["white"][6])
            cv.hline(wx + 10, wx + 14, 40, R["white"][6])
            cv.rect(wx + 4, 43, wx + 6, 45, R["white"][5])
            cv.set(wx + 5, 42, R["cream"][3])

    # 3F Blue Hangul Signband: `태권도` (y=51..63)
    draw_signband(cv, 5, 51, 64, 63, R["blue"][2], R["blue"][4], R["blue"][1], R["navy"][0])
    # Taegeuk roundel emblem on left
    cv.rect(9, 54, 14, 57, R["red"][3])
    cv.rect(9, 57, 14, 60, R["blue"][4])
    cv.set(9, 54, R["blue"][2])
    cv.set(14, 54, R["blue"][2])
    cv.set(9, 60, R["blue"][2])
    cv.set(14, 60, R["blue"][2])
    cv.set(11, 57, R["red"][3])
    cv.set(12, 56, R["blue"][4])
    draw_text(cv, 21, 53, "태권도", R["white"][6], R["navy"][0], GLYPHS_9, gap=3, clip_y1=61)
    # Yellow/black belt stripes on right
    cv.hline(52, 60, 55, R["yellow"][4])
    cv.hline(52, 60, 57, R["white"][6])
    cv.hline(52, 60, 59, R["kuro"][0])
    cv.hline(5, 64, 64, R["concrete"][1])

    # --- 2F: Oriental Medicine Clinic `한의원` (y=66..93) ---
    for wx in (6, 26, 46):
        cv.rect(wx, 66, wx + 17, 78, R["steel"][1])
        cv.frame(wx + 1, 67, wx + 16, 77, R["white"][5])
        cv.rect(wx + 2, 68, wx + 15, 76, R["cream"][5])
        # Wooden herbal medicine drawer cabinet (`약장`)
        cv.rect(wx + 3, 69, wx + 9, 75, R["wood"][3])
        for dy in (70, 72, 74):
            for dx in (wx + 4, wx + 6, wx + 8):
                cv.set(dx, dy, R["yellow"][4])
        # Green plant & warm consultation desk
        cv.rect(wx + 11, 73, wx + 14, 75, R["cedar"][4])
        cv.rect(wx + 12, 70, wx + 14, 72, R["foliage"][4])
        cv.vline(wx + 10, 68, 76, R["white"][4])

    # 2F White/Green Hangul Signband: `한의원` (y=80..92)
    draw_signband(cv, 5, 80, 64, 92, R["white"][6], R["green"][4], R["green"][2], R["green"][0])
    # Green herbal leaf / cross medallion on left
    cv.rect(9, 83, 15, 89, R["green"][3])
    cv.hline(10, 14, 86, R["white"][6])
    cv.vline(12, 84, 88, R["white"][6])
    draw_text(cv, 20, 82, "한의원", R["green"][1], R["coolwhite"][3], GLYPHS_9, gap=2, clip_y1=90)
    # Herbal accent bars on right
    cv.hline(51, 60, 84, R["green"][3])
    cv.hline(51, 57, 87, R["wood"][4])
    cv.hline(5, 64, 93, R["concrete"][1])

    # --- 1F: Baekban Diner `백반식당` + Glass Doors (dx=2: x=32..47) ---
    cv.rect(bx0, 94, bx1, 125, R["stone"][2])
    cv.vline(bx0, 94, 125, R["stone"][0])
    cv.vline(bx1, 94, 125, R["stone"][0])

    # 1F Warm Orange Signband: `백반식당` (y=95..107)
    draw_signband(cv, 5, 95, 64, 107, R["orange"][3], R["yellow"][4], R["orange"][1], R["wood"][0])
    # Steaming rice bowl icon on left
    cv.hline(9, 13, 101, R["white"][6])
    cv.hline(8, 14, 102, R["white"][6])
    cv.hline(9, 13, 103, R["coolwhite"][4])
    cv.set(10, 99, R["yellow"][5])
    cv.set(12, 98, R["yellow"][5])
    draw_text(cv, 18, 97, "백반식당", R["white"][6], R["orange"][0], GLYPHS_9, gap=2, clip_y1=105)

    # Left restaurant storefront window (x=6..29, y=109..124)
    cv.rect(6, 109, 29, 124, R["wood"][2])
    cv.rect(8, 111, 27, 121, R["cream"][5])
    # Orange & cream short noren/valance at top of window
    for sx in range(8, 28, 4):
        cv.rect(sx, 111, sx + 1, 113, R["orange"][3])
        cv.rect(sx + 2, 111, sx + 3, 113, R["cream"][6])
    # Warm dining tables + soup bowls inside
    cv.rect(10, 118, 16, 120, R["cedar"][3])
    cv.rect(19, 118, 25, 120, R["cedar"][3])
    cv.set(12, 117, R["white"][6])
    cv.set(14, 117, R["red"][3])
    cv.set(21, 117, R["white"][6])
    cv.set(23, 117, R["foliage"][4])
    cv.set(13, 115, R["yellow"][4])
    cv.set(22, 115, R["yellow"][4])

    # Central Glass Entrance Doors at dx=2 (x=31..48 -> leaves 33..39 & 41..46)
    draw_double_glass_door(cv, 31, 109, 48, 125, R["steel"], transom_c=R["glass"][4])

    # Right directory plaque, meter & potted plant (x=51..65)
    cv.rect(51, 110, 57, 119, R["steel"][1])
    cv.frame(51, 110, 57, 119, R["steel"][4])
    cv.hline(52, 56, 112, R["blue"][4])
    cv.hline(52, 56, 114, R["green"][4])
    cv.hline(52, 56, 116, R["orange"][4])
    # Potted shrub by entrance
    cv.rect(59, 120, 64, 124, R["brick"][4])
    cv.hline(58, 65, 120, R["brick"][5])
    cv.rect(59, 116, 64, 119, R["foliage"][4])
    cv.hline(60, 63, 115, R["foliage"][5])

    # Ground sidewalk step & cast shadow (y=126..127)
    cv.hline(bx0, bx1 + 2, 126, R["pavement"][4])
    cv.hline(31, 48, 126, R["pavement"][5])
    cv.hline(bx0 + 1, bx1 + 3, 127, R["pavement"][0])

    # Stacked vertical side projecting signs (`돌출간판`, x=72..78)
    draw_projecting_sign(
        cv, 72, 39, 58, "태", "권", R["blue"][2], R["blue"][4], R["white"][6], R["yellow"][4], px + 1
    )
    draw_projecting_sign(
        cv, 72, 62, 81, "한", "의", R["white"][6], R["green"][3], R["green"][1], R["green"][3], px + 1
    )
    draw_projecting_sign(
        cv, 72, 85, 104, "식", "당", R["orange"][3], R["yellow"][4], R["white"][6], R["cream"][6], px + 1
    )
    return cv


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-sangga3-B.png (80x128, 5x8 tiles)
#    3-story red-brick sangga-jutaek B: urethane roof with rooftop room &
#    red chili drying mat, 3F residential veranda windows, 2F warm yellow
#    Hangul sign (`피아노`), 1F crimson awning (`반찬·국수`) + storefront & door (dx=2).
# ---------------------------------------------------------------------------

def build_sangga3_b() -> Canvas:
    cv = Canvas(80, 128)
    bx0, bx1 = 2, 77

    # 3/4 green urethane roof (y=6..34) with brick parapet cap
    draw_urethane_roof(cv, bx0, 6, bx1, 34, green_coat=True, parapet_ramp=R["stone"])

    # Cozy Korean rooftop room (`옥탑방`) on upper-right (x=49..71, y=1..22)
    draw_penthouse(cv, 49, 1, 22, 21, R["cream"], R["tile"], has_window=True)

    # Woven straw mat (`고추 말리기 돗자리`, x=9..38, y=13..28) covered with drying red chilies!
    cv.rect(10, 14, 39, 29, R["foliage"][0])  # mat shadow
    cv.rect(9, 13, 38, 28, R["straw"][4])
    cv.frame(9, 13, 38, 28, R["straw"][2])
    cv.hline(10, 37, 14, R["straw"][5])
    # Red chili pepper clusters + green stems across the mat
    for cy in range(16, 27, 2):
        for cx in range(11, 36, 3):
            offset = (cy // 2) % 2
            px_x = cx + offset
            cv.set(px_x, cy, R["red"][3])
            cv.set(px_x + 1, cy, R["red"][2] if (cx + cy) % 2 == 0 else R["red"][4])
            if (cx + cy) % 5 == 0:
                cv.set(px_x, cy - 1, R["foliage"][3])
    # Small blue plastic basket beside mat
    cv.rect(41, 22, 46, 27, R["blue"][3])
    cv.hline(41, 46, 22, R["blue"][5])
    cv.hline(42, 45, 23, R["red"][3])

    # Red-brick facade body (y=35..125) with staggered running-bond mortar texture
    for y in range(35, 126):
        row_shade = R["brick"][3] if y % 2 == 0 else R["brick"][4]
        cv.hline(bx0, bx1, y, row_shade)
        if y % 3 == 0:
            cv.hline(bx0 + 1, bx1 - 1, y, R["brick"][2])
        else:
            phase = ((y // 3) % 2) * 3
            for mx in range(bx0 + 2 + phase, bx1 - 1, 6):
                cv.set(mx, y, R["stone"][3])
                if mx + 1 < bx1:
                    cv.set(mx + 1, y, R["brick"][5])

    # Left sunlit brick quoin & right shaded brick quoin + yellow city-gas pipe
    cv.vline(bx0, 35, 125, R["brick"][0])
    cv.vline(bx0 + 1, 35, 125, R["brick"][5])
    cv.vline(bx1, 35, 125, R["brick"][0])
    cv.vline(bx1 - 1, 35, 125, R["brick"][1])
    cv.hline(bx0 + 1, bx1 - 1, 35, R["brick"][1])
    # Concrete floor belt courses
    cv.hline(bx0, bx1, 62, R["stone"][5])
    cv.hline(bx0, bx1, 63, R["brick"][1])
    cv.hline(bx0, bx1, 92, R["stone"][5])
    cv.hline(bx0, bx1, 93, R["brick"][1])

    # --- 3F: Residential Veranda Windows (`상가주택 3층 살림집`, y=38..60) ---
    # Two wide residential balcony windows + smaller bedroom window
    for wx0, wx1 in ((6, 36), (40, 70)):
        # Stone lintel & sill
        cv.hline(wx0 - 1, wx1 + 1, 37, R["stone"][5])
        cv.hline(wx0 - 1, wx1 + 1, 59, R["stone"][5])
        cv.hline(wx0 - 1, wx1 + 1, 60, R["brick"][1])
        # White PVC sliding veranda frame
        cv.rect(wx0, 38, wx1, 58, R["white"][5])
        cv.frame(wx0, 38, wx1, 58, R["steel"][1])
        mid = (wx0 + wx1) // 2
        cv.vline(mid, 39, 57, R["white"][5])
        # Cozy residential interior: warm cream curtains, lamp, laundry/plants
        cv.rect(wx0 + 2, 40, mid - 1, 56, R["glass"][2])
        cv.rect(mid + 1, 40, wx1 - 2, 56, R["glass"][1])
        # Drapes at outer edges
        cv.rect(wx0 + 2, 40, wx0 + 5, 55, R["cream"][5])
        cv.rect(wx1 - 5, 40, wx1 - 2, 55, R["cream"][4])
        if wx0 == 6:
            # Drying laundry shirts + potted plant on left veranda
            cv.rect(wx0 + 8, 44, wx0 + 11, 48, R["white"][6])
            cv.rect(wx0 + 13, 44, wx0 + 16, 48, R["pink"][4])
            cv.hline(wx0 + 7, wx0 + 17, 43, R["steel"][4])
            cv.rect(mid + 3, 50, mid + 8, 55, R["foliage"][4])
        else:
            # Warm living room pendant light & flower pots
            cv.rect(wx0 + 7, 41, wx0 + 10, 43, R["yellow"][5])
            cv.rect(wx0 + 6, 51, wx0 + 11, 55, R["foliage"][3])
            cv.set(wx0 + 8, 50, R["red"][4])
            cv.rect(mid + 3, 51, mid + 7, 55, R["foliage"][4])

        # Wrought-iron balcony safety railing along lower half (y=51..58)
        cv.hline(wx0 + 1, wx1 - 1, 51, R["steel"][1])
        cv.hline(wx0 + 1, wx1 - 1, 57, R["steel"][1])
        for rx in range(wx0 + 3, wx1 - 1, 3):
            cv.vline(rx, 51, 57, R["steel"][2])

    # --- 2F: Piano Academy (`피아노`, y=65..91) ---
    for wx in (6, 29, 52):
        cv.hline(wx - 1, wx + 19, 65, R["stone"][5])
        cv.rect(wx, 66, wx + 18, 77, R["steel"][1])
        cv.frame(wx + 1, 67, wx + 17, 76, R["white"][5])
        cv.rect(wx + 2, 68, wx + 16, 75, R["cream"][5])
        # Upright piano inside each practice room (dark wood case + white/dark key strip)
        cv.rect(wx + 3, 70, wx + 10, 75, R["darkwood"][2])
        cv.hline(wx + 4, wx + 9, 73, R["white"][6])
        cv.set(wx + 5, 73, R["kuro"][0])
        cv.set(wx + 8, 73, R["kuro"][0])
        # Warm practice light + music shelf
        cv.set(wx + 7, 68, R["yellow"][4])
        cv.rect(wx + 12, 70, wx + 15, 75, R["cedar"][3])
        cv.hline(wx + 13, wx + 14, 71, R["blue"][4])
        cv.hline(wx + 13, wx + 14, 73, R["red"][4])

    # 2F Warm Yellow Hangul Signband: `피아노` (y=79..91)
    draw_signband(cv, 6, 79, 73, 91, R["yellow"][4], R["yellow"][5], R["yellow"][2], R["wood"][0])
    # Miniature piano keyboard motif on left of sign
    cv.rect(10, 82, 20, 88, R["white"][6])
    cv.frame(10, 82, 20, 88, R["kuro"][0])
    for kx in (12, 14, 17, 19):
        cv.vline(kx, 82, 85, R["kuro"][0])
    draw_text(cv, 26, 81, "피아노", R["darkwood"][0], R["yellow"][5], GLYPHS_9, gap=3, clip_y1=89)
    # Music note motif on right of sign
    cv.rect(61, 86, 62, 87, R["red"][2])
    cv.vline(62, 82, 86, R["red"][2])
    cv.hline(62, 66, 82, R["red"][2])
    cv.vline(66, 82, 86, R["red"][2])
    cv.rect(65, 86, 66, 87, R["red"][2])

    # --- 1F: Crimson Sign & Awning `반찬·국수` + Storefront & Door (dx=2: x=32..47) ---
    # 1F Crimson Hangul Signband (y=94..105)
    draw_signband(cv, 5, 94, 74, 105, R["maple"][3], R["red"][4], R["maple"][1], R["maple"][0])
    # Noodle bowl icon on left
    cv.hline(9, 14, 100, R["white"][6])
    cv.hline(10, 13, 101, R["yellow"][4])
    cv.set(11, 98, R["cream"][6])
    cv.set(13, 97, R["cream"][6])
    draw_text(cv, 19, 96, "반찬·국수", R["white"][6], R["maple"][0], GLYPHS_9, gap=2, clip_y1=103)

    # Crimson sloped striped fabric awning with scalloped valance (y=106..111)
    for ay in range(106, 110):
        dx_step = 1 if ay >= 108 else 0
        for ax in range(4 - dx_step, 75 + dx_step + 1):
            stripe = ((ax // 3) % 2 == 0)
            if stripe:
                c = R["red"][3] if ay < 108 else R["red"][2]
            else:
                c = R["maple"][4] if ay < 108 else R["cream"][5]
            cv.set(ax, ay, c)
    # Scalloped awning fringe + shadow under awning
    for ax in range(3, 77):
        if ax % 4 != 0:
            cv.set(ax, 110, R["maple"][2] if (ax // 3) % 2 == 0 else R["cream"][4])
        cv.set(ax, 111, R["brick"][0])

    # Left glass storefront: Banchan side-dish counter (`x=6..30, y=112..124`)
    cv.rect(6, 112, 30, 124, R["wood"][2])
    cv.rect(8, 113, 28, 121, R["cream"][5])
    # Refrigerated stainless banchan showcase with colorful trays
    cv.rect(9, 117, 27, 121, R["steel"][5])
    cv.hline(9, 27, 117, R["white"][6])
    for tx, tc in ((10, R["red"][3]), (14, R["foliage"][4]), (18, R["yellow"][4]), (22, R["orange"][3])):
        cv.rect(tx, 118, tx + 2, 119, tc)
    cv.set(14, 114, R["yellow"][4])
    cv.set(23, 114, R["yellow"][4])

    # Central Glass Door at dx=2 (`x=32..47`, y=112..125)
    draw_double_glass_door(cv, 32, 112, 47, 125, R["wood"], transom_c=None)

    # Right glass storefront: Noodle broth counter & dining bar (`x=49..73, y=112..124`)
    cv.rect(49, 112, 73, 124, R["wood"][2])
    cv.rect(51, 113, 71, 121, R["cream"][4])
    # Large silver broth pot with steam + wooden noodle counter
    cv.rect(53, 116, 58, 119, R["steel"][4])
    cv.hline(53, 58, 116, R["white"][6])
    cv.set(55, 114, R["white"][5])
    cv.set(57, 115, R["white"][5])
    cv.rect(51, 119, 71, 121, R["cedar"][3])
    cv.rect(62, 117, 64, 118, R["white"][6])
    cv.rect(67, 117, 69, 118, R["white"][6])

    # Yellow city-gas pipe & grey gas meter on right brick pier
    cv.vline(75, 36, 123, R["yellow"][3])
    cv.rect(74, 88, 76, 91, R["steel"][4])

    # Sidewalk step & ground contact shadow
    cv.hline(bx0, bx1, 126, R["pavement"][4])
    cv.hline(32, 47, 126, R["pavement"][5])
    cv.hline(bx0 + 1, bx1 + 1, 127, R["pavement"][0])
    return cv


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-sangga3-C.png (80x128, 5x8 tiles)
#    3-story granite corner sangga C: grey flat roof with 3 AC units,
#    3F navy `당구장`, 2F teal `치과`, 1F dark charcoal & amber Korean BBQ
#    sign (`숯불갈비`) + silver exhaust duct + double glass door (dx=2).
# ---------------------------------------------------------------------------

def build_sangga3_c() -> Canvas:
    cv = Canvas(80, 128)
    bx0, bx1 = 2, 72  # Right edge carries prominent silver spiral exhaust duct at x=71..78

    # Grey flat 3/4 concrete roof (y=5..33) with 3 AC units + roof access hatch
    draw_urethane_roof(cv, bx0, 5, bx1, 33, green_coat=False, parapet_ramp=R["stone"])
    # 3 crisp AC outdoor units lined up with copper refrigerant manifold
    cv.hline(12, 54, 21, R["orange"][3])
    draw_ac_unit(cv, 9, 11, R["pavement"][0])
    draw_ac_unit(cv, 24, 11, R["pavement"][0])
    draw_ac_unit(cv, 39, 11, R["pavement"][0])
    # Sloped steel roof hatch on right of deck
    cv.rect(54, 14, 65, 24, R["steel"][3])
    cv.frame(54, 14, 65, 24, R["steel"][0])
    cv.hline(55, 64, 15, R["steel"][5])
    cv.set(63, 19, R["yellow"][4])

    # Speckled Korean granite corner facade (y=34..92)
    for y in range(34, 93):
        for x in range(bx0, bx1 + 1):
            base = R["stone"][5] if (x + y * 3) % 7 != 0 else R["concrete"][4]
            if (x * 5 + y * 7) % 19 == 0:
                base = R["stone"][3]
            elif (x * 3 + y * 11) % 23 == 0:
                base = R["stone"][6]
            cv.set(x, y, base)
        if y % 8 == 0:
            cv.hline(bx0 + 1, bx1 - 1, y, R["stone"][3])

    # Corner granite beveled quoin blocks on left & right edges
    for qy in range(35, 92, 6):
        cv.rect(bx0 + 1, qy, bx0 + 4, qy + 4, R["stone"][6])
        cv.hline(bx0 + 1, bx0 + 4, qy + 4, R["stone"][3])
        cv.rect(bx1 - 4, qy, bx1 - 1, qy + 4, R["stone"][4])
        cv.hline(bx1 - 4, bx1 - 1, qy + 4, R["stone"][2])
    cv.vline(bx0, 34, 92, R["stone"][1])
    cv.vline(bx1, 34, 92, R["stone"][0])
    cv.hline(bx0 + 1, bx1 - 1, 34, R["stone"][1])

    # --- 3F: Billiard Hall `당구장` (y=36..62) ---
    for wx in (7, 27, 47):
        cv.rect(wx, 36, wx + 17, 48, R["kuro"][1])
        cv.frame(wx, 36, wx + 17, 48, R["steel"][1])
        cv.frame(wx + 1, 37, wx + 16, 47, R["steel"][4])
        # Cozy dark hall + glowing green pool table + warm cone lamp + colored balls
        cv.rect(wx + 2, 38, wx + 15, 46, R["kuro"][0])
        cv.hline(wx + 6, wx + 11, 39, R["orange"][4])
        cv.hline(wx + 7, wx + 10, 38, R["yellow"][5])
        cv.rect(wx + 3, 43, wx + 14, 46, R["wood"][3])
        cv.rect(wx + 4, 43, wx + 13, 45, R["green"][3])
        cv.set(wx + 6, 44, R["white"][6])
        cv.set(wx + 9, 44, R["red"][4])
        cv.set(wx + 11, 44, R["yellow"][4])

    # 3F Navy Hangul Signband: `당구장` (y=50..62)
    draw_signband(cv, 6, 50, 66, 62, R["navy"][1], R["navy"][4], R["navy"][0], R["kuro"][0])
    # 3-ball billiard icon (red, yellow, white balls + diagonal cue stick)
    cv.rect(10, 54, 11, 55, R["red"][3])
    cv.rect(13, 56, 14, 57, R["yellow"][4])
    cv.rect(10, 58, 11, 59, R["white"][6])
    for d in range(5):
        cv.set(15 + d, 59 - d, R["cedar"][5])
    draw_text(cv, 24, 52, "당구장", R["white"][6], R["navy"][0], GLYPHS_9, gap=3, clip_y1=60)
    cv.hline(54, 62, 55, R["green"][4])
    cv.hline(54, 62, 58, R["yellow"][4])
    cv.hline(6, 66, 63, R["stone"][2])

    # --- 2F: Dental Clinic `치과` (y=65..91) ---
    for wx in (7, 27, 47):
        cv.rect(wx, 65, wx + 17, 77, R["steel"][1])
        cv.frame(wx + 1, 66, wx + 16, 76, R["coolwhite"][5])
        # Bright sterile dental clinic interior + teal dental chair + overhead lamp
        cv.rect(wx + 2, 67, wx + 15, 75, R["coolwhite"][5])
        cv.hline(wx + 2, wx + 15, 67, R["teal"][4])
        cv.rect(wx + 4, 72, wx + 10, 74, R["teal"][3])
        cv.rect(wx + 3, 70, wx + 5, 72, R["teal"][4])
        cv.hline(wx + 8, wx + 11, 69, R["steel"][3])
        cv.set(wx + 8, 70, R["yellow"][5])
        cv.rect(wx + 12, 70, wx + 14, 75, R["white"][6])

    # 2F Teal Hangul Signband: `치과` (y=79..91)
    draw_signband(cv, 6, 79, 66, 91, R["teal"][2], R["teal"][4], R["teal"][1], R["teal"][0])
    # Clean white molar tooth icon on left
    cv.rect(11, 82, 16, 85, R["white"][6])
    cv.set(13, 82, R["teal"][2])
    cv.rect(11, 86, 12, 88, R["white"][6])
    cv.rect(15, 86, 16, 88, R["white"][6])
    draw_text(cv, 24, 81, "치과", R["white"][6], R["teal"][0], GLYPHS_9, gap=4, clip_y1=89)
    cv.hline(48, 61, 84, R["teal"][5])
    cv.hline(48, 57, 87, R["white"][6])

    # --- 1F: Dark Charcoal & Amber K-BBQ `숯불갈비` + Door (dx=2) + Silver Exhaust Duct ---
    # Dark charcoal slate cladding on 1F (y=93..125)
    for y in range(93, 126):
        cv.hline(bx0, bx1, y, R["kuro"][1] if y % 4 != 0 else R["kuro"][2])
    cv.vline(bx0, 93, 125, R["kuro"][0])
    cv.vline(bx0 + 1, 93, 125, R["kuro"][3])
    cv.vline(bx1, 93, 125, R["kuro"][0])

    # 1F Dark Charcoal & Glowing Amber Signband: `숯불갈비` (y=94..108, 12-row bold Hangul)
    draw_signband(cv, 5, 94, 67, 108, R["kuro"][0], R["orange"][4], R["orange"][2], R["wood"][0])
    # Glowing charcoal grill flame emblem on left
    cv.hline(9, 14, 105, R["steel"][4])
    cv.hline(10, 13, 104, R["red"][3])
    cv.rect(10, 101, 13, 103, R["orange"][4])
    cv.rect(11, 99, 12, 101, R["yellow"][5])
    draw_text(cv, 19, 96, "숯불갈비", R["yellow"][5], R["orange"][1], GLYPHS_12_BBQ, gap=2, clip_y1=106)
    # Warm amber decorative corner ticks on right
    cv.rect(59, 98, 63, 100, R["orange"][4])
    cv.rect(59, 102, 63, 104, R["red"][3])

    # Left & Right 1F K-BBQ dining windows with hanging copper smoke hoods!
    for wx0, wx1 in ((6, 29), (50, 67)):
        cv.rect(wx0, 110, wx1, 124, R["darkwood"][2])
        cv.frame(wx0, 110, wx1, 124, R["kuro"][0])
        cv.rect(wx0 + 2, 112, wx1 - 2, 121, R["wood"][2])
        # Hanging silver/copper BBQ exhaust pipes over glowing grill tables
        mid_w = (wx0 + wx1) // 2
        for tx in ([wx0 + 5, wx1 - 6] if (wx1 - wx0) > 18 else [mid_w]):
            cv.vline(tx, 112, 116, R["steel"][5])
            cv.hline(tx - 1, tx + 1, 117, R["orange"][4])
            cv.rect(tx - 2, 119, tx + 2, 121, R["cedar"][4])
            cv.set(tx, 118, R["yellow"][5])

    # Double Glass Entrance Door at exact dx=2 (`x=31..48`, y=110..125)
    draw_double_glass_door(cv, 31, 110, 48, 125, R["steel"], transom_c=R["orange"][3])

    # Prominent Silver Spiral Exhaust Duct (`은색 배기덕트`) from 1F kitchen hood to above roof!
    # Horizontal elbow exiting 1F BBQ wall at y=102..106 into vertical riser x=72..77 (y=1..106)
    cv.rect(68, 102, 74, 106, R["steel"][4])
    cv.hline(68, 74, 102, R["steel"][6])
    cv.hline(68, 74, 106, R["steel"][1])
    for dy in range(2, 107):
        cv.set(72, dy, R["steel"][1])
        cv.set(73, dy, R["steel"][4])
        cv.set(74, dy, R["steel"][6])
        cv.set(75, dy, R["steel"][5])
        cv.set(76, dy, R["steel"][3])
        cv.set(77, dy, R["steel"][1])
        if dy % 6 == 0:
            # Spiral seam & wall mounting clamp
            cv.hline(73, 76, dy, R["steel"][2])
            if 34 <= dy <= 100 and dy % 18 == 0:
                cv.hline(70, 72, dy, R["steel"][3])
    # Conical rain cap at top of silver exhaust chimney (y=0..2)
    cv.hline(71, 78, 1, R["steel"][6])
    cv.hline(72, 77, 0, R["steel"][4])
    cv.hline(71, 78, 2, R["steel"][1])

    # Sidewalk step & ground shadow
    cv.hline(bx0, bx1 + 2, 126, R["pavement"][4])
    cv.hline(31, 48, 126, R["pavement"][5])
    cv.hline(bx0 + 1, bx1 + 3, 127, R["pavement"][0])
    return cv


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-sangga5-A.png (96x160, 6x10 tiles)
#    5-story Korean commercial sangga building A: flat roof with cooling tower
#    & telecom pole, colorful floor-by-floor horizontal Hangul signbands
#    (5F fitness `헬스장`, 4F studyroom `독서실`, 3F clinic `내과의원`, 2F restaurant
#    `손칼국수`) + vertical side sign stack, 1F pharmacy `약국` & central glass
#    building entrance (dx=2..3 -> x=32..63).
# ---------------------------------------------------------------------------

def build_sangga5_a() -> Canvas:
    cv = Canvas(96, 160)
    bx0, bx1 = 2, 86  # Right vertical side sign stack at x=88..94

    # Flat 3/4 concrete roof (y=7..36)
    draw_urethane_roof(cv, bx0, 7, bx1, 36, green_coat=False, parapet_ramp=R["concrete"])

    # Elevator penthouse on rear-left (x=7..25, y=3..22)
    draw_penthouse(cv, 7, 3, 18, 19, R["concrete"], R["steel"])

    # Cylindrical/tapered FRP Cooling Tower (`냉각탑`, x=32..49, y=2..23)
    cv.rect(34, 16, 52, 24, R["pavement"][0])  # cast shadow
    # Louvered intake base
    cv.rect(33, 15, 48, 22, R["tile"][3])
    cv.frame(33, 15, 48, 22, R["tile"][0])
    for lx in range(35, 47, 2):
        cv.vline(lx, 16, 21, R["coolwhite"][4])
    # Tapered cylinder body
    for ry in range(5, 15):
        inset = 1 if ry < 9 else 0
        cv.hline(33 + inset, 48 - inset, ry, R["coolwhite"][4])
        cv.set(33 + inset, ry, R["tile"][1])
        cv.set(34 + inset, ry, R["white"][6])
        cv.set(35 + inset, ry, R["coolwhite"][5])
        cv.set(47 - inset, ry, R["tile"][3])
        cv.set(48 - inset, ry, R["tile"][0])
    cv.hline(34, 47, 10, R["blue"][3])
    # Top fan shroud ring
    cv.rect(35, 2, 46, 4, R["steel"][4])
    cv.hline(35, 46, 2, R["white"][6])
    cv.hline(36, 45, 3, R["kuro"][1])

    # Telecom Pole (`통신주/기지국 안테나`, x=68..78, y=0..24) + AC unit
    draw_ac_unit(cv, 53, 15, R["pavement"][0])
    # Steel mast & tripod guy-bars
    cv.vline(73, 0, 23, R["steel"][4])
    cv.vline(74, 0, 23, R["steel"][1])
    cv.set(73, 0, R["red"][4])  # aviation beacon tip
    for d in range(5):
        cv.set(73 - d, 19 + d, R["steel"][2])
        cv.set(74 + d, 19 + d, R["steel"][2])
    # 3 vertical white cellular sector antennas at top of mast
    cv.hline(69, 78, 4, R["steel"][3])
    cv.hline(69, 78, 10, R["steel"][3])
    for ax in (69, 73, 77):
        cv.rect(ax, 2, ax + 1, 11, R["white"][6])
        cv.vline(ax + 1, 2, 11, R["coolwhite"][3])

    # Main commercial concrete/curtain-mullion facade (y=37..157)
    for y in range(37, 158):
        cv.hline(bx0, bx1, y, R["coolwhite"][3] if y % 6 != 0 else R["coolwhite"][2])
    cv.vline(bx0, 37, 157, R["steel"][0])
    cv.vline(bx0 + 1, 37, 157, R["coolwhite"][5])
    cv.vline(bx1, 37, 157, R["steel"][0])
    cv.vline(bx1 - 1, 37, 157, R["coolwhite"][1])
    cv.hline(bx0 + 1, bx1 - 1, 37, R["steel"][1])

    # Downpipe on right pier (x=83..84)
    px = 83
    cv.vline(px, 37, 156, R["steel"][4])
    cv.vline(px + 1, 37, 156, R["steel"][1])

    # Helper for 4-bay upper floor windows (x=6..80)
    bays = ((6, 22), (25, 41), (44, 60), (63, 79))

    # --- 5F (y=38..59): Fitness `헬스장` ---
    for wx0, wx1 in bays:
        cv.rect(wx0, 38, wx1, 46, R["steel"][1])
        cv.rect(wx0 + 1, 39, wx1 - 1, 45, R["glass"][1])
        cv.hline(wx0 + 2, wx1 - 2, 39, R["white"][6])
        # Treadmills & dumbbell racks
        cv.rect(wx0 + 3, 43, wx0 + 6, 45, R["steel"][4])
        cv.vline(wx0 + 6, 41, 44, R["steel"][5])
        cv.rect(wx0 + 10, 43, wx0 + 13, 45, R["steel"][4])
        cv.vline(wx0 + 13, 41, 44, R["orange"][4])
    draw_signband(cv, 5, 47, 80, 58, R["blue"][1], R["orange"][4], R["blue"][3], R["navy"][0])
    # Dumbbell icon on left
    cv.rect(9, 51, 10, 55, R["yellow"][4])
    cv.hline(11, 15, 53, R["white"][6])
    cv.rect(16, 51, 17, 55, R["yellow"][4])
    draw_text(cv, 26, 48, "헬스장", R["white"][6], R["navy"][0], GLYPHS_10, gap=3, clip_y1=57)
    cv.hline(63, 75, 51, R["orange"][4])
    cv.hline(63, 72, 54, R["yellow"][4])
    cv.hline(5, 80, 59, R["steel"][1])

    # --- 4F (y=61..82): Studyroom `독서실` ---
    for wx0, wx1 in bays:
        cv.rect(wx0, 61, wx1, 69, R["steel"][1])
        cv.rect(wx0 + 1, 62, wx1 - 1, 68, R["cream"][4])
        # Study carrel partitions & warm desk lamps
        for cx in (wx0 + 4, wx0 + 9, wx0 + 13):
            cv.vline(cx, 64, 68, R["wood"][3])
            cv.rect(cx - 2, 66, cx - 1, 68, R["cedar"][4])
            cv.set(cx - 2, 63, R["yellow"][5])
    draw_signband(cv, 5, 70, 80, 81, R["foliage"][1], R["yellow"][4], R["foliage"][2], R["foliage"][0])
    # Open book icon on left
    cv.rect(9, 74, 12, 78, R["cream"][6])
    cv.rect(14, 74, 17, 78, R["cream"][5])
    cv.vline(13, 74, 78, R["yellow"][4])
    cv.set(13, 72, R["yellow"][5])
    draw_text(cv, 26, 72, "독서실", R["cream"][6], R["foliage"][0], GLYPHS_9, gap=3, clip_y1=79)
    cv.hline(63, 75, 75, R["yellow"][4])
    cv.hline(5, 80, 82, R["steel"][1])

    # --- 3F (y=84..105): Clinic `내과의원` ---
    for wx0, wx1 in bays:
        cv.rect(wx0, 84, wx1, 92, R["steel"][1])
        cv.rect(wx0 + 1, 85, wx1 - 1, 91, R["coolwhite"][5])
        # Medical privacy curtains & vertical blinds
        cv.rect(wx0 + 2, 86, wx0 + 7, 90, R["teal"][4])
        for bx in range(wx0 + 9, wx1 - 1, 2):
            cv.vline(bx, 85, 91, R["white"][6])
    draw_signband(cv, 5, 93, 80, 104, R["white"][6], R["teal"][3], R["teal"][2], R["teal"][0])
    # Green medical cross on left
    cv.rect(11, 96, 13, 101, R["teal"][3])
    cv.rect(9, 98, 15, 99, R["teal"][3])
    draw_text(cv, 21, 95, "내과의원", R["teal"][1], R["coolwhite"][3], GLYPHS_9, gap=2, clip_y1=102)
    cv.hline(64, 75, 98, R["teal"][3])
    cv.hline(5, 80, 105, R["steel"][1])

    # --- 2F (y=107..128): Restaurant `손칼국수` ---
    for wx0, wx1 in bays:
        cv.rect(wx0, 107, wx1, 115, R["wood"][1])
        cv.rect(wx0 + 1, 108, wx1 - 1, 114, R["cream"][5])
        cv.set(wx0 + 4, 109, R["orange"][4])
        cv.set(wx0 + 11, 109, R["orange"][4])
        cv.rect(wx0 + 3, 112, wx0 + 7, 114, R["wood"][4])
        cv.rect(wx0 + 10, 112, wx0 + 14, 114, R["wood"][4])
    draw_signband(cv, 5, 116, 80, 127, R["wood"][2], R["cedar"][5], R["wood"][1], R["darkwood"][0])
    # Noodle bowl icon
    cv.hline(9, 15, 122, R["white"][6])
    cv.hline(10, 14, 123, R["cream"][4])
    cv.set(11, 120, R["yellow"][5])
    cv.set(13, 119, R["yellow"][5])
    draw_text(cv, 21, 118, "손칼국수", R["cream"][6], R["darkwood"][0], GLYPHS_9, gap=2, clip_y1=125)
    cv.hline(64, 75, 121, R["yellow"][4])
    cv.hline(5, 80, 128, R["steel"][1])

    # --- 1F (y=129..157): Left Pharmacy `약국`, Central Entrance (dx=2..3: x=32..63), Right Annex ---
    cv.rect(bx0, 129, bx1, 157, R["stone"][3])
    cv.vline(bx0, 129, 157, R["stone"][0])
    cv.vline(bx1, 129, 157, R["stone"][0])

    # Left 1F Pharmacy `약국` (x=5..30)
    draw_signband(cv, 5, 130, 30, 141, R["green"][3], R["green"][5], R["green"][1], R["green"][0])
    cv.hline(7, 9, 135, R["white"][6])
    cv.vline(8, 134, 136, R["white"][6])
    draw_text(cv, 12, 132, "약국", R["white"][6], R["green"][0], GLYPHS_9, gap=2, clip_y1=139)
    # Pharmacy display window (x=5..30, y=143..156)
    cv.rect(5, 143, 30, 156, R["coolwhite"][5])
    cv.frame(5, 143, 30, 156, R["steel"][1])
    cv.rect(7, 145, 28, 154, R["white"][6])
    # Neat rows of colorful medicine boxes + white counter
    for sy, sc in ((146, R["green"][4]), (148, R["orange"][4]), (150, R["blue"][4])):
        for sx in range(8, 27, 3):
            cv.rect(sx, sy, sx + 1, sy, sc)
    cv.rect(7, 152, 28, 154, R["teal"][4])

    # Central Glass Building Entrance Portal at exact dx=2..3 (`x=32..63`, y=129..157)
    cv.rect(32, 129, 63, 157, R["stone"][5])
    cv.frame(32, 129, 63, 157, R["stone"][1])
    # Granite portal columns + brushed steel canopy overhang
    cv.rect(33, 130, 36, 157, R["stone"][4])
    cv.rect(59, 130, 62, 157, R["stone"][4])
    cv.rect(31, 135, 64, 138, R["steel"][5])
    cv.hline(31, 64, 135, R["white"][6])
    cv.hline(31, 64, 138, R["steel"][1])
    # Transom glass above canopy
    cv.rect(37, 131, 58, 134, R["glass"][3])
    cv.hline(40, 55, 132, R["yellow"][4])
    # Double glass lobby doors (x=37..58, y=139..157 — centered inside dx=2..3!)
    draw_double_glass_door(cv, 37, 139, 58, 157, R["steel"], transom_c=R["glass"][4])

    # Right 1F Prescription Window `처방` & Directory Board (x=65..81)
    draw_signband(cv, 65, 130, 81, 141, R["white"][6], R["green"][4], R["green"][2], R["green"][0])
    draw_text(cv, 66, 132, "처방", R["green"][2], None, GLYPHS_9, gap=1)
    # Directory board (x=65..71) + ATM/dispensary window (x=73..81)
    cv.rect(65, 143, 71, 155, R["steel"][1])
    cv.frame(65, 143, 71, 155, R["steel"][4])
    for dy, dc in ((145, R["blue"][4]), (147, R["yellow"][4]), (149, R["teal"][4]), (151, R["orange"][4]), (153, R["green"][4])):
        cv.hline(66, 70, dy, dc)
    cv.rect(73, 143, 81, 156, R["blue"][2])
    cv.frame(73, 143, 81, 156, R["steel"][4])
    cv.rect(75, 146, 79, 150, R["glass"][5])
    cv.hline(75, 79, 152, R["yellow"][4])

    # Sidewalk step & ground shadow (y=158..159)
    cv.hline(bx0, bx1 + 2, 158, R["pavement"][4])
    cv.hline(32, 63, 158, R["pavement"][6])
    cv.hline(bx0 + 1, bx1 + 3, 159, R["pavement"][0])

    # 5 Stacked Vertical Side Projecting Signs (`x=88..94`)
    side_specs = [
        (39, 57, "헬", "스", R["blue"][2], R["orange"][4], R["white"][6], R["yellow"][4]),
        (61, 79, "독", "서", R["foliage"][1], R["yellow"][4], R["cream"][6], R["yellow"][4]),
        (83, 101, "내", "과", R["white"][6], R["teal"][3], R["teal"][1], R["teal"][3]),
        (105, 123, "국", "수", R["wood"][2], R["cedar"][5], R["cream"][6], R["orange"][4]),
        (127, 145, "약", "국", R["green"][3], R["green"][5], R["white"][6], R["white"][6]),
    ]
    for sy0, sy1, c1, c2, sbg, sbd, sfg, sacc in side_specs:
        draw_projecting_sign(cv, 88, sy0, sy1, c1, c2, sbg, sbd, sfg, sacc, px + 1)
    return cv


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-sangga5-B.png (96x160, 6x10 tiles)
#    5-story Korean station-area commercial building B: green urethane roof +
#    twin blue water tanks, warm stone mullions with colorful stacked Hangul
#    signs (5F karaoke `코인노래방`, 4F academy `수학학원`, 3F skin clinic `피부과`,
#    2F K-BBQ `한우갈비`), 1F bakery `제과점` & central lobby door (dx=2..3).
# ---------------------------------------------------------------------------

def build_sangga5_b() -> Canvas:
    cv = Canvas(96, 160)
    bx0, bx1 = 2, 86  # Right vertical side signs at x=88..94

    # Green urethane 3/4 roof (y=7..36) + warm stone parapet
    draw_urethane_roof(cv, bx0, 7, bx1, 36, green_coat=True, parapet_ramp=R["cream"])

    # Twin Blue Cylindrical Water Tanks (`파란 물탱크 2기`, x=8..33, y=1..16)
    draw_water_tank(cv, 8, 2, blue=True)
    draw_water_tank(cv, 22, 2, blue=True)
    cv.hline(18, 23, 8, R["steel"][4])
    cv.hline(20, 56, 15, R["steel"][3])

    # Staircase penthouse on right of roof + 2 AC units in center
    draw_ac_unit(cv, 37, 14, R["foliage"][0])
    draw_ac_unit(cv, 50, 17, R["foliage"][0])
    draw_penthouse(cv, 63, 2, 18, 20, R["cream"], R["stone"])

    # Warm travertine stone facade with prominent vertical stone mullions! (y=37..157)
    for y in range(37, 158):
        cv.hline(bx0, bx1, y, R["cream"][4] if y % 5 != 0 else R["cream"][3])
    # Fluted warm stone pilasters at x=2..5, x=28..30, x=56..58, x=81..86
    for px0, px1 in ((2, 5), (28, 30), (56, 58), (81, 86)):
        cv.rect(px0, 37, px1, 128, R["cream"][5])
        cv.vline(px0, 37, 128, R["cream"][2])
        cv.vline(px1, 37, 128, R["cream"][2])
        if px1 - px0 >= 2:
            cv.vline(px0 + 1, 37, 128, R["cream"][6])
    cv.vline(bx0, 37, 157, R["cream"][0])
    cv.vline(bx1, 37, 157, R["cream"][0])
    cv.hline(bx0 + 1, bx1 - 1, 37, R["cream"][1])

    # Downpipe on right stone pilaster
    pipe_x = 84
    cv.vline(pipe_x, 37, 156, R["cedar"][4])
    cv.vline(pipe_x + 1, 37, 156, R["cedar"][2])

    # 3 wide window bays framed between warm stone mullions: (7..26), (32..54), (60..79)
    wbays = ((7, 26), (32, 54), (60, 79))

    # --- 5F (y=38..59): Coin Karaoke `코인노래방` ---
    for wx0, wx1 in wbays:
        cv.rect(wx0, 38, wx1, 46, R["kuro"][1])
        cv.rect(wx0 + 1, 39, wx1 - 1, 45, R["ink"][0])
        # Neon pink/blue mini karaoke booth doors with tiny round portholes!
        mid = (wx0 + wx1) // 2
        cv.rect(wx0 + 2, 40, mid - 1, 45, R["blue"][3])
        cv.hline(wx0 + 2, mid - 1, 40, R["pink"][4])
        cv.set(wx0 + 4, 42, R["white"][6])
        cv.rect(mid + 1, 40, wx1 - 2, 45, R["pink"][3])
        cv.hline(mid + 1, wx1 - 2, 40, R["yellow"][4])
        cv.set(mid + 3, 42, R["yellow"][5])
    draw_signband(cv, 6, 47, 80, 58, R["pink"][1], R["pink"][4], R["pink"][2], R["ink"][0])
    # Glowing yellow microphone icon on left + music note on right
    cv.rect(10, 50, 12, 52, R["yellow"][4])
    cv.vline(11, 53, 55, R["pink"][4])
    cv.hline(10, 12, 55, R["pink"][4])
    draw_text(cv, 17, 49, "코인노래방", R["white"][6], R["ink"][0], GLYPHS_9, gap=2, clip_y1=56)
    cv.rect(71, 54, 72, 55, R["yellow"][4])
    cv.vline(72, 50, 54, R["yellow"][4])
    cv.hline(72, 75, 50, R["yellow"][4])
    cv.vline(75, 50, 54, R["yellow"][4])
    cv.hline(6, 80, 59, R["cream"][1])

    # --- 4F (y=61..82): Academy `수학학원` ---
    for wx0, wx1 in wbays:
        cv.rect(wx0, 61, wx1, 69, R["steel"][1])
        cv.rect(wx0 + 1, 62, wx1 - 1, 68, R["cream"][6])
        # Green chalkboard + teacher + student desk tops
        cv.rect(wx0 + 2, 63, wx0 + 11, 66, R["foliage"][2])
        cv.hline(wx0 + 4, wx0 + 8, 64, R["white"][6])
        cv.rect(wx0 + 13, 64, wx0 + 15, 67, R["navy"][2])
        for dx in range(wx0 + 3, wx1 - 2, 4):
            cv.hline(dx, dx + 2, 67, R["cedar"][4])
    draw_signband(cv, 6, 70, 80, 81, R["navy"][2], R["blue"][5], R["navy"][1], R["navy"][0])
    # Ruler / math triangle emblem on left
    for d in range(5):
        cv.hline(10, 10 + d, 73 + d, R["yellow"][4])
    cv.set(11, 76, R["navy"][2])
    draw_text(cv, 21, 72, "수학학원", R["white"][6], R["navy"][0], GLYPHS_9, gap=2, clip_y1=79)
    cv.hline(63, 75, 74, R["blue"][5])
    cv.hline(63, 71, 77, R["yellow"][4])
    cv.hline(6, 80, 82, R["cream"][1])

    # --- 3F (y=84..105): Skin Clinic `피부과` ---
    for wx0, wx1 in wbays:
        cv.rect(wx0, 84, wx1, 92, R["kinari"][1])
        cv.rect(wx0 + 1, 85, wx1 - 1, 91, R["kinari"][5])
        # Soft spa drapes, warm vanity glow & treatment beds
        cv.rect(wx0 + 2, 85, wx0 + 5, 91, R["pink"][5])
        cv.rect(wx1 - 5, 85, wx1 - 2, 91, R["pink"][5])
        cv.set((wx0 + wx1) // 2, 86, R["yellow"][5])
        cv.hline(wx0 + 7, wx1 - 7, 89, R["white"][6])
    draw_signband(cv, 6, 93, 80, 104, R["kinari"][5], R["pink"][3], R["kinari"][2], R["pink"][1])
    # Pink lotus / sparkle emblem on left
    cv.set(13, 96, R["pink"][3])
    cv.hline(11, 15, 98, R["pink"][3])
    cv.hline(12, 14, 99, R["pink"][4])
    cv.set(13, 100, R["pink"][2])
    draw_text(cv, 26, 95, "피부과", R["pink"][1], R["white"][6], GLYPHS_9, gap=3, clip_y1=102)
    cv.hline(60, 74, 98, R["pink"][3])
    cv.hline(6, 80, 105, R["cream"][1])

    # --- 2F (y=107..128): Korean Beef BBQ `한우갈비` ---
    for wx0, wx1 in wbays:
        cv.rect(wx0, 107, wx1, 115, R["darkwood"][1])
        cv.rect(wx0 + 1, 108, wx1 - 1, 114, R["wood"][2])
        # Hanging brass BBQ smoke tubes & warm amber lanterns
        for tx in (wx0 + 5, wx1 - 6):
            cv.vline(tx, 108, 111, R["cedar"][5])
            cv.hline(tx - 1, tx + 1, 112, R["orange"][4])
            cv.rect(tx - 2, 113, tx + 2, 114, R["cedar"][3])
    draw_signband(cv, 6, 116, 80, 127, R["darkwood"][1], R["orange"][4], R["maple"][2], R["darkwood"][0])
    # Charcoal ember & grill grate icon on left
    cv.hline(10, 15, 123, R["steel"][5])
    cv.rect(11, 120, 14, 122, R["red"][3])
    cv.hline(12, 13, 119, R["yellow"][5])
    draw_text(cv, 21, 118, "한우갈비", R["yellow"][5], R["maple"][0], GLYPHS_9, gap=2, clip_y1=125)
    cv.hline(64, 75, 121, R["orange"][4])
    cv.hline(6, 80, 128, R["cream"][1])

    # --- 1F (y=129..157): Bakery `제과점` + Central Stone Lobby Door (dx=2..3: x=32..63) ---
    cv.rect(bx0, 129, bx1, 157, R["cream"][3])
    cv.vline(bx0, 129, 157, R["cream"][0])
    cv.vline(bx1, 129, 157, R["cream"][0])

    # Left 1F Bakery `제과점` (x=5..30)
    draw_signband(cv, 5, 130, 30, 140, R["wood"][2], R["yellow"][4], R["wood"][1], R["darkwood"][0])
    draw_text(cv, 7, 131, "제과점", R["yellow"][5], R["darkwood"][0], GLYPHS_9, gap=1, clip_y1=138)
    # Cute butter-yellow & brown striped bakery awning (y=141..144)
    for ay in range(141, 144):
        for ax in range(5, 31):
            c = R["yellow"][4] if (ax // 3) % 2 == 0 else R["cedar"][2]
            cv.set(ax, ay, c)
    cv.hline(5, 30, 144, R["wood"][0])
    # Warm bakery bread showcase window (y=145..156)
    cv.rect(5, 145, 30, 156, R["wood"][2])
    cv.rect(7, 146, 28, 154, R["cream"][6])
    # Golden baguettes, croissants & white strawberry cake!
    cv.hline(8, 27, 150, R["cedar"][3])
    for bx in (9, 13, 17):
        cv.rect(bx, 148, bx + 2, 149, R["orange"][4])
    cv.rect(22, 147, 26, 149, R["white"][6])
    cv.set(24, 147, R["red"][3])
    for bx in (9, 14, 19, 24):
        cv.rect(bx, 152, bx + 2, 153, R["cedar"][5])

    # Central Warm Stone Lobby Portal at exact dx=2..3 (`x=32..63`, y=129..157)
    cv.rect(32, 129, 63, 157, R["cream"][5])
    cv.frame(32, 129, 63, 157, R["cream"][1])
    cv.rect(33, 130, 36, 157, R["cream"][4])
    cv.rect(59, 130, 62, 157, R["cream"][4])
    # Warm bronze/glass marquee canopy
    cv.rect(31, 135, 64, 138, R["cedar"][2])
    cv.hline(31, 64, 135, R["yellow"][4])
    cv.hline(31, 64, 138, R["darkwood"][0])
    cv.rect(37, 131, 58, 134, R["glass"][2])
    cv.hline(41, 54, 132, R["cream"][5])
    # Double lobby glass doors (x=37..58, y=139..157) with warm brass/cedar frame
    draw_double_glass_door(cv, 37, 139, 58, 157, R["cedar"], transom_c=R["glass"][4])

    # Right 1F Pastry/Coffee Counter Window & Planter (x=65..82)
    for ay in range(141, 144):
        for ax in range(65, 82):
            c = R["yellow"][4] if (ax // 3) % 2 == 0 else R["cedar"][2]
            cv.set(ax, ay, c)
    cv.rect(65, 130, 81, 140, R["wood"][2])
    cv.frame(65, 130, 81, 140, R["yellow"][4])
    # Croissant / loaf icon plaque on right bakery bay
    cv.rect(69, 134, 77, 137, R["orange"][4])
    cv.hline(70, 76, 133, R["yellow"][5])
    cv.set(72, 134, R["wood"][2])
    cv.set(75, 134, R["wood"][2])
    cv.rect(65, 145, 81, 155, R["wood"][2])
    cv.rect(67, 146, 79, 153, R["cream"][5])
    cv.set(70, 147, R["yellow"][5])
    cv.set(76, 147, R["yellow"][5])
    cv.rect(68, 151, 78, 153, R["cedar"][4])
    # Potted boxwood shrub
    cv.rect(66, 153, 80, 156, R["brick"][4])
    cv.hline(67, 79, 152, R["foliage"][4])

    # Sidewalk granite step & ground shadow (y=158..159)
    cv.hline(bx0, bx1 + 2, 158, R["pavement"][4])
    cv.hline(32, 63, 158, R["cream"][6])
    cv.hline(bx0 + 1, bx1 + 3, 159, R["pavement"][0])

    # 5 Stacked Vertical Side Projecting Signs (`x=88..94`)
    side_specs = [
        (39, 57, "노", "래", R["pink"][1], R["pink"][4], R["white"][6], R["yellow"][4]),
        (61, 79, "학", "원", R["navy"][2], R["blue"][5], R["white"][6], R["yellow"][4]),
        (83, 101, "피", "부", R["kinari"][5], R["pink"][3], R["pink"][1], R["pink"][3]),
        (105, 123, "갈", "비", R["darkwood"][1], R["orange"][4], R["yellow"][5], R["red"][3]),
        (127, 145, "제", "과", R["wood"][2], R["yellow"][4], R["yellow"][5], R["orange"][4]),
    ]
    for sy0, sy1, c1, c2, sbg, sbd, sfg, sacc in side_specs:
        draw_projecting_sign(cv, 88, sy0, sy1, c1, c2, sbg, sbd, sfg, sacc, pipe_x + 1)
    return cv


# ---------------------------------------------------------------------------
# 6. mc-bld-kr-cafe.png (64x96, 4x6 tiles)
#    2-story Korean roastery cafe building (`봄날커피`):
#    3/4 rooftop wood terrace deck with cream parasol, planter boxes & warm
#    string lights, 2F large arched cafe windows showing warm interior tables,
#    1F cream stucco facade + forest-green awning + wood-framed glass door (dx=1..2).
# ---------------------------------------------------------------------------

def build_kr_cafe() -> Canvas:
    cv = Canvas(64, 96)
    bx0, bx1 = 3, 60

    # --- 3/4 Rooftop Wood Terrace Deck (y=5..32) ---
    # Cream stucco low parapet + wrought-iron terrace railing
    cv.rect(bx0, 5, bx1, 32, R["cream"][4])
    cv.hline(bx0, bx1, 5, R["cream"][1])
    cv.vline(bx0, 5, 32, R["cream"][1])
    cv.vline(bx0 + 1, 6, 30, R["cream"][6])
    cv.vline(bx1, 5, 32, R["cream"][0])
    cv.vline(bx1 - 1, 6, 30, R["cream"][3])

    # Warm plank wood terrace floor (`floorwood` / `cedar` horizontal planks, x=5..58, y=7..29)
    for y in range(7, 30):
        plank = R["floorwood"][4] if (y % 3 != 0) else R["floorwood"][2]
        cv.hline(5, 58, y, plank)
        if y % 3 != 0:
            shift = ((y // 3) % 2) * 5
            for jx in range(8 + shift, 57, 10):
                cv.set(jx, y, R["floorwood"][3])
    cv.hline(5, 58, 7, R["wood"][1])
    cv.vline(5, 7, 29, R["wood"][1])

    # Small rooftop stair entrance hut on rear-left (`x=6..18, y=1..17`)
    draw_penthouse(cv, 6, 1, 13, 16, R["cream"], R["cedar"])

    # Warm string lights (`전구 가랜드`) draped from stair hut across posts (x=19..57)
    cv.vline(56, 2, 16, R["darkwood"][1])
    cv.vline(37, 2, 9, R["darkwood"][1])
    festoon = [
        (19, 4), (21, 5), (23, 6), (25, 6), (27, 7), (29, 7), (31, 6), (33, 6), (35, 5), (37, 4),
        (39, 5), (41, 6), (43, 6), (45, 7), (47, 7), (49, 6), (51, 6), (53, 5), (55, 4),
    ]
    for fx, fy in festoon:
        cv.set(fx, fy, R["darkwood"][1])
        if fx % 4 == 3:
            cv.set(fx, fy + 1, R["yellow"][5])
            cv.set(fx, fy + 2, R["orange"][4])

    # Cream octagonal cafe parasol + round terrace table & 2 chairs (`x=34..51, y=10..25`)
    cv.rect(37, 21, 50, 25, R["wood"][1])  # shadow on wood deck
    # Chairs & little table under parasol
    cv.rect(36, 19, 38, 23, R["wood"][3])
    cv.rect(48, 19, 50, 23, R["wood"][3])
    cv.rect(40, 20, 46, 22, R["cream"][5])
    cv.vline(43, 17, 24, R["wood"][2])
    # Cream octagonal parasol canopy (x=35..51, y=10..17)
    cv.hline(40, 46, 10, R["cream"][2])
    cv.hline(38, 48, 11, R["cream"][6])
    cv.hline(36, 50, 12, R["cream"][6])
    cv.hline(35, 51, 13, R["cream"][5])
    cv.hline(35, 51, 14, R["cream"][5])
    cv.hline(35, 51, 15, R["cream"][4])
    cv.hline(36, 50, 16, R["cream"][3])
    # Parasol rib seams & finial
    cv.set(43, 9, R["wood"][3])
    cv.vline(43, 11, 15, R["cream"][4])
    cv.set(39, 12, R["cream"][5])
    cv.set(47, 14, R["cream"][3])
    for sx in range(36, 51, 2):
        cv.set(sx, 16, R["cream"][6])

    # Lush rooftop planter boxes along front & left terrace parapet!
    for px0, px1 in ((7, 20), (23, 34), (46, 57)):
        cv.rect(px0, 26, px1, 29, R["brick"][3])
        cv.hline(px0, px1, 26, R["brick"][5])
        for gx in range(px0, px1 + 1):
            cv.set(gx, 25, R["foliage"][3] if gx % 2 == 0 else R["foliage"][4])
            if gx % 3 != 0:
                cv.set(gx, 24, R["foliage"][5])
        cv.set(px0 + 2, 24, R["pink"][4])
        cv.set(px1 - 2, 24, R["yellow"][5])

    # Molded cream stucco front cornice (y=30..32)
    cv.hline(bx0 - 1, bx1 + 1, 30, R["cream"][6])
    cv.hline(bx0 - 1, bx1 + 1, 31, R["cream"][4])
    cv.hline(bx0 - 1, bx1 + 1, 32, R["cream"][1])

    # --- Cream Stucco Facade Body (y=33..93) ---
    for y in range(33, 94):
        for x in range(bx0, bx1 + 1):
            c = R["cream"][5] if (x + y * 5) % 13 != 0 else R["cream"][4]
            if x >= bx1 - 2:
                c = R["cream"][3]
            cv.set(x, y, c)
    # Warm brick-stone corner quoins on left & right edges
    for qy in range(34, 92, 6):
        cv.rect(bx0 + 1, qy, bx0 + 3, qy + 3, R["kinari"][4])
        cv.rect(bx1 - 3, qy, bx1 - 1, qy + 3, R["kinari"][2])
    cv.vline(bx0, 33, 93, R["cream"][0])
    cv.vline(bx1, 33, 93, R["cream"][0])
    cv.hline(bx0 + 1, bx1 - 1, 33, R["cream"][2])

    # --- 2F: 3 Large Arched Cafe Windows Showing Warm Interior Tables (y=36..58) ---
    for wx0, wx1 in ((7, 20), (25, 38), (43, 56)):
        mid = (wx0 + wx1) // 2
        # Brick/terracotta arch header & stone sill
        cv.hline(wx0 + 3, wx1 - 3, 35, R["brick"][4])
        cv.hline(wx0 + 1, wx1 - 1, 36, R["brick"][4])
        # Arched dark-wood window frame + warm lit interior
        for ay in range(36, 58):
            inset = 0
            if ay == 36:
                inset = 3
            elif ay == 37:
                inset = 2
            elif ay in (38, 39):
                inset = 1
            cv.hline(wx0 + inset, wx1 - inset, ay, R["darkwood"][1])
            if ay >= 37:
                inner_in = inset + 1
                if wx0 + inner_in <= wx1 - inner_in:
                    cv.hline(wx0 + inner_in, wx1 - inner_in, ay, R["cream"][4] if ay < 45 else R["cedar"][5])
        # Warm hanging pendant lamp + wooden table + coffee cups + greenery inside!
        cv.vline(mid, 38, 41, R["darkwood"][1])
        cv.hline(mid - 1, mid + 1, 42, R["orange"][4])
        cv.set(mid, 43, R["yellow"][5])
        # Cafe table & chairs at bottom of arched window
        cv.rect(mid - 3, 53, mid + 3, 55, R["wood"][3])
        cv.set(mid - 1, 52, R["white"][6])
        cv.set(mid + 1, 52, R["white"][6])
        cv.rect(wx0 + 2, 52, wx0 + 3, 56, R["foliage"][3])
        # Delicate arched muntin crossbars
        cv.vline(mid, 38, 56, R["darkwood"][2])
        cv.hline(wx0 + 2, wx1 - 2, 47, R["darkwood"][2])
        # Stone window sill
        cv.hline(wx0 - 1, wx1 + 1, 58, R["cream"][6])
        cv.hline(wx0 - 1, wx1 + 1, 59, R["cream"][2])

    # --- 1F: `봄날커피` Signband + Forest-Green Awning + Wood-Framed Glass Door (dx=1..2) ---
    # Dark cedar & brass cafe signband (`봄날커피`, y=61..73, 10-row uniform Hangul)
    draw_signband(cv, 6, 61, 57, 73, R["darkwood"][1], R["cedar"][5], R["wood"][2], R["darkwood"][0])
    # Steaming coffee cup emblem on left
    cv.rect(10, 67, 14, 70, R["cream"][6])
    cv.set(15, 68, R["cream"][5])
    cv.hline(9, 15, 71, R["cedar"][5])
    cv.set(11, 65, R["yellow"][5])
    cv.set(13, 64, R["yellow"][5])
    draw_text(cv, 19, 62, "봄날커피", R["cream"][6], R["darkwood"][0], GLYPHS_10, gap=1, clip_y1=71)

    # Forest-green sloped fabric cafe awning (`x=2..61, y=74..79`)
    for ay in range(74, 79):
        step = 1 if ay >= 76 else 0
        for ax in range(3 - step, 60 + step + 1):
            if (ax % 6) == 0:
                c = R["cream"][5] if ay < 77 else R["cream"][4]
            else:
                c = R["foliage"][2] if ay < 76 else (R["foliage"][1] if ay < 78 else R["green"][1])
            cv.set(ax, ay, c)
    # Scalloped forest-green valance + warm shadow
    for ax in range(2, 62):
        if ax % 4 != 0:
            cv.set(ax, 79, R["foliage"][1] if (ax % 6) != 0 else R["cream"][4])
        cv.set(ax, 80, R["cream"][1])

    # Left 1F Roastery Window (`x=6..20, y=81..92`): copper coffee roaster & warm bar
    cv.rect(6, 81, 20, 92, R["wood"][2])
    cv.frame(6, 81, 20, 92, R["darkwood"][0])
    cv.rect(8, 83, 18, 90, R["cream"][5])
    # Copper/brass coffee roaster drum silhouette!
    cv.rect(10, 85, 14, 89, R["orange"][3])
    cv.hline(11, 13, 84, R["yellow"][4])
    cv.vline(12, 83, 84, R["steel"][3])
    cv.rect(15, 87, 17, 90, R["wood"][3])

    # Central Wood-Framed Glass Cafe Door at dx=1..2 (`x=23..40`, inside x=16..47!)
    cv.rect(23, 81, 40, 93, R["wood"][3])
    cv.frame(23, 81, 40, 93, R["darkwood"][0])
    cv.hline(24, 39, 82, R["cedar"][5])
    # Double warm wood-framed glass leaves
    for lx0, lx1 in ((25, 30), (33, 38)):
        cv.rect(lx0, 83, lx1, 91, R["glass"][2])
        cv.frame(lx0, 83, lx1, 91, R["cedar"][4])
        cv.hline(lx0 + 1, lx1 - 1, 84, R["yellow"][5])
        cv.set(lx0 + 1, 86, R["glass"][5])
        cv.set(lx0 + 2, 87, R["glass"][5])
        cv.set(lx0 + 3, 88, R["glass"][4])
    cv.vline(31, 83, 92, R["wood"][2])
    cv.vline(32, 83, 92, R["darkwood"][1])
    # Warm brass door handles
    cv.vline(30, 87, 89, R["yellow"][4])
    cv.vline(33, 87, 89, R["yellow"][4])
    cv.hline(25, 38, 93, R["cedar"][4])

    # Right 1F Cafe Counter Window + Wooden A-frame Menu Stand + Potted Olive Tree (`x=43..59`)
    cv.rect(43, 81, 56, 91, R["wood"][2])
    cv.frame(43, 81, 56, 91, R["darkwood"][0])
    cv.rect(45, 83, 54, 89, R["cream"][5])
    cv.set(49, 84, R["yellow"][5])
    cv.rect(46, 87, 53, 89, R["cedar"][3])
    # Wooden A-frame menu chalkboard (`입간판`, pure icon lines, zero English) at x=43..47, y=88..93
    cv.rect(43, 88, 47, 93, R["cedar"][4])
    cv.rect(44, 89, 46, 91, R["kuro"][1])
    cv.hline(44, 46, 89, R["yellow"][4])
    cv.set(45, 91, R["cream"][6])
    # Terracotta potted cafe plant at right corner (x=54..59, y=86..93)
    cv.rect(55, 90, 58, 93, R["brick"][4])
    cv.hline(54, 59, 90, R["brick"][5])
    cv.rect(54, 86, 59, 89, R["foliage"][3])
    cv.hline(55, 58, 85, R["foliage"][5])

    # Stone sidewalk threshold & ground contact shadow (y=94..95)
    cv.hline(bx0, bx1, 94, R["stone"][5])
    cv.hline(23, 40, 94, R["cream"][6])
    cv.hline(bx0 + 1, bx1 + 1, 95, R["pavement"][0])
    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-bld-kr-sangga3-A.png", (80, 128), build_sangga3_a),
        ("mc-bld-kr-sangga3-B.png", (80, 128), build_sangga3_b),
        ("mc-bld-kr-sangga3-C.png", (80, 128), build_sangga3_c),
        ("mc-bld-kr-sangga5-A.png", (96, 160), build_sangga5_a),
        ("mc-bld-kr-sangga5-B.png", (96, 160), build_sangga5_b),
        ("mc-bld-kr-cafe.png", (64, 96), build_kr_cafe),
    ]

    passed = 0
    for filename, expected_size, builder in specs:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} "
            f"sha256={rep.pixel_sha256[:12]} -> {status}"
        )
        if rep.ok:
            passed += 1

    print(f"\nSummary: {passed}/{len(specs)} PASS")
    if passed != len(specs):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
